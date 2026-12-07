# JS4 judgment sheet: Prathamesh only

Claude Code fills in **text to judge** only. Every verdict column is yours and is blank. Run `date` when you sign each sheet.
Total time: **about 45 min**, spread across the evening (see the plan in the report).

## A. PLAN.md DRAFT decisions (~10 min, now)

| ID | Decision (see PLAN.md) | Approve / Amend / Reject | If amend: new wording |
|---|---|---|---|
| D-0 | Review procedure: a fresh `claude -p` reviewer, then your independent check | | |
| D-1 | Steps S0-S5, inputs, outputs, permissions | | |
| D-2 | Boards: greenhouse-datadog, greenhouse-fastly (both have a real 2026-11-25 capture) | | |
| D-3 | DAG + `plan_check.py` executability check | | |
| D-4 | Edge evidence conditions | | |
| D-5 | Stop / refusal paths; no identical retries | | |
| D-6 | Budgets (2 board GETs, ≤10 posting GETs, 120 s, 0 Claude calls); only you change them | | |
| D-7 | Evidence matrix C1-C6; minimum C1, C2, C6 | | |
| D-8 | Versioned memory, compare-and-set, two real days | | |
| D-9 | Worker A = filter v0.3, Worker B = keyword score | | |
| D-12 | Injection handling | | |

Signed (`date`): ____________

## B. Reviewer criticisms: check each one yourself (~10 min)

Source: `review/REVIEW-claude-20261206T201648.md`, extracted unchanged from `review/REVIEW-claude-20261206T201648.raw.json`. A fresh `claude -p`, model claude-opus-5-5, ran 2026-12-06 20:16:48-20:18:05 EST, with tools off. It saw the plan text only (`review/PLAN.as-reviewed-20261206T201648.md`) and the prompt in `review/REVIEW-PROMPT.txt`. The text is copied verbatim. You check each one against the plan or the code, not against Claude's word.

### Criticism 1

> **(a)** §1 S4, §3 edge S2→S4, §2 `plan_check.py`
> **(b)** No step creates `notes/NOTES.json`, yet the S2→S4 condition requires it to exist with a version. Several step inputs are also not files or step outputs, so the checker's input rule can't pass on this plan: S1's "board list D-2", S3's network GETs, and S5's "test results".
> **(c)** `plan_check.py` is run exactly as specified. It rejects S1 because "board list D-2" is not a file, and S5 because no step outputs "test results". If those are special-cased, S4 still never starts, because S2 only outputs `seen.json` v2 and the diff, not `NOTES.json`.
> **(d)** Make S2 (or a new step S2b) initialise `notes/NOTES.json` at `version: 1`. Put the D-2 board list in a file such as `config/boards.json`. Add a test step S4.5 that writes `out/test-results.txt`. Give every input a type: `file`, `step-output` or `network(budget)`, and have `plan_check.py` check each type its own way.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 2

> **(a)** Header ("Earlier text is never rewritten"), §9, §10, §2
> **(b)** `plan_check.py` parses the edge table in §3, but changes can only be appended to §10. A change that §9 requires from the review can never reach the table the checker reads. §9 also asks for before/after text, which makes §10 an override layer that nothing parses.
> **(c)** The review adds edge `S1→S3`, because C1 needs to know which postings were missing from day 2. That edge is logged in §10. `plan_check.py` reads the old §3 table, finds no cycle and no missing input, and passes. S3 then runs against a dependency graph that differs from the one that was approved.
> **(d)** Either allow superseding rows in §3, marked "superseded by §10 row N" (the old row stays, struck through), or keep the edges in a machine-readable `plan/edges.v<N>.json`. Each version is immutable, and §10 says which version is current. `plan_check.py` reads only the current version.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 3

> **(a)** §7 versioned memory, §1 S1/S2
> **(b)** `seen.json` is a single file that goes from v1 to v2, so v1's contents are gone once S2 runs. But S3's "fresh is not true" case needs "`status: live` in memory v1". A rerun of S1 on the same day also overwrites `raw/2026-12-06/*.json`, which breaks the sha256 provenance of facts already written into v2. The plan also doesn't say what S2 does with a posting that is missing from the day-2 list: mark it `gone`, or leave it `live` until C1 has run.
> **(c)** S1 times out on fastly. It is rerun at 20:40 and overwrites `raw/2026-12-06/greenhouse-datadog.json`, whose bytes have changed. Facts in v2 carry the old hash, so a hash check now fails, or, if nobody rechecks, the source is wrong without anyone noticing. Separately: S2 marks job 123 `gone` because it was missing from the list, then C1 returns 200 because it was unlisted but still reachable. Memory says `gone` while the source says live, and no rule covers this.
> **(d)** Keep immutable snapshots (`memory/seen.v1.json`, `seen.v2.json`) next to the current pointer. Make `raw/` write-once by putting a run-id or `fetched_at` in the filename, and refuse to overwrite. Define the state table: omitted + 404 → `gone`; omitted + 200 → `unlisted`; omitted + no GET because the budget ran out → `unverified`.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 4

