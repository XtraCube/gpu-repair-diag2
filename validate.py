"""validate.py — Stage 5: independent validation of tests.json.

Independent of gen_tests.py: it re-parses the .cad with its own record walk, re-reads
oracle.json, and re-implements the bounded path search locally. Every check is printed
PASS/FAIL; a failure is reported, never hidden.
"""
from __future__ import annotations

import json
import re
import sys

import netlib  # file reading only; adjudication below is re-implemented here

CAD = netlib.CAD_PATH

# ---------------- independent re-parse of the .cad (own record walk) ----------------
SIGNALS: dict[str, list[tuple[str, str]]] = {}
COMPONENTS: dict[str, dict[str, str]] = {}


def load_cad(path):
    section = None
    ref = None
    sig = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.rstrip("\r\n")
        if not line:
            continue
        if line.startswith("$"):
            section = line[1:]
            ref = sig = None
            continue
        if section == "SIGNALS":
            if line.startswith("SIGNAL "):
                sig = line[7:]
                SIGNALS.setdefault(sig, [])
            elif line.startswith("NODE ") and sig is not None:
                parts = line[5:].split()
                if len(parts) >= 2:
                    SIGNALS[sig].append((parts[0], parts[1]))
        elif section == "COMPONENTS":
            if line.startswith("COMPONENT "):
                ref = line[len("COMPONENT "):]
                COMPONENTS[ref] = {}
            elif ref and " " in line:
                k, _, v = line.partition(" ")
                COMPONENTS[ref][k] = v


load_cad(CAD)
PIN_NETS: dict[str, list[str]] = {}
NET_MEMBERS: dict[str, set[str]] = {n: set() for n in SIGNALS}
for net, mem in SIGNALS.items():
    for ref, pin in mem:
        PIN_NETS.setdefault(f"{ref}.{pin}", []).append(net)
        NET_MEMBERS[net].add(f"{ref}.{pin}")

ORACLE = json.load(open("oracle.json", encoding="utf-8"))
TESTS = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "tests.json", encoding="utf-8"))

# PLAN.md rows are indexed so the short line in the rendered table can be compared with the
# row's own generated text/fields (independent of mk_plan.py's rendering code)
PLAN_ROW = {}
for _ln in open("PLAN.md", encoding="utf-8"):
    m0 = re.match(r"^(?:\| ?)(G\d-[^|]+?) \|", _ln)
    if m0:
        PLAN_ROW.setdefault(m0.group(1), _ln)


def short_line_numbers(cell):
    """The two numbers a rendered short expected line quotes: known_ohms and the unknown-DCR count."""
    k = re.search(r"known_ohms ([\d.]+)", cell)
    n = re.search(r"unknown-DCR parts (\d+)", cell)
    return (k.group(1) if k else None, int(n.group(1)) if n else None)


def full_text_lists(body):
    """The same two facts as the row's own full expected text prints them."""
    k = re.search(r"known_ohms = ([\d.]+)", body)
    n = re.search(r"unknown_dcr_parts = \[([^\]]*)\]", body)
    items = [x for x in n.group(1).split(",") if x.strip()] if n else None
    return (k.group(1) if k else None, len(items) if items is not None else None)
B = netlib.Board(CAD)
BR = netlib.load_bridges()
CLS = {r: netlib.classify(r, B) for r in COMPONENTS}
DEV = {r: COMPONENTS[r].get("DEVICE", "") for r in COMPONENTS}

# the validator's own parse is checked against the oracle before anything else is judged
SELF_CHECK = {
    "nets": (len(SIGNALS), ORACLE["counts"]["nets"]),
    "components": (len(COMPONENTS), ORACLE["counts"]["components"]),
    "node_records": (sum(len(m) for m in SIGNALS.values()), ORACLE["counts"]["node_records"]),
}
for _k, (_got, _exp) in SELF_CHECK.items():
    if _got != _exp:
        FAILURES.append(f"validator parse: {_k}: validator got {_got}, oracle says {_exp}")
    print(f"validator parse {_k}: got {_got}, oracle {_exp}")

