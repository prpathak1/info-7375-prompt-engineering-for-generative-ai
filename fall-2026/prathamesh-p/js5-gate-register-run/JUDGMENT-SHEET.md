# JS5 judgment sheet: Prathamesh only

Claude Code fills in **only the text to judge**. Every verdict column is yours and is blank. Run `date` (or let Claude Code record the time your message arrives) when you finish each sheet.
Total: **about 85 min** of your time, spread across the evening (timeline in `WORKPLAN.md` §4).

## A. APPROVAL.md DRAFT decisions (~15 min, now, before any gate code)

| ID | Decision (see APPROVAL.md) | Approve / Amend / Reject | If amend: new wording |
|---|---|---|---|
| D-0 | The gate guards one action: writing `out/RELEASED-SHORTLIST.md` | | |
| D-1 | Proposal = the 8 postings of JS3 SHORTLIST v0.3 (P1-P8), IDs fixed now | | |
| D-2 | Scope: openai + cloudflare only; fresh capture tonight; 6 requests (1 Ashby board + 5 Greenhouse single posts); no new postings added | | |
| D-3 | Expiry: capture + 24 h; no renewal; approval single use | | |
| D-4 | The 9 required truths, checked in order at release time | | |
| D-5 | Only Prathamesh approves, with the full 64-hex fingerprint, by running the command in person; Claude Code never runs `approve` | | |
| D-6 | Invalidation conditions | | |
| D-7 | Fingerprint contents; **all or nothing** when one posting changes (refusal names posting + field) | | |
| D-8 | refuse / defer / escalate semantics; agent contacts nobody | | |
| D-9 | Four evaluation checks (E-live, E-loc, E-auth, E-kw), independent code. **Your call:** are non-U.S. roles *skipped* or *escalated*? | | |
| D-10 | Skip rate reported as skipped/evaluated; < 50% reported as a failed health check | | |
| D-11 | The 7 adversarial attempts | | |
| D-12 | Attention budget: **5 postings / 10 min / 1 session per day**; overflow listed, never auto-approved. **Replace with your honest number.** | | |

Network: tonight's fresh capture makes **6 live GETs** to `api.ashbyhq.com` and `boards-api.greenhouse.io`. Allowed? **Yes, approved, within the GATE budget.**

