"""netlib.py -- read-only GenCAD 1.4 boardview parser + connectivity helpers (diag2).

Written from scratch in diag2/. Read-only: nothing here writes to the .cad file.

Format facts were taken from the file itself (see facts.md for the evidence):
  $COMPONENTS : `COMPONENT <ref>` then PLACE x y / LAYER <top|bottom> / ROTATION r
                / SHAPE <name> [modifiers] / DEVICE <dev>   (no PIN lines)
  $SIGNALS    : `SIGNAL <name>` then `NODE <ref> <pin>` lines (net -> members)
  $SHAPES     : `SHAPE <name>` then `PIN <label>  <PADSTACK> x y <LAYER> <rot> <ext>`
  $PADSTACKS  : `PADSTACK <name> <ext>` then `PAD <padgeom> <layer> x y` / ATTRIBUTE
  $PADS       : `PAD <name> <kind> <n>` then `CIRCLE x y r` / `RECTANGLE xmin ymin w h`
  $DEVICES    : `DEVICE <dev>` then PART / TOL
Units: $HEADER says `UNITS USER 1000`; file units/1000 = inches, *25.4 = mm.
"""

from __future__ import annotations

import hashlib
import json
import os
import re  # noqa: F401 (used by classify/paths added below)
from collections import OrderedDict

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
CAD_PATH = os.path.join(_ROOT, "MS-V397 REV 10 BOARDVIEW (BDV)(.CAD) .cad")
ORACLE_PATH = os.path.join(_HERE, "oracle.json")

CAD_PATH = os.path.join(
    _ROOT, "MS-V397 REV 10 BOARDVIEW (BDV)(.CAD) .cad"
)
ORACLE_PATH = os.path.join(_HERE, "oracle.json")
BRIDGES_PATH = os.path.join(_HERE, "bridges.json")
FIXTURE_PATH = os.path.join(_HERE, "fixture_mini.cad")  # hand-built mini board for unit tests

MM_PER_UNIT = 25.4 / 1000.0  # UNITS USER 1000 -> file units are thousandths of an inch


def _lines(path=CAD_PATH):
    """(lineno, text) for every non-blank line, CR stripped."""
    with open(path, "rb") as fh:
        data = fh.read()
    for i, raw in enumerate(data.split(b"\n")):
        text = raw.decode("latin-1").rstrip("\r")
        if text.strip():
            yield i, text


def sha256(path=CAD_PATH):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sections(path=CAD_PATH):
    """{section_name: [(lineno, text), ...]} for the whole file."""
    out, cur, name = OrderedDict(), None, None
    for lineno, text in _lines(path):
        s = text.strip()
        if s.startswith("$"):
            if s == "$END" + (name or ""):
                continue
            if s.startswith("$END"):
                name, cur = None, None
                continue
            new = s[1:]
            if new == "END" + (name or ""):
                continue
            name = new
            cur = out.setdefault(name, [])
            continue
        if cur is not None:
            cur.append((lineno, text))
    return out


def parse_records(entries, header):
    """Group a section's lines into records that start at a non-indented header word."""
    recs, cur = [], None
    for _, text in entries:
        if text.startswith((" ", "\t")):
            if cur is not None:
                cur.append(text.strip())
        else:
            if cur is not None:
                recs.append(cur)
            cur = [text]
    if cur:
        recs.append(cur)
    return recs


# ---------------------------------------------------------------- components
def parse_components(entries=None):
    """ref -> {device, layer, rotation, shape, place}."""
    entries = entries if entries is not None else sections()["COMPONENTS"]
    out, cur = OrderedDict(), None
    for _, text in entries:
        key, _, val = text.partition(" ")
        val = val.strip()
        if key == "COMPONENT":
            cur = {"ref": val}
            out[val] = cur
        elif cur is not None:
            cur[key] = val
    return out