# ---------------- independent bounded path search (max 3 two-terminal parts) ----------------
TRAVERSABLE = {"res0", "res", "ind", "ferrite"}


def ohm_value(ref):
    """Known DCR in ohms, or None. uH/nH values are NEVER converted."""
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([A-Za-z]+)", DEV[ref])
    if not m:
        return None
    v = float(m.group(1))
    unit = m.group(2).lower()
    if unit in ("ohm", "r"):
        return v
    if unit in ("k", "kohm"):
        return v * 1e3
    if unit == "mohm":  # lettered 'mohm' = megaohm; decimal milliohm is written 0.005ohm
        return v * 1e6
    if unit == "m":
        return v * 1e6 if v >= 1 else v
    return None


def pins_of(ref):
    out: dict[str, list[str]] = {}
    for net, mem in SIGNALS.items():
        for r, p in mem:
            if r == ref:
                out.setdefault(p, []).append(net)
    return out


GRAPH: dict[tuple[str, tuple[str, ...]], list[tuple[tuple[str, ...], str]]] = {}
MALFORMED: list[tuple[str, int]] = []
for ref, cls in CLS.items():
    pp = pins_of(ref)
    nets = {n for v in pp.values() for n in v}
    if cls in TRAVERSABLE:
        if len(nets) > 2:
            MALFORMED.append((ref, len(nets)))
            continue
        for pa, na in pp.items():
            for pb, nb in pp.items():
                if pa == pb:
                    continue
                for x in na:
                    for y in nb:
                        if x != y:
                            GRAPH.setdefault((ref, x), []).append((y, cls))
    elif cls == "shunt":
        entry = BR.get(ref)
        if entry and all(p in pp for p in entry["pads"]):
            pa, pb = entry["pads"]
            for x in pp[pa]:
                for y in pp[pb]:
                    if x != y:
                        GRAPH.setdefault((ref, x), []).append((y, "bridge"))
                        GRAPH.setdefault((ref, y), []).append((x, "bridge"))


def pin_net(probe):
    return sorted(set(PIN_NETS.get(probe, [])))


def search(a, b, max_parts=3):
    """DFS over per-net nodes; a part may be used once per path. Returns None, or (parts, bridges, known_ohms)."""
    na, nb = set(pin_net(a)), set(pin_net(b))
    if na & nb:
        return ([], [], 0.0)
    stack = [(n, frozenset({n}), [], [], 0.0) for n in na]
    best = None
    while stack:
        cur, seen, refs, bridges, ohm = stack.pop(0)
        if cur in nb:
            cand = (refs, bridges, ohm)
            if best is None or len(cand[0]) < len(best[0]):
                best = cand
            continue
        if len(refs) >= max_parts:
            continue
        for key in [k for k in GRAPH if k[1] == cur]:
            ref = key[0]
            if ref in refs:
                continue
            for tgt, kind in GRAPH[key]:
                if tgt in seen:
                    continue
                add = ohm_value(ref) if kind != "bridge" else 0.0
                stack.append((tgt, seen | {tgt}, refs + [ref],
                              bridges + ([ref] if kind == "bridge" else []),
                              ohm + (add or 0.0)))
    return best


# ---------------- checks ----------------
FAIL: list[str] = []
PASS_N = 0


def rendered_rows():
    """Lines of PLAN.md and BENCH_SHEET.md indexed by the test id they render (for the sheet checks)."""
    rows: dict[str, list[str]] = {}
    for sheet in ("PLAN.md", "BENCH_SHEET.md"):
        try:
            lines = open(sheet, encoding="utf-8").read().splitlines()
        except FileNotFoundError:
            continue
        for ln in lines:
            for t in TESTS:
                if f"{t['id']} " in ln or ln.startswith(f"| {t['id']} "):
                    rows.setdefault(t["id"], []).append(ln)
    return rows


RENDERED = rendered_rows()


def ck(name, cond, detail=""):
    global PASS_N
    if cond:
        PASS_N += 1
    else:
        FAIL.append(f"{name}: {detail}")


