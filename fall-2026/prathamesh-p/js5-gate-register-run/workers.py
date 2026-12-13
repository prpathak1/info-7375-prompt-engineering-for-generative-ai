"""workers.py: two scoring workers that write to one notes file (PLAN §8, D-9, D-12 + amendments A4, A7). Stdlib only.

Worker A: the JS3 rule filter v0.3 (filter.decide), reading title + body.
Worker B: a keyword score over the TITLE ONLY. Field selection is part of the injection defence (A7).
Neither worker calls a model. Posting text reaches the notes only as a JSON string field (posting_text), which no code
evaluates. Notes are keyed "<worker>:<board>:<id>" and written through memory.Memory (locked compare-and-swap).
"""
import re

import filter as js3_filter
import memory

B_WEIGHTS = {"network": 3, "networking": 3, "engineer": 1, "junior": 2, "associate": 2, "new grad": 2, "entry": 2,
             "senior": -2, "staff": -2, "principal": -3, "manager": -2, "director": -3, "lead": -1}


def worker_a(posting, resume):
    rec = {"board": posting.get("board"), "id": posting.get("id"), "title": posting.get("title"),
           "body": posting.get("body") or ""}
    d = js3_filter.decide(rec, resume)
    return {"worker": "A", "verdict": d["outcome"], "gate": d["gate"], "reason": d["reason"], "flags": d["flags"],
            "skills_matched": d["skills_matched"], "min_years": d["min_years"]}


def worker_b(posting, resume=None):
    title = (posting.get("title") or "").lower()
    hits = {k: w for k, w in B_WEIGHTS.items() if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", title)}
    score = sum(hits.values())
    verdict = "fit" if score >= 4 else "maybe" if score >= 2 else "not_fit"
    return {"worker": "B", "score": score, "verdict": verdict, "hits": sorted(hits)}


def write_note(store, worker, posting, result, source, base_version=None, log=None, _before_write=None):
    """Write one note. On StaleWrite: re-read, merge (the store merges by key) and retry ONCE; a second stale stops."""
    log = log if log is not None else []
    v = store.read()[0] if base_version is None else base_version
    key = f"{worker}:{posting.get('board')}:{posting.get('id')}"
    for attempt in (1, 2):
        note = {"worker": worker, "board": posting.get("board"), "id": posting.get("id"), "result": result,
                "posting_text": str(posting.get("body") or ""), "source": source, "read_version": v}
        if attempt == 1 and _before_write:
            _before_write()
        try:
            nv = store.write(v, {key: note})
            log.append({"event": "written", "worker": worker, "key": key, "base": v, "version": nv, "attempt": attempt})
            return nv
        except memory.StaleWrite as e:
            log.append({"event": "stale_write_rejected", "worker": worker, "key": key, "base": v, "attempt": attempt,
                        "error": str(e)})
            if attempt == 2:
                log.append({"event": "worker_stopped", "worker": worker, "key": key})
                raise
            v = store.read()[0]
