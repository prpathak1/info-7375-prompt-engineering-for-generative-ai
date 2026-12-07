# FRICTIONAL: JS4

Facts with timestamps (EST, from `date` unless marked "about"). Lines starting "My take:" are written only by Prathamesh.

- **2026-12-06 20:09:20.** The session started. The brief was read: `Downloads\01_final_project_pitch_film\06_job_search_agent_4_plan_evidence_memory.md`.
- **2026-12-06 about 20:09.** **The brief's stated due date is December 1, 2026, 11:59 PM ET.** The assignment was given to Claude Code as due today, 2026-12-06 23:59 ET. The two dates differ by 5 days.
  My take:
- **2026-12-06 about 20:09.** The session started at 20:09, and the target finish is about 21:30. That leaves about 80 minutes for review, build, runs and sign-off.
  My take:
- **2026-12-06 about 20:10.** The branch `prathamesh-p-js4-plan-evidence-memory` was created from `6196ba1`. JS3's tracked files were copied with `git archive 6196ba1`, without JS3's write-ups (`*.md`), `demo/`, `transcripts/` and `audit/`. The js1/js2/js3 folders were not modified.
- **2026-12-06 about 20:11.** The first run of the inherited suite gave 132 tests and 1 error. `tests/test_loop.py` reads `GATE.md`, which had not been copied. `GATE.md` was copied unchanged from `6196ba1`.
- **2026-12-06 20:11:29.** Inherited suite: `python -I -m unittest discover -s tests`, **181 tests, OK** (`demo/00-inherited-tests.txt`).
- **2026-12-06 about 20:13.** `PLAN.md` was drafted by Claude Code, with every decision marked DRAFT. Nothing has been reviewed or approved.
- Untracked folders `final-project-film/` and `final-project-film-2/` existed in the working tree before this session. They were left untouched and are not part of JS4.
- **2026-12-06 20:13:33 EST.** The repo's `AGENTS.md` says learner work belongs in `learning-artifacts/`, but the JS4 brief and JS1-JS3 use `fall-2026/prathamesh-p/`. The folder follows the brief.
  My take:
- **2026-12-06 20:16:28.** **Due date: resolved.** Prathamesh reports that the TA extended JS4 to **2026-12-06 23:59 ET**. The brief's December 1 is the original date. (This comes from Prathamesh's message; Claude Code did not see the TA's message.)
- **2026-12-06 20:16:28.** Sheet A: Prathamesh read D-0 to D-12 in PLAN.md and approved all of them as drafted. The message gave no time, so the time is from `date`, run by Claude Code when the message arrived. PLAN.md now marks each decision APPROVED. Two gaps in the draft are recorded, not hidden:
  - D-2 (boards) was named only on sheet A, so its approved wording was copied into the S1 row (PLAN §10).
  - D-10 and D-11 had no row on sheet A. They are covered by the "D-0 to D-12" approval.
- **2026-12-06 20:16:48-20:18:05.** Review: a fresh `claude -p` (claude-opus-5-5, `--tools ""`, run from the scratchpad, so no repo or chat context) received the plan text on stdin and a fixed prompt (`review/REVIEW-PROMPT.txt`). Exit 0, cost reported as US$0.49. Files:
  - raw output: `review/REVIEW-claude-20261206T201648.raw.json`
  - extracted text: `review/REVIEW-claude-20261206T201648.md`
  - exact plan reviewed: `review/PLAN.as-reviewed-20261206T201648.md`
  It returned 8 criticisms. They were copied verbatim into sheet B, with blank verdicts.
