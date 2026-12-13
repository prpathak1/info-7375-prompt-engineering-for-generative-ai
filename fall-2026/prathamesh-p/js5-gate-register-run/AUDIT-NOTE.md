# AUDIT NOTE: review of the gate, register and controlled failure (with Gap Account)

## 1. Predictions (Prathamesh, recorded 2026-12-13 14:57:09 EST, before the reviewer ran)

Provenance, as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh adopts them as Prathamesh's predictions.

1. The approver check is only procedural: Claude Code and I run as the same Windows user, so "approver" is just a typed name and nothing technical stops someone else from approving.
2. The evaluation set is partly self-graded: Claude drafted both the expectations and the code, so 20/20 matches is not independent proof; and the boilerplate rule (a sentence in 3 or more postings) wrongly skipped P4 on what looks like a team template.
3. gate.py itself is not in the proposal's code_hashes, so the gate's code could change after an approval without invalidating it.

## 2. The review

- **Reviewer:** a fresh `claude -p` (model `claude-opus-5-5`, Claude Code CLI 2.1.346), run 2026-12-13 **14:57:41-15:00:13 EST**. Flags: `--tools ""`, `--no-session-persistence`, `--strict-mcp-config`, `--disable-slash-commands`. Run from the scratchpad folder, so it had no repo or chat context. Exit 0; cost reported as **US$0.62**; 1 turn. It was **not told Prathamesh's predictions**.
- **Input:** the 6 files Prathamesh chose, concatenated with their sha256s: `review/REVIEWED-BUNDLE-20261213T145733.txt`. Prompt: `review/REVIEW-PROMPT.txt`.
- **Output:** raw JSON `review/REVIEW-claude-20261213T145733.raw.json`, extracted text `review/REVIEW-claude-20261213T145733.md` (unchanged), timing `review/REVIEW-claude-20261213T145733.timing.txt`, stderr (empty).
- **10 findings.** Full text, verbatim, in `review/REVIEW-claude-20261213T145733.md`. Each row below is Claude Code's one-line summary plus its mapping against the predictions; **the verdict columns are Prathamesh's** (sheet F).

