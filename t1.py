import json
import time
from netlib import Board, classify, Part, same_net, paths, load_bridges

t = time.time()
b = Board()
print("parse s:", round(time.time() - t, 2))
print("components:", len(b.components), "nets:", len(b.nets), "memberships:",
      sum(len(v) for v in b.net_members.values()))
for ref in ("RS1", "RS501", "J15", "L45", "R276", "R261", "R275", "C190", "U518", "U7", "CN1",
            "TP20", "TP34", "L21", "L24", "G1", "FM1"):
    print(ref, "dev=", repr(b.device_of(ref)), "shape=", b.shape_of.get(ref),
          "pins=", b.pins_of(ref), "class=", classify(b, ref))
print("RS1 nets:", {p: b.nets_of(f"RS1.{p}") for p in ("1", "2", "3", "4")})
print("padstack RS1:", {p: (b.padstack_of("RS1", p), b.padstack_size(b.padstack_of("RS1", p)))
                       for p in ("1", "2", "3", "4")})
print("padstack RS501:", {p: (b.padstack_of("RS501", p), b.padstack_size(b.padstack_of("RS501", p)))
                          for p in ("1", "2", "3", "4")})
print("J15 padstacks:", {p: (b.padstack_of("J15", p), b.padstack_size(b.padstack_of("J15", p)))
                         for p in ("1", "2", "3", "4", "5", "6", "7", "8")})
print("12V_PEX6_8_INP members:", b.members("12V_PEX6_8_INP"))
print("GND size:", b.net_size("GND"), "NVVDD size:", b.net_size("NVVDD"), "5V size:", b.net_size("5V"))
print("same_net J15.6/J15.7:", same_net("J15.6", "J15.7", b))
print("same_net RS1.1/L45.1:", same_net("RS1.1", "L45.1", b))
print("class counts:")
from collections import Counter
c = Counter(classify(b, r) for r in b.components)
print(json.dumps(dict(c), indent=None))
unknown = sorted(r for r in b.components if classify(b, r) == "unknown")
print("unknown n=", len(unknown), "sample=", unknown[:40])
res = [r for r in b.components if classify(b, r) == "res"]
print("res sample devs:", sorted({b.device_of(r) for r in res})[:15])
sh = sorted(r for r in b.components if classify(b, r) == "shunt")
print("shunts:", [(r, b.device_of(r)) for r in sh])
ind = sorted(r for r in b.components if classify(b, r) == "ind")
print("ind:", [(r, b.device_of(r)) for r in ind][:20], "n=", len(ind))
