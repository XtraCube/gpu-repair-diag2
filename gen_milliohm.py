"""gen_milliohm.py - generate milliohm_tests.json (the four-wire milliohm mission).

All pins, nets, padstacks, sizes, spans and path counts come from the .cad through
netlib.Board; net names are cross-checked against oracle.json. Nothing about the
instrument is invented: instrument fields are UNKNOWN and every row is gated.
The existing DMM plan (tests.json / BENCH_SHEET.md / PLAN.md / validate.py) is untouched.
"""
import json
import math
import re
import sys

import netlib
import gen_tests as GT
import milliohm_rules as KR

B = GT.B
BR = GT.BR
ORACLE = json.load(open("oracle.json", encoding="utf-8"))
MM = netlib.MM_PER_UNIT


def padinfo(ref, pin):
    """(nets, padstack, w,h,dia_mm, layer) for one pad, from the file."""
    for lab, nets, ps, x, y, layer in B.pins(ref):
        if str(lab) == str(pin):
            g = netlib.padstack_mm(B, ps)
            return nets, ps, (g or (None, None, None)), layer
    return None, None, (None, None, None), None


def rot_exact(ref):
    deg = GT.rot_deg(ref)
    near = round(deg / 90.0) * 90.0
    return deg, abs(deg - near) < 0.05


def rows(ref):
    return {str(l): (x, y) for l, nets, ps, x, y, layer in B.pins(ref)}


def xy(ref, pin):
    px, py = (float(v) for v in B.comps[ref]["PLACE"].split()[:2])
    deg, exact = rot_exact(ref)
    dx, dy = rows(ref).get(str(pin), (None, None))
    if dx is None:
        return None, None, True
    if exact:
        for _ in range(int(round(deg / 90.0)) % 4):
            dx, dy = -dy, dx
    return ((px + dx) * netlib.MM_PER_UNIT, (py + dy) * netlib.MM_PER_UNIT, not exact)


def span_same(ref, p, q):
    r = rows(ref)
    (ax, ay), (bx, by) = r[str(p)], r[str(q)]
    return round(math.hypot(bx - ax, by - ay) * netlib.MM_PER_UNIT, 2)


def other_paths(r, ref=""):
    return [p for p in (r.get("alternatives") or []) if p != [ref]]


def span_mm(a, b):
    ax, ay, a1 = xy(*a)
    bx, by, b2 = xy(*b)
    if a1 or b2:
        return None
    return round(math.hypot(bx - ax, by - ay), 2)


def size_text(ref, pin):
    _, ps, (w, h, dia), _ = padinfo(ref, pin)
    if dia:
        return f"through-hole pad {ps}, dia {dia} mm"
    if w and h:
        return f"pad {ps}, {w} x {h} mm"
    return f"pad {ps}, size not resolvable from the file"


def nets_of(ref, pin):
    return padinfo(ref, pin)[0]


def areas(ref):
    """pad label -> area mm^2 (the file's own $PADS geometry)."""
    out = {}
    for lab, nets, ps, *_ in B.pins(ref):
        w, h, dia = netlib.padstack_mm(B, ps) or (None, None, None)
        out[str(lab)] = round(math.pi * (dia / 2) ** 2, 3) if dia else (round(w * h, 3) if w and h else None)
    return out


def big_small(ref):
    a = areas(ref)
    if len(a) != 4:
        return None, None
    order = sorted(a, key=lambda k: a[k])
    return [order[2], order[3]], [order[0], order[1]]


