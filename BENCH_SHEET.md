# BENCH_SHEET.md - the working bench sheet (<=30 tests, in run order)

This is the sheet to work from. `PLAN.md` is the full appendix: every group, every row, the hypotheses, the visual checklist, safety, the lab section and the decision table. Run G0 before anything else: if a G0 row fails, suspect a boardview/card mismatch or a damaged pad and do not read G1-G3 until it is resolved.
Before the first row: unplug the card, wait for it to settle with nothing touching it, then record the baseline with the probes touched TOGETHER OFF THE CARD (on the bench, not on a pad). That reading is the shorted-probe baseline; take every row in that same probe condition, and note the distance between the probe points for each row. Capacitors read as charging, which is harmless on an unpowered card but does change readings between repeats.


## LEGEND (short: R1, R2, R3, R5 + safety; the full R1-R9 legend with examples is in PLAN.md)
**R1 SAME_NET** SAME NET: continuity should read like the shorted-probe baseline for this meter. Zero the meter or use REL first, and record the distance between the probe points. Both probes sit on the same net in the file. This is a rule of thumb, not a pass/fail threshold: several ohms above baseline, or a reading that flickers, is suspect.
**R2 THROUGH_PARTS** the row's short line gives `known_ohms` (sum of file-stated ohm values only), the number of unknown-DCR parts (inductor / ferrite / shunt - their DCR is not in the file) and the model class: BASELINE (known_ohms under 1) reads as connected, because the DMM cannot resolve milliohms; VALUE means parallel paths mostly LOWER the reading and unmodeled series elements are milliohm-scale, so only a stable reading clearly above nominal + tolerance + probe baseline is worth investigating. known_ohms is a model reference, never a prediction of the in-circuit reading.
**R3 NO_PATH** exact sentence used by every R3 row: No path found in the bounded passive-only model (max 3 parts). The real circuit may still have a DC path.
**R5 METER LIMITS** METER LIMITS: lead and probe resistance is about 0.1-1 ohm. shunts and power inductors cannot be measured numerically; read "connected" or "open".
**SAFETY AT A GLANCE** the card stays out of the PC, unplugged, unpowered, flat and fully supported; take the baseline as probes touched together OFF the card after unplugging and waiting; check rails with DC volts first in any lab session; never press an SMD part, never bend the PCB, never work near the GPU or GDDR6 BGA packages - look under magnification instead; no hot air, no hair dryer, no heat gun, no heat at U518 (a T12 cannot safely reflow a 0.4 mm QFN); never apply power to the card.

## Run order on the sheet: G0 (9 rows) -> G1 -> G2 -> G3 -> G6 rail points

### G0 - calibration: the 4 shortest 5V star spans, J15 GND pins 1/2/4, TP10-TP11, TP10-TP14
**Mode for every row in this block:** continuity (or REL) resistance
**If suspicious in this block - stated once, it applies to every row below:**
- several ohms above the shorted-probe baseline, or a reading that flickers -> STOP: suspect a boardview/card mismatch or a damaged pad. Do not interpret later G1-G3 results until G0 is resolved; inspect under magnification instead of reworking.
- several ohms above the shorted-probe baseline, or a reading that flickers -> STOP: suspect a boardview/card mismatch or a damaged J15 pad; inspect, do not rework, until resolved.
- several ohms above the shorted-probe baseline, or a reading that flickers -> STOP: suspect a boardview/card mismatch or a damaged pad before reading any G1-G3 result.

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | reading / verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | G0-5V-TP13.1-TP48.1 | TP13.1 - lab test point TP13 pad 1 | TP48.1 - lab test point TP48 pad 1 | 5V / 5V | 8.59 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 2 | G0-5V-TP13.1-TP39.1 | TP13.1 - lab test point TP13 pad 1 | TP39.1 - lab test point TP39 pad 1 | 5V / 5V | 8.75 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 3 | G0-5V-TP13.1-TP51.1 | TP13.1 - lab test point TP13 pad 1 | TP51.1 - lab test point TP51 pad 1 | 5V / 5V | 16.98 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 4 | G0-5V-TP13.1-TP16.1 | TP13.1 - lab test point TP13 pad 1 | TP16.1 - lab test point TP16 pad 1 | 5V / 5V | 17.96 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 5 | G0-GND-J15.1-TP10.1 | J15.1 - connector J15 pin 1 solder tail | TP10.1 - lab test point TP10 pad 1 | GND / GND | 126.87 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 6 | G0-GND-J15.2-TP10.1 | J15.2 - connector J15 pin 2 solder tail | TP10.1 - lab test point TP10 pad 1 | GND / GND | 130.88 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 7 | G0-GND-J15.4-TP10.1 | J15.4 - connector J15 pin 4 solder tail | TP10.1 - lab test point TP10 pad 1 | GND / GND | 138.95 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 8 | G0-GND-TP10.1-TP11.1 | TP10.1 - lab test point TP10 pad 1 | TP11.1 - lab test point TP11 pad 1 | GND / GND | 14.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 9 | G0-GND-TP10.1-TP14.1 | TP10.1 - lab test point TP10 pad 1 | TP14.1 - lab test point TP14 pad 1 | GND / GND | 9.82 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |

## Procedure for the G1 / G2 / G3 rows below

For each of these rows: touch the two probe points, read, then REPEAT THE TOUCH 10 TIMES - lift both probes and re-place them - and write down any flicker or reading that changes. Record flicker as SUSPICIOUS. On rows that touch J15 ONLY, do the 10 repeats while you move the J15 CONNECTOR BODY very gently: no force, no board flex, no pressing. On CN1 rows there is no body to move - repeat by re-placing the probes and touching the gold finger lightly, never scratching or rubbing it. If an SMD joint looks suspicious, inspect it under magnification instead of touching it.



### G1 - input joints (J15 tails, RS1, L45)
**Mode for every row in this block:** continuity (or REL) resistance
**If suspicious in this block - stated once, it applies to every row below:**
- several ohms above the shorted-probe baseline, or a reading that flickers -> microscope on the J15 pin joint; then RS1 pad 4 edge
- several ohms above the shorted-probe baseline, or a reading that flickers -> microscope on RS1 pad 4 and the J15 tail
- several ohms above the shorted-probe baseline, or a reading that flickers -> microscope on RS1 pad 1 and L45 pad 1

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | reading / verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | G1-J15.6-C190.1 | J15.6 - connector J15 pin 6 solder tail | C190.1 - capacitor C190 pad 1 | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 7.27 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 11 | G1-J15.7-C190.1 | J15.7 - connector J15 pin 7 solder tail | C190.1 - capacitor C190 pad 1 | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 5.88 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 12 | G1-J15.8-C190.1 | J15.8 - connector J15 pin 8 solder tail | C190.1 - capacitor C190 pad 1 | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 7.18 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 13 | G1-RS1.4-J15.7 | RS1.4 - shunt body pad 4 of RS1 | J15.7 - connector J15 pin 7 solder tail | 12V_PEX6_8_INP / 12V_PEX6_8_INP | 5.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 14 | G1-RS1.1-L45.1 | RS1.1 - shunt body pad 1 of RS1 | L45.1 - inductor L45 pad 1 | 12V_PEX6_8_INN / 12V_PEX6_8_INN | n/a | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |


### G2 - end-to-end input path (J15 tail to the filtered net)
**Mode for every row in this block:** continuity (or REL) resistance
**If suspicious in this block - stated once, it applies to every row below:**
- a STABLE reading clearly above nominal + tolerance + probe baseline (not proof of a bad part); a low reading is ambiguous (possible parallel path) -> an OPEN here is not one joint: it can come from RS1, L45, a via or a trace. Run G1 first to localise.
**Bridges used in this block (rule R9):** RS1 [4<->1] USER-ASSERTED

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | reading / verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | G2-J15.6-L45.2 | J15.6 - connector J15 pin 6 solder tail | L45.2 - inductor L45 pad 2 | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | R2 - model: known_ohms 0, unknown-DCR parts 2, class BASELINE; reading rule in R2 uH/nH never ohms | (fill in) |
| 16 | G2-J15.7-L45.2 | J15.7 - connector J15 pin 7 solder tail | L45.2 - inductor L45 pad 2 | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | R2 - model: known_ohms 0, unknown-DCR parts 2, class BASELINE; reading rule in R2 uH/nH never ohms | (fill in) |
| 17 | G2-J15.8-L45.2 | J15.8 - connector J15 pin 8 solder tail | L45.2 - inductor L45 pad 2 | 12V_PEX6_8_INP / 12V_PEX6_8_F1 | n/a | R2 - model: known_ohms 0, unknown-DCR parts 2, class BASELINE; reading rule in R2 uH/nH never ohms | (fill in) |


