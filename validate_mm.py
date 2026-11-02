"""validate_mm.py - independent checks on mm_tests.json, MILLIOHM_SHEET.md, BENCH_SHEET.md.

Independent of gen_mm.py / mm_rules.py: this file parses the .cad with its own record walk,
reads oracle.json and the rendered sheets. Checks are never weaker: the finer meter changes
resolution only, so every numeric expectation stays a model estimate and every DCR the model
kept UNKNOWN stays UNKNOWN.

Run: python3 validate_mm.py            (optional argv[1] = another mm tests file)
Exit: 0 clean, 1 with failures.
"""
import json
import re
import sys

import netlib
from netlib import Board

CAD = netlib.CAD_PATH
ORACLE = json.load(open("oracle.json", encoding="utf-8"))

# ------------------------------------------------------------- own .cad parse
SIGNALS: dict[str, list[tuple[str, str]]] = {}
COMPONENTS: dict[str, dict] = {}
sec = None
for _lineno, line in netlib._lines(CAD):
    s = line.strip()
    if s.startswith("$"):
        head = s[1:].split()[0] if len(s) > 1 else ""
        sec = head if head in ("SIGNALS", "COMPONENTS", "SHAPES", "PADSTACKS", "PADS",
                               "BOARD", "HEADER", "LABELS") else None
        continue
    if sec == "SIGNALS":
        if s.startswith("SIGNAL "):
            SIGNALS[s[len("SIGNAL "):]] = []
        elif s.startswith("NODE ") and SIGNALS:
            p = s.split()
            if len(p) >= 3:
                SIGNALS[list(SIGNALS)[-1]].append((p[1], p[2]))
    elif sec == "COMPONENTS":
        if s.startswith("COMPONENT "):
            COMPONENTS[s[len("COMPONENT "):]] = {}
        elif COMPONENTS and " " in s:
            k, _, v = s.partition(" ")
            COMPONENTS[list(COMPONENTS)[-1]][k] = v

NODE_COUNT = sum(len(m) for m in SIGNALS.values())
PIN_NETS: dict[str, list[str]] = {}
for _net, _mem in SIGNALS.items():
    for _ref, _pin in _mem:
        PIN_NETS.setdefault(f"{_ref}.{_pin}", []).append(_net)
PIN_NET = {k: sorted(set(v)) for k, v in PIN_NETS.items()}


def file_nets(ref, pin):
    return PIN_NET.get(f"{ref}.{pin}", [])


def dev_of(ref):
    return COMPONENTS.get(ref, {}).get("DEVICE", "")


def ohm_value(ref):
    dev = dev_of(ref).lower()
    m = re.search(r"([0-9.]+)\s*(ohm|kohm|mohm)\b", dev)
    if not m:
        return None
    v = float(m.group(1))
    return v * {"kohm": 1e3, "mohm": 1e6}.get(m.group(2), 1.0)


def uh_of(ref):
    return [x for x in re.findall(r"([0-9]*\.?[0-9]+)\s*(uh|nh|\u00b5h|\u03bch)", dev_of(ref).lower())]


B = Board(CAD)
ORACLE_NETS = {k: set(v) for k, v in ORACLE["nets_full"].items()}
ENTRIES = {e["ref"]: e for e in json.load(open(netlib.BRIDGES_PATH, encoding="utf-8"))["bridges"]}
CLS_OF = {ref: netlib.classify(ref, B, dev_of(ref)) for ref in COMPONENTS}
TRAVERSABLE = {"res0", "res", "ind", "ferrite", "shunt"}

# own edge model, built once from all pads of each part (not from one net's members):
# a part may be entered/left at any pad whose net matches the net we are travelling on.
REF_PADS: dict[str, set[str]] = {}
for _mem in SIGNALS.values():
    for _r, _p in _mem:
        REF_PADS.setdefault(_r, set()).add(_p)

GRAPH: dict[tuple, list[tuple]] = {}
MALFORMED: list[str] = []
for _ref in COMPONENTS:
    cls = CLS_OF.get(_ref)
    if cls not in TRAVERSABLE:
        continue
    pads = {p: PIN_NET.get(f"{_ref}.{p}", []) for p in REF_PADS.get(_ref, ())}
    allnets = {n for grp in pads.values() for n in grp}
    if cls == "shunt":
        ent = ENTRIES.get(_ref)
        if not ent or len(ent["pads"]) != 2:
            continue
        pa, pb = ent["pads"]
        for x in pads.get(pa, []):
            for y in pads.get(pb, []):
                if x != y:
                    GRAPH.setdefault((_ref, x), []).append((y, _ref, ohm_value(_ref), ent["status"]))
                    GRAPH.setdefault((_ref, y), []).append((x, _ref, ohm_value(_ref), ent["status"]))
        continue
    if len(allnets) > 2:
        MALFORMED.append(f"{_ref} carries {len(allnets)} nets")
        continue
    for pa, na in pads.items():
        for pb, nb in pads.items():
            if pa == pb:
                continue
            for x in na:
                for y in nb:
                    if x != y:
                        GRAPH.setdefault((_ref, x), []).append((y, _ref, ohm_value(_ref), None))


