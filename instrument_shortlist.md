# instrument_shortlist.md - candidate four-wire milliohm instruments (background, not the borrowed instrument)

The borrowed instrument's **exact model is UNKNOWN** and must be filled in by the user from the
instrument itself (a photo of the label, or the manual). Nothing below identifies it. Each row is
tagged by how it was obtained this session:

- **VERIFIED** = read from the page fetched this session.
- **SNIPPET** = the search-result text names it; the page was not opened this session.
- **UNKNOWN** = not stated by the source, or not looked up.

Nothing here is an instrument specification for the borrowed meter. Do not copy a row's numbers into
a measurement note as if they were the borrowed instrument's.

| Candidate | Four-terminal (true Kelvin) | Range | Resolution | Accuracy | Test currents | Max test current | Compliance / test voltage | Current reversal / EMF compensation | Probe / Kelvin-clip arrangement | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| RS PRO ILOM-508A handheld ohmmeter | "Measurement Type 4" (SNIPPET/VERIFIED page title) | "Maximum Resistance Measurement 20000 ohm" (VERIFIED page title); "0.1 mohm to 20 kohm in six switchable steps" (SNIPPET) | "100 muohm" (VERIFIED page title); "4 digits resolution 0.1 m ohm" (SNIPPET) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | "one pair of coated clips" (SNIPPET) | https://www.rs-online.vn/p/milliohm-meter/ (fetched); https://www.my.rs-online.com/web/p/ohmmeters/1240940; https://www.kit-elec-shop.com/gb/metrology/5763-milli-ohmmeter-rs-pro-4-digits-resolution-0-1m-ohm-ilom-508a.html |
| Gossen Metrawatt M273S (METRAHIT IM XTRA BT) | "4-wire connection (Kelvin measurement)" (SNIPPET) | UNKNOWN (this session) | UNKNOWN | UNKNOWN | "with 200 mA or 1 A" for the milliohm mode (SNIPPET) | UNKNOWN | instrument also has "Insulation tester with test voltage from 50 to 1000 V" and "Inter-turn short circuit test with 1000 V test voltage" - that is a different function, not a resistance compliance limit (SNIPPET) | UNKNOWN | UNKNOWN | https://primebuy.com/product/gossen-metrawatt-m273s-metrahit-im-xtra-bt-multimeter-milliohmmeter; https://www.gossenmetrawatt.de/en/products/measuring-and-test-technology/test-technology/earthing-insulation-low-resistance/low-resistance-measurement/metrahit-im-xtra-bt/; manual PDF: https://www.gossenmetrawattusa.com/media/86205/metrahit-im-serie-ba_gb.pdf |
| METRAHIT 27M / 27I | "Kelvin connection (4-wire measurement) - suppresses influence from conductor and contact resistances" (SNIPPET) | UNKNOWN | UNKNOWN | UNKNOWN | "Measuring current can be selected according to the measuring task" (SNIPPET, values UNKNOWN) | UNKNOWN | "insulation tester" functions exist (values UNKNOWN) | UNKNOWN | UNKNOWN | https://media.distrelec.com/Web/Downloads/_t/ds/Z109C_eng_tds.pdf; https://www.instrumentation2000.com/media/pdf/gmc-metrahit27m-data-sheet.pdf |
| GW-Instek GOM-802 (E17 family, D.C. milli-ohm meter) | "Four-Terminal Measurement Technique" (SNIPPET) | "0.05% reading + 6 digits 300m / 30m" (SNIPPET, ranges partly unread) | as above | "High Accuracy 0.05%" (SNIPPET) | UNKNOWN | UNKNOWN | UNKNOWN | "Temperature Compensation and Measurement" exists (SNIPPET) | UNKNOWN | https://www.gwinstek.com/en-US/products/downloadSeriesSpec/867; https://www.instrumentation2000.com/media/pdf/gw-gom-802-manual.pdf |
| Kelvin clip lead set: IETC/IETL KK110 | "true four terminal connections ... minimizing the affects of lead resistance" (VERIFIED) | n/a (leads, not a meter) | n/a | n/a | n/a | "Max. Voltage Rating of Cable 425 Vdc" (VERIFIED, cable rating, not a compliance current) | "Max.Operating Temp 131 F (55 C)" (VERIFIED) | "gold-plated beryllium copper jaws ... low thermal emf to copper" (VERIFIED) | jaw opening UNKNOWN; wire UNKNOWN; "Length 30 Inches", spade lugs (VERIFIED) | https://www.ietlabs.com/kk110.html (fetched) |
| Kelvin clip set: Keysight 11062A | "Kelvin clip set ... 4-wire resistance measurements" (SNIPPET) | n/a | n/a | n/a | "Maximum current: 10 A" (SNIPPET) | 10 A (SNIPPET) | "Maximum voltage: 42 V dc" (SNIPPET) | UNKNOWN | "maximum jaw opening is 7.9 mm (0.31 in.)", "Maximum wire size: #18 AWG" (SNIPPET) | https://www.keysight.com/us/en/product/11062A/kelvin-clip-set.html (page blocked this session, 403) |

## What still has to be recorded about the borrowed instrument (all UNKNOWN now)

- manufacturer, exact model
- true four-terminal (Kelvin) support
- measurement range, resolution, accuracy specification
- available test currents, maximum test current
- maximum test voltage / compliance voltage
- current reversal or thermoelectric EMF compensation
- probe and Kelvin-clip arrangements (jaw opening, wire size, spacing)

The suitability gate in MILLIOHM_PLAN.md stays closed until the test current and the
test/compliance voltage are recorded. See `diag2/instrument_id_wishlist.md` for the one-line list to
send the friend who owns the instrument.
