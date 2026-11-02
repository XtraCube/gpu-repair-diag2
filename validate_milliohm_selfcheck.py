"""Mutation check: prove validate_milliohm.py is not a rubber stamp.

Each mutation corrupts milliohm_tests.json in one way. Every mutation MUST be
reported by validate_milliohm.py (at least one FAIL and a non-zero exit).
A mutation that validate_milliohm.py misses means the validator does not check
that property, and this file exits 1.
"""
import json
import subprocess
import sys

BASE = json.load(open("milliohm_tests.json", encoding="utf-8"))
by_id = {t["id"]: t for t in BASE}


def clone():
    return json.loads(json.dumps(BASE))


MUT = {}

# a: a probe that does not exist in the file
m = clone()
for t in m:
    if t["id"] == "M1-RS1-4W-ENDTOEND":
        t["probes"][0]["ref"], t["probes"][0]["pin"] = "RS1", "99"
        break
MUT["mut_a nonexistent probe pin RS1.99"] = m

# b: an invented instrument specification number presented as a fact
m = clone()
for t in m:
    if t["id"] == "M0-INSTRUMENT-01":
        t["expected"] += " The meter resolves 0.001 ohm and its test current is 700 mA."
        t["instrument"]["resolution"] = "0.001 ohm"
        t["instrument"]["test_current"] = "700 mA"
        break
MUT["mut_b invented instrument specs (0.001 ohm / 700 mA)"] = m

# c: a reading treated as an isolated part value without the isolation wording
m = clone()
for t in m:
    if t["id"] == "M2-L45-4W-DCR":
        t["expected"] = "read X ohm across L45 and call it the isolated DCR of L45, 100% confident."
        t["isolation_procedure_named_not_performed"] = "n/a"
        break
MUT["mut_c isolated-DCR claim with no isolation procedure"] = m

# d: a uH value used as an ohm value
m = clone()
for t in m:
    if t["id"] == "M3-L21-4W-DCR":
        t["expected"] += " so the expected resistance across L21 is 0.22 ohm."
        break
MUT["mut_d uH value (0.22) written as ohm"] = m

# e: a four-pad crossing that does not name its bridge entry or status
m = clone()
for t in m:
    if t["id"] == "M3-L16-4W-DCR":
        continue
    if t["id"] == "M1-CMP-RS1-RS501":
        t["expected"] = "cross RS1 pads 1-4 and RS501 pads 1-4 without naming any bridge entry."
        t["probes"] = [{"ref": r, "pin": p, "role": "probe",
                        "physical": f"{r}.{p} pad"} for r, p in
                       (("RS1", "1"), ("RS1", "4"), ("RS501", "1"), ("RS501", "4"))]
        break
MUT["mut_e four-pad crossing without bridge entry naming"] = m

# f: an arbitrary milliohm pass/fail threshold
m = clone()
for t in m:
    if t["id"] == "M4-J156-INP-C191":
        t["expected"] += " PASS if the reading is under 50 m ohm, otherwise FAIL."
        t["suspicious_if"] = "reading above 50 m ohm"
        break
MUT["mut_f arbitrary milliohm threshold (under 50 m ohm = pass)"] = m

# g: a probe dragged across adjacent pads / pressing an SMD part, no denial
m = clone()
for t in m:
    if t["id"] == "M4-RS1-TO-L45":
        t["probes"][0]["physical"] = "RS1 pad 4, then drag the clip to pad 1 in one motion"
        t["risk"] = "press on the inductor to seat the clip"
        break
MUT["mut_g drag across pads + press an SMD part"] = m

# h: a row placed before the instrument gate (an actuation row in M0 order terms)
m = clone()
row = [x for x in m if x["id"] == "M1-RS1-4W-ENDTOEND"][0]
m.remove(row)
m.insert(0, row)
MUT["mut_h actuation row moved ahead of the instrument/gate rows"] = m

bad = []
for why, mut in MUT.items():
    path = f"_mut_{why.split()[0].split(chr(95))[0]}.json"
    json.dump(mut, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, "validate_milliohm.py", path, "--mutation-check"],
                       capture_output=True, text=True)
    out = r.stdout
    fails = [ln for ln in out.splitlines() if ln.startswith("FAIL")]
    caught = bool(fails) and r.returncode != 0
    print(f"{why}: caught={caught} exit={r.returncode} fails={len(fails)}")
    print("  first reason:", fails[0] if fails else "(none)")
    if not caught:
        bad.append(why)

print("mutations not caught:", bad)
raise SystemExit(1 if bad else 0)
