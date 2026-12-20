# AUDIT-NOTE: predictions, review, failed cases and Gap Account (packet 9 of 10)

> Structure and section 4 by Claude Code, 2026-12-19, between 15:21 and 15:26 EST.
> - **Prathamesh writes:** sections 1 and 3 (predictions, then verdicts) and section 5 (Gap Account).
> - **Order kept:** the predictions (section 1, 15:31:54) were recorded before the review ran (section 2, 15:32:22-15:35:09).
>
> Packet index: [PACKET.md](PACKET.md).

## 1. Predictions (Prathamesh), recorded 2026-12-19 15:31:54 EST, BEFORE the reviewer runs

Provenance, as Prathamesh stated it: the predictions were drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh adopts them as Prathamesh's own. Bundle and command approved in the same message. The reviewer is not told these.

1. **A forged recovery passes verify_ledger.**
   - Where: `agent.recover_ledger` and `verify_ledger.py`.
   - Why: `runs/ledger-recoveries.jsonl` is not itself anchored, and the reviewer name is typed text. Someone who deletes a refusal, then writes a recovery line plus a re-recorded decision, can make verify_ledger report "RECOVERED" and PASS.
   - The recovery path is a new way around the ledger, not the same as the known three-file deletion.
2. **Replay mode can produce a REAL proposal from a hand-edited manifest.**
   - Where: `agent.py run --replay` and `gate.build_proposal`.
   - Why: the fingerprint binds whatever the manifest says, but nothing proves the manifest came from a real fetch. An edited capture becomes a REAL proposal that a human could approve.
3. **The new evaluator rules trade one bug for another.**
   - Where: `eval_gate.py` (fix 5 E-auth phrases and fix 6 E-loc).
   - Why: the exclusion phrase list can now over-match benign sentences (for example "sponsor" in non-visa contexts), and the ISO-collision rule escalates ordinary U.S. "City, CA" postings, which could flood the 5-posting attention budget.

**Already known before the review** (FRICTIONAL F23; section 4 below). These are not credited to the reviewer:
- the overrun of `max_seconds`;
- the crash window between the decide record and the anchor;
- the three-file deletion;
- the procedural approver;
- all-or-nothing approval;
- H02 and the weak injection case;
- F8 and F9 open; F6 by design.

## 2. The review (model output, 2026-12-19 15:32:22-15:35:09 EST)

- **Reviewer:** a fresh `claude -p`, model `claude-opus-5-5`, Claude Code CLI 2.1.353.
  - Flags: `--tools "" --no-session-persistence --strict-mcp-config --disable-slash-commands`.
  - Run from the scratchpad with no repo context. 1 turn, exit 0, cost reported **US$0.68**.
  - It was **not told the predictions**.
- **Input:** the 6 files Prathamesh approved (`agent.py`, `gate.py`, `eval_gate.py`, `verify_ledger.py`, `FINAL-GATE.md`, `FAILURE.md`), each with its sha256: `review/REVIEWED-BUNDLE-20261219T153212.txt` (sha256 `b0f7a401…1d53`). A privacy scan of the bundle found 0 user paths and 0 email addresses. Prompt: `review/REVIEW-PROMPT.txt`.
- **Output:**
  - raw JSON: `review/REVIEW-claude-20261219T153212.raw.json` (`7854b7f5…1569`);
  - extracted text, unchanged: `review/REVIEW-claude-20261219T153212.md` (`2c88cc91…6291`);
  - timing file; stderr was empty.
- **10 findings.** The full text is in the review file.
- **Reproduction:** Claude Code reproduced each one read-only, in temporary SYNTHETIC worlds, at 15:35:59 (`review/verify_findings.py`, output `demo/31-findings-reproduced.txt`). Nothing was fixed.
- **The verdict column is Prathamesh's and is empty.**

