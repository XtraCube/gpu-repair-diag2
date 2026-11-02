"""gen_tests.py — Stage 4: generate tests.json from the file, never by hand.

Every `expected` string is produced by rules.py (Stage 3, rules R1-R9). Every probe pair
comes from the .cad's membership lists; each probe's physical description comes from the
.cad's padstack geometry. Ground state for all tests: card out of the PC, unplugged,
unpowered.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter

import netlib
import rules

B = netlib.Board(netlib.CAD_PATH)
BR = netlib.load_bridges()
TESTS: list[dict] = []
NOTES: list[str] = []

PROBEABLE = {"res0", "res", "ind", "ferrite", "cap", "testpoint"}
LABEL = {"connector": "connector {r} pin {p} solder tail", "testpoint": "lab test point {r} pad {p}",
         "cap": "capacitor {r} pad {p}", "ind": "inductor {r} pad {p}",
         "ferrite": "ferrite bead {r} pad {p}", "res": "resistor {r} pad {p}",
         "res0": "0-ohm part {r} pad {p}", "shunt": "shunt body pad {p} of {r}",
         "ic": "IC {r} pin {p} (NOT a passive pad)", "semi": "semiconductor {r} pin {p} (NOT a passive pad)"}

RISK_REPEAT = ("gentle only: allowed - very gentle movement of the J15 connector BODY while a continuity "
               "test runs. not allowed - pressing any SMD part, bending the PCB, working near the GPU or "
               "GDDR6 BGA packages, hair dryers or any heating. If an SMD joint looks suspicious, inspect "
               "it under magnification instead. A fault that only shows under load or board flex may pass "
               "every static test.")
RISK_CN1_REPEAT = ("gentle only, for the slot plug: a repeat here means REPEATED CONTACT ONLY - lift both "
                   "probes and re-place them, at least 10 times, touching the gold finger lightly. There is "
                   "no connector body to move on this row (it is the slot plug itself, not J15). not allowed - "
                   "scratching or rubbing the finger, pressing any SMD part, bending the PCB, working near the "
                   "GPU or GDDR6 BGA packages, hair dryers or any heating. A fault that only shows under "
                   "load or board flex may pass every static test.")


def cls_of(ref):
    return netlib.classify(ref, B)


def rot_deg(ref):
    try:
        return float(B.comps[ref]["ROTATION"])
    except (KeyError, TypeError, ValueError):
        return 0.0


def pad_rows(ref):
    return B.pad_table(ref)


def pad_xy(ref, pin):
    px, py = (float(v) for v in B.comps[ref]["PLACE"].split()[:2])
    approx = False
    for lab, ps, x, y, layer, _ in pad_rows(ref):
        if lab != pin:
            continue
        deg = rot_deg(ref)
        dx, dy = x, y
        if abs(deg % 90.0) < 1e-9:
            for _ in range(int(round(deg / 90.0)) % 4):
                dx, dy = -dy, dx
        else:
            approx = True
        mm = netlib.MM_PER_UNIT
        return ((px + dx) * mm, (py + dy) * mm, approx)
    return None


def dist_mm(a, b):
    pa, pb = pad_xy(*a), pad_xy(*b)
    if not pa or not pb or pa[2] or pb[2]:
        return None
    return round(math.hypot(pa[0] - pb[0], pa[1] - pb[1]), 2)


def padstack_for(ref, pin):
    for lab, ps, *_ in pad_rows(ref):
        if lab == pin:
            return ps
    return None


def size_text(ref, pin):
    ps = padstack_for(ref, pin)
    if not ps:
        return "padstack not resolved"
    res = netlib.padstack_mm(B, ps)
    if not res:
        return "size not resolvable from the $PADS geometry"
    w, h, dia = res
    if w:
        return f"{w}x{h} mm pad"
    if dia:
        return f"{dia} mm dia pad"
    return "size not resolvable from the $PADS geometry"


def hole_text(ref, pin):
    ps = padstack_for(ref, pin)
    if not ps:
        return "hole-or-SMD not determinable from the padstack entry"
    layers = [e[1] for e in B.padstacks.get(ps, {}).get("entries", [])]
    if ("BOTTOM" in layers and "TOP" in layers) or "INNER" in layers:
        return "through-hole pad (barrel-lined, solder on both faces)"
    if "TOP" in layers or "BOTTOM" in layers:
        face = "TOP" if "TOP" in layers else "BOTTOM"
        return f"SMD pad (solder on the {face}-faced side of the part)"
    return "hole-or-SMD not determinable from the padstack entry"


def pitch_text(ref):
    """Nearest-neighbour pad spacing on this part, from the file's $PADS offsets (mm).
    Rotation-invariant in magnitude, so it is safe to quote for the slot fingers."""
    pts = [(float(x), float(y)) for _lab, _ps, x, y, _lay, _ext in pad_rows(ref)]
    best = None
    for i, (ax, ay) in enumerate(pts):
        for bx, by in pts[i + 1:]:
            d = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
            if d > 0 and (best is None or d < best):
                best = d
    return f"{round(best * netlib.MM_PER_UNIT, 3)} mm" if best else "not resolvable"


def pad_role_text(ref, pin):
    """Pad role for a four-pad sense shunt, DERIVED from the file's padstack areas (never typed per
    pin): the two big pads are the current pads, the two small ones the sense pads. Returns None
    when the four areas do not split 2 large / 2 small, i.e. when the file cannot support the claim."""
    rows_ = {lab: ps for lab, ps, *_ in pad_rows(ref)}
    if len(rows_) != 4:
        return None
    area = {}
    dims = {}
    for lab, ps in rows_.items():
        res = netlib.padstack_mm(B, ps)
        w, h, dia = res if res else (None, None, None)
        dims[lab] = (w, h, dia)
        area[lab] = (w * h) if (w and h) else ((3.14159 * dia * dia / 4.0) if dia else 0.0)
    if len(set(area.values())) != 2:
        return None
    big = max(area.values())
    small = min(area.values())
    bigs = [lab for lab, a in area.items() if a == big]
    smalls = [lab for lab, a in area.items() if a == small]
    if len(bigs) != 2 or len(smalls) != 2:
        return None
    if pin in bigs:
        w, h, dia = dims[pin]
        return f"current pad (large, {w:.2f}x{h:.2f} mm)" if w and h else "current pad (large)"
    if pin in smalls:
        w, h, dia = dims[pin]
        return f"sense pad (small, {w:.2f}x{h:.2f} mm)" if w and h else "sense pad (small)"
    return None


def landmark_text(ref, pin):
    """Coordinate-derived location hint for a pad: the nearest connector and the nearest inductor,
    measured from the file's $PLACE coordinates (mm). Nothing here is remembered by hand."""
    p = pad_xy(ref, pin)
    if not p:
        return "location hint not resolvable (pad geometry unresolved)"
    x, y, approx = p
    best = {}
    for r2, comp in B.comps.items():
        if r2 == ref:
            continue
        k = cls_of(r2)
        tag = "connector" if k == "connector" else "inductor" if k == "ind" else None
        if tag is None:
            continue
        px2, py2 = (float(v) * netlib.MM_PER_UNIT for v in comp["PLACE"].split()[:2])
        d = math.hypot(x - px2, y - py2)
        if best.get(tag, (None, 9e9))[1] > d:
            best[tag] = (r2, d)
    if not best:
        return "no landmark resolved"
    parts = [f"nearest {tag} in the file is {r} about {round(d, 1)} mm away"
             for tag, (r, d) in sorted(best.items(), key=lambda kv: kv[1][1])]
    return "; ".join(parts) + (" (pad position approx)" if approx else "")


