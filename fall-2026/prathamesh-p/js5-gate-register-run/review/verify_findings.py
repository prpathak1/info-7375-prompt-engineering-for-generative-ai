"""Read-only reproduction of the 10 review findings, in temporary SYNTHETIC worlds (tests/test_gate.World). Fixes nothing."""
import json, os, shutil, sys, subprocess, tempfile
from datetime import timedelta, datetime
from pathlib import Path

D = Path(sys.argv[1])
sys.path.insert(0, str(D)); sys.path.insert(0, str(D / "tests"))
import gate, eval_gate, verify_release  # noqa
import test_gate as tg  # noqa
T0 = tg.T0
def say(n, msg): print(f"F{n}: {msg}")

def world(**kw):
    w = tg.World(**kw); return w

# F1: label is a parameter, not tied to a seeded/ path
w = world(); root = w.root
prop = gate.build_proposal(root, w.manifest, {}, T0, label="SEEDED"); path = gate.write_proposal(root, prop)
res = {p["p"]: "x" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}
gate.record_decision(root, prop["fingerprint"], "approve", "SEEDED-demo", T0, statement="no human", resolutions=res)
out = gate.release(root, path, T0 + timedelta(minutes=1))
say(1, f"root under seeded/? {'seeded' in root.parts}; label=SEEDED by argument; SEEDED-demo approval released {out.name} containing 'act on by hand': {'act on by hand' in out.read_text(encoding='utf-8')}")
w.cleanup()

# F2: eval verdict editable; fingerprint unchanged; truth 6 passes without resolution
w = world(); root = w.root
prop, path = w.propose(); gate.record_decision(root, prop["fingerprint"], "approve", "Prathamesh", T0, statement="s")
ok0, why0 = gate.check_release(root, path, T0 + timedelta(minutes=1))
p = json.loads(path.read_text(encoding="utf-8"))
for q in p["postings"]:
    if q["eval"]["verdict"] == "escalate": q["eval"]["verdict"] = "pass"
path.write_text(json.dumps(p), encoding="utf-8")
ok1, why1 = gate.check_release(root, path, T0 + timedelta(minutes=1))
say(2, f"before edit: {ok0} ({why0[:40]}); after editing escalate->pass in the proposal file: {ok1} ({why1}); fp recomputed equal: {gate.proposal_fp(p) == p['fingerprint']}; CODE_FILES={gate.CODE_FILES}")
w.cleanup()

# F3: refuse then approve; delete-revive; numbering collision
w = world(); root = w.root; prop, path = w.propose(); fp = prop["fingerprint"]; R = w.resolutions(prop)
gate.record_decision(root, fp, "refuse", "Prathamesh", T0, statement="no")
gate.record_decision(root, fp, "approve", "Prathamesh", T0, statement="yes", resolutions=R)
a = gate.check_release(root, path, T0 + timedelta(minutes=1))
w.cleanup()
w = world(); root = w.root; prop, path = w.propose(); fp = prop["fingerprint"]; R = w.resolutions(prop)
gate.record_decision(root, fp, "approve", "Prathamesh", T0, statement="yes", resolutions=R)
r2 = gate.record_decision(root, fp, "refuse", "Prathamesh", T0, statement="no")
b0 = gate.check_release(root, path, T0 + timedelta(minutes=1)); r2.unlink()
b1 = gate.check_release(root, path, T0 + timedelta(minutes=1))
gate.record_decision(root, fp, "refuse", "Prathamesh", T0, statement="no again")  # now 002 again
(root / "approvals" / f"{fp}.001.approve.json").unlink()
try:
    gate.record_decision(root, fp, "refuse", "Prathamesh", T0, statement="third"); c = "no error"
except Exception as e:
    c = type(e).__name__
say(3, f"refuse-then-approve releasable={a[0]}; approve,refuse: {b0[0]} -> delete refuse -> {b1[0]}; numbering after deleting 001: {c}")
w.cleanup()

# F4: defer_until not enforced
w = world(); root = w.root; prop, path = w.propose(); fp = prop["fingerprint"]
gate.record_decision(root, fp, "defer", "Prathamesh", T0, statement="wait", defer_until=(T0 + timedelta(hours=20)).isoformat())
gate.record_decision(root, fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="ok", resolutions=w.resolutions(prop))
d = gate.check_release(root, path, T0 + timedelta(minutes=2))
src = (D / "gate.py").read_text(encoding="utf-8")
say(4, f"approve 1 min after a defer until +20h: releasable={d[0]}; occurrences of 'defer_until' in check_release body: {src.split('def check_release')[1].split('def ')[0].count('defer_until')} (only in the message)")
w.cleanup()

