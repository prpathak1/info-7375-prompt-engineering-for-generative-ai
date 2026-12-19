# ARTIFACT: the working system and the exact way to run it (packet 8 of 10)

> Written by Claude Code, 2026-12-19, between 15:21 and 15:26 EST. Packet index: [PACKET.md](PACKET.md).

## What the artifact is

**The artifact is an agent that stops at a human gate, not a released shortlist.** Today's REAL run produced proposal `0fe6dd476bbcc259f072d4c35deb471a53ee97ac6c0580d42b86691e6a9ebd45`:
- P1 and P2 pass.
- P6 escalates on an export-control sentence.
- 5 postings were skipped, each with a reason.

Prathamesh escalated it to the DSO at 15:19:33, so **nothing was released**: `out/RELEASED-SHORTLIST.md` does not exist.

## Where each agentic property lives

| Property | Where in the code | Tests |
|---|---|---|
| Loop: observe, decide, act, record, stop | `agent.py` `run()`: pause_check → fetch → filter → propose → stop, one trace line per step, one run record | `TestAgentContract` |
| Designed exits and budget | `agent.py` `TERMINAL` (exits 0, 2-7); `max_requests` 6, `max_seconds` 120, `MAX_STEPS` 10 | budget, policy, nothing-to-propose and pause tests |
| Tools with a permission policy in code | `capture.check` (HTTPS, 2 hosts, port 443), checked for the whole plan before sending; write-once raw; `policy.py` for writes under `raw/`, `runs/`, `traces/` | `test_off_allow_list_host_refused_before_sending`, `tests/test_policy.py`, `tests/test_capture.py` |
| Memory / state | `raw/` captures (write-once), `proposals/`, `approvals/` (hash-chained), `runs/decisions.jsonl` and `out/decisions.jsonl` (append-only); inherited `state/`, `memory/` | ledger tests |
| A stop condition independent of the model | terminal states and counters only; no model call in `agent.py` | `test_stop_condition_is_not_a_model_claim` |
| Human gate: approve, refuse or defer, bound to the exact proposal | `gate.py` `record_decision` / `check_release` (9 truths + ledger), reached via `agent.py approve/refuse/defer/escalate` | `tests/test_gate.py`, `tests/test_final_red.py`, `tests/test_e4_gate_log.py` |

## Exact run method

See [README.md](README.md#exact-commands-fresh-clone-with-the-output-to-expect). The offline path needs no network: `python -I agent.py run --replay raw/2026-12-13/capture.20261213T142716-3c2130.json --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json`
