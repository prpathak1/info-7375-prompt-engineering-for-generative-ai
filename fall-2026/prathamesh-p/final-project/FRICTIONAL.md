# FRICTIONAL: Final Project (Honest Shortlist), an honest log

Facts only, each with a time from `date` (EST) and the file that shows it. Claude Code writes the entries. Every Claude suggestion is marked **accepted**, **modified** or **rejected** once Prathamesh decides; until then it is **pending**.

## Saturday 2026-12-19

**F1. 13:49:22: the deadline is tomorrow, not in two days.**
- `date` printed Sat Dec 19 13:49:22 EST 2026. The brief (`08_final_project_agentic_system.md`) says the project is due 2026-12-20 at 23:59 ET.
- The original request was to finish on Dec 19 with a buffer day, which is no longer possible. The approved plan finishes Sun Dec 20 at 18:00 ET and keeps 18:00-23:59 as the buffer.

**F2. 13:5x (before "start"): the inherited suite passed in a scratch copy.**
- 306 tests OK in 18.9 s, run in a copy of JS5 in the session scratchpad. The repository was not touched at that point.

**F3. 14:37:00-14:38:05: branch, folder and inherited tests.**
- The branch `prathamesh-p-final-project` was created from `70d74ca` (JS5, 2026-12-13 15:25:08 -0500). The folder is `fall-2026/prathamesh-p/final-project/`.
- Copied from JS5: all `.py` files, `tests/`, `config/`, `fixtures/`, `eval/`, `holdout/`, `prompts/`, `raw/`, `state/`, `memory/`, `probes/`, `.gitignore`, `.gitattributes`.
- **First run: 254 ran, 4 errors.** The cause was missing inputs, not code: `GATE.md`, `PLAN.md` and `out/evidence.jsonl` had not been copied.
- **Second run: 306 ran, 1 error.** `out/decisions.all.v0.3.jsonl` was still missing, because PLAN.md names it as a file input.
- **Third run: 306 OK** (`demo/00-inherited-tests.txt`). The fix was copying those four files from JS5 unchanged. No code was changed, and the js1-js5 folders are unchanged.
- Lesson: "copy what the system needs" includes documents the tests read.

**F4. Why H01-H30 cannot be the held-out set.**
- `holdout/HOLDOUT.json` H01-H30 was drawn 2026-11-25 18:48:28 and labelled 2026-11-25. It was then **scored in JS3**: `../js3-filter-tool-score/SCORE.md` run C7, and `FILTER.md` line 131 says "On the held-out set (SCORE.md, run C7) … 'Reaches me' rose from 2 to 4 (H06 and H15 now flag)".
- After that the JS3 filter was revised (v0.2, then v0.3), and the effect of each revision was reported on the held-out set.
- Those 30 postings have therefore been seen, scored and discussed while the rules were changing, so they can no longer show performance on unseen cases.
- Their labels were also drafted by Claude (`holdout/LABELS.json` provenance: "a score measured against them is partly Claude judging Claude").
- They move to the development set (FINAL-GATE D-15).

**F5. 14:39:07: how the new held-out set avoids that exposure** (`holdout_final.py`, `demo/01-holdout-final-draw.txt`).
- **Population:** the 2026-12-13 OpenAI capture (904 postings), minus every ID in either 2026-11-10 OpenAI capture (the JS3 population the rules were tuned on), minus every ID in `eval/EVAL-SET.json`, `holdout/HOLDOUT.json` and the JS5 capture manifest. That leaves **299** postings that were never in a filter run, label sheet, eval set or proposal. `tests/test_holdout_final.py` checks that the intersection is empty.
- **Drawn before any fix or tuning**, with seed 20261219: 20 from stratum A (28 infrastructure-type titles) and 10 from stratum B (271 others).
- **Write-once:** the second run was refused, exit 2.
- SHA-256 `holdout/HOLDOUT-FINAL.json` = `a50c778b95595ddf5b5bc2b8f7fcde981f65ccceca472457b8e8a08cc522ad75`.
- SHA-256 `LABEL-SHEET-FINAL.md` = `9c279942a17347446f8754fcf2b6d11d623baadb4413a8efb706531a6feb7d88`.
- **Labels come from Prathamesh alone, with no Claude drafting.** This answers JS5 prediction 2 (self-graded evaluation).
- The sheet shows no eval_gate output (tested). The set is scored once, after the fixes.

**F6. 14:39: a limit, observed before any labelling.**
- Only 1 of the 299 unexposed postings has a whole-word "network" title. The held-out set will probably contain very few fit postings, possibly none.
- It can therefore test whether the agent wrongly lets not_fit postings through, and whether it drops anything Prathamesh calls fit or unsure. It **cannot** give a meaningful recall figure. This will be stated as a sample limit and not hidden.

**F7. 14:40-14:41: the red tests and three mistakes in them, all caught before any code was written** (`demo/02-final-red-tests.txt`).
- (a) My helper was named `run`, which shadows `unittest.TestCase.run`, so the whole file crashed with a TypeError. Renamed to `go`.
- (b) The numbering-collision test (review F3) did not reproduce the bug. It deleted record 001 and then wrote a *different* decision, and since the filename includes the decision, nothing collided. It now writes the same decision as the surviving record and fails as expected.
- (c) **A held-out leak, caught and removed.** For a boundary test I used an export-control sentence that I had just read on the label sheet (posting **F19**), and ran `eval_gate.e_auth` on it.
  - Claude Code therefore saw eval_gate's verdict for one held-out sentence.
  - The test was replaced with the JS5 dev sentence (`tests/test_gate.A7`, P6/P8).
  - **The verdict is not written here, so that Prathamesh's label for F19 stays blind.**
  - F19 is flagged as exposed to Claude Code (not to Prathamesh) and will be reported separately when the held-out set is scored.