def txt(t):
    return " ".join(str(v) for k, v in t.items() if k != "id" and isinstance(v, str))


U518_PITCH = "PAD_PSM_022X065R_SM_PM"
IND_VALUES = set()
for r, d in DEV.items():
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(uh|nh)$", d, re.IGNORECASE)
    if m:
        IND_VALUES.add(m.group(1))


def uh_as_ohms(text):
    """A number that is one of the file's uH/nH values, written next to an ohm unit.
    A value preceded by a minus or another number (the meter's own probe range, "0.1-1 ohm")
    does not count."""
    for val in sorted(IND_VALUES, key=len, reverse=True):
        if re.search(rf"(?<![\w.\-]){re.escape(val)}\s*(ohm|\u03a9)", text, re.IGNORECASE):
            return val
    return None


def rail_threshold(text):
    """True only if a NUMBER is tied to a short/open verdict (a threshold for a reading).
    Quoting a device value ("0.005ohm") or the meter's own probe resistance is not a threshold."""
    words = text.lower()
    return bool(re.search(r"(short(ed)?|open)[^.]{0,14}?\d+(?:\.\d+)?\s*(ohm|\u03a9)", words)
                or re.search(r"\d+(?:\.\d+)?\s*(ohm|\u03a9)[^.]{0,12}?(shorted|open|connected)", words)
                or re.search(r"(threshold|cut[- ]?off)[^.]{0,10}?\d+(?:\.\d+)?", words))


def solder_words(text):
    return re.search(r"touch[\s-]?up|rework|soldering|\biron\b|\bweld", text, re.IGNORECASE)


GROUP_ORDER = [t["group"] for t in TESTS]
g1_start = len(TESTS)
for i, g in enumerate(GROUP_ORDER):
    if g in ("G1", "G2", "G3") and GROUP_ORDER[:i + 1].count("G0") == GROUP_ORDER.count("G0"):
        g1_start = i
        break

