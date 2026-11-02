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
unpowered card — discharge the card fully before a resistance or diode test (see the legend).

## What to use in the field

`BENCH_SHEET.md` is the working sheet: at most 25 tests in run order (G0 star, G1, G2, G3 core,
G6 rail points), with the legend and a fill-in block. `PLAN.md` is the **appendix**: every group,
every row, the hypotheses, the visual checklist, safety, the lab section and the decision table.
If a bench-sheet row is ambiguous, go to the appendix row for the same test ID in `tests.json`.

## Run order

G0 (calibration) first, always. Then G1, G2, G3, G4, G5. G6 uses DC volts **before** resistance and
diode mode. G7 last-but-one; G8 is the repeat pass (read the safety summary in the legend before
touching anything).

---
