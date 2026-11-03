"""mk_milliohm_plan.py - render MILLIOHM_PLAN.md and MILLIOHM_WORKSHEET.md from milliohm_tests.json.

Tables are generated, not hand-written. Narrative comes from the two narrative files.
The DMM deliverables (PLAN.md, BENCH_SHEET.md, tests.json) are untouched by this script.
"""
import json
import re

import netlib
import milliohm_rules as KR

MM = json.load(open("milliohm_tests.json", encoding="utf-8"))
BY = {t["id"]: t for t in MM}
GROUPS = ["M0", "M1", "M2", "M3", "M4"]

TITLES = {
    "M0": "M0 - instrument identity and the safety gate (no probes on the card until this is filled)",
    "M1": "M1 - current-sense shunts RS1 and RS501 (four-terminal Kelvin arrangement)",
    "M2": "M2 - input-channel inductors L45 and L44 (DC winding resistance, not inductance)",
    "M3": "M3 - the eight NVVDD phase inductors (identical four-wire placement, in-circuit readings)",
    "M4": "M4 - low-resistance PCB connections (four-wire quantitative segments)",
}

NOTE = {
    "M0": ("Nothing in this group is a card measurement. The gate row exists to stop actuation: "
           "the mission forbids measurements on populated GPU circuitry before the instrument's "
           "test current and maximum/compliance voltage are checked. Fill the identity table first. "
           "The gate now states concrete limits, written as an ENGINEERING JUDGEMENT of this plan and "
           "not as a specification of the borrowed instrument: use the lowest test current the instrument "
           "can be set to, prefer 100 mA or less, and never accept a test current above 1 A; for any row "
           "touching NVVDD or a PS_NVVDD_PHASEn switch node require the compliance / open-circuit (test) "
           "voltage actually in use to be 0.5 V or less and prefer a dry-circuit (no-force) mode where the "
           "instrument offers one. If the instrument cannot be set inside that envelope, record what it "
           "can be set to and do not run M3 at all: leave those eight rows gated and write 'do not run M3' "
           "with the limit that could not be met. The instrument's own model, test current and compliance "
           "voltage stay UNKNOWN until read off the instrument or its manual."),
    "M1": ("Both shunts are the same SHAPE with the same DEVICE marker in the file, so they are the "
           "only genuinely comparable pair in this pass. Force terminals are the two large pads, "
           "sense terminals the two small pads (terminal roles from file geometry, INFERRED); "
           "the internal sense-to-current pairing stays UNKNOWN and is what the PAIR rows observe. "
           "A four-wire reading across the two large pads is an in-circuit reading, not the shunt's "
           "isolated DCR."),
    "M2": ("L44 and L45 are different SHAPEs on different channels, so they are NOT directly comparable; "
           "each is compared with itself across repeats. The target is DC winding resistance. The "
           "file-stated DEVICE marker is 1uH-class for both, which is never an ohm value."),
    "M3": ("All eight use identical SHAPE, identical DEVICE, identical through-hole pad and identical "
           "pad-centre span in the file, so the eight readings are comparable with each other - and the "
           "net facts say why: for each of the eight, its phase switch node net shares a component with "
           "NVVDD only through that inductor (VERIFIED in the file), so INFERRED from the model, that "
           "inductor is the single DC link between its switch node and the shared rail, there is no second "
           "modelled path out of that net, and the eight readings should agree. "
           "M3 PROBE ORDER RULE: L21, L16, L22, L18, L24, L14, L26, L13, then the same eight in reverse "
           "order L13, L26, L14, L24, L18, L22, L16, L21; five or more readings per row per probe set; two "
           "probe sets per row (probes removed and re-set between sets). Each reading is still an in-circuit "
           "effective resistance, not one part's DCR, because the eight share the NVVDD rail. A reproducible "
           "single-phase outlier is a LEAD, not a verdict: the DrMOS internals behind these switch nodes are "
           "not in the file (UNKNOWN) and this model cannot see through an IC or semiconductor part. Do not "
           "declare any inductor defective on an anomalous in-circuit reading; localize, magnify the "
           "through-hole joint, and only the J15 two-condition rule (localization PLUS through-hole padstack "
           "confirmation) may then consider a T12 touch-up - never soldering as a diagnostic experiment."),
    "M4": ("These are same-net or channel segments; the model states no ohm value for them, so there is "
           "no expected number. Four-wire removes lead resistance from the result; it does not remove "
           "trace geometry, copper planes, vias or parallel paths from the meaning of the number. "
           "Only same-span, same-pad-size segments are comparable."),
}


def probe_cell(t):
    parts = []
    for p in t["probes"]:
        role = p["role"].replace(" ", "-")
        ph = (p.get("physical") or "").replace("|", "/")
        parts.append(f"{role} = {p['ref']}.{p['pin']}" + (f" at {ph}" if ph else ""))
    return "; ".join(parts) if parts else "no probes (model/instrument row)"


def short_expected(text, n=520):
    t = re.sub(r"\s+", " ", text).strip()
    return t[:n] + (" ..." if len(t) > n else "")


def facts_cell(t):
    f = t["model_facts_from_file"]
    keys = ["nets", "span_mm", "span_force_mm", "span_sense_mm", "pad_areas_mm2",
            "device_stated_by_file", "dcr_model", "known_ohms_model", "model_class",
            "bridge_entry_from_bridges_json", "alt_paths_model_count", "other_model_paths",
            "nvvdd_members", "semis_on_nvvdd", "members", "finger_size", "same-net", "pads"]
    return "; ".join(f"{k}: {f[k]}" for k in keys if k in f)


def write_plan(path):
    out = []
    with open("MILLIOHM_narrative_head.md", encoding="utf-8") as fh:
        out.append(fh.read().rstrip())
    for g in GROUPS:
        out.append(f"## {g} - {TITLES[g]}")
        out.append(NOTE[g])
        out.append("")
        out.append("| test id | probes (roles, where to touch) | arrangement and clip fit | polarity | expected / meaning | can establish | cannot establish | isolation procedure (named, not performed) | comparability | model facts from the file |")
        out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for t in MM:
            if t["group"] != g:
                continue
            comp = t["comparability"]
            comp = comp if isinstance(comp, str) else json.dumps(comp)
            out.append("| " + " | ".join([
                t["id"], probe_cell(t),
                re.sub(r"\s+", " ", t["arrangement"]),
                re.sub(r"\s+", " ", t["polarity"]),
                short_expected(t["expected"], 700),
                short_expected(t["can_establish"], 160),
                short_expected(t["cannot_establish"], 160),
                short_expected(t["isolation_procedure_named_not_performed"], 160),
                short_expected(comp, 200),
                short_expected(facts_cell(t), 420),
            ]) + " |")
        out.append("")
    with open("MILLIOHM_narrative_tail.md", encoding="utf-8") as fh:
        out.append(fh.read().rstrip())
    txt = "\n".join(out)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return len(txt), txt.count("\n")


def blank():
    return "____"


def worksheet(path):
    out = ["# MILLIOHM_WORKSHEET - one block per row, fill in ink or a photo",
           "",
           "Rules that apply to every block: card out of the PC, unplugged, unpowered, flat and fully supported; "
           "check for residual voltage before any resistance row; record the instrument test current and test "
           "temperature with the readings; five or more stable readings without moving the probes, then remove "
           "and replace the probes and take the same number again; report mean, minimum, maximum and spread for "
           "each set; never drag probes across adjacent pads; never press an SMD part, bend the PCB or work near "
           "the GPU or GDDR6 BGA packages; no heating of any kind; if a reading cannot land cleanly on one pad, "
           "write SKIP and move on.",
           "",
           "Write three separate numbers where they exist: (1) measured reading in the meter's units, "
           "(2) the model reference (only where the file states a value), (3) what is inferred. Never merge them.",
           "",
           f"AUTHORIZATION: {KR.GATE_ID} - until the instrument record in the M0 rows is filled (model, genuine "
           "four-terminal Kelvin capability, range and resolution, accuracy, test current, maximum test current / "
           "compliance voltage, current reversal or thermoelectric EMF compensation, probe and Kelvin clip "
           "arrangement, test temperature), do not put probes on populated GPU circuitry. Fill the instrument line of "
           "the first measurement row from what the instrument itself shows, and keep the two input channels separate.",
           "Every reading taken here is an IN-CIRCUIT EFFECTIVE RESISTANCE unless the row proves there is no other "
           "model path; it is not an isolated part value (rule K3). A set whose spread is larger than the difference "
           "being investigated cannot answer the question - repeat or re-place the probes.",
           "",
           "SAFETY FOR EVERY BLOCK (rule K7): the card stays out of the PC, disconnected and unpowered; check for "
           "residual voltage on both rails before any resistance row; the meter is never a bench supply and never "
           "injects power into the GPU; never drag probes across adjacent pads - set down, lift, re-set; never lift a "
           "component terminal and never desolder anything to get a measurement; no hot air, no heat gun, no hair dryer, "
           "no heating of any kind; Kelvin clips on through-hole or large pads only, never on a 0.4 mm-pitch IC pin.",
           "",
           "Source data: milliohm_tests.json holds every generated row with its full generated text (expected, can "
           "establish, cannot establish, isolation, comparability, model facts). The instrument candidates and their "
           "tagged numbers are in instrument_shortlist.md; the fields still to record are in instrument_id_wishlist.md.",
           "",
           "GATE ENVELOPE (engineering judgement stated by this plan, NOT a specification of the borrowed instrument and "
           "NOT an instrument fact): use the lowest test current the instrument can be set to; prefer a test current of "
           "100 mA or less; never accept a test current above 1 A on any row of this pass. For every row whose probe sits "
           "on NVVDD or on a PS_NVVDD_PHASEn switch node, require the compliance / open-circuit (test) voltage actually "
           "in use to be 0.5 V or less, and prefer a dry-circuit (no force) mode where the instrument offers one, because "
           "that is where a switching node would act. Write the values the instrument was actually set to beside the gate "
           "rows. If the instrument cannot be set inside this envelope: do not run M3 at all - leave those eight blocks "
           "gated and write 'do not run M3' here, naming the limit that could not be met.",
           "",
           "M3 PROBE ORDER RULE (applies to the eight M3 blocks): probe L21, L16, L22, L18, L24, L14, L26, L13, then the "
           "same eight in reverse order L13, L26, L14, L24, L18, L22, L16, L21; five or more readings per row per probe "
           "set; two probe sets per row, with the probes removed and re-set between sets; record which order each value "
           "came from. NET LINK (VERIFIED in the file, then INFERRED): for each of the eight, its phase switch node net "
           "shares a component with NVVDD only through that inductor, so inside the model that inductor is the single DC "
           "link between its switch node and the shared rail, and the eight readings should agree. Where one of the eight "
           "disagrees reproducibly (both probe sets, both polarity orders, larger than the spread of the repeats), that is "
           "a LEAD, not a verdict; the DrMOS internals are not in the file (UNKNOWN).",
           "",
           "DECISION TABLE (what a result pattern justifies, and what it does not): see the 'Decision table' section of "
           "MILLIOHM_PLAN.md. In short - a reproducible single-phase outlier localizes attention only; a joint touch-up "
           "is considered only under the J15 two-condition rule (localization PLUS through-hole padstack confirmation); "
           "soldering is never a diagnostic step.",
           ""]
    n = 0
    for t in MM:
        n += 1
        out.append(f"## {n}. {t['id']}  ({t['group']} / {t['kind']})")
        out.append(f"- probes: {probe_cell(t)}")
        out.append(f"- arrangement + clip fit: {re.sub(chr(92) + 's+', ' ', t['arrangement'])}")
        out.append(f"- polarity order: {t['polarity']}")
        out.append(f"- instrument at the time of this row: model {blank()} | four-terminal Kelvin? {blank()} "
                   f"| force current {blank()} | test voltage / compliance {blank()} | range/step {blank()} "
                   f"| resolution {blank()} | accuracy {blank()} | current reversal or EMF compensation? {blank()} "
                   f"| probe/Kelvin arrangement {blank()} | card/pad temperature deg C {blank()}")
        out.append(f"- expected meaning (generated): {short_expected(t['expected'], 900)}")
        out.append(f"- can establish: {t['can_establish']}")
        out.append(f"- cannot establish: {t['cannot_establish']}")
        out.append(f"- isolation procedure if needed (named, NOT performed here): {t['isolation_procedure_named_not_performed']}")
        out.append(f"- comparable only with: {t['comparability'] if isinstance(t['comparability'], str) else json.dumps(t['comparability'])}")
        out.append(f"- model facts from the file (VERIFIED): {facts_cell(t)}")
        if t.get("next_if_suspicious"):
            out.append(f"- next step if the reading looks off (generated, not a repair decision): {t['next_if_suspicious']}")
            out.append(f"- decision-table check before any joint action: see the 'Decision table' section of MILLIOHM_PLAN.md"
                       " - a reproducible outlier localizes attention only, and a joint touch-up is considered only under the J15 two-condition rule (localization PLUS through-hole padstack confirmation); soldering is never a diagnostic experiment.")
        if t["kind"] in ("measurement", "pairing-check", "comparison"):
            out.append("- set 1 (probes placed once, then NOT moved): "
                       + " ".join(f"r{i+1} {blank()}" for i in range(6))
                       + " | mean " + blank() + " min " + blank() + " max " + blank() + " spread (max-min) " + blank())
            out.append("- set 2 (probes removed and replaced, same points, same order): "
                       + " ".join(f"r{i+1} {blank()}" for i in range(6))
                       + " | mean " + blank() + " min " + blank() + " max " + blank() + " spread " + blank())
            out.append("- repeatability (set2 mean minus set1 mean, sign kept): " + blank()
                       + " | is the spread smaller than the difference being investigated? " + blank())
            out.append("- verdict for this row: " + blank()
                       + " (bridge / no bridge / reading / no response / SKIP / inconclusive)")
            out.append("- time and condition (light, card support, meter mode, wire set): " + blank())
        else:
            out.append("- this row is not a card measurement: fill the identity or gate fields above it, "
                       "then write what changed here: " + blank())
        out.append("")
    head_txt = "wrote"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return len("\n".join(out)), "\n".join(out).count("\n"), n


