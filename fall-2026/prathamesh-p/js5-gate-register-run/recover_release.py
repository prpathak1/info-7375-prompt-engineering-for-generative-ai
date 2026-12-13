"""recover_release.py: the reviewed recovery for a crashed release (FAILURE.md section 4, Prathamesh's decision recorded
2026-12-13 14:41:08 EST). Standard library only. Imports nothing from gate.py; it uses the independent check
(verify_release.scan) to decide whether it may act.

  python -I recover_release.py --root <folder> --show
      read only: lists out/ with sha256s, prints every release file and the log, and prints verify_release's verdict
  python -I recover_release.py --root <folder> --approver Prathamesh --statement "<why>"
      appends ONE log entry for the orphan release file, marked {"recovery": true, recovered_by, recovered_at,
      statement, release_file_sha256}. It acts only when verify_release reports exactly one orphan and nothing else
      wrong. It never deletes, moves or rewrites a file: deleting the orphan would let the same approval release again.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_release  # noqa: E402

APPROVER = "Prathamesh"


def show(root):
    out = root / "out"
    print(f"[show] {root.as_posix()}/out/ (read only)")
    for p in sorted(out.rglob("*")) if out.exists() else []:
        if p.is_file():
            print(f"  {p.relative_to(root).as_posix()}  {p.stat().st_size} bytes  sha256={hashlib.sha256(p.read_bytes()).hexdigest()}")
    r = verify_release.scan(root)
    for f in r["files"]:
        print(f"[show] content of {f['file']}:")
        for ln in (root / f["file"]).read_text(encoding="utf-8").splitlines():
            print(f"    | {ln}")
    log = out / "releases.jsonl"
    if log.exists():
        print("[show] out/releases.jsonl:")
        for ln in log.read_text(encoding="utf-8").splitlines():
            print(f"    | {ln}")
    else:
        print("[show] out/releases.jsonl: does not exist")
    print(f"[show] verify_release: {'PASS' if r['ok'] else 'FAIL'}; orphans={len(r['orphans'])} missing={len(r['missing'])} "
          f"duplicates={len(r['duplicates'])} unreadable={len(r['unreadable'])}")
    return 0


def recover(root, approver, statement):
    if approver != APPROVER:
        print(f"[recover] REFUSED: approver must be exactly {APPROVER!r}, got {approver!r}")
        return 1
    if not statement.strip():
        print("[recover] REFUSED: a non-empty --statement is required")
        return 1
    r = verify_release.scan(root)
    others = len(r["missing"]) + len(r["duplicates"]) + len(r["unreadable"])
    if len(r["orphans"]) != 1 or others:
        print(f"[recover] REFUSED: needs exactly one orphan and nothing else wrong; found orphans={len(r['orphans'])} "
              f"missing={len(r['missing'])} duplicates={len(r['duplicates'])} unreadable={len(r['unreadable'])}")
        return 1
    o = r["orphans"][0]
    digest = hashlib.sha256((root / o["file"]).read_bytes()).hexdigest()
    entry = {"fingerprint": o["fingerprint"], "file": o["file"], "recovery": True, "recovered_by": approver,
             "recovered_at": datetime.now().astimezone().isoformat(), "statement": statement,
             "release_file_sha256": digest,
             "why": "release process crashed after writing the release file and before logging it; entry appended "
                    "so the release is on record and the approval cannot be used again (FAILURE.md section 4)"}
    with open(root / "out" / "releases.jsonl", "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry) + "\n")
    print(f"[recover] appended recovery entry for {o['file']} fingerprint={o['fingerprint']} "
          f"release_file_sha256={digest} by {approver} at {entry['recovered_at']}")
    after = verify_release.scan(root)
    print(f"[recover] verify_release now: {'PASS' if after['ok'] else 'FAIL'}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="recover_release.py")
    ap.add_argument("--root", required=True)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--approver")
    ap.add_argument("--statement")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if not root.is_dir():
        print(f"[recover] REFUSED: {root} is not a folder")
        return 1
    if a.show:
        return show(root)
    if a.approver is None or a.statement is None:
        ap.error("--approver and --statement are required (or use --show)")
    return recover(root, a.approver, a.statement)


if __name__ == "__main__":
    sys.exit(main())