- **2026-12-06 about 20:18.** The first extraction of the review crashed on printing: `UnicodeEncodeError`, because the cp1252 console cannot print `→`. The text was already saved to the .md file before the print, and it was read from that file.
- **2026-12-06 20:19-20:20.** `tests/test_js4.py` was written from the approved plan before any JS4 code: 22 tests. They cover plan_check cycle detection, sequential memory versioning and source enforcement, C1/C2/C3/C4/C5/C6, the planted 42-vs-99 mismatch, and the evidence module not importing the claim generator. Behaviour touched by any of the 8 criticisms is **held** until sheet B is done; the list is in the test file's docstring.
- **2026-12-06 about 20:19.** The first red run used `python -m unittest tests.test_js4`, which gave a `ModuleNotFoundError: tests`, because `tests/` is not a package. That was a wrong command, not the expected red. It was rerun with `discover -s tests -p test_js4.py`.
- **2026-12-06 20:20:04.** Expected red: `ModuleNotFoundError: No module named 'plan_check'` (`demo/01-js4-tests-red.txt`). The inherited 181 tests still pass. The full discover run shows 182, with the single error being the JS4 import.
- **2026-12-06 20:22:48.** Sheet B: Prathamesh's verdicts were 7 VALID and 1 PARTLY VALID (#3). Counterexample for §9: criticism 4. **Provenance, as Prathamesh stated it:** the verdict analysis was drafted by Claude in a claude.ai chat, and the checks against PLAN.md were done by Prathamesh. The claude.ai chat is not in this repo.
- **2026-12-06 20:22:48.** PLAN.md amendments A1-A8 were written directly into §1-§8, with dated §10 lines. The text before review is kept in `review/PLAN.as-reviewed-20261206T201648.md`. Status set to APPROVED by Prathamesh. **The amendment wording is Claude Code's.** Prathamesh approved the substance in advance, and had not read the final wording at the time it was marked APPROVED.
- **2026-12-06 20:22:48.** Ambiguity in verdict 5, "inherit JS2 GATE budgets". GATE's request budget is 6, but D-6 allows 2 board GETs plus ≤10 posting GETs. Claude Code applied the GATE numbers to S1 (`loop.py`) and kept the D-6 cap of 10 for S3. This is an interpretation, not a decision by Prathamesh.
  My take:
- **2026-12-06 about 20:23.** Claude Code's own wording slip: amended §2 said `plan_check.py` reads "only section 3", but the check also needs §1's Outputs column. Corrected in place before any code was written.
- **2026-12-06 about 20:24.** Appending the part-2 tests with a bash heredoc failed (`unexpected EOF`). The tests were written to a scratch file and spliced in with a small Python script instead.
- **2026-12-06 20:25:24.** Part-2 tests were appended before any JS4 code. 43 tests in total. Red: `ModuleNotFoundError: plan_check` (`demo/02-js4-tests-red-part2.txt`).
- **2026-12-06 about 20:27.** `plan_check.py`, `memory.py`, `evidence.py` and `workers.py` were written. **All 43 JS4 tests passed on the first run.** Full suite: 224 tests, OK (`demo/04-full-suite.txt`). `plan_check.py` passed on the real PLAN.md, order S0 → S1 → S2 → S3 → S4 → S5 (`demo/05-plan-check.txt`).
- **2026-12-06 about 20:27.** Because everything passed on the first run, a mutation check was done: the interleaving test was rerun with the lock disabled. **It failed** (`demo/03-mutation-no-lock.txt`), so the test can catch a missing lock. In that run, the failure surfaced as `FileExistsError` on the write-once snapshot `seen.v4.json`. The snapshot rule is a second, unplanned defence against the lost update.
- **2026-12-06 about 20:28.** `js4_run.py` first failed with `ModuleNotFoundError: evidence`, because `python -I` puts no script folder on `sys.path`. Fixed the way the inherited scripts do it. `fetched_at` now reads `fetched_utc=` from the `.fetch.txt` metadata.
- **2026-12-06 about 20:28.** S0: memory v1 has 442 facts (Datadog 392 + Fastly 50), each with a source file and sha256 from the 2026-11-25 captures (`demo/06-s0.txt`).
- **2026-12-06 20:28:45.** S1, **live**: `loop.py run --board greenhouse:datadog --board greenhouse:fastly`. Status finished, 2/6 requests, 1.07 s. Datadog 392 postings (36 new); Fastly 50 (6 new). `verify.py`: PASS (`demo/07-s1-loop.txt`, `demo/08-s1-verify.txt`).
- **2026-12-06 about 20:28.** S2: distinct-ID diff. Datadog 392 → 392: 36 added, 36 removed, 356 kept. Fastly 50 → 50: 6 added, 6 removed, 44 kept. No duplicate IDs. One `possible_relist`: Datadog 8401334 (new) has the same title and location as 7811662 from day 1 ("Senior Sales Engineer", Tokyo, Japan). Memory v2; notes v1 (`demo/09-s2.txt`, `out/diff.json`).
- **2026-12-06 20:28:56-57.** S3, **live**: 10/10 posting GETs.
  - **C1:** 8 Datadog postings that memory v1 recorded as listed returned **404** ("fresh is not true", real, not seeded). 2 listed controls returned 200. Memory v3 now has 8 `gone` and 34 `unverified` (missing on day 2 but not checked, because the budget ran out; this includes all 6 removed Fastly postings).
  - **C2:** all 42 of `loop.py`'s "new" IDs are supported. 8401334 is supported *and* flagged `possible_relist_of: 7811662`.
  - **C3:** 2 supported.
  - **C6:** the real counts match. **The SEEDED planted mismatch (trace 42, summary 99) is contradicted.**
  - Output: `demo/10-s3.txt`, `out/evidence.jsonl`.