- Final red state: **24 tests, 21 fail, 3 pass.** The 3 that pass are guards that must stay green: sponsorship offered still passes, the P6 sentence alone still escalates, and "Austin, TX" is still U.S. A fourth guard (SEEDED-demo cannot approve REAL) already holds in JS5.

**F8. Lettering: plan versus the request.**
- In the plan, sheet B was the premortem and sheet D was "model-free or judge".
- Prathamesh's message calls the premortem "sheet D". I followed the message: **sheet D is now the premortem**, and the model-free question is FINAL-GATE D-4, inside sheet A.

**F9. 14:51:26: sheets D and A recorded; sheet C did not arrive.**
- Sheet D: option 1 adopted as Prathamesh's prediction (drafted by Claude in claude.ai chat). Recorded in `FAILURE.md` section 1 before any fix, `agent.py` or `verify_ledger.py` existed.
- Sheet A: D-1 to D-18 approved as drafted, D-4 = Option A (no model in the loop). `FINAL-GATE.md` is marked APPROVED.
- **Sheet C was not supplied.** The message contained the placeholder `<REPLACE WITH MY 30 LINES: F01 ... through F30 ...>` where the 30 labels should have been.
- **No `holdout/LABELS-FINAL.json` was written.** Claude Code does not invent or guess labels.
- The held-out set stays unscored until Prathamesh's own labels arrive. The fixes may go ahead before then, because the labels are blind to eval_gate output either way and the fixes are tuned only on the dev set (D-15).

**F10. 14:51-14:55: fixes 1-6 and agent.py, test-first. Five test corrections, each logged, none made to get a green bar.**
- Code changed: `gate.py` (fixes 1-4), `eval_gate.py` (fixes 5-6), and the new `agent.py`.
- Red, then green: `demo/02` (24 tests, 21 failing) became `demo/05-final-tests-green.txt` (25 tests OK, 1 expected failure).
- **Five tests were changed after the red run. Each change was made BEFORE the fix was run against that test:**
  - (a) Fix 3: the first draft deleted the NEWEST record, but D-10's chain cannot see that by design (premortem). The test now deletes a MIDDLE record. The newest-deletion case is kept as `@expectedFailure` until the controlled failure and its fix.
  - (b) Fix 3 numbering: under D-10, a broken ledger is now *refused* with "ledger broken". The first draft asserted only "no FileExistsError".
  - (c) Fix 6: the first draft said "Bengaluru, IN" gives **skip**, but the approved D-13 says an ISO-colliding code **escalates**. The test now follows D-13. These were contradictions in my own drafting between the test and the contract.
  - (d) Test harness: the agent tests now copy `gate.CODE_FILES` into their temp root, because the gate hashes code from root.
  - (e) Two inherited JS5 tests encoded behaviour the approved fixes change on purpose. `test_defer_blocks_and_never_extends_expiry` now expects "truth 2: deferred until" (fix 4), and a new test keeps its expiry intent. `test_code_change_invalidates` now edits `gate.py`, because `filter.py` is no longer hashed (fix 1).
- One bug in my own code: `agent.py` compared a Windows short path (`PRATHA~1`) with a long one. Both are now resolved with `realpath`.
- **Full suite: 338 tests OK, 1 expected failure** (`demo/06-full-suite.txt`, 14:55:45).
- Code SHA-256: `agent.py` e12b813d…24da8, `gate.py` d405c2a3…15d3, `eval_gate.py` ae52ca57…bba.

**F11. 14:55-14:57: dev evaluation** (`demo/07-dev-evalset.txt`, `demo/08-dev-eval.txt`, `demo/09-dev-costly-errors.txt`).
- EVAL-SET X1-X16: 20/20 still match after the fixes.
- Deliberate failure cases (D-17): **8/8** behaved as expected.
  - Case 6 (injection) is weak. Both postings skip on E-kw (1 real skill), and the rules never read instructions, so "same verdict" was always going to hold. It shows the absence of a model, not resistance to injection.
- H01-H30 as DEV, scored before (JS5 `eval_gate.py`) and after (this folder):
  - **identical: 6/30 reach me in both.**
  - **Costly error: H02 (unsure) is dropped by E-kw**, with "0 real skill(s); boilerplate-only: ['DNS']".
  - Cheap errors: H05, H14, H23, H24, H26 are not_fit but reach me.
  - The fixes did not move any of these 30. They target gate integrity and wording that these postings do not contain.
- **My own harness bug, caught by looking at the costly errors.** The first `dev_eval.py` built the boilerplate corpus keyed by position, so one posting stored in three captures counted three times. That turned H03's own skill sentences into "boilerplate" and dropped H03 (labelled **fit**). It is now keyed by posting id, as `gate.build_proposal` does, and H03 passes. The injection case's synthetic location ("San Francisco", no state) was also fixed. Both drafts' outputs were overwritten. This entry is their record.