| # | Finding (summary; full text in the review file) | Against the predictions (Claude Code's mapping) | Verdict (Prathamesh) | Code check of the verdict (Claude Code) |
|---|---|---|---|---|
| 1 | Approval can be granted with no human review via a fake SEEDED label (gate.py APPROVERS / build_proposal(label=...) / release) | **Not predicted.** Related to prediction 1 (authority), but through a different, code-level route: the `SEEDED` label is not tied to a `seeded/` root, so `SEEDED-demo` can approve a proposal built on the real folder. Prediction 1 named the same-Windows-user limit, which the reviewer did not raise | **GENUINE**: the SEEDED label is a field, not tied to a seeded/ path. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: `build_proposal(label="SEEDED")` on a root not under `seeded/` + a `SEEDED-demo` approval → released a file saying "act on by hand" (`gate.py:158`, `APPROVERS` `:54`). Agrees. |
| 2 | Evaluation verdicts are not in the fingerprint (truth 6 reads an editable field); `eval_gate.py`, `gate.py` and the `--corpus` input are not hashed, while `filter.py` (unused by the gate) is | **Partly predicted:** prediction 3 (`gate.py` not in `code_hashes`) is inside this finding. Not predicted: the eval verdict being editable, `eval_gate.py` not hashed, `filter.py` hashed but unused, the corpus not hashed | **GENUINE**: includes my prediction 3; hashing filter.py but not gate.py / eval_gate.py / the corpus is backwards. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: editing P6's verdict escalate→pass in the proposal file left the fingerprint unchanged and made it releasable (`proposal_fp` `:110-112` hashes only `[p, posting fingerprint]`; `CODE_FILES` `:55`). Agrees. |
| 3 | `refuse` is not final (last record wins); deleting a record can revive an old approval; record numbering can collide after a deletion | **Not predicted** | **GENUINE**: deleting a record can revive an old approval. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: approve, refuse → refused; delete the refuse record → releasable. Also: refuse-then-approve is releasable (`last = recs[-1]` `:312`), which contradicts APPROVAL §4's "never releases this fingerprint"; and numbering after a deletion raises `FileExistsError` (`:269`). Agrees; the last two sub-points are not named in the draft. |
| 4 | `defer_until` is stored but never enforced | **Not predicted** | **GENUINE**: defer_until is stored but never enforced. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: approve 1 min after "defer until +20 h" → releasable. `defer_until` appears in `check_release` only in a message string (`:319`). Agrees. |
| 5 | E-auth misses or downgrades explicit exclusions (negation heuristic; A7 `continue` skips other phrases in the sentence; no "current or future sponsorship" phrasing) | **Not predicted as stated.** Prediction 2 said the evaluation set is self-graded; this finding gives concrete sentences the 20/20 set never contained. It is consistent with prediction 2, but the reviewer did not make the self-grading point | **GENUINE**: phrase lists are finite; "current or future sponsorship" wording is missed. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced all three reviewer sentences: "Candidates without U.S. citizenship…" → escalate (negation guard, `eval_gate.py:153/168`); the A7 + "U.S. persons only" sentence → escalate (the `continue` at `:161`); "…without the need for current or future visa sponsorship" → **pass**. Agrees; the first two are separate defects from the phrase list. |
| 6 | Any non-empty text counts as resolving an escalation | **Not predicted** | **GENUINE BUT BY DESIGN**: the gate cannot judge whether a human's answer is true; it records who gave it. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: resolution text "will ask DSO next week" → releasable (truth 6 checks only non-empty, `:332`). The record holds the approver's name; a resolution has no separate source field. Agrees. |
| 7 | E-loc: 2-letter country codes read as U.S. states ("Berlin, DE"); any one office being U.S. passes; drift never checked on the real run; P6 passed on an office while X7 "expected to skip" | **Not predicted.** The P6/X7 point touches the evaluation set (prediction 2's area), but the boilerplate/P4 part of prediction 2 was **not** raised. Where to check: X7's approved expectation in `eval/EVAL-SET.json` says skip *unless a U.S. place is named* | **PARTLY**: "DE" read as Delaware is a real bug; "any one U.S. office passes" is a design choice; the X7 point is a **FALSE POSITIVE**, because the approved expectation said "skip unless a U.S. place is named". | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: `_is_us("Berlin, DE")` = True; `e_loc(["Bengaluru, IN"])` = pass (`_ABBR_RE` `eval_gate.py:121/128`). X7-P6's approved expectation is `{verdict: skip, check: E-loc, unless: us_place_named}`: false positive confirmed. **Not judged in the draft:** the reviewer's sub-point that drift is never checked on the real run is also true (`build_proposal` passes no `claimed_location`), while APPROVAL §5 E-loc says "or the location differs from the proposal record". |
| 8 | The fixed REAL release filename forces archiving, which is undefined and then breaks `verify_release`; `verify_release` does not check that an approval record exists | **Not predicted** | **GENUINE**: fixed release filename with undefined archiving. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: a day-2 proposal is refused at truth 8 while the day-1 file exists; moving the day-1 file to `archive/` makes `verify_release` FAIL (missing=1). **Not judged in the draft:** a hand-written release file + log line with **no approval record** passes `verify_release` (it never checks `approvals/`). |
| 9 | Overflow uses P1-P8 order, not FILTER R1 order; `OVERFLOW.md` is written once and goes stale; overflow is written before the refuse check; re-proposing crashes with `FileExistsError` | **Not predicted** | **GENUINE, LOW IMPACT**: overflow was 0 tonight. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Reproduced: overflow = P6, P7, P8 in SCOPE order (`shown[ATTENTION:]` `:192`); re-proposing the same capture → `FileExistsError`. Tonight's proposal had overflow 0 (claim C7). Agrees. |
| 10 | No lock between the check and the log append, so two concurrent releases can both log; a naive `captured_at` raises `TypeError`, not `GateRefused` | **Not predicted.** It is the same failure class as the controlled failure (single use), reached by concurrency instead of a crash | **GENUINE**: no lock around release; the same failure class as JS4. | Code check (Claude Code, read-only, 15:13:15, `demo/26-findings-reproduced.txt`): Code: `release()` takes no lock between `check_release` and the log append (`:384-408`). Reproduced: a naive `captured_at` → `TypeError` (not `GateRefused`) at truth 4 (`:327`). Agrees. Note: the reviewer compared it to JS5's FAILURE.md (single use broken); the draft compares it to JS4 (the notes lock). Both are concurrency/single-write failures. |

**Predictions vs findings, counted (Claude Code; Prathamesh may disagree):**
- Prediction 1 (approver only procedural): **not raised as stated.** Finding 1 is a different, concrete authority bypass.
- Prediction 2 (self-graded evaluation set; P4 boilerplate skip): **not raised.** Findings 5 and 7 show cases the set lacks; P4 is not mentioned.
- Prediction 3 (`gate.py` not in `code_hashes`): **raised**, inside finding 2.
- Findings not predicted at all: 3, 4, 6, 8, 9, 10, and most of 1, 2, 5, 7.

## 3. Verdicts and Gap Account

**Verdicts recorded 2026-12-13 15:12:32 EST** (from `date` when Prathamesh's message arrived). **Provenance, as Prathamesh stated it:** drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh. Before recording, Prathamesh asked Claude Code to check each draft verdict against the code and to fix nothing. Claude Code reproduced all 10 findings read-only, in temporary SYNTHETIC folders (`review/verify_findings.py`, output `demo/26-findings-reproduced.txt`, 15:13:15). **No finding contradicted a draft verdict.** Two findings (7, 8) and one (3) have sub-points the drafts do not judge; they are noted in the table above, not decided for Prathamesh.

| Verdict | Findings |
|---|---|
| Genuine | 1, 2, 3, 4, 5, 8, 10 |
| Genuine, low impact | 9 |
| Genuine but by design | 6 |
| Partly (one bug, one design choice, one false positive) | 7 |
| False positive (whole finding) | none |

**Predictions (Prathamesh):** 1 of the 3 was raised (prediction 3, inside finding 2); predictions 1 and 2 were not.

**Nothing was fixed.** Every genuine finding stays open; the sign-off lists them as unchecked or known limits.

### Gap Account: what a files-only `claude -p` reviewer could never reach (Prathamesh)

- Whether these postings are actually good jobs for a real F-1 student. That needs my situation, the DSO's rules and the employer's real hiring practice, none of which is in the files.
- Who was really at the keyboard when "Prathamesh" approved. The files show a typed name, not a person.
- Whether the files it saw match what really happened. It trusted the bundle and could not see the live network, the timing or the runs.
- The legal meaning of the export-control sentences, which needs a DSO or a lawyer, not a code reader.
- Whether the evaluation set represents the real job market. That needs data from outside the folder.
- Its own findings are untested: it could not run code, so each finding is a hypothesis until reproduced.