def probe_text(ref, pin):
    c = cls_of(ref)
    if ref == "CN1":  # the slot plug is a finger, not a solder pad
        return (f"CN1.{pin}: slot gold finger {pin} - touch lightly, do not scratch (a finger is a "
                f"contact surface, not a joint). {size_text(ref, pin)}; pitch {pitch_text(ref)}.")
    label = LABEL.get(c, "pad of {r} pin {p}").format(r=ref, p=pin)
    out = f"{ref}.{pin}: {label}, padstack {padstack_for(ref, pin) or 'unresolved'}, {size_text(ref, pin)}, {hole_text(ref, pin)}"
    role = pad_role_text(ref, pin) if c == "shunt" else None
    if role:
        out += f" - this is the {role} of shunt {ref}; {landmark_text(ref, pin)}."
    ps = padstack_for(ref, pin)
    if c in ("ic", "semi") or ps == "PAD_PSM_022X065R_SM_PM":
        out += ". These pins sit on 0.400 mm centres: DO NOT probe them (rule R6); use the pad of a nearby passive on the same net, or make the test lab-only."
    return out


def members(net, classes=None, exclude=()):
    out = []
    for m in B.members(net):
        ref, pin = m.split(".", 1)
        if ref in exclude or (classes and cls_of(ref) not in classes):
            continue
        out.append((ref, pin))
    return out


def pin_net(x):
    return netlib.pin_net(x, B)


