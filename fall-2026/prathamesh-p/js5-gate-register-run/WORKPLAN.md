# JS5 work plan (DRAFT, Claude Code, 2026-12-13 ~14:15 EST)

Paths are relative to `fall-2026/prathamesh-p/`. "Copied" means it is in this folder unchanged from `dd6e2e4`.

## 1. Graded items: what exists, and what must be built

| Graded item (pts) | Already exists in JS1-JS4 | Must be built for JS5 |
|---|---|---|
| **Approval gate, fingerprint, expiry, scope, evaluation, skip rate (14)** | Fetch gate and allow-list: `js2-loop-tools-diff/GATE.md` §2-§5 (copied as `GATE.md`), `policy.py`, `loop.py`. Independent checker pattern: `verify.py`. Liveness check C1 and location check C3: `js4-plan-evidence-memory/evidence.py`. Sha256 of every raw file: `raw/*/*.fetch.txt`. Re-check refusal on identical input (A6): `evidence.recheck_allowed`. Real evaluation cases: `js4.../out/evidence.jsonl`, `js3-filter-tool-score/out/decisions.all.v0.3.jsonl`, `js3.../audit/AUDIT.md`, `js3.../SHORTLIST.md` | `APPROVAL.md` (DRAFT written), approval sheet A; `tests/test_gate.py` first; `gate.py` (propose / approve / refuse / defer / escalate / release / status); `eval_gate.py` (E-live, E-loc, E-auth, E-kw); fresh capture of P1-P8 (6 GETs); the one-posting-change demonstration; skip-rate and adversarial report |
| **Register (10)** | Never-list: `GATE.md` §5, `js1-contract-and-watch/CONTRACT.md` §2-§3. Fictional persona: `fixtures/resume.fictional.json`. Real résumé excluded: `.gitignore`. Persona provenance: JS1 SOURCES | `REGISTER.md`: a data table (every source/file → public / synthetic / personal, storage, retention, deletion); owners and the pause switch (`PAUSE` file, checked by the gate); people involved, consent, contest mechanism; one deferral case |
| **Controlled failure, predicted and triggered, independent recovery (12)** | JS4 premortem and trigger: `js4.../JUDGMENT-SHEET.md` C, `workers_run.py --trigger-crash`, `out/trigger.log`, SIGNOFF premortem table. JS2 "finished but wrong" + `verify.py` | Your prediction (sheet D) recorded before the trigger; a trigger; an independent checker (`verify_release.py`, imports nothing from `gate.py`); the recovery, reviewed by you; `FAILURE.md` record with demo files |
| **Claim graph + packet + audit Gap Account (12)** | Claim → check rows: `js4.../EVIDENCE.md`, `out/evidence.jsonl`. Review pattern: `js4.../review/` (fresh `claude -p`, verbatim). Audit pattern: `js3.../audit/AUDIT.md` | `CLAIMS.json` + `check_claims.py` (every README/report claim → record file + locator; unsupported marked; one orphan removed and logged); `CLAIM-GRAPH.md`; the 10-document packet `PACKET.md` + `check_links.py` (every relative link resolves, and its anchor/quoted text is found in the target); `AUDIT-NOTE.md` (your predictions, verbatim findings, your verdicts, Gap Account) |
| **Decision + transfer reflection (6)** | JS4 driver's-seat table: `js4.../SIGNOFF.md`. "Least autonomy": `js1.../ACTION-SURFACES.md` | `DECISION.md` (ship/narrow/defer/stop with cited evidence) and `TRANSFER-REFLECTION.md`, both your words |
| **Sign-off + gate clearance (6)** | Format: `js4.../SIGNOFF.md` | `SIGNOFF.md`: checked properties and methods, who cleared each gate, ≥3 real unchecked items, claims not made, signed or withheld |
| **Frictional (10)** | JS1-JS4 `FRICTIONAL.md` (format reused) | `FRICTIONAL.md` (started), with your "My take:" lines |
| **GitHub matching Canvas (10)** | Fork remote `fork`; JS4 branch pushed; `.gitattributes` for byte-exact evidence | Commit on `prathamesh-p-js5-gate-register-run`, push, fresh-clone test run, `Pathak_Prathamesh_INFO7375_JS5.zip` (please confirm your last name), commit hash in Canvas. **Only when you authorize it.** |
| README (required) | JS4 README format | `README.md`: language, toolchain, exact commands, actual runs |

## 2. The ten-document packet: reuse vs. new