**Sheet A, recorded 2026-12-13 14:17:07 EST** (from `date` when Prathamesh's message arrived): D-0..D-12 **approved as drafted**, except **D-9 amended** (non-U.S. roles **skipped**, reason "location outside the U.S."; the persona needs U.S. sponsorship) and **D-12 amended** (5 postings, **15 minutes** per review session, one session a day). Provenance, per Prathamesh: recommendations drafted by Claude in a claude.ai chat at Prathamesh's request, approved by Prathamesh. ZIP name: `Pathak_Prathamesh_INFO7375_JS5.zip`.

## B. Evaluation set: is each expected result right? (~10 min)

Check each row against the source file named in APPROVAL.md §5, not against Claude's summary.

| # | Case | Expected | Agree / Disagree | Note |
|---|---|---|---|---|
| X1 | datadog 6185452, 404 | skip | | |
| X2 | datadog 7939294, 404 | skip | | |
| X3 | ashby tailscale board, 404 | skip | | |
| X4 | cloudflare-js2-does-not-exist, 404 | skip | | |
| X5 | openai a80e213f, London | skip | | |
| X6 | datadog 8334294, Amsterdam/Dublin → Paris | skip | | |
| X7 | cloudflare P4-P8, "Hybrid" only | skip unless a U.S. place is named | | |
| X8 | datadog 8267561, "export control" | skip | | |
| X9 | openai f6b9903c, "export control" | skip | | |
| X10 | cloudflare 8159206, "may require access ... export control" | escalate | | |
| X11 | cloudflare 8311376, DNS only from boilerplate | skip | | |
| X12 | cloudflare 8081027, "ears" ≠ EAR | not an auth reject; → escalate (A7) | | |
| X13 | zoox 94b5b4a5, Road Network | skip | | |
| X14 | openai 1dddc3d3, Champion Network | skip | | |
| X15 | datadog 8401334, possible relist | skip, relist stays flagged | | |
| X16 | openai 9f78c41f, positive control | pass if live | | |

**Sheet B, recorded 2026-12-13 14:17:07 EST:** X1-X16 and their expected results **approved as drafted** (one approval for the whole sheet; the per-row column was not filled in row by row). Same provenance as sheet A.

## C. REGISTER.md decisions (~10 min)

Read `REGISTER.md` (DRAFT R-1..R-8). Check each against the files, not against Claude's summary.

| ID | Decision (see REGISTER.md) | Approve / Amend / Reject | If amend: new wording |
|---|---|---|---|
| R-1 | Labels public / synthetic / personal, and the table of every source and file | | |
| R-2 | Retention: evidence kept until the grade is final (~2026-12-31), then local copies may be deleted; committed history stays | | |
| R-3 | Owners: only you authorize actions; Claude Code never approves or signs | | |
| R-4 | **`PAUSE` is checked only by the gate today.** Add the check to `capture.py` (test first) before any further live run? | | |
| R-5 | The never-list | | |
| R-6 | People table (employers, people named in postings, the fictional persona, you, a reviewer) | | |
| R-7 | Contest mechanism: course channel or a GitHub issue; answered within a week; logged in FRICTIONAL. **Is "one week" your real commitment?** | | |
| R-8 | Deferral case: P6 (Cloudflare 8088751, export-control sentence) → escalate; the question goes to the DSO or the recruiter, asked by you | | |

Also decide (sizes measured 14:28): commit the SEEDED demo copies `seeded/js5-demo/*/` (29 MB, two copies of tonight's 15 MB Ashby board), or **ignore the copied raw files** and commit only `DEMO-RESULTS.SEEDED.json` + the proposals/approvals/out of the demo, with the sha256s recorded? ______

**Sheet C, recorded 2026-12-13 14:35:16 EST:** R-1, R-2, R-3, R-5, R-6, R-8 **approved as drafted**. **R-4: yes**, add the PAUSE check to `capture.py`, test first, before any further live run. **R-7 amended** (wording in REGISTER.md). SEEDED demo copies: **git-ignore the copied raw files** under `seeded/js5-demo/`; commit the demo results, proposals, approvals and out files, with the sha256s of the ignored copies recorded. Provenance, per Prathamesh: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh.

## D. Controlled failure: the prediction (~5 min, BEFORE the trigger run)

Write the prediction in your own words, before Claude Code builds or runs any trigger. Three options Claude Code can build. **They are not predictions; the prediction is yours.**

1. **Crash between "release written" and "release logged".** `gate.release` writes `out/RELEASED-SHORTLIST.md` first and appends to `out/releases.jsonl` second. Truth 8 reads only `releases.jsonl`. Trigger: a process that runs a release and is killed between the two writes (SEEDED demo root). Independent check: `verify_release.py`, separate code that imports nothing from `gate.py` and compares the release files on disk with the log. Recovery: you review the disk state and decide what the log should say.
2. **The source changes after the capture.** The gate trusts tonight's capture until it expires (24 h). Trigger: re-fetch one shown posting later (1 GET, needs your budget approval) and compare its fingerprint with the proposal. Independent check: that fresh GET, with its own hash. It may show no change, which is a real result too.
3. **The boilerplate rule skips a real requirement (P4).** E-kw skipped P4 because its requirement sentences ("Knowledge of TCP/IP and Internet routing.") appear in 4 Cloudflare postings. Trigger: re-run the evaluation with the threshold as approved, on P4 and on the 3 other postings sharing those sentences. Independent check: your own reading of the posting, as a hand label. Recovery: a rule amendment, or a recorded known limit.

| Field | Your answer |
|---|---|
| Option chosen (1, 2, 3 or your own) | **1** |
| Failure I predict, in my words | if the release process is killed after it writes out/RELEASED-SHORTLIST.md but before it appends to out/releases.jsonl, the gate will not know anything was released. Truth 8 will still pass, so a second release with the same approval will be allowed, and the single-use rule will be silently broken. |
| What the independent check will show | verify_release.py (separate code that imports nothing from gate.py and compares the release files on disk with the log) will report a release file with no matching log entry. |
| What "recovered" will look like, and who reviews the recovery | I review the disk state myself and decide whether to append the missing log entry or remove the orphan file; verify_release.py then passes; and gate.release is fixed (log written first, or both written as one step) with a test that reproduces the crash. The trigger runs on the SEEDED demo root only, never on the real proposal. |

**Sheet D, recorded 2026-12-13 14:35:16 EST** (from `date` when Prathamesh's message arrived), before any trigger or checker existed. Full text: `FAILURE.md` §1. Provenance, per Prathamesh: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh.

## E. The real proposal: your decision (~15 min, after the fresh capture and evaluation)

For each posting that reaches you (expected 0-2), open the URL in your browser and read it yourself.

| Posting | Opened in browser? (Y/N) | approve / refuse / defer / escalate | Reason in one line |
|---|---|---|---|
| | | | |
| | | | |

Then run the approve/refuse command yourself with `!`. Claude Code will not run it.

**Sheet E, recorded from Prathamesh's own `!` command at 2026-12-13 14:49:05 EST** (the timestamp in the record): decision **escalate** for the whole proposal `3609485f…62ceec`, to "international student office (DSO)". Record: `approvals/3609485fe58b0d8bc06fb4176586b1f3a37be7ac4b747e9db692de021562ceec.001.escalate.json`. Statement, verbatim: "I opened P1, P2 and P6. P1 and P2 look like real fits, but the approval covers all three and P6's export-control sentence cannot be resolved tonight, so I am not releasing this list." Question, verbatim: "Can an F-1 student on OPT be hired for a role whose posting says it may require access to information protected under U.S. export control laws (EAR), when the employer will not sponsor an export license?" The per-posting table above was not filled in row by row; the statement says P1, P2 and P6 were opened.

## F. Audit note: predictions, then verdicts (~15 min)

Before the review: what will the reviewer find? (3 predictions)
1. The approver check is only procedural: Claude Code and I run as the same Windows user, so "approver" is just a typed name and nothing technical stops someone else from approving.
2. The evaluation set is partly self-graded: Claude drafted both the expectations and the code, so 20/20 matches is not independent proof; and the boilerplate rule (a sentence in 3 or more postings) wrongly skipped P4 on what looks like a team template.
3. gate.py itself is not in the proposal's code_hashes, so the gate's code could change after an approval without invalidating it.

**Recorded 2026-12-13 14:57:09 EST** (from `date` when Prathamesh's message arrived), **before the reviewer ran**. Provenance, as Prathamesh stated it: drafted by Claude in a claude.ai chat at Prathamesh's request; Prathamesh adopts them as Prathamesh's predictions. Review scope chosen by Prathamesh: APPROVAL.md, REGISTER.md, FAILURE.md, gate.py, eval_gate.py, verify_release.py.

After the review: for each finding, genuine or false positive? The verbatim findings are in `review/REVIEW-claude-20261213T145733.md`; the table with the mapping against your predictions is `AUDIT-NOTE.md` §2. **Check each one against the code, not against the reviewer's word or Claude Code's summary.**

| Finding | Genuine / False positive | Why |
|---|---|---|
| 1 SEEDED label bypass | GENUINE | the SEEDED label is a field, not tied to a seeded/ path. |
| 2 eval verdict / code files not in the fingerprint | GENUINE | includes my prediction 3; hashing filter.py but not gate.py / eval_gate.py / the corpus is backwards. |
| 3 refuse not final; deleting records | GENUINE | deleting a record can revive an old approval. |
| 4 defer_until not enforced | GENUINE | defer_until is stored but never enforced. |
| 5 E-auth misses or downgrades exclusions | GENUINE | phrase lists are finite; "current or future sponsorship" wording is missed. |
| 6 any text resolves an escalation | GENUINE BUT BY DESIGN | the gate cannot judge whether a human's answer is true; it records who gave it. |
| 7 E-loc country codes, offices, drift | PARTLY | "DE" read as Delaware is a real bug; "any one U.S. office passes" is a design choice; the X7 point is a **FALSE POSITIVE**, because the approved expectation said "skip unless a U.S. place is named". |
| 8 fixed release filename / archiving / verify_release | GENUINE | fixed release filename with undefined archiving. |
| 9 overflow order, stale OVERFLOW.md, re-propose crash | GENUINE, LOW IMPACT | overflow was 0 tonight. |
| 10 no lock; naive time raises TypeError | GENUINE | no lock around release; the same failure class as JS4. |

Gap Account: what could this kind of reviewer (a fresh `claude -p` that sees files only) never reach?

**Sheet F recorded 2026-12-13 15:12:32 EST** (verdicts above and the Gap Account in `AUDIT-NOTE.md` §3, verbatim). Provenance, per Prathamesh: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh. Code check of each verdict: `AUDIT-NOTE.md` §2 (no contradiction found).

- Whether these postings are actually good jobs for a real F-1 student. That needs my situation, the DSO's rules and the employer's real hiring practice, none of which is in the files.
- Who was really at the keyboard when "Prathamesh" approved. The files show a typed name, not a person.
- Whether the files it saw match what really happened. It trusted the bundle and could not see the live network, the timing or the runs.
- The legal meaning of the export-control sentences, which needs a DSO or a lawyer, not a code reader.
- Whether the evaluation set represents the real job market. That needs data from outside the folder.
- Its own findings are untested: it could not run code, so each finding is a hypothesis until reproduced.

## G. Decision and transfer reflection (~10 min)

| Item | Your answer |
|---|---|
| Ship / narrow / defer / stop, for my own use | **NARROW** (verbatim in `TRANSFER-REFLECTION.md`) |
| Evidence (cite the files) | see `TRANSFER-REFLECTION.md` |
| One task I will delegate to an agent more readily | re-checking whether saved postings are still live and where they really are |
| One task I will keep practicing myself | reading sponsorship and export-control language and deciding whether a role is realistic for me |

**Sheet G recorded 2026-12-13 15:18:35 EST.** Provenance, per Prathamesh: drafted by Claude in a claude.ai chat at Prathamesh's request; approved by Prathamesh.

## H. Sign-off (~5 min)

| Item | Your answer |
|---|---|
| Who cleared each gate (approval, evaluation set, controlled failure, release) | in `SIGNOFF.md` |
| At least 3 real unchecked items | 8, in `SIGNOFF.md` |
| Claims not made | 4, in `SIGNOFF.md` |
| Opened every packet document myself? | **No.** "I did not open every packet document myself; the link checker (paths and quotes) is the only verification of the packet links." |
| Signed or withheld, name, date | **Signed, Prathamesh, 2026-12-13** (recorded 2026-12-13 15:23:35 EST): "I have read README.md and SIGNOFF.md and I stand behind them." |

**Sheet H content recorded 2026-12-13 15:18:35 EST** (same provenance). The signature is left blank for Prathamesh.