def route(a, b, max_parts=3):
    return netlib.paths(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", max_parts, B, BR)


def same(a, b):
    return netlib.same_net(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", B)


def exp_for(a, b, rule, r, net_hint=None):
    """Expected text strictly from rules.py for the rule the file facts select."""
    ra, rb = f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}"
    if rule == "R1":
        return rules.r1(ra, rb, net_hint or (pin_net(ra) or ["net not named in the file"])[0])
    if rule == "R2":
        txt = rules.r2(r, B)
        for br in r.get("bridges_used", []):
            txt += " " + rules.r9(br)
        for ref in r.get("unknown_dcr_parts", []):
            if cls_of(ref) in ("ind", "ferrite"):
                txt += " " + rules.r8(ref, B)
            elif cls_of(ref) == "shunt":
                txt += " " + rules.r5("this route crosses a milliohm shunt: read connected/open only")
        return txt
    return rules.r3()


def pairing_row(group, ref, x, y):
    """RECORD-ONLY pairing check inside a four-pad shunt. The net-name evidence is read from the
    file at call time (never typed): if the two pads' nets differ only by a `CHn_` channel tag the names
    suggest the pads are tied. That is INFERRED from the names, unverified, and no bridges.json entry
    covers the pair, so rule R9 forbids any expected value."""
    nx = (pin_net(f"{ref}.{x}") or ["net not named"])[0]
    ny = (pin_net(f"{ref}.{y}") or ["net not named"])[0]

    def strip_ch(n):
        return re.sub(r"CH\d+_", "", n)

    tag = re.search(r"CH(\d+)_", f"{nx} {ny}")
    same_shape = nx != ny and strip_ch(nx) == strip_ch(ny) and tag is not None
    if same_shape:
        evidence = (f"the two names `{nx}` and `{ny}` differ only by the `{tag.group(0)}` channel tag, "
                    "so the net NAMES suggest these two pads are tied inside the four-pad part; that "
                    "is INFERRED from the names and NOT verified")
    else:
        evidence = (f"the two names `{nx}` and `{ny}` do not differ by just a channel tag, so the "
                    "names give no pairing hint for this pair at all; the claim stays unverified")
    exp = ("RECORD ONLY, NO EXPECTED VALUE: pairing check inside the four-pad shunt " + ref + ". "
           f"In the file pad {x} sits on `{nx}` and pad {y} on `{ny}`; {evidence}. The file states no "
           "internal link and bridges.json has no entry covering this pair, so rule R9 forbids claiming "
           "a crossing and no reading is predicted. Write the number down and note whether it is stable "
           "across repeats.")
    emit(group, f"{group}-{ref}.{x}-{ref}.{y}-PAIR",
         f"pairing check inside {ref}: pads {x} and {y} (label: pairing check)",
         f"H2/H3 internal pairing of the {ref} four-pad shunt: the file's net names "
         f"`{nx}`/`{ny}` (pairing label: pairing check; INFERRED from names, unverified)", (ref, x), (ref, y), "RECORD_ONLY", exp,
         "not applicable: no expectation exists for this pair", rules.limits_text("R2", None),
         "record it; only a bridges.json entry makes a four-pad crossing testable",
         "continuity (or REL resistance)", "safe")


def choose_rule(a, b):
    if same(a, b):
        return "R1", None
    r = route(a, b)
    return ("R2", r) if r else ("R3", None)


def emit(group, tid, purpose, hyp, a, b, rule, expected, sus, lim, nxt, mode, risk,
         net_a=None, net_b=None, extra=""):
    ra, rb = f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}"
    if tid in {t["id"] for t in TESTS}:
        raise SystemExit(f"duplicate test id {tid}")
    TESTS.append({
        "id": tid, "group": group, "purpose": purpose, "hypotheses": hyp,
        "probe_a": probe_text(*a), "probe_b": probe_text(*b),
        "probe_a_ref": ra, "probe_b_ref": rb,
        "net_a": net_a if net_a is not None else (pin_net(ra) or [None])[0],
        "net_b": net_b if net_b is not None else (pin_net(rb) or [None])[0],
        "rule": rule, "expected": (expected + " " + extra).strip(),
        "suspicious_if": sus, "limits": lim, "next_if_suspicious": nxt,
        "mode": mode, "risk": risk, "distance_mm": dist_mm(a, b),
    })
    if rule == "R2":
        rr = route(a, b)
        if not rr:
            raise SystemExit(f"{tid}: rule R2 but netlib.paths finds no route - file facts and rule disagree")
        TESTS[-1]["known_ohms"] = rr["known_ohms"]
        TESTS[-1]["unknown_dcr_parts"] = rr["unknown_dcr_parts"]
        TESTS[-1]["route_parts"] = rr["parts"]
        TESTS[-1]["bridges_used"] = rr["bridges_used"]