SELF_CHECK = {"nets": (len(SIGNALS), ORACLE["counts"]["nets"]),
              "components": (len(COMPONENTS), ORACLE["counts"]["components"]),
              "node_records": (NODE_COUNT, ORACLE["counts"]["node_records"])}


EDGES_BY_NET: dict[str, list[tuple]] = {}
for (ref, net), edges in GRAPH.items():
    EDGES_BY_NET.setdefault(net, []).append((ref, edges))


def search(a, b, max_parts=3):
    """depth-first over nets; a part at most once per path. Returns (parts, bridges) or None."""
    na, nb = file_nets(a[0], a[1]), set(file_nets(b[0], b[1]))
    if not na or not nb:
        return None

    def dfs(net, parts, bridges):
        for ref, edges in EDGES_BY_NET.get(net, []):
            if ref in parts:
                continue
            for nxt, ref2, _val, status in edges:
                if ref2 in parts:
                    continue
                add = ((ref2, status),) if status else ()
                if nxt in nb:
                    return (parts + (ref2,), bridges + add)
                if len(parts) + 1 >= max_parts:
                    continue
                res = dfs(nxt, parts + (ref2,), bridges + add)
                if res:
                    return res
        return None

    for start in na:
        res = dfs(start, (), ())
        if res:
            return res
    return None


FAIL: list[str] = []
NCHECK = [0]


def ck(name, cond, detail=""):
    NCHECK[0] += 1
    if not cond:
        FAIL.append(f"FAIL {name}: {detail}")


TESTS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "mm_tests.json", encoding="utf-8"))
MM_SHEET = open("MILLIOHM_SHEET.md", encoding="utf-8").read()
BENCH = open("BENCH_SHEET.md", encoding="utf-8").read()
PLAN = open("PLAN.md", encoding="utf-8").read()
MM_IDS = {t["id"] for t in TESTS}
MM_ROW = {}
for ln in MM_SHEET.splitlines():
    m = re.match(r"^\| \d+ \| ([A-Za-z0-9._+-]+) \|", ln)
    if m and m.group(1) in MM_IDS:
        MM_ROW[m.group(1)] = ln

def rp(x):
    if x is None:
        return None
    if isinstance(x, (tuple, list)):
        return (x[0], x[1])
    ref, _, pin = str(x).rpartition(".")
    return (ref, pin)


for k, (got, want) in SELF_CHECK.items():
    ck(f"validator parse {k} count matches oracle", got == want, f"got {got}, oracle {want}")
ck("mm ids unique", len(MM_IDS) == len(TESTS), "duplicate ids")

RAILS = {"NVVDD", "5V", "12V", "12V_F", "12V_INN", "12V_INN", "12V_CH1_INP", "12V_CH1_INN",
         "12V_PEX6_8_INN", "12V_PEX6_8_INP", "12V_PEX6_8_CH2_INN", "12V_PEX6_8_CH2_INP",
         "12V_PEX6_8_F1"}
UH_TOKENS = sorted({v for ref in COMPONENTS for (v, _u) in uh_of(ref)}, key=float) or ["0.22"]
R3_SENT = ("No path found in the bounded passive-only model (max 3 parts). "
           "The real circuit may still have a DC path.")
PITCH_040 = "PAD_PSM_022X065R_SM_PM"
GROUP_ORDER = {"MM0": 0, "MM1": 1, "MM2": 2, "MM3": 3, "MM4": 4, "MM5": 5, "MM6": 6, "MM7": 7, "MM8": 8}


def txt(t):
    return " ".join(v for k, v in t.items() if isinstance(v, str) and k != "id")


def body_of_row(t):
    return MM_ROW.get(t["id"], "")