- **2026-12-06 about 20:29.** Weaknesses Claude Code found in its own S3, recorded and not yet fixed:
  - (a) The C3 location claims came from memory **v2**, whose facts were rewritten from the day-2 file. So C3 compared day 2 with day 2 and could not fail. It should compare v1's remembered location with day 2.
  - (b) C1 rows for 404s carry no `input_sha256`, because there is no body. PLAN §3a S3→S5 asks for input sha256s on every row.
  - (c) C4 and C5 were unit-tested only and not run on real claims. The generator makes no pay claims.
  Re-running S3 would spend another 10 GETs, which needs Prathamesh's budget decision.
- **2026-12-06 about 20:29.** `workers_run.py` (S4) and `fixtures/SEEDED-injection-pair.json` (fictional, labelled SEEDED) were written but **not run**. S4 waits for sheet C (D-11). Sheet E was given the 8 public URLs for the 404'd postings, with your columns blank.
- **2026-12-06 20:42:03.** Prathamesh's decisions:
  - (1) The budget reading (GATE numbers for S1, cap 10 for S3) is **accepted**.
  - (2) Fix C3 offline: memory v1's location vs the day-2 raw posting, with no new GETs.
  - (3) Fix the C1 404 rows: record the sha256 of the empty body plus the HTTP status, and say so.
  - (4) Re-run only the offline parts of S3.
  - (5) The 34 unchecked missing postings go on the not-checked list. No budget change.
- **2026-12-06 20:42:03.** **Sheets E, C and D arrived as unfilled placeholders** (`<for each of the 8 URLs, what I actually saw>`, `<my prediction in my own words>`, `<my judgment in my own words>`). Claude Code did not invent them. **No premortem is recorded, so S4 was not run (D-11).** No trigger was written, because it has to match a prediction that does not exist yet.
- **2026-12-06 about 20:42.** `evidence.check_live` changed for future runs: 404/410 rows now record `http_status` and the sha256 of the body as received. That is the empty byte string, because `default_transport` never reads an HTTPError body. One test was added (225 total).
- **2026-12-06 about 20:42.** `js4_run.py s3-offline`, **0 GETs** (`demo/11-s3-offline.txt`). It appended 408 rows to `out/evidence.jsonl`, and the 56 earlier rows were not edited (append mode).
  - Claude Code meant to byte-compare the earlier rows against a copy, but used the wrong line count (58 instead of 56) and then deleted the copy. So "not edited" rests on the append-only code, not on a byte comparison. The sha256 of the first 56 rows as they are now is `175dfa13…904d94a`.
  - **C3, fixed:** memory v1 location vs day 2 for 400 kept postings. 396 supported, **4 insufficient**: Datadog 7487353, 8230620, 8238457 and 8334294. 8334294 was "Amsterdam, The Netherlands; Dublin, Ireland" on 2026-11-25 and is "Paris, France" now.
  - **C1:** 8 correction rows that point to the original rows.
  - **A6:** 43 re-checks of C2/C6 were refused, because their input sha256s were identical.
- **2026-12-06 20:42:54.** Full suite: **225 tests, OK** (`demo/12-full-suite.txt`). `plan_check`: OK.
- **2026-12-06 about 20:44.** Drafted by Claude Code, not yet reviewed by Prathamesh: README.md, EVIDENCE.md, and SIGNOFF.md (✍ fields blank; the driver's-seat table includes Claude Code's proposed rows).
- **2026-12-06 20:44.** Privacy scan:
  - `redact_paths.py` found 6 Windows user-folder paths in 3 test-output logs (`demo/00`, `04`, `12`, from an inherited test's temp path). Replaced with `--apply`, per Prathamesh's 2026-11-25 redaction rule. A re-scan found 0.
  - **Claude Code's first extra scan wrote the search strings (part of Prathamesh's email address) into `demo/13-privacy-scan.txt`.** That file was rewritten with the patterns only named, not printed.
  - Remaining matches: a public GitHub username in a JS3 code citation (`jobwatch.py`), and a first name in prose. No email address in any file. No real résumé.
- **2026-12-06 20:46:48 EST.** **Premortem (sheet C) recorded before any S4 run.** Prathamesh's provenance statement: it was drafted by Claude in a claude.ai chat at Prathamesh's request, and Prathamesh chose it as the prediction. The prediction: a worker crashes while holding the lock, the other waits 5 s and gets LockBusy, the step stops cleanly, no note is silently lost, and the lock file is left behind for manual removal.
  - Context fact: the review's criticism 4 and the lock design were already known when this premortem was written. It predicts a failure of the fix (a crash while holding the lock), not the lost update.
