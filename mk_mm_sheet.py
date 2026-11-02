"""mk_mm_sheet.py - render MILLIOHM_SHEET.md from mm_tests.json (plus a short legend and
the tool/transport notes). Rows are generated; the prose is short and fixed here.

Row columns are lean: the block-level "if suspicious" and the block mode are stated once
above each block, not repeated on every row.
"""
import json
import re

import mm_rules as mm
import netlib

MM = json.load(open("mm_tests.json", encoding="utf-8"))
BY_ID = {t["id"]: t for t in MM}

HEAD = """# MILLIOHM_SHEET.md - the borrowed milliohm meter pass (run this after the G0 row check)

State assumed: **the card is out of the PC, unplugged, unpowered, lying flat and fully
supported.** The finer meter changes resolution only - nothing here needs power, and a
finer meter never makes a hidden DCR known.

**Do the MM0 rows first.** B0 (the probes touched together OFF the card) and the same-net
ladder rows are what every later row is compared against; the file gives the spans, you
give the readings. Write B0 at the start and again at the end - if B0 moved, the session's
comparisons are void, say so and redo.
"""

LEGEND = """## LEGEND (the short version; the full R1-R9 and MM extensions live in PLAN.md)

- **MM-R0 / MM-R5** - meter rows first: B0 = probes together OFF the card after unplugging and
  waiting; probe footprint = both probes side by side on one clean pad; the ladder rows are two
  points on the SAME net in the file, at the span the file gives. Every later milliohm row is read as
  "reading minus B0", in the same probe condition.
- **MM-R1** - both probes sit on the same net in the file. Read against the ladder row at a
  similar span and against each point of the pair. Stable and clearly above that reference, or
  flicker, is suspect. No fixed number.
- **MM-R2 / MM-R2-body** - the route through the model's passive parts: `known_ohms` is the sum
  of the ohm values the file states (a model reference, never a prediction);
  `unknown-DCR parts` are parts whose DCR the model keeps UNKNOWN (inductor, ferrite, shunt) -
  they add a small unknown amount, they do not make the row unmeasurable.
- **MM-R9 / four-pad** - a four-pad shunt is crossed only through its `bridges.json` entry; the
  row names it with its status. OPEN across a bridged shunt = a broken joint or the wrong
  pairing - name which one you suspect.
- **MM-R4-body / MM-R8-body** - probes on the two pads of ONE passive: a capacitor body should
  read OPEN (the file puts its pads on different nets); a ferrite or inductor body reads finite
  with DCR UNKNOWN. A capacitor body reading finite means solder bridges the divide - microscope,
  never a cleaning tool, never heat.
- **MM-R3** - the exact sentence: `R3` (see PLAN.md); the real circuit may still have a DC path.
- **SAFETY AT A GLANCE** - card out of the PC and unplugged; check rails with DC volts first
  where the meter has that mode; never short across one capacitor body on purpose; no hot air,
  no heat gun, no hair dryer, never heat U518 (a T12 cannot safely reflow a 0.4 mm QFN); never
  press an SMD part, bend the PCB or work near the GPU/GDDR6 BGA area - use magnification;
  never apply power to the card; soldering is never a diagnostic experiment.
"""

ORDER = """## Run order on this sheet
MM0 (B0, footprint, ladder, a 0-ohm reference) -> MM1 (J15 joints) -> MM2 (the whole input
chain) -> MM3 (the shunts and their control arms) -> MM4 (two phase control links) ->
MM5 (one capacitor body, one inductor body) -> MM6 (the rail points, qualitative) ->
MM8 (the gentle repeats last, only if a MM1 row looked suspect).
"""

BLOCKS = [
    ("MM0", "MM0 - meter rows and the same-net ladder (do these first)"),
    ("MM1", "MM1 - the input joints, four-wire"),
    ("MM2", "MM2 - the whole input chain, four-wire (this crosses the RS1 bridge)"),
    ("MM3", "MM3 - the shunts across their bridge entry, and their control arms"),
    ("MM4", "MM4 - two phase control links across a part the file states as 0 ohm"),
    ("MM5", "MM5 - crossing one passive body (a capacitor should read OPEN; a bead/inductor reads finite)"),
    ("MM6", "MM6 - the rail points against ground (qualitative, no thresholds)"),
    ("MM8", "MM8 - the gentle repeats (last; only if a MM1 row looked suspect)"),
]