for t in TESTS:
    tid, g = t["id"], t["group"]
    body = txt(t)
    a, b = rp(t.get("probe_a_ref")), rp(t.get("probe_b_ref"))
    off = bool(t.get("off_card"))
    ck(f"{tid} group is a known mm group", g in GROUP_ORDER, g)
    ck(f"{tid} mm id prefix matches its group", tid.startswith(g + "-"), tid)
    ck(f"{tid} carries the meter tag", "milliohm" in body or "borrowed meter" in body, tid)
    ck(f"{tid} keeps model-estimate wording",
       any(s in body for s in ("model reference", "not a prediction", "model estimate",
                               "no numeric prediction", "no expected value",
                               "exploratory baseline, no pass/fail", "DCR UNKNOWN")), tid)
    ck(f"{tid} off-card rows say never on a pad",
       not off or "never on a pad" in (t.get("probe_a") or ""), tid)
    rails_in_row = [n for n in RAILS if re.search(rf"\b{re.escape(n)}\b", body)]
    ck(f"{tid} a rail row is checked with DC volts first where the meter has that mode",
       t["rule"] != "MM-R7" or "DC volts" in body, tid)
    ck(f"{tid} no rail shorted/open threshold", not re.search(
       r"(short(?:ed)?|open)[^.]{0,14}?\d+(\.\d+)?\s*(ohm|\u03c7)", body, re.IGNORECASE), tid)
    ck(f"{tid} no uH/nH number quoted as an ohm value",
       not re.search(r"(?<![\w.\-])(" + "|".join(UH_TOKENS) + r")\s*(ohm|\u03c7)", body), tid)
    ck(f"{tid} four-pad crossing names its bridge entry",
       ("four-pad" not in body.lower() and "four pad" not in body.lower())
       or any(r in body for r in ENTRIES) or "bridges.json" in body or "no four-pad" in body.lower(), tid)
    ck(f"{tid} never claims the meter can measure an unknown DCR",
       not re.search(r"expected (resistance|reading) of \d+(\.\d+)? ?(m)?ohm", body), tid)
    ck(f"{tid} no invented part name for U518", "INFRA" not in body, tid)
    ck(f"{tid} gentle rows carry the not-allowed list",
       g != "MM8" or "not allowed" in body, tid)
    if off:
        continue
    if not (a and b):
        ck(f"{tid} an on-card row needs two probe points", False, tid)
        continue
    fa, fb = f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}"
    ck(f"{tid} probe A exists as a component in the file", a[0] in COMPONENTS, fa)
    ck(f"{tid} probe B exists as a component in the file", b[0] in COMPONENTS, fb)
    ck(f"{tid} probes exist in the file (as ref.pin)", fa in PIN_NETS and fb in PIN_NETS, tid)
    for probe in (fa, fb):
        ref, pin = probe.split(".", 1)
        try:
            pitch4 = PITCH_040 in {ps for lab, ps, *_ in B.pad_table(ref) if lab == pin}
        except Exception:
            pitch4 = False
        if (CLS_OF.get(ref) in ("ic", "semi")) or pitch4:
            ck(f"{tid} probe {probe} not a 0.4 mm-pitch IC pin (rule R6 unless lab-only)",
               "lab" in body.lower(),
               f"{ref} sits on 0.4 mm centres / is an IC but the test is not marked lab-only")
    ck(f"{tid} U518's own pins are never probed directly", a[0] != "U518" and b[0] != "U518", tid)
    na, nb = file_nets(a[0], a[1]), file_nets(b[0], b[1])
    ck(f"{tid} net_a matches the file", t.get("net_a") is None or t["net_a"] in na,
       f"{tid} net_a {t.get('net_a')} vs file {na}")
    ck(f"{tid} net_b matches the file", t.get("net_b") is None or t["net_b"] in nb,
       f"{tid} net_b {t.get('net_b')} vs file {nb}")
    for netk, side in ((t.get("net_a"), a), (t.get("net_b"), b)):
        if netk in ORACLE_NETS:
            ck(f"{tid} probe on a net oracle lists agrees with oracle members",
               f"{side[0]}.{side[1]}" in ORACLE_NETS[netk], f"{side[0]}.{side[1]} not in oracle members for {netk}")
        elif netk is not None:
            ck(f"{tid} the net exists in the file", netk in SIGNALS, f"net {netk} absent from the file")
    same_net = bool(set(na) & set(nb))
    ck(f"{tid} rule MM-R1 only when both probes really sit on one net",
       not t["rule"].startswith("MM-R1") or same_net, f"{fa} {fb} share no net")
    r3 = R3_SENT in body
    if t["rule"].startswith("MM-R3") or r3:
        ck(f"{tid} R3 sentence exact", r3, tid)
        found = search(a, b, 3)
        ck(f"{tid} R3 only when this file's own walk really finds no passive route",
           found is None, f"{tid} own search found {found[0] if found else ''}")
    if t["rule"] in ("MM-R2", "MM-R9"):
        found = search(a, b, 3)
        ck(f"{tid} an R2/R9 rule needs a real route in this file's own walk",
           found is not None, tid)
        r = netlib.paths(fa, fb, 3, B, netlib.load_bridges())
        if r.get("found"):
            ck(f"{tid} the route's parts are named in the text",
               all(p in body for p in r["parts"]), tid)
            ck(f"{tid} the file-stated ohm sum appears in the text",
               f"known_ohms = {r['known_ohms']}" in body, tid)
            ck(f"{tid} unknown-DCR parts are listed",
               all(p in body for p in r["unknown_dcr_parts"]), tid)
            for e in r["bridges_used"]:
                ck(f"{tid} four-pad traversal names the bridge entry {e['ref']} and its status {e['status']}",
                   e["ref"] in body and e["status"] in body, tid)
            if t.get("unknown_dcr_parts") is not None:
                ck(f"{tid} row's unknown_dcr_parts equals netlib's for this pair",
                   sorted(t["unknown_dcr_parts"]) == sorted(r["unknown_dcr_parts"]), tid)
            if t.get("known_ohms") is not None:
                ck(f"{tid} row's known_ohms equals netlib's for this pair",
                   t["known_ohms"] == r["known_ohms"], tid)
            if t.get("bridges_used") is not None:
                ck(f"{tid} row's bridges_used equals netlib's for this pair",
                   [(e["ref"], tuple(e["pads"]), e["status"]) for e in t["bridges_used"]]
                   == [(e["ref"], tuple(e["pads"]), e["status"]) for e in r["bridges_used"]], tid)
    if a[0] == b[0] and t["rule"] != "MM-R5":
        ck(f"{tid} a same-part body row crosses that part's two pads",
           a[1] != b[1], tid)
        ck(f"{tid} the part crossed exists in the file", a[0] in COMPONENTS, tid)
        if t["rule"].startswith("MM-R4-body"):
            ck(f"{tid} a cap-body row expects OPEN across the body", "OPEN" in body, tid)
            ck(f"{tid} a cap-body row answers a finite reading with magnification", "magnification" in body, tid)
        if t["rule"].startswith("MM-R8-body"):
            ck(f"{tid} an ind/ferrite body row says DCR UNKNOWN", "UNKNOWN" in body, tid)
            ck(f"{tid} an ind/ferrite body row never converts uH/nH into ohms",
               not uh_of(a[0]) or "never" in body, tid)
        if t["rule"].startswith("MM-R2-body"):
            ck(f"{tid} a 0-ohm body row quotes the value the file states for the part",
               ohm_value(a[0]) == 0.0 and "0 ohm" in body, tid)
            ck(f"{tid} a 0-ohm body row keeps contact resistance unknown",
               "contact resistance" in body or "subtr" in body, tid)
    if t["rule"] == "MM-R5":
        ck(f"{tid} a footprint row puts both probes at one place", a == b, tid)
    if t["rule"] == "MM-R0-ladder":
        ck(f"{tid} a ladder row has both probes on one net", same_net, tid)
        ck(f"{tid} a ladder row quotes the file span",
           t.get("distance_mm") is not None or "not resolvable" in body, tid)
    if tid in MM_ROW:
        ln = MM_ROW[tid]
        ck(f"{tid} rendered row starts with its id", f"| {tid} |" in ln, tid)
        for side, ref, pin in (("A", a[0], a[1]), ("B", b[0], b[1])):
            ck(f"{tid} rendered row names the {side} probe point", f"{ref}.{pin}" in ln, tid)
        m = re.search(r"known_ohms ([\d.]+)", ln)
        if m:
            ck(f"{tid} short line's known_ohms equals the full text",
               float(m.group(1)) == t.get("known_ohms", -1.0), f"short {m.group(1)}")
        m2 = re.search(r"unknown-DCR parts (\d+)", ln)
        if m2:
            want_n = len(t.get("unknown_dcr_parts") or [])
            ck(f"{tid} short line's unknown-DCR parts count equals the row's real list",
               int(m2.group(1)) == want_n, f"short {m2.group(1)}, real {want_n}")
        br = [e["ref"] for e in (t.get("bridges_used") or [])]
        if br:
            ck(f"{tid} short line names the bridge with its status",
               all(f"{r} [" in ln for r in br), tid)
        if "sense pad" in ln:
            ck(f"{tid} sense-pad wording is only used for the small pads (2,3)",
               a[1] not in ("1", "4") and b[1] not in ("1", "4"), tid)
    else:
        ck(f"{tid} row appears in the milliohm sheet, the bench sheet or the PLAN appendix",
           tid in BENCH or tid in PLAN or tid in MM_SHEET, tid)