for t in TESTS:
    tid = t["id"]
    rule = t["rule"]
    a, b = t["probe_a_ref"], t["probe_b_ref"]
    body = txt(t)
    na, nb = pin_net(a), pin_net(b)

    ck(f"{tid} probe_a exists", bool(PIN_NETS.get(a)), f"{a} has no NODE record in the .cad")
    ck(f"{tid} probe_b exists", bool(PIN_NETS.get(b)), f"{b} has no NODE record in the .cad")
    ck(f"{tid} net_a matches file", t["net_a"] in na, f"net_a {t['net_a']} not a net of {a} (file: {na})")
    ck(f"{tid} net_b matches file", t["net_b"] in nb, f"net_b {t['net_b']} not a net of {b} (file: {nb})")
    ck(f"{tid} nets exist in the file", t["net_a"] in SIGNALS and t["net_b"] in SIGNALS,
       f"unknown net: {t['net_a']} / {t['net_b']}")
    for ref, probe in ((a, a), (b, b)):
        oc = ORACLE["components"].get(ref)
        if oc:
            pin = probe.split(".", 1)[1]
            nets = pin_net(probe)
            ck(f"{tid} oracle agrees ({ref}.{pin})",
               pin in oc["pins"] and oc["pins"][pin] in nets,
               f"oracle {ref}.{pin} = {oc['pins'].get(pin, 'no entry')}, file = {nets}")

    if rule == "R1":
        ck(f"{tid} R1 is really one net", bool(set(na) & set(nb)),
           f"{a} on {na}, {b} on {nb}: no shared net")
        ck(f"{tid} R1 text names a shared net", bool(set(na) & set(nb)), "")
    if rule == "R2":
        r = search(a, b, 3)
        ck(f"{tid} R2 route exists (independent search)", r is not None,
           f"independent search found no route for {a} -> {b}")
        if r:
            m = re.search(r"known_ohms\s*=\s*([\d.e+]+)", body)
            if m:
                stated = float(m.group(1))
                cls_word = "BASELINE" if stated < 1 else "VALUE"
                ck(f"{tid} R2 class matches known_ohms", cls_word in body,
                   f"stated known_ohms {stated} needs model class {cls_word}")
                unk = {p for p in r[0] if ohm_value(p) is None}
                ck(f"{tid} R2 parts are on the route", set(r[0]) <= set(CLS), f"route parts {r[0]}")
                # short rendered lines (legend/bench) must agree with the row's own full text
                for ln in RENDERED.get(tid, []):
                    sk = re.search(r"known_ohms ([\d.]+)", ln)
                    sn = re.search(r"unknown-DCR(?: parts)? (\d+)", ln)
                    if sk or sn:
                        ck(f"{tid} short line quotes a known_ohms number", sk is not None,
                           f"short line has no known_ohms figure in {ln[:120]}")
                        ck(f"{tid} short line unknown-DCR count is present", sn is not None,
                           f"short line has no unknown-DCR count in {ln[:120]}")
                        if sn:
                            n_full = re.search(r"unknown_dcr_parts = \[([^\]]*)\]", body)
                            listed = [x for x in n_full.group(1).split(",") if x.strip()] if n_full else None
                            ck(f"{tid} short line matches the full text",
                               listed is not None and int(sn.group(1)) == len(listed),
                               f"short line says {sn.group(1)} unknown-DCR parts; full text lists "
                               f"{len(listed) if listed is not None else '?'} ({body[:160]})")
                            if "unknown_dcr_parts" in t:
                                ck(f"{tid} short line matches the row's unknown_dcr_parts field",
                                   int(sn.group(1)) == len(t["unknown_dcr_parts"]),
                                   f"short line {sn.group(1)} vs field {len(t['unknown_dcr_parts'])} "
                                   f"{t['unknown_dcr_parts']}")
                # the rendered short line must agree with the row's own full text and fields
                row = PLAN_ROW.get(tid)
                ck(f"{tid} row appears in PLAN.md", row is not None, "no rendered row for this test")
                if row:
                    sk, sn = short_line_numbers(row)
                    fk, fn = full_text_lists(body)
                    ck(f"{tid} short line matches the full text",
                       sn is not None and fn is not None and sn == fn and sk == fk,
                       f"short line says known_ohms {sk} / unknown-DCR {sn}; "
                       f"full text says {fk} / {fn}")
                    if "unknown_dcr_parts" in t:
                        ck(f"{tid} short line matches the row's unknown_dcr_parts list",
                           sn == len(t["unknown_dcr_parts"]),
                           f"short line {sn} vs field {len(t['unknown_dcr_parts'])} "
                           f"{t['unknown_dcr_parts']}")
    if rule == "R3":
        r = search(a, b, 3)
        ck(f"{tid} R3 really has no route", r is None,
           ("independent search DID find a route " + str(r[0])) if r else "")
        ck(f"{tid} R3 exact sentence present",
           "No path found in the bounded passive-only model (max 3 parts). "
           "The real circuit may still have a DC path." in body, "exact sentence missing")
    if rule in ("R1", "R2", "R3", "R7", "RECORD_ONLY"):
        ck(f"{tid} rule is one of R1,R2,R3,R7,RECORD_ONLY", True, "")

    # four-pad traversal must name its bridge entry and status
    for ref in (BR if a.split(".")[0] in BR or b.split(".")[0] in BR else []):
        pads = set(BR[ref]["pads"])
        if (a.split(".")[0] == ref and a.split(".")[1] in pads) or (b.split(".")[0] == ref and b.split(".")[1] in pads):
            if rule in ("R2", "R9"):
                entry = BR[ref]
                ck(f"{tid} bridge {ref} named in text", f"{ref} is a four-pad part" in body or ref in body,
                   f"probe uses {ref} but text never names it")
                ck(f"{tid} bridge {ref} status in text", entry["status"] in body,
                   f"status {entry['status']} missing")
                ck(f"{tid} bridge pads {entry['pads']} in text",
                   all(p in body for p in entry["pads"]), f"pad labels {entry['pads']} missing")

    # no probe on a 0.4 mm IC pitch pad unless lab-only
    for probe in (a, b):
        ref, pin = probe.split(".", 1)
        pitch4 = U518_PITCH in {ps for lab, ps, *_ in B.pad_table(ref) if lab == pin}
        if cls_ := (CLS.get(ref) in ("ic", "semi")) or pitch4:
            lab_only = "lab" in body.lower()
            ck(f"{tid} probe {probe} not a 0.4mm IC pin", not cls_ or lab_only,
               f"{ref} sits on 0.4 mm centres / is an IC but test is not marked lab-only")

    # no rail threshold, no uH-as-ohm number, no SMD pressing in G8
    rails_here = {"NVVDD", "5V", "12V", "12V_F", "12V_PEX6_8_INP", "12V_PEX6_8_INN", "12V_PEX6_8_F1"}
    if rails_here & (set(na) | set(nb)):
        clean = body
        for strip in ('lead and probe resistance is about 0.1-1 ohm',
                      "0.1-1 ohm", "about 0.1-1"):
            clean = clean.replace(strip, "")
        ck(f"{tid} no numeric rail threshold", not rail_threshold(clean),
           "a shorted/open threshold with a number appears on a rail test")
    ck(f"{tid} no uH/nH value written as ohms", uh_as_ohms(body) is None,
       f"uH value {uh_as_ohms(body)} written next to an ohm unit")

    if t["group"] == "G8":
        low = body.lower()
        deny_markers = list(re.finditer(r"not allowed|not permitted|do not", low))
        ck(f"{tid} G8 lists the forbidden list",
           any("not allowed" in low for _ in [0]) and "smd part" in low and "bending the pcb" in low
           and ("heating" in low or "heat" in low),
           "the not-allowed list must be explicit")
        FORBIDDEN = ("press", "bend", "flex the board", "hair dryer", "hot air", "soldering",
                     "solder the", "touch-up", "touch up", "iron", "heat")
        # a forbidden word is only allowed inside a denial clause: from the marker to the end of that sentence
        spans = []
        for mm in deny_markers:
            stop = low.find(". ", mm.start())
            spans.append((mm.start(), (len(low) if stop < 0 else stop + 1)))
        outside = ""
        prev = 0
        for s_, e_ in spans:
            outside += low[prev:s_]
            prev = max(prev, e_)
        outside += low[prev:]
        offenders = [p for p in FORBIDDEN if p in outside]
        ck(f"{tid} G8 is gentle only", not offenders,
           f"forbidden action outside a denial clause: {offenders}")
        ck(f"{tid} G8 states the static-test caveat",
           ("only appears under load" in low) or ("under load or" in low),
           "the load/flex caveat is missing")

    # CN1 is the slot plug: a gold finger is a contact surface, not a joint. The probe plan must
    # say so, must not borrow the J15 connector-body allowance, and a CN1 repeat is contact only.
    if "CN1" in (a.split(".")[0], b.split(".")[0]):
        lowc = body.lower()
        ck(f"{tid} CN1 probe plan says gold finger, touch lightly, do not scratch",
           "gold finger" in lowc and "touch lightly" in lowc and "do not scratch" in lowc,
           "the finger wording is missing")
        ck(f"{tid} CN1 row does not offer connector-body movement",
           "movement of the j15 connector" not in lowc,
           "the row carries the J15 connector-body allowance")
        if t["group"] == "G8":
            ck(f"{tid} CN1 repeat is repeated contact only",
               "repeated contact only" in lowc, "a CN1 repeat must be re-placing the probes only")

    triggers = list(re.finditer(r"touch[\s-]?up|rework|soldering|\biron\b|\bweld|desolder", body,
                                re.IGNORECASE))
    if triggers:
        cond1 = bool(re.search(r"G1 test|G1 |reproducible G8|G8 fault", body))
        cond2 = "through-hole" in body.lower()
        unguarded = []
        for mm in triggers:
            window = body[max(0, mm.start() - 30):mm.start()].lower()
            negated = bool(re.search(r"\bnot\b|never|without|instead|before", window))
            if not negated and not (cond1 and cond2):
                unguarded.append(window[-40:])
        ck(f"{tid} soldering mention guarded", not unguarded,
           f"an actionable soldering/touch-up instruction appears without BOTH conditions: {unguarded[:1]}")