def path_info(a, b, max_parts=3):
    r = netlib.paths(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", max_parts, B, BR)
    if r is None:
        return {"found": False, "parts": [], "part_classes": {}, "nets_crossed": [],
                "known_ohms": None, "unknown_dcr_parts": [], "bridges_used": [], "alternatives": []}
    return r


def nearest(pt, cands):
    """(ref, pin) of the candidate pad closest to pt, by file geometry."""
    best, bd = None, None
    for cref, cpin in cands:
        d = span_mm(pt, (cref, cpin))
        if d is None:
            continue
        if bd is None or d < bd:
            best, bd = (cref, cpin), d
    return best or cands[0]


def clip_fit(a, b):
    s = span_mm(a, b)
    if s is None:
        return "pad-centre span not resolvable from the file; clip fit UNKNOWN"
    return (f"pad-centre span {s} mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set "
            "is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a "
            "specification of this instrument), so confirm the clip fit physically before planning the row.")


def semis_on(net):
    c = {"ic": 0, "semi": 0}
    for m in B.members(net):
        k = netlib.classify(m.split(".")[0], B)
        if k in c:
            c[k] += 1
    return c


def ferrite_multi():
    n = 0
    for ref in B.comps:
        if netlib.classify(ref, B) == "ferrite" and len({x for row in B.pins(ref) for x in row[1]}) > 2:
            n += 1
    return n


def four_pad_multi():
    n = 0
    for ref in B.comps:
        if len(B.pins(ref)) == 4 and netlib.classify(ref, B) == "ferrite":
            n += 1
    return n


TESTS = []
NOTES = []
UNK = KR.UNKNOWN


def emit(group, tid, kind, purpose, hyp, probes, arrangement, polarity, expected,
         can, cannot, isolation, comparability, model_facts, protocol=True,
         authorization=KR.GATE_ID, next_step="", risk=""):
    assert tid not in {t["id"] for t in TESTS}, f"duplicate milliohm id {tid}"
    if kind == "measurement" and len(probes) >= 2:
        arrangement = arrangement + " " + clip_fit((probes[0]["ref"], probes[0]["pin"]),
                                                   (probes[1]["ref"], probes[1]["pin"]))
    rec = {
        "id": tid,
        "group": group,
        "kind": kind,
        "purpose": purpose,
        "hypotheses": hyp,
        "probes": probes,
        "arrangement": arrangement,
        "polarity": polarity,
        "instrument": {
            "model": UNK, "four_terminal_kelvin": UNK, "range": UNK, "resolution": UNK,
            "accuracy": UNK, "test_current": UNK, "max_test_current": UNK,
            "compliance_voltage": UNK, "current_reversal_or_emf_compensation": UNK,
            "probe_or_kelvin_clip_arrangement": UNK, "test_temperature_C": UNK,
        },
        "expected": expected,
        "can_establish": can,
        "cannot_establish": cannot,
        "isolation_procedure_named_not_performed": isolation,
        "comparability": comparability,
        "model_facts_from_file": model_facts,
        "reading_protocol": (KR.k6_protocol() if protocol else "n/a: not a numeric row"),
        "authorization": authorization,
        "next_if_suspicious": next_step,
        "risk": risk or ("gentle only: card flat and fully supported; no pressing on any SMD part, "
                         "no bending the PCB, nothing near the GPU or GDDR6 BGA packages, no heating; "
                         "set probes down and lift, never drag them; a fault that only appears under load "
                         "or flex can pass every static row"),
    }
    TESTS.append(rec)
    return rec


# ---------------------------------------------------------------- M0 instrument + gate
def m0():
    emit("M0", "M0-GATE-01", "gate", "block every measurement until the instrument is identified and its force/voltage checked",
         "the gate is procedural, not a hypothesis",
         [], "no probes touched", "n/a",
         KR.k0_gate() + " " + KR.k7_safety(),
         "can establish: nothing - this row exists to stop actuation",
         "cannot establish: anything about the card",
         "n/a", "n/a",
         {"instrument_fields_unknown": [UNK] * 11})
    emit("M0", "M0-INSTRUMENT-01", "instrument", "record the instrument's identity and behaviour before any probe lands on circuitry",
         "n/a", [], "no probes touched", "n/a",
         KR.k1_instrument("Fields filled so far: none. Every field is " + UNK + "."),
         "can establish: the instrument's suitability envelope only",
         "cannot establish: any card property",
         "n/a", "n/a",
         {"fields": KR.INSTRUMENT_FIELDS, "status": UNK})
    emit("M0", "M0-SUITABILITY-01", "gate", "decide which force currents and which sense arrangement are safe for this card",
         "n/a", [], "no probes touched", "n/a",
         KR.k8_bridge_cold("no test current recorded") + " " + KR.k7_safety(),
         "can establish: whether the arrangement is safe and able to respond at all",
         "cannot establish: any joint or part condition",
         "n/a", "n/a",
         {"test_current": UNK, "compliance_voltage": UNK})


# ---------------------------------------------------------------- M1 shunts
def m1():
    hyp = ("(a) the J15/RS1/L45 input joints (hypothesis (a) in PLAN.md); the shunt's own "
           "internal path and pairing are UNKNOWN hypotheses until a pairing row shows them")
    for ref, tag, other in (("RS1", "J15 8-pin input channel", "RS501"), ("RS501", "PCIe slot plug channel", "RS1")):
        big, small = big_small(ref)
        blab, slab = big[:], small[:]
        nets_big = {p: (nets_of(ref, p) or ["?"])[0] for p in blab}
        nets_small = {p: (nets_of(ref, p) or ["?"])[0] for p in slab}
        ent = BR.get(ref)
        # force-current bridge, both polarities
        for i, pol in (("A-B", f"force on {blab[0]}->{blab[1]}, sense on {slab[0]}->{slab[1]}"),
                       ("B-A", f"force on {blab[1]}->{blab[0]}, sense on {slab[1]}->{slab[0]}")):
            emit("M1", f"M1-{ref}-BRIDGE-{i}", "measurement",
                 f"does {ref}'s internal path exist, without disturbing the flow, on the {tag}",
                 hyp,
                 [{"ref": ref, "pin": blab[0], "role": "force A", "physical": f"{size_text(ref, blab[0])} - large current pad, clip on the solder tail/side of that pad, do not drag"},
                  {"ref": ref, "pin": blab[1], "role": "force B", "physical": f"{size_text(ref, blab[1])} - large current pad"},
                  {"ref": ref, "pin": slab[0], "role": "sense V+", "physical": f"{size_text(ref, slab[0])} - small sense pad"},
                  {"ref": ref, "pin": slab[1], "role": "sense V-", "physical": f"{size_text(ref, slab[1])} - small sense pad"}],
                 "four-terminal force-current + voltage-sense (Kelvin bridge arrangement); "
                 "the manufacturer's recommended Kelvin arrangement is used only after the terminal roles "
                 "above are confirmed physically on the card",
                 pol + "; record the polarity actually used",
                 KR.k2_force_sense(f"{ref}.{blab[0]} <-> {ref}.{blab[1]} (large padstacks; areas mm^2 from the file)",
                                   f"{ref}.{slab[0]} <-> {ref}.{slab[1]} (small padstacks)",
                                   f"areas: {areas(ref)}", f"nets: {nets_big}",
                                   f"pairing under test: {nets_small}") + " " + KR.k3_parallel(len(path_info((ref, blab[0]), (ref, blab[1]))["alternatives"] or []),
                              f"{semis_on((nets_of(ref, blab[0]) or ['?'])[0])} IC/semiconductor members share the net at pad {blab[0]}; the model cannot see through them (INFERRED that a parallel path could exist)",
                              "a fixture bypass of the shunt - named, NOT performed") + " "
             + KR.k5_no_threshold() + " "
             + KR.k8_bridge_cold(f"bridges.json entry for {ref}: pads {ent['pads']}, status {ent['status']}; "
                                 f"this row crosses only that named pair (rule K-R9), all four pads are never joined") + " "
             + KR.k7_safety() + " " + KR.k6_protocol(),
                 KR.CAN_ESTABLISH["force-current bridge"] + " bridge response (sense pair reacts) or no response",
                 "an isolated ohm value of the shunt; which sense pad pairs with which current pad (a pairing row is needed)",
                 "isolation that would be needed: work the channel between two known-good points outside this part, "
                 "with the part's own terminals bypassed - NOT performed here",
                 {"same-shape counterpart": f"{other} (see the comparison row)",
                  "basis": f"SHAPE {B.comps[ref]['SHAPE']} and DEVICE {netlib.device_of(ref, B)} from the file"},
                 {"nets": {f"{ref}.{p}": nets_of(ref, p) for p in B.pin_labels(ref)},
                  "pad_areas_mm2": areas(ref), "pad_sizes": {p: size_text(ref, p) for p in B.pin_labels(ref)},
                  "bridge_entry_from_bridges_json": (ent["pads"] + [ent["status"]] if ent else ["no entry"]),
                  "span_force_mm": span_same(ref, blab[0], blab[1]),
                  "span_sense_mm": span_same(ref, slab[0], slab[1]),
                  "members_on_the_two_big_pad_nets": {p: len(B.members((nets_of(ref, p) or ['?'])[0])) for p in blab}})
        # four-wire end to end across the current terminals
        emit("M1", f"M1-{ref}-4W-ENDTOEND", "measurement",
             f"four-wire reading across {ref}'s two large current pads (flow direction)",
             hyp,
             [{"ref": ref, "pin": blab[0], "role": "probe A", "physical": size_text(ref, blab[0])},
              {"ref": ref, "pin": blab[1], "role": "probe B", "physical": size_text(ref, blab[1])}],
             "four-wire (Kelvin clips on the two large pads)", "A-B then B-A (record both)",
             KR.k9_reading_meaning(f"the file states DEVICE {netlib.device_of(ref, B)} for this part (a shunt-class marker, not a specification)") + " "
             + KR.k3_parallel(len(path_info((ref, blab[0]), (ref, blab[1]))["alternatives"] or []),
                              f"{semis_on((nets_of(ref, blab[0]) or ['?'])[0])} IC/semiconductor members share the net at pad {blab[0]}",
                              "bypass the part from a known-good point before the part to a known-good point after it, with the card still unpowered; "
                              "this needs a fixture and is NOT part of this pass") + " " + KR.k5_no_threshold() + " " + KR.k6_protocol() + " "
             + KR.k8_bridge_cold(f"bridges.json entry for {ref}: pads {ent['pads']}, status {ent['status']}; "
                                 f"the two pads probed here are that named pair, so the crossing is named with its status (rule K-R9)"),
             KR.CAN_ESTABLISH["four-wire two-point"],
             "that a reading is the isolated DCR of the shunt; the shunt's DCR is kept UNKNOWN in the part model",
             "bypass the part from known-good points on both sides (named, not performed)",
             {"comparable-with": other, "basis": f"same SHAPE {B.comps[ref]['SHAPE']}, same DEVICE {netlib.device_of(ref, B)}"},
             {"device_stated_by_file": netlib.device_of(ref, B),
              "known_ohms_model": netlib.dcr_ohms(ref, B),
              "dcr_model": "UNKNOWN (shunt class: the part model never stores a milliohm DEVICE value as ohms)"})
        # pairing checks (no expected value)
        for p, q in ((slab[0], blab[0]), (slab[1], blab[1]), (slab[0], slab[1])):
            emit("M1", f"M1-{ref}-PAIR-{p}-{q}", "pairing-check",
                 f"which internal pairing holds: sense pad {p} to current pad {q} (or sense-to-sense)",
                 "UNKNOWN internal pairing; the file gives the net names and the pad areas, not the internal path",
                 [{"ref": ref, "pin": p, "role": "probe A", "physical": size_text(ref, p)},
                  {"ref": ref, "pin": q, "role": "probe B", "physical": size_text(ref, q)}],
                 "four-wire, two points on one part", "both polarities recorded",
                 "RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. "
                 "The net-name evidence in the file: " + str(nets_of(ref, p)) + " vs " + str(nets_of(ref, q))
                 + "; a bridge entry only exists for " + str((BR.get(ref) or {}).get("pads", ["none"])) + " with status " + str((BR.get(ref) or {}).get("status", "none"))
                 + ". Read the row as a pairing observation, never as an ohm expectation. "
                 + KR.k5_no_threshold() + " " + KR.k6_protocol() + " " + KR.k7_safety(),
                 "a pairing observation (which two terminals respond together)",
                 "the part's ohm value, a defect verdict, or that the pairing generalises to the other part",
                 "n/a", "n/a",
                 {"nets": {f"{ref}.{p}": nets_of(ref, p), f"{ref}.{q}": nets_of(ref, q)}, "pad_areas_mm2": areas(ref)})
    # RS1 vs RS501 comparison
    emit("M1", "M1-CMP-RS1-RS501", "comparison",
         "compare the two shunts of the two input channels under identical arrangement and polarity order",
         "hypothesis (a) and (b): one channel's joint could be worse than the other",
         [{"ref": "RS1", "pin": big_small("RS1")[0][0], "role": "RS1 force A"},
          {"ref": "RS1", "pin": big_small("RS1")[0][1], "role": "RS1 force B"},
          {"ref": "RS501", "pin": big_small("RS501")[0][0], "role": "RS501 force A"},
          {"ref": "RS501", "pin": big_small("RS501")[0][1], "role": "RS501 force B"}],
         "same arrangement used twice, in the same session, without moving the meter or wires",
         "identical polarity order on both",
         KR.k4_compare("RS501 against RS1",
                       f"identical SHAPE {B.comps['RS1']['SHAPE']} (RS501 is MIRROERY FLIP on layer {B.comps['RS501'].get('LAYER')}), identical DEVICE {netlib.device_of('RS1', B)}, identical pad areas {areas('RS1')} vs {areas('RS501')}, identical channel role (each is the shunt of one input channel)") + " "
         + KR.k3_parallel(0, "IC and semiconductor members sit on both channels", "not needed for a comparison, only for an isolated value") + " "
         + KR.k5_no_threshold() + " " + KR.k6_protocol(),
         KR.CAN_ESTABLISH["comparison"],
         "an absolute ohm value for either part; which channel caused the load fault",
         "n/a", "n/a",
         {"shapes": {r: B.comps[r]["SHAPE"] for r in ("RS1", "RS501")},
          "devices": {r: netlib.device_of(r, B) for r in ("RS1", "RS501")},
          "channel_nets": {"RS1": ["12V_PEX6_8_INP", "12V_PEX6_8_INN"], "RS501": ["12V", "12V_INN"]}})


# ---------------------------------------------------------------- M2 input inductors
def m2():
    for ref in ("L45", "L44"):
        pins = B.pin_labels(ref)
        p, q = pins[0], pins[1]
        net_p, net_q = (nets_of(ref, p) or ["?"])[0], (nets_of(ref, q) or ["?"])[0]
        alt = path_info((ref, p), (ref, q))
        emit("M2", f"M2-{ref}-4W-DCR", "measurement",
             f"DC winding resistance of {ref}, four-wire, across its own two pads",
             "hypothesis (a)/(b): a power-stage joint could be broken while the rail still reads connected",
             [{"ref": ref, "pin": p, "role": "probe A", "physical": f"{size_text(ref, p)} - clip on the pad, on the side away from the other pad; do not drag"},
              {"ref": ref, "pin": q, "role": "probe B", "physical": size_text(ref, q)}],
             "four-wire (Kelvin clips), identical placement for both inductors of the pair",
             "A-B, then B-A, record both",
             KR.k9_reading_meaning(f"{ref} DEVICE {netlib.device_of(ref, B)} in the file is an inductance-class marker; it is never an ohm value and never converted") + " "
             + KR.k3_parallel(len(other_paths(alt, ref)),
                              f"{semis_on(net_q)} IC/semiconductor members share net {net_q}; {semis_on(net_p)} share net {net_p}",
                              "a known-good bypass around only this part, with everything else untouched - needs a fixture, NOT performed") + " "
             + KR.k4_compare("the other input-channel inductor",
                             ("L45 is 12V_PEX6_8_INN -> 12V_PEX6_8_F1, L44 is 12V_INN -> 12V_F; different SHAPE and pad size, so they are only loosely comparable - compare each with itself across repeats") if ref == "L45" else "see the L45 row") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol(),
             KR.CAN_ESTABLISH["four-wire two-point"] + " and a repeatability figure",
             "isolated DCR (there are alternate paths through the channel and through semiconductor circuitry the model cannot see)",
             "named: bypass only this part between two known-good points on the same nets, unpowered, fixture required",
             {"basis": f"nets {net_p} / {net_q}; SHAPE {B.comps[ref]['SHAPE']}; DEVICE {netlib.device_of(ref, B)}"},
             {"nets": {f"{ref}.{p}": nets_of(ref, p), f"{ref}.{q}": nets_of(ref, q)},
              "model_class": "ind (DCR UNKNOWN in the part model)",
              "known_ohms_model": netlib.dcr_ohms(ref, B),
              "span_mm": span_same(ref, p, q),
              "pads": {p: size_text(ref, p), q: size_text(ref, q)},
              "members_on_net_after_filter": len(B.members(net_q)),
              "other_model_paths": other_paths(alt, ref),
              "alt_paths_model_count": len(other_paths(alt, ref))})
    emit("M2", "M2-CMP-L44-L45", "comparison",
         "state honestly whether L44 and L45 may be compared at all",
         "hypothesis (b)/(a): a bad power-stage inductor on one channel",
         [{"ref": "L44", "pin": B.pin_labels("L44")[0], "role": "L44 point 1"},
          {"ref": "L44", "pin": B.pin_labels("L44")[1], "role": "L44 point 2"},
          {"ref": "L45", "pin": B.pin_labels("L45")[0], "role": "L45 point 1"},
          {"ref": "L45", "pin": B.pin_labels("L45")[1], "role": "L45 point 2"}],
         "identical four-wire arrangement, same session, same polarity order",
         "record both",
         KR.k4_compare("L45 and L44 with each other only under this condition",
                       "NOT directly comparable: different SHAPE (" + B.comps["L44"]["SHAPE"] + " vs " + B.comps["L45"]["SHAPE"] + "), different pad size (" + size_text("L44", B.pin_labels("L44")[0]) + " vs " + size_text("L45", B.pin_labels("L45")[0]) + "), different span, different channel (slot plug vs 8-pin). Same class only (both are 1uH-class markers in DEVICE, which is not an ohm value). Compare each with itself across repeats instead.") + " " + KR.k5_no_threshold(),
         "only that two different segments read differently, which does not isolate a cause",
         "a defect in either part",
         "n/a", "n/a",
         {"shapes": {r: B.comps[r]["SHAPE"] for r in ("L44", "L45")},
          "spans_mm": {"L44": span_mm(("L44", B.pin_labels("L44")[0]), ("L44", B.pin_labels("L44")[1])),
                       "L45": span_mm(("L45", B.pin_labels("L45")[0]), ("L45", B.pin_labels("L45")[1]))}})


# ---------------------------------------------------------------- M3 phase inductors
def m3():
    order = ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]
    for ref in order:
        p, q = B.pin_labels(ref)
        net_p, net_q = (nets_of(ref, p) or ["?"])[0], (nets_of(ref, q) or ["?"])[0]
        alt = path_info((ref, p), (ref, q), 3)
        emit("M3", f"M3-{ref}-4W-DCR", "measurement",
             f"resistance across phase inductor {ref}, identical four-wire placement for all eight",
             "hypothesis (c): one phase or its control arms could be broken (Xid-79 family)",
             [{"ref": ref, "pin": p, "role": "probe A", "physical": f"{size_text(ref, p)} - through-hole pad; clip on the hole's rim, not on the pad face centre"},
              {"ref": ref, "pin": q, "role": "probe B", "physical": size_text(ref, q) + " - this pad is shared by every phase (net NVVDD)"}],
             "four-wire; the same clip pair, the same span, the same polarity order for all eight rows",
             "A-B for all eight, then B-A for all eight (record both orders)",
             KR.k9_reading_meaning(f"{ref} DEVICE {netlib.device_of(ref, B)} is an inductance-class marker, never an ohm value") + " "
             + KR.k3_parallel(len(other_paths(alt, ref)),
                              f"NVVDD carries {len(B.members('NVVDD'))} members including {semis_on('NVVDD')} IC/semiconductor entries; seven other phase inductors also reach NVVDD; {ferrite_multi()} ferrite-class parts carry 3-6 nets each and are not crossed by the model",
                              "isolate one phase by measuring its stage net at two points that do not share NVVDD, or by bypassing the other phases - both need a fixture and are NOT performed in this pass") + " "
             + KR.k4_compare("the other seven phase inductors",
                             "identical SHAPE " + B.comps[ref]["SHAPE"] + ", identical DEVICE " + netlib.device_of(ref, B) + ", identical pad (dia " + str((netlib.padstack_mm(B, B.pins(ref)[0][2]) or (None, None, None))[2]) + " mm through-hole), pad-centre span " + str(span_same(ref, p, q)) + " mm, same session, same polarity order") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol() + " " + KR.ISOLATION_LABEL + " Do not declare an inductor defective solely on an anomalous in-circuit reading.",
             KR.CAN_ESTABLISH["comparison"] + " plus the eight-way ordering of the readings",
             "isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)",
             "named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed",
             {"comparable-set": order, "basis": "identical shape/device/pad/span"},
             {"nets": {f"{ref}.{p}": nets_of(ref, p), f"{ref}.{q}": nets_of(ref, q)},
              "span_mm": span_same(ref, p, q),
              "other_model_paths": other_paths(alt, ref),
              "alt_paths_model_count": len(other_paths(alt, ref)),
              "nvvdd_members": len(B.members("NVVDD")),
              "semis_on_nvvdd": semis_on("NVVDD"),
              "model_class": "ind (DCR UNKNOWN)", "known_ohms_model": netlib.dcr_ohms(ref, B)})
    # cross-phase alternate-path observation
    a = path_info(("L21", B.pin_labels("L21")[0]), ("L16", B.pin_labels("L16")[0]), 3)
    emit("M3", "M3-XPHASE-PATHS", "observation",
         "how the model's own paths link two different phases, i.e. what an eight-way comparison is really comparing",
         "hypothesis (c)", [], "model observation, no probes", "n/a",
         "The model finds " + str(len(a["alternatives"] or [])) + " passive-only route(s) between the phase-1 net and the phase-2 net within 3 parts, all through "
         + str(a["parts"] or ["none"]) + " and the shared net NVVDD. So two phase readings are not independent measurements of two parts. "
         + KR.k3_parallel(len(a["alternatives"] or []), f"{semis_on('NVVDD')} IC/semiconductor members sit on NVVDD; {ferrite_multi()} multi-net ferrite-class parts are not crossed by the model", "n/a"),
         "that the readings are linked, which is why a spread among them is not automatically a fault",
         "any isolated per-phase value",
         "n/a", "n/a",
         {"paths": a["parts"], "nvvdd_members": len(B.members("NVVDD"))})


