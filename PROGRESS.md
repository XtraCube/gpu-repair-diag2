# PROGRESS - diag2/ unpowered-DMM plan (GenCAD MS-V397 file vs Lenovo BD3K88 card)

GOAL (unchanged since m00001): diagnostic plan for the intermittent Xid-79 fault using ONLY an
ordinary multimeter on a fully unpowered card. Card-vs-file match UNVERIFIED until G0 passes.

## Stage 1 - facts: DONE, VERIFIED (facts_check.py 117/117 PASS, MISMATCHES [])
- netlib.py = independent read-only .cad parser; file sha256 == oracle.file_sha256.
- Counts VERIFIED vs file+oracle: 1932 components, 1363 nets, 8700 NODE records; GND 2858 pins / 1160
  components; NVVDD 848/189; 5V 66; 12V 10; 12V_F 40; 12V_PEX6_8_F1 47; 12V_PEX6_8_INP 7/5.
- Disagreements kept, not absorbed: "GND 944 members" fits no definition; oracle `components` omits U6-U13,
  TP20, TP34 (netlib == MCP there); MCP sections_seen line ranges shifted one section; `12V_PEX8_6_INP`
  exists nowhere. Geometry VERIFIED: J15 through-hole (Ø2.819 mm holes, 4.200 mm pitch, mech holes Ø2.997 mm);
  RS1/RS501 pads 1,4 = 1.450x3.400 mm, pads 2,3 = 0.760x0.910 mm; U518 = 40-pin QFN + pin 41 GND, 0.400 mm
  pitch, BOTTOM, part number UNKNOWN (never named).

## Stage 2 - part model, bridges, paths: DONE, VERIFIED (unit_tests.py 39/39 PASS)
- classify() counts (sum 1932): cap 987, res 525, res0 206, ic 52, testpoint 51, unknown 37, ferrite 27,
  semi 18, ind 15, connector 9, shunt 5. dcr_ohms KNOWN only for res0 (0) and res (file value); ind/ferrite/
  shunt = None; uH/nH never stored or used as ohms.
- bridges.json (file padstack areas): RS1 {4,1} USER-ASSERTED, RS501 {4,1} INFERRED; a 4-pad part with an
  unresolvable 2-large/2-small split gets NO bridge; 27 ferrite beads (3-6 nets) refused, never traversed.
  paths(a,b,max_parts=3)+same_net(): 773 traversable parts, 580 nets with edges; never crosses ic/semi/cap.
  fixture_mini.cad (29 lines) + unit_tests.py: 39/39, including the bridges-optional cases.

## Stage 3 - expectation rules R1-R9: DONE (diag2/rules.py)
- rules.py is the single home of the rules: r1(a,b,net), r2(route,board), r3() (emits R3_SENTENCE exactly),
  r4(a,kind), r5(extra) with METER, r6(pad_note), r7(), r8(part_ref,board), r9(bridge); plus RULES, SUSPICIOUS,
  suspicious_if(), limits_text(), CLASS_BASELINE/CLASS_VALUE. gen_tests.py, mk_plan.py and validate.py import
  rules.py, so the legend and every test row come from the same code. No expected reading is ever typed by hand.

## Stage 4 - gen_tests.py -> tests.json: WRITTEN AND RUN (184 tests, ids unique)
- Groups implemented and emitted: G0 17 (5V star on TP13.1, GND star, J15.1/2/4), G1 16, G2 6, G3 22 (CN1
  fingers, RS501 bridge row, 2 RS501 PAIR rows, RS501 -> 12V_F pads), G4 6 (3 kelvin arms + 2 RS1 PAIR rows +
  RS1.2<->RS1.3 record-only), G5 40, G6 12 (rule R7 rail points), G7 21 (U518 pins 21-30 nets; paths found no
  passive-only route between the pin-21 and pin-30 nets), G8 44 (repeats of G1-G3, gentle-only).
- R2 records carry known_ohms + unknown_dcr_parts from the real route/unknown lists (G2 and G3 rows crossing
  RS1/L45/RS501 show 2); probe text names current/sense pads with file dims + nearest landmark distances.

## Stage 5 - validate.py: DONE (2362 checks PASS, 0 FAIL, exit 0)
- Independent .cad re-walk + its own DFS (never reuses gen_tests.py logic); self-checks its parse vs oracle
  (nets 1363, components 1932, node_records 8700).
- Checks: probe nets vs file+oracle; R1 only on a shared net; R3 only when its own search finds no route and the
  exact sentence is present; no uH/nH written as ohms; four-pad traversal names bridge+status; no 0.4 mm IC-pin
  probe; no numeric rail threshold; G0 all-R1 and first; G8 gentle-only via denial-span scan; solder/touch-up needs
  BOTH conditions; rendered short line matches its row's full text and unknown_dcr_parts field; bench covers J15.6/7/8
  and every CN1 12V finger; no "one net"/"sense pad" for pads 1/4 in the bench text.
- validate_selfcheck.py: 6 deliberate corruptions, each caught (exit 1 each); temp mut_*.json files removed.

## Stage 6 - sheets: DONE (mk_plan.py)
- PLAN.md 129,874 B / 460 lines (184 rows; full R1-R9 legend + safety near the top). BENCH_SHEET.md 14,552 B /
  100 lines / 28 rows (cap 30), short legend only: G0 (4 shortest 5V spans, J15.1/2/4 vs TP10.1, TP10-TP11,
  TP10-TP14) -> G1 (J15.6/7/8 -> C190.1, RS1.4 -> J15.7, RS1.1 -> L45.1) -> G2 (J15.6/7/8 -> L45.2) -> G3 (CN1.A2-A3,
  A2-B1, A2-B2, A2-B3, RS501.1-4, CN1.A2-C122.1) -> G6 (five rail points). "if suspicious" once per block; rows keep
  id, probes, net pair, mm, rule + short expected, result column; 10-repeat flicker procedure above G1 (gentle J15
  body movement only, flicker -> SUSPICIOUS).
- Revision pass applied to rules.py, gen_tests.py, mk_plan.py, validate.py, PLAN_narrative_*.md, BENCH_SHEET.md:
  real unknown-DCR counts; discharge = unplug, wait, baseline with probes touched together OFF the card; G6 mode
  "DC volts: expect about 0 V (card unpowered) | resistance | diode both directions"; pairing rows RECORD_ONLY with
  CH1_/CH2_ name evidence labelled INFERRED; G7 fine-needle note; prose fixes in (a),(b),(e),(f), section 2; no invented
  terms; pad roles current/sense + coordinate landmarks.

## Open problems / honest limits
- File-vs-card match UNVERIFIED until G0 runs on the physical card; nothing measured here (no hardware access) so all
  numbers are model expectations from the file, never specifications.
- An unpowered DMM mostly cannot see (e) GPU/GDDR6 BGA joints or load-only faults: static tests can pass while the fault
  persists; G8 is gentle-only and says so.
- UNKNOWN: RS1/RS501 sense-to-current pairing (record-only rows, no expected value), U518 part identity, DCR of
  inductors/ferrites/shunts. Clock and watt numbers are LOCK settings and measured values (model estimates).

## NEXT (real next step)
- STOP GATE 2 printed in this turn, then wait for the user. Real progress needs the user: run G0 on the card and fill
  the empty results table in BENCH_SHEET.md (and PLAN.md); no reading yet supports or rules out any hypothesis (a)-(f).