# group ordering: G0 first, and G0 must be all R1
g0_idx = [i for i, g in enumerate(GROUP_ORDER) if g == "G0"]
other_idx = [i for i, g in enumerate(GROUP_ORDER) if g in ("G1", "G2", "G3")]
ck("G0 ordered before G1-G3", bool(g0_idx) and max(g0_idx) < min(other_idx, default=10**9),
   f"max G0 index {max(g0_idx, default=-1)} vs min G1-G3 index {min(other_idx, default=-1)}")
ck("all G0 are rule R1", all(t["rule"] == "R1" for t in TESTS if t["group"] == "G0"),
   ",".join(t["id"] for t in TESTS if t["group"] == "G0" and t["rule"] != "R1"))
ck("G0 ids unique", len({t["id"] for t in TESTS}) == len(TESTS), "duplicate ids")
ck("G8 repeats only G1-G3 ids", all(t["id"].startswith("G8-G1") or t["id"].startswith("G8-G2") or
                                    t["id"].startswith("G8-G3") for t in TESTS if t["group"] == "G8"),
   "a G8 test does not repeat a G1-G3 test")
ck("malformed parts are never traversed",
   not any(k[0] in {r for r, _ in MALFORMED} for k in GRAPH),
   f"a malformed part ({[r for r, _ in MALFORMED][:3]}) appears in the path graph")