| # | Finding (summary) | Against the predictions and the "already known" list (Claude Code's mapping) | Reproduced? (Claude Code, read-only) | Introduced by | Verdict (Prathamesh) |
|---|---|---|---|---|---|
| 1 | The E4 fix is bypassed by recording a new decision after deleting the newest refusal: the reused seq hides the gap, and `record_decision` never checks the gate log | **Not predicted as stated.** Prediction 1 named the *recovery* path and verify_ledger; this is a different route that fools the **gate**, while verify_ledger still reports MISSING. Not on the known list. | **Yes.** After deleting 002.refuse: refused ("ledger broken"). After a new 002.approve: **"all 9 truths hold"** | this project (fix E4) | |
| 2 | Editing the newest record's content (refuse→approve) is invisible to the gate | Not predicted; not known. Related to prediction 1's area (the ledger) | **Yes.** Releasable after the edit | this project (fix 3's chain cannot cover the tail) | |
| 3 | An incomplete or budget-exhausted capture can be replayed into a REAL proposal; a manifest with no label is REAL by default | **Prediction 2 raised** (replay of an unproven manifest becomes REAL). The reviewer adds the `complete:false` route and the default label | **Yes.** `max_requests=2` gives budget_exhausted; a replay of that manifest gives awaiting_human with a proposal | this project (agent `--replay`, D-5 enforced only in the loop) | |
| 4 | Proposal files are self-certifying. (A) A SEEDED-labelled file in the REAL root is approved by SEEDED-demo and released. (B) An edited verdict plus a recomputed fingerprint is accepted. | Close to **prediction 2** (proposals not tied to provenance), but through the proposal file, not the manifest. Not known. | **Yes, both.** A: SEEDED-demo accepted, releasable. B: releasable with no resolution | this project (D-9 enforced only in `build_proposal`; JS5 had no label check either) | |
| 5 | Three sponsorship exclusions ("not sponsor", "will not sponsor", "unable to sponsor") are commented out by the fix-5 edit | **Prediction 3 named this area** (the fix-5 rules) but predicted *over*-matching. This is *under*-matching, and it is a **regression Claude Code introduced** while editing `eval_gate.py` | **Yes.** "Cloudflare will not sponsor work visas…" gives **pass** now; JS5 gave **skip**. Source line 166 has the three patterns after `#` | **this project: Claude Code's edit, 14:52** | |
| 6 | `out/` holds both the gate log and the single-use log; clearing it re-enables a release; the FAILURE.md "three files" limit understates this | Overlaps the known three-file deletion, but **corrects it**: two deletions, or "archiving" `out/`, are enough. Related to the open JS5 F8 (archiving). | **Yes.** After a release, `out/` removed: releasable again | partly JS5 (single use in `out/`); the gate-log location is this project | |
| 7 | E-loc passes "Tbilisi, Georgia" and "Georgia" as U.S. places | Not predicted; not known. Prediction 3 named E-loc's *code* rule, not state names | **Yes.** Both **pass** | JS5 (`_STATES`), not changed here | |
| 8 | E-auth drops sponsorship *offers* ("with or without visa sponsorship"), skips "export control compliance", and escalates a hard exclusion after "no" | **Prediction 3 (over-matching) raised** in substance. The verdicts are identical in JS5, so the over-matching was **not introduced by fix 5** | **Yes.** skip, skip, escalate, the same in JS5 | JS5 | |
| 9 | `defer_until` is not validated: a naive value crashes the check with TypeError; a past value makes the defer meaningless | Not predicted; not known. The same class as the F10 naive-datetime fix | **Yes.** TypeError; a defer to the year 2000 was accepted and then releasable | this project (fix 4 reads the value without validating it) | |
| 10 | D-3/D-6 claims not enforced: no one-live-run-a-day check; `max_seconds` only before each request; CLI budgets not clamped; PAUSE only at step 1; "write-once" overstated; the gate docstring still names `filter.py` | **`max_seconds` was already known** (FRICTIONAL F23a). The rest was not predicted or known | **Yes** by code inspection. No day check, no clamp, PAUSE only in pause_check, `gate.py:25` names `filter.py`. *My script's docstring check printed False; a manual `grep` shows line 25 does name it: a bug in my check.* | this project | |

**Predictions vs findings, counted (Claude Code; Prathamesh may disagree):**
- **Prediction 1 (forged recovery passes verify_ledger): not raised as stated.** Findings 1 and 2 are different ledger bypasses that fool the gate, not verify_ledger.
- **Prediction 2 (a hand-edited manifest replayed into a REAL proposal): raised**, in finding 3, and finding 4 extends it.
- **Prediction 3 (new evaluator rules trade one bug for another): partly raised.**
  - The fix-5 edit did introduce a bug (finding 5), but it is under-matching caused by an editing error, not over-matching.
  - The over-matching in finding 8 predates this project.
  - The "City, CA" attention flood was not raised.
- **Already known and raised:** `max_seconds` (part of 10). Finding 6 corrects the stated three-file limit.
- **Not predicted and not known:** 1, 2, 4, 7, 9, most of 10.

**Packet statements these findings contradict.** They were listed here first, then corrected after Prathamesh's verdicts, each with a dated note "Correction 2026-12-19 15:47":
- GATES.md "Binding": "Change one byte and the gate refuses" (findings 2 and 4B).
- FAILURE.md section 5's limit statement (finding 6).
- FAILURE.md section 5: "the same deletion now gets … ledger broken" holds only if nothing is recorded afterwards (finding 1).
- FINAL-GATE D-5 (finding 3), D-6 "every write is write-once" (finding 10) and D-9 (finding 4A).
- AUDIT-NOTE section 4: "F5 (fix 5)" listed as fixed (finding 5 shows fix 5 removed three existing phrases).
- README and EVIDENCE describe fix 5 as passing its tests. It does, but the tests did not cover "will not sponsor".

## 3. Verdicts on each finding (Prathamesh), recorded 2026-12-19 15:40:50 EST

Provenance, as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh. Each verdict agrees with Claude Code's read-only reproduction (`demo/31`), and no verdict contradicts it.

| # | Verdict (Prathamesh, verbatim) | Action decided by Prathamesh |
|---|---|---|
| 1 | GENUINE: a new decision after deleting the newest refusal reuses the seq and hides the gap; record_decision never checks the gate log. | fix, test-first |
| 2 | GENUINE: the newest record's content can be edited without the gate noticing. | fix, test-first |
| 3 | GENUINE: an incomplete or unlabelled manifest can be replayed into a REAL proposal (my prediction 2). | fix, test-first |
| 4 | GENUINE: proposal files vouch for themselves (SEEDED label in the REAL folder; recomputed fingerprint after an edit). | fix, test-first |
| 5 | GENUINE, A REGRESSION introduced in this project: three sponsorship exclusions were commented out by the fix-5 edit. | fix FIRST, one regression test per phrase; then score the held-out set |
| 6 | GENUINE: clearing out/ re-enables a release; it corrects the "three-file" limit stated in FAILURE.md. | not fixed: documented as a limit |
| 7 | GENUINE, LOW IMPACT: "Georgia" the country passes as a U.S. place; inherited from JS5. | not fixed: limit |
| 8 | GENUINE, PREDATES THIS PROJECT: E-auth over-matches sponsorship offers and "export control compliance"; identical in JS5. | not fixed: limit |
| 9 | GENUINE: defer_until is not validated (a naive value crashes; a past value is meaningless). | fix, test-first |
| 10 | GENUINE: several D-3/D-6 promises are not enforced; only the max_seconds overrun was already known. | fix the CLI budget cap and the stale gate.py docstring; the rest is a limit |

**Predictions (Prathamesh):** 1 not raised as stated; 2 raised (finding 3); 3 partly raised (findings 5 and 8, with a different mechanism and origin).

## 4. Failed and weak cases already known (Claude Code, from the files)

| Case | What happened | Status |
|---|---|---|
| H02 (dev, labelled unsure) | Dropped by E-kw: its only skill (DNS) appears in repeated text. Same before and after the fixes. | Known costly error, not tuned (Prathamesh, 15:01:14) |
| Cheap errors on dev | H05, H14, H23, H24, H26 are not_fit but reach a person | Reported; not tuned |
| Deliberate case 6 (injection) | Both postings skip on E-kw, so "same verdict" was always going to hold | Weak: it shows there is no model, not resistance |
| F19 (held-out) | Claude Code saw eval_gate's verdict on F19's export sentence while drafting a test (14:40) | To be reported with the held-out score; Prathamesh's label is still blind |
| `dev_eval.py`, first draft | Counted one posting in 3 captures 3 times, which dropped H03 (fit) as "boilerplate" | Fixed before any conclusion was drawn (FRICTIONAL F11) |
| Five red-test corrections after the red run | Three contradicted the approved contract; one was harness setup; two inherited tests encoded old behaviour | Each logged before its fix ran (FRICTIONAL F10, F18) |
| The ledger | Deleting the newest record AND the last line of both logs goes unseen | Known limit (FAILURE.md section 5) |

**JS5 review findings and their fate in this project:**
- Fixed, each test-first: F1 (fix 2), F2 (fix 1), F3 (fix 3), F4 (fix 4), F5 (fix 5), F7a (fix 6), F10.
- **Correction 2026-12-19 15:47 EST (review 20261219T153212, Prathamesh's verdicts 15:40:50):**
  - **F5 (fix 5) was not cleanly fixed at first.** The 14:52 edit added the new phrase but commented out three existing ones (finding 5). Restored at 15:42 with a regression test per phrase.
  - Fix 2 (F1), fix 3 (F3) and fix 4 (F4) were also incomplete: review findings 4A, 1/2 and 9. Each was fixed again at 15:43-15:46.
- **Not fixed:** F8 (archiving the release file; `verify_release` ignores `approvals/`), listed under Not checked (Prathamesh, 15:01:14). F9 (overflow order; re-propose), deferred.
- **Accepted by design:** F6 (any resolution text counts).

## 5. Gap Account: what a files-only `claude -p` reviewer could never reach (Prathamesh, recorded 2026-12-19 15:40:50 EST)

Provenance: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh.

- It saw 6 files, not the tests, data or runs, so it could not see which findings the tests already cover or miss.
- It could not run code: every finding was a hypothesis until Claude Code reproduced it.
- It is the same model family that wrote the code, so blind spots shared by builder and reviewer stay invisible.
- It cannot judge whether the persona, the labels or the "fit" definition are right for a real F-1 student.
- It cannot know the DSO's answer on export control or whether P1 and P2 are actually good jobs.
- It cannot tell whether the captured postings match what the employers really published.
