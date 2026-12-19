"""trigger_ledger_deletion.py: the SEEDED controlled failure (FAILURE.md, sheet E2, approved 2026-12-19 15:01:14).

    python -I trigger_ledger_deletion.py

Premortem (FAILURE.md section 1, 14:51:26): after fix 3, deleting the NEWEST decision record leaves a shorter hash
chain that still verifies, so deleting the latest refusal silently revives the approval before it.

Steps, all inside seeded/final-demo/<time>/ledger/ (SEEDED; nothing outside that folder is written except nothing):
  1. copy the code, the fictional persona and the REAL 2026-12-13 capture files into the SEEDED root; the manifest
     copy is relabelled SEEDED and its captured_at is set to now (otherwise truth 4 "expired" would mask the result);
  2. propose (label SEEDED); approve as SEEDED-demo (with a SEEDED resolution for each escalation); refuse as
     SEEDED-demo, both through agent.decide, so runs/decisions.jsonl anchors both;
  3. gate check (expected: refused, "a refusal is final"); verify_ledger (expected PASS);
  4. TRIGGER: delete the newest record (the refusal);
  5. gate check (PREDICTED: releasable); verify_ledger (PREDICTED: FAIL, MISSING).
It never releases. Results: seeded/final-demo/<time>/TRIGGER-RESULTS.SEEDED.json.
"""
import importlib.util
import json
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = "raw/2026-12-13/capture.20261213T142716-3c2130.json"
CORPUS = {"cloudflare": ["raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json"]}


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    gate, agent, vl = _load("gate"), _load("agent"), _load("verify_ledger")
    now = datetime.now().astimezone()
    stamp = now.strftime("%Y%m%dT%H%M%S")
    base = HERE / "seeded" / "final-demo" / stamp
    root = base / "ledger"
    man = json.loads((HERE / MANIFEST).read_text(encoding="utf-8"))
    files = list(gate.CODE_FILES) + [r["raw_file"] for r in man["requests"] if r.get("raw_file")] + CORPUS["cloudflare"]
    for rel in files:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / rel, root / rel)
    man.update(label="SEEDED", captured_at=now.isoformat(),
               seeded_note=f"SEEDED copy of {MANIFEST}; captured_at set to the trigger time so truth 4 does not mask the result")
    (root / MANIFEST).write_text(json.dumps(man, indent=1), encoding="utf-8")
    log = []

    def say(step, **kw):
        kw = {"step": step, "at": datetime.now().astimezone().isoformat(), **kw}
        log.append(kw)
        print(json.dumps(kw, ensure_ascii=False))

    prop = gate.build_proposal(root, MANIFEST, CORPUS, now, label="SEEDED")
    path = gate.write_proposal(root, prop)
    fp = prop["fingerprint"]
    say("propose", fingerprint=fp, shown={p["p"]: p["eval"]["verdict"] for p in prop["postings"]})
    res = {p["p"]: "SEEDED: no human resolution (demo approver)" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}
    a1 = agent.decide(root, fp, "approve", "SEEDED-demo", now + timedelta(seconds=1),
                      statement="SEEDED demo approval, not a human", resolutions=res or None)
    r2 = agent.decide(root, fp, "refuse", "SEEDED-demo", now + timedelta(seconds=2), statement="SEEDED demo refusal")
    say("decide", records=[a1.name, r2.name])
    t = now + timedelta(minutes=1)
    ok, why = gate.check_release(root, path, t)
    v = vl.scan(root)
    say("before_trigger", gate_releasable=ok, gate_reason=why, verify_ledger_ok=v["ok"], verify_problems=v["problems"])
    r2.unlink()
    say("TRIGGER", deleted=f"approvals/{r2.name}", note="the newest record (the refusal) deleted by hand")
    ok2, why2 = gate.check_release(root, path, t)
    v2 = vl.scan(root)
    say("after_trigger", gate_releasable=ok2, gate_reason=why2, verify_ledger_ok=v2["ok"], verify_problems=v2["problems"])
    predicted = {"gate_releasable": True, "verify_ledger_ok": False}
    observed = {"gate_releasable": ok2, "verify_ledger_ok": v2["ok"]}
    out = {"label": "SEEDED", "premortem": "FAILURE.md section 1, recorded 2026-12-19 14:51:26 EST",
           "root": root.relative_to(HERE).as_posix(), "fingerprint": fp, "predicted": predicted, "observed": observed,
           "prediction_held": predicted == observed, "log": log}
    (base / "TRIGGER-RESULTS.SEEDED.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[trigger] prediction held: {predicted == observed}  results: {(base / 'TRIGGER-RESULTS.SEEDED.json').relative_to(HERE).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
