# GATES: every human approval, tied to what the approver saw (packet 5 of 10)

> Written by Claude Code, 2026-12-19, between 15:21 and 15:26 EST.
> - **The contract:** [FINAL-GATE.md](FINAL-GATE.md), approved before the code.
> - **The fetch gate**, inherited from JS2: [GATE.md](GATE.md), copied unchanged.
>
> Packet index: [PACKET.md](PACKET.md).

## 1. The release gate in code (`gate.check_release`)

A release needs ALL of the following. The first one that is false stops the release and names itself in the refusal.

1. A decision record exists, with an authorized approver. REAL proposals accept only `Prathamesh`. SEEDED proposals accept only `SEEDED-demo`, and a proposal can be SEEDED only under a `seeded/` folder (fix 2).
2. The ledger is intact:
   - the hash chain holds from record 001 (fix 3);
   - the gate's own log `out/decisions.jsonl` lists no decision that `approvals/` has lost (fix E4);
   - no refusal exists, because a refusal is final (fix 3);
   - no defer is still running (fix 4);
   - the last decision is `approve`.
3. The fingerprint recomputes from the files: postings, **verdicts**, capture files, the **corpus** and the manifest (fix 1).
4. Not expired: 24 h after capture.
5. Every shown posting returned HTTP 200.
6. Every escalation has a recorded resolution.
7. The code is unchanged since the proposal: `gate.py`, `eval_gate.py`, `capture.py`, `agent.py` and the persona (fix 1).
8. This approval has not been used before (single use).
9. No `PAUSE` file is present.

The release itself takes `out/release.lock` before the check (review F10). It writes the log first, then the file.

## 2. Each human gate in this session, and what the approver saw

| Gate | Approver | What was shown when deciding | Decision (time from `date`) | Record |
|---|---|---|---|---|
| Plan | Prathamesh | the plan file (sections 1-8) | approved, "Plan approved; start now" | FRICTIONAL, "Claude suggestions" table |
| Contract (sheet A) | Prathamesh | D-1 … D-18 in full, in the reply | approved as drafted; D-4 = no model in the loop; 14:51:26 | [FINAL-GATE.md](FINAL-GATE.md) |
| Premortem (sheet D) | Prathamesh | options 1-5 in the reply | option 1 adopted; 14:51:26 | [FAILURE.md](FAILURE.md) section 1 |
| Tuning, F10, F8 (sheet B) | Prathamesh | dev results ([demo/08](demo/08-dev-eval.txt)): H02 dropped | no tuning; F10 in; F8 out; 15:01:14 | FRICTIONAL F13 |
| Controlled failure (sheet E) | Prathamesh | the E1-E4 design in the reply | approved; 15:01:14 | FRICTIONAL F13 |
| Recovery (E3) | Prathamesh | the disk state ([demo/18](demo/18-disk-state-before-recovery-SEEDED.txt)), and also listed with `!` by Prathamesh personally | ran `recover-ledger` personally; 15:11:56 | `seeded/final-demo/20261219T150440/ledger/runs/ledger-recoveries.jsonl` |
| Live run (sheet F) | Prathamesh | the 6 URLs and hosts | authorized; 15:01:14; run 15:14:29 | [demo/24](demo/24-agent-live-REAL.txt) |
| **REAL proposal `0fe6dd47…bd45`** | **Prathamesh** | the full proposal in the reply: P1, P2 pass; P6 escalate with the quoted EAR sentence; 5 skips with reasons ([demo/24](demo/24-agent-live-REAL.txt)) | **escalate** to "international student office (DSO)"; 15:19:33 | `approvals/0fe6dd47….001.escalate.json`, [demo/25](demo/25-gate-decision-REAL.txt) |

**Binding.** Every decision record names the full 64-hex fingerprint. The fingerprint covers exactly what was shown: postings, verdicts with their quoted reasons, code and corpus. Change one byte and the gate refuses at truth 3 or 7. That was shown on SEEDED and SYNTHETIC data: [demo/08](demo/08-dev-eval.txt) case 7, and `tests/test_final_red.py::TestFix1…`.

**Correction 2026-12-19 15:47 EST (review 20261219T153212, Prathamesh's verdicts 15:40:50):** as first written, this paragraph overclaimed.
- The fingerprint is an unkeyed hash, so a *new* proposal file with an edited verdict and a recomputed fingerprint was accepted (finding 4B).
- Editing the *newest* decision record's content was invisible to the gate (finding 2).
- A SEEDED-labelled file in the REAL folder could be approved by SEEDED-demo (finding 4A).

Fixed 15:43-15:46, test-first (`tests/test_review_fixes.py`, `demo/37` red and `demo/38` green):
- truth 3 now re-runs the evaluator and compares every stored verdict;
- the gate's log must match each record's file and sha256, and each file name must match its decision;
- D-9 is checked at decide and at release, not only at propose.

Still true: the fingerprint proves internal consistency, not who wrote the file. Truth 3's re-evaluation is what stops an edited verdict.

**Prathamesh's statement on the REAL decision (verbatim):** "I read the proposal. P1 and P2 look like real fits, but the approval covers all three and P6's export-control sentence still cannot be resolved, so I am not releasing this list."

## 3. Known limits of the gate

- **The approver is procedural.** The approver name is typed text. Claude Code and Prathamesh run as the same Windows user (JS5 prediction 1; FINAL-GATE D-14).
- **Approval is all-or-nothing per proposal.** Prathamesh's decision above names this directly: two fits are held back by the third.
- **Deleting a record together with the last line of both logs is not detected** (FAILURE.md section 5).
- **Correction 2026-12-19 15:47 EST (review 20261219T153212, Prathamesh's verdicts 15:40:50):** the line above understated it. Clearing `out/` alone deletes the gate's log and the single-use log, so a released approval becomes releasable again (finding 6). **Not fixed** (Prathamesh); it is a known limit.
- Not fixed, known limits (Prathamesh, 15:40:50):
  - "Georgia" (the country) passes E-loc (finding 7).
  - E-auth over-matches sponsorship offers and "export control compliance" (finding 8, as in JS5).
  - Not enforced: one live run a day, PAUSE re-checked before propose, and "write-once" for the append-only logs (rest of finding 10).
  - F8 (release-file archiving) is not checked.
- **Any non-empty resolution text satisfies truth 6.** This is review finding F6, accepted by design.
