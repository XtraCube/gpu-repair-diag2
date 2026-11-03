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
- gen_milliohm.py -> milliohm_tests.json 41 (M0 4 M1 13 M2 3 M3 9 M4 12; every row authorization AWAITING-INSTRUMENT-CONFIRMATION) -> mk_milliohm_plan.py -> MILLIOHM_PLAN.md + MILLIOHM_WORKSHEET.md (41 row blocks); see Stage 7 for the current revision.

## Stage 5 - validators (DONE, 0 FAIL each)
- validate.py 2362 PASS / 0 FAIL; validate_mm.py 1913 / 0 (MM series - now retired, see Stage 7); validate_milliohm.py 3708 / 0 after the Stage 7 revision (was 3660 / 0 before it).
- Selfcheck trails: validate_selfcheck.py 6 mutations each caught (exit 1); validate_milliohm_selfcheck.py 8 mutations + baseline, 9 "caught", "mutations not caught: []" (re-run after Stage 7, still all caught).

## Stage 6 - documents (DONE)
- PLAN.md (DMM appendix) + BENCH_SHEET.md (28 rows, legend R1/R2/R3/R5 + procedure + per-block text) via mk_plan.py.
- MILLIOHM_PLAN.md + MILLIOHM_WORKSHEET.md via mk_milliohm_plan.py; instrument_shortlist.md + instrument_id_wishlist.md record candidate instruments with VERIFIED/SNIPPET/UNKNOWN tags - the borrowed meter's model is still UNKNOWN (no specs invented).
- Four-wire mission: M0 gate + instrument rows; M1 RS1/RS501 (force-current = large pads 1 and 4; voltage-sense = small pads 2 and 3; pairing UNVERIFIED -> pairing-check rows); M2 L44/L45; M3 the eight phase inductors (in-circuit effective resistance only); M4 low-resistance segments (comparable-segment table only).

## Stage 7 - M-series revision (DONE, 0 FAIL)
The M-series pass was revised (the DMM side - PLAN.md, BENCH_SHEET.md, tests.json, validate.py - was NOT touched; its 2362 PASS / 0 FAIL is unchanged and was not re-edited):
1. **M0 gate now states concrete limits** (new row M0-GATE-02 + LIMITS text in gen_milliohm.py, plus the envelope paragraph in MILLIOHM_narrative_head.md, the M0 group note in mk_milliohm_plan.py and the GATE ENVELOPE paragraph at the top of the worksheet). Use the LOWEST test current the instrument can be set to, prefer **100 mA or less**, never run a row above **1 A**; on `NVVDD` or any `PS_NVVDD_PHASEn` switch node require the compliance / open-circuit (test) voltage actually in use to be **0.5 V or less** and prefer a dry-circuit (no-force) mode there. Stated as an ENGINEERING JUDGEMENT of this plan, deliberately NOT as an instrument specification, so `instrument_shortlist.md` stays candidate-only and every instrument field stays `UNKNOWN`. If the borrowed meter cannot be set inside the envelope: record what it can be set to and **do not run M3** (the eight phase rows stay gated).
2. **M3 isolation replaced.** The old "needs isolation" wording is gone. New text (generated per row in gen_milliohm.py's `netlink`, and in the M3 group note, the tail narrative and the worksheet header) is netlist-based: VERIFIED, each phase switch-node net (`PS_NVVDD_PHASE1`..`PS_NVVDD_PHASE8`) has 15 members over 5 components, and the ONLY component of that net that also has a pad on `NVVDD` is that inductor itself (the other four are one DrMOS pad group, one cap of the 820pF class, one zero-value resistor, one lab test point such as `TP20.1`, which is on the phase net and NOT on `NVVDD`); INFERRED from that, inside the model, each phase inductor is the single DC link between its switch node and the shared `NVVDD` rail, so the eight readings should agree; DrMOS internals are UNKNOWN, so an outlier is a lead, not a verdict, and no soldering/heat step is ever a diagnostic here.
3. **M3 probe order rule** (in every M3 row, the group note, the head/tail narrative and the worksheet): probe `L21, L16, L22, L18, L24, L14, L26, L13`, then the same eight in reverse `L13, L26, L14, L24, L18, L22, L16, L21`; five or more readings per row per probe set; **two** probe sets per row with the probes removed and re-set between sets; record which order each value came from, so a one-set/one-polarity difference is an artefact, not a lead.
4. **Decision table** added to MILLIOHM_PLAN.md (`## Decision table`, in MILLIOHM_narrative_tail.md) and cross-referenced at the top of MILLIOHM_WORKSHEET.md: a reproducible single-phase outlier localizes attention only; the ONLY joint action it can open is the `T12` touch-up considered under the same two-condition rule the DMM plan uses for `J15` (localization PLUS through-hole padstack confirmation, `PAD_PTH_230C180P` dia 2.3 mm VERIFIED for the eight); soldering is never a diagnostic experiment and there is no heat step in this unpowered plan.
5. **MM sheet archived**: `MILLIOHM_SHEET.md` moved to `_archive/MILLIOHM_SHEET_MM_archive.md` with `_archive/README.md` explaining the retirement (the M-series replaces it). `validate_mm.py` now raises FileNotFoundError for the archived sheet - expected, recorded in `run_validate_mm_after_archive.out.txt`; the MM generators stay for provenance. Scratch probes moved to `_archive/scratch/`.
- Model facts added per M3 row (key `model_facts_from_file`): `phase_net`, `phase_net_members`, `phase_net_components`, `phase_net_other_components`, `phase_link_shared_component` (VERIFIED `[ref]`), `phase_side_test_point`, `single_modelled_link` ("VERIFIED: PS_NVVDD_PHASEn shares a component with NVVDD only through Lxx"), `probe_order_forward`, `probe_order_reverse`, plus the forward/reverse order strings and 5+/two-set basis in `comparability`.
- Run files: `run_gen_milliohm.out.txt`, `run_mk_milliohm_plan.out.txt` (coverage problems: 0; MILLIOHM_PLAN.md 100188 chars / 177 lines; MILLIOHM_WORKSHEET.md 150256 chars / 713 lines / 41 row blocks), `run_validate_milliohm.out.txt` (3708 PASS / 0 FAIL), `run_validate_milliohm_selfcheck.out.txt` (all 8 mutations caught).
- `next_if_suspicious` (added to the eight M3 measurement rows) is now printed in the worksheet blocks as "next step if the reading looks off (generated, not a repair decision)" plus a decision-table cross-reference line, so the field is actually used on the sheet and not left only in the JSON.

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