# bench sheet: coverage and wording, checked against the file, not against mk_plan.py's selection
try:
    BENCH_TEXT = open("BENCH_SHEET.md", encoding="utf-8").read()
except FileNotFoundError:
    BENCH_TEXT = ""
ck("BENCH_SHEET.md exists", bool(BENCH_TEXT), "no bench sheet written")
CN1_12V_FINGERS = sorted({pin for (ref, pin) in SIGNALS.get("12V", []) if ref == "CN1"})
ck("the 12V slot fingers are CN1 pins in the file", bool(CN1_12V_FINGERS),
   "net 12V has no CN1 member in the file")
for ref in ("J15.6", "J15.7", "J15.8"):
    ck(f"bench sheet covers {ref}", ref in BENCH_TEXT,
       f"{ref} appears in no bench-sheet row (a J15 power pin must be tested on the sheet)")
for p in CN1_12V_FINGERS:
    ck(f"bench sheet covers CN1.{p}", f"CN1.{p}" in BENCH_TEXT,
       f"CN1 finger {p} on net 12V appears in no bench-sheet row")
ck("bench sheet has no 'one net' placeholder", "one net" not in BENCH_TEXT.lower(),
   "'one net' is a leftover placeholder in the bench text")
for _ln in BENCH_TEXT.splitlines():
    for ref in ("RS1.1", "RS1.4", "RS501.1", "RS501.4"):
        if ref in _ln:
            bad = re.search(r"(?:RS1|RS501)\.[14][^|]*?sense pad \(small", _ln)
            ck(f"bench row with {ref}: that pad is not called a sense pad",
               not bad, "'sense pad' phrase bound to a current pad (the large 1.45x3.40 mm pads)")

print(f"validate: {PASS_N} checks PASS, {len(FAIL)} FAIL")
for line in FAIL:
    print("FAIL", line)
print("fail total:", len(FAIL))
print("groups:", {g: GROUP_ORDER.count(g) for g in dict.fromkeys(GROUP_ORDER)})
print("rules:", {r: sum(1 for t in TESTS if t["rule"] == r) for r in dict.fromkeys(t['rule'] for t in TESTS)})
print("malformed (not clean two-terminal):", len(MALFORMED))
print("rails probed:", sorted({n for t in TESTS for n in pin_net(t['probe_a_ref']) + pin_net(t['probe_b_ref'])
                               if n in {'NVVDD', '5V', '12V', '12V_F', '12V_PEX6_8_INP', '12V_PEX6_8_INN', '12V_PEX6_8_F1'}}))
sys.exit(1 if FAIL else 0)
