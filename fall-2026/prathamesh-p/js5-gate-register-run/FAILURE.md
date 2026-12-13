# FAILURE: the controlled failure (premortem, trigger, check, recovery)

## 1. Prediction (Prathamesh, recorded 2026-12-13 14:35:16 EST, BEFORE any trigger or checker was built)

Recorded verbatim from Prathamesh's message (sheet D, option 1). **Provenance, as Prathamesh stated it:** drafted by Claude in a claude.ai chat at Prathamesh's request, and approved by Prathamesh. Time from `date`, run by Claude Code when the message arrived. At that moment no `verify_release.py`, no trigger and no fix existed (FRICTIONAL).

> I predict: if the release process is killed after it writes out/RELEASED-SHORTLIST.md but before it appends to out/releases.jsonl, the gate will not know anything was released. Truth 8 will still pass, so a second release with the same approval will be allowed, and the single-use rule will be silently broken. The independent check, verify_release.py (separate code that imports nothing from gate.py and compares the release files on disk with the log), will report a release file with no matching log entry. Recovered means: I review the disk state myself and decide whether to append the missing log entry or remove the orphan file; verify_release.py then passes; and gate.release is fixed (log written first, or both written as one step) with a test that reproduces the crash. The trigger runs on the SEEDED demo root only, never on the real proposal.

## 2. Trigger and check (built and run after the prediction)

