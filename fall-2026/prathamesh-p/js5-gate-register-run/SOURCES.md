# SOURCES: JS5

## Brief and course
- JS5 brief: `07_job_search_agent_5_gate_register_supervised_run.md` (local copy in Downloads; Canvas https://northeastern.instructure.com/courses/264628/assignments/3522375). Read 2026-12-13 about 14:08 EST.
- Course AI policy: https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/ai-policy.md
- AI policy video: https://youtu.be/8Ut0Cdl6vMw?si=9w3aEpt1ZyAR4Kiz
- The Reallocation Engine (allowed by the brief): https://github.com/nikbearbrown/the-reallocation-engine. Used only indirectly, through the fictional persona format (see JS1 SOURCES). Madison (named in the brief as a possible résumé source, repository link unconfirmed) is **not used**.

## Starting point (inherited code and data)
- JS4: `fall-2026/prathamesh-p/js4-plan-evidence-memory/` at commit `dd6e2e4`. Copied: all `.py`, `tests/`, `fixtures/` (fictional résumé), `config/`, `raw/`, `state/`, `out/`, `memory/`, `notes/`, `holdout/`, `prompts/`, `probes/`, `runs/`, `traces/`, `.gitignore`, `.gitattributes`, `GATE.md`, `PLAN.md`. Not copied (linked instead): JS4's README, EVIDENCE, SIGNOFF, FRICTIONAL, SOURCES, JUDGMENT-SHEET, `demo/`, `review/`. JS1-JS3 code is included through JS4.
- Data: public ATS board APIs only (Greenhouse, Lever, Ashby), as allow-listed in `GATE.md` D-9. Persona: fictional (`fixtures/resume.fictional.json`, Tanvi Kulkarni, not a real person).
- Real cases in the APPROVAL evaluation set come from: `../js4-plan-evidence-memory/out/evidence.jsonl` and `EVIDENCE.md` (C1 404s, C3 location drift, C2 relist); `../js3-filter-tool-score/out/decisions.all.v0.3.jsonl`, `SHORTLIST.md`, `audit/AUDIT.md`; `raw/2026-11-25/ashby-tailscale...` (JS3 run) and `raw/2026-11-10/greenhouse-cloudflare-js2-does-not-exist...` (JS2 run).

## Claude's contribution (dated)
| Date (EST) | Model / tool | What it did | What Prathamesh decided |
|---|---|---|---|
| 2026-12-13 ~14:08-14:15 | Claude Code, Opus 5.5 (`claude-opus-5-5`) | Read the brief and JS1-JS4 documents. Created the branch and folder. Copied the JS4 base. Ran the inherited tests (225 OK). Drafted `APPROVAL.md` (all DRAFT), `JUDGMENT-SHEET.md` (blank verdicts), `WORKPLAN.md`, `FRICTIONAL.md`, this file. Picked the evaluation-set cases from JS1-JS4 records | Sheets A, B approved 2026-12-13 14:17:07 with D-9 and D-12 amended; 6 GETs approved |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the recommendations for sheets A and B | Prathamesh approved them, with D-9 = skip non-U.S. roles and D-12 = 15 min |
| 2026-12-13 ~14:17-14:31 | Claude Code, Opus 5.5 | Recorded sheets A/B; wrote `eval/EVAL-SET.json`, `tests/test_gate.py` (43) and `tests/test_capture.py` (5) before the code; wrote `eval_gate.py`, `gate.py`, `capture.py`, `gate_demo.py`; ran the LIVE capture (6 GETs, 14:27:16), the real proposal, the evaluation set and the SEEDED demo (approver `SEEDED-demo`, not Prathamesh); drafted `REGISTER.md` and sheets C/D | Sheets C and D approved 2026-12-13 14:35:16 (R-4 yes, R-7 amended; option 1 prediction) |

Prathamesh remains responsible for every claim in this folder.

| Date (EST) | Model / tool | What it did | What Prathamesh decided |
|---|---|---|---|
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted sheet C answers and the sheet D prediction | Prathamesh approved them; recorded 14:35:16 |
| 2026-12-13 ~14:35-14:38 | Claude Code, Opus 5.5 | Recorded sheets C and D (prediction first); R-4 PAUSE test then code; `.gitignore` + `IGNORED-COPIES.sha256`; `tests/test_verify_release.py` then `verify_release.py`; `trigger_release_crash.py` and its SEEDED run; `FAILURE.md` §2-§3 | recovery pending (Prathamesh's review) |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the recovery decisions | Prathamesh approved them; recorded 14:41:08 |
| 2026-12-13 ~14:41-14:46 | Claude Code, Opus 5.5 | `tests/test_recover_release.py` then `recover_release.py`; crash-fix tests (red) then the `gate.release` fix; trigger re-run on a new SEEDED root; privacy redaction; FAILURE §4 | recovery run and sheet E pending (Prathamesh) |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the three sheet F predictions | Prathamesh adopted them; recorded 14:57:09 before the review |
| 2026-12-13 14:57:41-15:00:13 | Fresh `claude -p`, claude-opus-5-5, tools off, no context | Reviewed 6 files (`review/`); 10 findings; US$0.62 | Sheet F verdicts pending |
| 2026-12-13 ~14:57-15:05 | Claude Code, Opus 5.5 | Recorded predictions; ran the review; mapped findings to predictions; tests then `check_claims.py`/`check_links.py`; `CLAIMS.json`, `CLAIM-GRAPH.md` (2 orphans removed); BRIEF, ACTION-SURFACE-MAP, RUN-PLAN, ARTIFACT, TRANSFER-REFLECTION (empty), PACKET | — |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the sheet F verdicts and the Gap Account | Prathamesh approved them; recorded 15:12:32 after the code check |
| 2026-12-13 ~15:12-15:14 | Claude Code, Opus 5.5 | Reproduced the 10 findings read-only (`review/verify_findings.py`, `demo/26`); recorded the verdicts, the code checks and the Gap Account | — |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted sheet G, the sheet H statement and the SIGNOFF content | Prathamesh approved them; recorded 15:18:35 |
| 2026-12-13 ~15:18-15:21 | Claude Code, Opus 5.5 | Copied sheet G verbatim; wrote SIGNOFF (signature blank), README, the PACKET update; ran the final checks; flagged two sheet G statements in FRICTIONAL | signature pending |
| 2026-12-13 (time not recorded here) | Claude, claude.ai chat (per Prathamesh) | Drafted the amended sheet G evidence paragraph | Prathamesh approved it and signed; recorded 2026-12-13 15:23:35 |
| 2026-12-13 ~15:23-15:35 | Claude Code, Opus 5.5 | Recorded the amendment and the signature; final checks; commit, push, fresh-clone test, ZIP | authorized by Prathamesh at 2026-12-13 15:23:35 |