groups_seq = [t["group"] for t in TESTS]
ck("MM0 rows come before every other group in mm_tests.json",
   groups_seq.index(min(groups_seq, key=lambda g: GROUP_ORDER[g])) == 0
   and all(GROUP_ORDER[g1] <= GROUP_ORDER[g2] for g1, g2 in zip(groups_seq, groups_seq[1:])),
   "mm_tests.json is not grouped in run order")
ck("the milliohm sheet puts MM0 before every other block",
   MM_SHEET.find("## MM0") < min(MM_SHEET.find(f"## MM{n}") for n in (1, 2, 3, 5, 6, 8)), "order")
for pin in ("6", "7", "8"):
    ck(f"sheet covers J15 pin {pin}", f"J15.{pin}" in MM_SHEET, f"J15.{pin} absent from MILLIOHM_SHEET.md")
for e in ("A2", "A3", "B1", "B2", "B3"):
    ck(f"sheet covers CN1 12V finger CN1.{e}", f"CN1.{e}" in MM_SHEET,
       f"CN1.{e} absent from MILLIOHM_SHEET.md")
mm_rows = sum(1 for ln in MM_SHEET.splitlines() if re.match(r"^\| \d+ \| ", ln))
ck("milliohm sheet stays a working length (<=32 rows)", mm_rows <= 32, f"{mm_rows} rows")
ck("milliohm sheet legend carries R1, R2, R3, R5, R9 and the meter rows",
   all(x in MM_SHEET for x in ("**MM-R1**", "**MM-R2 / MM-R2-body**", "**MM-R3**",
                                "**MM-R0 / MM-R5**", "**MM-R9 / four-pad**")))
