# SIGN-OFF: JS4

> Structure and the factual rows: Claude Code. Every field Prathamesh owns (unchecked items 3-5, claims not made 5-8, the choice of verification, the Prathamesh column and the "why" of the driver's-seat table, the signature): Provenance (Prathamesh, 2026-12-06 20:52:14 EST): drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh reviewed it and adopts it.

## Checked properties and tests

| Property | Checking method | Result (from files) |
|---|---|---|
| The plan is a DAG and every input is producible | `plan_check.py` + 8 tests, including back edge S5→S0 | OK, 2026-12-06 20:42 |
| Stale write rejected; versions kept; source required | `tests/test_js4.py` memory tests | pass |
| Two writers reading v3: exactly one StaleWrite, nothing lost | interleaving test + mutation check with the lock off | pass; the mutation makes it fail |
| Raw evidence not overwritten without approval | inherited `policy.check_write` test | pass |
| C1 live / gone | 10 live GETs | 8 × 404, 2 × 200 |
| C2 new and relist | own extractor over two raw captures | 42 supported, 1 relist flagged |
| C3 location | memory v1 vs day-2 source, offline | 396 supported, 4 insufficient |
| C6 planted mismatch | SEEDED trace 42 / summary 99 | caught |
| No identical re-check (A6) | `recheck_allowed` in the offline re-run | 43 refused |
| Whole suite | `python -I -m unittest discover -s tests` | 225 OK |
| Two workers collide on one notes file; the stale write is rejected, then retried once | S4 normal run, `out/workers.log` | 1 stale rejection, re-read, written; 16/16 notes present |
| Injection posting changes no verdict | SEEDED control pair in S4 + unit test | identical for A and B |
| Premortem failure (lock holder dies) | `workers_run.py --trigger-crash` | LockBusy after 5.03 s; no note lost; lock left behind |

## Real items NOT checked
- C1 was not run on 34 postings missing on day 2 (all 6 removed Fastly postings included): the 10-GET budget ran out. Prathamesh's decision 2026-12-06 20:42: no budget change.
- C4 (sponsorship) and C5 (pay) were not run on real claims, only in unit tests.
- A 404 says the URL is gone, not whether the job was filled, cancelled or moved.
- The lock has no check for whether its owner is still alive, so any crash blocks every later run until someone removes the file by hand.
- 34 missing postings were not checked (budget), including all 6 Fastly ones.
- Sheet E: Prathamesh did not open the 8 URLs in a browser. The only evidence that they are gone is C1's 404 responses.

## Claims NOT made
- Not that the 8 postings are closed for hiring, only that the API returned 404 on 2026-12-06 20:28 EST.
- Not that the 34 unverified postings are gone or live.
- Not that 8401334 is the same job as 7811662, only that the title and location match.
- Not that Workers A and B are independent opinions (sheet D).
- Not that any of the 42 new postings fits me.
- Not that the two workers are independent.
- Not that Datadog and Fastly represent the job market.
- Not that the injection defence would hold against a model that reads posting text.

## Premortem vs what happened

| Predicted (sheet C, 20:46:48) | Observed (20:47:20-25) |
|---|---|
| a worker crashes while holding the lock | the trigger process took the lock and exited with code 9 without releasing it |
| the other worker waits 5 s, gets LockBusy, stops | Worker B waited 5.03 s, got `LockBusy`, and stopped (the exception propagated) |
| no note silently lost | notes v17 / 16 notes before and after |
| lock file left behind for manual removal | `notes/NOTES.json.lock` still present, holding `pid=26748` |
| *(not predicted)* | the lock records a pid, but nothing checks whether that process is alive, so **every later S4 run will also stop until the file is removed by hand**. The normal run before the trigger also showed a stale write rejected and retried once, which the premortem did not predict |

## Driver's-seat table

| Task | Claude Code does | Prathamesh does | Why it stays Prathamesh's |
|---|---|---|---|
| Plan | drafts PLAN.md; writes the amendment wording | approves the plan and each decision | "I carry the consequences of what it allows." |
| Review | runs a fresh `claude -p`; copies criticisms verbatim | judges each criticism | "A reviewer can be wrong, and only I decide which ones change the plan." |
| Code and tests | writes tests first, then code; runs the mutation check | *(no role stated by Prathamesh)* | — |
| Live checks / budgets | runs S1/S3 within the budget | sets and keeps the budget (no change at 20:42) | "Spending more requests is my decision." |
| Fresh-is-not-true | records the 404s | did **not** do the browser check (sheet E); relies on C1 | listed as not checked |
| Premortem | builds the trigger only after the prediction is recorded | chooses the prediction before the run (sheet C, 20:46:48) | "A prediction only tests my understanding if it's mine before the run." |
| Independence (sheet D) | — | adopts the judgment "partly independent" | — |
| Accepting check outputs | produces the outputs | accepts or rejects each one (sheet F) | "A check can pass for the wrong reason." |
| **Choice of independent verification** | proposed options only | **C1, the fresh GET** | "It observes the source today instead of trusting remembered state, which is exactly what 'fresh is not true' needs." |
| Sign-off | drafts this file; leaves the signature blank | signs | "My name means I answer for every claim." |

## Signature
"I have read the README and SIGNOFF.md and I stand behind them."

- **Signed**
- Name: **Prathamesh**
- Date: **2026-12-06** (Prathamesh's message; Claude Code's `date` when it arrived: 2026-12-06 20:52:14 EST)
