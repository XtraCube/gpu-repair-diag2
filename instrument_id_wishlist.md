# instrument_id_wishlist - what to record off the borrowed milliohm meter

The borrowed meter is the only instrument this pass may use (the friend is five minutes away; the University lab with oscilloscopes is thirty minutes away and the card must be carried there). Nothing below is filled in yet: every field is UNKNOWN until read off the instrument. Do not copy any number from `instrument_shortlist.md` into these fields - the shortlist is a candidate list, not this instrument.

## Record from the instrument itself (photograph the label and the printed manual page)

1. Manufacturer and exact model, as printed. UNKNOWN until recorded.
2. Does it do genuine four-terminal (Kelvin) measurement? Look for a four-terminal mode, a "4-wire"/Kelvin label, four posts or two clip pairs. UNKNOWN.
3. Measurement range and resolution: the ohm/milliohm steps and the smallest displayed step. UNKNOWN.
4. Accuracy specification as printed (e.g. a percentage plus digits). UNKNOWN.
5. Available test currents (which currents the instrument offers, and which one is selected for a milliohm row). UNKNOWN.
6. Maximum test voltage / compliance voltage. UNKNOWN.
7. Current reversal (alternating force direction) or thermoelectric EMF compensation - yes / no / unknown. UNKNOWN.
8. Probe and Kelvin-clip arrangement actually available (jaws, spacing, wire type, whether clips hold a through-hole pad or a flat pad). UNKNOWN.

## Also record before any row is run (not instrument specifications, but conditions)

9. The force current and the compliance/test voltage settings that will be used, written down before probes touch circuitry. UNKNOWN.
10. Whether the instrument has a DC-volts mode at all, for the residual-voltage check. UNKNOWN.
11. The card/pad temperature at the time of the readings (room temperature plus a note if the card was recently handled); temperature of the pads themselves is UNKNOWN unless a thermometer is used, and no heating is allowed in this pass. UNKNOWN.
12. The two clip/wire sets to be used, and whether the same set is used for every comparable row (comparability requires it). UNKNOWN.

## Suitability gate (the mission's rule)

No measurement on populated GPU circuitry is authorized until items 5 and 6 are recorded and checked: the force current must be one the instrument itself states it supports for a milliohm row, and the compliance/test voltage must be inside the instrument's stated maximum. Until then every row of `milliohm_tests.json` stays at `authorization: AWAITING-INSTRUMENT-CONFIRMATION`, and the correct answer to "can I start?" is no.

## If the borrowed meter turns out not to fit

If it has no four-terminal arrangement, or its test current/compliance envelope cannot be established from the instrument or its manual, then: stop, and write that this pass cannot be run as planned (an instrument whose behaviour is unknown cannot support a milliohm pass). The DMM pass (`BENCH_SHEET.md`, `PLAN.md`) stays valid and unchanged, and the University-lab route is a separate, later, card-transport step.
