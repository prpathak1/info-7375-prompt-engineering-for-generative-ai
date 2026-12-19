"""holdout_final.py: draw the Final Project held-out set ONCE, before any fix or tuning. Offline; reads raw/ only.

  python -I holdout_final.py --seed 20261219

Why a new set: H01-H30 (holdout/HOLDOUT.json, JS3) were already scored in JS3 (SCORE.md run C7) and the JS3 filter
was revised (v0.2, v0.3) with their effect reported, so they are no longer unseen. They move to the dev set.

Population (no earlier exposure):
- postings in the 2026-12-13 OpenAI capture (raw/2026-12-13/ashby-openai.20261213T142716-3c2130.json)
- MINUS every id in any 2026-11-10 OpenAI capture (those were in the JS3 population that the filter rules were tuned on)
- MINUS every id named in eval/EVAL-SET.json, holdout/HOLDOUT.json or the JS5 proposal scope (P1-P8).
So no posting drawn here was in any filter run, label sheet, eval set or proposal before 2026-12-19.

Strata (the title regex decides the stratum only, never a verdict):
- A: title matches network/infrastructure/security/reliability/systems/cloud/platform/datacenter/hardware/site; 20 drawn
- B: all other eligible postings; 10 drawn
Each stratum is drawn with random.Random(seed).sample over a list sorted by id, then the 30 are shuffled with the
same generator. Writes holdout/HOLDOUT-FINAL.json and LABEL-SHEET-FINAL.md and prints their SHA-256. Refuses to
overwrite either file. The sheet shows NO eval_gate or filter output.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "raw/2026-12-13/ashby-openai.20261213T142716-3c2130.json"
EXCLUDE_CAPTURES = ["raw/2026-11-10/ashby-openai.20261110T095231-e3cc74.a1.json", "raw/2026-11-10/openai.json"]
STRATUM_A = re.compile(r"\b(network(s|ing)?|infrastructure|security|reliability|SRE|systems?|cloud|platform|"
                       r"datacenter|data center|hardware|site)\b", re.I)
N_A, N_B = 20, 10


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _jobs(rel):
    d = json.loads((HERE / rel).read_text(encoding="utf-8"))
    return d if isinstance(d, list) else d.get("jobs", [])


def excluded_ids(root: Path = HERE) -> set:
    """Every id already exposed: earlier OpenAI captures, the eval set, the JS3 holdout, and the JS5 proposal scope."""
    out = set()
    for rel in EXCLUDE_CAPTURES:
        out |= {str(j["id"]) for j in _jobs(rel)}
    for rel in ("eval/EVAL-SET.json", "holdout/HOLDOUT.json"):
        txt = (root / rel).read_text(encoding="utf-8")
        out |= set(re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", txt))
        out |= set(re.findall(r'"id":\s*"([^"]+)"', txt))
    cap = root / "raw/2026-12-13/capture.20261213T142716-3c2130.json"
    if cap.exists():
        txt = cap.read_text(encoding="utf-8")
        out |= set(re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", txt))
    return out


def eligible(root: Path = HERE) -> list[dict]:
    ex = excluded_ids(root)
    return sorted((j for j in _jobs(SOURCE) if str(j["id"]) not in ex), key=lambda j: str(j["id"]))


def draw(seed: int, pool: list[dict]):
    a = [j for j in pool if STRATUM_A.search(j.get("title") or "")]
    b = [j for j in pool if not STRATUM_A.search(j.get("title") or "")]
    rng = random.Random(seed)
    pick = [("A", j) for j in rng.sample(a, N_A)] + [("B", j) for j in rng.sample(b, N_B)]
    rng.shuffle(pick)
    return a, b, pick


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out-json", default=str(HERE / "holdout" / "HOLDOUT-FINAL.json"))
    ap.add_argument("--out-sheet", default=str(HERE / "LABEL-SHEET-FINAL.md"))
    a = ap.parse_args(argv)
    oj, osh = Path(a.out_json), Path(a.out_sheet)
    for f in (oj, osh):
        if f.exists():
            print(f"[refused] {f} exists; the final held-out sample is drawn once. Delete it by hand only with Prathamesh's approval.")
            return 2
    holdout = _load("holdout")          # key_lines / clip only: plain text search that picks lines to SHOW
    postings = _load("postings")
    pool = eligible()
    sa, sb, pick = draw(a.seed, pool)
    now = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    rows = []
    for i, (stratum, j) in enumerate(pick, 1):
        locs = [j.get("location")] + [s.get("location") for s in (j.get("secondaryLocations") or []) if isinstance(s, dict)]
        rows.append({"fid": f"F{i:02d}", "stratum": stratum, "board": "openai", "platform": "ashby", "id": str(j["id"]),
                     "title": j.get("title"), "locations": [x for x in locs if x], "workplace": j.get("workplaceType"),
                     "url": j.get("jobUrl"), "captured": "2026-12-13"})
    oj.parent.mkdir(parents=True, exist_ok=True)
    oj.write_text(json.dumps({
        "seed": a.seed, "created": now, "command": f"python -I holdout_final.py --seed {a.seed}",
        "source": SOURCE, "excluded_from": EXCLUDE_CAPTURES + ["eval/EVAL-SET.json", "holdout/HOLDOUT.json", "JS5 capture manifest (P1-P8)"],
        "population": {"source_postings": len(_jobs(SOURCE)), "eligible_unexposed": len(pool), "stratum_A": len(sa), "stratum_B": len(sb)},
        "strata": {"A": f"title matches {STRATUM_A.pattern}; {N_A} drawn", "B": f"all other eligible; {N_B} drawn"},
        "rule": "Final held-out: drawn before any fix; never used to tune any rule, weight or prompt; scored once, after the fixes. "
                "Labels by Prathamesh alone, blind to eval_gate output, with no Claude drafting.",
        "postings": rows}, indent=2) + "\n", encoding="utf-8")

    L = ["# LABEL-SHEET-FINAL: final held-out sample (30 postings)", "",
         f"- **Drawn:** {now} with `python -I holdout_final.py --seed {a.seed}`. IDs in `holdout/HOLDOUT-FINAL.json`.",
         f"- **Population:** {len(pool)} OpenAI postings first seen in the 2026-12-13 capture (not in any earlier capture, eval set, "
         f"label sheet or proposal). Stratum A (infrastructure-type title): {len(sa)}, {N_A} drawn. Stratum B: {len(sb)}, {N_B} drawn. Order shuffled.",
         "- **No eval_gate or filter output is on this sheet.** Lines below come from plain text search (years, authorization, clearance, duties), only to save reading time.",
         "  A section with no lines means the search found nothing, not that the posting is silent: open the URL when it matters.",
         "- **Label for the fictional persona** (F-1 MS networking student who needs sponsorship, entry level, target: network engineering): is it worth her time?",
         "- **Label alone.** Do not ask Claude to draft these (this answers JS5 prediction 2). Reply with lines like `F01 not_fit: 8+ years`.", "",
         "| FID | Title | Locations | fit / not_fit / unsure | reason |", "|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['fid']} | {holdout.clip(r['title'] or '')} | {holdout.clip('; '.join(r['locations']) or '(not given)')} |  |  |")
    L.append("")
    for (stratum, j), r in zip(pick, rows):
        body = j.get("descriptionPlain") or postings.html_to_text(j.get("descriptionHtml"))
        kl = holdout.key_lines(body or "")
        L += [f"## {r['fid']}: {r['title']}", "",
              f"- **Board:** openai (ashby), captured 2026-12-13.  **Locations:** {'; '.join(r['locations']) or '(not given)'}  **Workplace:** {r['workplace'] or '(not given)'}",
              f"- **URL:** {r['url'] or '(not given)'}"]
        for name in ("Years / level words", "Authorization / sponsorship", "Clearance", "Main duties"):
            L.append(f"- **{name}:**" + ("" if kl[name] else " (no line found by search)"))
            L += [f"  - \"{s}\"" for s in kl[name]]
        L += ["", f"**{r['fid']} fit / not_fit / unsure:** ______  **reason:** ______", ""]
    osh.write_text("\n".join(L), encoding="utf-8")
    print(f"[holdout_final] seed={a.seed} eligible={len(pool)} A={len(sa)} B={len(sb)} drew {len(rows)}")
    print(f"  sha256 {_sha(oj)}  {oj.relative_to(HERE).as_posix()}")
    print(f"  sha256 {_sha(osh)}  {osh.relative_to(HERE).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
