"""mk_plan.py — Stage 6: assemble diag2/PLAN.md (the appendix) and diag2/BENCH_SHEET.md (the bench sheet).

Both test tables are GENERATED from tests.json, never typed by hand. The prose around them is
hand-written in PLAN_narrative_head.md and PLAN_narrative_tail.md.
The rule texts, the meter limits and the safety summary live in ONE legend near the top of each
document; a table row keeps only its rule ID plus a short expected line built from that row's own
generated fields. Full `expected` text stays in tests.json.
Run:  python3 mk_plan.py
"""
from __future__ import annotations

import json
import re

import netlib
import rules

TESTS = json.load(open("tests.json", encoding="utf-8"))
HEAD = open("PLAN_narrative_head.md", encoding="utf-8").read()
TAIL = open("PLAN_narrative_tail.md", encoding="utf-8").read()
B = netlib.Board()

GROUP_TITLE = {
    "G0": "G0 - boardview-vs-card calibration (RUN FIRST)",
    "G1": "G1 - input joints (J15, RS1, L45)",
    "G2": "G2 - end-to-end input path (J15 tail to the filtered net)",
    "G3": "G3 - slot channel (CN1, RS501, the filtered 12 V)",
    "G4": "G4 - RS1 Kelvin arms",
    "G5": "G5 - per-phase checks",
    "G6": "G6 - rail-to-ground (DC volts first, both polarities)",
    "G7": "G7 - U518 residue side (pins 21-30), exploratory only",
    "G8": "G8 - intermittency repeats (gentle only)",
}
NOTE = {
    "G0": ("If ANY row here fails, stop: suspect a boardview/card mismatch or a damaged pad. "
           "Do not interpret G1-G3 until this is resolved. The `5V` check is a STAR against one "
           "reference test point (7 pairs, not every pair), plus a GND star and the J15 GND pins "
           "1, 2, 4 against the same anchor."),
    "G1": ("Short segments. A through-hole connector was confirmed in the file padstacks "
           "(TOP + INNER x4 + BOTTOM, VERIFIED), so the pin tails are soldered joints, not SMD pads."),
    "G2": ("Every row here crosses the RS1 bridge (USER-ASSERTED) and L45: BASELINE class, so "
           "expect near-baseline; an open row points at RS1, L45, a via or a trace, not at J15 alone."),
    "G3": ("The slot side mirrors the connector side; RS501's bridge is INFERRED (same shape as RS1). "
           "CN1 rows are the slot fingers: touch lightly, do not scratch, and a repeat means repeated "
           "contact only - there is no connector body on these rows."),
    "G4": ("Only pairs paths() supports. RS1.2 <-> RS1.3 is UNKNOWN: record it, expect nothing. The "
           "PAIR rows are pairing checks: the file's net names (CH2_INP/INP, CH2_INN/INN) suggest the "
           "pads are tied, that is INFERRED and unverified, so there is no expected value."),
    "G5": ("Same-net pairs and 0-ohm legs. The eight PS_NVVDD_PHASEn nodes all tie to NVVDD "
           "through their inductors, so they read alike: they are not a phase-to-phase comparison."),
    "G6": ("Qualitative only (R4, R7): pre-shunt nets mostly look like capacitors against ground, "
           "post-filter nets show the VRM ICs' junctions. Compare each point with itself across "
           "repeats, never with another board. No thresholds are given."),
    "G7": ("Topology observation, exploratory baseline, no pass/fail. Needs fine needle probes; the pads "
           "here are about 1 mm apart; skip a row if you cannot land cleanly on one pad. Any resistor-only "
           "number is a model estimate; U518's internal circuitry and other paths are ignored and may "
           "change the reading."),
    "G8": ("Repeats of G1-G3 in continuity and min/max mode with the card flat and fully supported. "
           "Two handling cases: rows on J15 may be repeated with very gentle movement of the connector "
           "BODY; rows on CN1 are repeated by re-placing the probes only (the slot plug has no body to "
           "move). Not allowed on any row: pressing SMD parts, bending the PCB, working near the GPU or "
           "GDDR6 BGA packages, any heating. A fault that only appears under load or flex may pass every "
           "static test."),
}

BRIDGES = json.load(open(netlib.BRIDGES_PATH, encoding="utf-8"))
_ENTRIES = {e["ref"]: e for e in BRIDGES["bridges"]}


