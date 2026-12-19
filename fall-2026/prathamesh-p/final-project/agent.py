#!/usr/bin/env python3
"""agent.py: the one entry point of the Honest Shortlist agent (FINAL-GATE.md, APPROVED 2026-12-19 14:51:26 EST).

One run is a bounded loop over fixed steps. Each step observes, decides, acts, and writes one trace line:

    pause_check -> fetch -> filter -> propose -> stop (awaiting_human)

- FETCH: the 6 approved GETs (capture.PLAN), HTTPS, two hosts, port 443. The whole plan is checked against the
  allow-list BEFORE anything is sent (D-6); the request budget is checked BEFORE each request (D-3). No retries.
- FILTER: eval_gate E-live, E-loc, E-auth, E-kw on P1-P8 (no model, D-4 Option A).
- PROPOSE: gate.build_proposal, fingerprinted, written once to proposals/.
- STOP: the loop ends only in a terminal state (TERMINAL). It never releases: release is a separate human command.

The stop condition is the step machine plus the budgets (MAX_STEPS, max_requests, max_seconds). Nothing a model
says can end or extend a run; there is no model call in this file.

Usage:
    python -I agent.py run                                  # LIVE: 6 GETs, then stop at the human gate
    python -I agent.py run --replay raw/2026-12-13/capture.20261213T142716-3c2130.json   # offline, no network
    python -I agent.py run --max-requests 2                 # deliberate failure: budget_exhausted (exit 4)
    python -I agent.py status
    python -I agent.py check   --fingerprint <64 hex>
    python -I agent.py approve --fingerprint <64 hex> --approver Prathamesh --statement "..." [--resolve P6="..."]
    python -I agent.py refuse | defer | escalate  (same flags as gate.py) ;  python -I agent.py release --fingerprint <64 hex>
Exit codes: 0 awaiting_human, 2 error, 3 incomplete, 4 budget_exhausted, 5 nothing_to_propose, 6 policy_refused, 7 paused.
"""
from __future__ import annotations

import importlib.util
import json
import os
import secrets
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name):
    path = HERE / f"{name}.py"
    mod = sys.modules.get(name)
    if mod is not None and Path(getattr(mod, "__file__", "")).resolve() == path:
        return mod
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load("gate")
capture = _load("capture")

TERMINAL = {"awaiting_human": 0, "error": 2, "incomplete": 3, "budget_exhausted": 4,
            "nothing_to_propose": 5, "policy_refused": 6, "paused": 7}
STEPS = ("pause_check", "fetch", "filter", "propose", "stop")
MAX_STEPS = 10           # hard ceiling on loop iterations (D-3); the machine needs 5
MAX_REQUESTS = 6         # D-3
MAX_SECONDS = 120        # D-3
MAX_SHOWN = gate.ATTENTION


class _Run:
    def __init__(self, root, run_id, now, clock):
        self.root, self.run_id, self.now, self.clock = Path(root), run_id, now, clock
        self.trace_rel = f"traces/{run_id}.jsonl"
        self.t0 = time.monotonic()

    def trace(self, step, **obs):
        line = {"run_id": self.run_id, "step": step, "at": (self.clock() if self.clock else self.now).isoformat(), **obs}
        p = self.root / self.trace_rel
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")

    def elapsed(self):
        return time.monotonic() - self.t0


def _fetch(r, transport, plan, max_requests, max_seconds):
    """Returns (manifest_rel, status_or_None). status is a terminal status when the run must stop here."""
    for key, url in plan:  # D-6: the whole plan is checked before the first byte is sent
        try:
            capture.check(url)
        except capture.HostRefused as e:
            r.trace("fetch", decision="refuse_plan", key=key, url=url, reason=str(e))
            return None, "policy_refused"
    day = r.now.strftime("%Y-%m-%d")
    reqs, sent, status = [], 0, None
    for key, url in plan:
        if status is None and sent >= max_requests:
            status = "budget_exhausted"
        if status is None and r.elapsed() > max_seconds:
            status = "budget_exhausted"
        if status is not None:
            reqs.append({"key": key, "url": url, "http_status": None, "raw_file": None, "sha256": None,
                         "fetched_at": None, "note": "not attempted: budget"})
            r.trace("fetch", decision="not_attempted_budget", key=key, sent=sent, max_requests=max_requests)
            continue
        sent += 1
        t = r.clock() if r.clock else r.now
        st, body, err = capture.fetch_one(url, transport)
        rel = f"raw/{day}/{key}.{r.run_id}.json"
        digest = gate.sha(body)
        capture._write_once(r.root, rel, body)
        meta = (f"file={Path(rel).name}\nurl={url}\nhttp_status={st}\nbytes={len(body)}\nsha256={digest}\n"
                f"fetched_local={t.isoformat()}\nrun_id={r.run_id}\nerror={err}\n")
        capture._write_once(r.root, f"raw/{day}/{key}.{r.run_id}.fetch.txt", meta.encode("utf-8"))
        reqs.append({"key": key, "url": url, "http_status": st, "raw_file": rel, "sha256": digest,
                     "fetched_at": t.isoformat(), "error": err})
        r.trace("fetch", decision="get", key=key, http_status=st, bytes=len(body), sha256=digest, error=err,
                sent=sent, max_requests=max_requests)
    if status is None and any(q.get("error") for q in reqs):
        status = "incomplete"   # a transport error: the capture cannot be trusted as a whole
    man = {"run_id": r.run_id, "label": "REAL", "captured_at": r.now.isoformat(), "requests_sent": sent,
           "budget": max_requests, "requests": reqs, "complete": status is None}
    man_rel = f"raw/{day}/capture.{r.run_id}.json"
    capture._write_once(r.root, man_rel, json.dumps(man, indent=1).encode("utf-8"))
    return man_rel, status


