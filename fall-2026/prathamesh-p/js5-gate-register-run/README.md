# JS5: the gate, the register, and the supervised run

> Written by Claude Code, 2026-12-13 ~15:20 EST. **Prathamesh read it and stands behind it:** signed 2026-12-13 (2026-12-13 15:23:35 EST; see [SIGNOFF.md](SIGNOFF.md)).

- **Starting point:** JS4, `fall-2026/prathamesh-p/js4-plan-evidence-memory/` at commit `dd6e2e4`, copied here without its write-ups, `demo/` and `review/` (those are linked instead). The js1-js4 folders are unchanged.
- **Language and toolchain:** Python 3.13.1, standard library only, no `pip install`. Windows 11, Git Bash. Every command uses `python -I`. The reviewer was Claude Code CLI 2.1.346 (`claude -p`, model `claude-opus-5-5`).
- **Data:** public board APIs only. Tonight: `api.ashbyhq.com` and `boards-api.greenhouse.io`, 6 GETs. Earlier captures from JS1-JS4 are under `raw/`. The persona is fictional (`fixtures/resume.fictional.json`). The agent never applies, emails, messages or logs in.
- **Labels:** **REAL** = tonight's live capture and the real proposal. **SEEDED** = copies of the real capture under `seeded/js5-demo/`, approved by the demo approver `SEEDED-demo` (never by Prathamesh), used for the changed-posting demo, the adversarial attempts and the controlled failure.

## Documents

| | |
|---|---|
| The ten-document packet | [PACKET.md](PACKET.md): [BRIEF](BRIEF.md), [REGISTER (data boundary)](REGISTER.md), [ACTION-SURFACE-MAP](ACTION-SURFACE-MAP.md), [RUN-PLAN](RUN-PLAN.md), [APPROVAL (gates)](APPROVAL.md), [FAILURE (premortem and controlled failure)](FAILURE.md), [CLAIM-GRAPH (evidence)](CLAIM-GRAPH.md), [ARTIFACT](ARTIFACT.md), [AUDIT-NOTE](AUDIT-NOTE.md), [TRANSFER-REFLECTION (decision)](TRANSFER-REFLECTION.md) |
| Sign-off | [SIGNOFF.md](SIGNOFF.md) |
| Prathamesh's sheets A-H | [JUDGMENT-SHEET.md](JUDGMENT-SHEET.md) |
| Friction log, sources and Claude's contributions | [FRICTIONAL.md](FRICTIONAL.md), [SOURCES.md](SOURCES.md) |
| The plan before the run | [WORKPLAN.md](WORKPLAN.md) |
| Inherited, unchanged (tests read them) | [GATE.md](GATE.md) (JS2), [PLAN.md](PLAN.md) (JS4) |

## Code

| File | What |
|---|---|
| `gate.py` | propose / approve / refuse / defer / escalate / check / release; the 9-truth predicate; the fingerprint |
| `eval_gate.py` | E-live, E-loc, E-auth, E-kw; the evaluation set runner (imports nothing from the generator) |
| `capture.py` | tonight's 6-GET capture (allow-list, budget, PAUSE, write-once) |
| `gate_demo.py` | SEEDED demo: one changed posting, adversarial attempts |
| `verify_release.py` | the independent check for the controlled failure (imports nothing from `gate.py`) |
| `trigger_release_crash.py` | the SEEDED crash trigger |
| `recover_release.py` | the reviewed recovery (run by Prathamesh) |
| `check_claims.py`, `CLAIMS.json` | claim-to-evidence graph |
| `check_links.py` | packet link, anchor and quote check |
| `eval/EVAL-SET.json` | the approved evaluation set X1-X16 (real cases from JS1-JS4) |
| tests | `tests/test_gate.py` (49), `test_capture.py` (6), `test_verify_release.py` (9), `test_recover_release.py` (8), `test_packet_checks.py` (9), plus 225 inherited |

## Exact commands, in the order they were run on 2026-12-13 (EST)

