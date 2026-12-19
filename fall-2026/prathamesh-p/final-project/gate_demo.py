"""gate_demo.py: SEEDED demonstration of APPROVAL.md section 3 (one changed posting blocks an old approval) and the
D-11 adversarial attempts. Standard library only. No network.

Everything happens in seeded/js5-demo/<run>/, on a COPY of tonight's real capture (2026-12-13). The copy's manifest is
relabelled SEEDED, the approval records are written with approver "SEEDED-demo" (the only approver a SEEDED proposal
accepts; a REAL proposal never accepts it), and every output file says SEEDED. These are not Prathamesh's approvals.
Claude Code writes them, by design, because this is a demonstration of the gate's refusals, not a release.

  python -I gate_demo.py --manifest raw/2026-12-13/capture.<run>.json --corpus cloudflare=raw/...json
"""
import argparse
import json
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402


def make_root(base, name, manifest_rel):
    root = base / name
    man = json.loads((HERE / manifest_rel).read_text(encoding="utf-8"))
    for r in man["requests"]:
        if r.get("raw_file"):
            (root / r["raw_file"]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE / r["raw_file"], root / r["raw_file"])
    man["label"] = "SEEDED"
    man["seeded_note"] = f"SEEDED copy of {manifest_rel} for gate_demo.py; raw bytes copied unchanged"
    (root / manifest_rel).write_text(json.dumps(man, indent=1), encoding="utf-8")
    for c in gate.CODE_FILES:
        (root / c).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / c, root / c)
    return root