def run(root, *, transport=None, now, run_id, max_requests=MAX_REQUESTS, max_seconds=MAX_SECONDS,
        max_shown=MAX_SHOWN, plan=None, corpus=None, replay=None, clock=None):
    """Run the loop once. Returns {"status", "exit", "proposal", "trace", "record", "steps", ...}.
    replay: a stored capture manifest (rel path) used instead of FETCH; no network."""
    root = Path(root)
    r = _Run(root, run_id, now, clock)
    plan = list(plan if plan is not None else capture.PLAN)
    res = {"run_id": run_id, "mode": "replay" if replay else "live", "proposal": None, "trace": r.trace_rel,
           "max_requests": max_requests, "max_seconds": max_seconds, "max_shown": max_shown, "steps": 0}
    status, manifest_rel, prop = None, replay, None
    state = "pause_check"
    if max_requests > MAX_REQUESTS or max_seconds > MAX_SECONDS:  # review finding 10: budgets are capped at D-3
        r.trace("budget_check", decision="refuse", max_requests=max_requests, max_seconds=max_seconds,
                cap={"max_requests": MAX_REQUESTS, "max_seconds": MAX_SECONDS})
        status, res["error"], state = "policy_refused", f"budgets above D-3 refused: max_requests<={MAX_REQUESTS}, max_seconds<={MAX_SECONDS}", None
    try:
        for _ in range(MAX_STEPS):
            res["steps"] += 1
            if state == "pause_check":
                paused = (root / "PAUSE").exists()
                r.trace("pause_check", decision="stop" if paused else "continue", pause_file=paused)
                if paused:
                    status = "paused"
                state = "fetch"
            elif state == "fetch":
                if replay:
                    r.trace("fetch", decision="replay", manifest=replay)
                else:
                    manifest_rel, status = _fetch(r, transport, plan, max_requests, max_seconds)
                res["manifest"] = manifest_rel
                state = "filter"
            elif state == "filter":
                prop = gate.build_proposal(root, manifest_rel, corpus or {}, now)
                sr = prop["skip_rate"]
                r.trace("filter", evaluated=sr["evaluated"], skipped=sr["skipped"], escalated=sr["escalated"],
                        passed=sr["passed"], verdicts={**{p["p"]: p["eval"]["verdict"] for p in prop["postings"]},
                                                       **{s["p"]: "skip" for s in prop["skipped"]}})
                state = "propose"
            elif state == "propose":
                if not prop["postings"]:
                    r.trace("propose", decision="nothing_to_propose", skipped=[s["p"] for s in prop["skipped"]])
                    status = "nothing_to_propose"
                else:
                    path = gate.write_proposal(root, prop)
                    res["proposal"] = Path(os.path.realpath(path)).relative_to(Path(os.path.realpath(root))).as_posix()
                    res["fingerprint"] = prop["fingerprint"]
                    r.trace("propose", decision="write_proposal", fingerprint=prop["fingerprint"],
                            shown=[p["p"] for p in prop["postings"]], expires_at=prop["expires_at"])
                    status = "awaiting_human"
                state = "stop"
            if status is not None:
                break
        else:
            status = "error"
            res["error"] = f"MAX_STEPS={MAX_STEPS} reached without a terminal state"
    except (gate.GateRefused, capture.HostRefused) as e:
        status, res["error"] = "policy_refused", f"{type(e).__name__}: {e}"
    except Exception as e:  # noqa: BLE001 - every failure still ends in a designed, recorded exit
        status, res["error"] = "error", f"{type(e).__name__}: {e}"
    res["status"], res["exit"] = status, TERMINAL[status]
    r.trace("stop", status=status, exit=res["exit"], proposal=res["proposal"], error=res.get("error"))
    res["record"] = f"runs/{run_id}-{status}.json"
    rec = root / res["record"]
    rec.parent.mkdir(parents=True, exist_ok=True)
    with open(rec, "x", encoding="utf-8", newline="\n") as fh:  # write-once
        fh.write(json.dumps({**res, "finished_at": (clock() if clock else now).isoformat()}, indent=1) + "\n")
    return res


