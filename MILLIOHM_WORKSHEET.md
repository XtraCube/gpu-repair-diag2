# MILLIOHM_WORKSHEET - one block per row, fill in ink or a photo

Rules that apply to every block: card out of the PC, unplugged, unpowered, flat and fully supported; check for residual voltage before any resistance row; record the instrument test current and test temperature with the readings; five or more stable readings without moving the probes, then remove and replace the probes and take the same number again; report mean, minimum, maximum and spread for each set; never drag probes across adjacent pads; never press an SMD part, bend the PCB or work near the GPU or GDDR6 BGA packages; no heating of any kind; if a reading cannot land cleanly on one pad, write SKIP and move on.

Write three separate numbers where they exist: (1) measured reading in the meter's units, (2) the model reference (only where the file states a value), (3) what is inferred. Never merge them.

AUTHORIZATION: AWAITING-INSTRUMENT-CONFIRMATION - until the instrument record in the M0 rows is filled (model, genuine four-terminal Kelvin capability, range and resolution, accuracy, test current, maximum test current / compliance voltage, current reversal or thermoelectric EMF compensation, probe and Kelvin clip arrangement, test temperature), do not put probes on populated GPU circuitry. Fill the instrument line of the first measurement row from what the instrument itself shows, and keep the two input channels separate.
Every reading taken here is an IN-CIRCUIT EFFECTIVE RESISTANCE unless the row proves there is no other model path; it is not an isolated part value (rule K3). A set whose spread is larger than the difference being investigated cannot answer the question - repeat or re-place the probes.

SAFETY FOR EVERY BLOCK (rule K7): the card stays out of the PC, disconnected and unpowered; check for residual voltage on both rails before any resistance row; the meter is never a bench supply and never injects power into the GPU; never drag probes across adjacent pads - set down, lift, re-set; never lift a component terminal and never desolder anything to get a measurement; no hot air, no heat gun, no hair dryer, no heating of any kind; Kelvin clips on through-hole or large pads only, never on a 0.4 mm-pitch IC pin.

Source data: milliohm_tests.json holds every generated row with its full generated text (expected, can establish, cannot establish, isolation, comparability, model facts). The instrument candidates and their tagged numbers are in instrument_shortlist.md; the fields still to record are in instrument_id_wishlist.md.

## 1. M0-GATE-01  (M0 / gate)
- probes: no probes (model/instrument row)
- arrangement + clip fit: no probes touched
- polarity order: n/a
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K0 GATE (blocks every measurement row). Do not run any measurement on populated GPU circuitry until the instrument's test current and test/compliance voltage have been recorded and checked for suitability against the segment being measured. Until then every row below is a plan row, not an authorized measurement: probe placement, expected behaviour and safety may be read; the actuation is blocked. Instrument specification status: UNKNOWN. K7 SAFETY. The card stays out of the PC, disconnected and unpowered. Before any resistance row: a residual-voltage check with the meter's DC-volts mode (where the meter has one) or the ordinary DMM, on both rails, before probes go on the circuitry. The milliohm meter is never used as a bench supply and never injects power into the GPU - its force current is a measurement force inside the instrument's own compliance limit, not a supply to the card. Never  ...
- can establish: can establish: nothing - this row exists to stop actuation
- cannot establish: cannot establish: anything about the card
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: n/a
- model facts from the file (VERIFIED): 
- this row is not a card measurement: fill the identity or gate fields above it, then write what changed here: ____

## 2. M0-INSTRUMENT-01  (M0 / instrument)
- probes: no probes (model/instrument row)
- arrangement + clip fit: no probes touched
- polarity order: n/a
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K1 INSTRUMENT (record before measuring). Fill these fields from the instrument or its manual, never from memory: manufacturer, exact model, four-terminal (true Kelvin) support, measurement range, resolution, accuracy specification, available test currents, maximum test current, compliance / maximum test voltage, current-reversal or thermoelectric EMF compensation, probe and Kelvin-clip arrangements (jaw opening, wire size, spacing). Each field is VERIFIED only when a photo/manual line is quoted; otherwise it stays UNKNOWN. The candidate-instrument table in diag2/instrument_shortlist.md is background with sources; it is not this instrument. Model identity status: UNKNOWN. Fields filled so far: none. Every field is UNKNOWN.
- can establish: can establish: the instrument's suitability envelope only
- cannot establish: cannot establish: any card property
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: n/a
- model facts from the file (VERIFIED): 
- this row is not a card measurement: fill the identity or gate fields above it, then write what changed here: ____

## 3. M0-SUITABILITY-01  (M0 / gate)
- probes: no probes (model/instrument row)
- arrangement + clip fit: no probes touched
- polarity order: n/a
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K8 BRIDGE / FORCE-SENSE ON A COLD CARD (limits what the arrangement can do). A force-current plus sense-probe arrangement answers 'is the internal path there without disturbing flow' - that is a Kelvin bridge test. Whether it works with this instrument depends on its test current and the sense pads' behaviour: instrument test current UNKNOWN (no test current recorded). If the sense pair does not respond, the row is inconclusive - that is a property of the arrangement on a cold joint, not a finding about the joint. Record the response, do not infer a defect from its absence. K7 SAFETY. The card stays out of the PC, disconnected and unpowered. Before any resistance row: a residual-voltage check with the meter's DC-volts mode (where the meter has one) or the ordinary DMM, on both rails, before probes go on the circuitry. The milliohm meter is never used as a bench supply and never injects p ...
- can establish: can establish: whether the arrangement is safe and able to respond at all
- cannot establish: cannot establish: any joint or part condition
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: n/a
- model facts from the file (VERIFIED): 
- this row is not a card measurement: fill the identity or gate fields above it, then write what changed here: ____

## 4. M1-RS1-BRIDGE-A-B  (M1 / measurement)
- probes: force-A = RS1.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad, clip on the solder tail/side of that pad, do not drag; force-B = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad; sense-V+ = RS1.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad; sense-V- = RS1.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad
- arrangement + clip fit: four-terminal force-current + voltage-sense (Kelvin bridge arrangement); the manufacturer's recommended Kelvin arrangement is used only after the terminal roles above are confirmed physically on the card pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: force on 1->4, sense on 2->3; record the polarity actually used
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K2 FORCE / SENSE arrangement. Force-current terminals: RS1.1 <-> RS1.4 (large padstacks; areas mm^2 from the file). Voltage-sense terminals: RS1.2 <-> RS1.3 (small padstacks). Terminal roles: Terminal roles come from the file's own geometry: on the four-pad parts the two pads with the large padstacks are the current-carrying terminals, the two with small padstacks are the sense terminals (INFERRED from the pad areas and the channel tags in the net names). Which sense pad pairs with which current pad is UNKNOWN and is what a pairing-check row tests. Record: the force probe locations, the voltage-sense probe locations, the measurement polarity (and take the reversed-polarity set), the instrument test current (UNKNOWN until K1 is filled), and the test temperature. Do not assume the measured value is the isolated shunt resistance merely because the meter uses four-wire measurement: Labelled  ...
- can establish: can establish: that the large-pad pair carries the flow under the instrument's force, and (with the sense probes on a small-pad pair) whether the sense pair reports a bridge - i.e. whether the internal path is present without disturbing the flow. cannot establish: an isolated ohm value of the part; the part's identity; which sense pad pairs with which current pad, unless a pairing-check row shows it. bridge response (sense pair reacts) or no response
- cannot establish: an isolated ohm value of the shunt; which sense pad pairs with which current pad (a pairing row is needed)
- isolation procedure if needed (named, NOT performed here): isolation that would be needed: work the channel between two known-good points outside this part, with the part's own terminals bypassed - NOT performed here
- comparable only with: {"basis": "SHAPE RSENSE_VIRTUAL_04_SMD_2512 0 0 and DEVICE 0.005ohm from the file", "same-shape counterpart": "RS501 (see the comparison row)"}
- model facts from the file (VERIFIED): nets: {'RS1.1': ['12V_PEX6_8_INN'], 'RS1.2': ['12V_PEX6_8_CH2_INN'], 'RS1.3': ['12V_PEX6_8_CH2_INP'], 'RS1.4': ['12V_PEX6_8_INP']}; span_force_mm: 6.7; span_sense_mm: 5.1; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}; bridge_entry_from_bridges_json: ['4', '1', 'USER-ASSERTED']
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 5. M1-RS1-BRIDGE-B-A  (M1 / measurement)
- probes: force-A = RS1.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad, clip on the solder tail/side of that pad, do not drag; force-B = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad; sense-V+ = RS1.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad; sense-V- = RS1.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad
- arrangement + clip fit: four-terminal force-current + voltage-sense (Kelvin bridge arrangement); the manufacturer's recommended Kelvin arrangement is used only after the terminal roles above are confirmed physically on the card pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: force on 4->1, sense on 3->2; record the polarity actually used
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K2 FORCE / SENSE arrangement. Force-current terminals: RS1.1 <-> RS1.4 (large padstacks; areas mm^2 from the file). Voltage-sense terminals: RS1.2 <-> RS1.3 (small padstacks). Terminal roles: Terminal roles come from the file's own geometry: on the four-pad parts the two pads with the large padstacks are the current-carrying terminals, the two with small padstacks are the sense terminals (INFERRED from the pad areas and the channel tags in the net names). Which sense pad pairs with which current pad is UNKNOWN and is what a pairing-check row tests. Record: the force probe locations, the voltage-sense probe locations, the measurement polarity (and take the reversed-polarity set), the instrument test current (UNKNOWN until K1 is filled), and the test temperature. Do not assume the measured value is the isolated shunt resistance merely because the meter uses four-wire measurement: Labelled  ...
- can establish: can establish: that the large-pad pair carries the flow under the instrument's force, and (with the sense probes on a small-pad pair) whether the sense pair reports a bridge - i.e. whether the internal path is present without disturbing the flow. cannot establish: an isolated ohm value of the part; the part's identity; which sense pad pairs with which current pad, unless a pairing-check row shows it. bridge response (sense pair reacts) or no response
- cannot establish: an isolated ohm value of the shunt; which sense pad pairs with which current pad (a pairing row is needed)
- isolation procedure if needed (named, NOT performed here): isolation that would be needed: work the channel between two known-good points outside this part, with the part's own terminals bypassed - NOT performed here
- comparable only with: {"basis": "SHAPE RSENSE_VIRTUAL_04_SMD_2512 0 0 and DEVICE 0.005ohm from the file", "same-shape counterpart": "RS501 (see the comparison row)"}
- model facts from the file (VERIFIED): nets: {'RS1.1': ['12V_PEX6_8_INN'], 'RS1.2': ['12V_PEX6_8_CH2_INN'], 'RS1.3': ['12V_PEX6_8_CH2_INP'], 'RS1.4': ['12V_PEX6_8_INP']}; span_force_mm: 6.7; span_sense_mm: 5.1; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}; bridge_entry_from_bridges_json: ['4', '1', 'USER-ASSERTED']
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 6. M1-RS1-4W-ENDTOEND  (M1 / measurement)
- probes: probe-A = RS1.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm; probe-B = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire (Kelvin clips on the two large pads) pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B then B-A (record both)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the file states DEVICE 0.005ohm for this part (a shunt-class marker, not a specification) K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets ({'ic': 0, 'semi': 0} IC/semiconductor members shar ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: that a reading is the isolated DCR of the shunt; the shunt's DCR is kept UNKNOWN in the part model
- isolation procedure if needed (named, NOT performed here): bypass the part from known-good points on both sides (named, not performed)
- comparable only with: {"basis": "same SHAPE RSENSE_VIRTUAL_04_SMD_2512 0 0, same DEVICE 0.005ohm", "comparable-with": "RS501"}
- model facts from the file (VERIFIED): device_stated_by_file: 0.005ohm; dcr_model: UNKNOWN (shunt class: the part model never stores a milliohm DEVICE value as ohms); known_ohms_model: None
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 7. M1-RS1-PAIR-2-1  (M1 / pairing-check)
- probes: probe-A = RS1.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS1.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_PEX6_8_CH2_INN'] vs ['12V_PEX6_8_INN']; a bridge entry only exists for ['4', '1'] with status USER-ASSERTED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and the  ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS1.1': ['12V_PEX6_8_INN'], 'RS1.2': ['12V_PEX6_8_CH2_INN']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 8. M1-RS1-PAIR-3-4  (M1 / pairing-check)
- probes: probe-A = RS1.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_PEX6_8_CH2_INP'] vs ['12V_PEX6_8_INP']; a bridge entry only exists for ['4', '1'] with status USER-ASSERTED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and the  ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS1.3': ['12V_PEX6_8_CH2_INP'], 'RS1.4': ['12V_PEX6_8_INP']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 9. M1-RS1-PAIR-2-3  (M1 / pairing-check)
- probes: probe-A = RS1.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS1.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_PEX6_8_CH2_INN'] vs ['12V_PEX6_8_CH2_INP']; a bridge entry only exists for ['4', '1'] with status USER-ASSERTED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and  ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS1.2': ['12V_PEX6_8_CH2_INN'], 'RS1.3': ['12V_PEX6_8_CH2_INP']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 10. M1-RS501-BRIDGE-A-B  (M1 / measurement)
- probes: force-A = RS501.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad, clip on the solder tail/side of that pad, do not drag; force-B = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad; sense-V+ = RS501.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad; sense-V- = RS501.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad
- arrangement + clip fit: four-terminal force-current + voltage-sense (Kelvin bridge arrangement); the manufacturer's recommended Kelvin arrangement is used only after the terminal roles above are confirmed physically on the card pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: force on 1->4, sense on 2->3; record the polarity actually used
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K2 FORCE / SENSE arrangement. Force-current terminals: RS501.1 <-> RS501.4 (large padstacks; areas mm^2 from the file). Voltage-sense terminals: RS501.2 <-> RS501.3 (small padstacks). Terminal roles: Terminal roles come from the file's own geometry: on the four-pad parts the two pads with the large padstacks are the current-carrying terminals, the two with small padstacks are the sense terminals (INFERRED from the pad areas and the channel tags in the net names). Which sense pad pairs with which current pad is UNKNOWN and is what a pairing-check row tests. Record: the force probe locations, the voltage-sense probe locations, the measurement polarity (and take the reversed-polarity set), the instrument test current (UNKNOWN until K1 is filled), and the test temperature. Do not assume the measured value is the isolated shunt resistance merely because the meter uses four-wire measurement: L ...
- can establish: can establish: that the large-pad pair carries the flow under the instrument's force, and (with the sense probes on a small-pad pair) whether the sense pair reports a bridge - i.e. whether the internal path is present without disturbing the flow. cannot establish: an isolated ohm value of the part; the part's identity; which sense pad pairs with which current pad, unless a pairing-check row shows it. bridge response (sense pair reacts) or no response
- cannot establish: an isolated ohm value of the shunt; which sense pad pairs with which current pad (a pairing row is needed)
- isolation procedure if needed (named, NOT performed here): isolation that would be needed: work the channel between two known-good points outside this part, with the part's own terminals bypassed - NOT performed here
- comparable only with: {"basis": "SHAPE RSENSE_VIRTUAL_04_SMD_2512 MIRRORY FLIP and DEVICE 0.005ohm from the file", "same-shape counterpart": "RS1 (see the comparison row)"}
- model facts from the file (VERIFIED): nets: {'RS501.1': ['12V'], 'RS501.2': ['12V_CH1_INP'], 'RS501.3': ['12V_CH1_INN'], 'RS501.4': ['12V_INN']}; span_force_mm: 6.7; span_sense_mm: 5.1; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}; bridge_entry_from_bridges_json: ['4', '1', 'INFERRED']
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 11. M1-RS501-BRIDGE-B-A  (M1 / measurement)
- probes: force-A = RS501.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad, clip on the solder tail/side of that pad, do not drag; force-B = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - large current pad; sense-V+ = RS501.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad; sense-V- = RS501.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm - small sense pad
- arrangement + clip fit: four-terminal force-current + voltage-sense (Kelvin bridge arrangement); the manufacturer's recommended Kelvin arrangement is used only after the terminal roles above are confirmed physically on the card pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: force on 4->1, sense on 3->2; record the polarity actually used
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K2 FORCE / SENSE arrangement. Force-current terminals: RS501.1 <-> RS501.4 (large padstacks; areas mm^2 from the file). Voltage-sense terminals: RS501.2 <-> RS501.3 (small padstacks). Terminal roles: Terminal roles come from the file's own geometry: on the four-pad parts the two pads with the large padstacks are the current-carrying terminals, the two with small padstacks are the sense terminals (INFERRED from the pad areas and the channel tags in the net names). Which sense pad pairs with which current pad is UNKNOWN and is what a pairing-check row tests. Record: the force probe locations, the voltage-sense probe locations, the measurement polarity (and take the reversed-polarity set), the instrument test current (UNKNOWN until K1 is filled), and the test temperature. Do not assume the measured value is the isolated shunt resistance merely because the meter uses four-wire measurement: L ...
- can establish: can establish: that the large-pad pair carries the flow under the instrument's force, and (with the sense probes on a small-pad pair) whether the sense pair reports a bridge - i.e. whether the internal path is present without disturbing the flow. cannot establish: an isolated ohm value of the part; the part's identity; which sense pad pairs with which current pad, unless a pairing-check row shows it. bridge response (sense pair reacts) or no response
- cannot establish: an isolated ohm value of the shunt; which sense pad pairs with which current pad (a pairing row is needed)
- isolation procedure if needed (named, NOT performed here): isolation that would be needed: work the channel between two known-good points outside this part, with the part's own terminals bypassed - NOT performed here
- comparable only with: {"basis": "SHAPE RSENSE_VIRTUAL_04_SMD_2512 MIRRORY FLIP and DEVICE 0.005ohm from the file", "same-shape counterpart": "RS1 (see the comparison row)"}
- model facts from the file (VERIFIED): nets: {'RS501.1': ['12V'], 'RS501.2': ['12V_CH1_INP'], 'RS501.3': ['12V_CH1_INN'], 'RS501.4': ['12V_INN']}; span_force_mm: 6.7; span_sense_mm: 5.1; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}; bridge_entry_from_bridges_json: ['4', '1', 'INFERRED']
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 12. M1-RS501-4W-ENDTOEND  (M1 / measurement)
- probes: probe-A = RS501.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm; probe-B = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire (Kelvin clips on the two large pads) pad-centre span 6.7 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B then B-A (record both)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the file states DEVICE 0.005ohm for this part (a shunt-class marker, not a specification) K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets ({'ic': 0, 'semi': 0} IC/semiconductor members shar ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: that a reading is the isolated DCR of the shunt; the shunt's DCR is kept UNKNOWN in the part model
- isolation procedure if needed (named, NOT performed here): bypass the part from known-good points on both sides (named, not performed)
- comparable only with: {"basis": "same SHAPE RSENSE_VIRTUAL_04_SMD_2512 MIRRORY FLIP, same DEVICE 0.005ohm", "comparable-with": "RS1"}
- model facts from the file (VERIFIED): device_stated_by_file: 0.005ohm; dcr_model: UNKNOWN (shunt class: the part model never stores a milliohm DEVICE value as ohms); known_ohms_model: None
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 13. M1-RS501-PAIR-2-1  (M1 / pairing-check)
- probes: probe-A = RS501.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS501.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_CH1_INP'] vs ['12V']; a bridge entry only exists for ['4', '1'] with status INFERRED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and the two sets side by side ( ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS501.1': ['12V'], 'RS501.2': ['12V_CH1_INP']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 14. M1-RS501-PAIR-3-4  (M1 / pairing-check)
- probes: probe-A = RS501.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_CH1_INN'] vs ['12V_INN']; a bridge entry only exists for ['4', '1'] with status INFERRED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and the two sets side by si ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS501.3': ['12V_CH1_INN'], 'RS501.4': ['12V_INN']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 15. M1-RS501-PAIR-2-3  (M1 / pairing-check)
- probes: probe-A = RS501.2 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm; probe-B = RS501.3 at pad PAD_PSM_076X091R_OFFSET, 0.76 x 0.91 mm
- arrangement + clip fit: four-wire, two points on one part
- polarity order: both polarities recorded
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): RECORD ONLY, NO EXPECTED VALUE: the internal path of a four-pad part is UNKNOWN. The net-name evidence in the file: ['12V_CH1_INP'] vs ['12V_CH1_INN']; a bridge entry only exists for ['4', '1'] with status INFERRED. Read the row as a pairing observation, never as an ohm expectation. K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the user's stated criterion: nominal from the file where the file states a value, plus the spread of the user's own repeated readings, plus the repeatability of the probe placement. A difference is only interesting if it is stable across repeats and larger than the spread. K6 READING PROTOCOL (required on every numeric row). 5 or more stable readings without moving the probes; then remove and replace the probes and take the same set again. Report mean, minimum, maximum and spread for each set, and the two sets side b ...
- can establish: a pairing observation (which two terminals respond together)
- cannot establish: the part's ohm value, a defect verdict, or that the pairing generalises to the other part
- isolation procedure if needed (named, NOT performed here): n/a
- comparable only with: n/a
- model facts from the file (VERIFIED): nets: {'RS501.2': ['12V_CH1_INP'], 'RS501.3': ['12V_CH1_INN']}; pad_areas_mm2: {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 16. M1-CMP-RS1-RS501  (M1 / comparison)
- probes: RS1-force-A = RS1.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - RS1 force A; put the clip on the outer half of the pad, do not drag it onto a neighbour; RS1-force-B = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - RS1 force B; put the clip on the outer half of the pad, do not drag it onto a neighbour; RS501-force-A = RS501.1 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - RS501 force A; put the clip on the outer half of the pad, do not drag it onto a neighbour; RS501-force-B = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm - RS501 force B; put the clip on the outer half of the pad, do not drag it onto a neighbour
- arrangement + clip fit: same arrangement used twice, in the same session, without moving the meter or wires
- polarity order: identical polarity order on both
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K4 COMPARABILITY. Only these segments may be compared with this one: RS501 against RS1. Basis (from the file): identical SHAPE RSENSE_VIRTUAL_04_SMD_2512 0 0 (RS501 is MIRROERY FLIP on layer BOTTOM), identical DEVICE 0.005ohm, identical pad areas {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93} vs {'1': 4.93, '2': 0.692, '3': 0.692, '4': 4.93}, identical channel role (each is the shunt of one input channel). Compare with identical probe type, identical span, identical polarity order, identical force/sense arrangement, same meter, same session. Anything not in that list is not comparable (different span, different pad size, different channel role, or a different part shape). K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than tw ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies.
- cannot establish: an absolute ohm value for either part; which channel caused the load fault
- isolation procedure if needed (named, NOT performed here): a comparison needs no isolation; the isolation that WOULD be needed for an absolute value is an unpowered fixture bypass of one side - named, NOT performed
- comparable only with: n/a RS1: SHAPE RSENSE_VIRTUAL_04_SMD_2512 0 0, LAYER TOP, ROTATION 0.00, RS501: SHAPE RSENSE_VIRTUAL_04_SMD_2512 MIRRORY FLIP, LAYER BOTTOM, ROTATION 270.00
- model facts from the file (VERIFIED): 
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 17. M2-L45-4W-DCR  (M2 / measurement)
- probes: probe-A = L45.1 at pad PAD_SMD114X110, 2.896 x 2.794 mm - clip on the pad, on the side away from the other pad; do not drag; probe-B = L45.2 at pad PAD_SMD114X110, 2.896 x 2.794 mm
- arrangement + clip fit: four-wire (Kelvin clips), identical placement for both inductors of the pair pad-centre span 6.8 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A, record both
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L45 DEVICE 1uH_CHK_S2_8_7X8_1_3 in the file is an inductance-class marker; it is never an ohm value and never converted K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets ({'ic': 25, 'semi' ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself. and a repeatability figure
- cannot establish: isolated DCR (there are alternate paths through the channel and through semiconductor circuitry the model cannot see)
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: {"basis": "nets 12V_PEX6_8_INN / 12V_PEX6_8_F1; SHAPE CHK_S2_8_7X8_1_3 0 0; DEVICE 1uH_CHK_S2_8_7X8_1_3"}
- model facts from the file (VERIFIED): nets: {'L45.1': ['12V_PEX6_8_INN'], 'L45.2': ['12V_PEX6_8_F1']}; span_mm: 6.8; known_ohms_model: None; model_class: ind (DCR UNKNOWN in the part model); alt_paths_model_count: 0; other_model_paths: []; pads: {'1': 'pad PAD_SMD114X110, 2.896 x 2.794 mm', '2': 'pad PAD_SMD114X110, 2.896 x 2.794 mm'}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 18. M2-L44-4W-DCR  (M2 / measurement)
- probes: probe-A = L44.1 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm - clip on the pad, on the side away from the other pad; do not drag; probe-B = L44.2 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm
- arrangement + clip fit: four-wire (Kelvin clips), identical placement for both inductors of the pair pad-centre span 4.59 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A, record both
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L44 DEVICE 1uH_IND_NONRKO_SMD_055X052 in the file is an inductance-class marker; it is never an ohm value and never converted K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets ({'ic': 15,  ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself. and a repeatability figure
- cannot establish: isolated DCR (there are alternate paths through the channel and through semiconductor circuitry the model cannot see)
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: {"basis": "nets 12V_INN / 12V_F; SHAPE IND_NONRKO_SMD_055X052 0 0; DEVICE 1uH_IND_NONRKO_SMD_055X052"}
- model facts from the file (VERIFIED): nets: {'L44.1': ['12V_INN'], 'L44.2': ['12V_F']}; span_mm: 4.59; known_ohms_model: None; model_class: ind (DCR UNKNOWN in the part model); alt_paths_model_count: 0; other_model_paths: []; pads: {'1': 'pad PAD_PSM_170X250R, 1.7 x 2.5 mm', '2': 'pad PAD_PSM_170X250R, 1.7 x 2.5 mm'}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 19. M2-CMP-L44-L45  (M2 / comparison)
- probes: L44-point-1 = L44.1 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm - L44 point 1; put the clip on the outer half of the pad, do not drag it onto a neighbour; L44-point-2 = L44.2 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm - L44 point 2; put the clip on the outer half of the pad, do not drag it onto a neighbour; L45-point-1 = L45.1 at pad PAD_SMD114X110, 2.896 x 2.794 mm - L45 point 1; put the clip on the outer half of the pad, do not drag it onto a neighbour; L45-point-2 = L45.2 at pad PAD_SMD114X110, 2.896 x 2.794 mm - L45 point 2; put the clip on the outer half of the pad, do not drag it onto a neighbour
- arrangement + clip fit: identical four-wire arrangement, same session, same polarity order
- polarity order: record both
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K4 COMPARABILITY. Only these segments may be compared with this one: L45 and L44 with each other only under this condition. Basis (from the file): NOT directly comparable: different SHAPE (IND_NONRKO_SMD_055X052 0 0 vs CHK_S2_8_7X8_1_3 0 0), different pad size (pad PAD_PSM_170X250R, 1.7 x 2.5 mm vs pad PAD_SMD114X110, 2.896 x 2.794 mm), different span, different channel (slot plug vs 8-pin). Same class only (both are 1uH-class markers in DEVICE, which is not an ohm value). Compare each with itself across repeats instead.. Compare with identical probe type, identical span, identical polarity order, identical force/sense arrangement, same meter, same session. Anything not in that list is not comparable (different span, different pad size, different channel role, or a different part shape). K5 NO ARBITRARY THRESHOLD. Do not impose a milliohm pass/fail number. The decision comes from the use ...
- can establish: only that two different segments read differently, which does not isolate a cause
- cannot establish: a defect in either part
- isolation procedure if needed (named, NOT performed here): a comparison needs no isolation; the isolation that WOULD be needed for an absolute value is an unpowered fixture bypass of one side - named, NOT performed
- comparable only with: n/a L44: SHAPE IND_NONRKO_SMD_055X052 0 0, LAYER TOP, ROTATION 90.00, L45: SHAPE CHK_S2_8_7X8_1_3 0 0, LAYER TOP, ROTATION 89.99
- model facts from the file (VERIFIED): alt_paths_model_count: 0
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 20. M3-L21-4W-DCR  (M3 / measurement)
- probes: probe-A = L21.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L21.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L21 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L21.1': ['PS_NVVDD_PHASE1'], 'L21.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 21. M3-L16-4W-DCR  (M3 / measurement)
- probes: probe-A = L16.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L16.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L16 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L16.1': ['PS_NVVDD_PHASE2'], 'L16.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 22. M3-L22-4W-DCR  (M3 / measurement)
- probes: probe-A = L22.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L22.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L22 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L22.1': ['PS_NVVDD_PHASE3'], 'L22.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 23. M3-L18-4W-DCR  (M3 / measurement)
- probes: probe-A = L18.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L18.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L18 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L18.1': ['PS_NVVDD_PHASE4'], 'L18.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 24. M3-L24-4W-DCR  (M3 / measurement)
- probes: probe-A = L24.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L24.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L24 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L24.1': ['PS_NVVDD_PHASE5'], 'L24.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 25. M3-L14-4W-DCR  (M3 / measurement)
- probes: probe-A = L14.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L14.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L14 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L14.1': ['PS_NVVDD_PHASE6'], 'L14.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 26. M3-L26-4W-DCR  (M3 / measurement)
- probes: probe-A = L26.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L26.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L26 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L26.1': ['PS_NVVDD_PHASE7'], 'L26.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 27. M3-L13-4W-DCR  (M3 / measurement)
- probes: probe-A = L13.1 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - through-hole pad; clip on the hole's rim, not on the pad face centre; probe-B = L13.2 at through-hole pad PAD_PTH_230C180P, dia 2.3 mm - this pad is shared by every phase (net NVVDD)
- arrangement + clip fit: four-wire; the same clip pair, the same span, the same polarity order for all eight rows pad-centre span 7.58 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B for all eight, then B-A for all eight (record both orders)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: L13 DEVICE 0.22uH is an inductance-class marker, never an ohm value K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (NVVDD carries 848 members including {'ic': 660, 'semi': 0} IC/semicon ...
- can establish: can establish: that two physically comparable segments read apart or together under identical conditions. cannot establish: an absolute defect verdict without a threshold the user states and justifies. plus the eight-way ordering of the readings
- cannot establish: isolated DCR of one inductor (the eight share the NVVDD rail, and semiconductor circuitry the model cannot see sits on it)
- isolation procedure if needed (named, NOT performed here): named: bypass the other seven phases, or measure the stage net at points that do not share NVVDD - fixture required, NOT performed
- comparable only with: {"basis": "identical shape/device/pad/span", "comparable-set": ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]}
- model facts from the file (VERIFIED): nets: {'L13.1': ['PS_NVVDD_PHASE8'], 'L13.2': ['NVVDD']}; span_mm: 7.58; known_ohms_model: None; model_class: ind (DCR UNKNOWN); alt_paths_model_count: 0; other_model_paths: []; nvvdd_members: 848; semis_on_nvvdd: {'ic': 660, 'semi': 0}
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 28. M3-XPHASE-PATHS  (M3 / observation)
- probes: no probes (model/instrument row)
- arrangement + clip fit: model observation, no probes
- polarity order: n/a
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): The model finds 1 passive-only route(s) between the phase-1 net and the phase-2 net within 3 parts, all through ['L21', 'L16'] and the shared net NVVDD. So two phase readings are not independent measurements of two parts. K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets ({'ic': 660, 'semi': 0} IC/semiconductor members sit on NVVDD; 27 multi-net ferrite-class parts are not crossed by the model). So unless the segment is provably alone, the reading is an in-circuit effective resistance, not an isolated DCR. The isolation procedure that would be needed is named but NOT performed automatically: n/a K7 SAFETY. The card stays out of the PC, disconnected and unpowered. Before any resistance row: a residual-voltage check wit ...
- can establish: that the readings are linked, which is why a spread among them is not automatically a fault
- cannot establish: any isolated per-phase value
- isolation procedure if needed (named, NOT performed here): Labelled IN-CIRCUIT EFFECTIVE RESISTANCE unless the model shows no alternate path and no semiconductor or unknown-DCR part lies on it. A four-wire instrument removes lead resistance from the measurement; it does not isolate one part's DCR from the circuit around it. Named here: bypass only this segment between two known-good points on the same nets, with the card still unpowered and a fixture - NOT performed in this pass
- comparable only with: n/a
- model facts from the file (VERIFIED): nvvdd_members: 848
- this row is not a card measurement: fill the identity or gate fields above it, then write what changed here: ____

## 29. M4-J156-INP-C191  (M4 / measurement)
- probes: probe-A = J15.6 at solder tail of connector pin 6 (through-hole connector, through-hole pad PAD_R111D71_PT, dia 2.819 mm); probe-B = C191.1 at pad PAD_PSM_040X050, 0.4 x 0.5 mm - capacitor pad on net 12V_PEX6_8_INP, clip at the outer edge of the pad
- arrangement + clip fit: four-wire Kelvin clips; both points on the SAME net in the file pad-centre span 6.73 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A (record both)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: no part is crossed: this is a same-net segment, so the model states no ohm value for it K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (copper plane, vias and ferrite-class beads betwee ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: whether a difference comes from a joint, a via, a copper plane or the placement
- isolation procedure if needed (named, NOT performed here): closer points on the same net (named, not performed)
- comparable only with: {"same-net": "12V_PEX6_8_INP", "span_mm": 6.73}
- model facts from the file (VERIFIED): span_mm: 6.73; alt_paths_model_count: 0; members: 7
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 30. M4-J157-INP-C190  (M4 / measurement)
- probes: probe-A = J15.7 at solder tail of connector pin 7 (through-hole connector, through-hole pad PAD_R111D71_PT, dia 2.819 mm); probe-B = C190.1 at pad PAD_PSM_070X090RR_OFFSET_025, size not resolvable from the file - capacitor pad on net 12V_PEX6_8_INP, clip at the outer edge of the pad
- arrangement + clip fit: four-wire Kelvin clips; both points on the SAME net in the file pad-centre span 5.88 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A (record both)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: no part is crossed: this is a same-net segment, so the model states no ohm value for it K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (copper plane, vias and ferrite-class beads betwee ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: whether a difference comes from a joint, a via, a copper plane or the placement
- isolation procedure if needed (named, NOT performed here): closer points on the same net (named, not performed)
- comparable only with: {"same-net": "12V_PEX6_8_INP", "span_mm": 5.88}
- model facts from the file (VERIFIED): span_mm: 5.88; alt_paths_model_count: 0; members: 7
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 31. M4-J158-INP-C192  (M4 / measurement)
- probes: probe-A = J15.8 at solder tail of connector pin 8 (through-hole connector, through-hole pad PAD_R111D71_PT, dia 2.819 mm); probe-B = C192.1 at pad PAD_PSM_070X090RR_OFFSET_025, size not resolvable from the file - capacitor pad on net 12V_PEX6_8_INP, clip at the outer edge of the pad
- arrangement + clip fit: four-wire Kelvin clips; both points on the SAME net in the file pad-centre span 6.43 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A (record both)
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: no part is crossed: this is a same-net segment, so the model states no ohm value for it K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (copper plane, vias and ferrite-class beads betwee ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: whether a difference comes from a joint, a via, a copper plane or the placement
- isolation procedure if needed (named, NOT performed here): closer points on the same net (named, not performed)
- comparable only with: {"same-net": "12V_PEX6_8_INP", "span_mm": 6.43}
- model facts from the file (VERIFIED): span_mm: 6.43; alt_paths_model_count: 0; members: 7
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 32. M4-CN1A2-F-C183  (M4 / measurement)
- probes: probe-A = CN1.A2 at CN1 gold finger A2 (pad PAD_PSM_3GIO_PAD_B1, 0.7 x 3.91 mm); touch lightly, do not scratch or rub the finger; probe-B = C183.1 at pad PAD_S64D48_PT, 1.626 x 1.626 mm - capacitor pad on net 12V_F
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 25.48 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (net 12V_F has 40 mem ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: isolated DCR of the slot channel
- isolation procedure if needed (named, NOT performed here): named: fixture bypass, not performed
- comparable only with: {"net_a": "12V", "net_b": "12V_F", "span_mm": 25.48}
- model facts from the file (VERIFIED): span_mm: 25.48; alt_paths_model_count: 1; finger_size: pad PAD_PSM_3GIO_PAD_B1, 0.7 x 3.91 mm
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 33. M4-CN1A3-F-C183  (M4 / measurement)
- probes: probe-A = CN1.A3 at CN1 gold finger A3 (pad PAD_PSM_3GIO_PAD_B1, 0.7 x 3.91 mm); touch lightly, do not scratch or rub the finger; probe-B = C183.1 at pad PAD_S64D48_PT, 1.626 x 1.626 mm - capacitor pad on net 12V_F
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 24.84 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (net 12V_F has 40 mem ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: isolated DCR of the slot channel
- isolation procedure if needed (named, NOT performed here): named: fixture bypass, not performed
- comparable only with: {"net_a": "12V", "net_b": "12V_F", "span_mm": 24.84}
- model facts from the file (VERIFIED): span_mm: 24.84; alt_paths_model_count: 1; finger_size: pad PAD_PSM_3GIO_PAD_B1, 0.7 x 3.91 mm
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 34. M4-CN1B1-F-C183  (M4 / measurement)
- probes: probe-A = CN1.B1 at CN1 gold finger B1 (pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm); touch lightly, do not scratch or rub the finger; probe-B = C183.1 at pad PAD_S64D48_PT, 1.626 x 1.626 mm - capacitor pad on net 12V_F
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 26.15 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (net 12V_F has 40 mem ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: isolated DCR of the slot channel
- isolation procedure if needed (named, NOT performed here): named: fixture bypass, not performed
- comparable only with: {"net_a": "12V", "net_b": "12V_F", "span_mm": 26.15}
- model facts from the file (VERIFIED): span_mm: 26.15; alt_paths_model_count: 1; finger_size: pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 35. M4-CN1B2-F-C183  (M4 / measurement)
- probes: probe-A = CN1.B2 at CN1 gold finger B2 (pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm); touch lightly, do not scratch or rub the finger; probe-B = C183.1 at pad PAD_S64D48_PT, 1.626 x 1.626 mm - capacitor pad on net 12V_F
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 25.48 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (net 12V_F has 40 mem ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: isolated DCR of the slot channel
- isolation procedure if needed (named, NOT performed here): named: fixture bypass, not performed
- comparable only with: {"net_a": "12V", "net_b": "12V_F", "span_mm": 25.48}
- model facts from the file (VERIFIED): span_mm: 25.48; alt_paths_model_count: 1; finger_size: pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 36. M4-CN1B3-F-C183  (M4 / measurement)
- probes: probe-A = CN1.B3 at CN1 gold finger B3 (pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm); touch lightly, do not scratch or rub the finger; probe-B = C183.1 at pad PAD_S64D48_PT, 1.626 x 1.626 mm - capacitor pad on net 12V_F
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 24.84 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: the channel crosses the slot-side shunt RS501 (a four-pad part) and an inductor; the part model keeps both DCRs UNKNOWN K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (net 12V_F has 40 mem ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: isolated DCR of the slot channel
- isolation procedure if needed (named, NOT performed here): named: fixture bypass, not performed
- comparable only with: {"net_a": "12V", "net_b": "12V_F", "span_mm": 24.84}
- model facts from the file (VERIFIED): span_mm: 24.84; alt_paths_model_count: 1; finger_size: pad PAD_PSM_3GIO_PAD1, 0.7 x 3.91 mm
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 37. M4-RS1-TO-L45  (M4 / measurement)
- probes: probe-A = RS1.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm; probe-B = L45.1 at pad PAD_SMD114X110, 2.896 x 2.794 mm
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 14.08 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: same net in the file - the model states no ohm value for a same-net segment K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (the joint between the two pads (solder, via, trace) is not model ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: the joint's ohm value alone
- isolation procedure if needed (named, NOT performed here): named, not performed
- comparable only with: {"same-net": true, "span_mm": 14.08}
- model facts from the file (VERIFIED): nets: {'L45.1': ['12V_PEX6_8_INN'], 'RS1.4': ['12V_PEX6_8_INP']}; span_mm: 14.08; alt_paths_model_count: 1
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 38. M4-RS501-TO-L44  (M4 / measurement)
- probes: probe-A = RS501.4 at pad PAD_PSM_145X340SH, 1.45 x 3.4 mm; probe-B = L44.1 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 4.48 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: same net in the file - the model states no ohm value for a same-net segment K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (the joint between the two pads (solder, via, trace) is not mo ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: the joint's ohm value alone
- isolation procedure if needed (named, NOT performed here): named, not performed
- comparable only with: {"same-net": true, "span_mm": 4.48}
- model facts from the file (VERIFIED): nets: {'L44.1': ['12V_INN'], 'RS501.4': ['12V_INN']}; span_mm: 4.48; alt_paths_model_count: 0
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 39. M4-L452-TO-C119  (M4 / measurement)
- probes: probe-A = L45.2 at pad PAD_SMD114X110, 2.896 x 2.794 mm; probe-B = C119.1 at pad PAD_PSM_040X050, 0.4 x 0.5 mm
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 115.84 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: same net: no model ohm value; the difference between two points on one net is the solder/lead path plus placement K3 PARALLEL PATHS (decides what a number means). Model view: no alternate path the model can see within 3 parts; the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (trace width and copper  ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: a joint value on its own
- isolation procedure if needed (named, NOT performed here): named, not performed
- comparable only with: {"same-net": true, "span_mm": 115.84}
- model facts from the file (VERIFIED): nets: {'L45.2': ['12V_PEX6_8_F1']}; span_mm: 115.84; alt_paths_model_count: 0
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____

## 40. M4-L442-TO-C122  (M4 / measurement)
- probes: probe-A = L44.2 at pad PAD_PSM_170X250R, 1.7 x 2.5 mm; probe-B = C122.1 at pad PAD_PSM_040X050, 0.4 x 0.5 mm
- arrangement + clip fit: four-wire Kelvin clips pad-centre span 24.4 mm. The borrowed clip arrangement is UNKNOWN; a candidate clip set is listed in instrument_shortlist.md with a maximum jaw opening of 7.9 mm (SNIPPET, not a specification of this instrument), so confirm the clip fit physically before planning the row.
- polarity order: A-B, then B-A
- instrument at the time of this row: model ____ | four-terminal Kelvin? ____ | force current ____ | test voltage / compliance ____ | range/step ____ | resolution ____ | accuracy ____ | current reversal or EMF compensation? ____ | probe/Kelvin arrangement ____ | card/pad temperature deg C ____
- expected meaning (generated): K9 READING MEANING. Keep three columns apart: (1) measured readings in milliohms/ohms as the instrument shows them, (2) model-derived values from values the file states (the file's own DEVICE string, quoted as a fact; a model reference, not a specification), and (3) inferred behaviour (clearly labelled INFERRED). A uH/nH DEVICE value is an inductance class marker in the file; it is never converted to ohms and never used as an ohm value anywhere. For inductors the target of the measurement is DC winding resistance, NOT inductance: same net: no model ohm value; the difference between two points on one net is the solder/lead path plus placement K3 PARALLEL PATHS (decides what a number means). Model view: alternate paths the model can see (max 3 parts); the model cannot see anything through an IC or semiconductor part, or through a part carrying more than two nets (trace width and copper pla ...
- can establish: can establish: a low-resistance reading with the lead resistance removed from the result, and a repeatability figure (spread) for a fixed probe placement. cannot establish: that the reading is the isolated DCR of one part; whether a difference comes from a joint, a via, a copper plane, a parallel path, or the probe placement itself.
- cannot establish: a joint value on its own
- isolation procedure if needed (named, NOT performed here): named, not performed
- comparable only with: {"same-net": true, "span_mm": 24.4}
- model facts from the file (VERIFIED): nets: {'L44.2': ['12V_F']}; span_mm: 24.4; alt_paths_model_count: 2
- set 1 (probes placed once, then NOT moved): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread (max-min) ____
- set 2 (probes removed and replaced, same points, same order): r1 ____ r2 ____ r3 ____ r4 ____ r5 ____ r6 ____ | mean ____ min ____ max ____ spread ____
- repeatability (set2 mean minus set1 mean, sign kept): ____ | is the spread smaller than the difference being investigated? ____
- verdict for this row: ____ (bridge / no bridge / reading / no response / SKIP / inconclusive)
- time and condition (light, card support, meter mode, wire set): ____