**F12. 14:57:30: the full loop, offline** (`demo/10-agent-replay.txt`).
- `python -I agent.py run --replay raw/2026-12-13/capture...json --corpus cloudflare=...` returned `awaiting_human`, exit 0, in 4 steps.
- Output: 8 evaluated, 5 skipped, P1/P2 pass, P6 escalate. This is the same outcome as the JS5 REAL proposal of 2026-12-13.
- The new fingerprint is `89d342fb…4836`. It differs from JS5's because evals are now bound.
- It is a **replay** of a capture that expired 2026-12-14 14:27, so truth 4 refuses any release. It is not a decision request.

**F13. 15:01:14: decisions on sheets B, E and F; sheet C deferred.**
- Provenance, as Prathamesh stated it: the recommendations were drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh approved them.
- **Sheet B: option 1, no tuning.** H02 is recorded as a **known costly error**: E-kw drops it because its only skill sentence (DNS) is repeated boilerplate. The held-out set will be scored on the code as it is now. Also: **F10 (lock around release) is in**, test first. **F8 (release-file archiving) is out** and goes under "Not checked".
- **Sheet E, all approved:**
  1. `runs/decisions.jsonl` (append-only, one line per decision) and `verify_ledger.py` (imports nothing from gate.py), tests first.
  2. The trigger, on SEEDED data only under `seeded/final-demo/<time>/`, exactly as described.
  3. Recovery option (a): Prathamesh reviews the disk state and runs the command personally.
  4. The fix afterwards: the gate keeps `out/decisions.jsonl` and refuses when it holds more decisions than `approvals/`, test first.
- **Sheet F:** the live run (6 GETs) is authorized, to run only after the controlled failure is closed. Claude Code shows the proposal and the `!` commands and runs none of them.
- **Sheet C:** the labels will come in a separate message. The held-out set is not scored until then.

**F14. 15:01-15:06: F10, the anchor, the trigger and the recovery command, each test-first.**
- **F10:**
  - `gate.release` now takes `out/release.lock` (O_EXCL) BEFORE `check_release` and frees it in `finally`. A stale lock refuses until a person removes it.
  - A naive `captured_at` now raises GateRefused at propose instead of TypeError at truth 4.
  - Red to green: `demo/11` to `demo/12`. The concurrency test widens the window with a 0.3 s sleep between check and append. Without the lock both threads would log.
- **E1:** `agent.decide` plus `runs/decisions.jsonl`, and `verify_ledger.py`.
  - One test failed after the code was written: `test_imports_nothing_from_gate`. The cause was the docstring ("imports nothing from gate.py" contains "from gate"), not an import. I reworded the docstring and left the test unchanged.
- **E2, the trigger (15:04:40):** the prediction held (FAILURE.md section 3).
  - The SEEDED manifest copy has `captured_at` reset to the trigger time. Without that, truth 4 (expired 2026-12-14) would have refused for a different reason and hidden the failure.
  - The record timestamps (`approved_at` 15:04:41 and 15:04:42) come from the trigger's start time plus 1 s and 2 s, not from the wall clock at writing (15:04:48).
- **E3 design point, found before building the recovery.** Re-recording the refusal makes a file with the SAME name (`…002.refuse.json`, seq 2). Without a reviewed-recovery record, `verify_ledger` would report it as CHANGED forever.
  - So `agent.py recover-ledger` writes `runs/ledger-recoveries.jsonl` FIRST: who reviewed, which record was lost, and its anchored sha256.
  - `verify_ledger` then reports RECOVERED as a note. It does so only when that line exists AND a later anchor line matches the file now on disk.
  - An unreviewed quiet re-recording still FAILS (tested).
  - The recovery restores only a lost **refusal** and only the **newest** record. Anything else is refused and left for a person.
- **Full suite: 358 OK, 1 expected failure** (`demo/17-full-suite.txt`, 15:06). The expected failure is the premortem test, which stays expected until fix E4.
- SHA-256: `agent.py` 70d55285…5812, `gate.py` 47bb2b68…4b35, `verify_ledger.py` 909ea76d…16ae.
- **Open:** the SEEDED raw copies under `seeded/final-demo/*/ledger/raw/` are not yet in `.gitignore` with a sha256 list, as JS5 did for `seeded/js5-demo/`. That is to be done before any commit.

**F15. About 15:10:52 (when Claude Code saw it): Prathamesh reviewed the disk state.**
- Prathamesh ran, with `!`: `ls` of `approvals/`, `cat runs/decisions.jsonl`, and `python -I verify_ledger.py --root seeded/final-demo/20261219T150440/ledger`.
- The output Prathamesh saw matched `demo/18`: one record on disk (001 approve), two anchor lines (approve, refuse), and **verify_ledger FAIL: MISSING …002.refuse.json**.
- The output arrived on stderr, not stdout: the session's `!` runner reported every line under bash-stderr. That is how the session displayed it, not an error.
- The recovery command has not been run yet.

**F16. About 15:11: the first recovery attempt did not run.**
- Prathamesh ran the command from my first message, which began `cd fall-2026/prathamesh-p/final-project &&`.
- The shell was already inside `final-project/`, so `cd` failed ("No such file or directory") and `&&` stopped the chain.
- Checked at 15:11:04: `approvals/` still holds only 001, and `runs/` holds only `decisions.jsonl`. No `ledger-recoveries.jsonl` was written and nothing changed.
- My fault: I had already given the `cd`-free version in my second message, but the first one was still on screen.
- About 15:11:22, a second attempt: the verify command from my first message, still with `cd fall-2026/prathamesh-p/final-project &&`, failed the same way. Neither the recovery nor the verify ran, and the disk is unchanged (checked 15:11:22). The shell's folder is `.../fall-2026/prathamesh-p/final-project`.