# ---------------------------------------------------------------- G0 calibration (run first)
def g0():
    five = sorted(m for m in B.members("5V") if m.split(".", 1)[0].startswith("TP"))
    NOTES.append(f"G0: net `5V` has {len(B.members('5V'))} members; {len(five)} are test points: {five}")
    anchor5 = five[0]
    NOTES.append(f"G0: 5V calibration is a STAR on one reference test point ({anchor5}); "
                 f"{len(five) - 1} pairs instead of all {len(five) * (len(five) - 1) // 2}")
    for other in five[1:]:
        emit("G0", f"G0-5V-{anchor5}-{other}",
             f"calibration star: 5V reference test point {anchor5} vs {other} (file: both on net `5V`) - must read connected if the boardview matches the card",
             "boardview-vs-card match (UNVERIFIED); a pad destroyed on the card",
             tuple(anchor5.split(".")), tuple(other.split(".")), "R1",
             rules.r1(anchor5, other, "5V"), rules.suspicious_if("R1"), rules.limits_text("R1"),
             "STOP: suspect a boardview/card mismatch or a damaged pad. Do not interpret later G1-G3 results "
             "until G0 is resolved; inspect under magnification instead of reworking.",
             "continuity (or REL) resistance", "safe: card flat and fully supported")
    gnd = sorted(m for m in B.members("GND") if m.split(".", 1)[0].startswith("TP"))
    NOTES.append(f"G0: net `GND` has {len(B.members('GND'))} members; {len(gnd)} are test points; using 8 of them as a star")
    pick = gnd[:8]
    anchor = pick[0]
    for other in pick[1:]:
        emit("G0", f"G0-GND-{anchor}-{other}",
             f"calibration: GND test point {anchor} vs {other} (file: both on net GND)",
             "boardview-vs-card match (UNVERIFIED); GND continuity on the card",
             tuple(anchor.split(".")), tuple(other.split(".")), "R1",
             rules.r1(anchor, other, "GND"), rules.suspicious_if("R1"), rules.limits_text("R1"),
             "STOP: suspect a boardview/card mismatch or a damaged pad before reading any G1-G3 result.",
             "continuity (or REL) resistance", "safe")
    for pin in ("1", "2", "4"):
        emit("G0", f"G0-GND-J15.{pin}-{anchor}",
             f"calibration: J15 GND pin {pin} (file net GND) vs GND test point {anchor}",
             "boardview-vs-card match (UNVERIFIED); J15 GND joint",
             ("J15", pin), tuple(anchor.split(".")), "R1",
             rules.r1(f"J15.{pin}", anchor, "GND"), rules.suspicious_if("R1"), rules.limits_text("R1"),
             "STOP: suspect a boardview/card mismatch or a damaged J15 pad; inspect, do not rework, until resolved.",
             "continuity (or REL) resistance", "safe")
    NOTES.append("G0 tests are emitted first and must be run before G1-G3")


# ---------------------------------------------------------------- G1 input joints
def g1():
    inp = "12V_PEX6_8_INP"
    caps = members(inp, {"cap"}, exclude=("J15", "RS1"))
    NOTES.append(f"G1: `{inp}` capacitor pads: {[f'{r}.{p}' for r, p in caps]}")
    NOTES.append("G1: J15 padstack check is printed below - through-hole or SMD decides the plan's rework rule")
    gnd_tp = next(m for m in B.members("GND") if m.split(".", 1)[0].startswith("TP"))
    for pin in ("6", "7", "8"):
        for cref, cpin in caps:
            rule, r = choose_rule(("J15", pin), (cref, cpin))
            emit("G1", f"G1-J15.{pin}-{cref}.{cpin}",
                 f"input joint: J15 pin {pin} solder tail to capacitor pad {cref}.{cpin} on `{inp}`",
                 "H1 J15/RS1/L45 input joints", ("J15", pin), (cref, cpin), rule,
                 exp_for(("J15", pin), (cref, cpin), rule, r, inp),
                 rules.suspicious_if(rule), rules.limits_text(rule, r),
                 "microscope on the J15 pin joint; then RS1 pad 4 edge",
                 "continuity (or REL) resistance", "safe: card flat and fully supported")
    for pin in ("1", "2", "4"):
        rule, r = choose_rule(("J15", pin), tuple(gnd_tp.split(".")))
        emit("G1", f"G1-J15.{pin}-GND-{gnd_tp}",
             f"J15 GND pin {pin} to GND test point {gnd_tp}",
             "H1 J15 GND pins (must stay connected on an unpowered card)",
             ("J15", pin), tuple(gnd_tp.split(".")), rule,
             exp_for(("J15", pin), tuple(gnd_tp.split(".")), rule, r, "GND"),
             rules.suspicious_if(rule), rules.limits_text(rule, r),
             "microscope on that J15 pin joint", "continuity (or REL) resistance", "safe")
    for pin in ("6", "7", "8"):
        rule, r = choose_rule(("RS1", "4"), ("J15", pin))
        emit("G1", f"G1-RS1.4-J15.{pin}", "RS1 pad 4 (current pad) to J15 pin tails",
             "H1 the J15-to-shunt joint", ("RS1", "4"), ("J15", pin), rule,
             exp_for(("RS1", "4"), ("J15", pin), rule, r, inp),
             rules.suspicious_if(rule), rules.limits_text(rule, r),
             "microscope on RS1 pad 4 and the J15 tail", "continuity (or REL) resistance", "safe")
    rule, r = choose_rule(("RS1", "1"), ("L45", "1"))
    emit("G1", "G1-RS1.1-L45.1", "RS1 pad 1 to L45 pad 1 (file: both on `12V_PEX6_8_INN`)",
         "H1 the shunt-to-filter joint", ("RS1", "1"), ("L45", "1"), rule,
         exp_for(("RS1", "1"), ("L45", "1"), rule, r, "12V_PEX6_8_INN"),
         rules.suspicious_if(rule), rules.limits_text(rule, r),
         "microscope on RS1 pad 1 and L45 pad 1", "continuity (or REL) resistance", "safe")


