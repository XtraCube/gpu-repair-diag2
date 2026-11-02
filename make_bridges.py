"""make_bridges.py — write diag2/bridges.json from file evidence (never hand-typed numbers).

Four-pad parts may only be crossed through bridges.json (rule R9 / Stage 2).
The basis strings are generated from the .cad padstack geometry, so the mm figures
cannot be written by hand by accident.
"""
from __future__ import annotations

import json
import netlib

B = netlib.Board(netlib.CAD_PATH)


def pad_dims(ref, label):
    """(padstack, w_mm, h_mm, layer) for one pad of a component ('' if no geometry)."""
    for label_f, padstack, dx, dy, layer, rot in B.pad_table(ref):
        if label_f != label:
            continue
        mm = netlib.padstack_mm(B, padstack)
        if mm and mm[0] is not None:
            return padstack, mm[0], mm[1], layer
        return padstack, None, None, layer
    return None, None, None, None


def area(padstack):
    mm = netlib.padstack_mm(B, padstack)
    if mm and mm[0]:
        return mm[0] * mm[1]
    if mm and mm[2]:
        return 3.14159 * (mm[2] / 2.0) ** 2
    return None


def describe(ref):
    """Per-pad evidence lines for one four-pad part."""
    rows = []
    for label in ("1", "2", "3", "4"):
        padstack, w, h, layer = pad_dims(ref, label)
        rows.append((label, padstack, w, h, layer, area(padstack)))
    return rows


NOT_CROSSED = []
BRIDGES = []
for ref, status in (("RS1", "USER-ASSERTED"), ("RS501", "INFERRED")):
    rows = describe(ref)
    big = [r for r in rows if r[5] == max(x[5] for x in rows if x[5])]
    small = [r for r in rows if r[5] == min(x[5] for x in rows if x[5])]
    if not rows:
        raise SystemExit(f"{ref} has no shape padstacks in the file")
    if len(big) != 2 or len(small) != 2 or big[0][5] <= small[0][5]:
        # no two-large/two-small split: the current-path pairing is UNKNOWN, do not guess
        NOT_CROSSED.append({"ref": ref, "class": "shunt", "device": B.comps[ref]["DEVICE"],
                            "pads": [r[0] for r in rows],
                            "reason": "padstack areas do not split 2 large / 2 small: "
                                      "pairing UNKNOWN, no bridge written"})
        print(ref, "NO BRIDGE (padstack areas do not split 2 big / 2 small)",
              [round(r[5], 3) for r in rows])
        continue
    pads = sorted((r[0] for r in big), reverse=True)      # e.g. ['4', '1']
    basis = (
        f"shape {B.comps[ref]['SHAPE'].split()[0]} on layer {B.comps[ref]['LAYER']}: "
        f"pads {[r[0] for r in big]} use {[r[1] for r in big]} at {[f'{r[2]}x{r[3]} mm' for r in big]}"
        f" (area {[round(r[5],3) for r in big]} mm^2) while pads {[r[0] for r in small]} use "
        f"{[r[1] for r in small]} at {[f'{r[2]}x{r[3]} mm' for r in small]} "
        f"(area {[round(r[5],3) for r in small]} mm^2); the big-current-pad pair is therefore "
        f"big<->big, i.e. the two large pads are the two ends of the current path. "
        f"DEVICE {B.comps[ref]['DEVICE']} (milliohm shunt: DCR UNKNOWN, never measured numerically)."
    )
    BRIDGES.append({
        "ref": ref,
        "pads": pads,
        "status": status,
        "basis": basis,
        "pad_area_mm2": {r[0]: round(r[5], 3) for r in rows},
        "padstacks": {r[0]: r[1] for r in rows},
        "file_evidence": "PADSTACKS + $SHAPES PIN table in the .cad",
    })
    print(ref, pads, status)
    for r in rows:
        print("   ", r)

for ref, pads in sorted(netlib.four_pad_parts(B).items()):
    if ref in ("RS1", "RS501"):
        continue
    cls = netlib.classify(ref, B)
    NOT_CROSSED.append({"ref": ref, "class": cls, "device": B.comps[ref]["DEVICE"],
                        "pads": pads, "reason": "no bridge entry: this part is never crossed"})

out = {"_about": "explicit pad pairs for four-pad parts; a four-pad part may be crossed "
                 "ONLY through an entry in this file (rule R9). Never join all pads of a "
                 "four-pad part, never invent a sense-pad to current-pad pairing.",
       "_generated_by": "diag2/make_bridges.py",
       "_units": "mm = file units * 0.0254 ($HEADER UNITS USER 1000)",
       "bridges": BRIDGES,
       "four_pad_parts_not_crossed": NOT_CROSSED}
with open(netlib.BRIDGES_PATH, "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2)
print("wrote", netlib.BRIDGES_PATH, "bridges:", [b["ref"] for b in BRIDGES],
      "not crossed:", [e["ref"] for e in NOT_CROSSED])