def legend():
    """One legend, generated from rules.py: R1-R9 + meter limits + a safety glance line.
    The worked examples are taken from rows that actually exist in tests.json, so nothing here
    is typed by hand and no number is invented."""
    r2t = next((t for t in TESTS if t["rule"] == "R2"), None)
    lines = ["## LEGEND - the rules, the meter limits and the safety summary (read this first)",
             "Table rows carry only the rule ID and a short expected line; the full generated text for "
             "each row is in tests.json under `expected`."]
    lines.append("**R1 SAME_NET** " + rules.r1("A.1", "B.1", None))
    if r2t:
        rt = netlib.paths(r2t["probe_a_ref"], r2t["probe_b_ref"], 3, B, netlib.load_bridges())
        if rt:
            lines.append("**R2 THROUGH_PARTS** worked example (row " + r2t["id"] + "): " + rules.r2(rt, B))
        else:
            lines.append("**R2 THROUGH_PARTS** see the row's full `expected` text in tests.json.")
    lines.append("**R3 NO_PATH** exact sentence used in every R3 row: " + rules.R3_SENTENCE)
    lines.append("**R4 UNPREDICTABLE** capacitor: " + rules.r4("C1.1", "cap") +
                 "  IC: " + rules.r4("U1.1", "ic"))
    lines.append("**R5 METER LIMITS** " + rules.r5())
    lines.append("**R6 PROBING** " + rules.r6(""))
    lines.append("**R7 NO RAIL THRESHOLDS** " + rules.r7())
    lines.append("**R8 INDUCTORS / FERRITES** " + rules.r8("L21", B))  # L21 = a 0.22uH power inductor
    br = _ENTRIES.get("RS1") or _ENTRIES.get("RS501")
    if br:
        lines.append("**R9 MULTI-PAD PARTS** " + rules.r9(br))
    lines.append(
        "**SAFETY AT A GLANCE** the card stays out of the PC, unplugged and unpowered, flat and fully "
        "supported; check rails with DC volts first in any lab session; capacitors read as charging, which "
        "is harmless on an unpowered card - take the baseline as probes touched together OFF the card (unplug"
        ", wait, nothing touching the card) before any resistance or diode test and record that baseline; no hot air, no "
        "hair dryer, no heat gun, no heat at U518 (a T12 cannot safely reflow a 0.4 mm QFN); never press "
        "an SMD part, never bend the PCB, never work near the GPU or GDDR6 BGA packages - look under "
        "magnification instead.")
    return "\n".join(lines) + "\n"


def short_expected(t: dict) -> str:
    """A short expected line for a row, from that row's own generated text/fields."""
    rule, txt = t["rule"], t["expected"]
    if rule == "R1":
        return "same net: continuity near the shorted-probe baseline; record the distance (R1)"
    if rule == "R3":
        return "no passive route in the bounded model (exact R3 sentence in the legend)"
    if rule in ("RECORD_ONLY", "RECORD ONLY"):
        return "RECORD ONLY, no expected value (the pairing is UNKNOWN)"
    if rule == "R7":
        return "rail-to-ground, qualitative only, both polarities, no thresholds (R7)"
    m = re.search(r"Model class (BASELINE|VALUE)", txt)
    if m or "unknown_dcr_parts" in t:
        kn = t.get("known_ohms")
        if kn is None:
            k2 = re.search(r"known_ohms = ([\d.]+)", txt)
            kn = k2.group(1) if k2 else "?"
        if "unknown_dcr_parts" in t:
            nunk = len(t["unknown_dcr_parts"])
        else:
            unk = re.search(r"unknown_dcr_parts = \[([^\]]*)\]", txt)
            nunk = len([x for x in unk.group(1).split(",") if x.strip()]) if unk else 0
        extra = " uH/nH never ohms" if nunk else ""
        return (f"model: known_ohms {kn}, unknown-DCR parts {nunk}, class {m.group(1) if m else '?'}"
                "; reading rule in R2" + extra)
    if rule.startswith("R4"):
        return "no expected value: behaviour class only (charges / conducts one way) (R4)"
    first = strip_basis(txt).split(". ")[0]
    return (first[:150] + " (full text in tests.json)") if len(first) > 150 else first + " (full text in tests.json)"


