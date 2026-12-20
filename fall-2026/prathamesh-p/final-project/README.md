# Final Project: Honest Shortlist, a job-search agent that stops at a human gate

> Written by Claude Code, 2026-12-19, between 15:21 and 15:26 EST, from the files in this folder. **Signed by Prathamesh:** "I have read README.md and SIGNOFF.md and I stand behind them. Signed, Prathamesh, 2026-12-19" (recorded 2026-12-20 15:08:43 EST (time from `date` when Prathamesh's message arrived); see [SIGNOFF.md](SIGNOFF.md)). Past tense is used only for runs whose output is saved in `demo/`.

- **Purpose.** Watch a fixed set of public job boards for network-engineering roles for a fictional F-1 persona. Skip what clearly does not fit, with a quoted reason. Show at most 5 postings. Send what it cannot judge to a person. Release a shortlist only on Prathamesh's approval of that exact proposal ([BRIEF.md](BRIEF.md)).
- **Starting point.** JS5, `fall-2026/prathamesh-p/js5-gate-register-run/` at commit `70d74ca`, copied here; the js1-js5 folders are unchanged ([SOURCES.md](SOURCES.md)).
- **Change since the October pitch** (Prathamesh's words, recorded 2026-12-19 15:51:28 EST. Provenance, as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh.): "The October pitch planned a Claude judge scoring postings and a held-out set of about forty postings. What I built has no model in the loop (FINAL-GATE D-4): rules decide, and the stop condition is a terminal state, not a model's answer. The held-out set is thirty postings, labelled by me alone before scoring. I also added what the pitch did not have: a human gate bound to a fingerprint, a hash-chained decision ledger with an independent checker, and a controlled failure that proved why the ledger needed a second log. The boards moved from Zoox (Lever) to OpenAI and Cloudflare." The pitch film is in `../final-project-film*/` and is not part of this submission.
- **Language and toolchain.** Python 3.13.1, standard library only, no `pip install`. Developed on Windows 11 with Git Bash. Every command uses `python -I`. Claude Code 2.1.353 (`claude-opus-5-5`) built it under Prathamesh's direction.
- **Data.** Public board APIs only (`api.ashbyhq.com`, `boards-api.greenhouse.io`). The persona is fictional. No real résumé or contacts ([DATA-BOUNDARY.md](DATA-BOUNDARY.md)).
- **Labels.** **REAL** = the live run and its proposal. **SEEDED** = labelled demo copies under `seeded/`, approved only by `SEEDED-demo`. **SYNTHETIC** = test worlds.

## Exact commands (fresh clone), with the output to expect

All commands are offline except the one marked LIVE.

> **Clone size.** This branch lives in the whole course repository. Prathamesh's clean clone on 2026-12-19 downloaded **about 927 MB**. A shallow clone (`git clone --depth 1 --branch prathamesh-p-final-project …`) should download less; that has not been measured.
>
> **Folder alone (the submitted ZIP) vs the full clone.** Every command below runs from `final-project/` alone except `check_links.py`. Its 9 links into `../js1-contract-and-watch/` and `../js5-gate-register-run/` resolve only inside the full repository (shown 2026-12-19 16:10, `demo/49`). From the folder alone, the suite reports `OK (skipped=1)`: that skipped test compares the vendored JS5 evaluator with the JS5 original, which is absent.

In **Git Bash** (macOS/Linux too):

```bash
git clone https://github.com/prpathak1/info-7375-prompt-engineering-for-generative-ai.git
cd info-7375-prompt-engineering-for-generative-ai
git checkout prathamesh-p-final-project
cd fall-2026/prathamesh-p/final-project
python --version
python -I -m unittest discover -s tests
python -I agent.py run --replay raw/2026-12-13/capture.20261213T142716-3c2130.json --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json
python -I agent.py check --fingerprint 0fe6dd476bbcc259f072d4c35deb471a53ee97ac6c0580d42b86691e6a9ebd45
python -I verify_ledger.py
python -I eval_gate.py evalset
python -I dev_eval.py
python -I score_holdout_final.py
python -I agent.py status
python -I check_claims.py
python -I check_links.py
```

In **Windows CMD**:
- Use backslashes in `cd`.
- Keep each command on one line, because `\` does not continue a line in CMD.
- If `python` is not found, use `py -3.13` in its place.
- Every other command is identical.

```bat
git clone https://github.com/prpathak1/info-7375-prompt-engineering-for-generative-ai.git
cd info-7375-prompt-engineering-for-generative-ai
git checkout prathamesh-p-final-project
cd fall-2026\prathamesh-p\final-project
python --version
python -I -m unittest discover -s tests
python -I agent.py run --replay raw/2026-12-13/capture.20261213T142716-3c2130.json --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json
python -I agent.py check --fingerprint 0fe6dd476bbcc259f072d4c35deb471a53ee97ac6c0580d42b86691e6a9ebd45
python -I verify_ledger.py
python -I eval_gate.py evalset
python -I dev_eval.py
python -I score_holdout_final.py
python -I agent.py status
python -I check_claims.py
python -I check_links.py
```

| Step | What to expect (as seen on 2026-12-19, 15:46-15:53 EST) |
|---|---|
| `python --version` | `Python 3.13.x`. Standard library only; nothing to install. |
| unit tests | About 20-40 s (21.9 s on Prathamesh's clean clone). Ends `Ran 389 tests` and `OK`, or `OK (skipped=1)` from the folder alone. Prathamesh's clone of `d534cfb2` showed 385, because 4 tests were added after it. **Every `FAIL`, `REFUSED`, `ORPHAN`, `ConfigRefused` or traceback-looking line printed *during* the run is expected, as long as the run ends with `OK`.** These lines come from tests that check failure cases. |
| replay run | `[agent] run <id> (replay) -> awaiting_human (exit 0) in 4 steps`, then `evaluated=8 skipped=5 escalated=1 passed=2`. Shown: P1 pass, P2 pass, P6 escalate. Skipped: P3, P4, P5, P7 (HTTP 404), P8. It writes a new `proposals/`, `traces/` and `runs/` file. The fingerprint will usually differ from `8d343d96…` (working folder), because it hashes the code files and Git stores them with different line endings. **Observed:** `da2e8568…` on Prathamesh's clean Windows clone of `d534cfb2`. The proposal expired on 2026-12-14, so it can never be released. |
| `agent.py check --fingerprint 0fe6dd47…` | `[check] REFUSED: truth 2: the last decision is 'escalate' to international student office (DSO): …` (exit 1). This is Prathamesh's REAL decision. |
| `verify_ledger.py` | `records_on_disk=1 anchor_lines=1`, then `[verify_ledger] PASS` |
| `eval_gate.py evalset` | `evaluated=20 skipped=18 escalated=1 passed=1 … match=20/20` |
| `dev_eval.py` | Part 1: H01-H30, `reaches me 6/30` before and after, H02 listed as a costly error. Part 2 ends `deliberate failure cases: 8/8 behaved as expected`. The "before" evaluator is the vendored JS5 copy in `vendor/` (sha256 in `vendor/SHA256SUMS`), so this also runs from the folder alone. *Display quirk:* in Windows CMD the dash in H11's title ("Senior Engineering Manager – Network Connectivity") can show as a blank. |
| `score_holdout_final.py` | `[refused] out/HOLDOUT-FINAL-SCORE.md exists: the held-out set is scored once.` (exit 2). The score is in that file. |
| `agent.py status` | One line per run and per proposal; `0fe6dd47…` shows `records=1 last=escalate`. |
| `check_claims.py` | Every claim `supported`; ends `[check_claims] live=31 unsupported=0 removed=0`. It rewrites CLAIM-GRAPH.md with a new timestamp. |
| `check_links.py` | **Full clone only:** `[check_links] files=21 links=133 problems=0 -> PASS`. From the folder alone it reports 9 problems, all links into `../js1-…` and `../js5-…` (see the note above). |

**LIVE.** Only with Prathamesh's authorization; it sends 6 GETs:
```bash
python -I agent.py run --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json
```

**Human decisions.** Prathamesh only, typed by hand:
```bash
python -I agent.py approve --fingerprint <64 hex> --approver Prathamesh --statement "..."
```
The same pattern works for `refuse`, `defer` (add `--defer-until <ISO time with zone>`) and `escalate` (add `--escalate-to "<role>" --question "..."`).

**Fresh-clone test: run by Prathamesh on 2026-12-19, about 16:03-16:08, in a real Windows CMD window, on commit `d534cfb2`. Every step matched.** No stranger was available. The findings, and the changes they led to, are in [STRANGER-RUN.md](STRANGER-RUN.md).

## Actual runs (2026-12-19, EST; outputs in `demo/`)

- **Setup.** 14:37-14:38: the inherited suite passed (306 OK, `demo/00`) after four input files the tests read were copied.
- **Held-out set.** 14:39:07: drawn once, before any fix (30 of 299 unexposed OpenAI postings, `demo/01`).
- **Red tests.** 14:40-14:41: 21 of 24 red tests failed (`demo/02`). Contract approved 14:51:26 ([FINAL-GATE.md](FINAL-GATE.md)).
- **Fixes and agent.** 14:51-14:55: fixes 1-6 and `agent.py`, test-first (`demo/05`, `demo/06`).
- **Dev evaluation.** 14:55-14:57: X1-X16 20/20; 8 of 8 deliberate failure cases as expected; H02 dropped, a known costly error (`demo/07`, `demo/08`).
- **Replay.** 14:57:30: offline replay reproduced the JS5 REAL result (`demo/10`).
- **Controlled failure.** 15:04:40-15:14:04: predicted, triggered (SEEDED), caught by `verify_ledger`, recovered by Prathamesh at 15:11:56, fixed (E4) and re-triggered ([FAILURE.md](FAILURE.md); `demo/14`, `demo/19`, `demo/23`). Suite 363 OK (`demo/22`).
- **REAL live run.** 15:14:29: 6/6 GETs; stopped at the gate with P1 and P2 passing and P6 escalated (`demo/24`).
- **Gate decision.** 15:19:33: Prathamesh **escalated** it to the DSO; nothing was released (`demo/25`).
- **Review.** 15:32-15:35: a fresh `claude -p` returned 10 findings. All were reproduced (`demo/31`), and Prathamesh judged all 10 genuine. Finding 5 was a regression Claude Code made in fix 5.
- **Finding 5 fixed.** 15:42.
- **Held-out set, scored once.** 15:42:33: **correct drop 29/30, 0 cheap errors, 1 costly error (F04, unsure, dropped on its title)**. The evaluator skipped all 30, so the sample cannot tell it apart from "skip everything" ([out/HOLDOUT-FINAL-SCORE.md](out/HOLDOUT-FINAL-SCORE.md)).
- **Remaining fixes.** 15:43-15:46: findings 1-4, 9 and part of 10, test-first. Suite **385 OK** (`demo/39`).

## Failed runs, and mistakes caught (all in [FRICTIONAL.md](FRICTIONAL.md))

- **Inherited suite.** The first two runs errored on missing input files (F3).
- **Red-test file.** It first crashed: a helper named `run` shadowed `unittest`'s own method (F7).
- **Held-out leak.** One test used a held-out sentence. It was removed, and F19 is flagged (F7c).
- **Dev harness.** It double-counted boilerplate and wrongly dropped H03; fixed (F11).
- **Recovery.** Two `!` attempts did not run because of a `cd` into the folder the shell was already in (F16). A check command used `&&` after a command that exits 1 when it refuses (F20).
- **Encoding.** `demo/08` was written in cp1252 and the claim checker could not read it. A UTF-8 copy was made and the original bytes kept (F21).

## Demo

- **File:** `Pathak_Prathamesh_FinalProject_demo.mp4`. It is **kept out of git and out of the ZIP**.
- **Length:** 4:30 (Prathamesh). `ffprobe` measures 273.1 s (4:33), checked by Claude Code on 2026-12-20. Under the 5-minute limit either way.
- **SHA-256:** `bbf7e9cb7f1a6ba1e35eabcc905918f5d2bc5b2eeb9e8c7ee75f3b98efe6e7f9`. Given by Prathamesh, and re-computed by Claude Code from the file in Downloads on 2026-12-20: it matches.
- **Link:** [Pathak_Prathamesh_FinalProject_demo.mp4 on Northeastern OneDrive](https://northeastern-my.sharepoint.com/:v:/r/personal/pathak_prat_northeastern_edu/Documents/Pathak_Prathamesh_FinalProject_demo.mp4?d=w09ef0c67a4f74443a7e2c09818940955&csf=1&web=1&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=4d1jgH). Prathamesh's own account; viewing may require a Northeastern login.
- **Provenance (as Prathamesh stated it):** recorded by Prathamesh and narrated in Prathamesh's own voice. The outline and script were drafted by Claude in claude.ai chat at Prathamesh's request.

## Packet and sign-off

- **The ten documents:** [PACKET.md](PACKET.md).
- **Done:** the sign-off ([SIGNOFF.md](SIGNOFF.md)), TRANSFER-REFLECTION (NARROW), the clean-clone run ([STRANGER-RUN.md](STRANGER-RUN.md)) and the demo (above).
- **Still open:** nothing in the folder. The ZIP and the Canvas submission are separate steps.
