"""verify_ledger.py: the INDEPENDENT check for the decision ledger (FAILURE.md, sheet E1, approved 2026-12-19 15:01:14).

    python -I verify_ledger.py [--root DIR]

It loads no code of the gate or of the agent (gate.py, agent.py): it reads files only, with its own few lines of parsing, so a bug in the
gate cannot hide itself here. It compares three things on disk:

  approvals/<fp>.<nnn>.<decision>.json   the decision records (what gate.check_release reads)
  runs/decisions.jsonl                   the anchor: one line per decision made through agent.py (append-only)
  out/releases.jsonl                     the release log

Problems reported (any one makes the result FAIL, exit 1):
  MISSING     an anchored record is not on disk (deleted)
  CHANGED     a record on disk no longer has the SHA-256 the anchor recorded (edited)
  UNANCHORED  a record on disk has no anchor line (made outside agent.py, or the anchor was cut)
  RELEASE     a release names a record that is missing, unanchored or not an approval, or follows an anchored refusal
A MISSING/CHANGED record is reported as a NOTE (RECOVERED), not a problem, only when runs/ledger-recoveries.jsonl
names it with the anchored sha256 AND a later anchor line for the same file matches what is on disk now.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REC = re.compile(r"^([0-9a-f]{64})\.(\d{3})\.(approve|refuse|defer|escalate)\.json$")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _jsonl(p: Path):
    if not p.exists():
        return []
    out = []
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                out.append(json.loads(line))
            except ValueError:
                out.append({"_unreadable": n})
    return out


def scan(root) -> dict:
    root = Path(root)
    problems = []
    on_disk = {}
    d = root / "approvals"
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        m = _REC.match(f.name)
        if m:
            on_disk[f.name] = {"fp": m.group(1), "seq": int(m.group(2)), "decision": m.group(3), "sha256": _sha(f)}
    anchors = _jsonl(root / "runs" / "decisions.jsonl")
    reviewed = {(r.get("lost_record"), r.get("lost_sha256")): r for r in _jsonl(root / "runs" / "ledger-recoveries.jsonl")}
    notes = []
    anchored = {}
    for i, a in enumerate(anchors):
        if "_unreadable" in a:
            problems.append(f"ANCHOR runs/decisions.jsonl line {a['_unreadable']} is unreadable")
            continue
        name = a.get("record_file")
        anchored[name] = a
        rv = reviewed.get((name, a.get("record_sha256")))
        restored = name in on_disk and any(b.get("record_file") == name and b.get("record_sha256") == on_disk[name]["sha256"]
                                           for b in anchors[i + 1:])
        if rv and restored and (name not in on_disk or on_disk[name]["sha256"] != a.get("record_sha256")):
            notes.append(f"RECOVERED {name}: the anchored record (sha256 {str(a.get('record_sha256'))[:12]}...) was lost; "
                         f"restored as {rv.get('restored_decision')} after review by {rv.get('reviewer')} at {rv.get('at')}")
            continue
        if name not in on_disk:
            problems.append(f"MISSING {name}: anchored ({a.get('decision')} by {a.get('approver')} at "
                            f"{a.get('recorded_at')}) but not in approvals/")
        elif on_disk[name]["sha256"] != a.get("record_sha256"):
            problems.append(f"CHANGED {name}: sha256 on disk {on_disk[name]['sha256'][:12]}... != anchored "
                            f"{str(a.get('record_sha256'))[:12]}...")
    for name in on_disk:
        if name not in anchored:
            problems.append(f"UNANCHORED {name}: on disk with no line in runs/decisions.jsonl")
    for r in _jsonl(root / "out" / "releases.jsonl"):
        if "_unreadable" in r:
            problems.append(f"RELEASE out/releases.jsonl line {r['_unreadable']} is unreadable")
            continue
        rec, fp = r.get("record"), r.get("fingerprint")
        a = anchored.get(rec)
        if rec not in on_disk or a is None or a.get("decision") != "approve":
            problems.append(f"RELEASE {fp}: names record {rec}, which is missing, unanchored or not an approval")
        refusals = [x for x in anchors if x.get("fingerprint") == fp and x.get("decision") == "refuse"]
        if refusals:
            problems.append(f"RELEASE {fp}: released although {refusals[0].get('record_file')} refused it (anchored)")
    per_fp = {}
    for a in anchors:
        if "fingerprint" in a:
            per_fp.setdefault(a["fingerprint"], {"anchored": 0, "on_disk": 0})["anchored"] += 1
    for v in on_disk.values():
        per_fp.setdefault(v["fp"], {"anchored": 0, "on_disk": 0})["on_disk"] += 1
    return {"ok": not problems, "problems": problems, "notes": notes, "per_fingerprint": per_fp,
            "records_on_disk": len(on_disk), "anchor_lines": len(anchors)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE))
    a = ap.parse_args(argv)
    res = scan(a.root)
    print(f"[verify_ledger] root={Path(a.root).name} records_on_disk={res['records_on_disk']} anchor_lines={res['anchor_lines']}")
    for fp, c in sorted(res["per_fingerprint"].items()):
        print(f"  {fp[:12]}...  anchored={c['anchored']} on_disk={c['on_disk']}")
    for p in res["problems"]:
        print(f"  {p}")
    for n in res["notes"]:
        print(f"  NOTE {n}")
    print(f"[verify_ledger] {'PASS' if res['ok'] else 'FAIL'}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