def strip_basis(text: str) -> str:
    """Drop the long bridge-basis parenthetical (it lives in bridges.json). Bracket matching,
    one linear pass, because the span contains nested parentheses."""
    out: list[str] = []
    i = 0
    while True:
        j = text.find("(basis: ", i)
        if j < 0:
            out.append(text[i:])
            break
        depth, k = 0, j
        while k < len(text):
            if text[k] == "(":
                depth += 1
            elif text[k] == ")":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        out.append(text[i:j])
        out.append("(basis: see bridges.json)")
        i = k + 1
    return "".join(out)


def bridge_col(t: dict) -> str:
    hits = re.findall(r"(BRIDGE|MULTI-PAD): (\S+) is a four-pad part crossed ONLY through the "
                      r"bridges.json entry \['(\d+)', '(\d+)'\] \(status ([A-Z-]+)\)", t["expected"])
    parts = [f"{ref} [{p1}<->{p2}] {st}" for _, ref, p1, p2, st in hits]
    return "; ".join(parts) if parts else "none"


def short_probe(text: str) -> str:
    """Compact physical instruction out of the generated probe descriptor."""
    if ": " not in text:
        return text
    ref, rest = text.split(": ", 1)
    if "gold finger" in rest:
        return f"{ref} - slot gold finger, touch lightly, do not scratch"
    keep: list[str] = []
    for chunk in rest.split(", "):
        low = chunk.lower()
        if low.startswith(("padstack", "same shape", "with through-hole", "size not resolvable",
                           "no resolvable $PADS geometry", "pitch, 0.4 mm pitch")):
            break
        keep.append(chunk)
        if len("; ".join(keep)) > 96:
            break
    body = "; ".join(keep)
    return f"{ref} - {body}" if body else ref


def esc(s: str) -> str:
    return str(s).replace("|", "/").replace("\n", " ")


def cells_of(t: dict) -> list[str]:
    nets = f'{t["net_a"] or "?"} / {t["net_b"] or "?"}'
    dist = f'{t["distance_mm"]} mm' if t["distance_mm"] is not None else "n/a"
    rule_exp = f'{t["rule"]} - {short_expected(t)}'
    follow = f'{t["suspicious_if"]} -> {t["next_if_suspicious"]}'
    return [t["id"], short_probe(t["probe_a"]), short_probe(t["probe_b"]), nets, dist,
            t["mode"], rule_exp, bridge_col(t), follow, t["risk"]]


def rows(t: dict) -> str:
    return "| " + " | ".join(esc(x) for x in cells_of(t)) + " |"


def bench_row(t: dict, n: int) -> str:
    head = cells_of(t)[:9]  # id .. next-step, without the handling/risk column
    return f"| {n} | " + " | ".join(esc(x) for x in head) + " | (fill in: reading / verdict) |"


