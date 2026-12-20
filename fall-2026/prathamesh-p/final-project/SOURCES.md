# SOURCES: Final Project (Honest Shortlist)

## Brief and course
- Final Project brief: `08_final_project_agentic_system.md`, the local copy in Downloads (`01_final_project_pitch_film/`). Canvas: https://northeastern.instructure.com/courses/264628/assignments/3522376. Read in full 2026-12-19 about 13:50 EST.
- Course AI policy: https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/ai-policy.md
- AI policy video: https://youtu.be/8Ut0Cdl6vMw?si=9w3aEpt1ZyAR4Kiz

## Starting point (my own earlier work)
- JS5: `fall-2026/prathamesh-p/js5-gate-register-run/` at commit `70d74cadcc7d4d581cd2228a724ddaae192d3e96` (2026-12-13). Its SOURCES.md lists JS1-JS4 and their commits: JS4 `dd6e2e4`, JS3 `6196ba1`.
- **Copied** into `final-project/` on 2026-12-19 at 14:37: all `.py` files, `tests/`, `config/`, `fixtures/`, `eval/`, `holdout/`, `prompts/`, `raw/`, `state/`, `memory/`, `probes/`, `.gitignore` and `.gitattributes`. Also `GATE.md` (JS2), `PLAN.md` (JS4), `out/evidence.jsonl` and `out/decisions.all.v0.3.jsonl`, unchanged, because the inherited tests read them.
- **Not copied** (linked instead): JS5's write-ups, `demo/`, `review/`, `seeded/`, `notes/`, `approvals/`, `proposals/`.
- The October pitch film (`../final-project-film*/`, untracked locally) is not part of this submission.

## Data
- Public ATS board APIs only: `api.ashbyhq.com` and `boards-api.greenhouse.io`, allow-listed in code. Earlier captures are under `raw/`, each with its date.
- The final held-out set comes from `raw/2026-12-13/ashby-openai.20261213T142716-3c2130.json`, OpenAI's public job board, fetched 2026-12-13 14:27:16 EST.
- Persona: fictional (`fixtures/resume.fictional.json`). No real résumé, contacts or transcripts are in this folder.

## Toolchain
- Python 3.13.1, standard library only. Windows 11, Git Bash.
- Claude Code 2.1.353, model `claude-opus-5-5` (Opus 5.5).

## Vendored copies

- `vendor/js5-gate-register-run/eval_gate.py`: Prathamesh's own JS5 file, from commit `70d74ca`, copied unchanged (sha256 in `vendor/SHA256SUMS`). It lets `dev_eval.py` run from this folder alone.

## Third-party licenses
- None. There are no third-party packages. Job-posting text belongs to the employers and is stored only as raw evidence of what the public API returned.

## My work (Prathamesh)
- Approved the plan, 2026-12-19, in the message that began "Plan approved; start now".
- 14:51:26: adopted the sheet D premortem (option 1) and approved FINAL-GATE D-1 to D-18 with D-4 = Option A. Both were drafted by Claude in claude.ai chat at Prathamesh's request.
- 15:01:14: decided sheet B (no tuning; F10 in, F8 out), sheet E (anchor and verify_ledger, the trigger, recovery (a), the fix) and sheet F (live run after the controlled failure). The recommendations were drafted by Claude in claude.ai chat at Prathamesh's request.
- 15:11:56: ran the reviewed SEEDED recovery (`agent.py recover-ledger`).
- 15:19:33: REAL gate decision: escalated the live proposal `0fe6dd47…` to the DSO, with Prathamesh's own statement and question.
- 15:31:54: review predictions (drafted by Claude in claude.ai chat; adopted).
- 15:51:28: the October-change line, the delegation section, the NARROW decision, the Not-checked and Not-claiming lists, and authorization to commit and push (drafted by Claude in claude.ai chat; approved).
- 2026-12-20: recorded and narrated the demo (the outline and script were drafted by Claude in claude.ai chat); signed the sign-off.
- ~16:03-16:08: Prathamesh's own clean-clone run in CMD (commit `d534cfb2`) and its 6 findings.
- 15:40:50: the 30 held-out labels, made alone with no Claude drafting; the review verdicts, the Gap Account and the fix choices (drafted by Claude in claude.ai chat; approved).

## Claude's contributions (dated)

