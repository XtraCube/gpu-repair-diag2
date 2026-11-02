---

## 1. Hypotheses

Each row lists the evidence for and against, the tests that discriminate it, and — honestly —
whether an unpowered DMM can see the fault at all. Nothing here is proven; the cause is UNKNOWN.

### (a) J15 / RS1 / L45 input joints (the 8-pin power connector and its filter)

- **For:** time-to-failure shrinks as load rises (60 s at 900 MHz lock, ~32 s at 997 MHz, ~9 s at
  ~1125 MHz, 1-2 s unlocked — OBSERVED). A current-path joint that is only *marginal* (not dead) is
  the classic shape: it survives light load and fails when the current is high. Xid 79 ("fell off
  the bus") is consistent with an input-joint trip, not only with a VRM fault (INFERRED reasoning,
  not a file fact).
- **Against:** the card failed identically with swapped power cables, a different PSU, a different
  motherboard, and in both PCIe slots (OBSERVED) — that rules out the *cable and the PSU*, not the
  card's own connector joints. The card also ran stable for a period at 1800 MHz in this machine.
- **Discriminating tests:** G1 (pin tail → the `12V_PEX6_8_INP` capacitor pads; the GND pins;
  RS1.4 → J15 tails; RS1.1 → L45.1) and G2 (J15 tail → `12V_PEX6_8_F1`). G2 crosses the RS1 bridge
  (USER-ASSERTED) and L45, so an open G2 reading does **not** localize to J15.
- **Detectable?** Partially. A fully open joint reads open and is found. A joint that is merely
  high-marginal is invisible: the DMM resolves milliohms as "connected" (R5), and a joint that only
  fails at operating current is a load-only fault.

### (b) Slot-plug CN1 joints and their rungs

