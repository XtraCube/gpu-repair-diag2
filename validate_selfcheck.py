"""Mutation test of validate.py: corrupt copies of tests.json must produce failures.

Run:  python3 _selfcheck_validate.py   (writes mutated copies and re-runs validate.py on each)
"""
import json
import subprocess
import sys

BASE = json.load(open("tests.json", encoding="utf-8"))

MUT = {
    "mut_a.json": [
        ("nonexistent probe pin", lambda t: t.update(probe_a_ref="TP601.99")),
    ],
    "mut_b.json": [
        ("G0 test not rule R1", lambda t: t.update(rule="R2")),
    ],
    "mut_c.json": [
        ("rail threshold injected", lambda t: t.update(
            expected="should read shorted under 2 ohm on NVVDD", group="G6")),
    ],
    "mut_d.json": [
        ("uH value used as ohms", lambda t: t.update(expected="expected 0.22 ohm across L21")),
    ],
    "mut_e.json": [
        ("four-pad traversal without bridge naming", lambda t: t.update(
            probe_a_ref="RS501.1", probe_b_ref="RS501.4", expected="should read connected")),
    ],
    "mut_f.json": [
        ("G8 pressing an SMD part", lambda t: t.update(group="G8", mode="press on the inductor")),
    ],
}

for fname, jobs in MUT.items():
    tests = [dict(t) for t in BASE]
    for label, fn in jobs:
        fn(tests[0])
    json.dump(tests, open(fname, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    r = subprocess.run([sys.executable, "validate.py", fname], capture_output=True, text=True)
    head = (r.stdout or "").splitlines()
    fails = [l for l in head if l.startswith("FAIL")]
    print(f"{fname}: mutated test[0] -> {len(fails)} failures "
          f"(expect >=1); exit={r.returncode}")
    for l in fails[:2]:
        print("   ", l)