```bash
python -I -m unittest discover -s tests            # 14:09 inherited: 225 OK (demo/00)
python -I -m unittest discover -s tests -p test_gate.py   # 14:22 red: ModuleNotFoundError eval_gate (demo/01)
python -I eval_gate.py evalset                     # 14:28:43 20 evaluated, 18 skipped, 20/20 as expected (demo/08)
python -I capture.py run                           # 14:27:16 REAL, LIVE: 6/6 GETs (demo/04)
python -I gate.py propose --manifest raw/2026-12-13/capture.20261213T142716-3c2130.json \
  --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json   # 14:27:23 REAL (demo/05)
python -I gate_demo.py --manifest raw/2026-12-13/capture.20261213T142716-3c2130.json \
  --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json   # 14:28:14 SEEDED (demo/06)
python -I trigger_release_crash.py --manifest ... --corpus ...   # 14:37:44 SEEDED, before the fix (demo/13)
python -I trigger_release_crash.py --manifest ... --corpus ...   # 14:44:17 SEEDED, after the fix (demo/19)
python -I gate.py escalate --fingerprint 3609485fe58b0d8bc06fb4176586b1f3a37be7ac4b747e9db692de021562ceec \
  --approver Prathamesh --statement "..." --escalate-to "international student office (DSO)" --question "..."
                                                    # 14:49:05 REAL, run by Prathamesh with !
python -I recover_release.py --root seeded/js5-demo/20261213T143744/crash --show            # by Prathamesh
python -I recover_release.py --root seeded/js5-demo/20261213T143744/crash --approver Prathamesh --statement "..."  # 14:51:50, by Prathamesh
python -I verify_release.py --root seeded/js5-demo/20261213T143744/crash                   # PASS, by Prathamesh
claude -p "$(cat review/REVIEW-PROMPT.txt)" --model claude-opus-5-5 --tools "" --output-format json \
  --no-session-persistence --strict-mcp-config --disable-slash-commands < review/REVIEWED-BUNDLE-20261213T145733.txt
                                                    # 14:57:41-15:00:13, run from the scratchpad folder
python -I check_claims.py                          # 20 supported, 0 unsupported, 2 orphans removed
python -I check_links.py                           # PASS
python -I redact_paths.py                          # privacy scan: 0 user paths
```

## Actual runs (past tense, for runs the files show)

- **REAL capture, 14:27:16:** 6 of 6 GETs. The OpenAI board returned 200 (904 postings; P1-P3 present). Cloudflare P4, P5, P6 and P8 returned 200. **P7 (8159206) returned 404**: a posting from the JS3 shortlist is dead.
- **REAL proposal, 14:27:23** (`3609485f…62ceec`, expires 2026-12-14 14:27:16):
  - 8 evaluated, **5 skipped (62.5%)**, 1 escalated, 2 passed. 3 shown, within the 5-posting budget.
  - Skipped: P3 London; P5, P8 outside the U.S. (from the `offices` field, which JS3 showed only as "Hybrid"); P7 404; P4 on the boilerplate rule.
  - Shown: P1, P2 (pass), and P6 (escalated on the export-control sentence).
- **REAL decision, 14:49:05:** Prathamesh **escalated** the proposal to the DSO. Nothing was released; `out/RELEASED-SHORTLIST.md` does not exist.
- **Evaluation set** (stored real cases): 20 evaluated, 18 skipped (90%), 1 escalated, 1 passed, 20/20 as approved.
- **SEEDED, changed posting:** an approved, unchanged proposal was releasable. After one space was added to P1's body, the same approval was refused: "truth 3: fingerprint mismatch: P1 body_sha256". 7 of 7 adversarial attempts were refused.
- **SEEDED, controlled failure:**
  - **Before the fix:** the prediction was recorded at 14:35:16, and the trigger crashed a release between its two writes at 14:37:44. `verify_release` reported the ORPHAN while the gate still said "releasable". A second release crashed with `FileExistsError` instead of going through (the one point where the prediction missed).
  - **Recovery:** Prathamesh reviewed the disk state and ran the recovery at 14:51:50; `verify_release` then PASSED.
  - **After the fix:** the log is now written first. The same crash leaves a consistent record, and the gate refuses at truth 8.
- **Review:** a fresh `claude -p` returned 10 findings. All 10 were reproduced against the code (read-only). Prathamesh's verdicts: 9 genuine (one of them by design, one low impact), 1 partly. 1 of the 3 predictions was raised.
- **Final checks, 15:19:52-15:20:19** (`demo/27-final-checks.txt`): suite **306 tests OK**; `plan_check` OK; `check_claims` 20 supported, 0 unsupported, 2 removed; `check_links` 19 files, 78 links, 0 problems; privacy scan 0 user paths. A grep for the account name found only the inherited JS1 attribution comment in `jobwatch.py` (a public repository path), not an email address.
