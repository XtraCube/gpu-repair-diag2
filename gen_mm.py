"""gen_mm.py - generate mm_tests.json: the borrowed MILLIOHM meter pass.

Nothing is written by hand: probes, nets, distances, part classes and quoted values all
come from the .cad through netlib.py; the expectation text comes from mm_rules.py (the
Stage 3 extensions of R1-R9) on top of rules.py, which is not edited.

Run order: MM0 rows (meter baseline B0, same-net distance ladder, a 0-ohm reference)
must come before any comparison row, because every milliohm row is read as
"reading minus B0".
"""
import json
import re
from collections import Counter

import netlib
import rules
import mm_rules as mm
import gen_tests as GT

B = GT.B
BR = GT.BR
ORACLE = json.load(open(netlib.ORACLE_PATH, encoding="utf-8"))
def _phase_idx(net):
    m = re.search(r"PH(ASE)?(\d+)", net)
    if not m:
        raise SystemExit(f"phase_net {net} has no phase index")
    return int(m.group(2))


PHASES = {_phase_idx(e["phase_net"]): e for e in ORACLE["phases_from_file"]}
if len(PHASES) != 8:
    raise SystemExit("oracle.phases_from_file does not give 8 distinct PH<n> phases")
MM_TESTS = []
NOTES = []


def cls_list(want):
    """Refs whose class our own classify() gives, computed from the file."""
    out = []
    for ref in B.comps:
        if netlib.classify(ref, B) == want:
            out.append(ref)
    return sorted(out)


def dev(ref):
    return netlib.device_of(ref, B)


def pins2(ref):
    """Pad labels of a part when it has exactly two pads (a clean two-terminal body)."""
    labels = sorted(str(r[0]) for r in B.pins(ref))
    return labels if len(labels) == 2 else None


def two_pad(cls):
    return [r for r in cls_list(cls) if pins2(r)]


def emit_mm(group, tid, purpose, hyp, a, b, rule, expected, sus, lim, nxt, mode, risk,
            off_card=False, extra_fact=""):
    ra, rb = f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}"
    if tid in {t["id"] for t in MM_TESTS}:
        raise SystemExit(f"duplicate mm id {tid}")
    rec = {
        "id": tid, "group": group, "purpose": purpose, "hypotheses": hyp,
        "probe_a": GT.probe_text(*a) if not off_card else a[0],
        "probe_b": GT.probe_text(*b) if not off_card else b[0],
        "probe_a_ref": ra if not off_card else None,
        "probe_b_ref": rb if not off_card else None,
        "net_a": (None if off_card else (GT.pin_net(ra) or [None])[0]),
        "net_b": (None if off_card else (GT.pin_net(rb) or [None])[0]),
        "rule": rule,
        "expected": (expected + " " + extra_fact).strip(),
        "suspicious_if": sus, "limits": lim, "next_if_suspicious": nxt,
        "mode": mode, "risk": risk,
        "distance_mm": GT.dist_mm(a, b) if not off_card else None,
        "meter": mm.MM_TAG, "off_card": off_card,
    }
    if not off_card:
        if rule in ("MM-R2", "MM-R9"):
            r = GT.route(a, b)
            if r and r.get("found"):
                rec["known_ohms"] = r["known_ohms"]
                rec["unknown_dcr_parts"] = r["unknown_dcr_parts"]
                rec["route_parts"] = r["parts"]
                rec["bridges_used"] = r["bridges_used"]
        elif rule.endswith("-body"):
            cls = netlib.classify(a[0], B)
            rec["known_ohms"] = (netlib.dcr_ohms(a[0], B) if cls in ("res0", "res") else None)
            rec["unknown_dcr_parts"] = ([a[0]] if cls in ("ind", "ferrite", "shunt") else [])
            rec["route_parts"] = [a[0]]
            rec["bridges_used"] = []
            if cls in ("cap",):
                rec["known_ohms"] = None
    MM_TESTS.append(rec)


