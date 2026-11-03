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
- **NET LINK (VERIFIED net facts, then INFERRED conclusion).** VERIFIED, read off the file for each of the eight: its phase switch-node net (`PS_NVVDD_PHASE1` ... `PS_NVVDD_PHASE8`) is a small net of 15 members over 5 components, and the ONLY one of those components that also has a pad on `NVVDD` is that inductor itself - the other four are one `DrMOS` pad group, one cap of the 820pF class, one zero-value resistor, and one lab test point (`TP20.1` for phase 1) which sits on the phase net and NOT on `NVVDD`. INFERRED from that, inside the model only: each phase inductor is the single DC link between its switch node and the shared `NVVDD` rail - there is no second modelled path out of that net that a reading here could be taking, so the eight readings should agree with each other. They are therefore comparable at the level of "should be the same", not merely "measured the same way".
- **M3 probe order rule:** forward `L21, L16, L22, L18, L24, L14, L26, L13`, then the same eight in reverse order `L13, L26, L14, L24, L18, L22, L16, L21`; five or more readings per row per probe set; **two** probe sets per row, probes removed and re-set between sets; record which order each value came from. A value that differs in only one set or one polarity order is a placement artefact or meter scatter, not a lead.
- Because they share `NVVDD`, because `NVVDD` carries a large IC population, and because the internals of the `DrMOS` semi-conductor behind these switch nodes are not in the file (`UNKNOWN`), a difference between phase readings is an in-circuit difference. A reproducible single-phase outlier is a **LEAD, not a verdict**: it justifies localizing attention to that phase inductor and to its joint, then magnifying that joint (macro camera). Do not declare any inductor defective on an anomalous in-circuit reading, and do not touch a joint on that evidence: the required isolation (bypass the other phases, or measure a stage net at points that do not share `NVVDD`, using its own lab test point pad) needs a fixture and is named but not performed.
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

## Decision table (what a result pattern justifies, and what it does not)

| Result pattern in this pass | What it justifies |
| --- | --- |
| The M0 gate rows are not filled, or the instrument cannot be set inside the gate envelope (lowest test current available, prefer 100 mA or less, never above 1 A; compliance / open-circuit voltage 0.5 V or less on `NVVDD` and on the `PS_NVVDD_PHASEn` nodes) | Do not actuate: no probes on populated circuitry. If the envelope cannot be met, write `do not run M3` and stop there. Nothing is measured, so nothing is inferred. |
| A row's spread is as large as, or larger than, the difference being investigated (either probe set) | That row cannot answer its question. Repeat or re-place the probes; do not average it away, and do not localize from it. |
| All eight M3 readings agree within their own spreads, in both probe sets and both polarity orders | No lead from this pass. State what was cleared, in the meter's own units, with the test current and test temperature recorded. This clears nothing that only appears under load or board flex, and calls nothing healthy. |
| One M3 row reads reproducibly apart from the other seven (both probe sets, both polarity orders, apart by more than the spread of the repeats) | A LEAD, not a verdict: localize attention to that phase inductor and to its joint, then magnify the joint (macro camera). Do not declare that inductor defective, and do not act on it with solder or heat on this evidence - the `DrMOS` internals are `UNKNOWN`, and the outlier can come from the shared rail, a neighbouring phase, or the IC itself. |
| One M3 row differs in one set or one polarity order only, inside the spread of the repeats | Placement artefact or meter scatter: a repeatability note. No localization. |
| All eight M3 rows are gated, or M3 was not run | No phase conclusion at all. Say which rows were cleared and which were not run. |
| A shunt bridge row reads "no response" | Name the two causes it could be: a broken internal joint, or a wrong terminal-role assumption. Inspect under magnification. Do not call it a defect. |
| A reproducible single-phase outlier, **and** magnification of that joint, **and** the file's padstack confirms the part sits on a through-hole joint (`PAD_PTH_230C180P` dia 2.3 mm VERIFIED for the eight; also confirm physically that the joint being looked at is a through-hole joint, because the file-to-card match is UNVERIFIED) | The same two-condition touch-up rule the DMM plan states for `J15`: localization PLUS through-hole padstack confirmation. Only then may a `T12` touch-up be CONSIDERED, and that is a repair decision, not a measurement step. |
| An M3 outlier alone, with no through-hole joint confirmation | Not enough for any joint action: an in-circuit reading on a shared rail is not one part's value. Keep tracing (the DMM plan's G1/G4 rows), then magnify. |
| A four-pad shunt row with two probes inside and two outside | Pairing `UNKNOWN` and unverified: record only, no expected value, no verdict. |
| Everything passes here, including the repeats, and the fault still appears under load | This pass has cleared only the static, unpowered things it can reach. Selling the card as-is with an honest description of what was cleared is legitimate. |

**Never use soldering as a diagnostic experiment, and never use a joint touch-up as a way to obtain a
measurement.** A touch-up is considered only under the two-condition rule above (localization PLUS
through-hole padstack confirmation), never as a "fix it and see" step, and with no hot air, no heat
gun and no hair dryer anywhere in this unpowered plan.

## Results log (blank; keep the post-cleaning electrical baseline from the DMM plan as the first entry)

| session date/time | instrument model + settings | card condition (flat/support) | set 1 mean / spread | set 2 mean / spread | placement spread | verdict | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |
