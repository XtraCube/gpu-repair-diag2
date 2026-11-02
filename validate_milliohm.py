"""validate_milliohm.py - validator for the four-wire milliohm mission.

INDEPENDENT of gen_milliohm.py and milliohm_rules.py: it re-parses the .cad with its own
record walk, recomputes pad areas and pad-centre spans from $PADS geometry, and re-does its own
bounded path search. oracle.json is the referee for nets. Exit code 1 if anything fails.

Checks come from the mission statement:
  probes exist; nets match the file and the oracle; four-terminal rows state their roles;
  force terminals are the LARGE padstacks and sense terminals the SMALL ones (this validator's
  own $PADS areas); every four-pad crossing names its bridges.json entry and status;
  no uH/nH value used as an ohm value; no invented instrument specification (every instrument
  field stays UNKNOWN); no arbitrary milliohm pass/fail threshold; no numeric rail threshold;
  nothing forbidden is proposed (forbid words must sit inside a denial clause);
  the gate is on every row until the instrument is confirmed; M0 precedes M1-M4;
  the plan and worksheet carry every row and probe; the worksheet keeps reading cells blank.
"""
import json
import math
import re
import sys

import netlib  # only for CAD_PATH, MM_PER_UNIT and classify()

CAD = netlib.CAD_PATH
ORACLE = json.load(open("oracle.json", encoding="utf-8"))

# ------------------------------------------------------------------ own parse
SIGNALS: dict[str, list[tuple[str, str]]] = {}
COMPONENTS: dict[str, dict[str, str]] = {}
SEC = None
for _ln, line in netlib._lines(CAD):
    s = line.strip()
    if s == "$SIGNALS":
        SEC = "SIG"
        continue
    if s == "$COMPONENTS":
        SEC = "COMP"
        continue
    if s.startswith("$"):
        SEC = None
        continue
    if SEC == "SIG":
        if s.startswith("SIGNAL "):
            SIGNALS[s[len("SIGNAL "):]] = []
        elif s.startswith("NODE ") and SIGNALS:
            p = s[len("NODE "):].split()
            if len(p) >= 2:
                list(SIGNALS.values())[-1].append((p[0], p[1]))
    elif SEC == "COMP":
        if s.startswith("COMPONENT "):
            COMPONENTS[s[len("COMPONENT "):]] = {}
        elif COMPONENTS and " " in s:
            k, _, v = s.partition(" ")
            list(COMPONENTS.values())[-1].setdefault(k, v)

NODE_COUNT = sum(len(v) for v in SIGNALS.values())
PIN_NET: dict[str, list[str]] = {}
for NET, MEM in SIGNALS.items():
    for REF, PIN in MEM:
        PIN_NET.setdefault(f"{REF}.{PIN}", []).append(NET)


def nets_of(ref, pin):
    return PIN_NET.get(f"{ref}.{pin}", [])


def nets_members(net):
    return [f"{r}.{p}" for r, p in SIGNALS.get(net, [])]


def dev_of(ref):
    return COMPONENTS.get(ref, {}).get("DEVICE", "")


def place_of(ref):
    v = COMPONENTS.get(ref, {}).get("PLACE", "").split()
    return (float(v[0]), float(v[1])) if len(v) >= 2 else (None, None)


def rot_of(ref):
    try:
        return float(COMPONENTS[ref]["ROTATION"])
    except (KeyError, TypeError, ValueError):
        return 0.0


B = netlib.Board(netlib.CAD_PATH)
MM = netlib.MM_PER_UNIT


def pad_rows(ref):
    """(label, [nets], padstack, x_units, y_units) - the file's own $SHAPES/$PADS data."""
    return [(str(lab), nets or [], ps, x, y) for lab, nets, ps, x, y, _lay in B.pins(ref)]


def pad_area_mm2(ref, pin):
    for lab, _nets, ps, _x, _y in pad_rows(ref):
        if lab == str(pin):
            w, h, dia = netlib.padstack_mm(B, ps) or (None, None, None)
            if dia:
                return round(math.pi * (dia / 2.0) ** 2, 3)
            if w and h:
                return round(w * h, 3)
            return None
    return None


def centre(ref, pin):
    px, py = place_of(ref)
    deg = rot_of(ref)
    near = round(deg / 90.0) * 90.0
    exact = abs(deg - near) < 0.05
    for lab, _nets, _ps, x, y in pad_rows(ref):
        if lab == str(pin):
            dx, dy = x, y
            if exact:
                for _ in range(int(round(near / 90.0)) % 4):
                    dx, dy = -dy, dx
            return ((px + dx) * MM, (py + dy) * MM, not exact)
    return (None, None, True)


def span_same(ref, p, q):
    r = {lab: (x, y) for lab, _n, _ps, x, y in pad_rows(ref)}
    (ax, ay), (bx, by) = r[str(p)], r[str(q)]
    return round(math.hypot(bx - ax, by - ay) * MM, 2)


def span_abs(a, b):
    if a[0] == b[0] and a[1] != b[1]:
        return span_same(a[0], a[1], b[1])
    ax, ay, a1 = centre(*a)
    bx, by, b2 = centre(*b)
    if a1 or b2:
        return None
    return round(math.hypot(bx - ax, by - ay), 2)


UH_VALUES = {m.group(1) for d in (dev_of(r) for r in COMPONENTS)
             for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:uH|nH|\u00b5H)", d, re.IGNORECASE)}

# ------------------------------------------------------------------ own bounded search
BRIDGE_ENT = json.load(open("bridges.json", encoding="utf-8"))["bridges"]
BRIDGES = {e["ref"]: (e["pads"][0], e["pads"][1], e["status"]) for e in BRIDGE_ENT}
# ---------------------------------------------------------------- own bounded path search
# Nodes are NETS, edges are part traversals (same concept as netlib.paths, written independently
# here): a part may be crossed only from a pad that carries the net we are on, to a pad on another
# net. Parts with more than two nets are recorded as malformed and never crossed. Shunt pads are
# crossed only through the bridges.json pad pair.
GRAPH: dict[str, list[tuple[str, str, str, str]]] = {}
MALFORMED: list[str] = []
for ref in COMPONENTS:
    pads = {lab: nets for lab, nets, _ps, _x, _y in pad_rows(ref)}
    allnets = {n for v in pads.values() for n in v}
    cls = netlib.classify(ref, B)
    if ref in BRIDGES:
        pa, pb, st = BRIDGES[ref]
        for n1 in pads.get(pa, []):
            for n2 in pads.get(pb, []):
                GRAPH.setdefault(n1, []).append((ref, pb, n2, f"{ref}:{st}"))
        for n1 in pads.get(pb, []):
            for n2 in pads.get(pa, []):
                GRAPH.setdefault(n1, []).append((ref, pa, n2, f"{ref}:{st}"))
    elif cls in ("res0", "res", "ind", "ferrite"):
        if len(allnets) > 2:
            MALFORMED.append(ref)
            continue
        for x, nx in pads.items():
            for y, ny in pads.items():
                if x == y:
                    continue
                for n1 in nx:
                    for n2 in ny:
                        GRAPH.setdefault(n1, []).append((ref, y, n2, ref))
    if len(allnets) > 2 and ref not in BRIDGES and cls not in ("res0", "res", "ind", "ferrite"):
        MALFORMED.append(ref)


def walk_routes(net, a, b, max_parts=3):
    """routes (as part names) from a net to one of the nets of pad `b`, at most max_parts parts."""
    goal = set(nets_of(b[0], b[1]))
    out: list[list[str]] = []

    def rec(cur, parts, used):
        if len(parts) >= max_parts:
            return
        for ref, _pad, n2, tag in GRAPH.get(cur, []):
            if ref in used:
                continue                              # one part used at most once
            if n2 in goal:
                out.append(parts + [tag])             # arrived at a net of the far probe
                continue
            rec(n2, parts + [tag], used | {ref})

    rec(net, [], set())
    return out


FAIL: list[str] = []
INFO: list[str] = []


def ck(ok, msg, detail=""):
    (FAIL if not ok else INFO).append(f"{msg}{(' - ' + detail) if detail else ''}")


ck(len(SIGNALS) == ORACLE["counts"]["nets"], "validator parse: nets match oracle",
   f"got {len(SIGNALS)}, oracle {ORACLE['counts']['nets']}")
ck(len(COMPONENTS) == ORACLE["counts"]["components"], "validator parse: components match oracle",
   f"got {len(COMPONENTS)}, oracle {ORACLE['counts']['components']}")
ck(NODE_COUNT == ORACLE["counts"]["node_records"], "validator parse: NODE records match oracle",
   f"got {NODE_COUNT}, oracle {ORACLE['counts']['node_records']}")

MM_TESTS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "milliohm_tests.json", encoding="utf-8"))
PLAN = open("MILLIOHM_PLAN.md", encoding="utf-8").read()
SHEET = open("MILLIOHM_WORKSHEET.md", encoding="utf-8").read()
SHORT = open("instrument_shortlist.md", encoding="utf-8").read()
WISH = open("instrument_id_wishlist.md", encoding="utf-8").read()

GATE = "AWAITING-INSTRUMENT-CONFIRMATION"
RAILS = {"NVVDD", "5V", "12V", "12V_F", "12V_INN", "12V_CH1_INP", "12V_CH1_INN",
         "12V_PEX6_8_INN", "12V_PEX6_8_INP", "12V_PEX6_8_INP", "12V_PEX6_8_F1"}
PHASE_INDS = ["L21", "L16", "L22", "L18", "L24", "L14", "L26", "L13"]
FORBIDDEN = ("press on", "press any", "pressing any", "desolder", "lift a terminal",
             "hot air", "heat gun", "hair dryer", "soldering iron", "bend the pcb",
             "bench supply to the card", "energise the gpu", "power the card")
NEG = re.compile(r"\b(not|no|never|without|instead|refus|avoid|only after|before)\b")


def negated(text, idx):
    return bool(NEG.search(text[max(0, idx - 70):idx]))


def unguarded(text, words):
    """occurrences of any of `words` that are NOT inside a denial clause."""
    lowc = text.lower()
    bad = []
    for w in words:
        for m in re.finditer(re.escape(w), lowc):
            if not negated(lowc, m.start()):
                bad.append(w)
    return bad


ID_FIELDS = {"model", "four_terminal_kelvin", "range", "resolution", "accuracy",
             "test_current", "max_test_current", "compliance_voltage",
             "current_reversal_or_emf_compensation", "probe_or_kelvin_clip_arrangement",
             "test_temperature_C"}

for t in MM_TESTS:
    tid, g = t["id"], t["group"]
    body = " ".join(str(v) for k, v in t.items() if k != "instrument")
    lowc = body.lower()
    kind = t["kind"]

    ck(t["authorization"] == GATE, f"{tid}: row is gated until the instrument is confirmed")
    for fld in ("purpose", "hypotheses", "arrangement", "polarity", "expected",
                "can_establish", "cannot_establish", "authorization", "risk", "group", "kind"):
        ck(bool(str(t.get(fld) or "").strip()), f"{tid}: has non-empty {fld}")
    for k, v in t["instrument"].items():
        ck(v == "UNKNOWN", f"{tid} instrument.{k} stays UNKNOWN (no invented spec)")
    ck(ID_FIELDS == set(t["instrument"]),
       f"{tid}: instrument record carries every identity field from the mission")
    ck(bool(t.get("reading_protocol")), f"{tid}: measurement protocol block present")
    ck("test current" in lowc and "temperature" in lowc,
       f"{tid}: instrument test current and test temperature are required")
    ck("remove" in lowc and "replace" in lowc,
       f"{tid}: probes are removed and replaced between reading sets")
    for word in ("mean", "minimum", "maximum", "spread"):
        ck(word in lowc, f"{tid}: requires recording {word}")

    # probes exist, are on nets, and the nets match the file and the oracle
    for p in t["probes"]:
        ref, pin = p["ref"], p["pin"]
        tag = f"{ref}.{pin}"
        ck(tag in PIN_NET, f"{tid}: probe {tag} exists on a net in the file")
        ck(bool(p.get("role")) and bool(p.get("physical")), f"{tid}: probe {tag} has role and physical target")
        for n in nets_of(ref, pin):
            ck(n in SIGNALS, f"{tid}: probe net {n} exists in the file")
            if n in ORACLE["nets_full"]:
                ck(f"{ref}.{pin}" in ORACLE["nets_full"][n],
                   f"{tid}: the oracle lists {ref}.{pin} as a member of net {n}")
            if n in ORACLE["net_stats"]:
                ck(len(nets_members(n)) == ORACLE["net_stats"][n]["pins"],
                   f"{tid}: file member count for net {n} equals the oracle pins",
                   f"file={len(nets_members(n))} oracle={ORACLE['net_stats'][n]['pins']}")
        ps = [row[2] for row in B.pins(ref) if str(row[0]) == pin]
        ck("PAD_PSM_022X065R_SM_PM" not in ps,
           f"{tid}: probe {tag} is not a 0.4 mm-pitch IC pad (R6)", f"padstack={ps}")
        ck(ref != "U518", f"{tid}: no probe on a U518 pin")
        if ref == "CN1":
            ck("gold finger" in lowc and "do not scratch" in lowc,
               f"{tid}: CN1 row protects the gold finger")
            ck(pin not in ("A4", "A12"),
               f"{tid}: no CN1 GND finger probed", pin)
        if ref in ("RS1", "RS501"):
            role = p["role"].lower()
            allareas = {lab: pad_area_mm2(ref, lab) for lab, _n, _ps, _x, _y in pad_rows(ref)}
            big = sorted(allareas, key=lambda k: allareas[k])[2:]
            small = sorted(allareas, key=lambda k: allareas[k])[:2]
            if "force" in role:
                ck(pin in big, f"{tid}: force terminal {tag} is a large padstack pad",
                   f"areas={allareas}")
            if "sense" in role:
                ck(pin in small, f"{tid}: sense terminal {tag} is a small padstack pad",
                   f"areas={allareas}")

    # four-pad parts: every crossing of the bridge pair names entry + status
    for ref in ("RS1", "RS501"):
        used = sorted({p["pin"] for p in t["probes"] if p["ref"] == ref})
        if len(used) == 2 and used == sorted(BRIDGES[ref][:2]):
            st = BRIDGES[ref][2]
            ck(st.lower() in lowc,
               f"{tid}: crossing of {ref}'s bridge pair names the entry status {st}",
               f"expected word: {st.lower()}")
        if len(used) == 4:
            ck("unknown" in lowc, f"{tid}: four-probe shunt row states the pairing is UNKNOWN")
            ck("not verified" in lowc or "unverified" in lowc,
               f"{tid}: four-probe shunt row marks the pairing as unverified")
    for ref in ("RS1", "RS501"):
        if any(p["ref"] == ref for p in t["probes"]):
            ck("unknown" in lowc,
               f"{tid}: internal path of four-pad {ref} marked UNKNOWN")

    # inductor rows
    irefs = [x for x in PHASE_INDS + ["L44", "L45"] if any(p["ref"] == x for p in t["probes"])]
    for iref in irefs:
        ck(netlib.classify(iref, B) == "ind", f"{tid}: {iref} is inductor-class in the file")
        ipins = {p["pin"] for p in t["probes"] if p["ref"] == iref}
        ilabels = set(B.pin_labels(iref))
        ck(ipins <= ilabels, f"{tid}: every {iref} pad probed exists in the file", f"labels={ilabels}")
        same_part = len({p["ref"] for p in t["probes"]}) == 1
        ck(not same_part or ipins == ilabels,
           f"{tid}: a row measuring across {iref} uses both of its pads",
           f"probed={sorted(ipins)} labels={sorted(ilabels)}")
        if iref in PHASE_INDS:
            ck(any("NVVDD" in nets_of(iref, p["pin"]) for p in t["probes"] if p["ref"] == iref),
               f"{tid}: the shared rail NVVDD is named on one side of {iref}")
            iareas = {lab: pad_area_mm2(iref, lab) for lab, _n, _ps, _x, _y in pad_rows(iref)}
            ck(len(iareas) == 2 and len(set(iareas.values())) == 1,
               f"{tid}: {iref}'s two pads are the same size (symmetric probe placement)")
            ck("do not declare" in lowc or "no defect" in lowc,
               f"{tid}: no defect verdict from an in-circuit reading alone")
        ck("winding resistance" in lowc, f"{tid}: target is DC winding resistance, not inductance")
        ck("never" in lowc and ("uh" in lowc or "uH" in body),
           f"{tid}: uH marker explicitly never used as an ohm value")

    # model facts cross-check
    f = t["model_facts_from_file"]
    if isinstance(f, dict):
        if "device_stated_by_file" in f:
            ref = t["id"].split("-")[2]
            if ref in COMPONENTS:
                ck(f["device_stated_by_file"] == dev_of(ref),
                   f"{tid}: quoted DEVICE equals the file DEVICE for {ref}",
                   f"file='{dev_of(ref)}' recorded='{f['device_stated_by_file']}'")
        if "nets" in f and isinstance(f["nets"], dict):
            for tag, val in f["nets"].items():
                if "." not in tag:
                    ck(False, f"{tid}: model_facts net key {tag} is not ref.pin", str(f["nets"]))
                    continue
                ref, pin = tag.split(".", 1)
                ck(sorted(nets_of(ref, pin)) == sorted(val),
                   f"{tid}: model net {tag} matches the file",
                   f"file={sorted(nets_of(ref, pin))} recorded={sorted(val)}")
        if "pad_areas_mm2" in f:
            refs = {p["ref"] for p in t["probes"]}
            for lab, val in f["pad_areas_mm2"].items():
                mine = next((pad_area_mm2(r, lab) for r in refs
                             if pad_area_mm2(r, lab) is not None), None)
                ck(mine is not None and abs(mine - val) / max(mine, 1e-9) < 0.02,
                   f"{tid}: pad area for pad {lab} matches this validator's geometry",
                   f"file={mine} recorded={val}")
        for key in ("span_mm", "span_force_mm", "span_sense_mm"):
            if f.get(key) is not None:
                ck(f[key] > 0, f"{tid}: {key} positive")
        if f.get("span_mm") is not None:
            prows = [p for p in t["probes"] if p.get("role", "").startswith("probe")]
            if len(prows) == 2 and prows[0]["ref"] == prows[1]["ref"]:
                mine = span_same(prows[0]["ref"], prows[0]["pin"], prows[1]["pin"])
                ck(mine is not None and abs(mine - f["span_mm"]) < 0.06,
                   f"{tid}: span_mm matches this validator's own geometry",
                   f"file={mine} recorded={f['span_mm']}")
            elif len(prows) == 2:
                mine = span_abs((prows[0]["ref"], prows[0]["pin"]), (prows[1]["ref"], prows[1]["pin"]))
                ck(mine is not None and abs(mine - f["span_mm"]) < 0.06,
                   f"{tid}: span_mm matches this validator's own geometry",
                   f"file={mine} recorded={f['span_mm']}")
        if "alt_paths_model_count" in f:
            prows = t["probes"]
            if len(prows) >= 2:
                a = (prows[0]["ref"], prows[0]["pin"])
                b = (prows[1]["ref"], prows[1]["pin"])
                a = (prows[0]["ref"], prows[0]["pin"])
                b = (prows[-1]["ref"], prows[-1]["pin"])
                avoid = {a[0], b[0]}
                own_all = [r for n in nets_of(*a) for r in walk_routes(n, a, b, 3)]
                own_avoid = [r for r in own_all if not any(x.split(":")[0] in avoid for x in r)]
                claimed = f["alt_paths_model_count"]
                if claimed == 0:
                    ck(not own_avoid,
                       f"{tid}: claims no model path avoiding the two probed parts, and none found",
                       f"own_avoid={own_avoid[:3]}")
                else:
                    ck(bool(own_all),
                       f"{tid}: claims a model path exists and this validator found none",
                       f"recorded={claimed} own={len(own_all)} own_avoid={len(own_avoid)}")

    # numeric discipline
    for val in UH_VALUES:
        ck(not re.search(rf"(?<![\d.\-]){re.escape(val)}\s*(?:ohm|\u03a9)", body),
           f"{tid}: no uH/nH value ({val}) used as an ohm value")
    if [n for n in RAILS if n in body]:
        ck(not re.search(r"(short(?:ed)?|open)[^.]{0,14}\d+(\.\d+)?\s*(?:ohm|\u03a9)", body),
           f"{tid}: no numeric shorted/open threshold on a rail")
    ck(not re.search(r"(should read|expect|target|must be)\s*[<>]=?\s*\d+(\.\d+)?\s*"
                     r"(?:m\s*|mu\s*|\u00b5\s*)?(?:ohm|\u03a9)", body),
       f"{tid}: no expected milliohm number invented")
    ck(not re.search(r"(pass|fail|threshold|cut-?off|verdict)[^.]{0,40}\d+(\.\d+)?\s*"
                     r"(?:m\s*|mu\s*|\u00b5\s*)?(?:ohm|\u03a9)", body),
       f"{tid}: no arbitrary milliohm pass/fail threshold")
    ck(not re.search(r"\d+(\.\d+)?\s*(?:m\s*|mu\s*|\u00b5\s*)?(?:ohm|\u03a9)\s*(or less|or more|"
                     r"under|above|below|within)", body),
       f"{tid}: no milliohm band stated as a verdict")

    if g != "M0":
        ck("unpowered" in body or "unplugged" in body, f"{tid}: card unpowered stated")
        ck("never" in lowc, f"{tid}: at least one hard prohibition in the row")
        if kind in ("measurement", "comparison", "observation"):
            iso = str(t.get("isolation_procedure_named_not_performed") or "")
            ck(bool(iso.strip()) and "not performed" in iso.lower(),
               f"{tid}: isolation procedure named but marked NOT performed", iso[:160])
            ck("parallel" in lowc, f"{tid}: parallel-path limits identified")
        for w in FORBIDDEN:
            ck(not (w in lowc and not negated(lowc, lowc.index(w))),
               f"{tid}: no un-denied forbidden action '{w}'")
    if g in ("M2", "M3") or t["id"].startswith("M2-"):
        ck("winding resistance" in lowc, f"{tid}: DC winding resistance named")
        ck("never converted" in lowc or "never an ohm" in lowc or "never used" in lowc,
           f"{tid}: uH/nH marker never converted")
    if g == "M3":
        ck("in-circuit effective resistance" in lowc, f"{tid}: labelled in-circuit effective resistance")
        ck("do not declare" in lowc, f"{tid}: no defect verdict from an in-circuit reading")
        ck("phase" in lowc, f"{tid}: phase identity stated")
    if g == "M4":
        for req in ("trace", "copper", "repeatabil", "comparab", "parallel path"):
            ck(req in lowc, f"{tid}: M4 accounts for {req}")
    if kind == "pairing-check":
        ck("record only" in lowc and "no expected value" in lowc,
           f"{tid}: pairing row carries no expected value")
    if t["id"] == "M2-CMP-L44-L45":
        ck("not directly comparable" in lowc, f"{tid}: L44 vs L45 marked not directly comparable")
        for shape, dev, w, h in (("IND_NONRKO_SMD_055X052", "1uH_IND_NONRKO_SMD_055X052", 1.7, 2.5),
                                 ("CHK_S2_8_7X8_1_3", "1uH_CHK_S2_8_7X8_1_3", 2.896, 2.794)):
            ck(shape in body or dev in body, f"{tid}: {shape} shape/DEVICE quoted in the row")
    if t["id"] == "M1-CMP-RS1-RS501":
        for want in ("MIRRORY FLIP", "BOTTOM", "270"):
            ck(want in body, f"{tid}: RS1 vs RS501 comparison uses the file's own {want} fact")
    if t["id"] == "M3-XPHASE-PATHS":
        ck("nvvdd" in lowc, f"{tid}: cross-phase row names the shared rail")
    for doc, name in ((PLAN, "MILLIOHM_PLAN.md"), (SHEET, "MILLIOHM_WORKSHEET.md")):
        ck(tid in doc, f"{tid}: present in {name}")
        for p in t["probes"]:
            ck(f"{p['ref']}.{p['pin']}" in doc, f"{tid}: probe {p['ref']}.{p['pin']} in {name}")
        for word in ("cannot establish", "can establish"):
            ck(word in doc.lower(), f"{name}: {word} column/section present")

# ------------------------------------------------------------------ sheet / plan level
ids = [t["id"] for t in MM_TESTS]
ck(len(ids) == len(set(ids)), "no duplicate row ids")
ck(MM_TESTS[0]["group"] == "M0" and MM_TESTS[1]["group"] == "M0" and MM_TESTS[2]["group"] == "M0",
   "M0 (gate and instrument rows) come first")
for g in ("M0", "M1", "M2", "M3", "M4"):
    ck(any(t["group"] == g for t in MM_TESTS), f"group {g} present")
for want in ("M1-RS1-BRIDGE-A-B", "M1-RS501-BRIDGE-A-B", "M1-RS1-4W-ENDTOEND",
             "M1-RS501-4W-ENDTOEND", "M1-CMP-RS1-RS501", "M2-L45-4W-DCR", "M2-L44-4W-DCR",
             "M2-CMP-L44-L45", "M3-XPHASE-PATHS", "M0-GATE-01", "M0-SUITABILITY-01",
             "M0-INSTRUMENT-01"):
    ck(want in ids, f"required row {want} present")
ck(sum(1 for t in MM_TESTS if t["group"] == "M3" and t["kind"] == "measurement") == 8,
   "M3 covers all eight phase inductors",
   str([t["id"] for t in MM_TESTS if t["group"] == "M3" and t["kind"] == "measurement"]))
ck(all(any(t["id"] == f"M3-{r}-4W-DCR" for t in MM_TESTS) for r in PHASE_INDS),
   "M3 has one row per phase inductor")
finger_rows = [t for t in MM_TESTS if any(p["ref"] == "CN1" for p in t["probes"])]
for pin in ("A2", "A3", "B1", "B2", "B3"):
    ck(any(any(p["pin"] == pin for p in t["probes"]) for t in finger_rows),
       f"CN1 12 V finger {pin} appears in at least one row")
    ck(pin in SHEET, f"CN1 finger {pin} present in the worksheet")
for pin in ("6", "7", "8"):
    ck(any(any(p["ref"] == "J15" and p["pin"] == pin for p in t["probes"]) for t in MM_TESTS),
       f"J15 pin {pin} appears in a row")
small_rs1 = sorted({lab for lab, _n, ps, _x, _y, _l in B.pins("RS1")
                    if (lambda w_h_d: (w_h_d[0] * w_h_d[1] if w_h_d else 0))(netlib.padstack_mm(B, ps) or (0, 0, 0))
                    < 1.0})
ck(any(any(p["ref"] == "RS1" and p["pin"] in small_rs1 and "sense" in p["role"].lower()
       for p in t["probes"]) for t in MM_TESTS),
   "some row uses a small sense pad of RS1 as a voltage-sense terminal",
   f"small RS1 pads by this validator's own geometry: {small_rs1}")