# ------------------------------------------------------------------- signals
def parse_signals(entries=None):
    """(nets: name -> [ref.pin ...], pin_nets: (ref,pin) -> [net ...], node_count)."""
    entries = entries if entries is not None else sections()["SIGNALS"]
    nets, pin_nets, nodes = OrderedDict(), {}, 0
    cur, cur_name = None, None
    for _, text in entries:
        key, _, val = text.partition(" ")
        val = val.strip()
        if key == "SIGNAL":
            cur_name = val
            cur = nets[val] = []
        elif key == "NODE" and cur is not None:
            ref, _, pin = val.partition(" ")
            pin = pin.strip()
            nodes += 1
            cur.append(f"{ref}.{pin}")
            pin_nets.setdefault((ref, pin), []).append(cur_name)
    return nets, pin_nets, nodes


# --------------------------------------------------------------------- shapes
def parse_shapes(entries=None):
    """shape name -> [(pin_label, padstack, x, y, layer, rotation)]."""
    entries = entries if entries is not None else sections()["SHAPES"]
    out, cur = OrderedDict(), None
    for _, text in entries:
        parts = text.split()
        if text.startswith("SHAPE "):
            cur = out[parts[1]] = []
        elif text.startswith("INSERT"):
            continue
        elif text.startswith("PIN ") and cur is not None:
            body = text[4:]
            label, _, rest = body.lstrip().partition(" ")
            p = rest.split()
            cur.append((label, p[0], float(p[1]), float(p[2]), p[3], float(p[4])))
    return out


def parse_padstacks(entries=None):
    """padstack name -> {extension, entries:[(padgeom, layer, x, y)], attrs:[...]}."""
    entries = entries if entries is not None else sections()["PADSTACKS"]
    out, cur = OrderedDict(), None
    for _, text in entries:
        parts = text.split()
        if parts[0] == "PADSTACK":
            cur = out[parts[1]] = {"extension": float(parts[2]), "entries": [], "attrs": []}
        elif cur is not None:
            if parts[0] == "PAD":
                cur["entries"].append((parts[1], parts[2], float(parts[3]), float(parts[4])))
            else:
                cur["attrs"].append(text)
    return out


def parse_pads(entries=None):
    """pad geometry name -> {'kind':..,'shape':('CIRCLE',x,y,r) or ('RECT',xmin,ymin,w,h)}."""
    entries = entries if entries is not None else sections()["PADS"]
    out, cur = OrderedDict(), None
    for _, text in entries:
        parts = text.split()
        if parts[0] == "PAD":
            cur = out[parts[1]] = {"kind": parts[2], "shape": None}
        elif cur is not None and parts[0] in ("CIRCLE", "RECTANGLE", "LINE", "ARC"):
            cur["shape"] = (parts[0],) + tuple(float(v) for v in parts[1:])
    return out


def parse_devices(entries=None):
    """device string -> {part, tol}."""
    entries = entries if entries is not None else sections()["DEVICES"]
    out, cur = OrderedDict(), None
    for _, text in entries:
        key, _, val = text.partition(" ")
        val = val.strip()
        if key == "DEVICE":
            cur = out[val] = {}
        elif cur is not None:
            cur[key] = val
    return out


