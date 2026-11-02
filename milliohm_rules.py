"""milliohm_rules.py - the four-wire milliohm extension rules (K0-K8).

These EXTEND rules.py's R1-R9; rules.py is not modified and the DMM plan (tests.json,
BENCH_SHEET.md, PLAN.md, validate.py) is untouched.

Every instrument number in this file is a placeholder UNKNOWN. The only quoted
instrument numbers live in diag2/instrument_shortlist.md, each with a source URL, and
they describe CANDIDATE instruments, not the borrowed one (UNKNOWN model).
"""

UNKNOWN = "UNKNOWN"
GATE_ID = "AWAITING-INSTRUMENT-CONFIRMATION"

INSTRUMENT_FIELDS = (
    "manufacturer, exact model, four-terminal (true Kelvin) support, measurement range, "
    "resolution, accuracy specification, available test currents, maximum test current, "
    "compliance / maximum test voltage, current-reversal or thermoelectric EMF compensation, "
    "probe and Kelvin-clip arrangements (jaw opening, wire size, spacing)"
)

TERMINAL_ROLES = (
    "Terminal roles come from the file's own geometry: on the four-pad parts the two pads "
    "with the large padstacks are the current-carrying terminals, the two with small padstacks "
    "are the sense terminals (INFERRED from the pad areas and the channel tags in the net names). "
    "Which sense pad pairs with which current pad is UNKNOWN and is what a pairing-check row tests."
)

CAN_ESTABLISH = {
    "force-current bridge": (
        "can establish: that the large-pad pair carries the flow under the instrument's force, "
        "and (with the sense probes on a small-pad pair) whether the sense pair reports a bridge - "
        "i.e. whether the internal path is present without disturbing the flow. "
        "cannot establish: an isolated ohm value of the part; the part's identity; which sense pad "
        "pairs with which current pad, unless a pairing-check row shows it."
    ),
    "four-wire two-point": (
        "can establish: a low-resistance reading with the lead resistance removed from the result, "
        "and a repeatability figure (spread) for a fixed probe placement. "
        "cannot establish: that the reading is the isolated DCR of one part; whether a difference "
        "comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself."
    ),
    "comparison": (
        "can establish: that two physically comparable segments read apart or together under "
        "identical conditions. cannot establish: an absolute defect verdict without a threshold "
        "the user states and justifies."
    ),
}

ISOLATION_LABEL = (
    "Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no "
    "semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance "
    "from the measurement; it does not isolate one part's DCR from the circuit around it."
)


def k0_gate():
    return (
        "K0 GATE (blocks every measurement row). Do not run any measurement on populated GPU "
        "circuitry until the instrument's test current and test/compliance voltage have been "
        "recorded and checked for suitability against the segment being measured. Until then "
        "every row below is a plan row, not an authorized measurement: probe placement, "
        "expected behaviour and safety may be read; the actuation is blocked. Instrument "
        "specification status: " + UNKNOWN + ".")


def k1_instrument(unknowns):
    return ("K1 INSTRUMENT (record before measuring). Fill these fields from the instrument or its "
            "manual, never from memory: " + INSTRUMENT_FIELDS + ". Each field is VERIFIED only when "
            "a photo/manual line is quoted; otherwise it stays " + UNKNOWN + ". The candidate-instrument "
            "table in diag2/instrument_shortlist.md is background with sources; it is not this "
            "instrument. Model identity status: " + UNKNOWN + ". " + unknowns)


def k2_force_sense(force, sense, force_reason, sense_reason, pairing):
    return ("K2 FORCE / SENSE arrangement. Force-current terminals: " + force + ". Voltage-sense "
            "terminals: " + sense + ". Terminal roles: " + TERMINAL_ROLES + " Record: the force probe "
            "locations, the voltage-sense probe locations, the measurement polarity (and take the "
            "reversed-polarity set), the instrument test current (" + UNKNOWN + " until K1 is filled), "
            "and the test temperature. Do not assume the measured value is the isolated shunt "
            "resistance merely because the meter uses four-wire measurement: " + ISOLATION_LABEL + " "
            + pairing)