def check(MM, plan_path, sheet_path):
    with open(plan_path, encoding="utf-8") as fh:
        plan = fh.read()
    with open(sheet_path, encoding="utf-8") as fh:
        sheet = fh.read()
    bad = []
    for t in MM:
        for where, txt in (("plan", plan), ("worksheet", sheet)):
            if t["id"] not in txt:
                bad.append(f"{t['id']} missing from {where}")
            for p in t["probes"]:
                tag = f"{p['ref']}.{p['pin']}"
                if tag not in txt:
                    bad.append(f"{t['id']} probe {tag} missing from {where}")
    for ref in ("RS1", "RS501", "L45", "L44", "L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"):
        if ref not in plan:
            bad.append(f"{ref} absent from the plan")
    for pin in ("A2", "A3", "B1", "B2", "B3"):
        if f"CN1.{pin}" not in plan:
            bad.append(f"CN1.{pin} absent from the plan")
    for gate in (KR.GATE_ID, KR.k5_no_threshold()):
        if gate not in plan:
            bad.append(f"gate/no-threshold text absent from the plan")
    for marker in ("IN-CIRCUIT EFFECTIVE RESISTANCE", "UNKNOWN", "UNKNOWN"):
        if marker not in plan:
            bad.append(f"marker {marker} absent")
    return bad


def main():
    a = write_plan("MILLIOHM_PLAN.md")
    b = worksheet("MILLIOHM_WORKSHEET.md")
    print(f"wrote MILLIOHM_PLAN.md: {a[0]} chars, {a[1]} lines")
    print(f"wrote MILLIOHM_WORKSHEET.md: {b[0]} chars, {b[1]} lines, row blocks: {b[2]}")
    bad = check(MM, "MILLIOHM_PLAN.md", "MILLIOHM_WORKSHEET.md")
    print("coverage problems:", len(bad))
    for x in bad[:20]:
        print(" ", x)
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
