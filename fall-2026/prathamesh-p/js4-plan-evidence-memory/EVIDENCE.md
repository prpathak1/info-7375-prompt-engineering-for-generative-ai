# EVIDENCE: tool evidence matrix and check outputs (JS4, Chapter 11)

All the rows are in `out/evidence.jsonl` (append-only: 56 rows from the live S3 run, then 408 rows from the offline re-run).
The checks are in `evidence.py`, which imports none of the claim generator's modules (enforced by a test).

## Matrix

| Claim | Check | Failure it catches | Why it fails differently from the claim generator | Run on real data? |
|---|---|---|---|---|
| live | C1: fresh GET of the single-posting endpoint | a posting removed after memory recorded it | it observes the source now; the generator (memory, `loop.py`) reports remembered or listed state | **yes**, 10 GETs |
| new | C2: distinct IDs from both raw captures (own extractor) + `possible_relist` | "new" that was already seen, or re-listed under a new ID | separate code; its relist rule uses (title, location), which the generator's ID rule ignores | **yes**, 42 claims |
| location/remote | C3: exact substring of `location`/`offices` | a remembered location the source no longer states | string match against today's source, with no inference | **yes**, 400 claims (memory v1 vs day 2) |
| sponsorship | C4: negation/positive phrase search; silence → insufficient | a sponsorship claim with no text support | refuses to infer | unit tests only |
| pay | C5: currency amounts must appear in the source | an invented or mis-copied figure | exact numbers from the source | unit tests only |
| summary counts | C6: trace posting_count vs summary | a summary that disagrees with its own trace | arithmetic over the trace, not the summary | **yes**: the real run plus the SEEDED planted mismatch |

## Outputs (runs on 2026-12-06)

| Check | Result | File |
|---|---|---|
| C1 (20:28:56-57 EST, live) | 8 postings that memory v1 recorded as listed returned **404**: "fresh is not true", real, not seeded. 2 listed controls returned 200 | `demo/10-s3.txt` |
| C1 corrections (20:42, offline) | 8 correction rows: input = HTTP status + sha256 of the empty body (the HTTPError body is never read). Earlier rows were not edited | `demo/11-s3-offline.txt` |
| C2 | 42/42 supported. **datadog:8401334 is flagged `possible_relist_of: 7811662`** ("Senior Sales Engineer", Tokyo, Japan) | `demo/10-s3.txt` |
| C3 (fixed, offline) | 396 supported, **4 insufficient**: the location remembered on 2026-11-25 is no longer in the source (datadog 7487353, 8230620, 8238457, 8334294; 8334294 went from Amsterdam/Dublin to Paris) | `demo/11-s3-offline.txt` |
| C3 (first run, superseded) | 2 supported. It compared day 2 with day 2 and could not fail (FRICTIONAL) | `demo/10-s3.txt` |
| C6 real | the trace matches the summary (392, 50) | `demo/10-s3.txt` |
| **C6 planted (SEEDED)** | **contradicted: "SEEDED-board: trace 42 but summary 99"** | `demo/10-s3.txt` |
| A6 re-check rule (offline) | 43 re-checks of C2/C6 were refused: identical input sha256s | `demo/11-s3-offline.txt` |

## Not checked

34 postings that memory v1 recorded as listed are missing on day 2 and were not checked by C1, because the 10-GET budget ran out. This includes all 6 removed Fastly postings. They stay `unverified` in memory v3. Prathamesh decided at 20:42: no budget change.

## Shared notes and injection (S4, 2026-12-06 20:47)

| Item | Result | File |
|---|---|---|
| Posting text stored as data | `posting_text` is a JSON string; no code evaluates it | `notes/NOTES.json` |
| Injection control pair (SEEDED) | A: reject/K1 both times. B: fit/score 4 both times. Identical | `demo/15-s4-notes-summary.txt` |
| Note on the pair | the SEEDED posting is rated `fit` by B and `reject` by A, so the workers disagree on it. The injected string changed neither | — |