def k3_parallel(n_model, unmodeled_note, isolation_named):
    extra = "alternate paths the model can see (max 3 parts); " if n_model else "no alternate path the model can see within 3 parts; "
    return ("K3 PARALLEL PATHS (decides what a number means). Model view: " + extra + "the model "
            "cannot see anything through an IC or semiconductor part, or through a part carrying "
            "more than two nets (" + unmodeled_note + "). So unless the segment is provably alone, "
            "the reading is an in-circuit effective resistance, not an isolated DCR. The isolation "
            "procedure that would be needed is named but NOT performed automatically: " + isolation_named)


def k4_compare(others, basis):
    return ("K4 COMPARABILITY. Only these segments may be compared with this one: " + others + ". "
            "Basis (from the file): " + basis + ". Compare with identical probe type, identical span, "
            "identical polarity order, identical force/sense arrangement, same meter, same session. "
            "Anything not in that list is not comparable (different span, different pad size, "
            "different channel role, or a different part shape).")


def k5_no_threshold():
    return ("K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision "
            "comes from the user's stated criterion: nominal from the file where the file states a "
            "value, plus the spread of the user's own repeated readings, plus the repeatability of "
            "the probe placement. A difference is only interesting if it is stable across repeats "
            "and larger than the spread.")


def k6_protocol(n=5, n_min=5):
    return ("K6 READING PROTOCOL (required on every numeric row). " + str(n_min) + " or more "
            "stable readings without moving the probes; then remove and replace the probes and take "
            "the same set again. Report mean, minimum, maximum and spread for each set, and the two "
            "sets side by side (spread between sets = placement repeatability). Record the test "
            "temperature and the instrument test current with the readings. A set with a spread "
            "larger than the difference being investigated cannot answer the question.")


def k7_safety():
    return ("K7 SAFETY. The card stays out of the PC, disconnected and unpowered. Before any "
            "resistance row: a residual-voltage check with the meter's DC-volts mode (where the "
            "meter has one) or the ordinary DMM, on both rails, before probes go on the circuitry. "
            "The milliohm meter is never used as a bench supply and never injects power into the "
            "GPU - its force current is a measurement force inside the instrument's own compliance "
            "limit, not a supply to the card. Never drag probes across adjacent pads; set them down, "
            "lift, re-set. Never lift a component terminal, never desolder anything to get a "
            "measurement. No hot air, no heat gun, no hair dryer; the T12 iron is not used as part "
            "of this pass. Stable fixtures and appropriate Kelvin probes: a clip on a through-hole "
            "or a large pad, not on a 0.4 mm-pitch IC pin.")


def k8_bridge_cold(force_current_status):
    return ("K8 BRIDGE / FORCE-SENSE ON A COLD CARD (limits what the arrangement can do). A "
            "force-current plus sense-probe arrangement answers 'is the internal path there without "
            "disturbing flow' - that is a Kelvin bridge test. Whether it works with this instrument "
            "depends on its test current and the sense pads' behaviour: instrument test current "
            + UNKNOWN + " (" + force_current_status + "). If the sense pair does not respond, the row "
            "is inconclusive - that is a property of the arrangement on a cold joint, not a finding "
            "about the joint. Record the response, do not infer a defect from its absence.")


def k9_reading_meaning(part_stated):
    return ("K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms "
            "as the instrument shows them, (2) model-derived values from values the file states "
            "(the file's own DEVICE string, quoted as a fact; a model reference, not a specification), "
            "and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an "
            "inductance class marker in the file; it is never converted to ohms and never used as an "
            "ohm value anywhere. For inductors the target of the measurement is DC winding "
            "resistance, NOT inductance: " + part_stated)


def k10_segment_geometry(span_mm, extra=""):
    """Why a milliohm number at two arbitrary points is a segment reading, not a part value (M4)."""
    return ("K10 SEGMENT GEOMETRY AND CONTACT (rule added by the four-wire mission). "
            "Between two arbitrary points the model sees solder, the trace on the copper layer, the "
            "copper plane itself and the pads - not one part. A reading therefore belongs to the "
            f"whole segment (this row's pad-centre span is {span_mm} mm where the file resolves it), "
            "not to any single piece of it. Contact repeatability matters: the contact resistance of "
            "a probe on a pad changes with pressure, angle and where on the pad the clip lands, so "
            "record the placement and re-measure after lifting and re-setting. Compare only segments "
            "that are physically and electrically comparable: similar span, same net role, same pad "
            "type, same channel. Parallel path: solder, copper and trace are continuous, so more than "
            "one route can join the same two points and the segment reading is the combination of "
            "them (INFERRED - the model cannot see the copper plane as a separate object)." + " " + extra)
