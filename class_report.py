"""class_report.py — Stage 2: print classify() counts and the unknown refs (from the file)."""
from __future__ import annotations

import json
import netlib

B = netlib.Board(netlib.CAD_PATH)
counts = netlib.class_counts(B)
print("total components:", len(B.comps))
for cls, n in counts.items():
    refs = sorted(r for r in B.comps if netlib.classify(r, B) == cls)
    devs = sorted({B.comps[r]["DEVICE"] for r in refs})
    print(f"  {cls}: {n}")
    if n <= 12:
        print("    refs:", refs)
    print("    devices sample:", devs[:8], "n_devices", len(devs))
un = netlib.unknown_refs(B)
print("\nunknown refs:", len(un))
groups = {}
for r in un:
    groups.setdefault(B.comps[r]["DEVICE"], []).append(r)
for dev, refs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    print(f"  DEVICE {dev}: {len(refs)} ->", refs[:14])
print("\nferrite refs:", sorted(r for r in B.comps if netlib.classify(r, B) == "ferrite")[:12],
      len([r for r in B.comps if netlib.classify(r, B) == "ferrite"]))
print("semi refs:", sorted(r for r in B.comps if netlib.classify(r, B) == "semi"),
      len([r for r in B.comps if netlib.classify(r, B) == "semi"]))
print("shunt refs:", sorted(r for r in B.comps if netlib.classify(r, B) == "shunt"))
print("\nwith json dump of counts:", json.dumps(counts, indent=0).replace("\n", " "))

# --- path-model statistics (Stage 2): edges from two-terminal parts + bridged shunts
BR = netlib.load_bridges()
graph, malformed = netlib.edges(B, BR)
trav = [r for r in B.comps if netlib.classify(r, B) in netlib.TRaversable]
print("\ntraversable-class parts (res0/res/ind/ferrite):", len(trav))
print("bridges.json entries:", sorted(BR), "=", len(BR))
print("nets with at least one passive edge:", len(graph))
print("directed edge records:", sum(len(v) for v in graph.values()))
print("malformed (not a clean two-terminal part, refused):", len(malformed))
for ref, cls, nn, np_ in sorted(malformed, key=lambda t: (-t[2], t[0]))[:20]:
    print(f"  {ref} {cls} nets={nn} pins={np_}")