out: list[str] = [HEAD, legend()]
for group in ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"):
    tests = [t for t in TESTS if t["group"] == group]
    out += [f"## {GROUP_TITLE[group]}", NOTE[group],
            "| test id | probe A (touch here) | probe B (touch here) | net A / net B | distance | mode "
            "| rule + short expected (full text in tests.json) | bridges used (status) | if suspicious -> do next | risk |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    out += [rows(t) for t in tests]
    out.append("")
out.append(TAIL)
plan = "\n".join(out)
open("PLAN.md", "w", encoding="utf-8").write(plan)
print("wrote PLAN.md:", len(plan), "chars,", plan.count("\n") + 1, "lines")
per = {g: sum(1 for t in TESTS if t["group"] == g) for g in GROUP_TITLE}
print("rows per group:", per, "total", sum(per.values()))


# ---------------------------------------------------------------- bench sheet
def bench_rows() -> list[dict]:
    """The bench sheet rows (cap 30), in run order. Each G1/G2/G3/G0 row is picked by its exact
    probe-ref pair, so the sheet cannot drift away from tests.json: a pair that is missing, or that
    matches more than one row, aborts rather than quietly substituting another row."""
    def one(a, b, group):
        got = [t for t in TESTS if t["group"] == group and {t["probe_a_ref"], t["probe_b_ref"]} == {a, b}]
        if len(got) != 1:
            raise SystemExit(f"bench row {a} <-> {b} matched {len(got)} rows in {group} (need exactly 1)")
        return got

    def n_pick(pred, n, why):
        got = [t for t in TESTS if pred(t)]
        if len(got) < n:
            raise SystemExit(f"bench pick '{why}' matched only {len(got)} of {n} required rows")
        return got[:n]

    star = [t for t in TESTS if t["group"] == "G0" and "-5V-" in t["id"]]
    star.sort(key=lambda t: (t["distance_mm"] if t["distance_mm"] is not None else 1e9))
    if len(star) < 4:
        raise SystemExit(f"only {len(star)} 5V star rows in tests.json, need at least 4")
    sel: list[dict] = list(star[:4])
    sel += n_pick(lambda t: t["group"] == "G0" and t["probe_a_ref"].startswith("J15."),
                  3, "G0 J15 GND pins 1/2/4 vs the GND anchor test point")
    sel += one("TP10.1", "TP11.1", "G0")
    sel += one("TP10.1", "TP14.1", "G0")
    for j in ("6", "7", "8"):
        sel += one(f"J15.{j}", "C190.1", "G1")
    sel += one("RS1.4", "J15.7", "G1")
    sel += one("RS1.1", "L45.1", "G1")
    for j in ("6", "7", "8"):
        sel += one(f"J15.{j}", "L45.2", "G2")
    for f in ("CN1.A3", "CN1.B1", "CN1.B2", "CN1.B3"):
        sel += one("CN1.A2", f, "G3")
    sel += one("RS501.1", "RS501.4", "G3")
    sel += one("CN1.A2", "C122.1", "G3")
    for net in ("NVVDD", "12V_PEX6_8_INP", "12V_PEX6_8_F1", "12V", "12V_F"):
        sel += n_pick(lambda t, n=net: t["group"] == "G6" and n in (t["net_a"], t["net_b"]),
                      1, f"G6 rail point on {net}")
    dedup: list[dict] = []
    seen: set[str] = set()
    for t in sel:
        if t["id"] not in seen:
            seen.add(t["id"])
            dedup.append(t)
    if len(dedup) > 30:
        raise SystemExit(f"bench sheet too long: {len(dedup)} rows")
    if len({t["id"] for t in dedup}) != len(dedup):
        raise SystemExit("bench sheet has a duplicate row")
    return dedup


def legend_bench() -> str:
    """Short legend for the bench sheet: only the rules the sheet uses (R1, R2 short, R3, R5)
    plus the safety glance. The full R1-R9 legend with worked examples stays in PLAN.md."""
    lines = ["## LEGEND (short: R1, R2, R3, R5 + safety; the full R1-R9 legend with examples is in PLAN.md)",
             "**R1 SAME_NET** " + rules.r1("A.1", "B.1", None),
             "**R2 THROUGH_PARTS** the row's short line gives `known_ohms` (sum of file-stated ohm values "
             "only), the number of unknown-DCR parts (inductor / ferrite / shunt - their DCR is not in "
             "the file) and the model class: BASELINE (known_ohms under 1) reads as connected, because "
             "the DMM cannot resolve milliohms; VALUE means parallel paths mostly LOWER the reading and "
             "unmodeled series elements are milliohm-scale, so only a stable reading clearly above nominal "
             "+ tolerance + probe baseline is worth investigating. known_ohms is a model reference, "
             "never a prediction of the in-circuit reading.",
             "**R3 NO_PATH** exact sentence used by every R3 row: " + rules.R3_SENTENCE,
             "**R5 METER LIMITS** " + rules.r5(),
             "**SAFETY AT A GLANCE** the card stays out of the PC, unplugged, unpowered, flat and fully "
             "supported; take the baseline as probes touched together OFF the card after unplugging and "
             "waiting; check rails with DC volts first in any lab session; never press an SMD part, never "
             "bend the PCB, never work near the GPU or GDDR6 BGA packages - look under magnification "
             "instead; no hot air, no hair dryer, no heat gun, no heat at U518 (a T12 cannot safely "
             "reflow a 0.4 mm QFN); never apply power to the card."]
    return "\n".join(lines) + "\n"


PROCEDURE = (
    "## Procedure for the G1 / G2 / G3 rows below\n\n"
    "For each of these rows: touch the two probe points, read, then REPEAT THE TOUCH 10 TIMES - lift "
    "both probes and re-place them - and write down any flicker or reading that changes. Record flicker "
    "as SUSPICIOUS. On rows that touch J15 ONLY, do the 10 repeats while you move the J15 CONNECTOR "
    "BODY very gently: no force, no board flex, no pressing. On CN1 rows there is no body to move - "
    "repeat by re-placing the probes and touching the gold finger lightly, never scratching or rubbing "
    "it. If an SMD joint looks suspicious, inspect it under magnification instead of touching it.\n"
)


def bench_line(t: dict, n: int) -> str:
    """One bench row: id, probe A, probe B, net pair, mm, rule ID + short expected, result cell.
    The 'if suspicious' text is stated once per block above the rows, not repeated per row."""
    nets = f'{t["net_a"] or "?"} / {t["net_b"] or "?"}'
    mm = f'{t["distance_mm"]} mm' if t["distance_mm"] is not None else "n/a"
    rule_exp = f'{t["rule"]} - {short_expected(t)}'
    return ("| " + " | ".join(esc(x) for x in
            (str(n), t["id"], short_probe(t["probe_a"]), short_probe(t["probe_b"]), nets, mm, rule_exp))
            + " | (fill in) |")


def bench_block(rows_g: list[dict], title: str, n_start: int) -> tuple[list[str], int]:
    """One block: a title, the block's mode, each distinct 'if suspicious' text ONCE, the bridges
    used in the block, then the rows. Returns the lines and the next row number."""
    lines = [f"### {title}"]
    modes = list(dict.fromkeys(t["mode"] for t in rows_g))
    lines.append("**Mode for every row in this block:** " + " | ".join(modes))
    sus = list(dict.fromkeys(f'{t["suspicious_if"]} -> {t["next_if_suspicious"]}' for t in rows_g))
    lines.append("**If suspicious in this block - stated once, it applies to every row below:**")
    lines += [f"- {esc(s)}" for s in sus]
    brid = list(dict.fromkeys(bridge_col(t) for t in rows_g if bridge_col(t) != "none"))
    if brid:
        lines.append("**Bridges used in this block (rule R9):** " + "; ".join(brid))
    lines.append("| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm "
                 "| rule + short expected | reading / verdict |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    n = n_start
    for t in rows_g:
        lines.append(bench_line(t, n))
        n += 1
    return lines, n


BENCH_HEAD = (
    "# BENCH_SHEET.md - the working bench sheet (<=30 tests, in run order)\n\n"
    "This is the sheet to work from. `PLAN.md` is the full appendix: every group, every row, the "
    "hypotheses, the visual checklist, safety, the lab section and the decision table. Run G0 "
    "before anything else: if a G0 row fails, suspect a boardview/card mismatch or a damaged pad "
    "and do not read G1-G3 until it is resolved.\n"
    "Before the first row: unplug the card, wait for it to settle with nothing touching it, then "
    "record the baseline with the probes touched TOGETHER OFF THE CARD (on the bench, not on a pad). "
    "That reading is the shorted-probe baseline; take every row in that same probe condition, and "
    "note the distance between the probe points for each row. Capacitors read as charging, which is "
    "harmless on an unpowered card but does change readings between repeats.\n\n"
)

bench = [BENCH_HEAD, legend_bench(),
         "## Run order on the sheet: G0 (9 rows) -> G1 -> G2 -> G3 -> G6 rail points", ""]
sel = bench_rows()
n = 1
blk, n = bench_block([t for t in sel if t["group"] == "G0"],
                     "G0 - calibration: the 4 shortest 5V star spans, J15 GND pins 1/2/4, TP10-TP11, TP10-TP14", n)
bench += blk + ["", PROCEDURE, ""]
for grp, title in (("G1", "G1 - input joints (J15 tails, RS1, L45)"),
                   ("G2", "G2 - end-to-end input path (J15 tail to the filtered net)"),
                   ("G3", "G3 - slot channel (CN1 fingers, RS501, the filtered 12 V)"),
                   ("G6", "G6 - rail points (DC volts first)")):
    rows_g = [t for t in sel if t["group"] == grp]
    if not rows_g:
        raise SystemExit(f"bench block {grp} has no rows")
    blk, n = bench_block(rows_g, title, n)
    bench += ["", *blk, ""]
bench += ["Rows not on this sheet (the rest of G0 and G3, plus G4, G5, G7, G8) are in PLAN.md.",
          "", "| # | reading | baseline | delta vs baseline | repeat count | verdict OK / SUSPICIOUS / RECORD ONLY |",
          "| --- | --- | --- | --- | --- | --- |", "|   |   |   |   |   |   |"]
bench_md = "\n".join(bench)
open("BENCH_SHEET.md", "w", encoding="utf-8").write(bench_md)
print("wrote BENCH_SHEET.md:", len(bench_md), "chars,", bench_md.count("\n") + 1, "lines",
      "- rows:", len(sel))