| Date (EST) | Model / tool | What it did | What Prathamesh decided |
|---|---|---|---|
| 2026-12-19 ~13:49-13:55 | Claude Code, Opus 5.5 | Read the brief and the JS5 README, AUDIT-NOTE, eval and holdout data. Ran the inherited tests in a scratch copy. Wrote the plan (sections 1-8) | Approved ("Plan approved; start now") |
| 2026-12-19 14:37-14:45 | Claude Code, Opus 5.5 | Created the branch and folder; copied the system; inherited tests (306 OK); `holdout_final.py` and its draw (14:39:07); `tests/test_holdout_final.py`; `tests/test_final_red.py` (red); `FINAL-GATE.md` (all DRAFT); this file and FRICTIONAL.md; sheets A, C, D | pending at the time; decided 14:51:26 (A, D) and 15:40:50 (C) |
| 2026-12-19 14:51-14:58 | Claude Code, Opus 5.5 | Recorded sheets D and A. Wrote `FAILURE.md` §1. Fixes 1-6 in `gate.py`/`eval_gate.py` and `agent.py`, test-first. Five test corrections (FRICTIONAL F10). `dev_eval.py`, the dev evaluation and the replay run | Sheet D option 1 adopted and sheet A approved (both drafted by Claude in claude.ai chat, per Prathamesh), 14:51:26 |
| 2026-12-19 15:01-15:07 | Claude Code, Opus 5.5 | Recorded sheets B, E and F (15:01:14). F10 lock and naive-time refusal; `agent.decide` and the anchor; `verify_ledger.py`; `trigger_ledger_deletion.py` and its SEEDED run (15:04:40); `agent.py recover-ledger`; all test-first. FAILURE.md sections 2-4 | Recovery pending at the time; Prathamesh ran it 15:11:56 |
| 2026-12-19 15:12-15:15 | Claude Code, Opus 5.5 | Read-only checks after Prathamesh's recovery (15:11:56); fix E4, test-first; re-ran the SEEDED trigger after the fix; the REAL live run (6 GETs, 15:14:29), stopped at the gate | Prathamesh ran the recovery; the gate decision was pending at the time (escalated 15:19:33) |
| 2026-12-19 15:21-15:26 | Claude Code, Opus 5.5 | Git-ignore and sha256 list for SEEDED raw copies; typed claims in `check_claims.py` (test-first); `CLAIMS.json`; drafts of the ten packet documents, PACKET, README and the STRANGER-RUN template | At the time the review and the sign-off were pending; the review ran 15:32 and Prathamesh signed 2026-12-20 |
| 2026-12-19 15:31-15:37 | Claude Code, Opus 5.5 | Recorded sheet G (15:31:54); built the review prompt and bundle; ran the fresh `claude -p` (approved); reproduced its 10 findings read-only (`review/verify_findings.py`); mapped them in AUDIT-NOTE section 2 | Verdicts pending at the time; given 15:40:50 |
| 2026-12-19 15:32:22-15:35:09 | Fresh `claude -p`, claude-opus-5-5, tools off, no context | Reviewed 6 files; 10 findings; US$0.68 | Verdicts given 15:40:50 (all 10 GENUINE) |
| 2026-12-19 15:40-15:48 | Claude Code, Opus 5.5 | Recorded the labels (verbatim) and verdicts; finding 5 fixed test-first; `score_holdout_final.py` and the single scoring run (15:42:33); findings 1-4, 9 and part of 10 fixed test-first; three tests updated; packet corrections; claims and links | Labels: Prathamesh's own. Verdicts and fix choices: Prathamesh (drafted in claude.ai chat). Sign-off pending at the time; signed 2026-12-20 |
| 2026-12-19 15:51-15:58 | Claude Code, Opus 5.5 | Recorded Prathamesh's README and TRANSFER text; drafted SIGNOFF (decision blank); README for bash/CMD with expected outputs; `.gitattributes`; privacy redaction; pre-commit checks; the commit and push (authorized 15:51:28) | Sign-off pending at the time; signed 2026-12-20 |
| 2026-12-19 16:09-16:13 | Claude Code, Opus 5.5 | Recorded Prathamesh's clean-clone run in STRANGER-RUN.md; README changes for findings 1-4; finding 6 fixed test-first (vendored JS5 evaluator); folder-alone proof run | Prathamesh ran the clean clone personally |
| 2026-12-20 15:08-15:20 | Claude Code, Opus 5.5 | Recorded the sign-off and the demo details (re-computed the SHA-256, measured the length); final checks; the commit, push, verification clone and ZIP (authorized 15:08:43) | **Signed by Prathamesh**: "I have read README.md and SIGNOFF.md and I stand behind them. Signed, Prathamesh, 2026-12-19" |

Prathamesh remains responsible for every claim in this folder.
