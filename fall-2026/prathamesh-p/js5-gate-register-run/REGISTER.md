# REGISTER: what this agent holds, who owns it, what it never does

> **Status: APPROVED by Prathamesh, 2026-12-13 14:35:16 EST** (time from `date` when Prathamesh's message arrived; sheet C). R-1, R-2, R-3, R-5, R-6, R-8 approved as drafted. **R-4: yes** (PAUSE check in `capture.py`, test first, before any further live run). **R-7 amended** in Prathamesh's words. **Provenance, as Prathamesh stated it:** drafted by Claude in a claude.ai chat at Prathamesh's request, and approved by Prathamesh. First drafted by Claude Code (Opus 5.5) on 2026-12-13 at about 14:29 EST.
> Plain language on purpose. "Personal" here means data about an identifiable, real person, as the course AI policy and ordinary privacy rules use the word. A fictional person's data is not personal data, but it is also nobody's consent.

## 1. Data: every source and file

**[APPROVED R-1] Labels.** `public` = published by the employer on a public board API, readable by anyone without logging in. `synthetic` = invented for this course. `personal` = about a real, identifiable person.

| Source / file (this folder unless noted) | Label | What it is | Where it is stored | Retention **[APPROVED R-2]** | Deletion |
|---|---|---|---|---|---|
| `raw/2026-10-30/`, `raw/2026-11-10/`, `raw/2026-11-25/`, `raw/2026-12-06/` | public | board/posting API responses from JS1-JS4 (Zoox, Cloudflare, OpenAI, Datadog, Fastly; dead Tailscale/Cloudflare boards) | local disk; GitHub fork once committed | kept as evidence until the course grade is final (about 2026-12-31), then local copies may be deleted | local: delete the file. **Committed copies stay in git history**: removing them needs a history rewrite, which this project does not plan |
| `raw/2026-12-13/` (tonight, 6 GETs at 14:27:16) | public | 1 Ashby board (904 postings) + 5 Cloudflare postings, plus `.fetch.txt` hashes and the capture manifest | same | same | same |
| `memory/`, `notes/`, `state/`, `out/`, `runs/`, `traces/`, `proposals/` | public (derived) | IDs, titles, locations, hashes, verdicts computed from the public captures | same | same | same |
| `fixtures/resume.fictional.json` | synthetic | the fictional persona "Tanvi Kulkarni" (`fictional: true`, `@example.com`) | same | permanent (it is the test persona) | delete the file |
| `fixtures/SEEDED-injection-pair.json`, `seeded/` (incl. `seeded/js5-demo/`) | synthetic | SEEDED fixtures and labelled demo copies of public captures | same | same as raw | same as raw |
| `holdout/`, `tests/hand_labels.json` | synthetic labels on public postings | Prathamesh's relevance labels for the **fictional** persona | same | permanent | delete the file |
| `approvals/` (after sheet E) | **personal** (Prathamesh's own) | Prathamesh's name, decisions and timestamps | same | permanent (it is the audit trail) | Prathamesh may delete; the gate then refuses release (truth 1) |
| `JUDGMENT-SHEET.md`, "My take:" lines in `FRICTIONAL.md`, `SIGNOFF.md` | **personal** (Prathamesh's own) | Prathamesh's judgments and signature | same | permanent | Prathamesh edits or deletes |
| Claude Code session transcript | **personal** | the conversation, including Prathamesh's account details as the client sees them | **outside this folder**, in Claude Code's local project store on Prathamesh's machine; not committed | Claude Code's own retention; not controlled by this project | Prathamesh deletes it locally |
| Claude.ai chats Prathamesh used for drafts (sheets A, B and later) | **personal** | Prathamesh's chats | Anthropic's service, under Prathamesh's account; not in this repo | the account's settings | Prathamesh, in claude.ai |
| Real résumé, contacts, application tracker, real conversations | **personal** | Prathamesh's real job search | **never in this folder.** `.gitignore` blocks `resume.json` and `**/resume.json` | — | — |

**Measured, not assumed (2026-12-13 about 14:29):** a scan of tonight's captures for email addresses found one company role address (`hr@cloudflare.com`, 4 times) and no personal addresses. A scan for "report to / hiring manager / recruiter" found role titles only ("the Head of Solutions Architecture", "an HRBP Lead"), no names. This was a regex scan, not a full read, so it can miss a named person in posting text.

## 2. Owners

**[APPROVED R-3]**
- **Authorizes actions:** Prathamesh, and only Prathamesh. That covers approving a release (APPROVAL D-5), changing a budget (GATE §2), allowing live GETs, committing, pushing and submitting.
- **May pause the agent:** Prathamesh. **How:** create a file named `PAUSE` in this folder. Today **only the gate checks it** (truth 9). `capture.py`, `loop.py` and `js4_run.py` do **not** check it, so a pause stops releases but not fetching. **[APPROVED R-4]** Prathamesh decided: add the `PAUSE` check to `capture.py`, test first, before any further live run.
- **Claude Code** builds, runs approved commands and drafts documents. It never approves, never signs, and never runs `approve` on a real proposal.

## 3. Never

**[APPROVED R-5]** The agent never:
- applies to a job, emails, messages, posts, or logs in. There is no POST/PUT/PATCH/DELETE, no `Authorization` or `Cookie` header, and no `smtplib` (inherited static test, GATE §5);
- fetches from any host off the allow-list (`api.lever.co`, `boards-api.greenhouse.io`, `api.ashbyhq.com`; tonight's `capture.py` narrows that to the last two), and the allow-list is re-checked on every redirect;
- scrapes career pages or any HTML site: only the documented public JSON board APIs;
- stores another person's data on purpose: it keeps posting text because that text is the evidence, but it extracts, indexes and stores no names or contact details of people;
- sends a draft anywhere: it writes files in this folder only;
- uses Prathamesh's real résumé, contacts or tracker.

## 4. People

**[APPROVED R-6]**

| Whose data | What of theirs is here | Consent | How they can contest |
|---|---|---|---|
| Employers (OpenAI, Cloudflare, Datadog, Fastly, Zoox) | their public postings | not asked; the postings are published for anyone to read through public APIs. Respecting their terms means public endpoints only and few requests (6 tonight) | an employer can ask Prathamesh to remove a capture; Prathamesh deletes the local file and records the request in FRICTIONAL (committed history is the known limit, §1) |
| Employees named or described in posting text | role titles found; no names found by the scan | none | same route as above; a named person's text would be redacted in committed files |
| "Tanvi Kulkarni" | the fictional persona | **none: a simulated person cannot consent**, and her "needs" (F-1, sponsorship) are a test design, not anyone's real situation | not applicable |
| Prathamesh | Prathamesh's decisions, name, judgments, and Claude conversations | Prathamesh's own, given by doing the work and approving each sheet | Prathamesh edits or deletes these records |
| A reviewer (classmate, TA, or `claude -p`), later | the review text | a human reviewer is asked first and named only if they agree | the reviewer can ask for their name to be removed |

**Contest mechanism [APPROVED R-7, amended by Prathamesh]:** "Contest route: the course channel or a GitHub issue on my fork. I will answer within one week while the course runs (until the grade is final, about 2026-12-31); after that, no response is promised." Each request and the action taken are recorded in FRICTIONAL.

## 5. Deferral: one case where the right output is "stop and ask a person"

**[APPROVED R-8] P6, Cloudflare `8088751`, "Software Engineer, Cloudflare Network Interconnect" (real, tonight).** It passed E-live (HTTP 200 at 14:27:16), E-loc (Austin, TX is among its offices) and E-kw (BGP, VLAN, routing in its own sentences). But it says: *"This position may require access to information protected under U.S. export control laws, including the U.S. Export Administration Regulations."*

Whether someone on F-1 can be hired into a role that **may** need export-controlled access is a legal and employer question. The filter cannot answer it, and Prathamesh cannot answer it alone. The correct output is **escalate**: the gate refuses to release P6 until Prathamesh records a resolution (truth 6). The question goes to a person: the university's international student office (DSO), or Cloudflare's recruiter, asked by Prathamesh. **The agent contacts nobody.** This is the case the gate showed tonight (`demo/05-propose-real.txt`).

## 6. Change log

| When (from `date`) | Who | Change |
|---|---|---|
| 2026-12-13 ~14:29 EST | Claude Code | DRAFT created |
| 2026-12-13 14:35:16 EST | Prathamesh (recorded by Claude Code) | R-1..R-8 approved; R-4 = add PAUSE to capture.py; R-7 amended (Prathamesh's wording); SEEDED demo raw copies git-ignored with sha256s recorded |