# F5: E-auth sentences
for s in ["Candidates without U.S. citizenship cannot be considered.",
          "This position may require access to information protected under U.S. export control laws and is open to U.S. persons only.",
          "Applicants must be authorized to work in the U.S. without the need for current or future visa sponsorship."]:
    say(5, f"{eval_gate.e_auth(s)['verdict']:8} <- {s}")

# F6: any text resolves
w = world(); root = w.root; prop, path = w.propose()
gate.record_decision(root, prop["fingerprint"], "approve", "Prathamesh", T0, statement="s",
                     resolutions={p: "will ask DSO next week" for p in w.resolutions(prop)})
say(6, f"resolution 'will ask DSO next week' -> releasable={gate.check_release(root, path, T0 + timedelta(minutes=1))[0]}")
w.cleanup()

# F7: country codes; any office; X7 expectation text
say(7, f"_is_us('Berlin, DE')={eval_gate._is_us('Berlin, DE')}; e_loc(['Bengaluru, IN'])={eval_gate.e_loc(['Bengaluru, IN'])['verdict']}; "
       f"e_loc(['Hybrid','Austin, TX, United States','Lisbon, Portugal'])={eval_gate.e_loc(['Hybrid','Austin, TX, United States','Lisbon, Portugal'])['verdict']}")
x7 = [c for c in json.loads((D / "eval/EVAL-SET.json").read_text(encoding="utf-8"))["cases"] if c["x"] == "X7-P6"][0]
say(7, f"X7-P6 approved expectation: {x7['expected']}; build_proposal passes claimed_location? {'claimed_location' in src.split('def build_proposal')[1].split('def write_proposal')[0]}")

# F8: fixed name; archiving breaks verify; verify does not check approvals
w = world(); root = w.root; prop, path = w.propose(); gate.record_decision(root, prop["fingerprint"], "approve", "Prathamesh", T0, statement="s", resolutions=w.resolutions(prop))
gate.release(root, path, T0 + timedelta(minutes=1))
m = json.loads((root / w.manifest).read_text(encoding="utf-8")); m["captured_at"] = (T0 + timedelta(hours=1)).isoformat()
(root / "raw/2026-12-13/capture.r2.json").write_text(json.dumps(m), encoding="utf-8")
p2 = gate.build_proposal(root, "raw/2026-12-13/capture.r2.json", {}, T0 + timedelta(hours=1)); path2 = gate.write_proposal(root, p2)
gate.record_decision(root, p2["fingerprint"], "approve", "Prathamesh", T0 + timedelta(hours=1), statement="day 2", resolutions=w.resolutions(p2))
e = gate.check_release(root, path2, T0 + timedelta(hours=1, minutes=1))
(root / "archive").mkdir(); shutil.move(str(root / "out/RELEASED-SHORTLIST.md"), root / "archive/RELEASED-SHORTLIST.md")
v = verify_release.scan(root)
w.cleanup()
t = Path(tempfile.mkdtemp()); (t / "out").mkdir()
(t / "out/RELEASED-SHORTLIST.md").write_text("- Fingerprint: `" + "f" * 64 + "`\n", encoding="utf-8")
(t / "out/releases.jsonl").write_text(json.dumps({"fingerprint": "f" * 64, "file": "out/RELEASED-SHORTLIST.md"}) + "\n", encoding="utf-8")
say(8, f"second-day proposal while day-1 file exists: {e}; after moving day-1 file to archive/: verify ok={v['ok']} missing={len(v['missing'])}; hand-written file+log with no approval: verify ok={verify_release.scan(t)['ok']}")
shutil.rmtree(t)

# F9: overflow order and re-propose
w = world(all_us=True); root = w.root
prop = gate.build_proposal(root, w.manifest, {}, T0)
try:
    gate.build_proposal(root, w.manifest, {}, T0); f9 = "no error"
except Exception as ex:
    f9 = type(ex).__name__
say(9, f"overflow={[o['p'] for o in prop['overflow']]} (SCOPE order, code: shown[ATTENTION:]); re-propose same capture -> {f9}")
w.cleanup()

# F10: naive captured_at
w = world(); root = w.root
m = json.loads((root / w.manifest).read_text(encoding="utf-8")); m["captured_at"] = "2026-12-13T16:00:00"
(root / w.manifest).write_text(json.dumps(m), encoding="utf-8")
prop, path = w.propose(); gate.record_decision(root, prop["fingerprint"], "approve", "Prathamesh", T0, statement="s", resolutions=w.resolutions(prop))
try:
    gate.check_release(root, path, T0 + timedelta(minutes=1)); f10 = "no error"
except Exception as ex:
    f10 = f"{type(ex).__name__}: {ex}"
rel = src.split("def release(")[1]
say(10, f"naive captured_at -> {f10}; release(): lock/acquire in body? {'lock' in rel.split('# ----')[0].lower()}")
w.cleanup()
