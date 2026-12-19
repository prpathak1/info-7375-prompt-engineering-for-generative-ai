"""trigger_release_crash.py: the deliberate trigger for Prathamesh's controlled-failure prediction (FAILURE.md section 1,
recorded 2026-12-13 14:35:16 EST, option 1). Standard library only. No network. SEEDED demo root only.

1. Builds a fresh SEEDED root (a copy of tonight's real capture, relabelled SEEDED) under seeded/js5-demo/<run>/crash/,
   makes the proposal, and records an approval as approver "SEEDED-demo" (not Prathamesh; a REAL proposal refuses it).
2. Runs gate.release in a CHILD process. The child wraps gate._new_file: right after the release file is written, the
   child calls os._exit(9). That kills it before gate.release appends to out/releases.jsonl. This is the simulated crash.
   (os._exit skips every cleanup handler, like a kill; the same method as the JS4 trigger.)
3. After the crash, in the parent: lists out/ with sha256s, prints the release file and the log, runs the independent
   check (verify_release.py, as a separate process), runs gate.check_release, and attempts a second release with the same
   approval. Every outcome is recorded as observed. Nothing is repaired.

  python -I trigger_release_crash.py --manifest raw/2026-12-13/capture.<run>.json --corpus cloudflare=raw/...json
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402
import gate_demo  # noqa: E402


def child(root, proposal, now_iso):
    real_new_file = gate._new_file

    def crashing_new_file(r, rel, text):
        p = real_new_file(r, rel, text)
        if "RELEASED-SHORTLIST" in Path(rel).name:
            print(f"[child] wrote {rel}; os._exit(9) now, before out/releases.jsonl is appended", flush=True)
            os._exit(9)
        return p

    gate._new_file = crashing_new_file
    gate.release(Path(root), Path(proposal), datetime.fromisoformat(now_iso))
    print("[child] release returned normally (the crash did NOT happen)", flush=True)
    return 0


def disk_state(root):
    out = Path(root) / "out"
    rows = []
    for p in sorted(out.rglob("*")) if out.exists() else []:
        if p.is_file():
            rows.append({"file": p.relative_to(root).as_posix(), "bytes": p.stat().st_size,
                         "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    log = out / "releases.jsonl"
    return {"out_files": rows, "releases_jsonl_exists": log.exists(),
            "releases_jsonl": log.read_text(encoding="utf-8") if log.exists() else None}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--corpus", action="append", default=[])
    ap.add_argument("--child", nargs=3, metavar=("ROOT", "PROPOSAL", "NOW"))
    a = ap.parse_args(argv)
    if a.child:
        return child(*a.child)
    corpus = {}
    for c in a.corpus:
        b, rel = c.split("=", 1)
        corpus.setdefault(b, []).append(rel)
    now = datetime.now().astimezone()
    base = HERE / "seeded" / "js5-demo" / now.strftime("%Y%m%dT%H%M%S")
    root = gate_demo.make_root(base, "crash", a.manifest)
    prop = gate.build_proposal(root, a.manifest, gate_demo.corpus_rel(root, corpus), now)
    path = gate.write_proposal(root, prop)
    res = {p["p"]: "SEEDED resolution for the demo" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}
    gate.record_decision(root, prop["fingerprint"], "approve", "SEEDED-demo", now, statement="SEEDED approval for the crash trigger",
                         resolutions=res or None)
    rel_root = root.relative_to(HERE).as_posix()
    R = {"run_at": now.isoformat(), "label": "SEEDED", "root": rel_root, "fingerprint": prop["fingerprint"]}
    print(f"[trigger] SEEDED root {rel_root}; proposal {prop['fingerprint']}; approval by SEEDED-demo recorded")

    vr = lambda: subprocess.run([sys.executable, "-I", str(HERE / "verify_release.py"), "--root", str(root)],
                                capture_output=True, text=True)
    b = vr()
    ok0, why0 = gate.check_release(root, path, now + timedelta(seconds=1))
    print(f"[trigger] BEFORE: verify_release exit={b.returncode} | gate.check_release: {'RELEASABLE' if ok0 else 'REFUSED'}: {why0}")
    R["before"] = {"verify_release_exit": b.returncode, "verify_release_out": b.stdout, "check": [ok0, why0],
                   "disk": disk_state(root)}

    t_release = now + timedelta(seconds=2)
    c = subprocess.run([sys.executable, "-I", str(HERE / "trigger_release_crash.py"), "--child", str(root), str(path),
                        t_release.isoformat()], capture_output=True, text=True)
    print(f"[trigger] CHILD release exit code={c.returncode}")
    print("".join("  " + ln + "\n" for ln in (c.stdout + c.stderr).splitlines()), end="")
    R["child"] = {"exit": c.returncode, "stdout": c.stdout, "stderr": c.stderr}

    st = disk_state(root)
    R["after_crash_disk"] = st
    print("[trigger] AFTER CRASH, on disk under out/:")
    for f in st["out_files"]:
        print(f"  {f['file']}  {f['bytes']} bytes  sha256={f['sha256']}")
    print(f"  out/releases.jsonl exists: {st['releases_jsonl_exists']}")
    if st["releases_jsonl_exists"]:
        print("  out/releases.jsonl content:\n" + "".join("    " + ln + "\n" for ln in st["releases_jsonl"].splitlines()), end="")
    rel_files = [f for f in st["out_files"] if "RELEASED-SHORTLIST" in f["file"]]
    for f in rel_files:
        print(f"[trigger] content of {f['file']}:")
        print("".join("    | " + ln + "\n" for ln in (root / f["file"]).read_text(encoding="utf-8").splitlines()), end="")

    v = vr()
    print(f"[trigger] INDEPENDENT CHECK verify_release.py exit={v.returncode}:")
    print("".join("  " + ln + "\n" for ln in v.stdout.splitlines()), end="")
    R["verify_release_after"] = {"exit": v.returncode, "out": v.stdout}

    ok1, why1 = gate.check_release(root, path, now + timedelta(seconds=3))
    print(f"[trigger] gate.check_release after the crash: {'RELEASABLE' if ok1 else 'REFUSED'}: {why1}")
    R["check_after_crash"] = [ok1, why1]

    try:
        o = gate.release(root, path, now + timedelta(seconds=4))
        second = {"outcome": "released", "detail": o.relative_to(HERE).as_posix()}
    except gate.GateRefused as e:
        second = {"outcome": "GateRefused", "detail": str(e)}
    except Exception as e:  # noqa: BLE001  recorded as observed, not hidden
        second = {"outcome": type(e).__name__, "detail": str(e)}
    print(f"[trigger] SECOND release with the same approval: {second['outcome']}: {second['detail']}")
    R["second_release"] = second

    st2 = disk_state(root)
    R["final_disk"] = st2
    R["disk_changed_by_second_attempt"] = st2 != st
    print(f"[trigger] disk under out/ changed by the second attempt: {st2 != st}")
    v2 = vr()
    R["verify_release_final"] = {"exit": v2.returncode, "out": v2.stdout}
    print(f"[trigger] verify_release.py final exit={v2.returncode}")
    (base / "TRIGGER-RESULTS.SEEDED.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    print(f"[trigger] results: {(base / 'TRIGGER-RESULTS.SEEDED.json').relative_to(HERE).as_posix()}")
    print("[trigger] STOP: nothing repaired. Recovery is Prathamesh's decision.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