# ---------------------------------------------------------------- MM0 meter calibration
def mm0():
    off = ("off-card: touch the two probe tips together on the bench, never on a pad", "x")
    emit_mm("MM0", "MM0-BASE-B0", "meter baseline B0: probe tip to probe tip OFF the card",
            "the meter's own lead/probe contribution, which every later milliohm row must subtract",
            off, off, "MM-R0", mm.mm_baseline_row(),
            "B0 itself differs between the start and the end of the session: then the "
            "comparisons in this pass are invalid, redo the ladder",
            mm.mm_r5(), "record B0 at the start and again at the end; if it moved, redo the pass",
            mm.mm_mode_qual(), "safe: nothing touches the card in this row", off_card=True)
    emit_mm("MM0", "MM0-PROBE-FOOTPRINT", "probe footprint at one clean joint: both probes side by side on one pad",
            "how much a joint's own contact resistance can add, bounded by measurement",
            ("TP601", "1"), ("TP601", "1"), "MM-R5", mm.mm_probe_limit_row(),
            "two probes on one pad already read high - that sets the floor for joint rows",
            mm.mm_r5(), "repeat on 2-3 clean joints of the same kind before comparing rows",
            mm.mm_mode_qual(), "safe: probes on one pad only")
    NOTES.append("MM0: B0 first, then the ladder, then a 0-ohm reference; comparisons only after that")

    for net, pred in (("GND", lambda m: m.split(".")[0].startswith("TP")),
                      ("12V_PEX6_8_INP", lambda m: m.split(".")[0].startswith("C"))):
        mem = sorted(m for m in B.members(net) if pred(m))
        pairs = []
        for i, x in enumerate(mem):
            for y in mem[i + 1:]:
                d = GT.dist_mm(tuple(x.split(".")), tuple(y.split(".")))
                if d is not None:
                    pairs.append((d, x, y))
        if not pairs:
            NOTES.append(f"MM0: net `{net}` gives no resolvable same-net pair distance - ladder skipped")
            continue
        pairs.sort()
        NOTES.append(f"MM0: net `{net}`: {len(mem)} members matched, {len(pairs)} resolvable pairs; "
                     f"ladder uses the shortest, middle and longest span")
        for tag, (d, x, y) in zip(("short", "middle", "long"),
                                  (pairs[0], pairs[len(pairs) // 2], pairs[-1])):
            emit_mm("MM0", f"MM0-LADDER-{net}-{tag}",
                    f"same-net ladder point on net `{net}` at {d} mm (file geometry): "
                    f"{x} vs {y} - the measured reference at this span",
                    "the solder path on this net; the meter's own probe baseline",
                    tuple(x.split(".")), tuple(y.split(".")), "MM-R0-ladder",
                    mm.mm_ladder_row(x, y, net, d),
                    "this ladder point flickers: a pad or joint under a probe is bad, or the "
                    "probe slipped",
                    mm.mm_r5(), "use it as the reference for rows at a similar span; "
                    "inspect under magnification rather than reworking",
                    mm.mm_mode_qual(), "safe: card flat and fully supported")

    # CN1 slot plug: adjacent finger pairs on one net, so the chain covers every finger
    mem = sorted((m for m in B.members("12V") if m.split(".")[0] == "CN1"),
                 key=lambda m: (B.comps["CN1"]["PLACE"].split()[1], m))
    used_fingers = set()
    prev = None
    for m in mem:
        if prev is not None:
            d = GT.dist_mm(tuple(prev.split(".")), tuple(m.split(".")))
            if d is not None:
                used_fingers.add(prev); used_fingers.add(m)
                emit_mm("MM0", f"MM0-LADDER-12V-{prev.split('.')[1]}-{m.split('.')[1]}",
                        f"same-net ladder point on net `12V` at {d} mm (file geometry): "
                        f"{prev} vs {m} - the measured reference at this span",
                        "the slot-plug solder path; the meter's own probe baseline",
                        tuple(prev.split(".")), tuple(m.split(".")), "MM-R0-ladder",
                        mm.mm_ladder_row(prev, m, "12V", d),
                        "this ladder point flickers: a finger joint or a pad under a probe is bad, "
                        "or the probe slipped",
                        mm.mm_r5(), "use it as the reference for rows at a similar span; "
                        "inspect under magnification rather than reworking",
                        mm.mm_mode_qual(), "safe: card flat and fully supported; gold finger touched lightly, never scratched")
        prev = m
    NOTES.append(f"MM0: CN1 finger chain covers {len(used_fingers)} of "
                 f"{len({m.split('.')[1] for m in mem})} fingers on `12V`")

    zero = [r for r in two_pad("res0")]
    NOTES.append(f"MM0: {len(zero)} clean two-pad parts the file states as 0 ohm; first three used")
    for ref in zero[:3]:
        p1, p2 = pins2(ref)
        emit_mm("MM0", f"MM0-ZERO-{ref}.{p1}-{ref}.{p2}",
                f"0-ohm reference: cross {ref} end to end (its DEVICE text in the file states 0 ohm)",
                "the part's own DCR as the file states it; contact resistance at the two pads",
                (ref, p1), (ref, p2), "MM-R2-body",
                mm.mm_cross_body(ref, "res0", dev(ref), None)
                + " Subtract B0: what remains is what this part and these two contacts add. "
                "This row sets the floor for the joint rows that follow.",
                "a clearly higher reading than B0 at a part the file calls 0 ohm: one of the two "
                "joints under the probes is the question - magnification, not reworking",
                mm.mm_r5(), "use it as the subtraction reference for MM1-MM4 rows",
                mm.mm_mode_qual(), "safe: probes on passive pads only")


# ---------------------------------------------------------------- MM1 input joints (four-wire)
def mm1():
    caps = GT.members("12V_PEX6_8_INP", classes=("cap",))[:2]
    for pin in ("6", "7", "8"):
        for c in caps:
            a, b = ("J15", pin), c
            cc = f"{c[0]}.{c[1]}"
            emit_mm("MM1", f"MM1-J15.{pin}-{c[0]}.{c[1]}",
                    f"J15 pin {pin} tail to {c} pad (file: both on net `12V_PEX6_8_INP`), four-wire",
                    "a J15 pin joint; a pad destroyed on the card; the boardview/card match",
                    a, b, "MM-R1",
                    mm.mm_r1(f"J15.{pin}", cc, "12V_PEX6_8_INP", GT.dist_mm(a, b),
                             "MM0-LADDER-12V_PEX6_8_INP rows"),
                    rules.suspicious_if("R1"), mm.mm_r5(),
                    "magnification on that pin's joint; do not touch solder on the reading alone",
                    mm.mm_mode_qual(), "safe: card flat and fully supported; connector body may be moved very gently")
    for a, b, why in ((("RS1", "4"), ("J15", "7"), "12V_PEX6_8_INP"),
                      (("RS1", "1"), ("L45", "1"), "12V_PEX6_8_INN")):
        emit_mm("MM1", f"MM1-{a[0]}.{a[1]}-{b[0]}.{b[1]}",
                f"shunt pad to the next part on net {why} (file: same net), four-wire",
                f"the {why} joints; the shunt's own seating",
                a, b, "MM-R1",
                mm.mm_r1(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", why, GT.dist_mm(a, b), None)
                + mm.mm_shunt_note(dev("RS1")),
                rules.suspicious_if("R1"), mm.mm_r5(),
                "magnification on both joints named in this row",
                mm.mm_mode_qual(), "safe: probes on a shunt pad and a passive pad")


# ---------------------------------------------------------------- MM2 whole input chain
def mm2():
    for pin in ("6", "7", "8"):
        a, b = ("J15", pin), ("L45", "2")
        r = GT.route(a, b)
        if not r or not r.get("found"):
            raise SystemExit("MM2: no route from J15 pin to L45.2 - file facts and rule disagree")
        emit_mm("MM2", f"MM2-J15.{pin}-L45.2",
                "full input chain, four-wire: connector tail to the filter side of the path "
                "(crosses the RS1 bridge entry and L45)",
                "an input joint anywhere on the chain; a via or trace defect between them; "
                "the RS1 bridge pairing assumption",
                a, b, "MM-R2", mm.mm_r2(r, B) + mm.mm_shunt_note(dev("RS1"))
                + " IMPORTANT: an open reading here can come from RS1, L45, a via or a trace - "
                "it does not name the J15 pin, so it is not by itself a reason to touch anything.",
                rules.suspicious_if("R2", r), mm.mm_r5(),
                "narrow the fault with the shorter MM1 rows before deciding anything",
                mm.mm_mode_qual(), "safe: probes on a connector tail and an inductor pad")


# ---------------------------------------------------------------- MM3 shunts and control arms
def mm3():
    for ref in ("RS1", "RS501"):
        if ref not in BR:
            NOTES.append(f"MM3: no bridge entry for {ref} in bridges.json - skipped, not invented")
            continue
        ent = BR[ref]
        x, y = ent["pads"]
        a, b = (ref, x), (ref, y)
        r = GT.route(a, b)
        exp = rules.r9(ent) + mm.mm_shunt_note(dev(ref))
        if r and r.get("found"):
            exp = exp + " " + mm.mm_r2(r, B)
        emit_mm("MM3", f"MM3-{ref}.{x}-{ref}.{y}",
                f"across the bridge entry for {ref} (pads {x} and {y}, status {ent['status']}), "
                "four-wire, to test whether the pairing assumption holds at milliohm level",
                f"this shunt's seating; the {ref} bridge pairing ({ent['status']}); "
                "a broken joint on either side",
                a, b, "MM-R9", exp,
                "OPEN across a bridged shunt: either a joint is broken or this bridge entry is "
                "the wrong pairing - name which one you suspect, then use the arm rows below",
                mm.mm_r5(), "then the arm rows for this shunt",
                mm.mm_mode_qual(), "safe: probes on the two pads of one shunt")
    for ra, pa, rb, pb, why in (("RS1", "3", "R276", "1", "the 49.9 ohm arm (file DEVICE)"),
                                ("RS1", "3", "R261", "2", "the 68.1k arm (file DEVICE)"),
                                ("RS1", "2", "R275", "1", "the 0 ohm arm (file DEVICE)")):
        a, b = (ra, pa), (rb, pb)
        r = GT.route(a, b)
        if not r or not r.get("found"):
            raise SystemExit(f"MM3: no route for arm {ra}.{pa}-{rb}.{pb}")
        emit_mm("MM3", f"MM3-{ra}.{pa}-{rb}.{pb}",
                f"control arm, four-wire: {ra} pad to the part the file puts on its other side "
                f"({why}); with this meter the arm becomes a number instead of connected/open",
                "a control arm of the shunt pair; a broken sense joint; the shunt pairing",
                a, b, "MM-R2", mm.mm_r2(r, B), rules.suspicious_if("R2", r), mm.mm_r5(),
                "magnification on the shunt pad and on that part's joint",
                mm.mm_mode_qual(), "safe: probes on a shunt pad and a resistor pad")


# ---------------------------------------------------------------- MM4 per-phase control links
def mm4():
    pat = re.compile(r"PS_NVVDD.*PH(\d+)")
    per = {i: [] for i in range(1, 9)}
    for ref in two_pad("res0"):
        p = pins2(ref)
        na, nb = GT.pin_net(f"{ref}.{p[0]}"), GT.pin_net(f"{ref}.{p[1]}")
        ia = {int(m.group(1)) for n in na for m in [pat.search(n)] if m}
        ib = {int(m.group(1)) for n in nb for m in [pat.search(n)] if m}
        for i in sorted(ia & ib):
            per[i].append((ref, p, sorted(set(na) | set(nb))))
    used = 0
    for idx in sorted(PHASES):
        info = PHASES[idx]
        rows = per.get(idx) or []
        if not rows:
            NOTES.append(f"MM4: phase {idx} has no clean two-pad 0-ohm part joining two of its "
                         "own PS_NVVDD nets - skipped, nothing invented")
            continue
        ref, p, nets = rows[0]
        used += 1
        a, b = (ref, p[0]), (ref, p[1])
        loc = (f"phase {idx} in the file: power-stage IC {info['power_stage_ic']}, inductor "
               f"{info['inductor']} (its DEVICE text reads {info['inductor_device']} - a uH value, "
               "which is never an ohm value and is never used as one), test points "
               f"{info['phase_testpoints']} and {info['vdd_testpoints']}")
        emit_mm("MM4", f"MM4-PH{idx}-{ref}.{p[0]}-{ref}.{p[1]}",
                f"phase {idx} control link, four-wire across a part the file states as 0 ohm "
                f"(nets {nets}); {loc}",
                f"phase {idx}'s control links; a bad 0-ohm link; the residue side near U518",
                a, b, "MM-R2-body",
                mm.mm_cross_body(ref, "res0", dev(ref), None)
                + " Subtract B0; the file states this part as 0 ohm, so what is left should be "
                "small. A clearly larger value points at one of the two joints under the probes.",
                "a stable high value across a 0-ohm link in a phase: magnification on both joints",
                mm.mm_r5(), "compare with the other phases' rows; never solder as an experiment",
                mm.mm_mode_qual(), "safe: probes on passive pads")
    NOTES.append(f"MM4: phases with a usable 0-ohm link: {used}/8")


# ---------------------------------------------------------------- MM5 bodies
def mm5():
    caps = []
    for r in two_pad("cap"):
        p1, p2 = pins2(r)
        ns = set(GT.pin_net(f"{r}.{p1}")) | set(GT.pin_net(f"{r}.{p2}"))
        if len(ns) >= 2 and any(n.startswith(("PS_NVVDD", "12V_PEX", "NVVDD")) for n in ns):
            caps.append(r)
    NOTES.append(f"MM5: {len(caps)} clean two-pad capacitors sit across a PS_NVVDD or 12V_PEX net "
                 "divide; first six used")
    for ref in caps[:6]:
        p1, p2 = pins2(ref)
        a, b = (ref, p1), (ref, p2)
        r = GT.route(a, b)
        emit_mm("MM5", f"MM5-CAP-{ref}.{p1}-{ref}.{p2}",
                f"cross {ref}'s own body: probes on its two pads, which the file puts on "
                f"{GT.pin_net(f'{ref}.{p1}')} and {GT.pin_net(f'{ref}.{p2}')}",
                "solder bridging a capacitor body where the file says the nets are divided "
                "(a possible earlier rework signature, UNPROVEN); a pad destroyed on the card",
                a, b, "MM-R4-body", mm.mm_cross_body(ref, "cap", dev(ref),
                                                     r if r and r.get("found") else None),
                "a finite stable reading across the body: solder bridges the divide, or the model "
                "misses a path - magnification, and no cleaning with any tool",
                mm.mm_r5(), "compare with the neighbouring capacitors on the same nets",
                mm.mm_mode_qual(), "safe: probes on the two pads of one capacitor, no force")
    fer = two_pad("ferrite")
    NOTES.append(f"MM5: {len(ferr_count())} ferrite-class parts total; {len(fer)} are clean two-pad "
                 "beads used for a cross-body reading (finite reading expected, DCR UNKNOWN)")
    for ref in fer[:4]:
        p1, p2 = pins2(ref)
        a, b = (ref, p1), (ref, p2)
        emit_mm("MM5", f"MM5-FER-{ref}.{p1}-{ref}.{p2}",
                f"cross {ref}'s own bead (a ferrite is conductive; its DCR is UNKNOWN in the model)",
                "a cracked or missing bead; short-solder in a vias channel",
                a, b, "MM-R8-body", mm.mm_cross_body(ref, "ferrite", dev(ref), None),
                "clearly higher than the neighbouring beads of the same kind: the bead or its "
                "channel is the question - magnification only",
                mm.mm_r5(), "compare with the other bead rows before concluding anything",
                mm.mm_mode_qual(), "safe: probes on the bead's two pads")
    inds = [PHASES[i]["inductor"] for i in sorted(PHASES)]
    for ref in inds:
        p = pins2(ref)
        if not p:
            continue
        a, b = (ref, p[0]), (ref, p[1])
        emit_mm("MM5", f"MM5-IND-{ref}.{p[0]}-{ref}.{p[1]}",
                f"cross {ref}'s own body (power inductor; the file writes its value in uH, which "
                "is never an ohm value and is never used as one)",
                f"phase {ref}'s own seating; a bad inductor joint",
                a, b, "MM-R8-body", mm.mm_cross_body(ref, "ind", dev(ref), None),
                "far above the ladder baseline at a similar span: the joints at the inductor's "
                "through-holes - magnification, no heating",
                mm.mm_r5(), "compare with the other inductor rows",
                mm.mm_mode_qual(), "safe: probes on the inductor's pads, no force")


def ferr_count():
    return [r for r in B.comps if netlib.classify(r, B) == "ferrite"]


# ---------------------------------------------------------------- MM6 rails (no thresholds)
def mm6():
    for net in ("NVVDD", "12V_PEX6_8_INP", "12V_PEX6_8_F1", "12V", "12V_F", "5V"):
        pool = [m for m in B.members(net) if m.split(".")[0].startswith(("C", "TP"))]
        if not pool:
            raise SystemExit(f"MM6: no capacitor or test-point member on net {net}")
        a = tuple(pool[0].split("."))
        b = ("TP601", "1")
        emit_mm("MM6", f"MM6-RAIL-{net.replace('/', '_').replace(' ', '_')}",
                f"rail-to-ground reference: net {net} at a passive pad on it "
                f"(file: {net} vs GND at {b[0]}.{b[1]}); net {net} has {len(B.members(net))} members",
                "the rails' joints; a capacitor that is not where the file says; an IC junction",
                a, b, "MM-R7", mm.mm_rail_note() + " " + mm.mm_no_such_meter(),
                "the same point changes a lot between repeats: probe placement, not a fault",
                mm.mm_r5(), "compare each point with itself across repeats, never with another "
                "board; a powered rail check needs the lab fixture only",
                mm.mm_mode_qual(), "safe: unpowered; rails are read, never driven")


# ---------------------------------------------------------------- MM7 the U518 residue side
def mm7():
    nets = {}
    for pin in range(21, 31):
        n = GT.pin_net(f"U518.{pin}")
        if n:
            nets[pin] = n[0]
    NOTES.append("MM7: U518 pins 21-29 map to " + ", ".join(
        f"pin {p} -> {n}" for p, n in sorted(nets.items())))
    pool = {}
    for pin, net in nets.items():
        pool[pin] = [m for m in GT.members(net, classes=("cap", "res", "res0", "ferrite", "ind", "shunt"))
                     if m[0] != "U518"]
    prev = None
    made = 0
    for pin in sorted(nets):
        if not pool[pin]:
            continue
        m = pool[pin][0]
        if prev and pool.get(prev):
            a, b = pool[prev][0], m
            r = GT.route(a, b)
            if GT.same(a, b):
                rule, exp = "MM-R1", mm.mm_r1(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}",
                                              GT.pin_net(a)[0], GT.dist_mm(a, b), None)
            elif r and r.get("found"):
                rule, exp = "MM-R2", mm.mm_r2(r, B)
            else:
                rule, exp = "MM-R3", rules.R3_SENTENCE + " " + mm.MM_TAG
            made += 1
            emit_mm("MM7", f"MM7-ADJ-{prev}-{pin}",
                    f"adjacent nets on the residue side: U518 pin {prev}'s net to pin {pin}'s net "
                    "(topology observation, exploratory baseline, no pass/fail)",
                    "leakage or a poor joint on the residue side; an earlier owner's rework "
                    "(UNPROVEN, not a soldering claim)",
                    a, b, rule, exp,
                    "a stable difference against the ladder rows on the same nets - exploratory "
                    "only, no pass/fail here",
                    mm.mm_r5() + " Needs fine needle probes; the pads here are about 1 mm apart; "
                    "skip a row if you cannot land cleanly on one pad.",
                    "record it as an exploratory baseline; magnification if it looks odd; "
                    "keep the post-cleaning state as the first electrical baseline and keep it",
                    mm.mm_mode_qual(), "safe: probes on passive pads near U518, no force, no heat")
        prev = pin
    NOTES.append(f"MM7: {made} adjacent-net pairs emitted")


# ---------------------------------------------------------------- MM8 gentle repeats
def mm8():
    caps = GT.members("12V_PEX6_8_INP", classes=("cap",))
    cc = f"{caps[0][0]}.{caps[0][1]}"
    for pin in ("6", "7", "8"):
        a, b = ("J15", pin), caps[0]
        emit_mm("MM8", f"MM8-REP-J15.{pin}-{caps[0][0]}",
                f"repeat the MM1 row for J15 pin {pin} ten times, four-wire, watching for flicker",
                "a joint that reads fine at rest but moves under load or board flex",
                a, b, "MM-R1",
                mm.mm_r1(f"J15.{pin}", caps[0], "12V_PEX6_8_INP", GT.dist_mm(a, b),
                         "MM0-LADDER-12V_PEX6_8_INP rows")
                + " Keep the card fully supported and flat. A fault that only appears under load "
                "or flex can pass every static test here.",
                "flicker or a reading that changes between touches - record it; do not chase it "
                "with any tool",
                mm.mm_r5(), "note the pattern, then stop: this pass is static only",
                "four-wire, repeat 10x while the J15 connector BODY is moved very gently "
                "(no force, no board flex, no pressing any SMD part)",
                GT.RISK_REPEAT)


def main():
    for fn in (mm0, mm1, mm2, mm3, mm4, mm5, mm6, mm7, mm8):
        fn()
    with open("mm_tests.json", "w", encoding="utf-8") as f:
        json.dump(MM_TESTS, f, indent=1, ensure_ascii=False)
    print("mm tests:", len(MM_TESTS))
    print("groups:", dict(Counter(t["group"] for t in MM_TESTS)))
    print("rules:", dict(Counter(t["rule"] for t in MM_TESTS)))
    print("ids unique:", len({t["id"] for t in MM_TESTS}) == len(MM_TESTS))
    for n in NOTES:
        print("NOTE:", n)


if __name__ == "__main__":
    main()
