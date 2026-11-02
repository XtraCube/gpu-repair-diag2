# PLAN.md — unpowered DMM diagnostic plan (MS-V397 boardview model)

State assumed everywhere: **the card is out of the PC, unplugged, unpowered, and lying flat on a
bench with full support.** Nothing in this plan needs a PC, a slot, or power.

Reading the tables: the rules, the meter limits and the safety summary are in the **LEGEND** near
the top of this file (generated from `rules.py`); a row carries only its rule ID plus a short
expected line built from that row's own generated fields. The full generated `expected` text for
every row is in `tests.json`, never written by hand. `A`/`B` say which physical thing to touch.
`net A / net B` are the file's nets. `mm` is the straight-line distance between the two pad centres
in the boardview (approx where the pad geometry could not be resolved). Baselines matter: before
the first test, zero the meter or use REL, press the two probes together on the bench, and write
that number down; every R1 reading is compared against it. Record the distance for each pair: a
longer span of solder/lead reads higher. Capacitors read as charging, which is harmless on an
unpowered card — there is no power source and no energy in the card; take the baseline with the
probes touched together OFF the card after unplugging and waiting (see the legend).

## The bench sheet and the appendix

`BENCH_SHEET.md` is the working sheet for the ordinary DMM: at most 25 tests in run order (G0 star,
G1, G2, G3 core, G6 rail points), with a short legend and a fill-in block. `PLAN.md` is the **appendix**
for that pass: every group, every row, the hypotheses, the visual checklist, safety, the lab section
and the decision table. If a bench-sheet row is ambiguous, go to the appendix row for the same test ID
in `tests.json`.

## What to use in the field, in order of instrument access

Priority follows how close the instrument is, not how interesting it is:

1. `BENCH_SHEET.md` with the **ordinary DMM** — nothing to borrow, nothing to travel; run it first.
2. The **milliohm meter** pass (`MILLIOHM_PLAN.md` + `MILLIOHM_WORKSHEET.md`, and `MILLIOHM_SHEET.md`
   as the short form). USER-ASSERTED: a friend 5 minutes away can lend one, so this is a local errand
   and the card never leaves the bench. The meter changes resolution only — it is not a new instrument
   class, and no card handling changes because of it. USER-ASSERTED (the friend's claim, UNVERIFIED for
   this meter): milliohm readings resolve. Model, resolution, four-wire capability, test current,
   compliance voltage, accuracy and probe/Kelvin arrangement are UNKNOWN and must be read off the
   instrument before its rows are run; `instrument_shortlist.md` and `instrument_id_wishlist.md` say
   what has to be recorded.
3. **Oscilloscopes at the University** are a *card-transport* step, not a local one: USER-ASSERTED the
   lab is 30 minutes away and an oscilloscope cannot be borrowed, so the card must be carried there.
   UNVERIFIED whether the visit is possible. Do it last, and only if the local passes left one specific
   open question. Treat the transport as a hazard: the card travels out of the PC, unplugged, unpowered,
   flat and fully supported on a rigid surface, with no pressing on any part and no bending of the board,
   because handling is exactly what the fault history correlates with. Re-run the G0 calibration rows
   after arrival before reading anything new: if G0 changes after a transport, the transport moved the
   thing being measured and every earlier verdict has to be re-checked.

The DMM pass and its validation results are unchanged by the milliohm work; the milliohm deliverables
are separate files (`milliohm_tests.json`, `MILLIOHM_PLAN.md`, `MILLIOHM_WORKSHEET.md`,
`validate_milliohm.py`) and they do not replace the DMM plan.

## Run order

G0 (calibration) first, always. Then G1, G2, G3, G4, G5. G6 uses DC volts **before** resistance and
diode mode. G7 last-but-one; G8 is the repeat pass (read the safety summary in the legend before
touching anything).

---
