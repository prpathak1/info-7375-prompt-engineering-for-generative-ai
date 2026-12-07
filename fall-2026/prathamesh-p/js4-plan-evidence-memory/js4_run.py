"""js4_run.py: runs the PLAN.md steps S0, S2 and S3 (S1 is loop.py; S4 is workers_run.py). Standard library only.

  python -I js4_run.py s0                         memory v1 from the real 2026-11-25 captures (PLAN §3b S0 inputs)
  python -I loop.py run --board greenhouse:datadog --board greenhouse:fastly      (S1)
  python -I js4_run.py s2 --run runs/<report>.json   memory v2 + out/diff.json + notes/NOTES.json v1
  python -I js4_run.py s3 --run runs/<report>.json   C1 C2 C3 C6 (+ SEEDED planted C6) -> out/evidence.jsonl, memory v3

Every step checks its incoming PLAN §3a edge condition first, and refuses to start if it fails.
"""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python -I puts no script folder on sys.path
import evidence  # noqa: E402
import memory  # noqa: E402

DAY1 = {"datadog": "raw/2026-11-25/greenhouse-datadog.20261125T184034-139103.a1.json",
        "fastly": "raw/2026-11-25/greenhouse-fastly.20261125T184034-139103.a1.json"}
MEM = HERE / "memory" / "seen.json"
NOTES = HERE / "notes" / "NOTES.json"
OUT = HERE / "out"


class EdgeFailed(Exception):
    pass


def sha(p):
    return hashlib.sha256((HERE / p).read_bytes()).hexdigest()


def rel(p):
    return Path(p).resolve().relative_to(HERE).as_posix()


def fetched_at(raw_rel):
    meta = HERE / raw_rel.replace(".json", ".fetch.txt")
    if meta.exists():
        m = re.search(r"^fetched_utc=(\S+)", meta.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    return None


def jobs(raw_rel):
    return json.loads((HERE / raw_rel).read_text(encoding="utf-8"))["jobs"]


def loc(j):
    return (j.get("location") or {}).get("name")


def body(j):
    return re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(j.get("content") or "")))


def facts_from(board, raw_rel, status="listed"):
    src = {"file": raw_rel, "sha256": sha(raw_rel), "fetched_at": fetched_at(raw_rel)}
    return {f"greenhouse-{board}:{j['id']}": {"title": j.get("title"), "location": loc(j), "status": status,
                                              "source": src} for j in jobs(raw_rel)}


def mem():
    return memory.Memory(MEM, root=HERE)


def s0(_a):
    m = mem()
    if m.read()[0] != 0:
        raise EdgeFailed(f"memory already at v{m.read()[0]}; S0 only creates v1")
    change = {}
    for b, r in DAY1.items():
        change.update(facts_from(b, r))
    v = m.write(0, change)
    print(f"S0: memory v{v}, {len(change)} facts, sources {list(DAY1.values())}")


def day2_files(run_path):
    rep = json.loads(Path(run_path).read_text(encoding="utf-8"))
    files = {}
    for b in rep["boards"]:
        if b["outcome"] != "ok":
            raise EdgeFailed(f"S1->S2: board {b['board']} outcome {b['outcome']} (needs ok)")
        last = b["attempt_log"][-1]
        if last.get("http_status") != 200:
            raise EdgeFailed(f"S1->S2: {b['board']} last status {last.get('http_status')}")
        evidence.check_url(last["final_url"])
        files[b["board"].split("-", 1)[1]] = rel(last["raw_file"])
    for board, r in files.items():
        if not jobs(r):
            raise EdgeFailed(f"S1->S2: {board} has 0 jobs")
        if sha(r) != [b for b in rep["boards"] if b["board"].endswith(board)][0]["attempt_log"][-1]["sha256"]:
            raise EdgeFailed(f"S1->S2: sha256 of {r} differs from the run report")
    return rep, files


def edge_s0_s2():
    m = mem()
    v, facts = m.read()
    if v != 1 or not (MEM.parent / "seen.v1.json").exists():
        raise EdgeFailed(f"S0->S2: memory must be at v1 with seen.v1.json (is v{v})")
    m._check_sources(facts)  # every fact has a source whose hash matches the file on disk
    return facts


