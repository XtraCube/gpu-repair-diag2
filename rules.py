"""rules.py — Stage 3: expectation rules R1-R9 as CODE.

Every `expected` text in tests.json is produced by these functions, so no expected reading
is ever written by hand. Wording here is what validate.py re-checks independently.
Ground state for every test: the card is OUT of the PC, unplugged, unpowered.
"""
from __future__ import annotations

import netlib  # only used by r8() to quote the part's DEVICE string

R3_SENTENCE = ("No path found in the bounded passive-only model (max 3 parts). "
               "The real circuit may still have a DC path.")

METER = {  # R5, exact wording of the limits field
    "probe": "lead and probe resistance is about 0.1-1 ohm",
    "numeric": "shunts and power inductors cannot be measured numerically; read "
               "\"connected\" or \"open\"",
}

CLASS_BASELINE = "BASELINE"   # known_ohms under 1
CLASS_VALUE = "VALUE"


def r2_class(known_ohms):
    """R2 class split, straight from the rule: known_ohms under 1 -> BASELINE."""
    return CLASS_BASELINE if known_ohms < 1 else CLASS_VALUE


def r1(a, b, net, distance_note=True):
    """R1 SAME_NET: both probe points on one net -> continuity near the shorted-probe baseline.
    `net` may be None, in which case the sentence stays generic (no placeholder text in output)."""
    sit = (f"Both probes sit on net `{net}` in the file. " if net
           else "Both probes sit on the same net in the file. ")
    exp = (
        "SAME NET: continuity should read like the shorted-probe baseline for this meter. "
        "Zero the meter or use REL first, and record the distance between the probe points. "
        + sit +
        "This is a rule of thumb, not a pass/fail threshold: several ohms above baseline, "
        "or a reading that flickers, is suspect."
    )
    return exp


def r2(route, board=None):
    """R2 THROUGH_PARTS: report what the model knows; never predict the in-circuit reading."""
    parts = route["parts"]
    known = route["known_ohms"]
    unk = route["unknown_dcr_parts"]
    cls = r2_class(known)
    lines = [
        f"THROUGH PARTS: {len(parts)} part(s) {parts}. nets crossed {route['nets_crossed']}. "
        f"known_ohms = {known} (sum of file-stated DEVICE ohm values only). "
        f"unknown_dcr_parts = {unk} (DCR UNKNOWN: inductor/ferrite/shunt DCR is not in the file). "
        f"Model class {cls}."
    ]
    if cls == CLASS_BASELINE:
        lines.append("BASELINE class (known_ohms under 1): reads as connected, because the DMM "
                     "cannot resolve milliohms.")
    else:
        lines.append(
            "VALUE class: parallel paths mostly LOWER the reading, and unmodeled series elements "
            "(inductor DCR, contact resistance) are milliohm-scale. A STABLE reading clearly above "
            "nominal + tolerance + probe baseline is worth investigating, but it is not proof of a "
            "bad part. A low reading is ambiguous (it may be a parallel path).")
    for br in route.get("bridges_used", []):
        lines.append(f"Bridge used: {br['ref']} pads {br['pads']} status {br['status']} "
                     f"(basis: {br['basis']})")
    if route.get("unknown_dcr_parts"):
        lines.append("Never treat the uH/nH DEVICE values of any listed part as ohms.")
    lines.append("known_ohms is a model reference, not a prediction of the in-circuit reading.")
    return " ".join(lines)


def r3():
    """R3 NO_PATH: exactly one fixed sentence is allowed."""
    return R3_SENTENCE


def r4(a, kind):
    """R4 UNPREDICTABLE: ICs, capacitors, semiconductors -> behaviour class only."""
    if kind == "cap":
        behaviour = ("a capacitor charges: a slow upward creep in a resistance reading is "
                     "expected behaviour, not a fault signal")
    elif kind == "ic":
        behaviour = ("an IC behaves as a junction: it may conduct one way and read open the "
                     "other way, and it can change with power state; no expected resistance")
    else:
        behaviour = "a semiconductor junction: conductance is directional and state-dependent; no expected resistance"
    return (f"UNPREDICTABLE ({kind}): no expected resistance value exists. Behaviour class only: "
            f"{behaviour}. Describe the class, never a number.")


def r5(extra=""):
    return f"METER LIMITS: {METER['probe']}. {METER['numeric']}. {extra}".strip()


def r6(pad_note):
    """R6 PROBING: never plan contact on 0.4 mm pitch IC pins."""
    return ("PROBING: never touch 0.4 mm pitch IC pins; use the pad of a nearby passive on the "
            f"same net. {pad_note} If the only member of a net is an IC pin, this test is lab-only.")


def r7():
    """R7 NO RAIL THRESHOLDS: qualitative only, and the rule itself is recorded."""
    return ("NO RAIL THRESHOLDS: no \"shorted\" threshold is given for NVVDD, 12V, 5V or any rail. "
            "Compare each point with itself across repeats, never with another board.")


def r8(part_ref, board):
    """R8 INDUCTORS / FERRITES: traversable, DCR UNKNOWN, uH/nH never used as ohms."""
    dev = netlib.device_of(part_ref, board)
    return (f"INDUCTOR / FERRITE {part_ref}: traversable, DCR UNKNOWN. Power inductors usually have "
            "very low DCR, so say \"expected near baseline; DCR unknown\". DEVICE "
            f"'{dev}' carries a uH/nH value, which is never an ohm value.")


def r9(bridge):
    """R9 MULTI-PAD PARTS: four-pad parts are crossed only through bridges.json entries."""
    return (f"MULTI-PAD: {bridge['ref']} is a four-pad part crossed ONLY through the bridges.json "
            f"entry {bridge['pads']} (status {bridge['status']}). If this bridged test reads OPEN, "
            "then either a joint is broken or the bridge assumption itself is wrong - say which of "
            "the two you cannot yet tell.")


RULES = {"R1": r1, "R2": r2, "R3": r3, "R4": r4, "R5": r5, "R6": r6, "R7": r7, "R8": r8, "R9": r9}

SUSPICIOUS = {
    "R1": "several ohms above the shorted-probe baseline, or a reading that flickers",
    "R2": "a STABLE reading clearly above nominal + tolerance + probe baseline (not proof of a "
          "bad part); a low reading is ambiguous (possible parallel path)",
    "R3": "nothing by itself: the bounded model says no passive route; treat as topology only",
    "R4": "no numeric expectation: only record the behaviour class (charges / conducts one way)",
    "R6": "probe contact plan only; no reading can be expected on an IC-only net without lab gear",
    "R9": "an OPEN reading across a declared bridge: either a joint is broken or the bridge "
          "assumption is wrong",
}

def suspicious_if(rule, route=None):
    return SUSPICIOUS.get(rule, "")


def limits_text(rule, route=None):
    out = [METER["probe"]]
    if route and route.get("unknown_dcr_parts"):
        out.append(METER["numeric"])
    if rule == "R5":
        out.append(METER["numeric"])
    return " ".join(dict.fromkeys(out))