| When (EST, from `date`) | What | Evidence |
|---|---|---|
| 14:36:39 | `tests/test_verify_release.py` (9 tests) written before the checker. Red: `ModuleNotFoundError: verify_release` | `demo/11-verify-release-tests-red.txt` |
| 14:36:55 | `verify_release.py` written (imports nothing from `gate.py`, `gate_demo.py`, `eval_gate.py`, `capture.py`; static test). Full suite 283 OK (the "9/9" first written here was **removed 15:03** as an orphan; re-counted in `demo/22`, see CLAIM-GRAPH O2/C20). Control: on the earlier SEEDED root where a release completed normally, it **PASSES** | `demo/12-verify-release-tests-green.txt` |
| 14:37:44-14:37:47 | `trigger_release_crash.py` on a **new SEEDED root** `seeded/js5-demo/20261213T143744/crash/` (copy of tonight's capture, approval by `SEEDED-demo`, not Prathamesh). The release ran in a child process that called `os._exit(9)` right after writing the release file | `demo/13-trigger-release-crash-SEEDED.txt`, `seeded/js5-demo/20261213T143744/TRIGGER-RESULTS.SEEDED.json` |

**Before the trigger:** `verify_release.py` exit 0; `gate.check_release`: RELEASABLE, all 9 truths hold.

**The crash:** the child exited with code **9** after printing "wrote out/SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md; os._exit(9) now, before out/releases.jsonl is appended".

**On disk after the crash** (`seeded/js5-demo/20261213T143744/crash/`):

| Path | State |
|---|---|
| `out/SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md` | **present**, 1192 bytes, sha256 `292dbf51ea23e0d16e9ecb6b3819382802768b5d8599aace557af3cfe8ffa858`. Names fingerprint `b8935e7b…e46a`, P1, P2, P6 |
| `out/releases.jsonl` | **does not exist** |
| `approvals/b8935e7b…e46a.001.approve.json` | the SEEDED-demo approval, unchanged |
| `proposals/b8935e7b…e46a.json` | the proposal, unchanged |

**Independent check after the crash:** `verify_release.py` exit **1**: `ORPHAN release file with no matching log entry: out/SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md fingerprint=b8935e7b…e46a`, **FAIL**.

**The gate's own view after the crash:** `gate.check_release`: **RELEASABLE: all 9 truths hold.**

**A second release with the same approval:** **`FileExistsError: [Errno 17] File exists: …\crash\out\SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md`**. This is an unhandled exception, not a `GateRefused`. Nothing on disk changed (compared before and after: identical). `verify_release.py` still FAIL.

## 3. Predicted vs observed

| Predicted (Prathamesh, 14:35:16) | Observed (14:37:44-47) | Match |
|---|---|---|
| the process is killed after writing the release file and before appending to `releases.jsonl` | child exit 9 right after the write; `releases.jsonl` absent | **yes** |
| the gate will not know anything was released; truth 8 will still pass | `check_release` → RELEASABLE, "all 9 truths hold" | **yes** |
| a second release with the same approval will be allowed | **not allowed**: it crashed with `FileExistsError`, because the release file is opened write-once (`'x'`) and the name is the same | **no** |
| the single-use rule will be silently broken | not broken in this run, and not silent: the second attempt failed loudly. **But it was stopped by a file-system accident, not by the gate's rule**: the gate's check said releasable while the act crashed | **partly** |
| `verify_release.py` will report a release file with no matching log entry | `ORPHAN … b8935e7b…e46a`, FAIL | **yes** |

**Not predicted (observed facts, Claude Code's reading for Prathamesh to judge):**
- The gate's **check** (truth 8) and its **act** disagree after the crash: check = releasable, act = crash. The protection that held is the write-once file name, which no truth names.
- For a **REAL** proposal the file name is fixed (`out/RELEASED-SHORTLIST.md`), so the leftover file would also make **every later release, of any proposal, crash** until a person removes it, much like JS4's stale lock.
- If someone deleted or moved the orphan file (for example, to "clean up"), the gate would then release again with the same approval, and the single-use rule **would** be broken as predicted. That was **not run**, because it changes the disk state before Prathamesh's review.

## 4. Recovery

**Prathamesh's recovery decisions, recorded 2026-12-13 14:41:08 EST** (time from `date` when the message arrived). **Provenance, as Prathamesh stated it:** drafted by Claude in a claude.ai chat at Prathamesh's request, and approved by Prathamesh.
1. On the SEEDED crash root, **append** the missing log entry, marked as a recovery (who, when, why, the release file's sha256). **Do not delete the orphan file:** deleting it would let the same approval release again.
2. Prathamesh reviews the disk state and **runs the recovery in person**, with `recover_release.py` (tests first). It appends only when `verify_release` reports exactly one orphan, requires `--approver Prathamesh` and a `--statement`, and refuses otherwise. Three `!` commands: (a) show the disk state, (b) run the recovery, (c) `verify_release.py` on the crash root, which must PASS.
3. Fix `gate.release`, tests first (a test that reproduces the crash, shown red): append the log entry **before** writing the release file; truth 8 also refuses when a release file for that fingerprint already exists on disk; `FileExistsError` becomes `GateRefused`. Re-run the trigger on a **new** SEEDED root.

### 4a. Recovery run (reviewed and run by Prathamesh in person, with `!`, on the 14:37 SEEDED crash root)

| When (EST) | Who | Step | Result |
|---|---|---|---|
| by 14:51:33 | Prathamesh | (a) `recover_release.py --show` (read only) | the same state as recorded at 14:37:47: one release file, `out/SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md`, sha256 `292dbf51…f858`; `out/releases.jsonl` absent; verify_release FAIL, orphans=1 |
| 14:51:50 | Prathamesh | (b) `recover_release.py --approver Prathamesh --statement "Reviewed the disk state: one orphan release file and no log. Appending a recovery entry and keeping the orphan, so this approval cannot release again."` | one entry appended: `"recovery": true`, `recovered_by` Prathamesh, `recovered_at` 14:51:50, the statement, `release_file_sha256` `292dbf51…f858`. The orphan was **kept, unchanged** (sha256 re-checked at 14:51:55) |
| by 14:54:17 | Prathamesh | (c) `verify_release.py --root …/20261213T143744/crash` | **PASS** (1 release file, 1 log entry) |
| 14:54:17 | Claude Code (read-only check) | `gate.check_release` on that root, under the fixed gate | **REFUSED: truth 8: this approval was already used to release.** The recovered approval cannot release again |

**Who reviewed the recovery:** Prathamesh, who reviewed the disk state in step (a) before acting, and chose append-not-delete (decision of 14:41:08).

**Recovery criteria from the prediction, checked:**
1. Prathamesh reviewed the disk state and chose: append the log entry, keep the orphan. **Done.**
2. `verify_release.py` then passes. **Done** (step c).
3. `gate.release` fixed (log first), with a test that reproduces the crash. **Done** (§4b; red at 14:42:51, green at 14:43:56; trigger re-run at 14:44:17).

### 4b. The fix (Claude Code, per Prathamesh's decision 3)

| When (EST) | Step | Evidence |
|---|---|---|
| 14:42:01 / 14:42:24 | `tests/test_recover_release.py` (8 tests) written before `recover_release.py`. Red: `ModuleNotFoundError`. Then 8/8 OK. The tool never deletes, moves or rewrites (static test), imports nothing from `gate.py`, and acts only on exactly one orphan with nothing else wrong, `--approver Prathamesh` and a non-empty `--statement`. `--show` is read only. **Not run on the crash root by Claude Code** | `demo/15`, `demo/16` |
| 14:42:51 | `TestReleaseCrashFix` (6 tests) added to `tests/test_gate.py` **before the fix**, including a test that **reproduces the crash** (a child release killed with `os._exit(9)` right after the release file is written). **Red on the old code: 4 failures + 1 error**, e.g. "True is not false : all 9 truths hold" (the crash reproduced) and `FileExistsError` (not `GateRefused`). The 6th test (log entry without file → truth 8) already passed on the old code, because the old truth 8 reads the log | `demo/17-crash-fix-tests-red.txt` |
| 14:43:56 | **Fix in `gate.py`:** (1) `release` appends the log entry and `fsync`s it **before** writing the release file; (2) truth 8 (`_already_released`) also refuses when any release file on disk names the fingerprint, when the release file name is taken, or when a log line is unreadable; (3) `FileExistsError` becomes `GateRefused`. 6/6 OK; full suite **297 OK** | `demo/18-crash-fix-tests-green.txt` |
| 14:44:17-14:44:21 | **Trigger re-run, unchanged script, NEW SEEDED root** `seeded/js5-demo/20261213T144417/crash/` | `demo/19-trigger-after-fix-SEEDED.txt`, `seeded/js5-demo/20261213T144417/TRIGGER-RESULTS.SEEDED.json` |

**Outcome after the fix**, same crash point (child exit 9 right after the release file write):
- On disk: `out/releases.jsonl` (287 bytes, one entry naming `b8935e7b…e46a` and the release file) **and** `out/SEEDED-RELEASED-SHORTLIST.b8935e7b66f8.md` (1192 bytes).
- `verify_release.py`: **PASS** (1 file, 1 log entry).
- `gate.check_release`: **REFUSED: truth 8: this approval was already used to release (single use; logged in out/releases.jsonl)**.
- Second release with the same approval: **`GateRefused`**, same reason. Disk unchanged.
- Wording note: the trigger's child still prints "before out/releases.jsonl is appended". That text was written for the old order. After the fix the log had already been written when the child exited, as the disk state shows. The script was deliberately not edited, so that the same trigger ran before and after.
- The other crash point (after the log append, before the file write) is not produced by this trigger. It is covered by the unit test `test_log_without_file_is_refused`: truth 8 refuses, and `verify_release` would report MISSING.

**Not checked by the fix:** `gate.py` itself is not in a proposal's `code_hashes` (only `filter.py` and the persona are), so the gate code changing after a proposal does not invalidate it. The real proposal (made 14:27:23) still recomputes to the same fingerprint under the fixed gate (checked 14:45:37).