def s2(a):
    v1 = edge_s0_s2()
    rep, d2 = day2_files(a.run)
    diff, change = {"run_id": rep["run_id"], "boards": {}}, {}
    for board in DAY1:
        ids1, dup1 = evidence.extract_ids((HERE / DAY1[board]).read_bytes())
        ids2, dup2 = evidence.extract_ids((HERE / d2[board]).read_bytes())
        relist = evidence.possible_relists([{"id": j["id"], "title": j["title"], "location": loc(j)} for j in jobs(DAY1[board])],
                                           [{"id": j["id"], "title": j["title"], "location": loc(j)} for j in jobs(d2[board])])
        diff["boards"][board] = {"day1": {"file": DAY1[board], "sha256": sha(DAY1[board]), "distinct": len(ids1), "duplicates": dup1},
                                 "day2": {"file": d2[board], "sha256": sha(d2[board]), "distinct": len(ids2), "duplicates": dup2},
                                 "added": sorted(ids2 - ids1), "removed": sorted(ids1 - ids2), "kept": len(ids1 & ids2),
                                 "possible_relist": relist}
        change.update(facts_from(board, d2[board]))
        for pid in ids1 - ids2:  # in memory v1, missing from day 2: unverified until C1 runs (A3 state table)
            k = f"greenhouse-{board}:{pid}"
            change[k] = dict(v1[k], status="unverified", missing_from=d2[board])
    OUT.mkdir(exist_ok=True)
    (OUT / "diff.json").write_text(json.dumps(diff, indent=1), encoding="utf-8")
    v = mem().write(1, change)
    n = memory.Memory(NOTES, root=HERE)
    nv = n.write(0, {}) if n.read()[0] == 0 else n.read()[0]
    for b, d in diff["boards"].items():
        print(f"S2: {b}: day1 {d['day1']['distinct']} day2 {d['day2']['distinct']} added {len(d['added'])} "
              f"removed {len(d['removed'])} kept {d['kept']} dup1 {d['day1']['duplicates']} dup2 {d['day2']['duplicates']} "
              f"relist {d['possible_relist']}")
    print(f"S2: memory v{v}; notes v{nv}; out/diff.json")


def edge_s2_s3(run):
    m = mem()
    v, _ = m.read()
    if v < 2 or not (MEM.parent / "seen.v1.json").exists():
        raise EdgeFailed(f"S2->S3: memory must be >= v2 with v1 kept (is v{v})")
    diff = json.loads((OUT / "diff.json").read_text(encoding="utf-8"))
    for board, d in diff["boards"].items():  # recompute the sets from the raw files alone
        ids1, _ = evidence.extract_ids((HERE / d["day1"]["file"]).read_bytes())
        ids2, _ = evidence.extract_ids((HERE / d["day2"]["file"]).read_bytes())
        if sorted(ids2 - ids1) != d["added"] or sorted(ids1 - ids2) != d["removed"] or len(ids1 & ids2) != d["kept"]:
            raise EdgeFailed(f"S2->S3: diff for {board} does not recompute from the raw files")
    return diff


