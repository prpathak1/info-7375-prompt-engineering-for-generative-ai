"""score_holdout_final.py: score the final held-out set F01-F30 ONCE (FINAL-GATE D-16; Prathamesh, 2026-12-19 15:40:50).

  python -I score_holdout_final.py

- Labels: holdout/LABELS-FINAL.json (Prathamesh's own, made alone). Set: holdout/HOLDOUT-FINAL.json (drawn 14:39:07).
- Verdicts: eval_gate.py AFTER the finding-5 fix (the scored evaluator) and, in the same run, the saved pre-fix copy
  holdout/scoring/eval_gate.pre-fix5.py (reported, not scored). Each posting is evaluated exactly as gate.build_proposal
  evaluates an Ashby posting: HTTP 200, the full 2026-12-13 OpenAI board as the boilerplate corpus (one body per id).
- Scoring: pass or escalate = "reaches the human"; skip = "dropped".
  correct drop = not_fit dropped;  cheap error = not_fit reaches;  costly error = fit/unsure dropped;  correct reach = fit/unsure reaches.
- Every miss is listed. F19 is flagged: Claude Code saw eval_gate's verdict on its export sentence at 14:40 (FRICTIONAL F7c).
- Write-once: out/HOLDOUT-FINAL-SCORE.md and .json are opened with mode "x"; a second run is refused. Nothing is tuned after.
"""
import datetime
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "raw/2026-12-13/ashby-openai.20261213T142716-3c2130.json"
OUT_MD, OUT_JSON = HERE / "out" / "HOLDOUT-FINAL-SCORE.md", HERE / "out" / "HOLDOUT-FINAL-SCORE.json"
EXPOSED = {"F19": "Claude Code saw eval_gate's verdict on F19's export sentence at 14:40 (FRICTIONAL F7c); Prathamesh's label was made blind"}


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def outcome(label, verdict):
    reach = verdict in ("pass", "escalate")
    if label == "not_fit":
        return "cheap error (not_fit reaches)" if reach else "correct drop"
    return "correct reach" if reach else "COSTLY ERROR (fit/unsure dropped)"


