# RUN-PLAN: the loop and the session, as a plan with evidence on every edge (packet 4 of 10)

> Written by Claude Code, 2026-12-19, between 15:21 and 15:26 EST.
> - **Before the build:** the plan was approved as "Plan approved; start now", and the contract was approved in [FINAL-GATE.md](FINAL-GATE.md) at 14:51:26.
> - **This file:** the plan of one agent run (section 1), then the steps of this session as they were run (section 2).
> - [PLAN.md](PLAN.md) is JS4's plan, copied unchanged because inherited tests read it.
>
> Packet index: [PACKET.md](PACKET.md).

## 1. One run of `agent.py run`: steps, dependencies, evidence on edges, stop and refusal paths

```mermaid
graph LR
  S((start)) --> P[pause_check]
  P -- "PAUSE file absent" --> F[fetch: 6 GETs]
  P -- "PAUSE present" --> X7[paused, exit 7]
  F -- "plan host off allow-list (checked before any send)" --> X6[policy_refused, exit 6]
  F -- "budget: request n > max_requests or > 120 s" --> X4[budget_exhausted, exit 4, no proposal]
  F -- "transport error on any request" --> X3[incomplete, exit 3, no proposal]
  F -- "manifest written: 6 requests, sha256 per body" --> V[filter: E-live, E-loc, E-auth, E-kw]
  V -- "verdict per posting, with quoted reason" --> R[propose]
  R -- "0 postings pass or escalate" --> X5[nothing_to_propose, exit 5]
  R -- "proposal written once; fingerprint binds postings, verdicts, code, corpus" --> H[[STOP: awaiting_human, exit 0]]
  H -. "Prathamesh: approve / refuse / defer / escalate (agent.py, typed with !)" .-> G{gate: 9 truths + ledger}
  G -- "all hold" --> OUT[release: lock, log, then file]
  G -- "any false: refusal names the truth" --> N[nothing released]
  V -. "any exception" .-> X2[error, exit 2]
```

- **Dependencies.** Filter needs a complete manifest. Propose needs a verdict for each of the 8 postings. Release needs a human record whose fingerprint matches the recomputed one, and an intact ledger.
- **Stop condition.** A terminal state, or `MAX_STEPS` = 10. No model output takes part (FINAL-GATE D-4, Option A). Code: `agent.py` `TERMINAL`. Tests: `tests/test_final_red.py::TestAgentContract`.
- **Refusal paths are tested.** Exits 4, 5, 6 and 7 each have a test. The off-allow-list test shows that 0 requests are sent.

## 2. This session, in order (EST, 2026-12-19)

| # | Step | Depends on | Stop or refusal if… | Decided by | Evidence | When |
|---|---|---|---|---|---|---|
| 1 | Branch, folder, inherited tests | JS5 `70d74ca` | any red | Claude Code | [demo/00](demo/00-inherited-tests.txt): 306 OK | 14:37-14:38 |
| 2 | Held-out set drawn, before any fix | step 1 | it already exists (refuses) | plan | [demo/01](demo/01-holdout-final-draw.txt) | 14:39:07 |
| 3 | Contract (DRAFT) and red tests | step 1 | — | Claude Code | [demo/02](demo/02-final-red-tests.txt): 21 of 24 red | 14:40-14:45 |
| 4 | Contract approved; premortem recorded | step 3 | not approved | **Prathamesh** | [FINAL-GATE.md](FINAL-GATE.md), [FAILURE.md](FAILURE.md#1-premortem-prathamesh-recorded-2026-12-19-145126-est-before-agentpy-or-any-fix-was-built) | 14:51:26 |
| 5 | Fixes 1-6 and `agent.py`, test-first | step 4 | any red | Claude Code | [demo/05](demo/05-final-tests-green.txt), [demo/06](demo/06-full-suite.txt) | 14:51-14:55 |
| 6 | Dev evaluation | step 5 | an expectation not met (reported, never adjusted) | plan | [demo/07](demo/07-dev-evalset.txt), [demo/08](demo/08-dev-eval.txt) | 14:55-14:57 |
| 7 | Sheets B, E, F | step 6 | — | **Prathamesh** | FRICTIONAL F13 | 15:01:14 |
| 8 | F10 lock, anchor, `verify_ledger`, test-first | step 7 | any red | Claude Code | [demo/12](demo/12-f10-ledger-tests-green.txt) | 15:01-15:04 |
| 9 | Controlled failure triggered (SEEDED) | steps 4 and 8 | prediction not recorded | sheet E2 | [demo/14](demo/14-trigger-ledger-deletion-SEEDED.txt) | 15:04:40 |
| 10 | Reviewed recovery | step 9 | Prathamesh has not seen the disk state | **Prathamesh** | [demo/18](demo/18-disk-state-before-recovery-SEEDED.txt), [demo/19](demo/19-after-recovery-SEEDED.txt) | 15:11:56 |
| 11 | Fix E4, test-first; trigger re-run | step 10 | any red | Claude Code (sheet E4) | [demo/22](demo/22-full-suite.txt): 363 OK; [demo/23](demo/23-trigger-after-fix-SEEDED.txt) | 15:12-15:14 |
| 12 | REAL live run | step 11 ("after the controlled failure is closed") | not authorized | **Prathamesh** (sheet F) | [demo/24](demo/24-agent-live-REAL.txt) | 15:14:29 |
| 13 | Gate decision: **escalate** | step 12 | — | **Prathamesh** | [demo/25](demo/25-gate-decision-REAL.txt) | 15:19:33 |
| 14 | Packet, claims, links | step 13 | an unsupported claim; a broken link | Claude Code | [CLAIM-GRAPH.md](CLAIM-GRAPH.md) | 15:21-15:26 |
| 15 | Review: predictions first, then `claude -p`; findings reproduced | step 14 | predictions not recorded | **Prathamesh** (sheet G) | [AUDIT-NOTE.md](AUDIT-NOTE.md), [demo/31](demo/31-findings-reproduced.txt) | 15:31:54 → 15:35:59 |
| 16 | Labels and verdicts; finding 5 fixed FIRST | step 15 | — | **Prathamesh** | [demo/34](demo/34-fix5-tests-green.txt) | 15:40:50 → 15:42 |
| 17 | Held-out set scored once (fixed and pre-fix evaluators) | step 16 | already scored (refuses) | Prathamesh's order | [demo/36](demo/36-holdout-final-score.txt) | 15:42:33 |
| 18 | Findings 1-4, 9 and part of 10 fixed, test-first; packet corrected | step 17 | any red | Claude Code (Prathamesh chose the fixes) | [demo/39](demo/39-full-suite.txt): 385 OK | 15:43-15:47 |

**Budgets used today:**
- Network: 6 of 6 GETs, 0 retries.
- Model calls inside the agent: 0.
- Reviewer calls: 1 (US$0.68).

Only Prathamesh changes a budget.