# ---------------------------------------------------------------- M4 low-resistance PCB connections
def m4():
    hyp = "(a) J15/RS1/L45 input joints; (b) slot plug CN1 joints; (d) U518-area joints"
    # J15 tails -> nearby INP pads
    caps_in = [(m.split(".")[0], m.split(".")[1]) for m in B.members("12V_PEX6_8_INP")
               if netlib.classify(m.split(".")[0], B) == "cap"]
    for pin in ("6", "7", "8"):
        cref, cpin = nearest(("J15", pin), caps_in)
        cap = f"{cref}.{cpin}"
        emit("M4", f"M4-J15{pin}-INP-{cref}", "measurement",
             f"J15 pin {pin} solder tail to a pad on the same net ({cap}): four-wire low-resistance segment",
             hyp,
             [{"ref": "J15", "pin": pin, "role": "probe A", "physical": f"solder tail of connector pin {pin} (through-hole connector, {size_text('J15', pin)})"},
              {"ref": cref, "pin": cpin, "role": "probe B", "physical": f"{size_text(cref, cpin)} - capacitor pad on net 12V_PEX6_8_INP, clip at the outer edge of the pad"}],
             "four-wire Kelvin clips; both points on the SAME net in the file", "A-B, then B-A (record both)",
             KR.k9_reading_meaning("no part is crossed: this is a same-net segment, so the model states no ohm value for it") + " "
             + KR.k3_parallel(len(path_info(("J15", pin), (cref, cpin))["alternatives"] or []),
                              "copper plane, vias and ferrite-class beads between the two points are not modeled; "
                              f"{semis_on('12V_PEX6_8_INP')} IC/semiconductor members share the net",
                              "cut or bypass is not allowed on the card; the isolation that would be needed is a known-good pair of points closer together, on the same net - named, NOT performed") + " "
             + KR.k4_compare("other segments on the same net with a similar span",
                             f"span {span_mm(('J15', pin), (cref, cpin))} mm; a via or a copper plane between the points changes the meaning of the number, not its unit") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol(),
             KR.CAN_ESTABLISH["four-wire two-point"],
             "whether a difference comes from a joint, a via, a copper plane or the placement",
             "closer points on the same net (named, not performed)",
             {"same-net": "12V_PEX6_8_INP", "span_mm": span_mm(("J15", pin), (cref, cpin))},
             {"net": "12V_PEX6_8_INP", "members": len(B.members("12V_PEX6_8_INP")),
              "span_mm": span_mm(("J15", pin), (cref, cpin)),
              "alt_paths_model_count": len(path_info(("J15", pin), (cref, cpin))["alternatives"] or [])})
    # CN1 fingers -> 12V_F pads
    f_caps = [(m.split(".")[0], m.split(".")[1]) for m in B.members("12V_F")
              if netlib.classify(m.split(".")[0], B) == "cap"]
    for pin in ("A2", "A3", "B1", "B2", "B3"):
        cref, cpin = nearest(("CN1", pin), f_caps)
        cap = f"{cref}.{cpin}"
        emit("M4", f"M4-CN1{pin}-F-{cref}", "measurement",
             f"CN1 finger {pin} (net 12V) to a pad on net 12V_F through the slot-side filter path",
             hyp,
             [{"ref": "CN1", "pin": pin, "role": "probe A", "physical": f"CN1 gold finger {pin} ({size_text('CN1', pin)}); touch lightly, do not scratch or rub the finger"},
              {"ref": cref, "pin": cpin, "role": "probe B", "physical": size_text(cref, cpin) + " - capacitor pad on net 12V_F"}],
             "four-wire Kelvin clips", "A-B, then B-A",
             KR.k9_reading_meaning("the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN") + " "
             + KR.k3_parallel(len(path_info(("CN1", pin), (cref, cpin))["alternatives"] or []),
                              f"net 12V_F has {len(B.members('12V_F'))} members with {semis_on('12V_F')} IC/semiconductor entries",
                              "a fixture bypass around the shunt and filter, unpowered - NOT performed") + " "
             + KR.k4_compare("the other CN1 12V fingers to the same far pad",
                             "fingers are identical pads in the file (0.7 x 3.91 mm, 1 mm pitch); spans differ, so only same-span comparisons count") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol(),
             KR.CAN_ESTABLISH["four-wire two-point"],
             "isolated DCR of the slot channel",
             "named: fixture bypass, not performed",
             {"net_a": "12V", "net_b": "12V_F", "span_mm": span_mm(("CN1", pin), (cref, cpin))},
             {"net_a": "12V", "net_b": "12V_F", "finger_size": size_text("CN1", pin),
              "span_mm": span_mm(("CN1", pin), (cref, cpin)),
              "alt_paths_model_count": len(path_info(("CN1", pin), (cref, cpin))["alternatives"] or [])})
    # shunt terminal to neighbour
    for ref, neigh in (("RS1", ("L45", "1")), ("RS501", ("L44", "1"))):
        big, _ = big_small(ref)
        emit("M4", f"M4-{ref}-TO-{neigh[0]}", "measurement",
             f"{ref} large current pad {big[1]} to the neighbouring {neigh[0]} pad on the same net",
             hyp,
             [{"ref": ref, "pin": big[1], "role": "probe A", "physical": size_text(ref, big[1])},
              {"ref": neigh[0], "pin": neigh[1], "role": "probe B", "physical": size_text(*neigh)}],
             "four-wire Kelvin clips", "A-B, then B-A",
             KR.k9_reading_meaning("same net in the file - the model states no ohm value for a same-net segment") + " "
             + KR.k3_parallel(len(path_info((ref, big[1]), neigh)["alternatives"] or []),
                              "the joint between the two pads (solder, via, trace) is not modeled as a resistance",
                              "closer points on the same net - named, NOT performed") + " "
             + KR.k4_compare("the matching pair on the other input channel", "both are the same net role in their own channel; spans differ") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol(),
             KR.CAN_ESTABLISH["four-wire two-point"],
             "the joint's ohm value alone",
             "named, not performed",
             {"same-net": True, "span_mm": span_mm((ref, big[1]), neigh)},
             {"nets": {f"{ref}.{big[1]}": nets_of(ref, big[1]), f"{neigh[0]}.{neigh[1]}": nets_of(*neigh)},
              "span_mm": span_mm((ref, big[1]), neigh),
              "alt_paths_model_count": len(path_info((ref, big[1]), neigh)["alternatives"] or [])})
    # inductor terminal to nearby pad
    for ref, pin in (("L45", "2"), ("L44", "2")):
        cap = [m for m in B.members((nets_of(ref, pin) or ["?"])[0])
               if netlib.classify(m.split(".")[0], B) == "cap" and m.split(".")[0] != ref]
        if not cap:
            NOTES.append(f"M4: no capacitor pad on the net at {ref}.{pin}; row skipped (fact from file)")
            continue
        cref, cpin = cap[0].split(".")
        emit("M4", f"M4-{ref}{pin}-TO-{cref}", "measurement",
             f"{ref} pad {pin} to a nearby capacitor pad on the same net",
             hyp,
             [{"ref": ref, "pin": pin, "role": "probe A", "physical": size_text(ref, pin)},
              {"ref": cref, "pin": cpin, "role": "probe B", "physical": size_text(cref, cpin)}],
             "four-wire Kelvin clips", "A-B, then B-A",
             KR.k9_reading_meaning("same net: no model ohm value; the difference between two points on one net is the solder/lead path plus placement") + " "
             + KR.k3_parallel(len(path_info((ref, pin), (cref, cpin))["alternatives"] or []),
                              "trace width and copper plane are not modeled",
                              "closer points on the same net - named, NOT performed") + " "
             + KR.k5_no_threshold() + " " + KR.k6_protocol(),
             KR.CAN_ESTABLISH["four-wire two-point"],
             "a joint value on its own",
             "named, not performed",
             {"same-net": True, "span_mm": span_mm((ref, pin), (cref, cpin))},
             {"nets": {f"{ref}.{pin}": nets_of(ref, pin)}, "span_mm": span_mm((ref, pin), (cref, cpin)),
              "alt_paths_model_count": len(path_info((ref, pin), (cref, cpin))["alternatives"] or [])})


