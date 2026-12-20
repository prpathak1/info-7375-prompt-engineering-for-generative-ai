"""Read-only reproduction of the 10 findings of review 20261219T153212, in temporary SYNTHETIC worlds. Fixes nothing.

  python -I review/verify_findings.py

Writes nothing in this folder: every world is a temp dir (tests/test_gate.World) and is deleted afterwards.
"""
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

D = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D))
sys.path.insert(0, str(D / "tests"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load("gate", D / "gate.py")
eg = _load("eval_gate", D / "eval_gate.py")
agent = _load("agent", D / "agent.py")
vl = _load("verify_ledger", D / "verify_ledger.py")
tg = _load("test_gate", D / "tests" / "test_gate.py")
eg_js5 = _load("eval_gate_js5", D / "vendor" / "js5-gate-register-run" / "eval_gate.py")  # vendored JS5 copy (finding 6)
T0 = tg.T0
L = T0 + timedelta(minutes=10)


def say(n, msg):
    print(f"F{n}: {msg}")


def world():
    return tg.World()


# F1: delete newest refusal, then record a new decision with the same seq
w = world(); r = w.root
prop, path = w.propose(); fp = prop["fingerprint"]
w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=w.resolutions(prop))
r2 = gate.record_decision(r, fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
r2.unlink()
before = gate.check_release(r, path, L)
gate.record_decision(r, fp, "approve", "Prathamesh", T0 + timedelta(minutes=3), statement="ok", resolutions=w.resolutions(prop))
after = gate.check_release(r, path, L)
say(1, f"after deleting 002.refuse: releasable={before[0]} ({before[1][:60]}); after a new 002.approve: releasable={after[0]} ({after[1][:40]})")
w.cleanup()

# F2: edit the newest record's content refuse -> approve
w = world(); r = w.root
prop, path = w.propose(); fp = prop["fingerprint"]
w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=w.resolutions(prop))
r2 = gate.record_decision(r, fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
d = json.loads(r2.read_text(encoding="utf-8")); d["decision"] = "approve"; d["resolutions"] = w.resolutions(prop)
r2.write_text(json.dumps(d, indent=1), encoding="utf-8")
res = gate.check_release(r, path, L)
say(2, f"002.refuse.json edited to decision=approve: releasable={res[0]} ({res[1][:40]}); verify_ledger ok={vl.scan(r)['ok']} (no anchor in this world)")
w.cleanup()

# F3: a budget-exhausted capture replayed into a proposal
src = world()
root = Path(tempfile.mkdtemp(prefix="vf3_"))
man = json.loads((src.root / src.manifest).read_text(encoding="utf-8"))
resp = {q["url"]: (q["http_status"], (src.root / q["raw_file"]).read_bytes()) for q in man["requests"]}


class R:
    def __init__(self, s, b):
        self.status, self.body = s, b


for rel in gate.CODE_FILES:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(D / rel, root / rel)
a = agent.run(root, transport=lambda u, t: R(*resp[u]), now=T0, run_id="b2", max_requests=2)
b = agent.run(root, now=T0, run_id="rp", replay=a["manifest"])
m2 = json.loads((root / a["manifest"]).read_text(encoding="utf-8"))
say(3, f"run with max_requests=2 -> {a['status']} (manifest complete={m2.get('complete')}); replay of that manifest -> {b['status']}, proposal={b['proposal'] is not None}")
src.cleanup(); shutil.rmtree(root, ignore_errors=True)

# F4A: a SEEDED-labelled proposal file in a REAL root, approved by SEEDED-demo
w = world(); r = w.root
prop, path = w.propose()
p2 = dict(prop); p2["label"] = "SEEDED"; p2["fingerprint"] = gate.proposal_fp(p2)
(r / "proposals" / f"{p2['fingerprint']}.json").write_text(json.dumps(p2), encoding="utf-8")
try:
    gate.record_decision(r, p2["fingerprint"], "approve", "SEEDED-demo", T0 + timedelta(minutes=1), statement="no human",
                         resolutions=w.resolutions(p2))
    ra = gate.check_release(r, r / "proposals" / f"{p2['fingerprint']}.json", L)
    ra = f"SEEDED-demo approval accepted; releasable={ra[0]} ({ra[1][:30]})"
except gate.GateRefused as e:
    ra = f"refused: {e}"
# F4B: P6 verdict edited escalate -> pass, fingerprint recomputed, approved without resolutions
p3 = json.loads(path.read_text(encoding="utf-8"))
for q in p3["postings"]:
    if q["eval"]["verdict"] == "escalate":
        q["eval"]["verdict"] = "pass"
p3["fingerprint"] = gate.proposal_fp(p3)
(r / "proposals" / f"{p3['fingerprint']}.json").write_text(json.dumps(p3), encoding="utf-8")
gate.record_decision(r, p3["fingerprint"], "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="ok")
rb = gate.check_release(r, r / "proposals" / f"{p3['fingerprint']}.json", L)
say(4, f"A: {ra}. B: verdict edited + fp recomputed, approved with no resolution: releasable={rb[0]} ({rb[1][:30]})")
w.cleanup()

# F5: the commented-out phrases
for s in ["Cloudflare will not sponsor work visas for this role.", "We are unable to sponsor H-1B visas."]:
    say(5, f"final={eg.e_auth(s)['verdict']:8} js5={eg_js5.e_auth(s)['verdict']:8} <- {s}")
line = [l for l in (D / "eval_gate.py").read_text(encoding="utf-8").splitlines() if "fix 5" in l and "#" in l][0]
say(5, f"source line: {line.strip()[:150]}")

# F6: clearing out/ removes single use and the gate log
w = world(); r = w.root
prop, path = w.propose(); fp = prop["fingerprint"]
w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=w.resolutions(prop))
gate.release(r, path, T0 + timedelta(minutes=5))
shutil.rmtree(r / "out")
again = gate.check_release(r, path, T0 + timedelta(minutes=6))
say(6, f"after one release, out/ removed ('archived'): releasable again={again[0]} ({again[1][:30]})")
w.cleanup()

# F7: Georgia the country
say(7, f"e_loc(['Tbilisi, Georgia'])={eg.e_loc(['Tbilisi, Georgia'])['verdict']}; e_loc(['Georgia'])={eg.e_loc(['Georgia'])['verdict']}")

# F8: offers and benign export-control sentences
for s in ["We welcome applicants with or without visa sponsorship needs.", "Build tooling for export control compliance.",
          "There is no relocation and U.S. citizenship is required."]:
    say(8, f"final={eg.e_auth(s)['verdict']:8} js5={eg_js5.e_auth(s)['verdict']:8} <- {s}")

# F9: defer_until not validated
w = world(); r = w.root
prop, path = w.propose(); fp = prop["fingerprint"]
gate.record_decision(r, fp, "defer", "Prathamesh", T0, statement="later", defer_until="2026-12-20T09:00")
try:
    out9 = gate.check_release(r, path, L); out9 = f"returned {out9[0]}"
except Exception as e:  # noqa: BLE001
    out9 = f"{type(e).__name__}: {e}"
w.cleanup()
w = world(); r = w.root
prop, path = w.propose(); fp = prop["fingerprint"]
gate.record_decision(r, fp, "defer", "Prathamesh", T0, statement="past", defer_until="2000-01-01T00:00:00-05:00")
gate.record_decision(r, fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="ok", resolutions=w.resolutions(prop))
p9 = gate.check_release(r, path, L)
say(9, f"naive defer_until -> check: {out9}; a defer to the year 2000 was accepted and then approved: releasable={p9[0]}")
w.cleanup()

# F10: code-level claims
src_a = (D / "agent.py").read_text(encoding="utf-8")
src_g = (D / "gate.py").read_text(encoding="utf-8")
say(10, f"agent.py checks earlier runs of the day? {'awaiting_human.json' in src_a and 'glob' in src_a.split('def run(')[1].split('def ')[0]}; "
        f"PAUSE checked only in pause_check step: {src_a.count('PAUSE')} mentions, re-check before propose? {'PAUSE' in src_a.split('elif state == \"propose\"')[1].split('state = \"stop\"')[0]}; "
        f"CLI clamps --max-requests to 6? {'min(' in src_a}; gate docstring still names filter.py: {'filter.py' in src_g.split(chr(10)*2)[0] or bool(re.search(r'truth 7.*filter', src_g))}")