PICK = {
    "MM0-BASE-B0", "MM0-PROBE-FOOTPRINT",
    "MM0-LADDER-GND-short", "MM0-LADDER-GND-long",
    "MM0-LADDER-12V_PEX6_8_INP-short",
}


def zero_ids():
    return [t["id"] for t in MM if t["id"].startswith("MM0-ZERO")][:1]


def pick_ids():
    want = set(PICK) | set(zero_ids())
    for pref in ("MM1-J15.6-", "MM1-J15.7-", "MM1-J15.8-", "MM1-RS1.4-", "MM1-RS1.1-"):
        got = [t["id"] for t in MM if t["id"].startswith(pref)]
        if not got:
            raise SystemExit(f"sheet: no row for {pref} - the generator and the sheet disagree")
        want.add(got[0])
    for t in MM:
        if t["id"].startswith("MM2-"):
            want.add(t["id"])
    for t in MM:
        if t["group"] == "MM3":
            want.add(t["id"])
    chain = [t["id"] for t in MM if t["id"].startswith("MM0-LADDER-12V-")]
    if len(chain) < 4:
        raise SystemExit("sheet: the CN1 finger chain needs 4 pairs to cover every finger")
    want |= set(chain)
    caps = [t["id"] for t in MM if t["id"].startswith("MM5-CAP")]
    inds = [t["id"] for t in MM if t["id"].startswith("MM5-IND")]
    if not caps or not inds:
        raise SystemExit("sheet: need at least one MM5 capacitor row and one MM5 inductor row")
    want |= {caps[0], inds[0]}
    for rail in ("MM6-RAIL-NVVDD", "MM6-RAIL-12V_PEX6_8_INP", "MM6-RAIL-12V_PEX6_8_F1"):
        if rail not in BY_ID:
            raise SystemExit(f"sheet wants rail row {rail} but mm_tests.json has no such id")
        want.add(rail)
    reps = [t["id"] for t in MM if t["id"].startswith("MM8-")]
    if len(reps) < 2:
        raise SystemExit("sheet: fewer than 2 repeat rows exist")
    want |= set(reps[:2])
    missing = [w for w in want if w not in BY_ID]
    if missing:
        raise SystemExit(f"sheet wants rows that are not in mm_tests.json: {missing}")
    order = {g: i for i, (g, _) in enumerate(BLOCKS)}
    seq = [t for t in MM if t["id"] in want]
    seq.sort(key=lambda t: (order[t["group"]], t["id"]))
    if len(seq) > 32:
        raise SystemExit(f"sheet too long: {len(seq)} rows")
    return seq


def short_probe(text):
    if not text:
        return "off-card (probes together, never on a pad)"
    t = text.strip()
    if text.startswith("off-card"):
        return t
    cut = re.split(r"; | - this is the | \bpitch\b", t)[0]
    return cut[:96]


def short_expected(t):
    r = t["expected"]
    rule = t["rule"]
    if rule in ("MM-R0",):
        return "record B0 (probes together OFF the card); subtract it from later rows"
    if rule == "MM-R5":
        return "probe footprint at one pad: bounds what a joint can add"
    if rule == "MM-R0-ladder":
        ohm = ""
        return "ladder point on the SAME net: the reading at this span is the reference"
    if rule == "MM-R4-body":
        return "expected OPEN across a capacitor body (file: pads on different nets)"
    if rule == "MM-R8-body":
        return "finite reading expected, DCR UNKNOWN (uH/nH in the file is never an ohm value)"
    if rule == "MM-R3":
        return "no route in the model (max 3 parts); real circuit may still have a DC path"
    if rule == "MM-R7":
        return "qualitative: capacitor-like or junction-like; compare with repeats only"
    parts = []
    ohms = re.search(r"known_ohms = ([\d.]+)", r)
    unk = re.search(r"unknown_dcr_parts = \[([^\]]*)\]", r)
    cls = re.search(r"Model class (\w+)", r)
    n_unk = len([x for x in unk.group(1).split(",") if x.strip()]) if unk else 0
    parts.append(f"model: known_ohms {ohms.group(1)}" if ohms else "model: no ohm value stated")
    parts.append(f"unknown-DCR parts {n_unk}")
    parts.append(f"class {cls.group(1)}" if cls else "class n/a")
    if rule == "MM-R1":
        return "same net: read against the ladder row at this span"
    if rule == "MM-R9":
        return "across a named bridge entry: expect a small value near B0; OPEN = broken joint or wrong pairing"
    if rule.endswith("-body"):
        return "body of a part the file states as 0 ohm: after subtracting B0 the remainder should be small"
    return " ; ".join(parts)