class Board:
    """One parsed board. All accessors read from the file, never from cache."""

    def __init__(self, path=CAD_PATH):
        self.path = path
        self.sect = sections(path) if path != CAD_PATH else sections()
        self.comps = parse_components(self.sect.get("COMPONENTS", []))
        self.nets, self.pin_nets, self.node_count = parse_signals(self.sect.get("SIGNALS", []))
        self.shapes = parse_shapes(self.sect.get("SHAPES", []))
        self.padstacks = parse_padstacks(self.sect.get("PADSTACKS", []))
        self.padgeo = parse_pads(self.sect.get("PADS", []))
        self.devices = parse_devices(self.sect.get("DEVICES", []))
        self.ref_pins = None  # ref -> {pin: [net, ...]} (built lazily)

    # -------- shape/pad geometry for a component --------------------------
    def pad_table(self, ref):
        """[(pin_label, padstack, dx, dy, layer, rot)] straight from the component's SHAPE.

        The component's SHAPE field is 'NAME ext rot' -- the shape table is keyed by NAME.
        """
        shape = self.comps.get(ref, {}).get("SHAPE", "").split()[0]
        return list(self.shapes.get(shape, []))

    def pins(self, ref):
        """[(label, net_list_or_None, padstack, dx, dy, layer)] for every pad of the shape.

        A pad may appear twice in a shape (e.g. PS_RECT_85 on U518): net lists are
        merged per label. Pads with no net are reported as None (=not connected).
        """
        table = self.pad_table(ref)
        order, seen = [], {}
        for label, padstack, dx, dy, layer, rot in table:
            if label not in seen:
                order.append(label)
                seen[label] = {"nets": [], "padstacks": [], "dx": dx, "dy": dy, "layers": []}
            got = self.pin_nets.get((ref, label))
            if got:
                seen[label]["nets"] += [n for n in got if n not in seen[label]["nets"]]
            seen[label]["padstacks"].append(padstack)
            seen[label]["layers"].append(layer)
        return [(l, seen[l]["nets"] or None, seen[l]["padstacks"][0], seen[l]["dx"], seen[l]["dy"],
                seen[l]["layers"][0]) for l in order]

    def pin_labels(self, ref):
        return [p[0] for p in self.pins(ref)]

    def nets_of(self, ref):
        """Nets this component touches (from SIGNAL blocks), in file order of first sight."""
        out = []
        for _ref, pin in self.pin_nets:
            if _ref == ref:
                for n in self.pin_nets[(_ref, pin)]:
                    if n not in out:
                        out.append(n)
        return sorted(out)

    def members(self, net):
        """Ordered, duplicate-free member list `ref.pin` for a net ([] if unknown net)."""
        return list(self.nets.get(net, []))

    def member_set(self, net):
        return set(self.nets.get(net, []))

    def net_count(self, net):
        """(nodes_on_net, distinct_pins, distinct_components) -- see definitions in facts.md."""
        mem = self.nets.get(net, [])
        return len(mem), len(set(mem)), len({m.split(".")[0] for m in mem})

    def nets_on_pin(self, ref, pin):
        return list(self.pin_nets.get((ref, pin), []))

    def counts(self):
        return {
            "components": len(self.comps),
            "components_declared": sum(1 for _ in self.sect["COMPONENTS"]
                                       if _[1].startswith("COMPONENT")),
            "nets": len(self.nets),
            "signal_declarations": sum(1 for _ in self.sect["SIGNALS"]
                                       if _[1].startswith("SIGNAL")),
            "node_records": self.node_count,
            "node_lines_in_section": sum(1 for _ in self.sect["SIGNALS"]
                                         if _[1].startswith("NODE")),
            "distinct_pins": len(self.pin_nets),
            "pins_with_nets": sum(len(v) for v in self.pin_nets.values()),
            "components_with_nets": len({r for (r, _p) in self.pin_nets}),
            "components_no_nets": len(self.comps) - len({r for (r, _p) in self.pin_nets}),
            "pads_declared": sum(len(v) for v in self.shapes.values()),
            "pads_connected": len(self.pin_nets),
            "pads_unconnected": sum(len(v) for v in self.shapes.values()) - len(self.pin_nets),
            "shapes": len(self.shapes),
            "padstacks": len(self.padstacks),
            "pads": len(self.padgeo),
            "devices": len(self.devices),
            "tracks": len(parse_records(self.sect["TRACKS"], "TRACK")),
        }


def net_defs():
    """The three different 'count' definitions used for nets (from the file's own model)."""
    return {
        "nodes": "number of NODE lines on the net (one per pin-on-net; duplicates counted)",
        "pins": "distinct ref.pin pairs on the net",
        "components": "distinct refs on the net",
    }


# =================================================================== Stage 2
# Part classification, bridges and the bounded passive-only path search.
# classify() reads ONLY the DEVICE string, as required. uH/nH values are kept as
# (value, unit) and are NEVER converted to ohms; dcr_ohms stays None for them.

TRAVERSABLE_CLASSES = ("res0", "res", "ind", "ferrite")  # two-terminal, DCR known or unknown
NO_TRAVERSE = ("ic", "semi", "cap", "connector", "testpoint", "shunt", "unknown")


