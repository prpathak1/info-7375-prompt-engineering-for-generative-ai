# SIGNOFF: Final Project, Honest Shortlist

> Drafted by Claude Code, 2026-12-19 15:52 EST.
> - **From the files, by Claude Code:** the structure, the "Checked" rows and the "what" columns of the driver's-seat table.
> - **Prathamesh's:** the "Not checked" and "Not claiming" items. They are listed as Prathamesh asked for them, in Prathamesh's message of 15:51:28 (drafted by Claude in claude.ai chat; approved by Prathamesh).
> - **The decision at the bottom is Prathamesh's**, recorded 2026-12-20 15:08:43 EST (time from `date` when Prathamesh's message arrived).
>
> Packet index: [PACKET.md](PACKET.md).

## Checked

Each row was re-checked from the files.

| Item | Method | Result | Evidence |
|---|---|---|---|
| The loop, its exits and budgets | `TestAgentContract` and the budget/policy/pause tests; offline replay; one REAL live run | all pass; the replay and the live run end `awaiting_human` (exit 0) | `demo/39`, `demo/10`, `demo/24` |
| Tools with a permission policy in code | the off-allow-list test sends 0 requests; inherited policy and capture tests | pass | `tests/test_final_red.py`, `tests/test_policy.py` |
| Stop condition independent of a model | code inspection (`TERMINAL`, `MAX_STEPS`, no model call) and its test | pass | claim K2 in [CLAIM-GRAPH.md](CLAIM-GRAPH.md) |
| Human gate bound to the exact proposal | 9 truths plus the ledger; the review fixes for findings 1-4 and 9 | pass; the REAL proposal is refused after Prathamesh's escalation | `demo/38`, `demo/41`, [GATES.md](GATES.md) |
| Controlled failure: predicted, triggered, caught independently, recovered, fixed | the premortem at 14:51:26 came before any code; SEEDED trigger; `verify_ledger`; Prathamesh's recovery; fix E4; re-trigger | the prediction held; caught; recovered; the gate now refuses by itself | [FAILURE.md](FAILURE.md), `demo/14`, `demo/19`, `demo/23` |
| Evaluation that can say no | dev X1-X16; 8 deliberate failure cases; the held-out set drawn before any fix, labelled by Prathamesh alone, scored once | dev 20/20; 8/8; held-out 29/30 correct drops, 0 cheap errors, 1 costly error (F04) | `demo/40`, `demo/36`, [out/HOLDOUT-FINAL-SCORE.md](out/HOLDOUT-FINAL-SCORE.md) |
| Review | predictions first; a fresh `claude -p`; all 10 findings reproduced; Prathamesh's verdicts; the chosen fixes test-first | 10 genuine; findings 1-5, 9 and part of 10 fixed | [AUDIT-NOTE.md](AUDIT-NOTE.md), `demo/31`, `demo/38` |
| Claims are traced to evidence | `python -I check_claims.py` | all live claims supported, each typed (code inspection / program output / model output / human observation) | [CLAIM-GRAPH.md](CLAIM-GRAPH.md) |
| Packet links and quotes | `python -I check_links.py` | PASS. This is a path-and-quote check, not a reading. | `demo/` (latest check output) |
| Privacy | email-address check on the top-level documents (claim F14); user-path scan before commit | none found | FRICTIONAL, the commit entry |
| Clean-clone run | Prathamesh, in a real CMD window, on `d534cfb2` | every README step matched | [STRANGER-RUN.md](STRANGER-RUN.md) |
| Demo | recorded and narrated by Prathamesh; SHA-256 re-computed from the file | `Pathak_Prathamesh_FinalProject_demo.mp4`, 4:30 (ffprobe: 273.1 s), SHA-256 `bbf7e9cb…e6e7f9` (matches); link in the README | [README.md](README.md#demo) |

## Not checked (Prathamesh's list)

1. A fresh-clone run of the final version. The clean clone was run by Prathamesh on commit `d534cfb2`, and every step matched (STRANGER-RUN.md). The later changes (the vendored JS5 evaluator, the README and the sign-off) were checked in the working folder and in a folder-alone copy (`demo/49`), not in a new clean clone. No stranger ran it.
2. F8 (release-file archiving; `verify_release` ignores `approvals/`).
3. Review findings 6, 7 and 8, and the rest of 10:
   - one live run a day;
   - PAUSE re-checked before propose;
   - "write-once" for the append-only logs.
4. Whether Prathamesh opened every packet target. The link checker is not a reading.
5. The `max_seconds` overrun: one request can exceed the 120 s budget.
6. The `agent.decide` crash window: a record can be written before its anchor line.
7. Whether P1 and P2 are good jobs.
8. The DSO's answer on the export-control question.

## Not claiming (Prathamesh's list)

- That the gate is safe to rely on.
- That the evaluator finds real fits.
- That the results generalize beyond these boards and samples.
- That the export-control sentence allows or excludes an F-1 holder.

## Driver's seat

| Part of the work | What Claude did | What Prathamesh did |
|---|---|---|
| Plan and contract | drafted the plan, FINAL-GATE (all DRAFT) and the red tests | approved the plan; approved D-1 to D-18, chose D-4 = no model |
| Building | wrote `agent.py`, the fixes, `verify_ledger.py`, the recovery command and the scripts, test-first | chose which findings to fix and which to leave |
| Evaluation | drew the held-out set (seed fixed, before any fix); wrote the scoring and ran it once | **labelled the 30 held-out postings alone**; decided not to tune (sheet B) |
| Controlled failure | built and ran the SEEDED trigger; showed the disk state | **wrote the premortem prediction first**; reviewed the disk state; **ran the recovery** |
| The live run and the gate | ran the 6 GETs after authorization; showed the proposal and the commands | authorized the run; **escalated the REAL proposal to the DSO**, with Prathamesh's own statement and question |
| Review | built the bundle, ran `claude -p`, reproduced the findings, mapped them | adopted the predictions before the run; **gave the verdicts and the Gap Account** |
| Write-up | drafted the packet, README and FRICTIONAL | wrote the October-change line, the delegation section and the NARROW decision; signs or withholds below |

**Why the human part stays Prathamesh's** (from TRANSFER-REFLECTION section 2, Prathamesh's words): "deciding what counts as a fit for me, reading sponsorship and export-control language, every approve/refuse/escalate decision, and judging whether a reviewer's finding is real. Today the agent caught locations I had missed, but it also introduced a regression that only a review caught, so its work still needs checking."

**Mistakes made by Claude in this project**, all in FRICTIONAL:
- the fix-5 regression (F25);
- a held-out sentence used in a test (F7c);
- the dev-harness double count (F11);
- estimated timestamps written as if read from `date` (F22);
- the `cd` and `&&` commands that did not run (F16, F20).

## Decision

- **Signed.**
- **By:** Prathamesh.
- **Statement (verbatim):** "I have read README.md and SIGNOFF.md and I stand behind them. Signed, Prathamesh, 2026-12-19"
- **When:** Prathamesh dated it 2026-12-19. Claude Code recorded 2026-12-20 15:08:43 EST (time from `date` when Prathamesh's message arrived).
- **Recorded with it:** the demo details (README), and the reworded "Not checked" item 1 above, in Prathamesh's terms.