def bridges_col(t):
    out = []
    for e in t.get("bridges_used") or []:
        out.append(f"{e['ref']} [{'<->'.join(e['pads'])}] {e['status']}")
    return ", ".join(out) if out else "none"


def block_line(t, n):
    cells = [str(n), t["id"], short_probe(t["probe_a"]), short_probe(t["probe_b"]),
             f"{t['net_a'] or 'n/a'} / {t['net_b'] or 'n/a'}",
             f"{t['distance_mm']:.2f}" if t["distance_mm"] is not None else "n/a",
             f"{t['rule']} - " + short_expected(t), bridges_col(t), "(fill in: reading / B0 / verdict)"]
    return "| " + " | ".join(str(c) for c in cells) + " |\n"


def render():
    seq = pick_ids()
    shown = {t["id"] for t in seq}
    by_group = {}
    for t in seq:
        by_group.setdefault(t["group"], []).append(t)
    out = [HEAD, LEGEND, ORDER,
          "## Procedure for the MM1-MM5 rows: touch, read, then REPEAT THE TOUCH 10 TIMES (lift both\n"
          "probes and re-place them) and write down any flicker or reading that changes. Record flicker\n"
          "as SUSPICIOUS. On rows that touch J15 ONLY, do the 10 repeats while you move the J15\n"
          "CONNECTOR BODY very gently: no force, no board flex, no pressing. On slot-plug rows there is\n"
          "no body to move - repeat contact only, and never scratch or rub a gold finger."]
    n = 0
    for g, title in BLOCKS:
        rows = by_group.get(g) or []
        if not rows:
            continue
        out.append(f"## {title}")
        modes = sorted({r["mode"] for r in rows})
        out.append("**Mode for every row in this block:** " + " ; ".join(modes))
        sus = sorted({r["suspicious_if"] for r in rows})
        nxt = sorted({r["next_if_suspicious"] for r in rows})
        out.append("**If suspicious in this block - stated once, it applies to every row below:**")
        for s in sus:
            out.append(f"- {s}")
        out.append("**Then do next:**")
        for s2 in nxt:
            out.append(f"- {s2}")
        br = sorted({bridges_col(r) for r in rows if bridges_col(r) != "none"})
        if br:
            out.append("**Bridges used in this block (rule R9):** " + ", ".join(br))
        out.append("")
        out.append("| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for t in rows:
            n += 1
            out.append(block_line(t, n).rstrip("\n"))
        lim = sorted({r["limits"] for r in rows})
        out.append("")
        out.append("**Limits (rule MM-R5) for this block:** " + " ; ".join(lim))
    out.append("")
    out.append("## Rows generated but not printed on this sheet (their full text is in mm_tests.json, "
               "and their ids are listed here so nothing is lost)")
    extra = [t["id"] for t in MM if t["id"] not in shown]
    out.append("count: " + str(len(extra)) + " - " + ", ".join(extra))
    out.append("")
    out.append("""## What this pass cannot see (say so, do not claim the card is clean))

- A fault that only shows under load or board flex can pass every static row here.
- GPU and GDDR6 BGA joints under the cooler: not reachable without re-seating the cooler, and an
  unpowered DMM cannot test them anyway.
- Anything behind the ICs (U518's own internal circuitry, the 27 ferrite-class parts that carry 3-6
  nets each) is not modeled: their DCR is UNKNOWN, and the model refuses to cross them.
- U518's part identity is UNKNOWN (its marking is unreadable); its role is inferred from net names only.
- The RS1/RS501 sense-to-current pairing is UNKNOWN; the bridge entries are USER-ASSERTED (RS1) and
  INFERRED (RS501) and a row across a bridge tests the assumption, not a known fact.
""")
    txt = "\n".join(out) + "\n"
    with open("MILLIOHM_SHEET.md", "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"wrote MILLIOHM_SHEET.md: {len(txt)} chars, {txt.count(chr(10))} lines, rows: {n}")


if __name__ == "__main__":
    render()