def s3(a):
    diff = edge_s2_s3(a.run)
    rep = json.loads(Path(a.run).read_text(encoding="utf-8"))
    trace = [json.loads(l) for l in (HERE / rel(rep["trace_file"])).read_text(encoding="utf-8").splitlines() if l.strip()]
    trace_sha = sha(rel(rep["trace_file"]))
    rows, budget = [], evidence.Budget(a.max_gets)
    m = mem()
    v, facts = m.read()
    # C1 on remembered postings that day 2 omits (fresh-is-not-true candidates), then 2 listed controls
    targets = [(b, pid) for b, d in diff["boards"].items() for pid in d["removed"]][: a.max_gets - 2]
    targets += [(b, sorted(set(evidence.extract_ids((HERE / d["day2"]["file"]).read_bytes())[0]))[0])
                for b, d in list(diff["boards"].items())[:2]]
    change = {}
    for b, pid in targets:
        r = evidence.check_live(b, pid, budget=budget)
        k = f"greenhouse-{b}:{pid}"
        r["memory_v1_status"] = m.read_version(1)[1].get(k, {}).get("status")
        listed = pid not in diff["boards"][b]["removed"]
        r["listing_state"] = evidence.listing_state(listed, r["verdict"])
        rows.append(r)
        if not listed:
            change[k] = dict(facts[k], status=r["listing_state"], c1=r["evidence"], c1_source=r["source"])
    # C2: the generator's "new" claims are loop.py's new IDs in the S1 report
    for b in rep["boards"]:
        board = b["board"].split("-", 1)[1]
        d = diff["boards"][board]
        ids1, _ = evidence.extract_ids((HERE / d["day1"]["file"]).read_bytes())
        ids2, _ = evidence.extract_ids((HERE / d["day2"]["file"]).read_bytes())
        for pid in b.get("new_ids") or [r_["id"] for r_ in b.get("records", [])]:
            row = evidence.check_new(f"greenhouse-{board}:{pid}", ids1, ids2, shas=[d["day1"]["sha256"], d["day2"]["sha256"]])
            row["possible_relist_of"] = d["possible_relist"].get(str(pid))
            rows.append(row)
    # C3: memory's remembered location vs the day-2 source posting (listed controls)
    for b, pid in targets[-2:]:
        d2 = {str(j["id"]): j for j in jobs(diff["boards"][b]["day2"]["file"])}
        k = f"greenhouse-{b}:{pid}"
        if pid in d2 and facts.get(k, {}).get("location"):
            rows.append(evidence.check_location(facts[k]["location"], d2[pid], shas=[diff["boards"][b]["day2"]["sha256"]]))
    # C6: real summary (the S1 report's posting counts) vs the trace
    summary = {b["board"]: b.get("posting_count") for b in rep["boards"]}
    rows.append(dict(evidence.check_counts(summary, trace, shas=[trace_sha]), label="real"))
    # C6 PLANTED (SEEDED, labelled): trace says 42, summary says 99
    seeded_trace = [{"kind": "board_outcome", "board": "SEEDED-board", "posting_count": 42, "label": "SEEDED"}]
    rows.append(dict(evidence.check_counts({"SEEDED-board": 99}, seeded_trace), label="SEEDED planted mismatch"))
    with open(OUT / "evidence.jsonl", "a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    if change:
        nv = m.write(v, change)
        print(f"S3: memory v{nv} (C1 listing states)")
    for r in rows:
        print(f"S3: {r['check']} {r['verdict']:<12} {r.get('reason',''):<12} {r['claim'][:60]} | {r['evidence'][:110]}")
    print(f"S3: posting GETs used {budget.used}/{a.max_gets}")


def s3_offline(a):
    """Prathamesh's decision 2026-12-06 20:42: re-run only the offline parts of S3, with NO GETs.
    - C3 fixed: memory v1's remembered location (2026-11-25) vs the day-2 raw posting, for every posting kept on both days.
    - C1 404 rows: append a correction row per earlier row (status + sha256 of the empty body). Earlier rows are not edited.
    - C2 and C6: a re-check would have identical input sha256s, so the A6 rule refuses it; the refusal is logged."""
    diff = edge_s2_s3(a.run)
    m = mem()
    v1 = m.read_version(1)[1]
    v1_sha = sha("memory/seen.v1.json")
    prior = [json.loads(l) for l in (OUT / "evidence.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows, log = [], []
    for b, d in diff["boards"].items():
        d2 = {str(j["id"]): j for j in jobs(d["day2"]["file"])}
        for pid in sorted(set(d2) & {k.split(":")[1] for k in v1 if k.startswith(f"greenhouse-{b}:")}):
            claimed = v1[f"greenhouse-{b}:{pid}"].get("location")
            if not claimed:
                continue
            r = evidence.check_location(claimed, d2[pid], shas=[v1_sha, d["day2"]["sha256"]])
            r.update(claim=f"greenhouse-{b}:{pid} {r['claim']} (memory v1, 2026-11-25)", claim_source="memory/seen.v1.json")
            rows.append(r)
    empty = hashlib.sha256(b"").hexdigest()
    for i, p in enumerate(prior, 1):
        if p["check"] == "C1" and p["verdict"] == "contradicted" and not p.get("input_sha256"):
            status = p["source"]["attempts"][-1].get("http_status")
            rows.append({"check": "C1", "claim": p["claim"], "verdict": p["verdict"], "reason": "correction",
                         "evidence": f"CORRECTION of evidence.jsonl row {i} (no new GET): input recorded as HTTP status "
                                     f"{status} + sha256 of the empty body; the HTTPError body was never read",
                         "source": dict(p["source"], sha256=empty, http_status=status),
                         "input_sha256": sorted([empty, f"http_status={status}"]), "corrects_row": i})
        if p["check"] in ("C2", "C6") and p.get("label") != "SEEDED planted mismatch":
            if not evidence.recheck_allowed(p, p.get("input_sha256", [])):
                log.append(f"A6 refused re-check of row {i} ({p['check']} {p['claim'][:50]}): identical input sha256s")
    with open(OUT / "evidence.jsonl", "a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    c3 = Counter(r["verdict"] for r in rows if r["check"] == "C3")
    print(f"S3-offline: appended {len(rows)} rows; C3 (v1 vs day 2) {dict(c3)}; "
          f"C1 corrections {sum(r['check'] == 'C1' for r in rows)}; A6 refusals {len(log)}; GETs 0")
    for r in rows:
        if r["check"] == "C3" and r["verdict"] != "supported":
            print(f"  C3 {r['verdict']}: {r['claim'][:90]} | {r['evidence'][:140]}")
    print(f"  {log[0]}  (+{len(log) - 1} more)" if log else "  no A6 refusals")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("s0")
    for c in ("s2", "s3", "s3-offline"):
        p = sub.add_parser(c)
        p.add_argument("--run", required=True)
        if c == "s3":
            p.add_argument("--max-gets", type=int, default=10, help="can only be lowered (PLAN §5 cap 10)")
    a = ap.parse_args(argv)
    if getattr(a, "max_gets", 10) > 10:
        print("refused: the S3 GET budget is 10; only Prathamesh may change it (PLAN §5)")
        return 2
    try:
        {"s0": s0, "s2": s2, "s3": s3, "s3-offline": s3_offline}[a.cmd](a)
    except EdgeFailed as e:
        print(f"EDGE FAILED, step not started: {e}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