**F17. 15:11:56: Prathamesh ran the reviewed recovery. Verified at 15:12:04** (`demo/19-after-recovery-SEEDED.txt`).
- Prathamesh ran `python -I agent.py recover-ledger … --reviewer Prathamesh --statement "I reviewed approvals/ and runs/decisions.jsonl: refusal 002 was deleted after it was anchored; restoring the refusal"`.
- It wrote `runs/ledger-recoveries.jsonl` first, then `approvals/…002.refuse.json`. The new record has seq 2, chains to 001, and its approver is SEEDED-demo, because that is the label's approver. The reviewer is in the statement and in the recovery line.
- Read-only checks by Claude Code afterwards:
  - the gate refuses again: "truth 2: refused by SEEDED-demo … a refusal is final";
  - `verify_ledger` PASSES (3 anchor lines, 2 records), with the NOTE "RECOVERED … restored as refuse after review by Prathamesh at 15:11:56".

**F18. 15:12-15:14: fix E4, test-first** (FAILURE.md section 5).
- One of my red tests was too weak. `test_deleting_the_newest_defer_is_refused_too` passed BEFORE the fix, because the remaining defer refused on its own. I tightened it to require the gate-log reason before writing the code, and it then failed as it should.
- After the fix, the premortem test became an unexpected success, and I removed its `@expectedFailure`.
- `test_trigger_state_is_what_the_premortem_predicted` asserted the pre-fix "releasable", so it failed after the fix. It is now `test_trigger_state_after_fix_e4`.
- Full suite: **363 OK** (`demo/22`).
- Trigger re-run at 15:14:04: the gate now refuses by itself, and `verify_ledger` still fails independently.
- Known limit (FAILURE section 5): deleting a record plus the last line of both logs is not detected.

**F19. 15:14:29-15:14:33: the REAL live run, authorized by Prathamesh at 15:01:14 (sheet F)** (`demo/24-agent-live-REAL.txt`).
- **Command:** `python -I agent.py run --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json`. The corpus is the same stored board JS5 used for its REAL proposal. It feeds only the boilerplate rule of E-kw.
- **Requests:** 6 of 6 GETs, all HTTP 200, no errors. Manifest: `raw/2026-12-19/capture.20261219T151429-d8c34e.json`.
- **Result:** `awaiting_human`, exit 0. Proposal `0fe6dd47…bd45`, expiring 2026-12-20 15:14:29.
  - 8 evaluated, 5 skipped, 1 escalated, 2 passed.
  - Shown: P1, P2 (pass), and P6 (escalate, on the export-control sentence).
- **A change since Dec 13:** P7 (8159206) returned **200** today. On 2026-12-13 it returned 404. It is skipped now on E-loc (Lisbon), not on E-live.
- **Nothing was decided or released.** Prathamesh makes the decision personally (sheet F).

**F20. 15:19:33: Prathamesh's REAL gate decision was to ESCALATE** (`demo/25-gate-decision-REAL.txt`, checked read-only at 15:19:38).
- Prathamesh typed the command personally with `!`, through `agent.py escalate`, as approver `Prathamesh`. Record: `approvals/0fe6dd47….001.escalate.json`.
- **Statement:** "I read the proposal. P1 and P2 look like real fits, but the approval covers all three and P6's export-control sentence still cannot be resolved, so I am not releasing this list."
- **Escalated to:** "international student office (DSO)". **Question:** "Can an F-1 student on OPT be hired for a role whose posting says it may require access to information protected under U.S. export control laws (EAR)?"
- **Checks:**
  - The gate refuses: "truth 2: the last decision is 'escalate' to international student office (DSO)…".
  - `verify_ledger` PASSES: 1 record, 1 anchor line, and the gate's own log agrees.
  - Nothing was released: no `out/RELEASED-SHORTLIST.md` and no `out/releases.jsonl`.
- **Observation (Claude Code):** this decision exposes a limit of the design. Approval is all-or-nothing per proposal, so two postings Prathamesh judged real fits are held back by the third. Prathamesh's own statement names this. It belongs in TRANSFER-REFLECTION (ship/narrow) and the Gap Account; nothing was changed.
- The question goes to the DSO as a role. No one was contacted by the agent.
- About 15:20: Prathamesh ran the check command I had given: `agent.py check … && python -I verify_ledger.py`. The check printed the same REFUSED (truth 2, escalate). Because `check` exits 1 when it refuses, `&&` skipped `verify_ledger`. My mistake in writing the command: it should have used `;`. `verify_ledger` had already passed at 15:19:38 (`demo/25`).

**F21. ~15:23: the claim checker could not read `demo/08`.**
- `python -I check_claims.py` marked F5 and F6 unsupported with "UnicodeDecodeError: 'utf-8' codec can't decode byte 0x97".
- Cause: `dev_eval.py`'s output was redirected through the Windows console encoding (cp1252). Byte 0x97 is the dash in H11's title.
- Fix: the original bytes were kept as `demo/08-dev-eval.cp1252-original.txt` (sha256 21044ea2…dd82), and a UTF-8 conversion was written to `demo/08-dev-eval.txt` (9d5c5d60…3922). The content is the same; only the encoding differs. Claims re-checked: 23 supported, 0 unsupported.
- Not changed: the other `demo/` files, which were already valid UTF-8 (checked).

