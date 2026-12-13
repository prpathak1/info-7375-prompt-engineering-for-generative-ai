# RUN PLAN: the supervised run, step by step (packet 4 of 10)

> Written by Claude Code, 2026-12-13 ~15:04 EST. **The plan before the run** was [WORKPLAN.md](WORKPLAN.md) §4 (14:15). This file records the steps as they were run, in order, with each step's stop condition and who decided. Packet index: [PACKET.md](PACKET.md).
> JS4's reviewed plan (DAG, budgets, edge conditions) is [JS4 PLAN.md](../js4-plan-evidence-memory/PLAN.md). Its copy here, [PLAN.md](PLAN.md), is unchanged because inherited tests read it.

| # | Step | Stop condition (does not continue if…) | Decided by | Ran (EST) |
|---|---|---|---|---|
| 1 | APPROVAL.md drafted before any gate code | sheet A not approved | Prathamesh (sheet A) | approved 14:17:07 |
| 2 | Tests first (`test_gate`, `test_capture`), shown red, then `eval_gate.py`, `gate.py`, `capture.py` | any test red | Claude Code | 14:22-14:28 |
| 3 | Live capture, 6 GETs | not approved; `PAUSE` present; host off the allow-list; budget used | Prathamesh (6 GETs) | 14:27:16 |
| 4 | Evaluate P1-P8 and propose; ≤ 5 shown | scope violation (refused before reading text) | rules approved in D-9/D-12 | 14:27:23 |
| 5 | Evaluation set X1-X16 on stored data; skip rate reported | an expectation not met (reported, not adjusted) | sheet B | 14:28:43 |
| 6 | SEEDED demo: one changed posting; adversarial attempts | — | Claude Code (labelled SEEDED) | 14:28:14 |
| 7 | REGISTER.md | sheet C not approved | Prathamesh (sheet C) | approved 14:35:16 |
| 8 | Controlled failure: prediction first, then checker (tests first), trigger | prediction not recorded | Prathamesh (sheet D) | 14:35:16 → 14:37:47 |
| 9 | Recovery review and run; then the gate fix (tests first), trigger re-run | Prathamesh has not reviewed the disk state | Prathamesh (recovery); Claude Code (fix) | 14:41-14:54 |
| 10 | Decision on the real proposal | — | **Prathamesh: escalate** | 14:49:05 |
| 11 | Review: predictions first, then a fresh `claude -p` | predictions not recorded | Prathamesh (sheet F) | 14:57:09 → 15:00:13 |
| 12 | Claim graph, packet, link check | an unsupported live claim; a broken link | Claude Code | 15:02-15:04 |
| 13 | Sheet F verdicts, sheet G decision (amended 15:23:35), sheet H sign-off | — | Prathamesh | 15:12:32 → signed 15:23:35 |
| 14 | Commit, push, ZIP | not authorized | Prathamesh | authorized 15:23:35 |

**Budgets:** network 6 GETs (all used, 0 retries); Claude calls inside the agent 0; reviewer calls 1 (US$0.62). Only Prathamesh changes a budget (inherited GATE §2).
