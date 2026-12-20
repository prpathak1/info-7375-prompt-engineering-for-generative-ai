# BRIEF: what the Honest Shortlist agent is for (packet 1 of 10)

> Drafted by Claude Code, 2026-12-19, between 15:21 and 15:26 EST, from the JS5 BRIEF (which Prathamesh reviewed), FINAL-GATE.md (approved 14:51:26) and this session's runs. **Prathamesh reviews it when signing (sheet H); until then it is Claude Code's draft.** Packet index: [PACKET.md](PACKET.md).

## Need

Reading job boards by hand wastes most of a session on postings that are dead, abroad, or closed to someone who needs sponsorship. The agent does the first pass on a small fixed set of public boards. It skips what clearly does not fit, says why with a quoted sentence, and shows Prathamesh **at most 5 postings per session**. Anything it cannot judge, such as an export-control sentence, goes to a person instead of being guessed.

## Owner

**Prathamesh** owns the agent, its decisions and its data. Only Prathamesh approves, refuses, defers or escalates a proposal, allows a live run, changes a budget, commits or submits ([DATA-BOUNDARY.md](DATA-BOUNDARY.md#3-owners)).

## Affected people

- **Prathamesh:** the time saved or lost, and the risk of missing a real fit.
- **The fictional persona** "Tanvi Kulkarni" (F-1, MS networking, needs sponsorship): a test design, not a real person, who cannot consent.
- **Employers** whose public postings are fetched (OpenAI, Cloudflare): 6 GETs per run, public APIs only.
- **A future real user on F-1.** A wrong skip can hide a job. A wrong pass on an export-control posting can waste an application, or worse.

## Success, and how it is measured

- **The loop ends only in a designed state.** Every run ends in one of seven terminal statuses, within its budgets: 6 requests, 120 s, 10 steps. It never releases on its own. Evidence: [ARTIFACT.md](ARTIFACT.md) and [EVIDENCE.md](EVIDENCE.md).
- **The gate binds the exact proposal reviewed.** Any later change to a posting, verdict, code or ledger is refused. Evidence: [GATES.md](GATES.md).
- **The evaluation can say no.** The final held-out set (F01-F30) was drawn before any fix. It is scored once against Prathamesh's own labels, and every miss is reported. Scored once on 2026-12-19 at 15:42:33: 29/30 correct drops, 0 cheap errors, 1 costly error (F04). The evaluator skipped all 30, so this sample cannot show that it finds real fits ([out/HOLDOUT-FINAL-SCORE.md](out/HOLDOUT-FINAL-SCORE.md)) (updated 2026-12-20; FRICTIONAL F34).
- **Not a success measure:** how many postings pass. A run that shows nothing can be the right result.

## Exclusions (out of scope)

The agent does not apply, write cover letters, rank by salary, read career-page HTML, use the real résumé, or give legal or immigration advice.

## Inappropriate uses

- Treating a pass as "this job is open to F-1 students". E-auth only reads what a posting says, and silence is not permission.
- Treating an escalate as "no". It means "a person must answer this".
- Running it against boards outside the allow-list, at a higher request rate, or behind a login.
- Using it to screen other people, or on a real person's résumé without their consent.
- Letting anyone but the owner approve. The approver name is procedural, because the agent and Prathamesh run as the same Windows user ([GATES.md](GATES.md)).

## Where this comes from

- [JS1 CONTRACT](../js1-contract-and-watch/CONTRACT.md) (scope, out, refuses).
- [JS5 BRIEF](../js5-gate-register-run/BRIEF.md).
- [FINAL-GATE.md](FINAL-GATE.md): the contract for this project, approved before the code.