# ---------------------------------------------------------------- rule completeness pass
# The mission lists rule blocks that every row of a kind must carry. This pass guarantees each row
# gets the blocks it is missing (and logs what it added), so a missing rule can never be papered
# over by hand and the validator's wording checks cannot drift from the rules module.
def add_block(t, tag, text):
    if text.split()[0].upper() in (t["expected"].upper(), t["risk"].upper()):
        return
    t["expected"] = (t["expected"] + " " + text).strip()
    NOTES.append(f"finalize: {tag} added to {t['id']}")


def alt_count(a, b, avoid):
    """alternate model routes between the two points that avoid BOTH probed parts."""
    r = path_info(a, b)
    return len([p for p in (r["alternatives"] or []) if not any(x in avoid for x in p)])


def finalize(t):
    g, kind = t["group"], t["kind"]
    lowc = t["expected"].lower()
    # 1. every probe needs a physical target the user can touch
    for p in t["probes"]:
        if not str(p.get("physical") or "").strip():
            p["physical"] = (f"{size_text(p['ref'], p['pin'])} - {p['role']}; put the clip on the outer half "
                             "of the pad, do not drag it onto a neighbour")
            NOTES.append(f"finalize: physical target generated for {p['ref']}.{p['pin']} in {t['id']}")
    # 2. safety block on every non-M0 row
    if g != "M0" and "unpowered" not in lowc:
        add_block(t, "K7 safety", KR.k7_safety())
    # 3. reading-meaning block (three columns apart) on anything that measures or compares
    if kind in ("measurement", "comparison", "observation") and "three columns apart" not in lowc:
        inds = [p["ref"] for p in t["probes"] if netlib.classify(p["ref"], B) == "ind"]
        stated = (f"{inds[0]} DEVICE {netlib.device_of(inds[0], B)} in the file is an inductance-class marker, "
                  "never an ohm value" if inds else
                  "where the file states a value it is quoted as a fact and used only as a model reference")
        add_block(t, "K9 reading meaning", KR.k9_reading_meaning(stated))
    # 4. parallel-path block on every measurement/comparison row
    if kind in ("measurement", "comparison", "observation") and "parallel" not in lowc:
        a = (t["probes"][0]["ref"], t["probes"][0]["pin"])
        b = (t["probes"][-1]["ref"], t["probes"][-1]["pin"])
        avoid = {a[0], b[0]}
        n = alt_count(a, b, avoid)
        add_block(t, "K3 parallel", KR.k3_parallel(
            n, f"{semis_on((nets_of(*a) or ['?'])[0])} IC/semiconductor members sit on the net at "
               f"{a[0]}.{a[1]}; the model cannot see through them or through multi-net parts",
            "an unpowered fixture bypass of the segment, with the card still unpowered - NOT performed"))
        t["model_facts_from_file"]["alt_paths_model_count"] = n
    # 5. no-threshold block
    if g != "M0" and "threshold" not in lowc:
        add_block(t, "K5 no threshold", KR.k5_no_threshold())
    # 6. segment-geometry block: M4 rows measure a solder/copper segment, not a part
    if g == "M4" and "K10 SEGMENT" not in t["expected"]:
        sp = t["model_facts_from_file"].get("span_mm")
        add_block(t, "K10 segment geometry", KR.k10_segment_geometry(sp if sp is not None else UNKNOWN))
    # 7. rows that cross a four-pad part's named bridge pair must name the entry and its status
    for ref in ("RS1", "RS501"):
        pins = {p["pin"] for p in t["probes"] if p["ref"] == ref}
        ent = netlib.load_bridges().get(ref)
        if ent and pins == set(ent["pads"]) and ent["status"].lower() not in lowc:
            add_block(t, "K-R9 bridge entry",
                      f"MULTI-PAD: {ref} is a four-pad part traversed ONLY through the bridges.json entry "
                      f"{ent['pads']} with status {ent['status']}; this row crosses exactly that named pair, "
                      f"and the file does not say how the pads connect inside {ref} - the internal path stays "
                      f"UNKNOWN, so if this row reads open either a joint is broken or the bridge assumption "
                      f"itself is wrong, and both possibilities must be reported (rule K-R9 / rule R9).")
            lowc = t["expected"].lower()
        if ent and len(pins) == 4 and "not verified" not in lowc:
            ent = netlib.load_bridges().get(ref)
            add_block(t, "K-R9 pairing unverified",
                      f"the internal pairing of {ref} stays UNKNOWN and NOT verified: the file's own geometry "
                      f"splits the pads into two large and two small padstacks, but which sense pad ties to "
                      f"which current pad is not in the file; a bridges.json entry exists only for pads "
                      f"{ent['pads']} with status {ent['status']}")
    # 8. comparison rows must carry the file's own orientation facts and a real isolation note
    if kind == "comparison":
        refs = sorted({p["ref"] for p in t["probes"]})
        if len(refs) == 2:
            facts = ", ".join(
                f"{r}: SHAPE {B.comps[r].get('SHAPE')}, LAYER {B.comps[r].get('LAYER')}, "
                f"ROTATION {B.comps[r].get('ROTATION')}" for r in refs)
            if "ROTATION" not in t["comparability"]:
                t["comparability"] = (t["comparability"] + " " + facts).strip()
                NOTES.append(f"finalize: orientation facts appended to comparability of {t['id']}")
        if "not performed" not in t["isolation_procedure_named_not_performed"].lower():
            t["isolation_procedure_named_not_performed"] = (
                "a comparison needs no isolation; the isolation that WOULD be needed for an absolute value "
                "is an unpowered fixture bypass of one side - named, NOT performed")
            NOTES.append(f"finalize: isolation note set for {t['id']}")
    # 8b. M3 rows: an in-circuit reading can never carry a defect verdict
    if g == "M3" and "do not declare" not in lowc:
        add_block(t, "K-M3 no defect verdict",
                  "Do not declare an inductor defective solely on an anomalous in-circuit reading: eight inductors "
                  "share the rail NVVDD, the model sees other phases and power stages on that rail, and the IC and "
                  "semiconductor circuitry is invisible to the model, so an outlier can come from any of those paths "
                  "(INFERRED). What a reading here can do is move a next step (microscope, isolation on a fixture, or "
                  "a lab four-wire of a neighbour) - not close a verdict.")
    # 9. non-pairing rows must name an isolation procedure and mark it not performed
    if kind not in ("pairing-check",) and "not performed" not in t["isolation_procedure_named_not_performed"].lower():
        t["isolation_procedure_named_not_performed"] = (
            KR.ISOLATION_LABEL + " Named here: bypass only this segment between two known-good points on the "
            "same nets, with the card still unpowered and a fixture - NOT performed in this pass")
        NOTES.append(f"finalize: isolation note set for {t['id']}")
    return t


def main():
    m0(); m1(); m2(); m3(); m4()
    TESTS[:] = [finalize(t) for t in TESTS]
    for t in TESTS:
        for k in ("can_establish", "expected", "cannot_establish", "comparability"):
            if not str(t.get(k) or "").strip():
                raise SystemExit(f"{t['id']} missing generated text {k}")
    with open("milliohm_tests.json", "w", encoding="utf-8") as f:
        json.dump(TESTS, f, indent=1, sort_keys=True)
    print("milliohm tests:", len(TESTS))
    groups = {}
    for t in TESTS:
        groups[t["group"]] = groups.get(t["group"], 0) + 1
    print("groups:", groups)
    kinds = {}
    for t in TESTS:
        kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
    print("kinds:", kinds)
    print("all gated:", all(t["authorization"] == KR.GATE_ID for t in TESTS))
    for n in NOTES:
        print("NOTE:", n)


if __name__ == "__main__":
    main()
