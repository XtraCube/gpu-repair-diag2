## Interpretation rules (the three columns must stay apart)

| column | what goes in it | example |
| --- | --- | --- |
| (1) measured | what the borrowed meter shows, in its own units, with its mode and test current recorded next to it | "set 1 mean ...", "spread ..." |
| (2) model reference | only values the .cad states, quoted as a fact from the file | `RS1` DEVICE `0.005ohm`; `L21` DEVICE `0.22uH` (never an ohm value); a 0-ohm part's `0 ohm` |
| (3) inferred | what you think is happening, labelled INFERRED | "the sense pair is bridged", "a joint is leaking" |

Never merge (1) with (2). A model reference is not a prediction of an in-circuit reading, and an in-circuit reading is not the part's isolated value.

## Shunt arrangement (M1) - terminal roles, and what remains unknown

- Terminal roles come from the file's own geometry: `RS1` and `RS501` are the same SHAPE (`RSENSE_VIRTUAL_04_SMD_2512`, RS501 mirrored on layer BOTTOM), same DEVICE (`0.005ohm`); pads 1 and 4 carry padstacks `PAD_PSM_145X340SH` (1.45 x 3.40 mm, 4.93 mm^2) and pads 2 and 3 carry `PAD_PSM_076X091R_OFFSET` (0.76 x 0.91 mm, 0.692 mm^2). VERIFIED from the file: those areas and the pad labels; INFERRED: large pads = current-carrying terminals, small pads = sense terminals.
- Pad-centre spans (VERIFIED): 6.70 mm between the large pads, 5.10 mm between the small pads.
- Nets (VERIFIED): `RS1.1` = `12V_PEX6_8_INN`, `RS1.4` = `12V_PEX6_8_INP`, `RS1.2` = `12V_PEX6_8_CH2_INN`, `RS1.3` = `12V_PEX6_8_CH2_INP`; `RS501.1` = `12V`, `RS501.4` = `12V_INN`, `RS501.2` = `12V_CH1_INP`, `RS501.3` = `12V_CH1_INN`.
- `bridges.json` crosses only the large-pad pair: RS1 `{4,1}` status USER-ASSERTED (the user's path J15.8 -> RS1.4 -> RS1.1 -> L45.1), RS501 `{4,1}` status INFERRED (same shape, mirrors RS1). Which sense pad pairs with which current pad is UNKNOWN; the PAIR rows observe that, with no expected value.
- If a bridge row reads "no response", say which of the two causes it could be: a broken internal joint, or a wrong terminal-role assumption (the sense pads are not the sense terminals). Do not call it a defect.

## Inductor and phase rules (M2, M3)

- The eight phase inductors (`L21, L16, L22, L18, L24, L14, L26, L13`) are identical in the file: same SHAPE (`IND_NONRKO_TH_100X072_B`), same DEVICE (`0.22uH`), same through-hole pad (`PAD_PTH_230C180P`, dia 2.3 mm), same pad-centre span, pin 1 on `PS_NVVDD_PHASEn`, pin 2 on the shared rail `NVVDD` (VERIFIED member count 848). So the eight readings are comparable with each other under identical arrangement, order and session.
- Because they share `NVVDD`, and because `NVVDD` carries a large IC population, a difference between phase readings is an in-circuit difference. Do not declare any inductor defective on an anomalous in-circuit reading; the required isolation (bypass the other phases, or measure a stage net at points that do not share `NVVDD`) needs a fixture and is named but not performed.
- `L45` and `L44` are not directly comparable: different SHAPE, different pad size, different pad-centre span, different channel (8-pin input vs slot plug). Compare each with itself across repeats.

## M4 low-resistance segments: what a four-wire number does and does not remove

- Removed from the result by a four-terminal arrangement: lead and wire resistance, and (by the mission's own definition) the contact-pair arrangement artefacts.
- Still inside the number: the solder/lead path along the net, trace and copper-plane geometry, vias, ferrite-class beads (multi-net beads are not crossed by the model), contact quality at each probe point, and any parallel path the model can or cannot see.
- Therefore: compare only segments with the same pad type, the same span, the same net role, same meter, same session, same polarity order. A cross-channel comparison (e.g. a J15 segment against a CN1 segment) is only ever a same-condition comparison if the pad sizes and spans match; they do not here, so it is a lead, not a number.
- Probe repeatability is a measured quantity in this pass: two probe sets (fixed, then removed and replaced) give the placement spread. If the placement spread is as large as the difference being investigated, the row cannot answer its question - write that, do not average it away.

## Safety in this pass (what the mission requires, and what the tools allow)

- Card out of the PC, unplugged, unpowered, flat, fully supported; nothing rests on the GPU or GDDR6 BGA area; the cooler is not re-seated as part of this pass.
- Before resistance rows: check for residual voltage with the meter's own DC-volts mode if it has one (UNKNOWN whether it does), and record the force current and compliance/test voltage actually used.
- Set probes down and lift them; never drag across adjacent pads. On the slot plug, touch lightly - never scratch or rub a gold finger.
- Never press an SMD part, never bend the PCB, never work near the GPU or GDDR6 BGA packages, no hair dryer, no heat gun, no hot air; the T12 iron has no role in this pass and is not used to obtain a measurement.
- Never lift a component terminal and never desolder anything to get a measurement. If an isolation step is required, it is named and left to the user.
- The milliohm meter is never a bench supply: nothing in this pass energises the card. Any powered work later needs a proper slot fixture and a rated differential probe, never an earth-referenced clip on a switching node, never a lone 8-pin cable (unchanged from the DMM plan's rules).

## What this pass cannot see (say it, do not pretend the sheet is complete)

- Anything that only appears under load or under board flex: a static unpowered reading can pass every row here and the card can still fault under load.
- The GPU and GDDR6 BGA joint family: unpowered four-wire rows cannot reach it; it needs the cooler re-seated and a lab fixture.
- U518's internal circuitry: its part identity is UNKNOWN (marking unreadable), it is not crossed by the model, and its pins are 0.4 mm pitch - never probe them; use the nearby passive pads as in the DMM plan's G7 rows.
- Ferrite-class beads that carry 3-6 nets each are not crossed by the model at all, so any reading across them is unmodeled.
- Whether the .cad matches this physical card at all (the G0 rows of the DMM plan test that; this pass assumes it and says so).
- The University-lab oscilloscopes stay out of this pass by the user's own reasoning: the meter is five minutes away, the University is thirty minutes away and the card must be carried there. If that trip happens, it is a transport step (card out, unplugged, flat, supported, re-check the DMM plan's G0 rows after arrival), not a change to these rows.

## Results log (blank; keep the post-cleaning electrical baseline from the DMM plan as the first entry)

| session date/time | instrument model + settings | card condition (flat/support) | set 1 mean / spread | set 2 mean / spread | placement spread | verdict | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
