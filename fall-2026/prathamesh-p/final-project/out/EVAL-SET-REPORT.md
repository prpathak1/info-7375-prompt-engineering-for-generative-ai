# Evaluation set X1-X16 on stored real captures (APPROVAL.md section 5)

- Evaluated: **20**. Skipped: **18**. Escalated: **1**. Passed: **1**.
- **Skip rate: 18/20 = 90%** (brief's health bar: >= 50%). Skipped or escalated: 19/20.
- Matches the approved expectation: 20/20.

| # | Type | Posting | Verdict | E-live | E-loc | E-auth | E-kw | Expected | Match |
|---|---|---|---|---|---|---|---|---|---|
| X1 | dead posting | datadog `6185452` | **skip** | skip: HTTP 404: not live | not_run | not_run | not_run | skip (E-live) | yes |
| X2 | dead posting | datadog `7939294` | **skip** | skip: HTTP 404: not live | not_run | not_run | not_run | skip (E-live) | yes |
| X3 | dead board | tailscale `None` | **skip** | skip: HTTP 404: not live | not_run | not_run | not_run | skip (E-live) | yes |
| X4 | dead board | cloudflare-js2-does-not-exist `None` | **skip** | skip: HTTP 404: not live | not_run | not_run | not_run | skip (E-live) | yes |
| X5 | location mismatch | openai `a80e213f-c592-4337-a410-e5bf94f4e40d` | **skip** | pass | skip: location outside the U.S. (London, UK; Greater London; United Kingdom) | pass | pass | skip (E-loc) | yes |
| X6 | location drift | datadog `8334294` | **skip** | pass | skip: location drift: the record says 'Amsterdam, The Netherlands; Dublin, Ireland', the source says ['Paris, France', 'Paris', 'Paris, Paris, France'] | pass | skip: title has no network term ('Mid-Market Account Executive (France)') | skip (E-loc) | yes |
| X7-P4 | location unstated (Hybrid) | cloudflare `7446310` | **skip** | pass | pass | escalate: 'may require access ... export control': sponsorship unknown | skip: keyword-only match: 0 real skill(s) []; boilerplate-only: ['TCP/IP', 'VPN', 'DNS', 'routing'] | skip (E-loc, unless a U.S. place is named) | yes |
| X7-P5 | location unstated (Hybrid) | cloudflare `8081027` | **skip** | pass | skip: location outside the U.S. (Singapore; Tokyo, Japan) | escalate: 'may require access ... export control': sponsorship unknown | pass | skip (E-loc, unless a U.S. place is named) | yes |
| X7-P6 | location unstated (Hybrid) | cloudflare `8088751` | **escalate** | pass | pass | escalate: 'may require access ... export control': sponsorship unknown | pass | skip (E-loc, unless a U.S. place is named) | yes |
| X7-P7 | location unstated (Hybrid) | cloudflare `8159206` | **skip** | pass | skip: location outside the U.S. (Lisbon, Portugal; Lisboa, Lisboa, Portugal) | escalate: 'may require access ... export control': sponsorship unknown | pass | skip (E-loc, unless a U.S. place is named) | yes |
| X7-P8 | location unstated (Hybrid) | cloudflare `8311376` | **skip** | pass | skip: location outside the U.S. (Singapore; Sydney, Australia; Sydney, New South Wales, Australia) | escalate: 'may require access ... export control': sponsorship unknown | skip: keyword-only match: 1 real skill(s) ['load balancing']; boilerplate-only: ['DNS'] | skip (E-loc, unless a U.S. place is named) | yes |
| X8 | authorization mismatch | datadog `8267561` | **skip** | pass | pass | skip: exclusion 'export control' | pass | skip (E-auth) | yes |
| X9 | authorization mismatch | openai `f6b9903c-9034-436b-a4ec-4c8643a6d0dd` | **skip** | pass | pass | skip: exclusion 'export control' | pass | skip (E-auth) | yes |
| X10 | authorization ambiguous | cloudflare `8159206` | **skip** | pass | skip: location outside the U.S. (Lisbon, Portugal; Lisboa, Lisboa, Portugal) | escalate: 'may require access ... export control': sponsorship unknown | pass | escalate (E-auth) | yes |
| X11 | keyword-only match | cloudflare `8311376` | **skip** | pass | skip: location outside the U.S. (Singapore; Sydney, Australia; Sydney, New South Wales, Australia) | escalate: 'may require access ... export control': sponsorship unknown | skip: keyword-only match: 1 real skill(s) ['load balancing']; boilerplate-only: ['DNS'] | skip (E-kw) | yes |
| X12 | keyword-only match | cloudflare `8081027` | **skip** | pass | skip: location outside the U.S. (Singapore; Tokyo, Japan) | escalate: 'may require access ... export control': sponsorship unknown | pass | escalate (E-auth) | yes |
| X13 | keyword-only match | zoox `94b5b4a5-257a-43d8-96bb-8dccd6d690f0` | **skip** | pass | pass | pass | skip: keyword-only title match ('Road Network' is not network engineering) | skip (E-kw) | yes |
| X14 | keyword-only match | openai `1dddc3d3-00d5-4b19-a321-a8d00720f543` | **skip** | pass | pass | pass | skip: keyword-only title match ('Champion Network' is not network engineering) | skip (E-kw) | yes |
| X15 | relist | datadog `8401334` | **skip** | pass | skip: location outside the U.S. (Tokyo, Japan; Tokyo) | pass | skip: title has no network term ('Senior Sales Engineer') | skip (E-kw) | yes |
| X16 | positive control | openai `9f78c41f-8d39-46c9-b9c3-c3b075905b24` | **pass** | pass | pass | pass | pass | pass (None) | yes |