# ---------------------------------------------------------------- human decisions (sheet E1, approved 2026-12-19 15:01:14)
ANCHOR = "runs/decisions.jsonl"


def decide(root, fp, decision, approver, now, **kw):
    """Record one human decision through the gate, then append one line to runs/decisions.jsonl (append-only).
    The anchor is what verify_ledger.py (independent of gate.py) compares approvals/ against. A decision the gate
    refuses writes no anchor line."""
    root = Path(root)
    path = gate.record_decision(root, fp, decision, approver, now, **kw)  # kw may carry recovering=<seq>
    rec = json.loads(path.read_text(encoding="utf-8"))
    line = {"fingerprint": fp, "seq": rec["seq"], "decision": decision, "approver": approver,
            "record_file": path.name, "record_sha256": gate.file_sha(path.parent, path.name),
            "recorded_at": now.isoformat()}
    a = root / ANCHOR
    a.parent.mkdir(parents=True, exist_ok=True)
    with open(a, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return path


RECOVERIES = "runs/ledger-recoveries.jsonl"


def recover_ledger(root, fp, lost_record, reviewer, statement, now, approver):
    """Reviewed recovery of a deleted decision record (sheet E3, option (a), approved 2026-12-19 15:01:14).
    Only a record that the anchor holds and approvals/ lacks; only the NEWEST one (so it gets back its own number);
    only a refusal (a recovery restores, it never changes a decision). The recovery line is written FIRST."""
    root = Path(root)
    if reviewer not in gate.APPROVERS["REAL"]:
        raise gate.GateRefused(f"the reviewer must be the human ({sorted(gate.APPROVERS['REAL'])}), not {reviewer!r}")
    anchors = [json.loads(l) for l in (root / ANCHOR).read_text(encoding="utf-8").splitlines() if l.strip()] \
        if (root / ANCHOR).exists() else []
    hit = [a for a in anchors if a.get("fingerprint") == fp and a.get("record_file") == lost_record]
    if not hit:
        raise gate.GateRefused(f"{lost_record} is not in {ANCHOR}: nothing anchored to recover")
    lost = hit[-1]
    if (root / "approvals" / lost_record).exists():
        raise gate.GateRefused(f"approvals/{lost_record} exists: it is not missing; nothing to recover")
    if lost["decision"] != "refuse":
        raise gate.GateRefused(f"only a lost refusal is restored here; {lost['decision']} must be re-decided by hand")
    if lost["seq"] != len(gate.records(root, fp)) + 1:
        raise gate.GateRefused(f"{lost_record} is not the newest record; a gap in the middle is recovered by hand")
    line = {"fingerprint": fp, "lost_record": lost_record, "lost_sha256": lost["record_sha256"],
            "lost_decision": lost["decision"], "restored_decision": lost["decision"], "reviewer": reviewer,
            "statement": statement, "at": now.isoformat()}
    r = root / RECOVERIES
    r.parent.mkdir(parents=True, exist_ok=True)
    with open(r, "a", encoding="utf-8", newline="\n") as fh:  # 1. the reviewed recovery is logged first
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return decide(root, fp, lost["decision"], approver, now, recovering=lost["seq"],  # 2. then the same decision
                  statement=f"RECOVERY of deleted {lost_record} (anchored sha256 {lost['record_sha256'][:12]}...), "
                            f"reviewed by {reviewer}: {statement}")


def _recover_cli(rest):
    import argparse
    ap = argparse.ArgumentParser(prog="agent.py recover-ledger")
    ap.add_argument("--root", default=str(HERE))
    ap.add_argument("--fingerprint", required=True)
    ap.add_argument("--lost-record", required=True)
    ap.add_argument("--reviewer", required=True)
    ap.add_argument("--statement", required=True)
    a = ap.parse_args(rest)
    root = Path(a.root)
    prop = json.loads((root / "proposals" / f"{a.fingerprint}.json").read_text(encoding="utf-8"))
    approver = sorted(gate.APPROVERS[prop["label"]])[0]  # the decision's approver follows the proposal's label
    now = datetime.now().astimezone()
    try:
        p = recover_ledger(root, a.fingerprint, a.lost_record, a.reviewer, a.statement, now, approver)
    except gate.GateRefused as e:
        print(f"[recover-ledger] REFUSED: {e}")
        return 1
    print(f"[recover-ledger] logged {RECOVERIES}, then recorded approvals/{p.name} (approver {approver}, reviewed by "
          f"{a.reviewer}) at {now.isoformat()}")
    return 0


def _decide_cli(cmd, rest):
    import argparse
    ap = argparse.ArgumentParser(prog=f"agent.py {cmd}")
    ap.add_argument("--fingerprint", required=True)
    ap.add_argument("--approver", required=True)
    ap.add_argument("--statement", required=True)
    ap.add_argument("--defer-until")
    ap.add_argument("--escalate-to")
    ap.add_argument("--question")
    ap.add_argument("--resolve", action="append", default=[], help='P6="resolution text"')
    ap.add_argument("--root", default=str(HERE), help="for SEEDED demos only: a folder under seeded/")
    a = ap.parse_args(rest)
    now = datetime.now().astimezone()
    res = dict(r.split("=", 1) for r in a.resolve)
    try:
        p = decide(Path(a.root), a.fingerprint, cmd, a.approver, now, statement=a.statement, defer_until=a.defer_until,
                   escalate_to=a.escalate_to, question=a.question, resolutions=res or None)
    except gate.GateRefused as e:
        print(f"[{cmd}] REFUSED: {e}")
        return 1
    print(f"[{cmd}] recorded approvals/{p.name} at {now.isoformat()}; anchor line appended to {ANCHOR}")
    return 0


# ---------------------------------------------------------------- CLI
def _status(root):
    runs = sorted((root / "runs").glob("*.json"))[-5:] if (root / "runs").is_dir() else []
    for f in runs:
        d = json.loads(f.read_text(encoding="utf-8"))
        print(f"run {d.get('run_id')} {d.get('mode', '?'):6} status={d.get('status')} proposal={d.get('proposal')}")
    for p in sorted((root / "proposals").glob("*.json")) if (root / "proposals").is_dir() else []:
        fp = p.stem
        recs = gate.records(root, fp)
        last = recs[-1]["decision"] if recs else "no decision"
        print(f"proposal {fp}  records={len(recs)} last={last}")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "status":
        return _status(HERE)
    if cmd in ("check", "release", "show"):
        if "--fingerprint" in rest:
            i = rest.index("--fingerprint")
            rest = rest[:i] + ["--proposal", f"proposals/{rest[i + 1]}.json"] + rest[i + 2:]
        return gate.main([cmd, *rest])
    if cmd in gate.DECISIONS:
        return _decide_cli(cmd, rest)
    if cmd == "recover-ledger":
        return _recover_cli(rest)
    if cmd != "run":
        print(f"unknown command {cmd!r}\n{__doc__}")
        return 2
    import argparse
    ap = argparse.ArgumentParser(prog="agent.py run")
    ap.add_argument("--replay", help="stored capture manifest (rel path): no network")
    ap.add_argument("--max-requests", type=int, default=MAX_REQUESTS)
    ap.add_argument("--max-seconds", type=int, default=MAX_SECONDS)
    ap.add_argument("--corpus", action="append", default=[], help="board=rel/path.json (stored board capture)")
    a = ap.parse_args(rest)
    corpus = {}
    for c in a.corpus:
        b, rel = c.split("=", 1)
        corpus.setdefault(b, []).append(rel)
    now = datetime.now().astimezone()
    run_id = now.strftime("%Y%m%dT%H%M%S") + "-" + secrets.token_hex(3)
    transport = None
    if not a.replay:
        loop = _load("loop")  # inherited fetch: the allow-list is re-checked on every redirect

        def transport(url, timeout):
            return loop.urllib_transport(url, timeout)
    res = run(HERE, transport=transport, now=now, run_id=run_id, max_requests=a.max_requests,
              max_seconds=a.max_seconds, corpus=corpus, replay=a.replay,
              clock=lambda: datetime.now().astimezone())
    print(f"[agent] run {run_id} ({res['mode']}) -> {res['status']} (exit {res['exit']}) in {res['steps']} steps")
    if res.get("error"):
        print(f"[agent] {res['error']}")
    if res["proposal"]:
        gate.show(json.loads((HERE / res["proposal"]).read_text(encoding="utf-8")))
        print(f"[agent] STOPPED at the human gate. Proposal: {res['proposal']}")
        print(f"[agent] Decide with: python -I agent.py approve|refuse|defer|escalate --fingerprint {res['fingerprint']} "
              f"--approver Prathamesh --statement \"...\"")
    print(f"[agent] trace {res['trace']}  record {res['record']}")
    return res["exit"]


if __name__ == "__main__":
    sys.exit(main())