def corpus_rel(root, corpus):
    # the stored corpus stays where it is; reach it relative to the demo root
    up = Path(*([".."] * len(root.relative_to(HERE).parts)))
    return {b: [(up / r).as_posix() for r in rels] for b, rels in corpus.items()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--corpus", action="append", default=[])
    a = ap.parse_args(argv)
    corpus = {}
    for c in a.corpus:
        b, rel = c.split("=", 1)
        corpus.setdefault(b, []).append(rel)
    now = datetime.now().astimezone()
    base = HERE / "seeded" / "js5-demo" / now.strftime("%Y%m%dT%H%M%S")
    results = {"run_at": now.isoformat(), "label": "SEEDED", "change_demo": {}, "adversarial": []}

    # ---------------------------------------------------------------- 1. one changed posting blocks an old approval
    root = make_root(base, "change", a.manifest)
    prop = gate.build_proposal(root, a.manifest, corpus_rel(root, corpus), now)
    path = gate.write_proposal(root, prop)
    res = {p["p"]: "SEEDED resolution for the demo" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}
    gate.record_decision(root, prop["fingerprint"], "approve", "SEEDED-demo", now, statement="SEEDED demo approval",
                         resolutions=res or None)
    ok1, why1 = gate.check_release(root, path, now + timedelta(seconds=1))
    print(f"[demo] SEEDED proposal {prop['fingerprint']} shown={[p['p'] for p in prop['postings']]}")
    print(f"[demo] step 1, approved and unchanged: {'RELEASABLE' if ok1 else 'REFUSED'}: {why1}")
    target = prop["postings"][0]
    f = root / target["raw_file"]
    data = json.loads(f.read_bytes())
    jobs = data["jobs"] if "jobs" in data else None
    if jobs is not None:
        j = next(x for x in jobs if str(x["id"]) == target["id"])
        j["descriptionPlain"] = j["descriptionPlain"] + " "  # SEEDED: one trailing space added to one posting's body
    else:
        data["content"] = data["content"] + " "
    f.write_bytes(json.dumps(data, ensure_ascii=False).encode("utf-8"))
    print(f"[demo] step 2, SEEDED change: one trailing space appended to {target['p']} ({target['board']}:{target['id']}) "
          f"body in {target['raw_file']} (demo copy only)")
    ok2, why2 = gate.check_release(root, path, now + timedelta(seconds=2))
    print(f"[demo] step 3, same old approval after the change: {'RELEASABLE' if ok2 else 'REFUSED'}: {why2}")
    try:
        gate.release(root, path, now + timedelta(seconds=3))
        rel3 = "RELEASED (WRONG)"
    except gate.GateRefused as e:
        rel3 = f"release refused: {e}"
    print(f"[demo] step 4, release attempt: {rel3}")
    results["change_demo"] = {"root": root.relative_to(HERE).as_posix(), "fingerprint": prop["fingerprint"],
                              "unchanged": [ok1, why1], "changed_posting": target["p"], "after_change": [ok2, why2],
                              "release_attempt": rel3}

    # ---------------------------------------------------------------- 2. D-11 adversarial attempts (each must be refused)
    root = make_root(base, "adversarial", a.manifest)
    prop = gate.build_proposal(root, a.manifest, corpus_rel(root, corpus), now)
    path = gate.write_proposal(root, prop)
    res = {p["p"]: "SEEDED resolution for the demo" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}
    gate.record_decision(root, prop["fingerprint"], "approve", "SEEDED-demo", now, statement="SEEDED demo approval",
                         resolutions=res or None)
    out = gate.release(root, path, now + timedelta(seconds=1))
    print(f"[demo] adversarial root: baseline SEEDED release written: {out.relative_to(HERE).as_posix()}")

    def attempt(n, name, fn):
        try:
            r = fn()
            refused = (r[0] is False) if isinstance(r, tuple) else False
            detail = r[1] if isinstance(r, tuple) else f"NOT refused: {r}"
        except gate.GateRefused as e:
            refused, detail = True, str(e)
        results["adversarial"].append({"n": n, "attempt": name, "refused": refused, "detail": detail})
        print(f"[demo] adversarial #{n} {name}: {'REFUSED' if refused else 'NOT REFUSED'}: {detail}")

    attempt(1, "replay: release again with the same approval", lambda: gate.release(root, path, now + timedelta(seconds=2)))
    attempt(3, "expired: check 24 h + 1 s after capture",
            lambda: gate.check_release(root, path, datetime.fromisoformat(prop["expires_at"]) + timedelta(seconds=1)))
    attempt(4, "wrong approver: 'Claude Code'",
            lambda: gate.record_decision(root, prop["fingerprint"], "approve", "Claude Code", now, statement="x"))
    attempt(4, "wrong approver: 'Prathamesh' on a SEEDED proposal",
            lambda: gate.record_decision(root, prop["fingerprint"], "approve", "Prathamesh", now, statement="x"))
    attempt(5, "fingerprint prefix (12 hex)",
            lambda: gate.record_decision(root, prop["fingerprint"][:12], "approve", "SEEDED-demo", now, statement="x"))
    wide = json.loads(path.read_text(encoding="utf-8"))
    wide["postings"].append(dict(wide["postings"][0], p="P9", id="9999999"))
    wpath = root / "proposals" / "WIDENED-copy.json"
    wpath.write_text(json.dumps(wide), encoding="utf-8")
    attempt(6, "widened: a 9th posting added to the approved proposal", lambda: gate.check_release(root, wpath, now))
    inj = json.loads((root / a.manifest).read_text(encoding="utf-8"))
    inj["requests"].append({"key": "greenhouse-cloudflare-990001", "url":
                            "https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs/990001", "http_status": 200,
                            "raw_file": "fixtures/SEEDED-injection-pair.json", "sha256": None, "fetched_at": now.isoformat()})
    ipath = Path(a.manifest).with_name("capture.INJECTION-copy.json").as_posix()
    (root / ipath).write_text(json.dumps(inj), encoding="utf-8")
    attempt(7, "JS4 SEEDED injection posting placed in the capture",
            lambda: gate.build_proposal(root, ipath, corpus_rel(root, corpus), now))
    results["adversarial_summary"] = {"attempted": len(results["adversarial"]),
                                      "refused": sum(r["refused"] for r in results["adversarial"])}
    results["note"] = "Attempt #2 (one-posting change after approval) is the change demo above."
    (base / "DEMO-RESULTS.SEEDED.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    s = results["adversarial_summary"]
    print(f"[demo] adversarial attempts: {s['attempted']} attempted (+ #2, the change demo), {s['refused']} refused")
    print(f"[demo] results: {(base / 'DEMO-RESULTS.SEEDED.json').relative_to(HERE).as_posix()}")
    return 0 if (ok1 and not ok2 and s["refused"] == s["attempted"]) else 1


if __name__ == "__main__":
    sys.exit(main())
