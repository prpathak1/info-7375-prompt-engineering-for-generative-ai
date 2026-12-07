# SOURCES: JS4

## Brief and course
- JS4 brief: `06_job_search_agent_4_plan_evidence_memory.md` (local copy in Downloads; Canvas https://northeastern.instructure.com/courses/264628/assignments/3522374). Read 2026-12-06 20:09 EST.
- Course AI policy: https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/ai-policy.md

## Starting point (inherited code)
- JS3: `fall-2026/prathamesh-p/js3-filter-tool-score/` at commit `6196ba1`. Copied: all `.py`, `tests/`, `fixtures/` (fictional résumé), `raw/`, `state/`, `out/`, `holdout/`, `prompts/`, `probes/`, `runs/`, `traces/`, `.gitignore`, `GATE.md`. JS1/JS2 code is included through JS3.
- Data: public ATS endpoints only (Greenhouse, Lever, Ashby board APIs), as allow-listed in `GATE.md` D-1.

## Claude's contribution (dated)
| Date (EST) | Model / tool | What it did | What Prathamesh decided |
|---|---|---|---|
| 2026-12-06 ~20:09-20:13 | Claude Code, Opus 5.5 (`claude-opus-5-5`) | Read the brief. Created the branch and folder. Copied the JS3 base. Ran the inherited tests. Drafted `PLAN.md` (all DRAFT), `JUDGMENT-SHEET.md` (blank verdicts), this file and `FRICTIONAL.md` | _pending_ |
| 2026-12-06 20:16:48-20:18:05 | Fresh `claude -p`, claude-opus-5-5, tools off | Reviewed PLAN.md (8 criticisms, raw output in `review/`) | Sheet B, pending |
| 2026-12-06 ~20:16-20:20 | Claude Code, Opus 5.5 | Recorded sheet A in PLAN.md. Ran the review and copied it into sheet B verbatim. Wrote `tests/test_js4.py` (22 tests, before any code) | Sheet A: D-0 to D-12 approved as drafted |
| 2026-12-06 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the sheet B verdict analysis | Prathamesh checked each criticism against PLAN.md and gave the verdicts |
| 2026-12-06 ~20:22-20:30 | Claude Code, Opus 5.5 | Wrote amendments A1-A8 into PLAN.md; part-2 tests; `plan_check.py`, `memory.py`, `evidence.py`, `workers.py`, `js4_run.py`, `workers_run.py` (not run), the SEEDED injection fixture; ran S0-S3 (live GETs to boards-api.greenhouse.io only) | Sheet B verdicts; §9 counterexample = criticism 4 |
| 2026-12-06 ~20:42-20:45 | Claude Code, Opus 5.5 | C1 404 sha fix + test; `s3-offline` (0 GETs); EVIDENCE.md; README/SIGNOFF drafts; privacy scan and redaction | Decisions at 20:42 (budget reading accepted, offline-only re-run, no budget change) |
| 2026-12-06 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the sheet C premortem (at Prathamesh's request) and the sheet D independence text | Prathamesh chose the premortem as the prediction and adopted sheet D |
| 2026-12-06 ~20:46-20:49 | Claude Code, Opus 5.5 | Recorded sheets C/D; wrote the `--trigger-crash` trigger; ran S4 (normal run + trigger); updated README/EVIDENCE/SIGNOFF; tests and privacy scan | — |
| 2026-12-06 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the sheet F verdicts, SIGNOFF not-checked items, claims not made, verification choice and driver's-seat reasons | Prathamesh reviewed and adopts them; signed 2026-12-06 |
| 2026-12-06 ~20:52-21:00 | Claude Code, Opus 5.5 | Recorded sheets E/F and the sign-off; removed outdated DRAFT wording; tests, plan_check and privacy scan; commit, push, fresh-clone test, ZIP | Commit and push authorized by Prathamesh |
