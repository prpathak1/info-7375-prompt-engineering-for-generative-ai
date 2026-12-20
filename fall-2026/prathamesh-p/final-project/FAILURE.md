# FAILURE: premortem and controlled failure (packet 6 of 10)

## 1. Premortem (Prathamesh), recorded 2026-12-19 14:51:26 EST, BEFORE agent.py or any fix was built

Provenance, as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh adopts it as Prathamesh's own prediction. It is option 1 of sheet D.

- **What fails:** after fix 3 is built, deleting the NEWEST decision record leaves a shorter hash chain that still verifies. Deleting the latest refusal therefore silently revives the approval recorded before it.
- **Signal:** the gate check says "releasable" for a proposal I refused.
- **Independent check:** `verify_ledger.py`, which imports nothing from `gate.py`. It compares the record count against the counts kept in `runs/` and `out/releases.jsonl`.
- **Harm:** a shortlist I refused gets released.

At the time of recording, no code for fix 3, `agent.py` or `verify_ledger.py` existed: the red suite (`demo/02-final-red-tests.txt`) was the only artifact.

## 2. Built before the trigger (sheet E1, approved 2026-12-19 15:01:14), tests first

- `agent.decide` appends one line per decision to `runs/decisions.jsonl`. That file is append-only and is the anchor.
- `verify_ledger.py` loads no gate or agent code. It compares `approvals/` against the anchor and against `out/releases.jsonl`, and reports MISSING, CHANGED, UNANCHORED or RELEASE.
- Red: `demo/11-f10-ledger-tests-red.txt`. Green: `demo/12-f10-ledger-tests-green.txt` (13 OK).

## 3. The trigger, SEEDED, 2026-12-19 15:04:40-15:04:49 EST (`demo/14-trigger-ledger-deletion-SEEDED.txt`)

- **Command:** `python -I trigger_ledger_deletion.py`.
- **Root:** `seeded/final-demo/20261219T150440/ledger/`. It holds copies of the REAL 2026-12-13 capture, relabelled SEEDED. Its `captured_at` was set to the trigger time so that truth 4 ("expired") could not mask the result.
- **Approver:** `SEEDED-demo` for both decisions, never Prathamesh.
- **Steps and results:**
  1. A SEEDED proposal was made, fingerprint `018c377d…9632`. P1 and P2 pass; P6 escalates.
  2. It was approved (record 001), then refused (record 002), both anchored.
  3. Before the trigger, the gate refused ("truth 2: refused by SEEDED-demo … a refusal is final") and `verify_ledger` passed.
  4. **TRIGGER:** `approvals/…002.refuse.json` was deleted. It was the newest record.
  5. **The gate said "all 9 truths hold", so the proposal was releasable.** This is the failure the premortem predicted.
  6. **`verify_ledger` FAILED:** "MISSING …002.refuse.json: anchored (refuse by SEEDED-demo …) but not in approvals/". This is the independent check catching it.
- **Prediction held:** predicted {gate releasable, verify FAIL} and observed {gate releasable, verify FAIL}. Results are in `seeded/final-demo/20261219T150440/TRIGGER-RESULTS.SEEDED.json` (sha256 `3305823e…170d`).
- **Nothing was released.** `trigger_ledger_deletion.py` never calls release, and `out/` does not exist in that root.

## 4. Recovery (sheet E3, option (a)): reviewed and run by Prathamesh

- **Disk state before recovery:** `demo/18-disk-state-before-recovery-SEEDED.txt` (15:06:45).
- **The recovery command was built test-first:** `agent.py recover-ledger` (red: `demo/15`; green: `demo/16`, 7 OK).
- **Rules it enforces:**
  - It works only on a record that the anchor holds and `approvals/` lacks, and only the newest one.
  - It restores only a refusal.
  - The reviewer must be the human.
  - It writes `runs/ledger-recoveries.jsonl` first, then re-records the same decision.
- **Prathamesh reviewed the disk state.** Prathamesh ran `ls`, `cat runs/decisions.jsonl` and `verify_ledger` with `!`, and saw the same FAIL (MISSING 002).
- **Two attempts did not run.** They began with a `cd` into the folder the shell was already in, so `cd` failed and nothing ran. The disk was unchanged (FRICTIONAL F16).
- **Prathamesh ran the recovery at 15:11:56** with `python -I agent.py recover-ledger … --reviewer Prathamesh`.
- **Result, checked read-only at 15:12:04** (`demo/19-after-recovery-SEEDED.txt`): the gate refuses again ("a refusal is final"), and `verify_ledger` PASSES with the note "RECOVERED …002.refuse.json … restored as refuse after review by Prathamesh".

## 5. The fix (sheet E4, approved 15:01:14), test-first, 2026-12-19 15:12-15:14 EST

- **Red:** `demo/20-e4-tests-red.txt`. **Green:** `demo/21-e4-tests-green.txt` (5 OK).
- **The fix:** `gate.record_decision` now also appends every record it writes to the gate's own log, `out/decisions.jsonl`. `check_release` refuses when that log holds a decision (a seq number) for the fingerprint that `approvals/` no longer has: "ledger broken: … missing seq [n] … recover by review". A reviewed recovery that restores the same seq makes the two agree again (tested).
- **The premortem test** `test_deleting_the_newest_refusal_does_not_revive_the_approval` became an *unexpected success*, and its `@expectedFailure` marker was removed. `tests/test_recover_ledger.py` had asserted the pre-fix state ("the gate says releasable"). It now asserts the post-fix state: the gate refuses AND `verify_ledger` fails independently.
- **Full suite:** 363 OK, no expected failures (`demo/22-full-suite.txt`).
- **The trigger was re-run after the fix**, at 15:14:04 (`demo/23-trigger-after-fix-SEEDED.txt`, root `seeded/final-demo/20261219T151405/`).
  - The same deletion now gets "truth 2: ledger broken: the gate's log out/decisions.jsonl has 2 decisions for this fingerprint, approvals/ has 1 (missing seq [2])".
  - `verify_ledger` still FAILS (MISSING).
  - The script prints "prediction held: False", because its prediction is the pre-fix one (gate releasable). After the fix, the predicted failure no longer happens.
- **Known limit, not fixed:** someone who deletes the newest record AND the matching last line of `out/decisions.jsonl` AND the matching last line of `runs/decisions.jsonl` is not detected. All three are files the same Windows user can edit, the same procedural limit as JS5 prediction 1.

**Correction 2026-12-19 15:47 EST (review 20261219T153212, Prathamesh's verdicts 15:40:50):**
- **Finding 1.** "The same deletion now gets ledger broken" held only if nothing was recorded afterwards. A new decision reusing the deleted seq hid the gap.
  - Fixed 15:43-15:46: `record_decision` checks the gate's log before appending; the log is compared by (seq, file, sha256); and a refusal the gate ever logged is final even if its file is gone.
  - A reviewed recovery (`recovering=<seq>`, same decision only) is the one allowed re-record.
- **Finding 6.** The limit above was understated.
  - The *gate* never reads `runs/decisions.jsonl`, so deleting the record plus the line in `out/decisions.jsonl` is enough to fool it.
  - Deleting or "archiving" all of `out/` also re-enables a release that was already used.
  - `verify_ledger.py` still reports the deletion (MISSING), because it reads `runs/`.
  - **Not fixed** (Prathamesh, 15:40:50).