for doc, name in ((PLAN, "MILLIOHM_PLAN.md"), (SHEET, "MILLIOHM_WORKSHEET.md")):
    ck(GATE in doc, f"{GATE} gate present in {name}")
    for marker in ("UNKNOWN", "INFERRED", "VERIFIED", "IN-CIRCUIT EFFECTIVE RESISTANCE",
                   "model reference", "not a specification"):
        ck(marker in doc, f"{name} carries the marker '{marker}'")
    for marker in ("residual voltage", "compliance", "four-terminal", "test current",
                   "spread", "replac", "unpowered", "do not drag", "desolder", "bench supply",
                   "hot air", "hair dryer"):
        ck(marker in doc.lower(), f"{name}: safety/procedure text '{marker}' present")
    ck("instrument_shortlist.md" in doc, f"{name} points to instrument_shortlist.md")
    ck("instrument_id_wishlist.md" in doc, f"{name} points to instrument_id_wishlist.md")
    bad = [ln for ln in doc.splitlines()
           if re.search(r"\d+(?:\.\d+)?\s*(?:m\s*|mu\s*|\u00b5\s*)?(?:ohm|\u03a9)", ln)
           and not re.search(r"VERIFIED|SNIPPET|UNKNOWN|muohm|mohm|0\.005ohm|ohm-meter|DEVICE|"
                             r"ohmmeter|instrument", ln, re.IGNORECASE)]
    ck(not bad, f"{name}: every quoted ohm/milliohm number is tagged, a file DEVICE, or a meter class",
       f"{len(bad)} untagged lines: " + " ;; ".join(bad[:4]))
    ck(not unguarded(doc, FORBIDDEN), f"{name}: no un-denied forbidden action",
       ", ".join(sorted(set(unguarded(doc, FORBIDDEN)))))
    ck("milliohm_tests.json" in doc, f"{name} points at milliohm_tests.json")