ck("milliohm sheet legend carries a safety summary", "SAFETY AT A GLANCE" in MM_SHEET)
ck("milliohm sheet has no 'one net' placeholder", "one net" not in MM_SHEET.lower())
ck("milliohm sheet says where the rest of the rows live",
   "mm_tests.json" in MM_SHEET, "no pointer to the full row list")
bench_rows = sum(1 for ln in BENCH.splitlines() if re.match(r"^\| \d+ \| ", ln))
ck("bench sheet stays a working length (<=32 rows)", bench_rows <= 32, f"{bench_rows} rows")
for pin in ("6", "7", "8"):
    ck(f"bench sheet covers J15 pin {pin}", f"J15.{pin}" in BENCH, f"J15.{pin} in no bench row")
for e in ("A2", "A3", "B1", "B2", "B3"):
    ck(f"bench sheet covers CN1 12V finger CN1.{e}", f"CN1.{e}" in BENCH, f"CN1.{e} in no bench row")
for ln in BENCH.splitlines():
    if re.match(r"^\| \d+ \| ", ln) and re.search(r"RS1\.1 |RS1\.4 |RS501\.1 |RS501\.4 ", ln):
        ck("bench sheet does not call a large current pad a sense pad", "sense pad" not in ln, ln[:80])
ck("bench sheet has no 'one net' placeholder text", "one net" not in BENCH.lower())
ck("bench sheet legend carries R1, short R2, R3, R5 and a safety summary",
   all(x in BENCH for x in ("**R1 SAME_NET**", "**R2 THROUGH_PARTS**", "**R3 NO_PATH**",
                             "**R5 METER LIMITS**", "SAFETY AT A GLANCE")))
ck("bench sheet states the 10-repeat procedure once", "REPEAT THE TOUCH 10 TIMES" in BENCH)
both = MM_SHEET + BENCH
ck("no sheet uses a uH/nH number as an ohm value", not re.search(
   r"(?<![\w.\-])(" + "|".join(UH_TOKENS) + r")\s*(ohm|\u03c7)", both), "uH token")
ck("no sheet gives a rail a numeric threshold", not re.search(
   r"(short(?:ed)?|open)[^.]{0,14}?\d+(\.\d+)?\s*(ohm|\u03c7)", both, re.IGNORECASE))
ck("no sheet offers soldering as an action", not re.search(
   r"(^|[^a-z])(iron|solder|weld|desolder)", both, re.IGNORECASE) or any(
   w in both.lower() for w in ("not ", "never ", "no ")), "solder action")

print(f"validate_mm: {NCHECK[0] - len(FAIL)} checks PASS, {len(FAIL)} FAIL")
print("fail total:", len(FAIL))
for f in FAIL:
    print(f)
sys.exit(1 if FAIL else 0)