| # | Packet document | Can link to (existing) | Must be newly written |
|---|---|---|---|
| 1 | brief | `js1-contract-and-watch/CONTRACT.md` §0-§3 (scope, in, out, refuses) | `BRIEF.md`: JS5 goal in my words, what the agent may and may not do tonight; links the JS1 contract |
| 2 | data-boundary | `GATE.md` §5 (copied), `js1.../CONTRACT.md` §2-§3, `fixtures/resume.fictional.json`, `.gitignore` | `REGISTER.md` §Data serves as this document (required anyway) |
| 3 | action-surface map | `js1-contract-and-watch/ACTION-SURFACES.md` (3 surfaces, JS1 era: Lever only, no gate) | `ACTION-SURFACE-MAP.md`: tonight's surfaces (board GET, posting GET, file writes, approval record, release file; no send); links the JS1 comparison |
| 4 | plan | `PLAN.md` (JS4, copied; also `js4.../PLAN.md`) | `RUN-PLAN.md`: the supervised-run steps, budgets, stop conditions |
| 5 | gates | `GATE.md` (JS2 fetch gate), `js3.../FILTER.md` gates 1-4, JS4 `PLAN.md` §3a edge conditions | `APPROVAL.md` (DRAFT written) is the new gate |
| 6 | premortem | `js4.../JUDGMENT-SHEET.md` C and `js4.../SIGNOFF.md` "Premortem vs what happened" (precedent) | `FAILURE.md` §prediction (from your sheet D) |
| 7 | evidence | `js4.../EVIDENCE.md`, `js4.../out/evidence.jsonl` | `CLAIM-GRAPH.md` + `CLAIMS.json` for tonight's run |
| 8 | artifact | `js3.../SHORTLIST.md` (predecessor) | `out/RELEASED-SHORTLIST.md` (or the refusal record, if nothing is approved) and `out/EVAL-REPORT.md` |
| 9 | audit-note | `js3.../audit/AUDIT.md`, `js4.../review/` (precedents) | `AUDIT-NOTE.md` with Gap Account |
| 10 | transfer-reflection | `js4.../SIGNOFF.md` driver's-seat table, `js1.../ACTION-SURFACES.md` "Least autonomy" | `TRANSFER-REFLECTION.md` (your words) |

`PACKET.md` lists the ten with links; `check_links.py` opens each target and checks that it exists and that a stated quote/heading is in it. You still open each one (sheet H): the brief says "verify that it says what the link claims", which is a reading task, not only a path check.

## 3. Steps that need your judgment (with times)

| Step | Sheet | Time | When |
|---|---|---:|---|
| Approve/amend APPROVAL D-0..D-12; allow 6 GETs | A | 15 min | now |
| Check evaluation-set expectations | B | 10 min | now |
| REGISTER decisions | C | 10 min | ~16:15 |
| Controlled-failure prediction (before the trigger) | D | 5 min | ~16:45 |
| Decide on the real proposal (open URLs, run the command yourself) | E | 15 min | ~17:30 |
| Audit predictions, then verdicts, Gap Account | F | 15 min | ~18:15 / ~18:45 |
| Decision and transfer reflection | G | 10 min | ~19:15 |
| Open every packet link; sign-off | H | 10 min | ~19:45 |
| Authorize commit, push, ZIP; upload to Canvas | — | 10 min | ~20:15 |
| **Total** | | **~100 min** | |

## 4. Timeline to ~20:30 EST

| Time | Claude Code does | Prathamesh does |
|---|---|---|
| 14:10-14:30 | Branch, copy, inherited tests (done); APPROVAL DRAFT, sheets, this plan, FRICTIONAL, SOURCES (done) | — |
| 14:30-15:00 | waits | **Sheets A and B** |
| 15:00-15:45 | Records A/B; writes `tests/test_gate.py` first (red run saved); then `gate.py`, `eval_gate.py`; full suite | — |
| 15:45-16:15 | Fresh capture (6 GETs, if allowed); evaluation run on P1-P8 + X-set; skip rate, adversarial report; one-posting-change demo (SEEDED copy) | — |
| 16:15-16:45 | Drafts `REGISTER.md` (DRAFT) | **Sheet C** |
| 16:45-17:00 | Builds the trigger and `verify_release.py` (not run) | **Sheet D: prediction, before the trigger** |
| 17:00-17:30 | Runs the trigger, the check and the recovery steps; `FAILURE.md` | reviews the recovery |
| 17:30-17:45 | Prints the real proposal and its fingerprint | **Sheet E: decides, runs the command in person** |
| 17:45-18:15 | Release (if approved); `CLAIMS.json`, `check_claims.py`, `CLAIM-GRAPH.md` (orphan removed and logged); packet docs 1, 3, 4; `PACKET.md`, `check_links.py` | **Sheet F predictions** (before the review) |
| 18:15-18:45 | Fresh `claude -p` review (tools off, files only); findings copied verbatim into sheet F | — |
| 18:45-19:15 | README, SIGNOFF draft (signature blank), EVAL-REPORT | **Sheet F verdicts and Gap Account** |
| 19:15-19:45 | Records F; privacy scan; full suite; link check | **Sheet G** |
| 19:45-20:15 | Records G, H; final suite | **Sheet H: opens links, signs or withholds** |
| 20:15-20:30 | Commit, push, fresh-clone test, ZIP (**only after you say so**) | authorizes; uploads ZIP + commit hash to Canvas |

Buffer: about 3.5 h before the 23:59 deadline.
