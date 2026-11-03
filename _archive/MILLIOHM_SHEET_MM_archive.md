# MILLIOHM_SHEET.md - the borrowed milliohm meter pass (run this after the G0 row check)

State assumed: **the card is out of the PC, unplugged, unpowered, lying flat and fully
supported.** The finer meter changes resolution only - nothing here needs power, and a
finer meter never makes a hidden DCR known.

**Do the MM0 rows first.** B0 (the probes touched together OFF the card) and the same-net
ladder rows are what every later row is compared against; the file gives the spans, you
give the readings. Write B0 at the start and again at the end - if B0 moved, the session's
comparisons are void, say so and redo.

## LEGEND (the short version; the full R1-R9 and MM extensions live in PLAN.md)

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

## Run order on this sheet
MM0 (B0, footprint, ladder, a 0-ohm reference) -> MM1 (J15 joints) -> MM2 (the whole input
chain) -> MM3 (the shunts and their control arms) -> MM4 (two phase control links) ->
MM5 (one capacitor body, one inductor body) -> MM6 (the rail points, qualitative) ->
MM8 (the gentle repeats last, only if a MM1 row looked suspect).

## Procedure for the MM1-MM5 rows: touch, read, then REPEAT THE TOUCH 10 TIMES (lift both
probes and re-place them) and write down any flicker or reading that changes. Record flicker
as SUSPICIOUS. On rows that touch J15 ONLY, do the 10 repeats while you move the J15
CONNECTOR BODY very gently: no force, no board flex, no pressing. On slot-plug rows there is
no body to move - repeat contact only, and never scratch or rub a gold finger.
## MM0 - meter rows and the same-net ladder (do these first)
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- B0 itself differs between the start and the end of the session: then the comparisons in this pass are invalid, redo the ladder
- a clearly higher reading than B0 at a part the file calls 0 ohm: one of the two joints under the probes is the question - magnification, not reworking
- this ladder point flickers: a finger joint or a pad under a probe is bad, or the probe slipped
- this ladder point flickers: a pad or joint under a probe is bad, or the probe slipped
- two probes on one pad already read high - that sets the floor for joint rows
**Then do next:**
- record B0 at the start and again at the end; if it moved, redo the pass
- repeat on 2-3 clean joints of the same kind before comparing rows
- use it as the reference for rows at a similar span; inspect under magnification rather than reworking
- use it as the subtraction reference for MM1-MM4 rows

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 1 | MM0-BASE-B0 | off-card: touch the two probe tips together on the bench, never on a pad | off-card: touch the two probe tips together on the bench, never on a pad | n/a / n/a | n/a | MM-R0 - record B0 (probes together OFF the card); subtract it from later rows | none | (fill in: reading / B0 / verdict) |
| 2 | MM0-LADDER-12V-A2-A3 | CN1.A2: slot gold finger A2 - touch lightly, do not scratch (a finger is a contact surface, not  | CN1.A3: slot gold finger A3 - touch lightly, do not scratch (a finger is a contact surface, not  | 12V / 12V | 1.00 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 3 | MM0-LADDER-12V-A3-B1 | CN1.A3: slot gold finger A3 - touch lightly, do not scratch (a finger is a contact surface, not  | CN1.B1: slot gold finger B1 - touch lightly, do not scratch (a finger is a contact surface, not  | 12V / 12V | 2.00 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 4 | MM0-LADDER-12V-B1-B2 | CN1.B1: slot gold finger B1 - touch lightly, do not scratch (a finger is a contact surface, not  | CN1.B2: slot gold finger B2 - touch lightly, do not scratch (a finger is a contact surface, not  | 12V / 12V | 1.00 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 5 | MM0-LADDER-12V-B2-B3 | CN1.B2: slot gold finger B2 - touch lightly, do not scratch (a finger is a contact surface, not  | CN1.B3: slot gold finger B3 - touch lightly, do not scratch (a finger is a contact surface, not  | 12V / 12V | 1.00 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 6 | MM0-LADDER-12V_PEX6_8_INP-short | C190.1: capacitor C190 pad 1, padstack PAD_PSM_070X090RR_OFFSET_025, size not resolvable from th | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 1.28 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 7 | MM0-LADDER-GND-long | TP58.1: lab test point TP58 pad 1, padstack PAD_PSM_050C, 0.5 mm dia pad, SMD pad (solder on the | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | GND / GND | 91.73 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 8 | MM0-LADDER-GND-short | TP22.1: lab test point TP22 pad 1, padstack PAD_PSM_050C, 0.5 mm dia pad, SMD pad (solder on the | TP7.1: lab test point TP7 pad 1, padstack PAD_PSM_050C, 0.5 mm dia pad, SMD pad (solder on the T | GND / GND | 0.70 | MM-R0-ladder - ladder point on the SAME net: the reading at this span is the reference | none | (fill in: reading / B0 / verdict) |
| 9 | MM0-PROBE-FOOTPRINT | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | GND / GND | 0.00 | MM-R5 - probe footprint at one pad: bounds what a joint can add | none | (fill in: reading / B0 / verdict) |
| 10 | MM0-ZERO-R100.1-R100.2 | R100.1: 0-ohm part R100 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the  | R100.2: 0-ohm part R100 pad 2, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the  | PS_NVVDD_PWM4 / PS_NVVDD_OVR_PWM4 | 0.80 | MM-R2-body - body of a part the file states as 0 ohm: after subtracting B0 the remainder should be small | none | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM1 - the input joints, four-wire
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- several ohms above the shorted-probe baseline, or a reading that flickers
**Then do next:**
- magnification on both joints named in this row
- magnification on that pin's joint; do not touch solder on the reading alone

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 11 | MM1-J15.6-C191.1 | J15.6: connector J15 pin 6 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 6.73 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |
| 12 | MM1-J15.7-C191.1 | J15.7: connector J15 pin 7 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 6.14 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |
| 13 | MM1-J15.8-C191.1 | J15.8: connector J15 pin 8 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 8.09 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |
| 14 | MM1-RS1.1-L45.1 | RS1.1: shunt body pad 1 of RS1, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder on  | L45.1: inductor L45 pad 1, padstack PAD_SMD114X110, 2.896x2.794 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INN / 12V_PEX6_8_INN | n/a | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |
| 15 | MM1-RS1.4-J15.7 | RS1.4: shunt body pad 4 of RS1, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder on  | J15.7: connector J15 pin 7 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 5.00 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM2 - the whole input chain, four-wire (this crosses the RS1 bridge)
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- a STABLE reading clearly above nominal + tolerance + probe baseline (not proof of a bad part); a low reading is ambiguous (possible parallel path)
**Then do next:**
- narrow the fault with the shorter MM1 rows before deciding anything
**Bridges used in this block (rule R9):** RS1 [4<->1] USER-ASSERTED

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 16 | MM2-J15.6-L45.2 | J15.6: connector J15 pin 6 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | L45.2: inductor L45 pad 2, padstack PAD_SMD114X110, 2.896x2.794 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | MM-R2 - model: known_ohms 0 ; unknown-DCR parts 2 ; class BASELINE | RS1 [4<->1] USER-ASSERTED | (fill in: reading / B0 / verdict) |
| 17 | MM2-J15.7-L45.2 | J15.7: connector J15 pin 7 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | L45.2: inductor L45 pad 2, padstack PAD_SMD114X110, 2.896x2.794 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | MM-R2 - model: known_ohms 0 ; unknown-DCR parts 2 ; class BASELINE | RS1 [4<->1] USER-ASSERTED | (fill in: reading / B0 / verdict) |
| 18 | MM2-J15.8-L45.2 | J15.8: connector J15 pin 8 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | L45.2: inductor L45 pad 2, padstack PAD_SMD114X110, 2.896x2.794 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | MM-R2 - model: known_ohms 0 ; unknown-DCR parts 2 ; class BASELINE | RS1 [4<->1] USER-ASSERTED | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM3 - the shunts across their bridge entry, and their control arms
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- OPEN across a bridged shunt: either a joint is broken or this bridge entry is the wrong pairing - name which one you suspect, then use the arm rows below
- a STABLE reading clearly above nominal + tolerance + probe baseline (not proof of a bad part); a low reading is ambiguous (possible parallel path)
**Then do next:**
- magnification on the shunt pad and on that part's joint
- then the arm rows for this shunt
**Bridges used in this block (rule R9):** RS1 [4<->1] USER-ASSERTED, RS501 [4<->1] INFERRED

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 19 | MM3-RS1.2-R275.1 | RS1.2: shunt body pad 2 of RS1, padstack PAD_PSM_076X091R_OFFSET, 0.76x0.91 mm pad, SMD pad (sol | R275.1: 0-ohm part R275 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the  | 12V_PEX6_8_CH2_INN / PFM_CH1_SH_IN_N2 | 65.50 | MM-R2 - model: known_ohms 0.0 ; unknown-DCR parts 0 ; class BASELINE | none | (fill in: reading / B0 / verdict) |
| 20 | MM3-RS1.3-R261.2 | RS1.3: shunt body pad 3 of RS1, padstack PAD_PSM_076X091R_OFFSET, 0.76x0.91 mm pad, SMD pad (sol | R261.2: resistor R261 pad 2, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the TO | 12V_PEX6_8_CH2_INP / PFM_CH1_BS_IN2 | 67.14 | MM-R2 - model: known_ohms 68100.0 ; unknown-DCR parts 0 ; class VALUE | none | (fill in: reading / B0 / verdict) |
| 21 | MM3-RS1.3-R276.1 | RS1.3: shunt body pad 3 of RS1, padstack PAD_PSM_076X091R_OFFSET, 0.76x0.91 mm pad, SMD pad (sol | R276.1: resistor R276 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the TO | 12V_PEX6_8_CH2_INP / PFM_CH1_SH_IN_P2_RCR | 65.68 | MM-R2 - model: known_ohms 49.9 ; unknown-DCR parts 0 ; class VALUE | none | (fill in: reading / B0 / verdict) |
| 22 | MM3-RS1.4-RS1.1 | RS1.4: shunt body pad 4 of RS1, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder on  | RS1.1: shunt body pad 1 of RS1, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder on  | 12V_PEX6_8_INP / 12V_PEX6_8_INN | 6.70 | MM-R9 - across a named bridge entry: expect a small value near B0; OPEN = broken joint or wrong pairing | RS1 [4<->1] USER-ASSERTED | (fill in: reading / B0 / verdict) |
| 23 | MM3-RS501.4-RS501.1 | RS501.4: shunt body pad 4 of RS501, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder | RS501.1: shunt body pad 1 of RS501, padstack PAD_PSM_145X340SH, 1.45x3.4 mm pad, SMD pad (solder | 12V_INN / 12V | 6.70 | MM-R9 - across a named bridge entry: expect a small value near B0; OPEN = broken joint or wrong pairing | RS501 [4<->1] INFERRED | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM5 - crossing one passive body (a capacitor should read OPEN; a bead/inductor reads finite)
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- a finite stable reading across the body: solder bridges the divide, or the model misses a path - magnification, and no cleaning with any tool
- far above the ladder baseline at a similar span: the joints at the inductor's through-holes - magnification, no heating
**Then do next:**
- compare with the neighbouring capacitors on the same nets
- compare with the other inductor rows

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 24 | MM5-CAP-C100.1-C100.2 | C100.1: capacitor C100 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | C100.2: capacitor C100 pad 2, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | GND / PS_NVVDD_VDD_PH1 | 0.80 | MM-R4-body - expected OPEN across a capacitor body (file: pads on different nets) | none | (fill in: reading / B0 / verdict) |
| 25 | MM5-IND-L21.1-L21.2 | L21.1: inductor L21 pad 1, padstack PAD_PTH_230C180P, 2.3 mm dia pad, through-hole pad (barrel-l | L21.2: inductor L21 pad 2, padstack PAD_PTH_230C180P, 2.3 mm dia pad, through-hole pad (barrel-l | PS_NVVDD_PHASE1 / NVVDD | 7.58 | MM-R8-body - finite reading expected, DCR UNKNOWN (uH/nH in the file is never an ohm value) | none | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM6 - the rail points against ground (qualitative, no thresholds)
**Mode for every row in this block:** milliohm meter four-wire: read the value AND say connected/open; write B0 for each row
**If suspicious in this block - stated once, it applies to every row below:**
- the same point changes a lot between repeats: probe placement, not a fault
**Then do next:**
- compare each point with itself across repeats, never with another board; a powered rail check needs the lab fixture only

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 26 | MM6-RAIL-12V_PEX6_8_F1 | C119.1: capacitor C119 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | 12V_PEX6_8_F1 / GND | 50.98 | MM-R7 - qualitative: capacitor-like or junction-like; compare with repeats only | none | (fill in: reading / B0 / verdict) |
| 27 | MM6-RAIL-12V_PEX6_8_INP | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | 12V_PEX6_8_INP / GND | 85.81 | MM-R7 - qualitative: capacitor-like or junction-like; compare with repeats only | none | (fill in: reading / B0 / verdict) |
| 28 | MM6-RAIL-NVVDD | C1094.1: capacitor C1094 pad 1, padstack PAD_PSM_070X125RR, size not resolvable from the $PADS g | TP601.1: lab test point TP601 pad 1, padstack PAD_SMDR25, 0.635 mm dia pad, SMD pad (solder on t | NVVDD / GND | 60.72 | MM-R7 - qualitative: capacitor-like or junction-like; compare with repeats only | none | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.
## MM8 - the gentle repeats (last; only if a MM1 row looked suspect)
**Mode for every row in this block:** four-wire, repeat 10x while the J15 connector BODY is moved very gently (no force, no board flex, no pressing any SMD part)
**If suspicious in this block - stated once, it applies to every row below:**
- flicker or a reading that changes between touches - record it; do not chase it with any tool
**Then do next:**
- note the pattern, then stop: this pass is static only

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | bridges (status) | result |
|---|---|---|---|---|---|---|---|---|
| 29 | MM8-REP-J15.6-C191 | J15.6: connector J15 pin 6 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 6.73 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |
| 30 | MM8-REP-J15.7-C191 | J15.7: connector J15 pin 7 solder tail, padstack PAD_R111D71_PT, 2.819 mm dia pad, through-hole  | C191.1: capacitor C191 pad 1, padstack PAD_PSM_040X050, 0.4x0.5 mm pad, SMD pad (solder on the T | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 6.14 | MM-R1 - same net: read against the ladder row at this span | none | (fill in: reading / B0 / verdict) |

**Limits (rule MM-R5) for this block:** MM-R5 (meter limits, extends R5). lead and probe resistance is about 0.1-1 ohm shunts and power inductors cannot be measured numerically; read "connected" or "open" With this meter: the probe/lead baseline can be MEASURED and subtracted, and parts that an ordinary DMM showed as a bare 'connected' can be watched at milliohm level. What stays unmeasurable: DCR of inductors, ferrites and shunts (the Part model keeps them UNKNOWN), contact resistance at a joint, and anything behind an IC or semiconductor. Never convert a uH/nH value to ohms. State assumed: the card is out of the PC, unplugged and unpowered. A finer meter changes resolution only - it never makes a hidden DCR known.

## Rows generated but not printed on this sheet (their full text is in mm_tests.json, and their ids are listed here so nothing is lost)
count: 41 - MM0-LADDER-GND-middle, MM0-LADDER-12V_PEX6_8_INP-middle, MM0-LADDER-12V_PEX6_8_INP-long, MM0-ZERO-R101.1-R101.2, MM0-ZERO-R103.1-R103.2, MM1-J15.6-C190.1, MM1-J15.7-C190.1, MM1-J15.8-C190.1, MM4-PH1-R73.1-R73.2, MM4-PH2-R71.1-R71.2, MM4-PH3-R74.1-R74.2, MM4-PH4-R72.1-R72.2, MM4-PH5-R75.1-R75.2, MM4-PH6-R70.1-R70.2, MM4-PH7-R58.1-R58.2, MM4-PH8-R69.1-R69.2, MM5-CAP-C102.1-C102.2, MM5-CAP-C103.1-C103.2, MM5-CAP-C104.1-C104.2, MM5-CAP-C105.1-C105.2, MM5-CAP-C1051.1-C1051.2, MM5-IND-L16.1-L16.2, MM5-IND-L22.1-L22.2, MM5-IND-L18.1-L18.2, MM5-IND-L24.1-L24.2, MM5-IND-L14.1-L14.2, MM5-IND-L26.1-L26.2, MM5-IND-L13.1-L13.2, MM6-RAIL-12V, MM6-RAIL-12V_F, MM6-RAIL-5V, MM7-ADJ-21-22, MM7-ADJ-22-23, MM7-ADJ-23-24, MM7-ADJ-24-25, MM7-ADJ-25-26, MM7-ADJ-26-27, MM7-ADJ-27-28, MM7-ADJ-28-29, MM7-ADJ-29-30, MM8-REP-J15.8-C191

## What this pass cannot see (say so, do not claim the card is clean))

- A fault that only shows under load or board flex can pass every static row here.
- GPU and GDDR6 BGA joints under the cooler: not reachable without re-seating the cooler, and an
  unpowered DMM cannot test them anyway.
- Anything behind the ICs (U518's own internal circuitry, the 27 ferrite-class parts that carry 3-6
  nets each) is not modeled: their DCR is UNKNOWN, and the model refuses to cross them.
- U518's part identity is UNKNOWN (its marking is unreadable); its role is inferred from net names only.
- The RS1/RS501 sense-to-current pairing is UNKNOWN; the bridge entries are USER-ASSERTED (RS1) and
  INFERRED (RS501) and a row across a bridge tests the assumption, not a known fact.

