# ACTION-SURFACE MAP: every way this agent can read, write or send (packet 3 of 10)

> Written by Claude Code, 2026-12-13 ~15:04 EST, from the code and tonight's runs. Each row names the evidence that the surface was used as described. Packet index: [PACKET.md](PACKET.md).
> The JS1 comparison of chat vs file vs agent, with Prathamesh's "least autonomy that is enough" choice, is in [JS1 ACTION-SURFACES](../js1-contract-and-watch/ACTION-SURFACES.md#least-autonomy-that-is-enough). This map is the JS5 agent's own surfaces.

| Surface | Can read | Can write | Can send | Authority needed | Guards (in code unless stated) | Used tonight? |
|---|---|---|---|---|---|---|
| `capture.py run` | the two board APIs | `raw/<day>/` (write-once) | 6 GETs to `api.ashbyhq.com`, `boards-api.greenhouse.io` | Prathamesh's approval of the 6 GETs (14:17:07) | allow-list re-checked on redirects; budget 6, no retry; `PAUSE` stops it (R-4); write-once | yes, 14:27:16 ([demo/04](demo/04-capture-live.txt)) |
| `gate.py propose` | `raw/`, persona, stored corpus | `proposals/`, `out/OVERFLOW*.md` | nothing | none | scope P1-P8 checked before any text is read | yes, 14:27:23 ([demo/05](demo/05-propose-real.txt)) |
| `gate.py approve / refuse / defer / escalate` | the proposal | `approvals/` (append-only) | nothing | **Prathamesh only**: procedural, since both run as the same Windows user | full 64-hex fingerprint; approver name per label | yes: **escalate**, run by Prathamesh, 14:49:05 |
| `gate.py release` | proposal, records, raw | `out/releases.jsonl`, then `out/RELEASED-SHORTLIST.md` | nothing | an approval that passes all 9 truths | the 9 truths; log first (fixed 14:43:56) | **not on the real proposal** (escalated); SEEDED roots only |
| `verify_release.py` / `recover_release.py` | `out/` | recover appends one log line | nothing | recover: `--approver Prathamesh` | recover acts only on exactly one orphan; never deletes | yes: the recovery, run by Prathamesh, 14:51:50 |
| Fresh `claude -p` reviewer | the 6 files on stdin | nothing (tools off) | **the 6 files' text to Anthropic** as model input | Prathamesh asked for the review | `--tools ""`, no session persistence, no MCP | yes, 14:57:41 ([AUDIT-NOTE.md](AUDIT-NOTE.md)) |
| Claude Code (this session) | this folder and the JS1-JS4 folders | this folder | the GETs above; this conversation | Prathamesh's instructions, per step | never runs `approve` on a REAL proposal; never commits or pushes without authorization | yes |
| Apply / email / message / log in | — | — | **none exist** | — | static test inherited from JS2 (no POST, no auth headers, no smtplib) | no |
