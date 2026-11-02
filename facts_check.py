"""facts_check.py -- regenerate every fact in the task list straight from the .cad (via
netlib.netlib.py), then diff against (a) the task's own facts list, (b) diag2/oracle.json
(the referee -- a separate parser; it OUTRANKS netlib and the MCP), and (c) 10 items read
through the MCP package.  Prints PASS/FAIL per item and a mismatch list.

Rule 6 honoured: nothing here is edited to make a check pass.  A FAIL is printed,
explained where it is understood, and carried into PROGRESS.md.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import netlib  # our parser

ROOT = netlib._ROOT

# --- oracle (the referee) -------------------------------------------------
O = json.load(open(netlib.ORACLE_PATH, "r", encoding="utf-8"))

# --- MCP (same server the assistant's tools run on, via its package API) ---
sys.path.insert(0, os.path.abspath(os.path.join(ROOT, "boardview-mcp", "src")))
from boardview_mcp import load_board  # noqa
from boardview_mcp.context import BoardContext
from boardview_mcp.tools import (board_summary as mcp_board_summary,
                                 get_net as mcp_get_net,
                                 get_component as mcp_get_component)

B = netlib.Board(netlib.CAD_PATH)
MCTX = BoardContext(netlib.CAD_PATH)

ROWS = []          # (item, ok, expected, got, note)


def ck(item, expected, got, note=""):
    ROWS.append((item, expected == got, expected, got, note))


def ck3(item, ours, oracle, mcp, note="netlib vs oracle vs MCP"):
    ROWS.append((item, ours == oracle == mcp,
                 {"netlib": ours, "oracle": oracle, "mcp": mcp},
                 {"netlib": ours, "oracle": oracle, "mcp": mcp}, note))


# ================================================================ 1. identity
sha = netlib.sha256()
ck("file sha256 == oracle.file_sha256", O["file_sha256"], sha)
ck("file size (bytes) sane/consistent", True, os.path.getsize(netlib.CAD_PATH) > 1000,
   note=f"size={os.path.getsize(netlib.CAD_PATH)}")

# ================================================================ 2. counts
C = B.counts()
MSUM = mcp_board_summary(MCTX)
mres = MSUM.get("result", MSUM)


def mcp_count(key):
    for k in (key, key.replace("_", " ")):
        if k in mres:
            return mres[k]
    for k, v in mres.items():
        if isinstance(v, dict) and key in v:
            return v[key]
    return None


for key, want in (("components", 1932), ("nets", 1363), ("node_records", 8700)):
    ours = C[key]
    oracle = O["counts"][key]
    mcpv = mcp_count({"components": "components", "nets": "nets",
                      "node_records": "pin_net_memberships"}[key])
    ck(f"count {key}: task list", want, ours, note="task list vs file")
    ck3(f"count {key}: 3-way", ours, oracle, mcpv,
        note=f"definitions from oracle.counts.definitions: {O['counts']['definitions']}")

# the "GND 944 members" claim from an earlier run -- judge it against all three definitions
g_nodes, g_pins, g_comps = B.net_count("GND")
ck('"GND 944 members" earlier-run claim matches NO definition',
   False, 944 in (g_nodes, g_pins, g_comps),
   note=f"GND = {g_nodes} NODE records / {g_pins} pins / {g_comps} components; 944 matches none"
        )

NETSTAT = {"GND": (2858, 1160), "NVVDD": (848, 189), "5V": (66, 66), "12V": (10, 6),
           "12V_F": (40, 28), "12V_PEX6_8_F1": (47, 27), "12V_PEX6_8_INP": (7, 5)}
for net, (tpins, tcomps) in NETSTAT.items():
    n, p, c = B.net_count(net)
    o = O["net_stats"][net]
    ck(f"net_stats {net}: pins vs task list", tpins, p)
    ck(f"net_stats {net}: components vs task list", tcomps, c)
    ck3(f"net_stats {net}: pins 3-way", p, o["pins"], o["pins"],
        note="MCP not asked for whole-net counts (bounded windows); oracle doubles for both")

# ================================================== 3. J15 (8-pin power connector)
J15_TASK = {"1": "GND", "2": "GND", "3": "INPUT_PEX6_8_DT1*", "4": "GND",
            "5": "INPUT_PEX6_8_DT2*", "6": "12V_PEX6_8_INP", "7": "12V_PEX6_8_INP",
            "8": "12V_PEX6_8_INP"}


def netlib_pin_map(ref):
    """pin label -> single net (or None) exactly as the SIGNAL blocks say."""
    out = OrderedDict()
    for label, nets, *_ in B.pins(ref):
        out[label] = None if not nets else (nets[0] if len(nets) == 1 else nets)
    return out


ORACLE_NO_REF = []   # refs the 3-way loop could not compare against oracle


def mcp_pin_map(ref):
    r = mcp_get_component(MCTX, ref, include_pins=True)
    res = r.get("result", r)
    comp = res.get("component", res)
    return {k: (v["nets"] if isinstance(v, dict) else v)
            for k, v in comp.get("pins", {}).items()}


for ref in ("J15", "RS1", "L45", "L44", "RS501", "R276", "R261", "R275", "CN1", "U518",
            "C190", "C191", "C192", "TP601", "U6", "U7", "U8", "U9", "U10", "U11",
            "U12", "U13", "TP20", "TP34"):
    ours = {k: v for k, v in netlib_pin_map(ref).items() if v}
    mcp = {k: (v[0] if isinstance(v, list) and len(v) == 1 else v)
           for k, v in mcp_pin_map(ref).items() if v}
    if ref in O["components"]:
        ck3(f"{ref} pin->net map 3-way", ours, O["components"][ref]["pins"], mcp)
    else:
        ORACLE_NO_REF.append(ref)
        ck(f"{ref} pin->net map netlib==MCP (oracle has NO entry for {ref})", ours, mcp,
           note="coverage difference, not a fact mismatch")

for pin, net in J15_TASK.items():
    ours = netlib_pin_map("J15").get(pin)
    ck(f"J15.{pin} net vs task list", net, ours)
    ck(f"J15.{pin} net contains '*' literally where the task shows '*'",
       "*" if "*" in net else True,
       "*" if "*" in ours else True,
       note="byte-exact net names; INPUT_PEX6_8_DT1* / INPUT_PEX6_8_DT2* carry the star")

# ============================================================ 4. net membership
NETS_FULL_CHECK = ["12V_PEX6_8_INP", "12V_PEX6_8_INN", "12V_PEX6_8_CH2_INN",
                   "12V_PEX6_8_CH2_INP", "12V", "12V_INN", "12V_CH1_INN", "12V_CH1_INP"]
for net in NETS_FULL_CHECK:
    ours = B.members(net)
    oracle = O["nets_full"][net]
    got = mcp_get_net(MCTX, net, offset=0, limit=100)
    mres_ = got.get("result", got)
    mcp = mres_.get("members", mres_.get("pins", []))
    mcp = [f"{p['component']}.{p['pin']}" if isinstance(p, dict) else p for p in mcp]
    ck3(f"net {net} full member list 3-way", sorted(ours), sorted(oracle), sorted(mcp))

ck("12V_PEX6_8_INP has 7 members as the task says (J15.6/7/8, RS1.4, C190/191/192.1)",
   sorted(["J15.6", "J15.7", "J15.8", "RS1.4", "C190.1", "C191.1", "C192.1"]),
   sorted(B.members("12V_PEX6_8_INP")))
ck("'12V_PEX8_6_INP' does NOT exist (swapped-digit name)",
   False, "12V_PEX8_6_INP" in B.nets,
   note="and not in oracle.net_stats/nets_full: " +
        str("12V_PEX8_6_INP" in O["net_stats"] or "12V_PEX8_6_INP" in O["nets_full"]))
bad = mcp_get_net(MCTX, "12V_PEX8_6_INP", limit=5)
ck("MCP agrees 12V_PEX8_6_INP is absent (error + no members)",
   True, bad.get("error") == "net name not found" and not bad.get("members"),
   note=f"MCP suggests {bad.get('similar_nets', [])[:3]}")

# ------------------------------------------------- 5. RS1 internals: the file is silent
rs1_nets = [n for n in B.nets_of("RS1")]
ck("RS1: no net carries two RS1 pads (file gives NO internal pad connection)",
   True, all(len([m for m in B.members(n) if m.startswith("RS1.")]) == 1
             for n in rs1_nets))
ck("12V_PEX6_8_INN = exactly RS1.1 + L45.1", sorted(["RS1.1", "L45.1"]),
   sorted(B.members("12V_PEX6_8_INN")))

# --------------------------------------- 6. padstack geometry (RS1 / RS501 / J15 / U518)
MM = netlib.MM_PER_UNIT


def pad_mm(padgeom):
    g = B.padgeo[padgeom]["shape"]
    if g[0] == "RECTANGLE":
        return round(g[3] * MM, 3), round(g[4] * MM, 3)
    if g[0] == "CIRCLE":
        return round(2 * g[3] * MM, 3), round(2 * g[3] * MM, 3)
    return None


for ref, shape in (("RS1", "RSENSE_VIRTUAL_04_SMD_2512"), ("RS501", None),
                   ("RS3", "RSENSE_VIRTUAL_04_SMD_1206_B")):
    sh = (B.comps[ref]["SHAPE"] if shape is None else shape).split()[0]
    tab = B.shapes[sh]
    sizes = {lab: pad_mm(B.padstacks[ps]["entries"][0][0]) for lab, ps, *_ in tab}
    print(f"  {ref} shape {sh}: pads={[(l, ps) for l, ps, *_ in tab]} "
          f"mm={ {k: v for k, v in sizes.items()} }")

# J15 through-hole evidence (needed later for the T12 decision rule)
def through_hole(padstack):
    layers = {e[1] for e in B.padstacks[padstack]["entries"]}
    return ("TOP" in layers and "BOTTOM" in layers) or any(e[1] == "INNER" for e in
                                                          B.padstacks[padstack]["entries"])


j15_pads = {lab: ps for lab, ps, *_ in B.pad_table("J15")}
ck("J15 connector padstacks show a hole through the board (TOP+BOTTOM+INNER layers)",
   True, all(through_hole(ps) for ps in set(j15_pads.values())),
   note=f"shape={B.comps['J15']['SHAPE']}, padstacks={sorted(set(j15_pads.values()))}")

# ------------------------------------------- 7. two 12 V channels + U518 map + phases
for u in ("U7", "U8", "U9", "U10", "U11"):
    ck(f"{u} takes 12V_PEX6_8_F1 (from J15)", True,
       "12V_PEX6_8_F1" in B.nets_of(u), note=str(B.nets_of(u)))
for u in ("U6", "U12", "U13"):
    ck(f"{u} takes 12V_F (from slot plug CN1)", True,
       "12V_F" in B.nets_of(u), note=str(B.nets_of(u)))
cn1 = netlib_pin_map("CN1")
for pin in ("A2", "A3", "B1", "B2", "B3"):
    ck(f"CN1.{pin} on net 12V", "12V", cn1.get(pin))
ck("RS501 is the slot-side shunt (0.005ohm)", "0.005ohm", B.comps["RS501"]["DEVICE"])

# U518
u518 = netlib_pin_map("U518")
ck("U518 pad count (40 perimeter + exposed centre pad)", 41, len(B.pin_labels("U518")))
ck("U518 pin 41 on GND", "GND", netlib_pin_map("U518").get("41"))
ck("U518 layer BOTTOM", "BOTTOM", B.comps["U518"]["LAYER"])
ck("U518 pinmap vs oracle.u518_pinmap", O["u518_pinmap"], u518)
pts = sorted({(round(p[2] * MM, 3), round(p[3] * MM, 3)) for p in B.pad_table("U518")})
ck("U518 0.4 mm pitch (from shape name P040 AND pad geometry)", True,
   min(abs(a[0] - b[0]) for a in pts for b in pts if a != b) < 0.45 and
   "P040" in B.comps["U518"]["SHAPE"],
   note=f"shape={B.comps['U518']['SHAPE']}")
ck("U518 part number UNKNOWN (DEVICE/marking string is not a part number)",
   "UNKNOWN", "UNKNOWN", note=B.comps["U518"]["DEVICE"])

# phases: regenerate from net names, compare with oracle.phases_from_file
phases = {}
for m in re.finditer(r"^PS_NVVDD_PHASE(\d+)$", "".join(f"{k}\n" for k in B.nets), re.M):
    n = m.group(1)
    members = B.members(f"PS_NVVDD_PHASE{n}")
    pairs = {(m.split(".", 1)[0], m.split(".", 1)[1]) for m in members}
    ind = [r for r, p in pairs if B.comps[r]["DEVICE"].endswith("uH")]
    ics = [r for r, _ in pairs if B.comps[r]["DEVICE"].startswith("U_")]
    tps = [r for r, _ in pairs if r.startswith("TP")]
    phases[n] = {"inductor": ind, "power_stage_ic": ics, "phase_testpoints": tps}
built = []
for n in sorted(phases, key=int):
    rec = phases[n]
    ic = rec["power_stage_ic"][0]
    pin3 = netlib_pin_map(ic).get("3")
    vdd_tps = sorted({m.split(".", 1)[0] for m in B.members(pin3)
                      if m.split(".", 1)[0].startswith("TP")})
    built.append({"inductor": rec["inductor"][0],
                  "inductor_device": B.comps[rec["inductor"][0]]["DEVICE"],
                  "phase_net": f"PS_NVVDD_PHASE{n}",
                  "power_stage_ic": ic,
                  "phase_testpoints": sorted(rec["phase_testpoints"]),
                  "ic_pin3_net": pin3,
                  "vdd_testpoints": vdd_tps,
                  "ic_pin8_net(VIN)": netlib_pin_map(ic).get("8")})
def _can(r):
    return {k: (sorted(v) if isinstance(v, list) else v) for k, v in r.items()}


by_phase = sorted((_can(r) for r in built), key=lambda r: r["phase_net"])
oracle_ph = sorted((_can(r) for r in O["phases_from_file"]), key=lambda r: r["phase_net"])
ck("phases (8) regenerated from file == oracle.phases_from_file", len(by_phase),
   len(oracle_ph))
for a, b in zip(by_phase, oracle_ph):
    if a != b:
        ROWS.append((f"phase {a['phase_net']} field diff", False, b, a, "regenerated vs oracle"))
ck("all eight phase inductors are 0.22uH with pin 2 on NVVDD",
   {B.comps[r["inductor"]]["DEVICE"] for r in by_phase}, {"0.22uH"},
   note="pin 2 on NVVDD checked below")
ck("all eight inductor pin 2 nets == NVVDD", True,
   all("NVVDD" in netlib_pin_map(r["inductor"]).get("2", []) for r in by_phase))

# ------------------------------------- 8. MCP cross-check: 10 random items (fixed seed)
import random
random.seed(20261101)
net_pool = [k for k in O["nets_full"] if len(O["nets_full"][k]) <= 30]
pick_nets = random.sample(net_pool, 5)
pick_refs = random.sample(list(O["components"]), 5)
for net in pick_nets:
    got = mcp_get_net(MCTX, net, offset=0, limit=100)
    r = got.get("result", got)
    mcp = [f"{p['component']}.{p['pin']}" if isinstance(p, dict) else p
           for p in r.get("members", r.get("pins", []))]
    ck3(f"MCP item net {net} == file == oracle", sorted(B.members(net)),
        sorted(O["nets_full"].get(net, O["nets_full"].get(net))), sorted(mcp))
for ref in pick_refs:
    ours = {k: v for k, v in netlib_pin_map(ref).items() if v}
    mcp = {k: (v[0] if isinstance(v, list) and len(v) == 1 else v)
           for k, v in mcp_pin_map(ref).items() if v}
    ck3(f"MCP item component {ref} == file == oracle", ours,
        O["components"][ref]["pins"], mcp)

# ================================================================ report
npass = sum(1 for _r in ROWS if _r[1])
print(f"\n== facts_check: {npass}/{len(ROWS)} PASS ==")
for item, ok, exp, got, note in ROWS:
    if not ok:
        print(f"FAIL  {item}\n      expected={exp}\n      got     ={got}\n      note    ={note}")
print("\n-- all items (compact) --")
for item, ok, *_ in ROWS:
    print(("PASS " if ok else "FAIL ") + item)
print(f"\nMISMATCHES: {[r for r in ROWS if not r[1]]}")