# ---------------------------------------------------------------- G2 end-to-end input path
def g2():
    f1 = "12V_PEX6_8_F1"
    caps = members(f1, {"cap"})
    NOTES.append(f"G2: `{f1}` capacitor pads (first 3): {[f'{r}.{p}' for r, p in caps[:3]]}")
    for pin in ("6", "7", "8"):
        for target in [("L45", "2")] + (caps[:1] if caps else []):
            rule, r = choose_rule(("J15", pin), target)
            emit("G2", f"G2-J15.{pin}-{target[0]}.{target[1]}",
                 f"end-to-end input path J15 pin {pin} tail to a pad on `{f1}` ({'inductor L45 on the route' if target[0] == 'L45' else 'capacitor end, no inductor crossed'})",
                 "H1 the whole input path J15 -> RS1 (bridge) -> L45 -> filter",
                 ("J15", pin), target, rule,
                 exp_for(("J15", pin), target, rule, r, f1),
                 rules.suspicious_if(rule), rules.limits_text(rule, r),
                 "an OPEN here is not one joint: it can come from RS1, L45, a via or a trace. Run G1 first to localise.",
                 "continuity (or REL) resistance", "safe")


# ---------------------------------------------------------------- G3 slot channel
def g3():
    fingers = [p for p in ("A2", "A3", "B1", "B2", "B3") if f"CN1.{p}" in set(B.members("12V"))]
    NOTES.append(f"G3: CN1 fingers on `12V`: {fingers}")
    for i, pa in enumerate(fingers):
        for pb in fingers[i + 1:]:
            emit("G3", f"G3-CN1.{pa}-CN1.{pb}", f"slot finger CN1 {pa} vs {pb} (file: same net `12V`)",
                 "H2 slot plug CN1 joints", ("CN1", pa), ("CN1", pb), "R1",
                 rules.r1(f"CN1.{pa}", f"CN1.{pb}", "12V"), rules.suspicious_if("R1"),
                 rules.limits_text("R1"), "microscope on the CN1 finger pads",
                 "continuity (or REL) resistance",
                 "safe: card flat and fully supported; the gold finger is touched lightly and never "
                 "scratched or rubbed")
    br = BR.get("RS501")
    r = netlib.paths("RS501.1", "RS501.4", 3, B, BR)
    if br and r:
        emit("G3", "G3-RS501.1-RS501.4", "RS501 across its declared bridge (slot-side shunt)",
             "H2 the slot shunt itself", ("RS501", "1"), ("RS501", "4"), "R2",
             exp_for(("RS501", "1"), ("RS501", "4"), "R2", r),
             rules.suspicious_if("R9"), rules.limits_text("R2", r),
             "microscope on RS501 pads 1 and 4; either a joint is broken or the bridge assumption is wrong",
             "continuity (or REL) resistance", "safe")
    for a_pin, b_pin in (("1", "2"), ("4", "3")):
        rule, r2 = choose_rule(("RS501", a_pin), ("RS501", b_pin))
        emit("G3", f"G3-RS501.{a_pin}-RS501.{b_pin}",
             f"RS501 pad {a_pin} to pad {b_pin} (file nets {pin_net(f'RS501.{a_pin}')} and {pin_net(f'RS501.{b_pin}')})",
             "H2 slot shunt sense arms", ("RS501", a_pin), ("RS501", b_pin), rule,
             exp_for(("RS501", a_pin), ("RS501", b_pin), rule, r2, None),
             rules.suspicious_if(rule), rules.limits_text(rule, r2),
             "record; a four-pad part is only crossed through a bridge entry",
             "continuity (or REL) resistance", "safe")
    for x, y in (("3", "4"), ("2", "1")):
        pairing_row("G3", "RS501", x, y)
    for pin in ("1", "2"):
        targets = members("12V_INN", {"cap"}, exclude=("RS501",))[:2] + members("12V", {"cap"}, exclude=("RS501",))[:2]
        for cref, cpin in targets:
            rule, r3 = choose_rule(("RS501", pin), (cref, cpin))
            emit("G3", f"G3-RS501.{pin}-{cref}.{cpin}",
                 f"RS501 pad {pin} to capacitor pad {cref}.{cpin} on the slot channel",
                 "H2 slot channel joints", ("RS501", pin), (cref, cpin), rule,
                 exp_for(("RS501", pin), (cref, cpin), rule, r3, None),
                 rules.suspicious_if(rule), rules.limits_text(rule, r3),
                 "microscope on that RS501 pad and the capacitor pad", "continuity (or REL) resistance", "safe")
    for cref, cpin in members("12V_F", {"cap", "ind"})[:3]:
        rule, r4 = choose_rule(("CN1", "A2"), (cref, cpin))
        emit("G3", f"G3-CN1.A2-{cref}.{cpin}", "slot finger CN1 A2 to a pad after the slot filter (`12V_F`)",
             "H2 slot channel end-to-end", ("CN1", "A2"), (cref, cpin), rule,
             exp_for(("CN1", "A2"), (cref, cpin), rule, r4, None),
             rules.suspicious_if(rule), rules.limits_text(rule, r4),
             "G3 local joints first; an OPEN can come from RS501, L44, a via or a trace",
             "continuity (or REL) resistance",
             "safe: card flat and fully supported; the gold finger is touched lightly and never "
             "scratched or rubbed")