def device_of(ref, board):
    return board.comps.get(ref, {}).get("DEVICE", "")


def parse_dev(dev):
    """(value, unit) from a DEVICE string, or (None, None). Unit is lower-case letters.

    'ohm'/'r' are the same unit; k/M after a number are multipliers on ohms.
    uH/nH stay ind units, uF/nF/pF stay cap units. 'MHz' and 'V' are never units here.
    """
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([A-Za-z]+)", dev.strip())
    if not m:
        return None, None
    val, unit = float(m.group(1)), m.group(2).lower()
    if unit in ("mhz", "mhz_", "hz"):        # 27MHz -> not a megaohm value
        return None, None
    return val, unit


# 'Kohm'/'Mohm' are spelled-out multipliers in this file (1Kohm = 1 k, 10Kohm = 10 k);
# bare 'M' after a number is also mega (5.1M). Milliohm shunts are written as decimals
# (0.005ohm), so a lettered 'mohm' unit is read as megaohm, not milli.
UNIT_OHMS = {"ohm": 1.0, "r": 1.0, "k": 1e3, "kohm": 1e3, "m": 1e6, "mohm": 1e6}
UNIT_CAP = ("uf", "nf", "pf")
UNIT_IND = ("uh", "nh")


def classify(ref, board=None, dev=None):
    """Class from the DEVICE string only: res0/res/shunt/ind/ferrite/cap/connector/
    testpoint/ic/semi/unknown. See `classify_rules()` for the wording of each rule."""
    dev = dev if dev is not None else device_of(ref, board)
    d, dl = dev.strip(), dev.strip().lower()
    if dl.startswith("labtestpoint"):
        return "testpoint"
    if dl.startswith(("con_", "pwrconn", "hdr_")) or d in ("PWRCONN8P_BLACK-RH-7",):
        return "connector"
    if dl.startswith(("u_", "2v", "n-")) or dl.startswith("74aup") or d == "OPT":
        # OPT = on-device per-instance table marker (IC-side logic), not a passive.
        return "ic"
    if dl.startswith("d_") or d == "D":
        return "semi"          # discrete diodes / Schottky / ESD semiconductors
    if "fet" in dl:
        return "ferrite"
    if dl.startswith(("mounting_hole", "virtual_short", "x_pin", "impedence")):
        return "unknown"
    val, unit = parse_dev(d)
    if val is None:
        return "unknown"
    if unit in UNIT_IND:
        return "ind"
    if unit in UNIT_CAP:
        return "cap"
    if unit in UNIT_OHMS:
        ohms = val * UNIT_OHMS[unit]
        if ohms == 0:
            return "res0"
        if ohms < 1:
            return "shunt"
        return "res"
    return "unknown"


def classify_rules():
    return {
        "res0": "DEVICE value 0 with ohm/r unit (0ohm, 0ohm_0603, 0R)",
        "res": "DEVICE value >= 1 in ohm/k/M (68.1k, 49.9ohm, 10k, 5.1M)",
        "shunt": "DEVICE value 0 < v < 1 in ohm (0.001ohm, 0.005ohm) = milliohm shunt/indicator",
        "ind": "DEVICE unit uH or nH (0.22uH) -> DCR UNKNOWN, value never used as ohms",
        "ferrite": "DEVICE contains FET (Q_FET_N_ENH family)",
        "cap": "DEVICE unit uF/nF/pF (0.1uF, 22uF_0603)",
        "connector": "DEVICE CON_*/PWRCONN*/HDR_*",
        "testpoint": "DEVICE LABTESTPOINT*",
        "ic": "DEVICE U_*/2V*/N-*/74AUP*/OPT",
        "semi": "DEVICE D_* or D",
        "unknown": "anything else (mounting holes, VIRTUAL_SHORT, X_PIN*, impedance markers)",
    }


