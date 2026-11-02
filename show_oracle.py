import json
import sys

d = json.load(open("oracle.json", encoding="utf-8"))
print("file_sha256:", d.get("file_sha256"))
print("_about:", json.dumps(d.get("_about"), indent=1)[:1200])
print("counts:", json.dumps(d["counts"], indent=1))
ns = d["net_stats"]
print("net_stats type:", type(ns).__name__, "len", len(ns))
if isinstance(ns, dict):
    for k, v in list(ns.items())[:200]:
        print(" ", k, "->", json.dumps(v)[:200])
elif isinstance(ns, list):
    for v in ns[:200]:
        print(" ", json.dumps(v)[:200])
nf = d["nets_full"]
print("nets_full type:", type(nf).__name__, "len", len(nf))
if isinstance(nf, dict):
    for k, v in nf.items():
        n = len(v) if isinstance(v, list) else "?"
        print(" ", repr(k), "members:", n, "preview:", json.dumps(v)[:160])
comp = d["components"]
print("components type:", type(comp).__name__, "len", len(comp))
if isinstance(comp, dict):
    for k, v in comp.items():
        print(" ", repr(k), json.dumps(v)[:300])
print("phases_from_file:", json.dumps(d["phases_from_file"], indent=1)[:2000])
print("u518_pinmap:", json.dumps(d["u518_pinmap"], indent=1)[:2500])
print("inductor_devices:", json.dumps(d["inductor_devices"], indent=1)[:2500])
