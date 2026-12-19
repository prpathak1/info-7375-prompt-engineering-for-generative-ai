"""gate.py: the human approval gate of APPROVAL.md (D-0..D-12 APPROVED by Prathamesh 2026-12-13 14:17:07 EST).
Standard library only.

The gate guards one action: writing out/RELEASED-SHORTLIST.md (D-0). The agent never applies, emails, messages or logs in.

  python -I gate.py propose --manifest raw/<day>/capture.<run>.json [--corpus cloudflare=raw/...json ...]
  python -I gate.py show      --proposal proposals/<fp>.json
  python -I gate.py approve   --fingerprint <64 hex> --approver Prathamesh --statement "..." [--resolve P4="..."]
  python -I gate.py refuse    --fingerprint <64 hex> --approver Prathamesh --statement "..."
  python -I gate.py defer     --fingerprint <64 hex> --approver Prathamesh --statement "..." --defer-until <ISO time>
  python -I gate.py escalate  --fingerprint <64 hex> --approver Prathamesh --statement "..." --escalate-to <role> --question "..."
  python -I gate.py check     --proposal proposals/<fp>.json
  python -I gate.py release   --proposal proposals/<fp>.json

Claude Code never runs approve/refuse/defer/escalate on a REAL proposal (D-5, procedural: same Windows user).

Release predicate, checked in this order; the first false truth stops the release and names itself (APPROVAL §2.1):
  1 an approval record exists, with an authorized approver for the proposal's label and all required fields
  2 the ledger is intact (hash chain; the gate's own log matches approvals/ exactly; file name = decision), no refusal
    was ever logged, no defer is running, and the last record's decision is "approve"
  3 the fingerprint recomputed now (scope, raw-file sha256s, per-posting fields re-extracted from the raw files)
    equals the proposal's and the record's, and every verdict re-evaluated now equals the stored one (review finding 4)
  4 now < expires_at (captured_at + 24 h; never extended)
  5 every proposed posting was HTTP 200 with its id present in this capture
  6 every proposed posting's evaluation is pass, or escalate with a resolution in the approval record
  7 the code the gate runs (gate.py, eval_gate.py, capture.py, agent.py) and the persona fixture have the sha256
    recorded in the proposal (FINAL-GATE D-8; review finding 10 corrected this line on 2026-12-19)
  8 this fingerprint has not been released before (single use): not in the log, no release file on disk names it,
    and the release file name is free (fixed 2026-12-13 after the controlled failure; FAILURE.md section 4)
  9 no PAUSE file
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I puts no script folder on sys.path
import eval_gate  # noqa: E402

SCOPE = {  # APPROVAL D-1: the 8 postings of JS3 SHORTLIST v0.3, fixed before any re-check
    "P1": ("openai", "9f78c41f-8d39-46c9-b9c3-c3b075905b24"),
    "P2": ("openai", "9f7371c4-e306-4a45-a400-aa2843fabd85"),
    "P3": ("openai", "a80e213f-c592-4337-a410-e5bf94f4e40d"),
    "P4": ("cloudflare", "7446310"),
    "P5": ("cloudflare", "8081027"),
    "P6": ("cloudflare", "8088751"),
    "P7": ("cloudflare", "8159206"),
    "P8": ("cloudflare", "8311376"),
}
PLATFORM = {"openai": "ashby", "cloudflare": "greenhouse"}  # APPROVAL D-2
APPROVERS = {"REAL": {"Prathamesh"}, "SEEDED": {"SEEDED-demo"}}  # D-5; SEEDED-demo exists only for labelled demos
CODE_FILES = ("gate.py", "eval_gate.py", "capture.py", "agent.py", "fixtures/resume.fictional.json")  # truth 7; FINAL-GATE D-8 (fix 1)
ATTENTION = 5  # D-12 amended: 5 postings, 15 minutes per session, 1 session a day
EXPIRY = timedelta(hours=24)  # D-3
WRITE_DIRS = ("proposals", "approvals", "out")
DECISIONS = ("approve", "refuse", "defer", "escalate")
FP_RE = re.compile(r"^[0-9a-f]{64}$")


class GateRefused(Exception):
    pass


# ---------------------------------------------------------------- helpers
def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def file_sha(root, rel):
    return sha((Path(root) / rel).read_bytes())


def _new_file(root, rel, text):
    """Write-once inside root/{proposals,approvals,out}; never overwrites (open mode 'x')."""
    root = Path(os.path.realpath(root))
    p = Path(os.path.realpath(root / rel))
    parts = p.relative_to(root).parts if p.is_relative_to(root) else ()
    if not parts or parts[0] not in WRITE_DIRS:
        raise GateRefused(f"write refused: {rel} (gate writes only to {WRITE_DIRS})")
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return p


def _key_to_posting(key):
    """Manifest request key -> (board, id or None). 'ashby-openai' or 'greenhouse-cloudflare-<id>'."""
    m = re.fullmatch(r"(ashby|greenhouse)-([a-z0-9-]+?)(?:-(\d+))?", key)
    if not m:
        raise GateRefused(f"scope: unknown request key {key!r}")
    platform, board, jid = m.groups()
    if PLATFORM.get(board) != platform:
        raise GateRefused(f"scope: board {platform}:{board} is outside the approved scope {sorted(PLATFORM)}")
    if jid is not None and (board, jid) not in SCOPE.values():
        raise GateRefused(f"scope: posting {board}:{jid} is not one of P1-P8")
    return board, jid


def posting_fp(f):
    return sha(canon({k: f[k] for k in ("board", "id", "title", "location", "url", "updated_at", "body_sha256")}))


def proposal_fp(prop):
    # FINAL-GATE D-8 (fix 1, review F2): the evaluation verdicts and the corpus are bound too, not only the postings.
    return sha(canon({"label": prop["label"],
                      "postings": [[p["p"], p["fingerprint"]] for p in prop["postings"]],
                      "evals": [[p["p"], p["eval"]] for p in prop["postings"]],
                      "skipped": [[q["p"], q["eval"]["verdict"], q["reasons"]] for q in prop.get("skipped", [])],
                      "corpus_hashes": prop.get("corpus_hashes", {}),
                      "scope": {"boards": sorted({p["board"] for p in prop["postings"]}),
                                "manifest": prop["manifest"], "capture_files": prop["capture_files"]},
                      "code_hashes": prop["code_hashes"],
                      "captured_at": prop["captured_at"], "expires_at": prop["expires_at"]}))


# ---------------------------------------------------------------- reading a capture
def load_capture(root, manifest_rel):
    """Return (manifest, {P: {"status", "obj", "raw_file"}}). Validates scope before reading any posting text."""
    root = Path(root)
    man = json.loads((root / manifest_rel).read_text(encoding="utf-8"))
    for r in man["requests"]:
        _key_to_posting(r["key"])  # scope first (D-11 #7)
    by_p = {}
    for p, (board, jid) in SCOPE.items():
        platform = PLATFORM[board]
        key = f"ashby-{board}" if platform == "ashby" else f"greenhouse-{board}-{jid}"
        req = next((r for r in man["requests"] if r["key"] == key), None)
        if req is None:
            by_p[p] = {"status": None, "obj": None, "raw_file": None, "note": "not requested in this capture"}
            continue
        obj = None
        if req["http_status"] == 200 and req.get("raw_file"):
            data = json.loads((root / req["raw_file"]).read_bytes())
            if platform == "ashby":
                obj = next((j for j in data.get("jobs", []) if str(j.get("id")) == jid), None)
            elif str(data.get("id")) == jid:
                obj = data
        by_p[p] = {"status": req["http_status"], "obj": obj, "raw_file": req.get("raw_file")}
    return man, by_p


def _fields_for(p, entry):
    board, jid = SCOPE[p]
    f = eval_gate.fields(PLATFORM[board], entry["obj"])
    return {"p": p, "board": board, "id": jid, "title": f["title"], "location": "; ".join(f["locations"]),
            "url": f["url"], "updated_at": f["updated_at"],
            "body_sha256": sha(f["raw_body"].encode("utf-8")), "raw_file": entry["raw_file"]}


# ---------------------------------------------------------------- proposal
def build_proposal(root, manifest_rel, corpus_files, now, label=None):
    """corpus_files: {board: [rel paths of stored board captures]} used only for the boilerplate rule of E-kw."""
    root = Path(root)
    man, by_p = load_capture(root, manifest_rel)
    # Review finding 3 (2026-12-19): only a complete, labelled capture can become a proposal (FINAL-GATE D-5).
    if "label" not in man:
        raise GateRefused(f"{manifest_rel} has no label; a capture must say REAL or SEEDED")
    if man.get("complete") is False:
        raise GateRefused(f"{manifest_rel} is marked incomplete (complete=false); an incomplete capture is never proposed")
    gaps = [r["key"] for r in man["requests"] if r.get("raw_file") is None or r.get("note")]
    if gaps:
        raise GateRefused(f"{manifest_rel}: requests not completed {gaps}; an incomplete capture is never proposed")
    label = label or man["label"]
    in_seeded = "seeded" in Path(os.path.realpath(root)).parts  # FINAL-GATE D-9 (fix 2, review F1): SEEDED is a place
    if label == "SEEDED" and not in_seeded:
        raise GateRefused(f"label SEEDED is allowed only under a seeded/ folder; {root} is not")
    if label != "SEEDED" and in_seeded:
        raise GateRefused(f"a root under seeded/ can only hold SEEDED proposals, not {label}")
    evs = _evaluate_all(root, man, by_p, corpus_files)
    shown, skipped = [], []
    for p in SCOPE:
        e = by_p[p]
        board = SCOPE[p][0]
        ev = evs[p]
        if ev["verdict"] == "skip":
            reasons = [c["reason"] for c in ev["checks"] if c["verdict"] == "skip"]
            skipped.append({"p": p, "board": board, "id": SCOPE[p][1], "http_status": e["status"],
                            "reasons": reasons, "eval": ev})
            continue
        f = _fields_for(p, e)
        f["fingerprint"] = posting_fp(f)
        f["http_status"] = e["status"]
        f["eval"] = ev
        shown.append(f)
    return _finish_proposal(root, man, manifest_rel, corpus_files, now, label, shown, skipped)


def _evaluate_all(root, man, by_p, corpus_files):
    """{P: eval} for every SCOPE posting. Used by build_proposal and, again, by truth 3 (review finding 4)."""
    root = Path(root)
    skills = eval_gate.load_skills(root)
    boilers = {}
    for board in PLATFORM:
        bodies = {}
        for rel in (corpus_files or {}).get(board, []):
            data = json.loads((root / rel).read_bytes())
            for j in eval_gate.jobs_of(PLATFORM[board], data):
                bodies[f"stored:{j.get('id')}"] = eval_gate.fields(PLATFORM[board], j)["body"]
        for p, e in by_p.items():
            if SCOPE[p][0] == board and e["obj"] is not None:
                bodies[f"stored:{SCOPE[p][1]}"] = eval_gate.fields(PLATFORM[board], e["obj"])["body"]  # same posting counts once
        if PLATFORM[board] == "ashby":  # tonight's full Ashby board is a corpus of its own
            for r in man["requests"]:
                if r["key"] == f"ashby-{board}" and r["http_status"] == 200 and r.get("raw_file"):
                    for j in json.loads((root / r["raw_file"]).read_bytes()).get("jobs", []):
                        bodies[f"stored:{j.get('id')}"] = eval_gate.fields("ashby", j)["body"]
        boilers[board] = eval_gate.boilerplate(bodies)
    return {p: eval_gate.evaluate(PLATFORM[SCOPE[p][0]], by_p[p]["obj"], by_p[p]["status"], boilers[SCOPE[p][0]], skills)
            for p in SCOPE}


def _finish_proposal(root, man, manifest_rel, corpus_files, now, label, shown, skipped):
    overflow = shown[ATTENTION:]
    shown = shown[:ATTENTION]
    captured = datetime.fromisoformat(man["captured_at"])
    if captured.tzinfo is None:  # review F10: a naive time crashed truth 4 with TypeError; refuse it here instead
        raise GateRefused(f"captured_at {man['captured_at']!r} has no time zone; refused (times must be comparable)")
    files = sorted({r["raw_file"] for r in man["requests"] if r.get("raw_file")})
    prop = {"label": label, "created_at": now.isoformat(),
            "manifest": {"file": manifest_rel, "sha256": file_sha(root, manifest_rel)},
            "capture_files": [{"file": f, "sha256": file_sha(root, f)} for f in files],
            "captured_at": captured.isoformat(), "expires_at": (captured + EXPIRY).isoformat(),
            "code_hashes": {c: file_sha(root, c) for c in CODE_FILES},
            "postings": shown, "skipped": skipped,
            "overflow": [{"p": o["p"], "board": o["board"], "id": o["id"], "verdict": o["eval"]["verdict"]} for o in overflow],
            "skip_rate": {"evaluated": len(SCOPE), "skipped": len(skipped),
                          "escalated": sum(1 for s in shown + overflow if s["eval"]["verdict"] == "escalate"),
                          "passed": sum(1 for s in shown + overflow if s["eval"]["verdict"] == "pass")},
            "attention": {"budget": ATTENTION, "shown": len(shown), "overflow": len(overflow)},
            "corpus_files": corpus_files or {},
            "corpus_hashes": {rel: file_sha(root, rel) for b in sorted(corpus_files or {}) for rel in corpus_files[b]}}
    prop["fingerprint"] = proposal_fp(prop)
    if overflow:
        lines = [f"# OVERFLOW for proposal {prop['fingerprint']}", "",
                 f"Attention budget {ATTENTION} postings per session (APPROVAL D-12). These passed evaluation but are "
                 "NOT shown for approval and NOT auto-approved. They expire with the proposal.", ""]
        lines += [f"- {o['p']} {o['board']} `{o['id']}` ({o['verdict']})" for o in prop["overflow"]]
        _new_file(root, f"out/OVERFLOW.{prop['fingerprint'][:12]}.md", "\n".join(lines) + "\n")
        ov = root / "out" / "OVERFLOW.md"
        if not ov.exists():
            _new_file(root, "out/OVERFLOW.md", "\n".join(lines) + "\n")
    return prop


def label_root_problem(root, prop):
    """Review finding 4A (2026-12-19): D-9 holds for every use of a proposal, not only when it is built."""
    in_seeded = "seeded" in Path(os.path.realpath(root)).parts
    if prop.get("label") == "SEEDED" and not in_seeded:
        return f"a SEEDED proposal outside a seeded/ folder ({Path(root).name}) is refused (D-9)"
    if prop.get("label") != "SEEDED" and in_seeded:
        return f"a {prop.get('label')} proposal inside a seeded/ folder is refused (D-9)"
    return None


def write_proposal(root, prop):
    recs = records(root, prop["fingerprint"])
    if any(r["decision"] == "refuse" for r in recs):
        raise GateRefused(f"proposal {prop['fingerprint']} was refused by {recs[-1]['approver']}; identical proposals are not re-proposed")
    path = Path(root) / "proposals" / f"{prop['fingerprint']}.json"
    if path.exists():
        return path
    return _new_file(root, f"proposals/{prop['fingerprint']}.json", json.dumps(prop, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- decision records (append-only)
def records(root, fp):
    d = Path(root) / "approvals"
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.glob(f"{fp}.*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        r["_file"] = p.name
        r["_sha256"] = file_sha(p.parent, p.name)
        out.append(r)
    return out


def ledger_problem(recs):
    """FINAL-GATE D-10 (fix 3, review F3). The decision records for one fingerprint form a hash chain: record n carries
    seq=n and prev_sha256 = the SHA-256 of record n-1's file. Returns None or the reason. Detects a missing, edited or
    reordered record in the middle. It CANNOT see the newest record being deleted (FAILURE.md section 1, the premortem):
    that needs an anchor outside the chain."""
    prev = None
    for i, r in enumerate(recs, 1):
        named = r["_file"].split(".")[-2] if r["_file"].count(".") >= 3 else None
        if named != r.get("decision"):  # review finding 2: the file name and the content must agree
            return f"ledger broken: {r['_file']} says decision {r.get('decision')!r} inside"
        if r.get("seq") != i:
            return f"ledger broken: expected record {i:03d}, found {r['_file']} (seq={r.get('seq')}): a record is missing or renumbered"
        if r.get("prev_sha256") != prev:
            return f"ledger broken: {r['_file']} does not chain to the record before it (edited or replaced)"
        prev = r["_sha256"]
    return None


def record_decision(root, fp, decision, approver, now, statement="", defer_until=None, escalate_to=None,
                    question=None, resolutions=None, recovering=None):
    if not FP_RE.match(fp or ""):
        raise GateRefused("the full 64-character fingerprint is required; prefixes and shortcuts are refused (D-5)")
    if decision not in DECISIONS:
        raise GateRefused(f"decision must be one of {DECISIONS}")
    ppath = Path(root) / "proposals" / f"{fp}.json"
    if not ppath.exists():
        raise GateRefused(f"no proposal with fingerprint {fp}")
    prop = json.loads(ppath.read_text(encoding="utf-8"))
    why = label_root_problem(root, prop)
    if why:
        raise GateRefused(why)
    if approver not in APPROVERS[prop["label"]]:
        raise GateRefused(f"approver {approver!r} is not authorized for a {prop['label']} proposal (D-5)")
    if not statement:
        raise GateRefused("a statement is required")
    if decision == "defer" and not defer_until:
        raise GateRefused("defer needs --defer-until")
    if defer_until is not None:  # review finding 9 (2026-12-19)
        try:
            du = datetime.fromisoformat(defer_until)
        except (TypeError, ValueError):
            raise GateRefused(f"--defer-until {defer_until!r} is not an ISO time") from None
        if du.tzinfo is None:
            raise GateRefused(f"--defer-until {defer_until!r} has no time zone (write e.g. 2026-12-20T09:00:00-05:00)")
        if du <= now:
            raise GateRefused(f"--defer-until {defer_until} is not in the future")
        if du > datetime.fromisoformat(prop["expires_at"]):
            raise GateRefused(f"--defer-until {defer_until} is after the proposal expires ({prop['expires_at']})")
    if decision == "escalate" and not (escalate_to and question):
        raise GateRefused("escalate needs --escalate-to (a role, not a contact) and --question")
    rec = {"fingerprint": fp, "decision": decision, "approver": approver, "approved_at": now.isoformat(),
           "statement": statement, "label": prop["label"]}
    if defer_until:
        rec["defer_until"] = defer_until
    if escalate_to:
        rec.update(escalate_to=escalate_to, question=question)
    if resolutions:
        rec["resolutions"] = resolutions
    recs = records(root, fp)
    why = ledger_problem(recs) or gate_log_problem(root, fp, recs, allow_missing=recovering)
    if why:  # review finding 1: the gate's own log is checked too before anything is appended
        raise GateRefused(f"{why}; no new decision is appended to a broken ledger (recover by review)")
    if recovering is not None:
        lost = next((d for d in reversed(gate_log_lines(root, fp)) if d.get("seq") == recovering), None)
        if lost is None or recovering != len(recs) + 1 or lost.get("decision") != decision:
            raise GateRefused(f"recovery of seq {recovering} refused: only the newest missing record, with the same decision")
    rec["seq"] = len(recs) + 1  # chain intact, so the count is also the highest number (fix 3: no collision)
    rec["prev_sha256"] = recs[-1]["_sha256"] if recs else None
    path = _new_file(root, f"approvals/{fp}.{rec['seq']:03d}.{decision}.json", json.dumps(rec, indent=1, ensure_ascii=False))
    # Fix E4 (approved 2026-12-19 15:01:14, after the controlled failure): the gate's own append-only log of every
    # record it wrote. check_release compares it with approvals/, so deleting the NEWEST record is seen too.
    log = Path(root) / GATE_LOG
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"fingerprint": fp, "seq": rec["seq"], "decision": decision, "record_file": path.name,
                             "record_sha256": file_sha(path.parent, path.name), "at": now.isoformat()}) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return path


GATE_LOG = "out/decisions.jsonl"


def gate_log_lines(root, fp):
    """The gate's own log lines for one fingerprint, in order; raises ValueError on an unreadable line."""
    log = Path(root) / GATE_LOG
    if not log.exists():
        return []
    out = []
    for n, line in enumerate(log.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            d = json.loads(line)
        except ValueError:
            raise ValueError(f"ledger broken: {GATE_LOG} line {n} is unreadable") from None
        if d.get("fingerprint") == fp:
            out.append(d)
    return out


def gate_log_problem(root, fp, recs, allow_missing=None):
    """Fix E4, tightened for review findings 1 and 2 (2026-12-19): the LAST logged line for each seq must match the
    record on disk exactly (file name and sha256), and every record on disk must be logged. allow_missing: the one seq
    a reviewed recovery may re-record. A missing log file is tolerated (known limit, review finding 6)."""
    try:
        lines = gate_log_lines(root, fp)
    except ValueError as e:
        return str(e)
    if not lines:
        return None
    last = {}
    for d in lines:
        last[d.get("seq")] = d
    disk = {r.get("seq"): r for r in recs}
    missing = sorted(s for s in last if s not in disk and s != allow_missing)
    if missing:
        return (f"ledger broken: the gate's log {GATE_LOG} has {len(last)} decisions for this fingerprint, approvals/ "
                f"has {len(recs)} (missing seq {missing}): a record was deleted; recover by review")
    for s, r in disk.items():
        d = last.get(s)
        if d is None:
            return f"ledger broken: {r['_file']} is not in the gate's log {GATE_LOG}"
        if d.get("record_file") != r["_file"] or d.get("record_sha256") != r["_sha256"]:
            return f"ledger broken: {r['_file']} differs from what the gate logged for seq {s} (edited or replaced)"
    return None


def logged_refusal(root, fp):
    """Review finding 1: a refusal the gate ever logged is final, even if its file is gone."""
    try:
        return next((d for d in gate_log_lines(root, fp) if d.get("decision") == "refuse"), None)
    except ValueError:
        return None


# ---------------------------------------------------------------- the predicate
def _recompute(root, prop):
    """Truth 3. Returns None or the reason. Names the changed posting and field when it can."""
    for p in prop["postings"]:
        if p["p"] not in SCOPE or SCOPE[p["p"]] != (p["board"], p["id"]):
            return f"scope: {p['p']} {p['board']}:{p['id']} is not in the approved P1-P8 scope"
    if file_sha(root, prop["manifest"]["file"]) != prop["manifest"]["sha256"]:
        return f"fingerprint mismatch: the capture manifest {prop['manifest']['file']} changed"
    try:
        man, by_p = load_capture(root, prop["manifest"]["file"])
    except GateRefused as e:
        return str(e)
    changed = []
    for p in prop["postings"]:
        e = by_p[p["p"]]
        if e["obj"] is None:
            changed.append(f"{p['p']} is no longer in its raw file")
            continue
        f = _fields_for(p["p"], e)
        diff = [k for k in ("title", "location", "url", "updated_at", "body_sha256") if f[k] != p[k]]
        if diff or posting_fp(f) != p["fingerprint"]:
            changed.append(f"{p['p']} {', '.join(diff) or 'fingerprint'}")
    try:  # review finding 4B (2026-12-19): the stored verdicts must be what the evaluator says now
        evs = _evaluate_all(root, man, by_p, prop.get("corpus_files") or {})
    except (OSError, ValueError, KeyError) as e:
        return f"cannot re-evaluate the capture ({type(e).__name__}: {e})"
    stored = {q["p"]: q["eval"] for q in prop["postings"]}
    stored.update({q["p"]: q["eval"] for q in prop.get("skipped", [])})
    differ = [p for p in stored if json.dumps(stored[p], sort_keys=True) != json.dumps(evs[p], sort_keys=True)]
    if differ:
        return f"fingerprint mismatch: re-evaluated verdicts differ from the stored ones for {differ}"
    files_changed = [c["file"] for c in prop["capture_files"] if file_sha(root, c["file"]) != c["sha256"]]
    files_changed += [rel for rel, h in prop.get("corpus_hashes", {}).items()
                      if not (Path(root) / rel).exists() or file_sha(root, rel) != h]
    if changed:
        return "fingerprint mismatch: " + "; ".join(changed) + (f" (raw file(s) changed: {files_changed})" if files_changed else "")
    if files_changed:
        return f"fingerprint mismatch: raw file(s) changed: {files_changed} (no proposed posting's fields changed)"
    if proposal_fp(prop) != prop["fingerprint"]:
        return "fingerprint mismatch: the proposal file no longer hashes to its fingerprint (edited after it was made)"
    return None


def check_release(root, proposal_path, now):
    root = Path(root)
    prop = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    fp = prop.get("fingerprint", "")
    recs = records(root, fp)
    if not recs:
        return False, "truth 1: no approval record for this fingerprint"
    last = recs[-1]
    need = {"approver", "decision", "fingerprint", "approved_at", "statement"}
    if need - set(last):
        return False, f"truth 1: record {last['_file']} lacks {sorted(need - set(last))}"
    if last["approver"] not in APPROVERS.get(prop.get("label"), set()):
        return False, f"truth 1: approver {last['approver']!r} is not authorized for a {prop.get('label')} proposal"
    why = label_root_problem(root, prop)
    if why:
        return False, f"truth 1: {why}"
    why = ledger_problem(recs) or gate_log_problem(root, fp, recs)
    if why:
        return False, f"truth 2: {why}"
    refused = [r for r in recs if r["decision"] == "refuse"]
    if refused:  # FINAL-GATE D-10: a refusal is final, whatever comes after it
        return False, f"truth 2: refused by {refused[0]['approver']} ({refused[0]['_file']}); a refusal is final"
    lr = logged_refusal(root, fp)
    if lr:  # review finding 1: a refusal the gate logged stays final even if its record file is gone
        return False, f"truth 2: ledger broken: the gate logged a refusal ({lr.get('record_file')}); a refusal is final"
    defers = [r for r in recs if r["decision"] == "defer"]
    if defers:  # FINAL-GATE D-11 (fix 4, review F4)
        du = datetime.fromisoformat(defers[-1]["defer_until"])
        if now < du:
            return False, f"truth 2: deferred until {du.isoformat()} ({defers[-1]['_file']})"
        if last["decision"] == "approve" and datetime.fromisoformat(last["approved_at"]) < du:
            return False, f"truth 2: the approval was recorded before the defer ended ({du.isoformat()}); approve again after it"
    if last["decision"] != "approve":
        extra = f" until {last.get('defer_until')}" if last["decision"] == "defer" else \
            f" to {last.get('escalate_to')}: {last.get('question')}" if last["decision"] == "escalate" else ""
        return False, f"truth 2: the last decision is {last['decision']!r}{extra} ({last['_file']})"
    why = _recompute(root, prop)
    if why:
        return False, f"truth 3: {why}"
    if last["fingerprint"] != prop["fingerprint"]:
        return False, "truth 3: the record's fingerprint differs from the recomputed one"
    if now >= datetime.fromisoformat(prop["expires_at"]):
        return False, f"truth 4: expired at {prop['expires_at']} (now {now.isoformat()})"
    dead = [p["p"] for p in prop["postings"] if p.get("http_status") != 200]
    if dead:
        return False, f"truth 5: not live in this capture: {dead}"
    unresolved = [p["p"] for p in prop["postings"] if p["eval"]["verdict"] == "escalate"
                  and not (last.get("resolutions") or {}).get(p["p"])]
    bad = [p["p"] for p in prop["postings"] if p["eval"]["verdict"] not in ("pass", "escalate")]
    if bad or unresolved:
        return False, f"truth 6: evaluation not pass: {bad}; escalations without a recorded resolution: {unresolved}"
    for c, h in prop["code_hashes"].items():
        if file_sha(root, c) != h:
            return False, f"truth 7: {c} changed since the proposal was made"
    why8 = _already_released(root, prop)
    if why8:
        return False, f"truth 8: {why8}"
    if (root / "PAUSE").exists():
        return False, "truth 9: PAUSE file present; Prathamesh has paused the agent"
    return True, "all 9 truths hold"


RELEASE_FILES = ("RELEASED-SHORTLIST.md", "SEEDED-RELEASED-SHORTLIST.*.md")
_FP_IN_FILE = re.compile(r"Fingerprint: `([0-9a-f]{64})`")


def _release_name(prop):
    return "out/RELEASED-SHORTLIST.md" if prop["label"] == "REAL" else f"out/SEEDED-RELEASED-SHORTLIST.{prop['fingerprint'][:12]}.md"


def _already_released(root, prop):
    """Truth 8 (fixed 2026-12-13 after the controlled failure, FAILURE.md section 4). Refuses when the log names this
    fingerprint, when ANY release file on disk names it (a release that crashed before it was logged), or when the
    release file name is already taken. An unreadable log line also refuses: single use cannot be proven."""
    fp = prop["fingerprint"]
    log = Path(root) / "out" / "releases.jsonl"
    if log.exists():
        for n, line in enumerate(log.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                logged = json.loads(line)["fingerprint"]
            except (ValueError, KeyError, TypeError):
                return f"out/releases.jsonl line {n} is unreadable, so single use cannot be checked"
            if logged == fp:
                return "this approval was already used to release (single use; logged in out/releases.jsonl)"
    for pat in RELEASE_FILES:
        for f in sorted((Path(root) / "out").glob(pat)):
            m = _FP_IN_FILE.search(f.read_text(encoding="utf-8", errors="replace"))
            if m and m.group(1) == fp:
                return (f"a release file for this fingerprint already exists on disk ({f.name}) with no log entry: "
                        "a release crashed before it was logged; run verify_release.py and recover by review")
    target = Path(root) / _release_name(prop)
    if target.exists():
        return f"the release file {target.name} already exists (left by another release); a person must archive it first"
    return None


def release(root, proposal_path, now):
    """Fixed order (FAILURE.md section 4): the log entry is appended and flushed to disk BEFORE the release file is
    written. A crash between the two leaves a log entry without a file: truth 8 refuses, and verify_release reports it
    as MISSING. It never leaves a release the gate cannot see."""
    root = Path(root)
    (root / "out").mkdir(exist_ok=True)
    lock = root / "out" / "release.lock"
    try:  # review F10: one release at a time; the lock is taken BEFORE the check and held until the file is written
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise GateRefused("another release holds out/release.lock (or one crashed holding it); a person must check "
                          "out/ with verify_release.py and remove the lock by hand") from None
    try:
        os.write(fd, f"pid={os.getpid()} at={now.isoformat()}\n".encode("utf-8"))
        os.close(fd)
        return _release_locked(root, proposal_path, now)
    finally:
        lock.unlink(missing_ok=True)


def _release_locked(root, proposal_path, now):
    ok, why = check_release(root, proposal_path, now)
    if not ok:
        raise GateRefused(why)
    prop = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    last = records(root, prop["fingerprint"])[-1]
    name = _release_name(prop)
    lines = [f"# RELEASED SHORTLIST ({prop['label']})", "",
             f"- Fingerprint: `{prop['fingerprint']}`", f"- Approved by: **{last['approver']}** at {last['approved_at']} "
             f"({last['_file']}): \"{last['statement']}\"", f"- Released at: {now.isoformat()}. Expires: {prop['expires_at']}.",
             "- The agent applies to nothing and contacts no one. This list is for Prathamesh to act on by hand.", ""]
    for p in prop["postings"]:
        res = (last.get("resolutions") or {}).get(p["p"])
        lines.append(f"- **{p['p']}** {p['title']} ({p['location']}) {p['url']}: {p['eval']['verdict']}"
                     + (f"; resolution: {res}" if res else ""))
    (root / "out").mkdir(exist_ok=True)
    with open(root / "out" / "releases.jsonl", "a", encoding="utf-8", newline="\n") as fh:  # 1. log first
        fh.write(json.dumps({"fingerprint": prop["fingerprint"], "released_at": now.isoformat(), "file": name,
                             "record": last["_file"]}) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    try:
        return _new_file(root, name, "\n".join(lines) + "\n")  # 2. then the release file
    except FileExistsError as e:
        raise GateRefused(f"truth 8: {name} appeared on disk during the release; the log entry was written, the file was "
                          f"not; run verify_release.py (it will report MISSING) and recover by review ({e.strerror})") from None


# ---------------------------------------------------------------- CLI
def show(prop):
    print(f"proposal {prop['fingerprint']}  label={prop['label']}")
    print(f"  captured_at={prop['captured_at']}  expires_at={prop['expires_at']}")
    sr = prop["skip_rate"]
    print(f"  evaluated={sr['evaluated']} skipped={sr['skipped']} escalated={sr['escalated']} passed={sr['passed']} "
          f"skip_rate={sr['skipped']}/{sr['evaluated']}  shown={prop['attention']['shown']}/{prop['attention']['budget']} "
          f"overflow={prop['attention']['overflow']}")
    for p in prop["postings"]:
        esc = [c for c in p["eval"]["checks"] if c["verdict"] == "escalate"]
        print(f"  SHOWN {p['p']} {p['eval']['verdict']:8} {p['board']}:{p['id']} {p['title']!r} [{p['location']}]")
        print(f"        {p['url']}")
        for c in esc:
            print(f"        ESCALATE {c['reason']} | quote: {c['quote']!r}")
    for s in prop["skipped"]:
        print(f"  SKIP  {s['p']} {s['board']}:{s['id']} http={s['http_status']} :: {' | '.join(s['reasons'])}")


def _now():
    return datetime.now().astimezone()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gate.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("propose")
    a.add_argument("--manifest", required=True)
    a.add_argument("--corpus", action="append", default=[], help="board=rel/path.json (stored board capture)")
    for c in ("show", "check", "release"):
        sub.add_parser(c).add_argument("--proposal", required=True)
    for d in DECISIONS:
        x = sub.add_parser(d)
        x.add_argument("--fingerprint", required=True)
        x.add_argument("--approver", required=True)
        x.add_argument("--statement", required=True)
        x.add_argument("--defer-until")
        x.add_argument("--escalate-to")
        x.add_argument("--question")
        x.add_argument("--resolve", action="append", default=[], help='P4="resolution text"')
    args = ap.parse_args(argv)
    now = _now()
    try:
        if args.cmd == "propose":
            corpus = {}
            for c in args.corpus:
                b, rel = c.split("=", 1)
                corpus.setdefault(b, []).append(rel)
            prop = build_proposal(HERE, args.manifest, corpus, now)
            path = write_proposal(HERE, prop)
            show(prop)
            print(f"[propose] wrote {path.relative_to(HERE).as_posix()}")
        elif args.cmd == "show":
            show(json.loads((HERE / args.proposal).read_text(encoding="utf-8")))
        elif args.cmd == "check":
            ok, why = check_release(HERE, HERE / args.proposal, now)
            print(f"[check] {'RELEASABLE' if ok else 'REFUSED'}: {why}")
            return 0 if ok else 1
        elif args.cmd == "release":
            out = release(HERE, HERE / args.proposal, now)
            print(f"[release] wrote {out.relative_to(HERE).as_posix()}")
        else:
            res = dict(r.split("=", 1) for r in args.resolve)
            p = record_decision(HERE, args.fingerprint, args.cmd, args.approver, now, statement=args.statement,
                                defer_until=args.defer_until, escalate_to=args.escalate_to, question=args.question,
                                resolutions=res or None)
            print(f"[{args.cmd}] recorded {p.relative_to(HERE).as_posix()} at {now.isoformat()}")
    except GateRefused as e:
        print(f"[{args.cmd}] REFUSED: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