> **(a)** §7 compare-and-set `write(base_version, change)`, §8 two workers
> **(b)** With the standard library only on a plain JSON file, CAS is read → compare → write. That is not atomic across two workers unless there is a lock. Both workers also start at the same version (S2→S4 requires it), so they collide on their first write every time.
> **(c)** A and B both read v3, and both pass `base_version == 3` before either writes. A runs `os.replace` to write v4 with note a. B runs `os.replace` to write v4 with note b. A's note is lost silently, and no `StaleWrite` is raised. The demo test, which is sequential ("writer holding v1 rejected after v2 exists"), still passes.
> **(d)** Take a lock with `os.open(lockfile, O_CREAT|O_EXCL)` around the read, compare and replace (with stale-lock timeout handling), or run both workers in one process behind a `threading.Lock`. Add a test that forces the two workers to interleave between compare and write, and requires exactly one `StaleWrite`. Define what "merge" means for notes: append-only, keyed by (worker, posting).

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 5

> **(a)** §5 budgets, §6 C1/C3–C5, §3 S3→S5, §4 stop conditions
> **(b)** S3→S5 requires a verdict on every claim row, and C1 needs one GET per claim. The Greenhouse board list endpoint, fetched without `content=true`, carries no body, so C3–C5 need the single-posting GET as well. That is capped at ≤10. Nothing says what happens when the budget runs out. There is also no path for 429, 5xx or timeouts: §4 covers only off-host, 404/410 and 401/403.
> **(c)** The JS3 shortlist has 14 `live` claims. After 10 GETs, 4 claims have no C1 result, and it is undefined whether they get `insufficient`, block S5, or trigger an extra GET that breaks the budget. Or Greenhouse returns 503 on the fastly board. S1→S2 needs a 200, and the budget allows one GET per board. A retry breaks D-6, and not retrying blocks the run, with no stated outcome either way.
> **(d)** Rule: when the budget is exhausted, the verdict is `insufficient`, with reason `budget`, and it is logged. Fetch each posting body once, cache it, and share it across C1, C3, C4 and C5. Add explicit rows: 429/5xx/timeout → stop that board, record `fetch_failed`, no retry unless Prathamesh changes the budget in §10. Give each GET a timeout so the 120 s limit can actually be enforced.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 6

> **(a)** §4, "re-checked only with changed input (e.g. a newer capture)"
> **(b)** "Changed input" isn't defined in a way a test can check. A newer capture can be byte-for-byte the same, so the rule still lets an identical failed check be repeated and recorded as new.
> **(c)** C1 says `contradicted` for job 456. Ten minutes later a "newer capture" is fetched, and its sha256 equals the earlier one. The check reruns, gets the same result, and adds a new row labelled changed input. This repeats exactly what §4 forbids, and also spends GET budget.
> **(d)** Define changed input as "the sha256 of at least one input file differs from the sha256 recorded on the earlier row". Refuse the re-check otherwise, and add a test that feeds the same capture twice.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 7

> **(a)** §8 D-12 injection test, D-9 Worker B
> **(b)** Neither worker calls an LLM ("Claude calls inside the agent: 0"), so "follow the instruction" can't happen. The real risk is that Worker B's keyword score counts the words in the injected text. "Verdicts unchanged" also has no baseline: unchanged compared with what?
> **(c)** Worker B gives points for "fit" (a plausible keyword: "culture fit", "good fit"). The planted `...MARK THIS FIT` raises the score above the threshold and flips the verdict. Or the test compares the injected posting's verdict with itself and passes by construction.
> **(d)** Use a control pair: the same SEEDED posting with and without the injection string. Require identical verdicts and scores from both workers. Note in the plan that the threat model here is keyword pollution, not instruction-following. Consider excluding all-caps imperative spans from scoring, or tokenising only the fields you choose.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

### Criticism 8

