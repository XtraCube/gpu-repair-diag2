# PROGRESS - RTX 3060 (Lenovo) unpowered diagnostic plan
Updated: latest pass (four-wire milliohm mission added). Keep under 60 lines.

## Stage 1 - facts (DONE, verified)
- netlib.py (own .cad parser), facts_check.py -> 117/117 PASS, MISMATCHES []. sha256 93d98782... == oracle. Counts definitions printed in facts.md.
- Cross-check kept: 1932 components / 1363 nets / 8700 NODE records; GND 2858 pins on 1160 components ("GND 944 members" matches NO definition - reported); NVVDD 848/189; 5V 66; 12V 10; 12V_F 40; 12V_PEX6_8_F1 47; 12V_PEX6_8_INP 7 (J15.6, J15.7, J15.8, RS1.4, C190.1, C191.1, C192.1).
- J15 VERIFIED through-hole (PAD_S/PAD_R 2.819 mm, INNER layers, mech holes 2.997 mm, 4.200 mm pitch). U518 = 40-pin QFN, 0.4 mm pitch, BOTTOM, pin 41 GND; part number UNKNOWN.

## Stage 2 - part model (DONE, verified)
- classify: cap 987, res 525, res0 206, ic 52, tp 51, unknown 37, ferrite 27, semi 18, ind 15, connector 9, shunt 5 (=1932). dcr_ohms known only res0=0/res=value; ind/ferrite/shunt None; uH/nH never ohms.
- bridges.json: RS1 [4,1] USER-ASSERTED (pad areas 4.93 vs 0.692 mm2), RS501 [4,1] INFERRED (same shape, mirrored). Four-pad parts crossed ONLY via bridges. unit_tests.py 39/39 PASS (fixture_mini.cad + real file).

## Stage 3 - rules (DONE)
- rules.py R1-R9 verbatim rule set + rules.r1..r9 text generators; R3 exact sentence enforced.
- mm_rules.py = the DMM-side milliohm EXTENSIONS (MM-R0/R1/R2/R4-body/R8-body/R9/labels) that make the borrowed meter's extra resolution change HOW a row is read. rules.py untouched.

## Stage 4 - generators (DONE, verified)
- gen_tests.py -> tests.json 184: G0 17 G1 16 G2 6 G3 22 G4 6 G5 40 G6 12 G7 21 G8 44; rules R1 113 R2 44 R3 8 RECORD_ONLY 7 R7 12. G0 = 5V star on TP13.1 (7 pairs) + GND star + J15 pins.
- gen_mm.py -> mm_tests.json 71 (MM0 15 MM1 8 MM2 3 MM3 5 MM4 8 MM5 14 MM6 6 MM7 9 MM8 3); mk_mm_sheet.py -> MILLIOHM_SHEET.md 30 rows, per-block rules/mode/next + a "rows not printed" list.
- gen_milliohm.py -> milliohm_tests.json 40 (M0 3 M1 13 M2 3 M3 9 M4 12; every row authorization AWAITING-INSTRUMENT-CONFIRMATION); mk_milliohm_plan.py -> MILLIOHM_PLAN.md + MILLIOHM_WORKSHEET.md (40 row blocks).

## Stage 5 - validators (DONE, 0 FAIL each)
- validate.py 2362 PASS / 0 FAIL; validate_mm.py 1913 / 0; validate_milliohm.py 3660 / 0.
- Selfcheck trails: validate_selfcheck.py 6 mutations each caught (exit 1); validate_milliohm_selfcheck.py 8 mutations + baseline, 9 "caught".

## Stage 6 - documents (DONE)
- PLAN.md (DMM appendix) + BENCH_SHEET.md (28 rows, legend R1/R2/R3/R5 + procedure + per-block text) via mk_plan.py.
- MILLIOHM_PLAN.md + MILLIOHM_WORKSHEET.md via mk_milliohm_plan.py; instrument_shortlist.md + instrument_id_wishlist.md record candidate instruments with VERIFIED/SNIPPET/UNKNOWN tags - the borrowed meter's model is still UNKNOWN (no specs invented).
- Four-wire mission: M0 gate + instrument rows; M1 RS1/RS501 (force-current = large pads 1 and 4; voltage-sense = small pads 2 and 3; pairing UNVERIFIED -> pairing-check rows); M2 L44/L45; M3 the eight phase inductors (in-circuit effective resistance only); M4 low-resistance segments (comparable-segment table only).

## Verified facts used by the four-wire pass
- RS1/RS501 SHAPE RSENSE_VIRTUAL_04_SMD_2512, DEVICE 0.005ohm, pads 1/4 = 1.45x3.40 mm (force span 6.70 mm), pads 2/3 = 0.76x0.91 mm (5.10 mm). RS1 nets INP/INN/CH2_INP/CH2_INN; RS501 12V / 12V_INN / 12V_CH1_INP / 12V_CH1_INN.
- L44 1uH_IND_NONRKO_SMD_055X052, pads 1.7x2.5 mm, span 4.59 mm, 12V_INN -> 12V_F. L45 1uH_CHK_S2_8_7X8_1_3, pads 2.896x2.794, span 6.80 mm, 12V_PEX6_8_INN -> 12V_PEX6_8_F1. Eight phase inductors 0.22uH, through-hole pads dia 2.3 mm, span 7.58 mm, pin2 all on NVVDD (848 members, 660 IC pins).
- Alternate-path model counts: J15 12V path model alternate paths through 12V_F (C* pads); NVVDD phase rows list other-phase + power-stage routes; model has 27 multi-net ferrite-class parts (3-6 nets each) NOT crossed by the model; ICs/semiconductors never crossed.

## Open / unresolved
- Instrument identity UNKNOWN: model, four-terminal Kelvin?, range/step, resolution, accuracy, test currents (200 mA / 1 A are SNIPPET values for a candidate, not this meter), compliance voltage, current reversal / EMF compensation, probe/Kelvin arrangement. Fill instrument_id_wishlist.md before any actuation.
- G0 calibration still decides the boardview-vs-card match; every four-wire row is gated on it.
- Oscilloscopes exist only at the university (30 min, card must be carried) -> last step; milliohm meter local (friend, 5 min) -> before the DMM bench pass once identity is recorded.

## NEXT
- Run the bench sheet (BENCH_SHEET.md) first with an ordinary DMM; fill instrument_id_wishlist.md; open the M0 gate; then MILLIOHM_WORKSHEET.md.