### G3 - slot channel (CN1 fingers, RS501, the filtered 12 V)
**Mode for every row in this block:** continuity (or REL) resistance
**If suspicious in this block - stated once, it applies to every row below:**
- several ohms above the shorted-probe baseline, or a reading that flickers -> microscope on the CN1 finger pads
- an OPEN reading across a declared bridge: either a joint is broken or the bridge assumption is wrong -> microscope on RS501 pads 1 and 4; either a joint is broken or the bridge assumption is wrong
- a STABLE reading clearly above nominal + tolerance + probe baseline (not proof of a bad part); a low reading is ambiguous (possible parallel path) -> G3 local joints first; an OPEN can come from RS501, L44, a via or a trace
**Bridges used in this block (rule R9):** RS501 [4<->1] INFERRED

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | reading / verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 18 | G3-CN1.A2-CN1.A3 | CN1.A2 - slot gold finger, touch lightly, do not scratch | CN1.A3 - slot gold finger, touch lightly, do not scratch | 12V / 12V | 1.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 19 | G3-CN1.A2-CN1.B1 | CN1.A2 - slot gold finger, touch lightly, do not scratch | CN1.B1 - slot gold finger, touch lightly, do not scratch | 12V / 12V | 1.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 20 | G3-CN1.A2-CN1.B2 | CN1.A2 - slot gold finger, touch lightly, do not scratch | CN1.B2 - slot gold finger, touch lightly, do not scratch | 12V / 12V | 0.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 21 | G3-CN1.A2-CN1.B3 | CN1.A2 - slot gold finger, touch lightly, do not scratch | CN1.B3 - slot gold finger, touch lightly, do not scratch | 12V / 12V | 1.0 mm | R1 - same net: continuity near the shorted-probe baseline; record the distance (R1) | (fill in) |
| 22 | G3-RS501.1-RS501.4 | RS501.1 - shunt body pad 1 of RS501 | RS501.4 - shunt body pad 4 of RS501 | 12V / 12V_INN | 6.7 mm | R2 - model: known_ohms 0, unknown-DCR parts 1, class BASELINE; reading rule in R2 uH/nH never ohms | (fill in) |
| 23 | G3-CN1.A2-C122.1 | CN1.A2 - slot gold finger, touch lightly, do not scratch | C122.1 - capacitor C122 pad 1 | 12V / 12V_F | 38.13 mm | R2 - model: known_ohms 0, unknown-DCR parts 2, class BASELINE; reading rule in R2 uH/nH never ohms | (fill in) |


### G6 - rail points (DC volts first)
**Mode for every row in this block:** DC volts: expect about 0 V (card unpowered) | resistance | diode mode (both directions) - qualitative only, no thresholds
**If suspicious in this block - stated once, it applies to every row below:**
- no numeric threshold exists for a rail; what is informative is the SELF-consistency of this point across repeats and the diode-mode direction -> compare this point with itself across repeats, never with another board; capacitor charging, junction direction and parallel paths explain drift

| # | test id | probe A (touch here) | probe B (touch here) | net A / net B | mm | rule + short expected | reading / verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 24 | G6-NVVDD-C1094.1-vs-GND | C1094.1 - capacitor C1094 pad 1 | TP601.1 - lab test point TP601 pad 1 | NVVDD / GND | 60.72 mm | R7 - rail-to-ground, qualitative only, both polarities, no thresholds (R7) | (fill in) |
| 25 | G6-12V_PEX6_8_INP-C191.1-vs-GND | C191.1 - capacitor C191 pad 1 | TP601.1 - lab test point TP601 pad 1 | 12V_PEX6_8_INP / GND | 85.81 mm | R7 - rail-to-ground, qualitative only, both polarities, no thresholds (R7) | (fill in) |
| 26 | G6-12V_PEX6_8_F1-C119.1-vs-GND | C119.1 - capacitor C119 pad 1 | TP601.1 - lab test point TP601 pad 1 | 12V_PEX6_8_F1 / GND | 50.98 mm | R7 - rail-to-ground, qualitative only, both polarities, no thresholds (R7) | (fill in) |
| 27 | G6-12V-C1099.1-vs-GND | C1099.1 - capacitor C1099 pad 1 | TP601.1 - lab test point TP601 pad 1 | 12V / GND | 98.84 mm | R7 - rail-to-ground, qualitative only, both polarities, no thresholds (R7) | (fill in) |
| 28 | G6-12V_F-C122.1-vs-GND | C122.1 - capacitor C122 pad 1 | TP601.1 - lab test point TP601 pad 1 | 12V_F / GND | 85.72 mm | R7 - rail-to-ground, qualitative only, both polarities, no thresholds (R7) | (fill in) |

Rows not on this sheet (the rest of G0 and G3, plus G4, G5, G7, G8) are in PLAN.md.

| # | reading | baseline | delta vs baseline | repeat count | verdict OK / SUSPICIOUS / RECORD ONLY |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |
