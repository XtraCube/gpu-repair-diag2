"""mm_rules.py - Stage 3 extensions for the borrowed MILLIOHM meter.

The base rules R1-R9 in `rules.py` are NOT edited and are not contradicted here.
Everything below is a labelled EXTENSION that says what the better meter changes.

Meter facts (tagged):
  USER-ASSERTED  the friend's meter resolves milliohms ("a milliohm meter");
  UNKNOWN        its resolution, whether it is four-wire or three-wire, its probe
                 material, and whether it has a DC-volts mode. None of these is a
                 specification and none is measured yet, so every row here states
                 the CLASS of behaviour, and any number written here is a model
                 estimate from file-stated values, never a prediction.

Why this matters here: with an ordinary DMM the whole model collapsed to
"connected or open" (see R5 in `rules.py`). A milliohm meter can show the
probe/lead baseline itself, so a reading can be compared to a ladder measured on
the SAME net in the file, at distances the file gives, instead of to a feeling.
"""
import re
from rules import R3_SENTENCE, CLASS_BASELINE, CLASS_VALUE, METER

MM_TAG = "milliohm meter (borrowed; class UNKNOWN)"
MM_NOT_SPEC = ("This is a model reference from values the file states, not a "
               "prediction of what the borrowed meter will show.")
MM_UNPOW = ("State assumed: the card is out of the PC, unplugged and unpowered. "
            "A finer meter changes resolution only - it never makes a hidden "
            "DCR known.")


def mm_r5():
    return (
        "MM-R5 (meter limits, extends R5). " + METER["probe"] + " " + METER["numeric"] +
        " With this meter: the probe/lead baseline can be MEASURED and subtracted, and "
        "parts that an ordinary DMM showed as a bare 'connected' can be watched at "
        "milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts "
        "(the Part model keeps them UNKNOWN), contact resistance at a joint, and anything "
        "behind an IC or semiconductor. Never convert a uH/nH value to ohms. "
        + MM_UNPOW)


def mm_r1(a, b, net, dist_mm, ladder=None):
    """R1 measured against a same-net distance ladder instead of a feeling."""
    d = f" The file says the two pad centres are {dist_mm} mm apart; " if dist_mm else " The file cannot resolve the distance here; "
    return (
        "MM-R1 (same net, extends R1). Both probes sit on net `" + net + "` in the file."
        + d + "the reading is the solder/lead path plus the probe baseline. Take the "
        "row's reading in the SAME probe condition as the calibration ladder rows "
        "(MM0): same meter, same wires, four-wire, probes touched together off the card "
        "first. Compare with the ladder rows on this net at their own distances, and with "
        "the reading at each point of the pair. A stable reading clearly above the ladder "
        "value for a similar span - or a reading that flickers - is suspect. There is no "
        "fixed number to call a failure: " + MM_NOT_SPEC + (" Ladder rows for this net: "
        + ladder + "." if ladder else ""))


def mm_r2(route, board):
    """R2 with the subtraction step spelled out, plus what the meter cannot settle."""
    r = route
    cls = CLASS_BASELINE if (r.get("known_ohms") or 0.0) < 1 else CLASS_VALUE
    parts = ", ".join(r["parts"]) if r["parts"] else "(no part crossed)"
    unk = ", ".join(f'"{x}"' for x in r["unknown_dcr_parts"])  # empty list gives ""
    bridged = ", ".join(e["ref"] + " pads " + " ".join(e["pads"]) + " status " + e["status"]
                        for e in r["bridges_used"]) or "(no four-pad crossing on this route)"
    return (
        "MM-R2 (through parts, extends R2). Route through passive parts of the model only: "
        + parts + " (classes " + ", ".join(str(r["part_classes"].get(p, "?")) for p in r["parts"]) + "). Nets crossed: "
        + ", ".join(r["nets_crossed"]) + ". known_ohms = " + str(r["known_ohms"])
        + " (sum of the ohm values the file states for those parts; " + MM_NOT_SPEC + ") "
        + "unknown_dcr_parts = [" + unk + "]. Four-pad crossing: " + bridged + ". Model class "
        + cls + ". "
        + ("BASELINE class: with this meter the expected reading is the probe baseline plus a "
           "small, unknown amount of contact resistance and the unknown DCR of any part "
           "listed above. Take the baseline first (MM0) and subtract it; what is then left "
           "is the joint's own contribution, which still has no numeric prediction. "
           if cls == CLASS_BASELINE else
           "VALUE class: the file-stated value is a reference for a four-wire reading after "
           "the baseline is subtracted; parallel paths and unmodeled series elements can "
           "still move it. ")
        + "Parallel paths: " + str(max(0, (r.get("n_alternatives") or 1) - 1))
        + " further route(s) exist in the model - a reading can be the lower of them. "
        + MM_UNPOW)


