# ACTION-SURFACE MAP: every way the system can read, write or send (packet 3 of 10)

> Written by Claude Code, 2026-12-19, between 15:21 and 15:26 EST, from the code and this session's runs. Packet index: [PACKET.md](PACKET.md).

| Surface | Reads | Writes | Sends | Authority needed | Guards (in code) | Used 2026-12-19 |
|---|---|---|---|---|---|---|
| `agent.py run` (live) | 2 board APIs | `raw/<day>/` (write-once), `proposals/`, `traces/`, `runs/` | 6 GETs to `api.ashbyhq.com`, `boards-api.greenhouse.io` | Prathamesh authorizes each live run (sheet F, 15:01:14) | Whole plan allow-listed before any send. Budget checked before each request. No retry. `PAUSE` stops it. `MAX_STEPS` 10. Never releases. | yes, 15:14:29 ([demo/24](demo/24-agent-live-REAL.txt)) |
| `agent.py run --replay` | a stored manifest | `proposals/`, `traces/`, `runs/` | nothing | none | same, with no network | yes, 14:57:30 ([demo/10](demo/10-agent-replay.txt)) |
| `agent.py approve / refuse / defer / escalate` | the proposal | `approvals/` (append-only), `runs/decisions.jsonl`, `out/decisions.jsonl` | nothing | **Prathamesh only**. This is procedural: Claude Code and Prathamesh run as the same Windows user. | full 64-hex fingerprint; approver allowed per label; ledger chain checked | yes: **escalate** by Prathamesh, 15:19:33 |
| `agent.py release` | proposal, ledger, raw | `out/releases.jsonl`, then `out/RELEASED-SHORTLIST.md` | nothing | an approval that passes all 9 truths | lock first; truths 1-9; log before file | **no** |
| `agent.py recover-ledger` | the anchor, `approvals/` | `runs/ledger-recoveries.jsonl`, one record | nothing | reviewer = the human | newest lost refusal only; never deletes | yes, by Prathamesh, on SEEDED, 15:11:56 |
| `verify_ledger.py`, `verify_release.py` | `approvals/`, `runs/`, `out/` | nothing | nothing | none | load no gate code (tested) | yes |
| `trigger_ledger_deletion.py` | the stored capture | `seeded/final-demo/<time>/` only | nothing | sheet E2 (15:01:14) | SEEDED label tied to a `seeded/` path (fix 2) | yes, 15:04:40 and 15:14:04 |
| `dev_eval.py`, `eval_gate.py evalset`, `holdout_final.py` | `raw/`, `holdout/`, `eval/` | `out/EVAL-SET-REPORT.md`; `holdout_final` writes once | nothing | none | `holdout_final` refuses to overwrite | yes |
| Fresh `claude -p` reviewer | the files sent on stdin | nothing (tools off) | **those files' text to Anthropic** | Prathamesh, after sheet G | `--tools ""`, no session persistence | yes, 2026-12-19 15:32:22-15:35:09, US$0.68 ([AUDIT-NOTE.md](AUDIT-NOTE.md)) |
| Claude Code (this session) | this folder, and JS1-JS5 read-only | this folder | the GETs above and this conversation | Prathamesh's instructions, step by step | never runs a REAL decision; no commit or push without authorization | yes |
| Apply / email / message / log in | — | — | **none exist** | — | inherited static test: no POST, no auth headers, no smtplib | no |