# ---------------------------------------------------------------- G4 RS1 kelvin arms
def g4():
    for a_ref, b_ref, why in (("RS1.3", "R276.1", "through R276 (file DEVICE 49.9ohm)"),
                              ("RS1.3", "R261.2", "through R261 (file DEVICE 68.1k)"),
                              ("RS1.2", "R275.1", "through R275 (file DEVICE 0ohm)")):
        r = netlib.paths(a_ref, b_ref, 3, B, BR)
        a, b = tuple(a_ref.split(".")), tuple(b_ref.split("."))
        rule, exp = ("R2", exp_for(a, b, "R2", r)) if r else ("R3", rules.r3())
        emit("G4", f"G4-{a_ref}-{b_ref}", f"RS1 kelvin arm {a_ref} to {b_ref} {why}",
             "H3 one NVVDD phase or its control arms / sense-arm joints", a, b, rule, exp,
             rules.suspicious_if(rule), rules.limits_text(rule, r),
             "microscope on the named resistor's pads; the value is a model reference, not a reading",
             "continuity (or REL resistance)", "safe")
    r = netlib.paths("RS1.2", "RS1.3", 3, B, BR)
    NOTES.append(f"G4: paths('RS1.2','RS1.3') -> {'FOUND parts ' + str(r['parts']) if r else 'none (no bridge entry pairs these)'}")
    emit("G4", "G4-RS1.2-RS1.3-RECORD",
         "RS1 pad 2 to RS1 pad 3: the pairing inside a four-pad part is UNKNOWN - record only",
         "H3 sense-arm pairing (no bridge entry asserts it)", ("RS1", "2"), ("RS1", "3"), "RECORD_ONLY",
         "RECORD ONLY, NO EXPECTED VALUE: the file states no connection between RS1 pads, and no bridge entry "
         "covers pads 2 and 3, so no crossing is claimed and no reading is predicted. Write the number down and "
         "note whether it is stable across repeats.",
         "not applicable: no expectation exists for this pair", rules.limits_text("R2", None),
         "record it; only a bridge entry makes a four-pad crossing testable",
         "continuity (or REL resistance)", "safe")
    for x, y in (("3", "4"), ("2", "1")):
        pairing_row("G4", "RS1", x, y)


