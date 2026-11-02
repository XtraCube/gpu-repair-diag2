"""unit_tests.py — Stage 2 tests of the part model, same_net and paths() on the fixture
(`fixture_mini.cad`) and on the real .cad. Expectations are connectivity claims read off
the file, never predicted multimeter readings. Exit code 1 on any FAIL.
"""
from __future__ import annotations

import os
import sys

import netlib

RESULTS = []


def ck(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    return bool(cond)


def fixture_tests():
    F = netlib.Board(netlib.FIXTURE_PATH)
    # the fixture's four-pad shunt bridge is passed explicitly (bridges.json is about the real board)
    BRF = {"S1": {"ref": "S1", "pads": ["1", "4"], "status": "INFERRED", "basis": "fixture only"}}
    ck("fixture: 6 parts parsed", len(F.comps) == 6, str(sorted(F.comps)))
    ck("fixture: 5 nets parsed", len(F.nets) == 5, str(sorted(F.nets)))
    ck("fixture classes: R1=res Z1=res0 L1=ind S1=shunt I1=ic C1=cap",
       [netlib.classify(r, F) for r in ("R1", "Z1", "L1", "S1", "I1", "C1")]
       == ["res", "res0", "ind", "shunt", "ic", "cap"])
    got = [netlib.dcr_ohms(r, F) for r in ("R1", "Z1", "L1", "S1", "I1", "C1")]
    ck("fixture dcr: R1=100.0 Z1=0.0 L1=None S1=None I1=None C1=None",
       got == [100.0, 0.0, None, None, None, None],
       "L1 DEVICE 0.22uH must NOT become ohms -> None")
    ck("fixture: part() keeps uH as (value,unit) and flags unit_never_ohms",
       [netlib.part(r, F)["unit_never_ohms"] for r in ("L1", "R1")] == [True, False])
    ck("fixture: same_net R1.1 / Z1.1", netlib.same_net("R1.1", "Z1.1", F), "net N_A")
    ck("fixture: NOT same_net R1.1 / L1.1", not netlib.same_net("R1.1", "L1.1", F))

    r = netlib.paths("R1.1", "L1.1", 3, F, BRF)
    ck("fixture: route R1.1 -> L1.1 = [Z1]", r and r["parts"] == ["Z1"], str(r and r["parts"]))
    ck("fixture: that route known_ohms 0.0 (0ohm part), no unknown-DCR part",
       r and r["known_ohms"] == 0.0 and r["unknown_dcr_parts"] == [])

    r = netlib.paths("R1.1", "C1.1", 3, F, BRF)
    ck("fixture: route R1.1 -> C1.1 = [Z1, L1] (capacitor C1 used as an ENDPOINT, never crossed)",
       r and r["parts"] == ["Z1", "L1"], str(r and r["parts"]))
    ck("fixture: that route known_ohms 0.0, unknown_dcr_parts [L1]",
       r and r["known_ohms"] == 0.0 and r["unknown_dcr_parts"] == ["L1"])

    r = netlib.paths("C1.2", "L1.2", 3, F, BRF)
    ck("fixture: route C1.2 -> L1.2 needs the S1 bridge and is [S1]",
       r and r["parts"] == ["S1"], str(r and r["parts"]))
    ck("fixture: that route names bridge S1 pads [1,4] with status INFERRED",
       r and r["bridges_used"] and r["bridges_used"][0]["ref"] == "S1"
       and r["bridges_used"][0]["pads"] == ["1", "4"] and r["bridges_used"][0]["status"] == "INFERRED")
    ck("fixture: WITHOUT the bridge entry the C1.2 -> L1.2 route disappears",
       netlib.paths("C1.2", "L1.2", 3, F, {}) is None,
       "four-pad parts are never joined; the capacitor C1 is never crossed")
    ck("fixture: capacitor C1 is never crossed (no route from its pad 2 into N_C without the bridge)",
       netlib.paths("C1.2", "L1.1", 3, F, {}) is None)

    ck("fixture: C1.2 -> I1.7 has NO route (IC I1 is never traversed; N_F is a dead end)",
       netlib.paths("C1.2", "I1.7", 3, F, BRF) is None)

    r = netlib.paths("C1.2", "R1.1", 3, F, BRF)
    ck("fixture: route C1.2 -> R1.1 = [S1(bridge), L1, Z1] = exactly 3 parts",
       r and r["parts"] == ["S1", "L1", "Z1"], str(r and r["parts"]))
    ck("fixture: that route known_ohms 0.0 (only Z1 known) with unknown_dcr [S1, L1]",
       r and r["known_ohms"] == 0.0 and r["unknown_dcr_parts"] == ["S1", "L1"])


def real_tests():
    B = netlib.Board(netlib.CAD_PATH)
    BR = netlib.load_bridges()

    ck("real: J15.6 and J15.7 are the same net", netlib.same_net("J15.6", "J15.7", B),
       "net 12V_PEX6_8_INP")
    ck("real: RS1.1 and L45.1 are the same net", netlib.same_net("RS1.1", "L45.1", B),
       "net 12V_PEX6_8_INN")
    ck("real: J15.1 and TP601.1 are the same net", netlib.same_net("J15.1", "TP601.1", B), "net GND")
    ck("real: TP20.1 and TP34.1 are NOT the same net", not netlib.same_net("TP20.1", "TP34.1", B),
       "PS_NVVDD_PHASE1 vs PS_NVVDD_PHASE5")

    r = netlib.paths("TP20.1", "TP34.1", 3, B, BR)
    ck("real: TP20 -> TP34 connected through L21 -> NVVDD -> L24",
       r and set(r["parts"]) == {"L21", "L24"}, str(r and r["parts"]))
    ck("real: that route crosses [PS_NVVDD_PHASE1, NVVDD, PS_NVVDD_PHASE5]",
       r and set(r["nets_crossed"]) == {"PS_NVVDD_PHASE1", "NVVDD", "PS_NVVDD_PHASE5"},
       str(r and r["nets_crossed"]))
    ck("real: that route known_ohms 0 with unknown_dcr [L21, L24] (inductor DCR unknown)",
       r and r["known_ohms"] == 0.0 and sorted(r["unknown_dcr_parts"]) == ["L21", "L24"],
       "0.22uH values are never added as ohms")

    ck("real: RS1.2 and R276.2 are NOT the same net",
       not netlib.same_net("RS1.2", "R276.2", B),
       "12V_PEX6_8_CH2_INN vs 12V_PEX6_8_CH2_INP")

    r = netlib.paths("R276.1", "R276.2", 3, B, BR)
    ck("real: R276.1 -> R276.2 through R276 alone", r and r["parts"] == ["R276"],
       str(r and r["parts"]))
    ck("real: that route known_ohms 49.9 (DEVICE 49.9ohm)", r and r["known_ohms"] == 49.9)

    r = netlib.paths("RS1.4", "RS1.1", 3, B, BR)
    ck("real: RS1.4 -> RS1.1 connected ONLY because of the RS1 bridge entry",
       r and r["parts"] == ["RS1"] and r["bridges_used"]
       and r["bridges_used"][0]["ref"] == "RS1" and r["bridges_used"][0]["status"] == "USER-ASSERTED",
       str(r and (r["parts"], [b["status"] for b in r["bridges_used"]])))
    ck("real: RS1.4 -> RS1.1 has NO route once the bridge entry is dropped",
       netlib.paths("RS1.4", "RS1.1", 3, B, {}) is None)

    r = netlib.paths("RS1.2", "RS1.3", 3, B, BR)
    ck("real: RS1.2 -> RS1.3 is NOT asserted through RS1 (sense pads have no bridge entry)",
       not r or "RS1" not in r["parts"],
       "any route found here is via OTHER parts, not an RS1 internal claim")

    # part model on the real file
    ck("real: classify RS1/RS501 = shunt, dcr None (0.005ohm is never a usable reading)",
       [netlib.classify(r, B) for r in ("RS1", "RS501")] == ["shunt", "shunt"]
       and [netlib.dcr_ohms(r, B) for r in ("RS1", "RS501")] == [None, None])
    ck("real: classify L45/L13 = ind, dcr None (uH never ohms)",
       [netlib.classify(r, B) for r in ("L45", "L13")] == ["ind", "ind"]
       and [netlib.dcr_ohms(r, B) for r in ("L45", "L13")] == [None, None],
       f"devices {B.comps['L45']['DEVICE']} / {B.comps['L13']['DEVICE']}")
    ck("real: dcr R275=0.0 (res0), R276=49.9 (res), R261=68100.0 (68.1k)",
       [netlib.dcr_ohms(r, B) for r in ("R275", "R276", "R261")] == [0.0, 49.9, 68100.0])
    ck("real: dcr R245=1000.0 (DEVICE 1Kohm), R282=10000.0 (DEVICE 10Kohm)",
       [netlib.dcr_ohms(r, B) for r in ("R245", "R282")] == [1000.0, 10000.0],
       "spelled-out K/mohm units fixed in UNIT_OHMS")
    ck("real: classify U518=ic U7=ic CN1=connector J15=connector TP601=testpoint C190=cap D1=semi M5=ic",
       [netlib.classify(r, B) for r in ("U518", "U7", "CN1", "J15", "TP601", "C190", "M5", "D1")]
       == ["ic", "ic", "connector", "connector", "testpoint", "cap", "ic", "semi"],
       "M5 DEVICE U_MEM_SG_GDDR6#6 -> ic ; D1 DEVICE D_3PIN_CC -> semi")

    try:
        netlib.same_net("TP601", "J15.1", B)
        raised = False
    except ValueError:
        raised = True
    ck("real: a bare-ref probe raises (which pad is probed is never implicit)", raised)

    counts = netlib.class_counts(B)
    ck("real: class counts sum to every component", sum(counts.values()) == len(B.comps),
       repr(counts))
    un = netlib.unknown_refs(B)
    ck("real: unknown refs are all classify()==unknown",
       all(netlib.classify(r, B) == "unknown" for r in un), f"n={len(un)}")


if __name__ == "__main__":
    fixture_tests()
    real_tests()
    fails = [(n, d) for n, ok, d in RESULTS if not ok]
    print(f"== unit_tests: {len(RESULTS) - len(fails)}/{len(RESULTS)} PASS ==")
    for n, ok, d in RESULTS:
        if not ok:
            print("FAIL", n, "|", d)
    print("failures:", len(fails))
    if fails:
        sys.exit(1)
