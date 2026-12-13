# SIGN-OFF: JS5

> Structure and the "Checked properties" rows: Claude Code, from the files (2026-12-13 ~15:20 EST). The "Cleared by", "Not checked" and "Not claiming" sections: **Prathamesh's**, recorded verbatim 2026-12-13 15:18:35 EST (time from `date` when the message arrived). **Provenance, as Prathamesh stated it:** drafted by Claude in a claude.ai chat; approved by Prathamesh. **Signed by Prathamesh, 2026-12-13** (recorded 2026-12-13 15:23:35 EST).

## Checked properties and tests

| Property | Checking method | Result (from files) |
|---|---|---|
| The approval predicate (9 truths), the fingerprint, expiry, scope, refuse/defer/escalate | `tests/test_gate.py`: 49 tests, written before the code (red: `demo/01`) | pass (`demo/25`) |
| One changed posting blocks an old approval, naming the posting and field | SEEDED demo on a copy of tonight's capture | "truth 3: fingerprint mismatch: P1 body_sha256" (claim C9) |
| Adversarial attempts (replay, expiry, wrong approver ×2, prefix, widened, injection) | SEEDED demo | 7 of 7 refused (claim C10) |
| The capture stays inside its approval (6 GETs, two hosts, PAUSE) | `tests/test_capture.py` (6) + the live run | 6/6 requests used (claim C3) |
| Evaluation set X1-X16 on stored real data | `python -I eval_gate.py evalset` | 20 evaluated, 18 skipped, 20/20 as expected (claim C8) |
| Real skip rate | the real proposal | 5 of 8 skipped (claim C6); 3 shown, within the budget of 5 (claim C7) |
| Controlled failure | prediction (14:35:16), trigger, independent `verify_release.py` (tests first) | ORPHAN caught; the prediction matched on 3 of 4 points (`FAILURE.md` §3) |
| Recovery and fix | Prathamesh's recovery; the `gate.release` fix with a crash-reproducing test (red: `demo/17`) | verify PASS; after the fix, the second release is `GateRefused` (claims C14, C15) |
| Every report claim traced to a record | `python -I check_claims.py` | 20 live claims supported, 0 unsupported, 2 orphans removed (`CLAIM-GRAPH.md`) |
| Packet links | `python -I check_links.py` (paths, anchors, quotes) | PASS: 19 files, 78 links, 0 problems (`demo/27`). Not a reading: Prathamesh did not open every document (Not checked, item 8) |
| Review findings | fresh `claude -p`, then a read-only reproduction against the code | 10 findings reproduced (`demo/26`); verdicts in `AUDIT-NOTE.md` |
| Privacy | `python -I redact_paths.py`; email scan of tonight's captures | 0 user paths; only `hr@cloudflare.com` (claim C18) |
| Whole suite | `python -I -m unittest discover -s tests` | **306 tests OK**, 2026-12-13 15:19:52 (`demo/27-final-checks.txt`) |

## Cleared by (Prathamesh)

- **APPROVAL decisions, the evaluation set, the register, the failure prediction, the recovery and the escalation:** Prathamesh (sheets A-E).
- **The fetch allow-list:** code (GATE, tested).
- **The audit verdicts:** Prathamesh, drafted by Claude in claude.ai and checked against the code by Claude Code.

## Not checked (Prathamesh)

1. Who was at the keyboard when "Prathamesh" approved; the approver is a typed name.
2. Refuse followed by approve still releases, contrary to APPROVAL §4.
3. Location drift is never checked on the real run.
4. verify_release does not check that an approval record exists.
5. The 9 genuine review findings are documented, not fixed.
6. Whether P1 and P2 are actually good jobs for me.
7. The legal meaning of the export-control sentence.
8. I did not open every packet document myself.

## Not claiming (Prathamesh)

- Not that the gate is safe to rely on.
- Not that the skip rate generalizes beyond these 8 postings and 20 evaluation cases.
- Not that P1 or P2 fit me.
- Not that the export-control sentence excludes or allows an F-1 holder.

## Signature

"I have read README.md and SIGNOFF.md and I stand behind them."

- **Signed**
- Name: **Prathamesh**
- Date: **2026-12-13** (Prathamesh's message; Claude Code's `date` when it arrived: 2026-12-13 15:23:35 EST)
