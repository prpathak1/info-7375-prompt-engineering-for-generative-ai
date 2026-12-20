# vendor/: read-only copies of earlier work, so this folder runs on its own (ZIP without the rest of the repo)

| File | Source | Commit | sha256 | Used by |
|---|---|---|---|---|
| `js5-gate-register-run/eval_gate.py` | `fall-2026/prathamesh-p/js5-gate-register-run/eval_gate.py` (JS5) | `70d74ca` | `75a5360353884466f833e9c3920a68e3ee91de916a159f45ce869ce8ac35612e` | `dev_eval.py` (the "before" evaluator), `review/verify_findings.py`, `tests/test_review_fixes.py` |

Copied unchanged on 2026-12-19 after Prathamesh's clean-clone finding 6. `tests/test_folder_alone.py` checks the sha256, and checks the copy is byte-identical to the JS5 original whenever that folder is present. Never edit these files; re-copy them from the source commit instead.