**F22. 15:21-15:26: the packet.**
- **Git-ignore.** SEEDED raw copies under `seeded/final-demo/*/ledger/raw/` are now git-ignored, with 16 sha256s in `seeded/final-demo/IGNORED-COPIES.sha256` (15:21:38). `git check-ignore` confirmed it.
- **`check_claims.py`.** Every claim must now carry one of four types: code_inspection, fixture_output, model_output, human_observation. The change was test-first (red: `demo/26`; green: `demo/27`). `CLAIMS.json` has 23 claims: 5 code inspection, 14 program output, 0 model output, 4 human observation. All are supported.
- **The ten documents:** BRIEF, DATA-BOUNDARY, ACTION-SURFACE-MAP, RUN-PLAN, GATES, FAILURE, EVIDENCE (with CLAIM-GRAPH), ARTIFACT, AUDIT-NOTE, TRANSFER-REFLECTION. Also PACKET, README and the STRANGER-RUN template. `check_links`: 20 files, 108 links, 0 problems (`demo/28`).
- **The four-way split, one choice of mine.** The brief's "fixture output" category is used for all program output, including the one REAL live run, which is labelled REAL and "not a fixture". I did this rather than invent a fifth type.
- **Left blank for Prathamesh:** the October-pitch change (README); AUDIT-NOTE sections 1, 3 and 5; TRANSFER-REFLECTION sections 2 and 3; the sign-off.
- **The `claude -p` review was NOT run** (Prathamesh's instruction: sheet G first).
- **My mistake, corrected at 15:27.** The document headers first said "~15:25" to "~15:46", and this entry said 15:48. Those times were my estimates while writing, not readings from `date`. `date` showed 15:26:19 when the packet was finished, so every header now says "between 15:21 and 15:26 EST".

**F23. 15:27: two limits Claude Code knows of before the review, disclosed now so the review cannot be credited with them.**
- (a) **`max_seconds` can be overrun.** The 120 s budget is checked BEFORE each request, but one request can take up to the 30 s transport timeout. A run can therefore last up to about 150 s plus processing. Not fixed.
- (b) **`agent.decide` has a crash window.** It writes the gate record (and the gate's own log line) first, then the `runs/decisions.jsonl` anchor. A crash between the two leaves a record with no anchor: `verify_ledger` reports UNANCHORED (FAIL) while the gate still treats the record as valid. That is the safe direction, but it is unrepaired. Not fixed.
- Suite at 15:26: **366 OK** (`demo/30`). Claims 23/23; links 108, 0 problems.

**F24. 15:31:54: sheet G recorded before the review.**
- Three predictions (drafted by Claude in claude.ai chat; adopted by Prathamesh): (1) a forged recovery passes verify_ledger; (2) replay of a hand-edited manifest yields a REAL proposal; (3) the fix 5 and fix 6 rules over-match. Recorded in AUDIT-NOTE section 1.
- Bundle approved: agent.py, gate.py, eval_gate.py, verify_ledger.py, FINAL-GATE.md, FAILURE.md. Command approved as described.

**F25. 15:32-15:36: the `claude -p` review ran. 10 findings, all reproduced, one of them a regression I made** (AUDIT-NOTE section 2).
- **Run:** 15:32:22-15:35:09, exit 0, 1 turn, US$0.68, stderr empty. Bundle sha256 `b0f7a401…1d53`. The privacy scan of the bundle found 0 user paths and 0 emails.
- **Reproduced read-only at 15:35:59** (`demo/31-findings-reproduced.txt`). Nothing was fixed.
- **Finding 5 is my mistake.** At 14:52 I added the fix-5 pattern by replacing the beginning of a line in `eval_gate.py` and ending my insertion with a `#` comment. The rest of the original line, `r"not sponsor", r"will not sponsor", r"unable to sponsor",`, ended up inside that comment.
  - Result: "Cloudflare will not sponsor work visas for this role." now gives **pass**, where JS5 gave **skip**.
  - The red/green tests did not catch it: they tested only the three new sentences, not the phrases already in the list. The dev set X1-X16 has no sentence with those phrases, so it stayed 20/20.
  - The REAL live proposal (15:14) evaluated P1-P8 with this code. **Checked at 15:37:04** (`demo/32-lost-phrases-in-live-capture.txt`): none of the 8 captured postings contains "not sponsor", "will not sponsor" or "unable to sponsor", so today's verdicts were not affected. The bug is real; it simply had nothing to hit in this capture.
- **My reproduction script had a bug too.** It reported the `filter.py` docstring point (finding 10) as False because it searched only the first paragraph. `grep` shows `gate.py:25` names `filter.py`. Noted in AUDIT-NOTE.
- **Predictions vs findings (Claude Code's count):** prediction 1 not raised as stated; prediction 2 raised (finding 3); prediction 3 partly raised (findings 5 and 8).
- **Packet statements now contradicted** are listed at the end of AUDIT-NOTE section 2. They have not been edited yet, pending Prathamesh's verdicts.

**F26. 15:40:50: sheet C labels and sheet G verdicts arrived.**
- **Labels.** Prathamesh's 30 held-out labels ("my own labels made alone, no Claude drafting") were recorded verbatim in `holdout/LABELS-FINAL.json` (write-once; sha256 `3bc56838…6df6`). Counts: **29 not_fit, 1 unsure (F04), 0 fit.**
- **Verdicts.** All 10 findings GENUINE: 7 low impact; 8 predates this project; 5 is a regression from this project. Gap Account recorded. Both were drafted by Claude in claude.ai chat and approved by Prathamesh (AUDIT-NOTE sections 3 and 5).
- **Fix order decided by Prathamesh:**
  1. Finding 5 first.
  2. Then score the held-out set ONCE on the fixed evaluator, also reporting the pre-fix verdicts; nothing changes after scoring.
  3. Then fix findings 1, 2, 3, 4 and 9, plus two parts of 10 (the CLI budget cap and the docstring).
  - Not fixed: 6, 7, 8 and the rest of 10.

**F27. 15:41-15:43: finding 5 fixed, then the held-out set scored ONCE.**
- **Finding 5.** The pre-fix evaluator was saved first as `holdout/scoring/eval_gate.pre-fix5.py` (sha256 `ae52ca57…`). Then the red tests ran (`demo/33`, 4 failing).
  - One test sentence also contained "will not sponsor", so it did not isolate "not sponsor". I tightened it before the fix.
  - The fix moved the comment onto its own line and restored the three phrases (`eval_gate.py` sha256 `6118c838…`).
  - Green: `demo/34`. Suite 370 OK (`demo/35`). Dev set still 20/20.
- **Held-out set, scored once at 15:42:33** (`python -I score_holdout_final.py`; `out/HOLDOUT-FINAL-SCORE.md` sha256 `57ddd346…`, `.json` `b574a150…`; `demo/36`). A second run was refused (exit 2).
  - **Correct drop 29/30. Cheap errors 0. COSTLY errors 1: F04** ("2026 Data Center OpenHouse, Eastland, Texas", labelled unsure), dropped by E-kw because the title has no network term. Correct reach 0.
  - The pre-fix evaluator gives the same verdict on all 30.
  - **F19 (exposed to Claude Code):** skipped by E-auth ("export control") and also by E-kw (title). Prathamesh labelled it not_fit. The exposure did not touch the label, and the verdict would be skip on the title alone.
- **What this score cannot show.** The evaluator skipped **all 30** (E-kw 23, E-loc 6, E-auth 1). With 29 not_fit labels, "skip everything" would score the same 29/30. The sample shows no evidence that the evaluator lets a real fit through. It does show that the title rule drops at least one posting Prathamesh was unsure about. Nothing was tuned after scoring.

**F28. 15:43-15:47: review findings 1-4, 9 and part of 10 fixed, test-first; the packet corrected.**
- **Red:** `tests/test_review_fixes.py`, 15 new tests failing (`demo/37`). **Green:** 19 OK (`demo/38`).
- **Changes:**
  - `record_decision` checks the gate's log before appending (1).
  - The log is compared by (seq, file, sha256), and the file name must match the decision (1, 2).
  - A refusal the gate ever logged is final (1).
  - `build_proposal` refuses incomplete or unlabelled manifests (3).
  - D-9 is checked at decide and release (4A).
  - Truth 3 re-runs the evaluator (4B).
  - `defer_until` is validated (9).
  - Budgets above D-3 are refused before any request (10).
  - The `gate.py` docstring is corrected (10).
  - `recover-ledger` now passes `recovering=<seq>`. That is the one allowed re-record, same decision only.
- **Three older tests changed, because the approved fixes change what they asserted:**
  - `test_e4_gate_log::test_restoring_the_same_seq…`: a plain re-record is now refused; only `recovering=2` restores.
  - `test_gate::test_defer_blocks_and_never_extends_expiry`: a defer past expiry (+48 h) is now refused when recorded.
  - `test_recover_ledger::test_unreviewed_rerecording…`: the gate now refuses the quiet re-record; verify_ledger reports MISSING instead of CHANGED.
- **Full suite: 385 OK** (`demo/39`, 15:46:07). Dev set 20/20; dev_eval unchanged; 8/8 (`demo/40`).
- **The REAL proposal `0fe6dd47…` is still refused at truth 2 (escalate)** (`demo/41`).
  - Because `gate.py`, `agent.py` and `eval_gate.py` changed after it was made, truth 7 would also refuse it now.
  - A new live run would be needed for any approvable REAL proposal. **None was run.**
- **Packet corrected, each with a dated note** ("Correction 2026-12-19 15:47"):
  - GATES "Binding" and the limits list;
  - FAILURE section 5;
  - FINAL-GATE: a new "Amendments after approval" section covering D-3, D-5, D-6, D-9, D-11 and D-12;
  - AUDIT-NOTE section 4.
  - Also updated: EVIDENCE, README, RUN-PLAN and the TRANSFER facts.
- **Checks:** claims 31/31 supported (8 new, including the first **model output** claim, M1); links 126, 0 problems.

**F29. 15:51-15:57: Prathamesh's write-ups, the sign-off draft and the pre-commit checks.**
- **15:51:28, recorded verbatim:** the README October-change line, and TRANSFER-REFLECTION sections 2 and 3 (**NARROW**). Provenance: drafted by Claude in claude.ai chat; approved by Prathamesh.
- **SIGNOFF.md drafted:**
  - the structure and the Checked rows, from the files;
  - Not checked and Not claiming, as Prathamesh listed them;
  - the driver's-seat table;
  - **Signed/withheld left blank.**
- **README:** the commands rewritten for Git Bash and Windows CMD, with the expected output of each step. Re-run at 15:52 (`demo/43`): the replay run, status, the held-out scorer refusing a second run, and verify_ledger.
- **`.gitattributes`:** `raw/**`, `holdout/**`, `demo/**` and `eval/**` are now byte-exact (`-text`), so a Windows clone does not change their recorded sha256s.
- **Privacy:**
  - `redact_paths.py --apply` (the JS5 rule, Prathamesh's decision of 2026-11-25) replaced 38 Windows home-path matches in saved test outputs, then 4 more in `demo/44`. The re-scan finds 0. There is no account email anywhere in the folder.
  - `demo/18` still shows the file owner "Prathamesh P" in an `ls -la` listing. That is the account name, not a path. Left as is.
- **Not valid UTF-8, left as is:** `demo/37` and `demo/40` were captured through the Windows console encoding. No claim reads them.
- **Pre-commit checks:**
  - suite 385 OK (`demo/44`);
  - claims 31/31 (`demo/45`);
  - links 133, 0 problems (`demo/46`), after fixing one anchor in ARTIFACT.md that pointed at the README's old heading.

**F30. 15:59:14-15:59:24: committed and pushed** (authorized by Prathamesh, 15:51:28).
- Commit `d534cfb2e402193eed3d662e5f722741449e05b0`, "Final project: Honest Shortlist (pre stranger-run and demo)", on `prathamesh-p-final-project`: 264 files, all under `fall-2026/prathamesh-p/final-project/`.
- The untracked `final-project-film*/` folders were not added.
- Pushed to `fork` (`github.com/prpathak1/…`). `git ls-remote fork refs/heads/prathamesh-p-final-project` returned `d534cfb2…05b0`, the same as local `HEAD`.
- Git warned that it stores some text files with LF where the working copy has CRLF. The byte-exact evidence folders are marked `-text`. Code hashes recorded in proposals can therefore differ on another machine (the README says so).
- This entry was written after the commit, so it is not in `d534cfb2`. It goes in the next commit.

**F31. About 16:03-16:12: Prathamesh's clean-clone run, and the changes it led to.**
- **Run.** Prathamesh ran it personally in a real CMD window on `C:\strangerfc`, commit `d534cfb2`, at about 16:03-16:08, without Claude Code. Every README step matched: 385 OK in 21.9 s; replay `awaiting_human`; check REFUSED at truth 2; verify_ledger PASS; 20/20; 8/8; the scorer refused; claims 31/31; links 0 problems.
- **No stranger was available.** That is recorded, together with the limit that the builder knows what to expect (STRANGER-RUN.md).
- **Findings and changes:**
  1. Clone size about 927 MB: README warning added. The shallow-clone suggestion is marked "not measured".
  2. Many expected FAIL, REFUSED and ConfigRefused lines appear during the tests: README now says all are expected if the run ends with `OK`.
  3. Replay fingerprint `da2e8568…` (clone) vs `8d343d96…` (working folder): recorded as observed.
  4. H11's dash shows as a blank in CMD: noted in the README as a display quirk.
  5. "Access is denied" came from Prathamesh's own command, not a README step: no change.
  6. **The ZIP holds `final-project/` alone, but `dev_eval.py`, `tests/test_review_fixes.py` and `review/verify_findings.py` read `../js5-gate-register-run/`.**
     - Red: `tests/test_folder_alone.py`, 4 tests (`demo/47`).
     - JS5's `eval_gate.py` was vendored to `vendor/js5-gate-register-run/eval_gate.py`. Its sha256 `75a53603…612e` equals the blob at commit `70d74ca` (checked with `git show`). It is recorded in `vendor/SHA256SUMS` and `vendor/README.md`, and `vendor/**` is byte-exact.
     - The three readers were repointed. Green: `demo/48`.
- **Folder-alone proof, 16:10** (`demo/49`): `final-project/` was copied into an empty scratch folder.
  - suite `Ran 389 tests … OK (skipped=1)`;
  - `dev_eval` 8/8;
  - claims 31/31;
  - **check_links: 9 problems**, all links into `../js1-contract-and-watch/` and `../js5-gate-register-run/` packet documents. Not changed: the README now states that check_links needs the full clone.
- **Not re-tested:** the changes after `d534cfb2` have not run in a new clean clone.

## Sunday 2026-12-20

**F32. 15:08:43, then re-sent ~15:10: the demo and the sign-off.**
- **Demo.** Prathamesh recorded and narrated it personally; the outline and script were drafted by Claude in claude.ai chat, as Prathamesh stated. File: `Pathak_Prathamesh_FinalProject_demo.mp4` (99,716,152 bytes, in Downloads; kept out of git and the ZIP).
  - SHA-256 given by Prathamesh: `bbf7e9cb…e6e7f9`. **Re-computed by Claude Code from the file: it matches.**
  - Prathamesh's first message at 15:08 left two template fields unfilled ("M:SS" and "PASTE THE LINK"). Claude Code measured the length with `ffprobe` (273.1 s) and marked the link "not yet provided". It did not invent one.
  - Prathamesh then stopped that step and re-sent the message with **Length 4:30** and the **OneDrive link**. Both are recorded as given. The README also notes the `ffprobe` measurement (273.1 s = 4:33).
  - **The link contains Prathamesh's Northeastern account name** (not repeated here). It is in the README because Prathamesh asked for it there. Viewing it may require a Northeastern login.
- **Sign-off.** Recorded verbatim in SIGNOFF.md: "I have read README.md and SIGNOFF.md and I stand behind them. Signed, Prathamesh, 2026-12-19". The README header and the PACKET no longer say "not yet signed".
  - "Not checked" item 1 is reworded as Prathamesh asked: the clean clone was run by Prathamesh on `d534cfb2`; the later changes were checked in the working folder and a folder-alone copy, not a new clean clone.
  - New Checked rows: clean-clone run, demo.
- **A run record that I did not make:** `runs/20261220T145637-24ee5e-awaiting_human.json`, plus its trace. It is a replay at 14:56 today with fingerprint `8d343d96…` (the proposal already existed), most likely run during the demo recording. Kept as evidence.
- **Housekeeping.** `review/verify_findings.py` had been rewritten with CRLF line endings by my 16:09 edit. Because `review/**` is stored byte-exact, that showed as a whole-file diff. It is converted back to LF; the content is unchanged.

**F33. 15:15:20-15:18:35: the signed commit, Claude Code's verification clone, and the first ZIP.**
- Commit `5c7e4262e86f5ba44728705b105b4496ab87b739`, "Final project: Honest Shortlist (signed)": 26 files, this folder only. Pushed to `fork`; `git ls-remote` and local `HEAD` agree.
- **Claude Code's own verification clone** (not the stranger run) into `C:\fpfc` at 15:15:30-15:16:39:
  - `git clone --branch prathamesh-p-final-project …` gave `HEAD` 5c7e4262;
  - Python 3.13.1;
  - **389 tests OK**, verify_ledger PASS, claims 31/31, links 141 with 0 problems.
  - The folder was left in place for Prathamesh to delete.
- **ZIP 1:** `Downloads\Pathak_Prathamesh_INFO7375_FinalProject.zip`, made by `git archive --format=zip --prefix=final-project/` from `5c7e4262:fall-2026/prathamesh-p/final-project`.
  - 10,309,246 bytes, 279 files, SHA-256 `9a37d609…615af`.
  - Audited: no `__pycache__`, MP4, SEEDED raw copies, real `resume.json`, credential-like names or lock file; no home paths or NEU email addresses. The account name appears only in the README demo link.
  - **Superseded** by the ZIP built from the next commit (F34).

**F34. ~15:23-15:27: the demo link changed, and stale wording was fixed.**
- **Link.** Prathamesh gave a new OneDrive sharing link (`/:v:/g/personal/…/IQBnDO8J…`). It replaces the 15:10 link (`/:v:/r/personal/…/Documents/…mp4?d=w09ef…`) in README.md, the only file that held the URL; PACKET and SIGNOFF point to the README. The new link also contains Prathamesh's Northeastern account name.
- **Stale wording, found by searching every top-level .md** for "pending", "not yet", "still open", "not run yet", "Prathamesh to state", "blank" and "has NOT run". Fixed only where it was no longer true:
  - ACTION-SURFACE-MAP: the reviewer row said "not yet"; now "yes, 15:32:22-15:35:09".
  - BRIEF: "Not yet scored: the labels are pending"; now the held-out result and its limit.
  - DATA-BOUNDARY: `LABELS-FINAL.json` "(not yet written)"; now "(written 2026-12-19 15:40:50)".
  - FAILURE section 4 heading: "pending Prathamesh's review"; now "reviewed and run by Prathamesh".
  - AUDIT-NOTE header: "The review in section 2 has NOT run"; now the order kept (predictions 15:31:54, then the review).
  - AUDIT-NOTE: "left as written until Prathamesh's verdicts"; now "corrected after Prathamesh's verdicts … 15:47".
  - PACKET "Still open in the packet: AUDIT-NOTE sections 1, 3 and 5 …"; now "nothing", with what was completed.
  - SOURCES: seven log rows whose decision column said "pending". Each now says "pending at the time; …" plus when it was decided. The history is kept.
- **Left unchanged, because still true:**
  - the definition of the label "unknown" ("Not yet classified") and its PACKET quote;
  - the README "Still open: nothing in the folder";
  - the H11 "blank" display quirk;
  - the inherited JS2 GATE.md wording;
  - all FRICTIONAL history.

## Claude suggestions and their fate

| When | Suggestion | Status |
|---|---|---|
| 13:5x | The plan (sections 1-8), finish Sun 18:00 | **accepted** ("Plan approved; start now") |
| 14:45 | FINAL-GATE D-1 … D-18 (all DRAFT) | **accepted** as drafted, D-4 = A (14:51:26) |
| 14:45 | Premortem options 1-5 (sheet D) | **accepted**: option 1 (14:51:26) |
| 14:45 | D-13: ISO-colliding state codes escalate | **accepted** (14:51:26) |
| 14:58 | Sheet B option 1 (no tuning); F10 in; F8 out | **accepted** (15:01:14) |
| 14:58 | Sheet E: anchor + `verify_ledger.py`, the trigger, recovery (a), the gate fix | **accepted** (15:01:14) |
| 14:58 | Sheet F: live run after the controlled failure closes | **accepted** (15:01:14) |
| 15:15 | Recovery command (a) for the SEEDED ledger | **accepted**: run by Prathamesh at 15:11:56 |
| 15:27 | Review bundle (6 files) and command | **accepted** (15:31:54) |
| 15:37 | The 10-finding mapping; finding 5 one-line fix | **accepted**: all 10 GENUINE; fixes chosen by Prathamesh (15:40:50) |
| 15:48 | Draft SIGNOFF structure and checked rows | **accepted**: requested at 15:51:28 |

## Unresolved

- No stranger-run person has been named yet.
- Sheet C labels: the message carried a placeholder, so they are still missing (F9).
- H02 (dev, unsure) is dropped by E-kw: a known costly error, not tuned (sheet B, 15:01:14).
- F8 (release-file archiving; `verify_release` ignores `approvals/`): not fixed. It goes under Not checked.
- F19's exposure to Claude Code (F7c) must be reported when the held-out set is scored.
