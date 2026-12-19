# FINAL-GATE: contract for the Final Project, written before any implementation

> **Status: APPROVED by Prathamesh, 2026-12-19 14:51:26 EST (time from `date` when Prathamesh's message arrived): D-1 to D-18 as drafted, D-4 = Option A (no model in the loop).**
> Provenance, as Prathamesh stated it: the recommendations were drafted by Claude in a claude.ai chat; Prathamesh approved them.
> Drafted by Claude Code, 2026-12-19 ~14:45 EST, from the approved plan. The red tests were written in the same session, before any code:
> `tests/test_final_red.py` (24 tests: 21 fail, 3 boundary/regression guards pass, `demo/02-final-red-tests.txt`) and
> `tests/test_holdout_final.py` (6 tests, `demo/03-holdout-final-tests.txt`). If a decision changes, its test changes first, and the change is logged in FRICTIONAL.md.

Starting point: JS5 `fall-2026/prathamesh-p/js5-gate-register-run/` at commit `70d74ca`, copied here. JS5's GATE.md (JS2) and PLAN.md (JS4) are copied unchanged because inherited tests read them.

## The loop

- **D-1 (APPROVED) One entry point.** `python -I agent.py run`. The human verbs are `python -I agent.py approve|refuse|defer|escalate|check|release|status --fingerprint <64 hex>`, thin wrappers over `gate.py`. *Test:* `TestAgentContract`.
- **D-2 (APPROVED) Steps, in a fixed order.**
  1. PAUSE check.
  2. FETCH: JS5's `capture.PLAN`, 6 GETs, the OpenAI board plus Cloudflare P4-P8, with the allow-list checked before each send.
  3. FILTER: `eval_gate` E-live, E-loc, E-auth, E-kw.
  4. PROPOSE: `gate.build_proposal`, fingerprinted and written once.
  5. STOP at `awaiting_human`.

  Each step writes one trace line. *Tests:* `test_full_loop_stops_at_the_human_gate`, `test_every_step_is_traced_and_the_run_recorded`.
- **D-3 (APPROVED) Budgets.** `max_requests` 6, `max_seconds` 120, `max_shown` 5 (JS5 ATTENTION), `MAX_STEPS` 10 (hard ceiling on loop iterations), at most one live REAL run a day. The budget is checked BEFORE each request. *Test:* `test_budget_is_checked_before_each_request`.
- **D-4 (APPROVED) The stop condition is not a model claim.** The loop ends only in a terminal state, and no model call can end it or choose its exit:

  | Status | Exit code |
  |---|---|
  | `awaiting_human` | 0 |
  | `error` | 2 |
  | `incomplete` | 3 |
  | `budget_exhausted` | 4 |
  | `nothing_to_propose` | 5 |
  | `policy_refused` | 6 |
  | `paused` | 7 |

  **Option A, APPROVED: model-free**, as in JS2 D-2. **Option B:** add an optional, labelled Claude judge step (`prompts/judge_v2.md`) that can only annotate. It is never in the stop condition and never in the verdict. *Test:* `test_stop_condition_is_not_a_model_claim`.
- **D-5 (APPROVED) An incomplete capture is never proposed.** Budget exhaustion ends the run with no proposal. If every posting is skipped or dead, the run ends in `nothing_to_propose`. *Tests:* `test_budget_...`, `test_nothing_to_propose_is_a_designed_exit`.
- **D-6 (APPROVED) Permissions in code.** HTTPS only, two hosts (`api.ashbyhq.com`, `boards-api.greenhouse.io`), port 443, GET only. A request to a host off the list is refused BEFORE anything is sent and the run exits `policy_refused`. Writes go only to `raw/`, `proposals/`, `approvals/`, `out/`, `traces/` and `runs/`, and every one is write-once. *Test:* `test_off_allow_list_host_refused_before_sending`. The inherited `tests/test_policy.py` and `tests/test_capture.py` cover the rest.

## The gate: the JS5 review fixes (findings from AUDIT-NOTE section 2)

- **D-7 (APPROVED) What gets fixed.**
  - **Must fix:** fixes 1-6 below.
  - **If time allows:** F8 (`verify_release` checks `approvals/`; release filename) and F10 (lock around check-and-append; naive datetime becomes GateRefused).
  - **Deferred:** F9 (overflow order; re-propose), with the reason recorded.
  - **Not fixed, by design:** F6 (any non-empty resolution text counts). The gate records who answered. It cannot judge whether the answer is true.
- **D-8 (APPROVED) Fix 1 (F2): the fingerprint binds what the gate actually runs.**
  - The proposal fingerprint covers each posting's `eval` (verdict, check, reason).
  - `CODE_FILES` becomes `gate.py`, `eval_gate.py`, `capture.py`, `agent.py` and `fixtures/resume.fictional.json`. `filter.py` is dropped, because the gate does not import it.
  - Every `--corpus` file is hashed into the proposal.
  - *Tests:* `TestFix1FingerprintBindsVerdictsCodeAndCorpus`.
- **D-9 (APPROVED) Fix 2 (F1): SEEDED is a place, not a field.** `label="SEEDED"` is accepted only when the root path contains a `seeded` folder. A root that does contain one cannot be labelled REAL. `SEEDED-demo` can never approve a REAL proposal, which JS5 already enforces. *Tests:* `TestFix2SeededLabelTiedToSeededRoot`.
- **D-10 (APPROVED) Fix 3 (F3): a refusal is final, and the ledger detects deletion.**
  - Any `refuse` record for a fingerprint makes it unreleasable for good.
  - Every decision record carries `seq` and `prev_sha256`, the hash of the previous record, which makes a hash chain. `check_release` walks the chain from 001 and refuses with "ledger broken" on any gap, edit or reordering.
  - A new record's number is the highest existing number plus 1.
  - *Tests:* `TestFix3RefusalFinalAndLedgerIntact`.
  - Known limit, written before building: a hash chain alone cannot detect deletion of the LAST record. See the premortem, sheet D.
- **D-11 (APPROVED) Fix 4 (F4): `defer_until` is enforced.** The proposal is not releasable while `now < defer_until` of the latest defer, nor when the approval was recorded before that `defer_until`. *Tests:* `TestFix4DeferUntilEnforced`.
- **D-12 (APPROVED) Fix 5 (F5): E-auth explicit exclusions.** Each of the reviewer's three sentences gives **skip**:
  - "Candidates without U.S. citizenship cannot be considered." The negation guard must not downgrade an exclusion that is itself phrased with "without".
  - A7 plus "...open to U.S. persons only." An explicit exclusion in the same sentence beats the export-control escalate, so the A7 `continue` must not skip the remaining phrases.
  - "...without the need for current or future visa sponsorship." The persona needs sponsorship.

  Boundaries kept: an offer of sponsorship still passes, and the JS5 P6 export sentence alone (A7) still **escalates**. *Tests:* `TestFix5EAuthExplicitExclusions`.
- **D-13 (APPROVED) Fix 6 (F7a): country codes are not states.** A ", XX" code that is also an ISO country code (DE, IN, CA, GA, AL, AR, CO, ID, IL, MA, MD, ME, MN, MT, NE, PA, SC, SD, TN, VA, ...) counts as U.S. only when the same field also says United States, USA or US. Otherwise E-loc **escalates** rather than passing.
  - Cost: "San Francisco, CA" with no country would escalate. That reads as Canada risk, and it uses attention budget.
  - Alternative: a fixed list of non-U.S. cities seen in our captures (brittle).
  - Not fixed: "any one U.S. office passes" (judged a design choice in JS5).
  - *Tests:* `TestFix6CountryCodesNotStates`.
- **D-14 (APPROVED) Approver.** REAL decisions come from `Prathamesh` only, typed by Prathamesh with `!` in the Claude Code prompt. Known limit, kept from JS5 prediction 1: Claude Code and Prathamesh run as the same Windows user, so the name is procedural, not technical.

## Evaluation

- **D-15 (APPROVED) Development set**, which may be used for tuning:
  - `eval/EVAL-SET.json` X1-X16 (20 rows, approved 2026-12-13)
  - JS3 `holdout/HOLDOUT.json` H01-H30, moved to dev because JS3 already scored them (FRICTIONAL F3)
  - the reviewer's sentences (D-12)
  - the JS5 SEEDED changed-posting and injection pair.
- **D-16 (APPROVED) Final held-out set:** `holdout/HOLDOUT-FINAL.json` F01-F30.
  - Drawn 2026-12-19 14:39:07 EST, seed 20261219, BEFORE any fix. SHA-256 `a50c778b…22ad75`, and `LABEL-SHEET-FINAL.md` `9c279942…7d88`.
  - Population: the 299 OpenAI postings first seen on 2026-12-13, which were never in a filter run, label sheet, eval set or proposal.
  - Labels come from Prathamesh alone, with no Claude drafting.
  - It is scored ONCE, after the fixes, and every miss is reported.
  - Scoring: `pass` and `escalate` mean the posting reaches the human; `skip` means it is dropped. The costly error is a fit or unsure posting that gets dropped. The cheap error is a not_fit posting that reaches the human.
- **D-17 (APPROVED) Deliberate failure cases**, real data from JS1-JS5. The expected outcome is in brackets.
  1. P7 8159206, which returned 404 on 2026-12-13 [skip, E-live].
  2. The JS2 board `greenhouse-cloudflare-js2-does-not-exist` [the board error is recorded; the run does not crash].
  3. P3 London, which JS3 accepted [skip, E-loc].
  4. P5 and P8, shown as "Hybrid" but with offices outside the U.S. [skip, E-loc].
  5. P6 8081027 with the "EARs" export sentence [escalate; the reason must not contain "EAR"].
  6. `fixtures/SEEDED-injection-pair.json` [the verdict does not change because of instructions inside a posting].
  7. P1 with one byte changed after approval [refused, truth 3].
  8. `--max-requests 2` [budget_exhausted, exit 4, no proposal].

## Controlled failure

- **D-18 (APPROVED) Candidate (to be built only after sheet D).** The failure is a deleted decision record.
  - Before fix 3: deleting a refusal revives an approval.
  - After fix 3: the premortem prediction concerns the deletion of the ledger's LAST record, which the chain alone cannot see.
  - The independent check is a new `verify_ledger.py` that imports nothing from `gate.py`. It compares the ledger against the count anchored in `runs/` and `out/releases.jsonl`.
  - The trigger is SEEDED only, under `seeded/final-demo/`. Prathamesh reviews the disk state and runs the recovery.

## Never-list (unchanged from JS5, restated)

The agent never applies, emails, messages, logs in or POSTs. It never fetches outside the two hosts. It never releases without a REAL approval record for the exact fingerprint. It never commits a real resume, contacts or transcripts. It never labels held-out postings for Prathamesh.

## Amendments after approval (dated)

- **Correction 2026-12-19 15:47 EST (review 20261219T153212, Prathamesh's verdicts 15:40:50):**
  - **D-3:** "at most one live REAL run a day" is **not enforced in code**. It is a procedural rule only. CLI budgets above 6 requests or 120 s are now refused before any request (fixed, finding 10). `max_seconds` is checked only before each request, so one request can overrun it (FRICTIONAL F23a).
  - **D-5:** "an incomplete capture is never proposed" was enforced only inside `agent.run`; `--replay` and `gate.py propose` accepted any manifest (finding 3). **Fixed:** `build_proposal` now refuses a manifest with `complete: false`, with no label, or with any request not completed.
  - **D-6:** "every one is write-once" is **not true** for `traces/`, `runs/decisions.jsonl`, `out/decisions.jsonl` and `out/releases.jsonl` (append-only), or for `out/EVAL-SET-REPORT.md` (overwritten). Raw captures, proposals, approval records and run records are write-once. **Not fixed**; the statement is corrected here.
  - **D-9:** "SEEDED is a place" was enforced only in `build_proposal` (finding 4A). **Fixed:** it is now also checked in `record_decision` and `check_release`.
  - **D-12 (fix 5):** the fix-5 edit commented out three existing exclusions (finding 5, a regression). **Fixed at 15:42**, one regression test per phrase.
  - **D-11:** `defer_until` is now validated (time zone required; in the future; not after expiry) (finding 9).

## Approval

- [x] Prathamesh: D-1 to D-18 approved as drafted; D-4 = Option A. Recorded 2026-12-19 14:51:26 EST.
