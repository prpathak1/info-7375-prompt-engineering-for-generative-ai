# STRANGER-RUN: running the project from README.md on a clean clone

> Recorded by Claude Code, 2026-12-19 16:12 EST, from Prathamesh's message, which contained the pasted output and Prathamesh's findings. Claude Code did not take part in the run.

## Who

- **No stranger was available.** **Prathamesh ran it personally**, as the brief allows ("If nobody is available, state that and document your own clean-clone test").
- **Limit of this run:** as the builder, Prathamesh knew things a stranger would not: which output to expect, which `FAIL` lines are normal, where the files are. This run tests whether the README's commands work on a clean clone. It does **not** test whether the README is clear to someone new.
- **Machine:** Windows, a real **CMD** window. Claude Code was not used for the run.
- **Clone:** `git clone --branch prathamesh-p-final-project https://github.com/prpathak1/info-7375-prompt-engineering-for-generative-ai.git C:\strangerfc`, then `cd C:\strangerfc\fall-2026\prathamesh-p\final-project`. Commit **`d534cfb2`**.
- **When:** 2026-12-19, about 16:03-16:08 EST (Prathamesh's own estimate; `dev_eval` printed `2026-12-19T16:07:59-05:00`).

## Steps, as run, and what Prathamesh saw

| # | Command | Result | Matched the README? |
|---|---|---|---|
| 1 | `python -I -m unittest discover -s tests` | `Ran 385 tests` in 21.9 s, `OK` | yes |
| 2 | `python -I agent.py run --replay … --corpus …` | `awaiting_human`; fingerprint `da2e8568…` | yes (the fingerprint differs from the working folder's `8d343d96…`, as the README warned) |
| 3 | `python -I agent.py check --fingerprint 0fe6dd47…` | `[check] REFUSED: truth 2: the last decision is 'escalate' to international student office (DSO): …` | yes |
| 4 | `python -I verify_ledger.py` | `records_on_disk=1 anchor_lines=1`, `PASS` | yes |
| 5 | `python -I eval_gate.py evalset` | `match=20/20` | yes |
| 6 | `python -I dev_eval.py` | `reaches me 6/30` before and after; `8/8 behaved as expected` | yes |
| 7 | `python -I score_holdout_final.py` | `[refused] out/HOLDOUT-FINAL-SCORE.md exists …` | yes |
| 8 | `python -I check_claims.py` | `live=31 unsupported=0 removed=0` | yes |
| 9 | `python -I check_links.py` | `files=21 links=133 problems=0 -> PASS` | yes |

## Sticking points and findings (Prathamesh's)

| # | Finding | Change made (2026-12-19, by Claude Code, logged in FRICTIONAL F31) |
|---|---|---|
| 1 | The clone downloads about 927 MB: it is the whole course repository | README: a clone-size warning, plus a shallow-clone suggestion marked "not measured" |
| 2 | The test run prints many expected `FAIL`, `REFUSED` and `ConfigRefused` lines, but the README mentioned only `[verify_release] FAIL` | README: every such line is expected as long as the run ends with `OK` |
| 3 | Replay fingerprint `da2e8568…` on the clone vs `8d343d96…` in the working folder | README: recorded as observed. This is the line-ending effect the README already warned about. |
| 4 | The dash in H11's title showed as a blank in CMD | README: noted as a display quirk |
| 5 | "Access is denied" | not a README step: it came from Prathamesh's own command writing to `C:\`. No change. |
| 6 | **`dev_eval.py` and `test_every_js5_phrase_is_still_active` read `../js5-gate-register-run/`, which is in a full clone but not in the submitted ZIP** (the `final-project/` folder alone) | Test-first: `tests/test_folder_alone.py`, red (`demo/47`) then green (`demo/48`). JS5's `eval_gate.py` was vendored into `vendor/` with its source, commit `70d74ca` and sha256 (`vendor/README.md`, `vendor/SHA256SUMS`). `dev_eval.py`, `review/verify_findings.py` and the test now read the vendored copy. **Verified by copying `final-project/` alone into an empty folder** (`demo/49`, 16:10): suite `OK (skipped=1)`, `dev_eval` 8/8, claims 31/31. `check_links` fails there with 9 links into `../js1-…` and `../js5-…`. The README now says `check_links` needs the full clone. |

## Not done in this run

- A run by someone other than the builder.
- A run of the changes made after `d534cfb2`. Those were checked in the working folder and in a folder-alone copy (`demo/49`), not in a new clean clone.
- Any live run or decision command.