def main(argv=None):
    for f in (OUT_MD, OUT_JSON):
        if f.exists():
            print(f"[refused] {f.relative_to(HERE).as_posix()} exists: the held-out set is scored once.")
            return 2
    after = _load("eval_gate", HERE / "eval_gate.py")
    before = _load("eval_gate_prefix5", HERE / "holdout" / "scoring" / "eval_gate.pre-fix5.py")
    labels = {l["fid"]: l for l in json.loads((HERE / "holdout/LABELS-FINAL.json").read_text(encoding="utf-8"))["labels"]}
    hold = json.loads((HERE / "holdout/HOLDOUT-FINAL.json").read_text(encoding="utf-8"))["postings"]
    jobs = json.loads((HERE / SOURCE).read_text(encoding="utf-8"))["jobs"]
    by_id = {str(j["id"]): j for j in jobs}
    skills = after.load_skills(HERE)
    boil = after.boilerplate({f"stored:{j.get('id')}": after.fields("ashby", j)["body"] for j in jobs})
    rows = []
    for h in hold:
        obj = by_id[h["id"]]
        a = after.evaluate("ashby", obj, 200, boil, skills)
        b = before.evaluate("ashby", obj, 200, boil, skills)
        lab = labels[h["fid"]]
        rows.append({"fid": h["fid"], "id": h["id"], "title": h["title"], "label": lab["label"], "label_reason": lab["reason"],
                     "verdict": a["verdict"], "verdict_pre_fix5": b["verdict"],
                     "deciding": [f"{c['check']}: {c['reason']}" for c in a["checks"] if c["verdict"] in ("skip", "escalate")],
                     "outcome": outcome(lab["label"], a["verdict"]), "exposed": EXPOSED.get(h["fid"])})
    n = len(rows)
    cnt = {k: sum(r["outcome"] == k for r in rows) for k in ("correct drop", "cheap error (not_fit reaches)",
                                                             "COSTLY ERROR (fit/unsure dropped)", "correct reach")}
    changed = [r["fid"] for r in rows if r["verdict"] != r["verdict_pre_fix5"]]
    now = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    meta = {"scored_at": now, "command": "python -I score_holdout_final.py",
            "inputs_sha256": {p: _sha(HERE / p) for p in ("holdout/HOLDOUT-FINAL.json", "holdout/LABELS-FINAL.json", "eval_gate.py",
                                                          "holdout/scoring/eval_gate.pre-fix5.py", SOURCE, "fixtures/resume.fictional.json")},
            "counts": cnt, "labels": {k: sum(r["label"] == k for r in rows) for k in ("fit", "unsure", "not_fit")},
            "changed_by_fix5": changed}
    with open(OUT_JSON, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({**meta, "rows": rows}, indent=1, ensure_ascii=False) + "\n")
    L = [f"# HELD-OUT SCORE: F01-F30, scored once ({now})", "",
         f"- Command: `python -I score_holdout_final.py`. Scored evaluator: `eval_gate.py` (after the finding-5 fix, sha256 `{meta['inputs_sha256']['eval_gate.py'][:12]}…`).",
         f"- Labels (Prathamesh, alone): fit {meta['labels']['fit']}, unsure {meta['labels']['unsure']}, not_fit {meta['labels']['not_fit']}.",
         f"- **Correct drop {cnt['correct drop']}/{n}. Cheap errors {cnt['cheap error (not_fit reaches)']}. COSTLY errors {cnt['COSTLY ERROR (fit/unsure dropped)']}. Correct reach {cnt['correct reach']}.**",
         f"- Pre-fix evaluator (finding 5 not fixed) would have given a different verdict on: {changed or 'none'}.", "",
         "| FID | Title | Label (Prathamesh) | Verdict | Pre-fix verdict | Outcome | Deciding check(s) |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        flag = " ⚑ exposed" if r["exposed"] else ""
        L.append(f"| {r['fid']}{flag} | {r['title']} | {r['label']}: {r['label_reason']} | {r['verdict']} | {r['verdict_pre_fix5']} | "
                 f"{r['outcome']} | {'<br>'.join(d.replace('|', '/') for d in r['deciding']) or '—'} |")
    L += ["", "## Misses", ""]
    misses = [r for r in rows if r["outcome"] not in ("correct drop", "correct reach")]
    L += [f"- **{r['fid']}** {r['title']}: label {r['label']}, verdict {r['verdict']} ({r['outcome']}). {'; '.join(r['deciding'])}" for r in misses] or ["- none"]
    L += ["", "## Exposure", ""] + [f"- **{k}**: {v}." for k, v in EXPOSED.items()]
    L += ["", "## What this sample can and cannot show", "",
          f"- It can show whether the evaluator lets not_fit postings through ({cnt['cheap error (not_fit reaches)']} of {meta['labels']['not_fit']} did) "
          "and whether it drops a posting Prathamesh marked fit or unsure.",
          f"- It cannot give a recall figure: the sample holds {meta['labels']['fit']} fit and {meta['labels']['unsure']} unsure posting(s). "
          "One board (OpenAI), one capture (2026-12-13), one labeller, 30 postings: no claim about other boards, dates or labellers."]
    with open(OUT_MD, "x", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print(f"[score] {now}: correct drop {cnt['correct drop']}, cheap {cnt['cheap error (not_fit reaches)']}, "
          f"COSTLY {cnt['COSTLY ERROR (fit/unsure dropped)']}, correct reach {cnt['correct reach']}; changed by fix 5: {changed or 'none'}")
    for r in rows:
        print(f"  {r['fid']} {r['label']:8} {r['verdict']:9} pre={r['verdict_pre_fix5']:9} {r['outcome']}{'  [exposed]' if r['exposed'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
