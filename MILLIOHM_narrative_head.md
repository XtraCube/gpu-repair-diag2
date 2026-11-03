# MILLIOHM_PLAN - four-wire milliohm diagnostics (unpowered card)

Deliverables of this pass: `MILLIOHM_PLAN.md` (this file), `MILLIOHM_WORKSHEET.md` (fill it in the field), `milliohm_tests.json` (generated records), `gen_milliohm.py`, `milliohm_rules.py`, `mk_milliohm_plan.py`, `validate_milliohm.py`, `validate_milliohm_selfcheck.py`, `instrument_shortlist.md`, `instrument_id_wishlist.md`.

The DMM plan is separate and unchanged: `PLAN.md`, `BENCH_SHEET.md`, `tests.json`, `validate.py`. Its validator summary stays as recorded there. This pass is an EXTENSION of rules R1-R9 (rules.py and mm_rules.py are not modified by this pass); the new rules are K0-K9.

## Read this before any probe lands on the card

1. The instrument is NOT identified yet. The mission allows a milliohm meter borrowed from a friend five minutes away; the model is UNKNOWN. `instrument_shortlist.md` lists candidates with tagged sources, and `instrument_id_wishlist.md` lists exactly what to photograph or read off the borrowed meter. No candidate's specification is used as a fact about this instrument.
2. Every row in `milliohm_tests.json` carries `authorization: AWAITING-INSTRUMENT-CONFIRMATION`. That is a hard gate: the mission forbids measurements on populated GPU circuitry until the instrument's test current and maximum/compliance voltage are checked. The gate row M0-GATE-01 exists to stop actuation, not to measure anything.
3. The card stays out of the PC, unplugged, unpowered, flat and fully supported. There is no "power a little" in any row of this pass. A four-wire meter's force current is a test current inside the instrument's own compliance limit, not a supply to the card; it is never used to energise the GPU.
4. Before any resistance row: check for residual voltage (see M0-SUITABILITY-01) and confirm the force current and compliance voltage settings that will actually be used.
5. The gate carries concrete limits, and they are an **ENGINEERING JUDGEMENT of this plan**, not a specification of the borrowed instrument and not an ohm value: use the **lowest** test current the instrument can be set to, prefer a test current of **100 mA or less**, and **never** run a row at a test current above **1 A**. For any row whose probe sits on `NVVDD` or on a `PS_NVVDD_PHASEn` switch node, require the compliance / open-circuit (test) voltage actually in use to be **0.5 V or less**, and prefer a dry-circuit (no force) mode where the instrument offers one, because a switching node is exactly where a supply-side force would act. If the instrument cannot be set inside that envelope: record the settings it can actually be set to, and **do not run M3 at all** - leave the eight phase rows gated and write `do not run M3` beside the limit that could not be met. The instrument's own model, test current and compliance voltage remain `UNKNOWN` until read off the instrument or its manual.

## How to use the sheets

- `MILLIOHM_WORKSHEET.md` is the working sheet: one block per row, in the order below, with blank cells for readings, the two probe sets, and the verdict.
- `MILLIOHM_PLAN.md` tables below carry the generated reasoning: arrangement, polarity, what each row can and cannot establish, the isolation procedure that would be needed (named, never performed automatically), comparability, and the file facts (nets, pad sizes, pad areas, spans).
- `milliohm_tests.json` is the full record set; the tables are renderings of it.
- Row order: M0 (identity/gate) -> M1 (shunts) -> M2 (input inductors) -> M3 (phase inductors) -> M4 (low-resistance PCB segments). Do not start M1-M4 before M0 is filled.
- The eight M3 blocks are taken in a fixed order: **L21, L16, L22, L18, L24, L14, L26, L13, then the same eight in reverse order L13, L26, L14, L24, L18, L22, L16, L21**; five or more readings per row per probe set; **two** probe sets per row (probes removed and re-set between sets). Record which order each value came from, so a one-off value can be seen as an artefact rather than a lead.

## What each measurement can establish (plain language, before the tables)

- A four-terminal (Kelvin) arrangement measures the pair of terminals it is told to measure: lead and wire resistance do not enter the number. It does not isolate one part from the circuit around it. Unless a row is labelled "genuinely isolated" (and none in this pass is), a number is an IN-CIRCUIT EFFECTIVE RESISTANCE.
- On a current-sense shunt (RS1, RS501) the arrangement matters: force on the two large pads, sense on the two small pads, is the Kelvin-shunt arrangement suggested by the file's own geometry (large padstacks carry the flow, small padstacks hold the sense marker). The internal pairing of sense pad to current pad is UNKNOWN and is exactly what the PAIR rows observe, with no expected value.
- On an inductor (L45, L44, the eight phase inductors) the target is DC winding resistance. The file's DEVICE marker (1uH-class for L44/L45, 0.22uH for the eight) is an inductance-class marker: it is never converted, and never used as an ohm value anywhere in this pass.
- On a same-net PCB segment (M4) there is no expected number at all: the model states no ohm value for a segment of one net. What a four-wire number on such a segment does is remove lead resistance from the result; trace geometry, copper planes, vias, ferrite-class beads and parallel paths still change its meaning.
- Nothing here gives a pass/fail number without a user-stated criterion. No arbitrary milliohm thresholds are imposed anywhere.