- **For:** the fault follows the card across both PCIe slots and a different motherboard
  (OBSERVED) — so a card-side defect (a finger pad, a rung, or the plug's own joints) is favoured
  over a board-side one. In the file the fingers are contacts on `12V` (10 members) and the rungs sit
  on the `12V`/`12V_INN` nets before the slot shunt RS501.
- **Against:** the CN1 fingers are mechanical/electrical contacts in the slot; the card was stable
  for two days in the same slot, and nothing was reported about the fingers.
- **Discriminating tests:** G3 (CN1 A2/A3/B1/B2/B3 against each other, RS501 joints, pads on `12V_F`).
- **Detectable?** Partially. A dead finger pad or a dead rung reads open. A pad that still conducts
  through a hairline crack reads connected.

### (c) One NVVDD phase, or that phase's control arms

- **For:** the failure scales with load, which is what a single weak phase (or a weak shunt/sense
  arm feeding it) does. All eight power inductors are 0.22uH (VERIFIED, oracle + file) with pin 2 on
  the single 848-member `NVVDD` net, and the eight `PS_NVVDD_PHASEn` nodes hang off that same net.
- **Against:** the file cannot say which phase is weak; `U518`'s part number is UNKNOWN, and its
  internal circuitry is not modeled, so a phase that mis-computes (rather than having a dead joint)
  is invisible to a DMM.
- **Discriminating tests:** G5 — same-net pairs and 0-ohm legs per phase (`PS_NVVDD_VDD_PHn`,
  `PS_NVVDD_BOOT_PHn`, `PS_NVVDD_SNUB_PHn`, `PS_NVVDD_S_TMON_PHn`, `PS_NVVDD_PHn_ZCD*`,
  `PS_NVVDD_PHASEn`), and G4 for the RS1 Kelvin arms. The phase-to-phase comparison is
  **not** informative: all eight read the same through `NVVDD`, so they are not a comparison of
  phases against each other.
- **Detectable?** Partially. A dead resistor leg or a dead inductor joint in one phase reads open
  (G5 segments). A phase whose controller logic is wrong, or whose DCR is merely high, is not
  detectable (R8: inductor DCR is UNKNOWN).

### (d) U518's current-sense / IMON / LLTH / COMP pins (pins 21-30, the residue side)

- **For:** the brown, IPA-soluble residue was concentrated on the U518 side, pins 21-30
  (OBSERVED); the solder fillets on that side may look different from the other three sides
  (OBSERVED, unsure); previous rework by an earlier owner is possible (INFERRED, unproven).
- **Against:** the residue was present **before** any work and during the stable period, and
  cleaning it changed nothing (OBSERVED) — so residue alone cannot be the cause. The IC's own
  circuitry is unmodeled (part number UNKNOWN, marking unreadable): its role as a
  multiphase-controller-like part is INFERRED from net names only.
- **Discriminating tests:** G7 — adjacent-net pad pairs on the passives sharing those nets
  (topology observation, exploratory, **no pass/fail**). U518's own pins are 0.4 mm pitch: do not
  probe them with the wide probes.
- **Detectable?** Partially, and weakly. G7 can show leakage between two nets that should be
  separate, or an open passive joint near those pins. It cannot see inside U518, and any reading
  across it is unreliable (R4, R7).

### (e) GPU core or GDDR6 BGA joints (cooler pressure, board flex)

- **For:** the fault appeared right after physical handling — new thermal pads fitted, then the PC
  disassembled (OBSERVED history). Cooler pressure and flex are exactly what BGA corner joints are
  sensitive to, and re-tracing the software steps did not restore stability (OBSERVED).
- **Against:** no visible defects were reported when the card was opened (OBSERVED); the residue and
  the odd fillets sit at U518, not under the cooler (OBSERVED). No warp or lifted corner was seen.
- **Cross-hypothesis note (INFERRED):** the history — stable until the card was opened and re-padded,
  then breaking again after the PC was disassembled, and software re-tracing never restoring it — fits
  (a) the J15/RS1/L45 input joints and (e) this BGA/flex family **best** of the six. The same
  handling touches both areas, so history alone does not separate them.
- **Detectable?** Mostly **no**. This plan forbids probing near BGA packages, and a static unpowered
  DMM on an unsupported board cannot reproduce a flex-dependent fault. Testing (e) at all means a
  microscope and a re-seated cooler — a lab job, not this DMM. If only (e) can be true and no
  unpowered test can see it, say so rather than claiming the card is clean.

### (f) PCB cracks and vias

- **For:** the solder joints of through-passives run through holes and the short solder channels
  between pads; a cracked or only partly filled joint behaves exactly like a joint that reads
  connected now but fails under load (INFERRED, no direct evidence).
- **Against:** nothing observed; the plan has no direct evidence of a crack.
- **Discriminating tests:** the R3 (no path) rows in G3, G5 and G7, plus the open readings in G1/G3.
- **Detectable?** Partially — mainly visually. A partially cracked via still conducts and reads
  connected (this is the one DMM result that most often means "the joint is fine, the path is not").

## 2. Visual inspection checklist (macro camera; no heat, no pressing)
Look with the eye or a macro camera **before** and after the electrical pass; record scale (put a
0.5 mm graduated card in shot) and keep the same magnification for comparisons.

1. **U518 pins 21-30 side vs the other three sides** (this is the residue side). Compare fillet
   shape and continuity side to side; look for: pins not in a line, pins with no fillet, pins with
   solder covering the joint where a fillet should be, discoloured or bubbled solder, and any pad
   that looks re-tinned. U518 is a 0.4 mm-pitch QFN plus one 3.700 mm centre pad on `GND` (VERIFIED).
2. **The resistors and capacitors around U518** (the G7 passives): pad lift, a missing fillet on one
   side of a bead, and whether the solder fillets on both sides of each passive are intact.
3. **J15 pin joints**: eight through-hole pins (VERIFIED in the file: TOP + INNER x4 + BOTTOM
   padstacks, 2.819 mm holes, 4.200 mm pitch, plus 2.997 mm mechanical holes). Check that each pin
   shows solder on both faces and that no pin is shadowed by residue.
4. **RS1** (the 0.005ohm four-pad SMD part on the J15 path): all four pads present, the two big
   pads (1.450 x 3.400 mm) and the two small sense pads (0.760 x 0.910 mm) intact (VERIFIED).
5. **CN1 pads / finger runs** and their rungs (the `12V` and `12V_INN` nets) — look at the finger
   edges and the solder on the rungs, but do not rub or scratch a finger to see it better.
6. **The inductor row** (the eight 0.22uH power inductors) and L45: through-hole pads (VERIFIED
   2.300 mm holes), no missing bead, solder present on both faces of every inductor pad, and no
   cracked or only partly filled solder at those pads.

## 3. Safety (applies to every test above)

- Card **out of the PC, unplugged, unpowered**, lying flat and fully supported. No PC, no slot, no
  power at any point in this plan.
- If a powered lab session is ever run, **check the rails with DC volts first**, before any
  resistance or diode work (section 4).
- **Capacitors read as charging.** Expect a slow upward creep in a resistance reading near a
  capacitor: that is the capacitor holding a bias, not a fault (R4). On an unpowered card this is
  harmless — there is no power source and no energy in the card. To take a baseline: unplug the card,
  wait for it to settle with nothing touching it, then record the baseline with the probes touched
  **together OFF the card** (on the bench, not on a pad); that reading is the shorted-probe baseline.
  Take the row's reading in that same probe condition. Repeat the row before believing any creep or
  flicker (see the G8 repeats).
- **No hot air, no hair dryer, no heat gun.** The T12 iron is not used as a diagnostic step here at
  all (see section 5).
- **Do not heat U518.** The reason is the tool, not the part's age: a T12 cannot safely reflow a
  0.4 mm QFN — its tip carries far too much heat for a 0.220 x 0.650 mm pad, it cannot reach a
  perimeter pin without sitting on the neighbouring pads (0.400 mm apart), and the passives within
  a millimetre of U518 would take the same heat. No heat anywhere in this unpowered plan (section 5
  is the only place a soldering iron is even considered, and only for J15's through-hole joints).
- Never press on an SMD part, never bend the PCB, never work near the GPU or GDDR6 BGA packages
  while probing. If a joint looks suspicious, look at it under magnification instead.

## 4. Optional lab section (only if the university lab turns out to be available — UNCONFIRMED)

- A **borrowed milliohm meter** (USER-ASSERTED available, a friend about 5 minutes away; model
  and specifications UNKNOWN until `instrument_id_wishlist.md` is filled) does NOT change what may
  be probed and does not decide a verdict. What it adds is resolution: readings that the ordinary
  DMM could only call "connected" become numbers, so the meter's own probe footprint and a
  same-net ladder of known spans (short / middle / long) become the reference, and a B0 baseline
  taken with the probes together OFF the card is subtracted from later rows. The DCR of shunts,
  power inductors and ferrite beads stays UNKNOWN (R5/R8), and a number is still only a model
  reference - it is never compared to a spec value and never makes a pass/fail call by itself.
  That pass is written up separately in `MILLIOHM_PLAN.md` / `MILLIOHM_WORKSHEET.md` with their own
  validator, and it is gated: the meter's test current and compliance (test) voltage must be
  recorded and judged suitable before probes go on populated GPU circuitry.
- **Instrument access changes the order of work, not the safety rules.** The milliohm meter is
  local, so it runs before anything that needs travel. Oscilloscopes exist only at the university
  lab (USER-ASSERTED, about 30 minutes away) and cannot be borrowed - the card itself must be
  carried there. Treat that as the LAST step: carry the card fully unpowered, unplugged, flat and
  fully supported on a rigid tray, never by a connector or a heat exchanger, no flexing, and re-run
  the G0 calibration rows after arrival before believing anything else, because a calibration that
  passed at home proves the card survived the trip only if it passes again there.
- An **LCR meter** can flag a capacitor whose electrolytic fill is gone, or a soaked pad, without
  touching the joint.
- A **microscope** with a calibrated stage; a **thermal camera** is for a *powered* card only.
- Any powered test needs: a **proper slot fixture** (a known-good donor board or a rated
  enclosure), a **rated differential probe** for anything that touches the rails, **never** an
  earth-referenced scope clip on a switching node, and **never** powering the card from a lone
  8-pin cable.

## 5. Decision table

| Result pattern | What it justifies |
| --- | --- |
| Any G0 pair reads open or clearly above the shorted-probe baseline, reproducibly | Suspect a boardview/card mismatch or a damaged pad. Do **not** interpret later G1-G3 failures. Re-run G0 after cleaning the specific pads; consider the macro camera. Do not solder. |
| All G0 pass, a G1 pair reads open, or reads clearly and reproducibly above the shorted baseline | Localizes to that J15 pin joint. Microscope that pin. Only then consider the T12 (section 5 rules below). |
| G2 reads open only | **Not** enough to localize: it can come from RS1 (the bridge is USER-ASSERTED), L45, a via, or a trace. Do further tracing (G1 + G4), then microscope. |
| G3 pair open | Slot-plug pad or its rung. Microscope CN1; check the matching rung visually. |
| G4 RS1.3-R276.1 far above 49.9, or open | The RS1 sense arm or the R276 joint (known 49.9 ohm, VALUE class). |
| G4 RS1.3-R261.2 far above 68100, or open | The RS1 sense arm or the R261 joint (known 68100 ohm, VALUE class). |
| G4 RS1.2-R275.1 reads clearly and reproducibly above the 0-ohm baseline | The 0-ohm leg's joint (R275 = 0 ohm). |
| G4 RS1.2 <-> RS1.3 any reading | Record only; the sense-pad-to-current-pad pairing is UNKNOWN. No verdict. |
| G5 0-ohm segment reads clearly and reproducibly above baseline | That resistor leg or its through-hole channel. Microscope the segment ends. |
| G6 rails: readings vary between repeats | Capacitors charging and IC junctions (R4/R7) - this is normal and is compared only against the same probe pair, never against another board. |
| Everything passes, including the G8 repeats, and the fault persists under load | The DMM has cleared the input joints and slot channel it can reach. The remaining hypotheses (BGA, load-only joints, controller logic, thermal) are not detectable in this state. Selling the card as-is with an honest description of what was cleared is legitimate. |
| Flicker between repeats on an otherwise-passing pair | A marginal contact. Record it, microscope it, do not press it "to fix it". |

**T12 touch-up rule for J15's through-hole joints — both conditions required:**
(1) a **G1** test, or a **reproducible G8** fault, that localizes the problem to a specific J15
pin joint; **and** (2) the padstack in the file confirms the connector is **through-hole**
(VERIFIED in this file: TOP + INNER x4 + BOTTOM — but the file-to-card match is UNVERIFIED, so also
confirm physically that the pin you are looking at is a through-hole pin on the card).
An open **G2** reading alone is not enough, because it can come from RS1, L45, a through-hole
channel or a trace.
**Never** recommend soldering as a diagnostic experiment: a repair is only justified by a
localized, reproducible failure, and it changes the card's history (this card may already have
been reworked by a previous owner - INFERRED, unproven).

## 6. Results (fill in as you go; keep the sheet, do not clean the card before the first row)

The first electrical baseline is the card's **current post-cleaning state** — record it and keep it.

| # | Test id | Mode | Reading | Baseline (probes together) | Delta vs baseline | Distance mm | Verdict: OK / SUSPICIOUS / RECORD ONLY | Note (repeat count, flicker, probe condition) |
| - | --- | --- | --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |   |   |   |
