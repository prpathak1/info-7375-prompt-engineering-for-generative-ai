"""verify_release.py: the independent check of the controlled failure (FAILURE.md section 1, Prathamesh's prediction recorded
2026-12-13 14:35:16 EST). Standard library only.

It imports NOTHING from gate.py, gate_demo.py, eval_gate.py or capture.py (enforced by a test). It does not trust the
gate's own answer. It reads two things from disk and compares them:
  - the release files: out/RELEASED-SHORTLIST.md and out/SEEDED-RELEASED-SHORTLIST.*.md, each naming its fingerprint;
  - the release log: out/releases.jsonl, one JSON object per line.
FAIL when a release file has no log entry (orphan), a log entry has no file (missing), one fingerprint is logged more
than once (single use broken), or a file or line cannot be read.

  python -I verify_release.py [--root <folder>]       exit 0 PASS, 1 FAIL
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FP_IN_FILE = re.compile(r"Fingerprint: `([0-9a-f]{64})`")
PATTERNS = ("RELEASED-SHORTLIST.md", "SEEDED-RELEASED-SHORTLIST.*.md")


def scan(root):
    root = Path(root)
    out = root / "out"
    files, log, unreadable = [], [], []
    for pat in PATTERNS:
        for p in sorted(out.glob(pat)):
            m = FP_IN_FILE.search(p.read_text(encoding="utf-8", errors="replace"))
            rel = p.relative_to(root).as_posix()
            if m:
                files.append({"file": rel, "fingerprint": m.group(1)})
            else:
                unreadable.append({"file": rel, "why": "no 'Fingerprint: `<64 hex>`' line"})
    lp = out / "releases.jsonl"
    if lp.exists():
        for n, line in enumerate(lp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not line.strip():
                continue
            try:
                e = json.loads(line)
                log.append({"line": n, "fingerprint": e["fingerprint"], "file": e.get("file")})
            except (ValueError, KeyError, TypeError) as ex:
                unreadable.append({"file": f"out/releases.jsonl:{n}", "why": type(ex).__name__})
    logged = {(e["fingerprint"], e["file"]) for e in log}
    on_disk = {(f["fingerprint"], f["file"]) for f in files}
    orphans = [f for f in files if (f["fingerprint"], f["file"]) not in logged]
    missing = [e for e in log if (e["fingerprint"], e["file"]) not in on_disk]
    duplicates = sorted(fp for fp, n in Counter(e["fingerprint"] for e in log).items() if n > 1)
    return {"root": root.as_posix(), "files": files, "log": log, "orphans": orphans, "missing": missing,
            "duplicates": duplicates, "unreadable": unreadable,
            "ok": not (orphans or missing or duplicates or unreadable)}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="verify_release.py")
    ap.add_argument("--root", default=str(HERE))
    a = ap.parse_args(argv)
    r = scan(a.root)
    print(f"[verify_release] root={Path(a.root).name} release_files={len(r['files'])} log_entries={len(r['log'])}")
    for o in r["orphans"]:
        print(f"  ORPHAN   release file with no matching log entry: {o['file']} fingerprint={o['fingerprint']}")
    for m in r["missing"]:
        print(f"  MISSING  log line {m['line']} names {m['file']} fingerprint={m['fingerprint']}, but that release file is not on disk")
    for d in r["duplicates"]:
        print(f"  DUPLICATE fingerprint {d} is logged as released more than once (single use broken)")
    for u in r["unreadable"]:
        print(f"  UNREADABLE {u['file']}: {u['why']}")
    print(f"[verify_release] {'PASS' if r['ok'] else 'FAIL'}")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