# ---------------------------------------------------------------- G5 per-phase checks
def g5():
    pats = {"VDD": r"^PS_NVVDD_VDD_PH(\d+)$", "BOOT": r"^PS_NVVDD_BOOT_PH(\d+)$",
            "SNUB": r"^PS_NVVDD_SNUB_PH(\d+)$", "TMON": r"^PS_NVVDD_S_TMON_PH(\d+)$",
            "ZCD": r"^PS_NVVDD_PH(\d+)_ZCD\*?$", "PH": r"^PS_NVVDD_PH(\d+)$"}
    phase_nets = {n: {} for n in range(1, 9)}
    for net in B.nets:
        for tag, pat in pats.items():
            m = re.match(pat, net)
            if m:
                phase_nets[int(m.group(1))][tag] = net
    NOTES.append("G5: nets per tag found by regex: " +
                 ", ".join(f"{t}={sum(1 for v in phase_nets.values() if t in v)}" for t in pats))
    refpins = {}
    for (ref, pin), nets in B.pin_nets.items():
        refpins.setdefault(ref, {})[pin] = nets
    zero_two = [ref for ref in B.comps
                if cls_of(ref) == "res0" and len(refpins.get(ref, {})) == 2]
    NOTES.append(f"G5: 0-ohm parts with exactly two pads: {len(zero_two)}")
    for n in range(1, 9):
        nets = phase_nets[n]
        for tag, net in sorted(nets.items()):
            pas = members(net, PROBEABLE)
            if len(pas) >= 2:
                a, b = pas[0], pas[1]
                emit("G5", f"G5-PH{n}-{tag}-{a[0]}.{a[1]}-{b[0]}.{b[1]}",
                     f"phase {n} {tag}: two probe pads on the same net `{net}` (a net this phase does not share)",
                     "H3 one NVVDD phase or its control arms", a, b, "R1",
                     rules.r1(f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", net), rules.suspicious_if("R1"),
                     rules.limits_text("R1"),
                     "microscope on those two pads before any cross-phase comparison",
                     "continuity (or REL) resistance", "safe")
            else:
                NOTES.append(f"G5-PH{n}-{tag}: net `{net}` has {len(pas)} probeable member, so no same-net pad pair exists")
        for ref in zero_two:
            pins = sorted(refpins[ref])
            na, nb = refpins[ref][pins[0]], refpins[ref][pins[1]]
            owned = set(nets.values())
            if set(na) & owned and set(nb) & owned and not (set(na) & set(nb)):
                r = netlib.paths(f"{ref}.{pins[0]}", f"{ref}.{pins[1]}", 3, B, BR)
                if r and set(r["parts"]) == {ref}:
                    emit("G5", f"G5-PH{n}-0OHM-{ref}.{pins[0]}-{ref}.{pins[1]}",
                         f"phase {n}: the two pads of 0-ohm part {ref} tie two nets of this phase",
                         "H3 the phase's control arms", (ref, pins[0]), (ref, pins[1]), "R2",
                         exp_for((ref, pins[0]), (ref, pins[1]), "R2", r),
                         rules.suspicious_if("R2"), rules.limits_text("R2", r),
                         f"microscope on {ref}'s two pads", "continuity (or REL) resistance", "safe")
    ind = {1: "L21", 2: "L16", 3: "L22", 4: "L18", 5: "L24", 6: "L14", 7: "L26", 8: "L13"}
    for n in range(1, 9):
        NOTES.append(f"G5: the eight nets PS_NVVDD_PHASE1..8 each reach `NVVDD` through their own inductor "
                     f"(phase {n}: {ind[n]}, DEVICE {netlib.device_of(ind[n], B)}); because all eight share `NVVDD` "
                     "they read about the same as each other and are NOT a phase-to-phase comparison")
        break


# ---------------------------------------------------------------- G6 rail-to-ground
def g6():
    rail = [("NVVDD", "one capacitor pad on the rail sum"), ("12V_PEX6_8_INP", "before the J15 shunt"),
            ("12V_PEX6_8_F1", "after the J15 filter"), ("12V", "before the slot shunt"),
            ("12V_F", "after the slot filter"), ("5V", "video/output rail")]
    for net, why in rail:
        pads = members(net, {"cap", "testpoint"}) or members(net, PROBEABLE)
        if not pads:
            NOTES.append(f"G6: net `{net}` has no probeable passive member -> lab-only")
            continue
        NOTES.append(f"G6: `{net}` has {len(pads)} probeable members; probing the first 2")
        for cref, cpin in pads[:2]:
            base = rules.r7() + " " + rules.r4("capacitor pad", "cap") + " " + rules.r5()
            emit("G6", f"G6-{net}-{cref}.{cpin}-vs-GND",
                 f"rail-to-ground: {cref}.{cpin} on `{net}` ({why}) against GND, both polarities",
                 "H6 rail-to-ground behaviour class", (cref, cpin), ("TP601", "1"), "R7",
                 base + " Expected behaviour class: pre-shunt rails mostly look like capacitors against ground "
                      "(the shunt/sense path is not a bond), and post-filter nets show the VRM ICs' junctions. "
                      "Qualitative comparison only.",
                 "no numeric threshold exists for a rail; what is informative is the SELF-consistency of this "
                 "point across repeats and the diode-mode direction", rules.limits_text("R7") + " " + rules.r7(),
                 "compare this point with itself across repeats, never with another board; capacitor charging, "
                 "junction direction and parallel paths explain drift",
                 "DC volts: expect about 0 V (card unpowered) | resistance | diode mode (both "
                 "directions) - qualitative only, no thresholds", "safe: no power applied to the card")


# ---------------------------------------------------------------- G7 U518 residue side
def g7():
    pins = [str(p) for p in range(21, 31)]
    per = {}
    for p in pins:
        nets = B.pin_nets.get(("U518", p), [])
        pas, seen = [], set()
        for net in nets:
            for pt in members(net, PROBEABLE, exclude=("U518",)):
                if pt not in seen:
                    seen.add(pt)
                    pas.append(pt)
        per[p] = (nets, pas)
        NOTES.append(f"G7: U518 pin {p} nets {nets}; {len(pas)} passive pads on them, "
                     f"first few {[f'{r}.{q}' for r, q in pas][:6]}")
    label = ("topology observation, exploratory baseline, no pass/fail: U518's own pins are 0.4 mm pitch and "
             "are never probed (rule R6); use the pad of a nearby passive on the same net. Needs fine needle "
             "probes; the pads here are about 1 mm apart; skip a row if you cannot land cleanly on one pad. "
             "Everything in this group is exploratory")
    for i in range(len(pins) - 1):
        pa, pb = pins[i], pins[i + 1]
        pairs = []
        for a in per[pa][1]:
            for b in per[pb][1]:
                d = dist_mm(a, b)
                if d is not None and d <= 15.0:
                    pairs.append((d, a, b))
        pairs.sort(key=lambda t: t[0])
        made = 0
        for d, a, b in pairs:
            if made >= 3:
                break
            r = route(a, b)
            if not r:
                continue
            made += 1
            est = ""
            if r and all(cls_of(x) in ("res0", "res") for x in r["parts"]):
                est = (" If a resistor-only estimate is quoted it is a model estimate; U518's internal circuitry "
                       "and other paths are ignored and may change the reading.")
            emit("G7", f"G7-{pa}{pb}-{a[0]}.{a[1]}-{b[0]}.{b[1]}",
                 f"adjacent-net pad pair across U518 pins {pa} and {pb} (nets {per[pa][0]} and {per[pb][0]}), "
                 f"{d} mm apart - {label}",
                 "H4 U518 current-sense/IMON/LLTH/COMP pins: leakage between the nets, poor joints, or an area an earlier owner may have modified (UNPROVEN)",
                 a, b, "R2", exp_for(a, b, "R2", r) + est,
                 "topology observation only: nothing here is pass/fail", rules.limits_text("R2", r),
                 "inspect under magnification; record the current post-cleaning state of this side as the FIRST "
                 "electrical baseline and keep it", "continuity (or REL) resistance",
                 "safe: probe the listed passive pads only, never U518's own pins")
        NOTES.append(f"G7: pins {pa}->{pb} practical pad pairs within 15 mm: {len(pairs)} (3 emitted max)")
    routes_found = []
    for a in per["21"][1][:4]:
        for b in per["30"][1][:4]:
            r = route(a, b)
            if r:
                routes_found.append((f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", r["parts"]))
    NOTES.append(f"G7: passive-only routes found by paths() between pin-21 and pin-30 nets: "
                 f"{routes_found[:6]} (listed separately; all exploratory)")
    NOTES.append("G7: the first electrical baseline is the CURRENT post-cleaning state of this side - record and keep it")


# ---------------------------------------------------------------- G8 intermittency (gentle repeats)
def g8():
    base = [t for t in TESTS if t["group"] in ("G1", "G2", "G3")]
    NOTES.append(f"G8: {len(base)} repeats of G1-G3, continuity then min/max, card flat and fully supported")
    for t in base:
        a = tuple(t["probe_a_ref"].split("."))
        b = tuple(t["probe_b_ref"].split("."))
        cn1 = a[0] == "CN1" or b[0] == "CN1"
        emit("G8", f"G8-{t['id']}", f"repeat of {t['id']} for intermittency (gentle, min/max over 10 repeats)",
             t["hypotheses"], a, b, t["rule"], t["expected"], t["suspicious_if"], t["limits"],
             t["next_if_suspicious"], "continuity, then min/max over at least 10 repeats",
             RISK_CN1_REPEAT if cn1 else RISK_REPEAT)


def main():
    for fn in (g0, g1, g2, g3, g4, g5, g6, g7, g8):
        fn()
    with open("tests.json", "w", encoding="utf-8") as f:
        json.dump(TESTS, f, indent=1, ensure_ascii=False)
    print("tests:", len(TESTS))
    print("groups:", dict(Counter(t["group"] for t in TESTS)))
    print("rules:", dict(Counter(t["rule"] for t in TESTS)))
    print("ids unique:", len({t["id"] for t in TESTS}) == len(TESTS))
    for n in NOTES:
        print("NOTE:", n)


if __name__ == "__main__":
    main()