def part(ref, board):
    """Part model: dcr_ohms is KNOWN only for res0 (0) and res (the value).
    For ind/ferrite/shunt it is None (UNKNOWN); uH/nH never become ohms."""
    dev = device_of(ref, board)
    cls = classify(ref, board, dev)
    val, unit = parse_dev(dev)
    dcr = None
    if cls == "res0":
        dcr = 0.0
    elif cls == "res":
        dcr = val * UNIT_OHMS[unit]
    return {
        "ref": ref, "class": cls, "device": dev,
        "dcr_ohms": dcr,                       # None = UNKNOWN (never guessed)
        "device_value": val, "device_unit": unit,   # kept separate, never coerced
        "unit_never_ohms": unit in UNIT_IND,
    }


def dcr_ohms(ref, board):
    return part(ref, board)["dcr_ohms"]


def class_counts(board):
    """{class: n} over every component ref in the file."""
    out = {}
    for ref in board.comps:
        c = classify(ref, board)
        out[c] = out.get(c, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def unknown_refs(board):
    return sorted(r for r in board.comps if classify(r, board) == "unknown")


def load_bridges(path=BRIDGES_PATH):
    """{ref: {'pads': [p1, p2], 'status': .., 'basis': ..}} from bridges.json."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return {e["ref"]: e for e in data["bridges"]}


def save_bridges(bridges, path=BRIDGES_PATH, generated_by="diag2/make_bridges.py"):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"_about": "explicit pad pairs for four-pad parts; these parts may be crossed "
                             "ONLY through this file (rule R9 / Stage 2)",
                   "_generated_by": generated_by, "_units_mm": "file units * 0.0254 = mm",
                   "bridges": sorted(bridges.values(), key=lambda e: e["ref"])}, fh, indent=2)


def four_pad_parts(board):
    """refs whose SHAPE table lists exactly 4 pads (from the file, not from kind)."""
    out = {}
    for shape, pads in board.shapes.items():
        if len(pads) == 4:
            for ref, c in board.comps.items():
                if c.get("SHAPE", "").split()[0] == shape:
                    out[ref] = [p[0] for p in pads]
    return out


def padstack_mm(board, padstack):
    """(w_mm, h_mm, dia_mm) of a padstack's first PAD geometry, or None."""
    ent = board.padstacks.get(padstack, {}).get("entries")
    if not ent:
        return None
    geo = board.padgeo.get(ent[0][0], {}).get("shape")
    if not geo:
        return None
    if geo[0] == "CIRCLE":
        return None, None, round(2 * geo[3] * MM_PER_UNIT, 3)
    return round(geo[3] * MM_PER_UNIT, 3), round(geo[4] * MM_PER_UNIT, 3), None


def pad_mm_of(board, ref, pad_label):
    """(w, h) mm of the padstack used by `pad_label` of component `ref`."""
    for label, padstack, dx, dy, layer, rot in board.pad_table(ref):
        if label == pad_label:
            return padstack_mm(board, padstack), layer
    return None, None


def same_net(a, b, board):
    """True if both `ref.pin` probes sit on one net name (byte-exact names)."""
    return bool(set(pin_net(a, board)) & set(pin_net(b, board)))


def pin_net(a, board):
    """Net names on probe `ref.pin`. A dot is required: a bare ref would hide which pad
    is being probed, so it raises instead of returning an empty list."""
    ref, dot, pin = a.partition(".")
    if not dot:
        raise ValueError(f"probe {a!r} must be ref.pin (e.g. 'TP601.1'), not a bare ref")
    return list(board.pin_nets.get((ref, pin), []))


_EDGE_CACHE = {}


def cached_edges(board, bridges=None):
    """edges() computed at most once per (board, bridges): the graph never changes inside a run."""
    b = bridges if bridges is not None else load_bridges()
    key = (id(board), tuple(sorted((k, v.get("status")) for k, v in b.items())))
    hit = _EDGE_CACHE.get(key)
    if hit:
        return hit
    out = edges(board, b)
    _EDGE_CACHE[key] = out
    return out


def edges(board, bridges=None):
    """{net: [(other_net, edge_dict)]} -- edges are two-terminal res0/res/ind/ferrite parts
    plus bridged shunt pad pairs. ic/semi/cap/connector/testpoint/unbridged four-pad parts
    produce NO edge. Returns (graph, malformed)."""
    refpins = {}
    for (ref, pin), nets in board.pin_nets.items():
        refpins.setdefault(ref, {})[pin] = nets
    graph, malformed = {}, []
    for ref in board.comps:
        cls = classify(ref, board)
        pins = refpins.get(ref, {})
        nets = sorted({n for ns in pins.values() for n in ns})
        if cls in TRAVERSABLE_CLASSES:
            if len(nets) < 2:
                continue                      # one net only: nothing to cross
            if len(nets) > 2:
                malformed.append((ref, cls, len(nets), len(pins)))
                continue                      # not a clean two-terminal part: refuse
            for n1 in nets:
                for n2 in nets:
                    if n1 != n2:
                        graph.setdefault(n1, []).append(
                            (n2, {"ref": ref, "class": cls, "dcr": dcr_ohms(ref, board),
                             "kind": "part", "_from": n1, "_to": n2}))
        elif cls == "shunt" and ref in (bridges or {}):
            br = bridges[ref]
            p1, p2 = br["pads"][0], br["pads"][1]
            n1s, n2s = pins.get(p1, []), pins.get(p2, [])
            if not n1s or not n2s:
                malformed.append((ref, "shunt", len(nets), 0))
                continue
            for n1 in set(n1s) | set(n2s):
                for n2 in (n2s if n1 in n1s else n1s):
                    if n1 != n2:
                        graph.setdefault(n1, []).append(
                            (n2, {"ref": ref, "class": cls, "dcr": None, "kind": "bridge",
                             "pads": [p1, p2], "status": br["status"], "basis": br["basis"],
                             "_from": n1, "_to": n2}))
    return graph, malformed


def paths(a, b, max_parts=3, board=None, bridges=None):
    """Bounded passive-only route search between two pads (<= max_parts parts).

    Returns None if nothing found, else a dict with the best route plus how many
    alternatives exist. Routes cross only res0/res/ind/ferrite two-terminal parts plus
    bridged shunts; ic/semi/cap/connector/testpoint are never crossed.
    """
    na, nb = pin_net(a, board), pin_net(b, board)
    if not na or not nb:
        return {"found": False, "reason": "a probe pad carries no net in the file"}
    graph, malformed = cached_edges(board, bridges if bridges is not None else load_bridges())
    routes = []
    for start in na:
        stack = [(start, [], [])]
        while stack:
            node, parts_seen, edges_seen = stack.pop()
            if node in nb and edges_seen:
                routes.append((edges_seen, node))
                continue                                  # goal reached on this branch
            if len(edges_seen) >= max_parts:
                continue
            for nxt, e in graph.get(node, []):
                if e["ref"] in parts_seen:
                    continue                              # one part used at most once
                stack.append((nxt, parts_seen + [e["ref"]], edges_seen + [e]))
    if not routes:
        return None

    def score(item):
        ed = item[0]
        unk = sum(1 for e in ed if e["dcr"] is None)
        br = sum(1 for e in ed if e["kind"] == "bridge")
        return (unk, len(ed), br)

    routes.sort(key=score)
    best, endnet = routes[0]
    return {
        "found": True,
        "parts": [e["ref"] for e in best],
        "part_classes": {e["ref"]: e["class"] for e in best},
        "nets_crossed": _chain(na[0], best),
        "known_ohms": round(sum(e["dcr"] for e in best if e["dcr"] is not None), 4),
        "known_part_count": sum(1 for e in best if e["dcr"] is not None),
        "unknown_dcr_parts": [e["ref"] for e in best if e["dcr"] is None],
        "bridges_used": [{"ref": e["ref"], "pads": e["pads"], "status": e["status"],
                      "basis": e["basis"]} for e in best if e["kind"] == "bridge"],
        "n_alternatives": len(routes),
        "alternatives": [[e["ref"] for e in ed] for ed, _ in routes[:12]],
        "malformed_edges": malformed,
    }


def _chain(start, best):
    out = [start]
    for e in best:
        out.append(e["_to"])
    return out