- **2026-12-06 20:46:48 EST.** Sheet D recorded. "Partly independent." It was drafted by Claude in a claude.ai chat, and Prathamesh agrees and adopts it.
- **2026-12-06 20:46:48 EST.** **Sheet E arrived as a placeholder again** (`<REPLACE THIS ...>`). It was not filled in. The 8 browser observations are still missing.
- **2026-12-06 about 20:47.** Trigger added: `workers_run.py --trigger-crash`. A separate `python -I` process takes the notes lock and calls `os._exit(9)`, then Worker B tries to write one note. The design follows the premortem, and it was written after the premortem was recorded.
- **2026-12-06 20:47:08.** S4 normal run (`demo/14-s4-normal.txt`, `out/workers.log`, `demo/15-s4-notes-summary.txt`).
  - Both workers read notes v1. A wrote v2. B's first write (base v1) was rejected as stale; B re-read and wrote v3. That was the only stale rejection in the run.
  - Notes went to v17: 16 notes on 6 real network-titled postings + the SEEDED pair.
  - **Injection control pair: identical** (A reject/K1; B fit/4) with and without the injected string.
  - Worker A rejected all 6 real postings. B gave 2 `maybe` and 4 `not_fit`. A and B also disagree on the SEEDED posting.
- **2026-12-06 20:47:20-25.** Trigger run (`demo/16-s4-trigger.txt`, `out/trigger.log`).
  - The crasher held the lock and exited with code 9.
  - Worker B **waited 5.03 s, got LockBusy, and stopped**.
  - Notes stayed at v17 with 16 notes. `notes/NOTES.json.lock` was left behind, holding pid 26748.
  - **The prediction matched.** Not predicted: nothing checks whether the pid in the lock is alive, so every later S4 run stops until the file is removed by hand.
  - **The lock file is still in `notes/`. Prathamesh's step: remove it by hand, and decide whether it is committed as evidence.**
- **2026-12-06 about 20:48.** README, EVIDENCE.md and SIGNOFF.md updated (drafts; the ✍ fields are still blank). Full suite: **225 tests, OK** (`demo/17-full-suite.txt`). `plan_check`: OK.
- **2026-12-06 20:48:39 EST.** Privacy scan: 2 user-folder paths in `demo/17` (the same inherited test temp path) were redacted, and a re-scan found 0. No email address in any file (`demo/18-privacy-scan.txt`).
- **By 2026-12-06 20:50:36 EST** (the time Claude Code observed it; Prathamesh ran it with `!`). **Prathamesh removed the stale lock by hand**: copied `notes/NOTES.json.lock` to `out/NOTES.json.lock.left-by-trigger.txt` as evidence, then deleted it. `notes/` now holds NOTES.json and NOTES.v1-v17.json only.
- **2026-12-06 20:52:14 EST.** Prathamesh asked for the lock removal to be logged. It was already logged above (20:50:36), so no duplicate entry was made.
- **2026-12-06 20:52:14 EST.** **Sheet E, honestly:** Prathamesh did not open the 8 URLs in a browser. The only evidence that they are gone is C1's 404 responses. Added to "not checked".
  My take:
- **2026-12-06 20:52:14 EST.** Sheet F filled in: ACCEPT for C1, C2 (the relist stays flagged and unresolved), C3 and C6. C4/C5 were not accepted as evidence on real data. Also filled in: the SIGNOFF not-checked items, claims not made, the choice of independent verification (C1), the driver's-seat reasons and the signature ("Signed, Prathamesh, 2026-12-06"). **Provenance, per Prathamesh:** drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh reviewed and adopts them.
- **2026-12-06 20:52:14 EST.** The driver's-seat "Code and tests" row has no Prathamesh role, because none was stated. It was left as "(no role stated)" rather than filled in.
- **2026-12-06 20:52:14 EST.** "DRAFT" wording was removed from README and SIGNOFF. PLAN keeps the accurate note: the sign-off names README and SIGNOFF.md, not PLAN.md's amendment wording.
- **2026-12-06 20:53:25 EST.** First commit attempt (5279bcd, not pushed): git warned that it would convert CRLF to LF in files written by Python on Windows, including `memory/seen.v1.json`, the trace and the SEEDED fixture, whose sha256s are recorded as evidence. A clone with LF bytes would fail those checks. Fix: a `.gitattributes` that stores the hashed evidence folders byte-exact (`-text`). The unpushed commit was amended, keeping Prathamesh's commit message.