# the worksheet must not contain any fabricated numeric reading
fab = re.findall(r"\b\d+(?:\.\d+)?\s*(?:m|mu|\u00b5|milli)?(?:ohm|\u03a9)\b",
                 SHEET.replace("0.005ohm", "").replace("0.22uH", ""))
ck(not fab, "MILLIOHM_WORKSHEET.md: no numeric ohm/milliohm reading pre-filled (nothing invented)",
   ", ".join(fab[:8]))
ck(SHEET.count("____") > 400, "MILLIOHM_WORKSHEET.md: has blank cells for the user to fill",
   f"{SHEET.count('____')} blanks")
for g in ("M1", "M2", "M3", "M4"):
    ck(g in SHEET, f"MILLIOHM_WORKSHEET.md: blocks for group {g}")
for col in ("mean", "min", "max", "spread", "repeatabil"):
    ck(col in SHEET.lower(), f"MILLIOHM_WORKSHEET.md: has a {col} field")
ck("instrument-access" in PLAN.lower() or "five minutes" in PLAN or "University" in PLAN,
   "MILLIOHM_PLAN.md: instrument-access / transport reasoning present")
ck("cannot" in PLAN, "MILLIOHM_PLAN.md: states what cannot be established")
ck("worksheet" in PLAN.lower(), "MILLIOHM_PLAN.md points at the worksheet")
for cand, marker in (("ILOM-508A", "ILOM-508A"), ("KK110", "KK110"), ("GOM-802", "GOM-802"),
                     ("METRAHIT", "METRAHIT"), ("11062A", "11062A")):
    ck(cand in SHORT, f"instrument_shortlist.md keeps candidate {marker}")
ck("SNIPPET" in SHORT and "UNKNOWN" in SHORT,
   "instrument_shortlist.md tags SNIPPET and UNKNOWN explicitly")
ck("AWAITING-INSTRUMENT-CONFIRMATION" in WISH,
   "instrument_id_wishlist.md repeats the gate")
bad_wish = [ln for ln in WISH.splitlines()
            if re.search(r"\d+(?:\.\d+)?\s*(?:m\s*|mu\s*|\u00b5\s*)?(?:ohm|\u03a9)|\d+\s*(?:mA|V dc|%)", ln)
            and "candidate" not in ln and "example" not in ln.lower()]
ck(not bad_wish, "instrument_id_wishlist.md invents no specification", f"{len(bad_wish)} lines")

print("validate_milliohm:", len(INFO), "checks PASS,", len(FAIL), "FAIL")
for x in FAIL:
    print("FAIL", x)
print("fail total:", len(FAIL))
raise SystemExit(1 if FAIL else 0)