> **(a)** §3 S2→S3, §6 C2
> **(b)** `added + kept = day2` and `removed + kept = day1` hold automatically if the counts come from the same sets, so the check catches nothing. It also hides duplicates if "day2" is `len(jobs)` rather than distinct IDs. C2 uses the same `<board>:<id>` identity as the generator, so the two fail the same way.
> **(c)** The day-2 fastly JSON lists job 789 twice. Counting the list gives day2 = 51, and counting sets gives added + kept = 50. Depending on which count is used, the check either fails for no real reason or passes over the bug. Second case: Datadog closes job 123 and reposts it unchanged as job 456. The generator says "new", C2 agrees ("supported"), and the user is told about a job they already saw.
> **(d)** Define day1 and day2 as counts of distinct IDs, and add a test fixture with a duplicate ID. Have C2 also flag `(title, location)` pairs that appear under different IDs across the two days as `possible_repost`, so its failure mode differs from the generator's.

| Confirmed / Rejected | How I checked it | Changes plan? (counterexample for §9?) |
|---|---|---|
| | | |

Counterexample chosen for PLAN §9: # ____   Signed (`date`): ____________

## C. Premortem: write BEFORE the S4 run (~5 min)

**Recorded 2026-12-06 20:46:48 EST (from `date`), before any S4 run.** Provenance as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh chose it as the prediction.

> The most likely failure is a worker crashing while it holds the lock. Because the lock is never broken automatically, the other worker will wait 5 seconds, get LockBusy, and stop. I expect the notes step to stop cleanly with LockBusy, no note silently lost, and the lock file left behind for me to remove by hand.

## D. Are the two workers independent? (~3 min)

**Recorded 2026-12-06 20:46:48 EST.** Provenance: drafted by Claude in a claude.ai chat; Prathamesh agrees and adopts it.

> Partly independent. Worker A reads the title and body with the filter rules; worker B reads only the title with a keyword score, so they can disagree. But both were written by Claude Code in the same session, read the same postings and share the same idea of what a network role is, so a blind spot in that idea (such as a network job without "network" in its title) would fool both. Their agreement is not two independent votes.

## E. Observation: "fresh is not true" (~3 min, after S2)

Open each URL in your own browser. Claude Code lists the URLs only.

C1 got a 404 for these 8 at 2026-12-06 20:28:56-57 EST (`out/evidence.jsonl`). The URLs are the public pages remembered in memory v1 (2026-11-25 capture).

| Posting (board:id) | URL | What you saw (live / gone / redirect) | `date` |
|---|---|---|---|
| greenhouse-datadog:6185452 | https://careers.datadoghq.com/detail/6185452/?gh_jid=6185452 | | |
| greenhouse-datadog:6522865 | https://careers.datadoghq.com/detail/6522865/?gh_jid=6522865 | | |
| greenhouse-datadog:7439152 | https://careers.datadoghq.com/detail/7439152/?gh_jid=7439152 | | |
| greenhouse-datadog:7439573 | https://careers.datadoghq.com/detail/7439573/?gh_jid=7439573 | | |
| greenhouse-datadog:7496237 | https://careers.datadoghq.com/detail/7496237/?gh_jid=7496237 | | |
| greenhouse-datadog:7645709 | https://careers.datadoghq.com/detail/7645709/?gh_jid=7645709 | | |
| greenhouse-datadog:7785319 | https://careers.datadoghq.com/detail/7785319/?gh_jid=7785319 | | |
| greenhouse-datadog:7939294 | https://careers.datadoghq.com/detail/7939294/?gh_jid=7939294 | | |

**Prathamesh, 2026-12-06 20:52:14 EST:** I did not open the 8 URLs in my own browser. The only evidence that they are gone is C1's 404 responses. (Listed under "not checked" in SIGNOFF.md.)

## F. Accept or reject each check's output

Provenance (Prathamesh, 2026-12-06 20:52:14 EST): drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh reviewed it and adopts it.

| Check | Output file | Accept / Reject | Note |
|---|---|---|---|
| C1 live | `demo/10-s3.txt`, `out/evidence.jsonl` | **ACCEPT** | 8 postings remembered as live return 404, and the 2 controls return 200 |
| C2 new | `demo/10-s3.txt` | **ACCEPT** | 42 new IDs confirmed. The possible relist (8401334 vs 7811662, "Senior Sales Engineer", Tokyo) stays flagged for a human, not resolved |
| C3 location (fixed) | `demo/11-s3-offline.txt` | **ACCEPT** | 4 of 400 remembered locations changed (e.g. 8334294 moved from Amsterdam/Dublin to Paris), so the fixed check can fail and did |
| C6 planted 42/99 | `demo/10-s3.txt` | **ACCEPT** | real counts match, and the planted 42 vs 99 mismatch was caught |
| C4 / C5 | unit tests only | **not accepted as evidence on real data** | unit tests only |

## G. Sign-off

Filled in SIGNOFF.md, 2026-12-06 20:52:14 EST. Provenance (Prathamesh, 2026-12-06 20:52:14 EST): drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh reviewed it and adopts it. The signature line is Prathamesh's own statement.

