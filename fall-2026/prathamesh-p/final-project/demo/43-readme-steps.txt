$ python -I agent.py run --replay raw/2026-12-13/capture.20261213T142716-3c2130.json --corpus cloudflare=raw/2026-11-10/greenhouse-cloudflare.20261110T095231-e3cc74.a1.json
[agent] run 20261219T155217-260900 (replay) -> awaiting_human (exit 0) in 4 steps
proposal 8d343d96ce51a2a954bceb0ad9515ac5bac7248213e573a5ce0d56780ad590c8  label=REAL
  captured_at=2026-12-13T14:27:16.090699-05:00  expires_at=2026-12-14T14:27:16.090699-05:00
  evaluated=8 skipped=5 escalated=1 passed=2 skip_rate=5/8  shown=3/5 overflow=0
  SHOWN P1 pass     openai:9f78c41f-8d39-46c9-b9c3-c3b075905b24 'Network Engineer' [San Francisco; California; United States]
        https://jobs.ashbyhq.com/openai/9f78c41f-8d39-46c9-b9c3-c3b075905b24
  SHOWN P2 pass     openai:9f7371c4-e306-4a45-a400-aa2843fabd85 'Network Infrastructure Engineer, Global Network Infra (WAN)' [San Francisco; California; United States]
        https://jobs.ashbyhq.com/openai/9f7371c4-e306-4a45-a400-aa2843fabd85
  SHOWN P6 escalate cloudflare:8088751 'Software Engineer, Cloudflare Network Interconnect' [Hybrid; Austin, TX; Austin, TX, United States; Lisbon, Portugal; Lisboa, Lisboa, Portugal; London, United Kingdom; London, United Kingdom; Austin, US; Lisbon, Portugal; London, UK]
        https://boards.greenhouse.io/cloudflare/jobs/8088751?gh_jid=8088751
        ESCALATE E-auth: 'may require access ... export control': sponsorship unknown | quote: 'This position may require access to information protected under U.S. export control laws, including the U.S. Export Administration Regulations.'
  SKIP  P3 openai:a80e213f-c592-4337-a410-e5bf94f4e40d http=200 :: E-loc: location outside the U.S. (London, UK; Greater London; United Kingdom)
  SKIP  P4 cloudflare:7446310 http=200 :: E-kw: keyword-only match: 0 real skill(s) []; boilerplate-only: ['TCP/IP', 'VPN', 'DNS', 'routing']
  SKIP  P5 cloudflare:8081027 http=200 :: E-loc: location outside the U.S. (Singapore; Tokyo, Japan)
  SKIP  P7 cloudflare:8159206 http=404 :: E-live: HTTP 404: not live
  SKIP  P8 cloudflare:8311376 http=200 :: E-loc: location outside the U.S. (Singapore; Sydney, Australia; Sydney, New South Wales, Australia) | E-kw: keyword-only match: 1 real skill(s) ['load balancing']; boilerplate-only: ['DNS']
[agent] STOPPED at the human gate. Proposal: proposals/8d343d96ce51a2a954bceb0ad9515ac5bac7248213e573a5ce0d56780ad590c8.json
[agent] Decide with: python -I agent.py approve|refuse|defer|escalate --fingerprint 8d343d96ce51a2a954bceb0ad9515ac5bac7248213e573a5ce0d56780ad590c8 --approver Prathamesh --statement "..."
[agent] trace traces/20261219T155217-260900.jsonl  record runs/20261219T155217-260900-awaiting_human.json
exit=0
$ python -I agent.py status
run 20261219T145730-8398da replay status=awaiting_human proposal=proposals/89d342fb39be42753879024fc60a5c0d5bc2ff55e8a6a310172f07f6c3824836.json
run 20261219T151429-d8c34e live   status=awaiting_human proposal=proposals/0fe6dd476bbcc259f072d4c35deb471a53ee97ac6c0580d42b86691e6a9ebd45.json
run 20261219T155217-260900 replay status=awaiting_human proposal=proposals/8d343d96ce51a2a954bceb0ad9515ac5bac7248213e573a5ce0d56780ad590c8.json
proposal 0fe6dd476bbcc259f072d4c35deb471a53ee97ac6c0580d42b86691e6a9ebd45  records=1 last=escalate
proposal 89d342fb39be42753879024fc60a5c0d5bc2ff55e8a6a310172f07f6c3824836  records=0 last=no decision
proposal 8d343d96ce51a2a954bceb0ad9515ac5bac7248213e573a5ce0d56780ad590c8  records=0 last=no decision
$ python -I score_holdout_final.py
[refused] out/HOLDOUT-FINAL-SCORE.md exists: the held-out set is scored once.
exit=2
$ python -I verify_ledger.py
[verify_ledger] root=final-project records_on_disk=1 anchor_lines=1
  0fe6dd476bbc...  anchored=1 on_disk=1
[verify_ledger] PASS
exit=0