def mm_cross_body(ref, cls, dev, route_around):
    """Cross the BODY of one two-terminal passive (probes on its two pads)."""
    if cls == "cap":
        base = ("MM-R4 body (extends R4). A capacitor has no DC path through its body: the "
                "expected reading across its own two pads is OPEN. The file puts these two "
                "pads on different nets, which is why the body is the divide. There is no numeric "
                "expectation across the body: an OPEN reading is not a prediction of any number. ")
        if route_around and route_around.get("found"):
            base = (base + "But the model DOES find a passive route around it (see the route "
                    "line for this row), so an OPEN reading here means that route is broken "
                    "too, not only that the body is clean. ")
        else:
            base = base + "No passive-only route around it was found within 3 parts in this model. "
        return (base + "A finite, stable reading across the body instead means solder bridges "
                "the divide where the body should separate the two nets - a joint/solder "
                "condition question, and the reason to go to the microscope; it is not proof "
                "of a bad capacitor. " + MM_UNPOW)
    if cls == "ferrite":
        return ("MM-R8 body (extends R8). A ferrite bead is conductive and its DCR is UNKNOWN, "
                "so a finite reading across its own two pads is expected and has no numeric "
                "prediction; compare it against the same measurement on neighbouring beads of "
                "the same kind in the file. A reading clearly higher than those neighbours "
                "points to a cracked, missing or short-soldered bead. " + MM_NOT_SPEC + MM_UNPOW)
    if cls == "ind":
        return ("MM-R8 body (extends R8). An inductor's DCR is UNKNOWN: the file writes its "
                "value in uH or nH, which is never an ohm value and is never used as one here. "
                "Expect a reading near the probe baseline, no number predicted; a reading far "
                "above the baseline at a joint next to it is what to chase. " + MM_NOT_SPEC + MM_UNPOW)
    return ("MM-R2 body. The file states a value for this part; the reading across its own two "
            "pads, after subtracting the MM0 baseline, should sit near that file-stated value "
            "as a model reference. " + MM_NOT_SPEC + MM_UNPOW)


def mm_shunt_note(dev):
    """Quote the file's own DEVICE string as a FACT, without making it the expectation."""
    q = ("the file prints the DEVICE string `" + str(dev) + "` for this part (VERIFIED as file "
         "text)") if dev else "the file states no readable value for this part"
    return (
        "MM-R9 / shunt note. The Part model keeps a shunt's ohm value UNKNOWN (see `netlib.py` "
        "part model), so the reading across its bridge is a CLASS question, not a number: "
        + q + " is a FACT about the text, not a prediction. Expect a small reading - near the "
        "probe baseline, magnitude unknown - across the bridge entry named in the row. An OPEN "
        "reading across a bridged shunt means either a broken joint or that the bridge entry is "
        "the wrong pairing; say which of the two you suspect. " + MM_UNPOW)


def mm_ladder_row(a, b, net, dist_mm):
    return (
        "MM-R0 (calibration ladder). Both probes on net `" + net + "` in the file, "
        + str(dist_mm) + " mm apart. Purpose: give the same-net reference at this span, so "
        "spikes elsewhere can be compared to a measured point rather than to a guess. Fit "
        "(ohm per mm of path) is a model estimate computed by the user from their own rows, "
        "never assumed here. " + MM_NOT_SPEC)


def mm_baseline_row():
    return (
        "MM-R0 (meter baseline, do this first). Touch the two probe tips together OFF the card "
        "(on the bench, not on a pad), after the card is unplugged and has been left to settle. "
        "Write that reading down as B0 - it is the lead + probe contribution and is subtracted "
        "from the milliohm rows that follow. This describes the meter and its wires, not the card: "
        "it is a model reference, not a prediction of any later reading. Then measure B0 again at the end of the session; "
        "if B0 moved, the session's comparisons are invalid. " + MM_UNPOW)


def mm_probe_limit_row():
    return (
        "MM-R5 (probe limit, then per joint). Set the probes side by side on one pad and read; "
        "that is the probe footprint at a joint. Repeat on 2-3 clean joints of the same kind. "
        "These numbers bound what a joint can add; they are not expectations for any row. "
        + MM_NOT_SPEC)


def mm_mode_num():
    return "four-wire resistance on the milliohm meter (write the reading and B0 for each row)"


def mm_mode_qual():
    return "milliohm meter four-wire: read the value AND say connected/open; write B0 for each row"


def mm_rail_note():
    return (
        "MM-R7 (rails, no thresholds). Still no threshold on any rail: the meter only adds "
        "resolution. Rails are checked with DC volts FIRST where the borrowed meter has that "
        "mode (UNKNOWN whether it does); if it does not, use the ordinary DMM's DC-volts mode "
        "for the rail check and keep the milliohm meter for resistance rows only. Expect the "
        "card to be unpowered; a capacitor-to-ground reading is a capacitor, an IC-to-ground "
        "reading is a junction. Compare each point with itself across repeats, never with "
        "another board. " + MM_UNPOW + " There is no numeric expectation on any rail: this is a "
        "model reference, not a prediction of a reading.")


def mm_no_such_meter():
    return "the borrowed meter may not have this mode (UNKNOWN): if it lacks it, use the ordinary DMM for this row"
