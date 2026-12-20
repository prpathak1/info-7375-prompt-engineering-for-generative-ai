# DATA-BOUNDARY: every source and file, labelled (packet 2 of 10)

> Drafted by Claude Code, 2026-12-19, between 15:21 and 15:26 EST.
> - **Rules carried over:** the JS5 register rules R-1 to R-8, which Prathamesh approved 2026-12-13 14:35:16 ([JS5 REGISTER](../js5-gate-register-run/REGISTER.md)).
> - **New in this version:** the five labels the brief asks for, and the files added by the Final Project. Prathamesh reviews these when signing (sheet H).
>
> Packet index: [PACKET.md](PACKET.md).

## 1. Labels

| Label | Meaning |
|---|---|
| **public** | Published by an employer on a public board API, readable without logging in. |
| **synthetic** | Invented for this course (SEEDED, SYNTHETIC, fictional). |
| **internal** | Produced by this project from public or synthetic inputs: verdicts, hashes, proposals, logs. Not sensitive, but not published by anyone else. |
| **personal** | About an identifiable real person. |
| **unknown** | Not yet classified. A file with this label is not committed until it is classified. |

## 2. Files

| Source / file | Label | What it is | Retention | Deletion |
|---|---|---|---|---|
| `raw/2026-10-30/` … `raw/2026-12-13/` | public | JS1-JS5 board and posting captures | Kept until the grade is final (about 2026-12-31). | Delete the local file. **Committed copies stay in git history** (JS5 R-2). |
| `raw/2026-12-19/` (live run, 15:14:29) | public | 6 responses plus the manifest | Same | Same |
| `holdout/HOLDOUT-FINAL.json`, `LABEL-SHEET-FINAL.md` | public (IDs, titles, quoted lines) | The final held-out sample | Kept | Delete the file. Its sha256 is in FRICTIONAL F5. |
| `holdout/LABELS-FINAL.json` (written 2026-12-19 15:40:50) | personal: Prathamesh's own judgments | The labels Prathamesh makes alone | Kept | Prathamesh deletes it |
| `holdout/HOLDOUT.json`, `holdout/LABELS.json`, `eval/EVAL-SET.json` | internal (on public postings) | JS3/JS5 dev labels and cases | Kept | Delete the file |
| `proposals/`, `traces/`, `runs/*-<status>.json`, `out/EVAL-SET-REPORT.md` | internal | The agent's outputs | Kept as evidence | Delete the file |
| `approvals/`, `runs/decisions.jsonl`, `out/decisions.jsonl` | **personal**: Prathamesh's name, decisions, statement and question | The REAL decision ledger and its two logs | Permanent (audit trail) | Prathamesh may delete. The gate then refuses at truth 2, because the ledger is broken. |
| `fixtures/resume.fictional.json`, `fixtures/SEEDED-injection-pair.json` | synthetic | The fictional persona and the injection pair | Permanent | Delete the file |
| `seeded/final-demo/*/` | synthetic | Controlled-failure roots, approver `SEEDED-demo` | Kept. The raw copies are **git-ignored**, with sha256s in `seeded/final-demo/IGNORED-COPIES.sha256`. | Delete the folder |
| `seeded/final-demo/*/ledger/runs/ledger-recoveries.jsonl` | personal: Prathamesh's review statement | The reviewed recovery | Permanent | Prathamesh |
| `FINAL-GATE.md`, `FAILURE.md` section 1, the sheets, FRICTIONAL "Prathamesh" lines | personal: Prathamesh's own | Decisions and predictions | Permanent | Prathamesh edits them |
| Claude Code session transcript, claude.ai chats | personal | The conversations | **Outside this folder; not committed** | Prathamesh, locally or in claude.ai |
| Real résumé, contacts, tracker | personal | Prathamesh's real search | **Never in this folder.** `.gitignore` blocks `resume.json`. | — |
| Nothing at present | unknown | — | — | — |

A privacy check runs on the top-level documents: claim F14 in [CLAIM-GRAPH.md](CLAIM-GRAPH.md) checks that no email address appears in them. It is a regex, not a reading.

## 3. Owners

Prathamesh alone authorizes approvals, live runs, budget changes, commits and submission. Claude Code builds, runs approved commands and drafts. It never approves or signs, and never runs a decision command on a REAL proposal. In this session every REAL decision was typed by Prathamesh with `!` ([GATES.md](GATES.md)).

## 4. Never-list

From FINAL-GATE and JS5 R-5. The agent never:
- applies, emails, messages, posts or logs in;
- fetches outside `api.ashbyhq.com` and `boards-api.greenhouse.io` over HTTPS:443;
- scrapes HTML;
- stores names or contact details of people;
- releases without a REAL approval of the exact fingerprint;
- uses the real résumé;
- labels held-out postings for Prathamesh.

## 5. Other people's data, consent and contest

As in JS5 R-6 and R-7:
- Employers' postings are public and fetched sparingly.
- The fictional persona cannot consent.
- A reviewer is named only with consent.
- **Contest route (Prathamesh's words, JS5 R-7):** "the course channel or a GitHub issue on my fork. I will answer within one week while the course runs (until the grade is final, about 2026-12-31); after that, no response is promised."
