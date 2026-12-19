# HELD-OUT SCORE: F01-F30, scored once (2026-12-19 15:42:33 Eastern Standard Time)

- Command: `python -I score_holdout_final.py`. Scored evaluator: `eval_gate.py` (after the finding-5 fix, sha256 `6118c838999c…`).
- Labels (Prathamesh, alone): fit 0, unsure 1, not_fit 29.
- **Correct drop 29/30. Cheap errors 0. COSTLY errors 1. Correct reach 0.**
- Pre-fix evaluator (finding 5 not fixed) would have given a different verdict on: none.

| FID | Title | Label (Prathamesh) | Verdict | Pre-fix verdict | Outcome | Deciding check(s) |
|---|---|---|---|---|---|---|
| F01 | Engineering Manager, Infrastructure - Core Experimentation | not_fit: Engineering management role | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Engineering Manager, Infrastructure - Core Experimentation') |
| F02 | Senior Employee Relations Partner | not_fit: 10+ years, HR role, London | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (London, UK; Greater London; United Kingdom)<br>E-kw: E-kw: title has no network term ('Senior Employee Relations Partner') |
| F03 | Integrations Architect - Enterprise Systems | not_fit: 10+ years, enterprise integration architecture | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Integrations Architect - Enterprise Systems') |
| F04 | 2026 Data Center OpenHouse, Eastland, Texas | unsure: Data center infrastructure, specific role and seniority unclear | skip | skip | COSTLY ERROR (fit/unsure dropped) | E-kw: E-kw: title has no network term ('2026 Data Center OpenHouse, Eastland, Texas') |
| F05 | Applied AI Architect, Large Enterprise | not_fit: Applied AI architecture, Paris | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (Paris, France; Île-de-France; France)<br>E-kw: E-kw: title has no network term ('Applied AI Architect, Large Enterprise') |
| F06 | Software Engineer, Workplace Systems | not_fit: Full-stack application development | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Software Engineer, Workplace Systems') |
| F07 | Growth Client Partner, Scaled Ads (MM - DACH Market) | not_fit: Advertising sales, Dublin | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (Dublin, Ireland; Leinster; Ireland)<br>E-kw: E-kw: title has no network term ('Growth Client Partner, Scaled Ads (MM - DACH Market)') |
| F08 | Software Engineer, Space Foundations — Real-Time Systems | not_fit: Product-focused software engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Software Engineer, Space Foundations — Real-Time Systems') |
| F09 | Manufacturing Quality Engineer, Data Center Modular Builds | not_fit: 10+ years, manufacturing quality engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Manufacturing Quality Engineer, Data Center Modular Builds') |
| F10 | Security Incident Response Team Manager | not_fit: Security incident response management | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Security Incident Response Team Manager') |
| F11 | Partner Applied AI Engineer, Google Cloud  | not_fit: Applied AI and customer engagement | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Partner Applied AI Engineer, Google Cloud ') |
| F12 | Strategic Finance, B2B Partnerships & Marketplace | not_fit: 8+ years, strategic finance | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Strategic Finance, B2B Partnerships & Marketplace') |
| F13 | Program Manager, Critical Harm Operations | not_fit: 8+ years, operations program management | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Program Manager, Critical Harm Operations') |
| F14 | Program Manager, Infrastructure Systems Transformation | not_fit: 10+ years, infrastructure program management | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Program Manager, Infrastructure Systems Transformation') |
| F15 | Brand Data Infrastructure Lead | not_fit: 8+ years, marketing data infrastructure | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Brand Data Infrastructure Lead') |
| F16 | Channel Lead, Hardware | not_fit: Retail strategy and channel marketing | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Channel Lead, Hardware') |
| F17 | Electrical Engineer, Power & Charging Systems | not_fit: Electrical and power engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Electrical Engineer, Power & Charging Systems') |
| F18 | Site Selection Lead | not_fit: 6+ years, site selection and development | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Site Selection Lead') |
| F19 ⚑ exposed | Hardware Design Engineer, AI for Chip Design | not_fit: Chip design engineering, export-control eligibility unclear | skip | skip | correct drop | E-auth: E-auth: exclusion 'export control'<br>E-kw: E-kw: title has no network term ('Hardware Design Engineer, AI for Chip Design') |
| F20 | Device Safety & Risk Operations Fraud Specialist - Toronto | not_fit: 8+ years, risk operations, Canada | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (Ontario - Remote; Canada)<br>E-kw: E-kw: title has no network term ('Device Safety & Risk Operations Fraud Specialist - Toronto') |
| F21 | Software Engineer, Identity Platform  | not_fit: 5+ years, identity platform software engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Software Engineer, Identity Platform ') |
| F22 | Product Marketing Manager, Hardware (Japan) | not_fit: Product marketing, Japan | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (Tokyo, Japan; Japan)<br>E-kw: E-kw: title has no network term ('Product Marketing Manager, Hardware (Japan)') |
| F23 | Sr Structured Finance Execution Lead | not_fit: 10–15 years, structured finance | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Sr Structured Finance Execution Lead') |
| F24 | Principal Software Engineer, Model Serving Platform (Performance) | not_fit: Principal-level software engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Principal Software Engineer, Model Serving Platform (Performance)') |
| F25 | Client Partner, Ads Solutions - Retail/E-Commerce | not_fit: Advertising sales | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Client Partner, Ads Solutions - Retail/E-Commerce') |
| F26 | Visual Merchant, Hardware | not_fit: Visual merchandising | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Visual Merchant, Hardware') |
| F27 | Engineering Manager, Robotics Embedded Systems | not_fit: Robotics engineering management | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Engineering Manager, Robotics Embedded Systems') |
| F28 | Forward Deployed Engineer (FDE), Cyber - London | not_fit: 5+ years, London | skip | skip | correct drop | E-loc: E-loc: location outside the U.S. (London, UK; Greater London; United Kingdom)<br>E-kw: E-kw: title has no network term ('Forward Deployed Engineer (FDE), Cyber - London') |
| F29 | Incident Commander, Detection & Response - US | not_fit: Incident response leadership, not entry-level | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Incident Commander, Detection & Response - US') |
| F30 | Geotechnical Engineer, Data Center Development | not_fit: Geotechnical engineering | skip | skip | correct drop | E-kw: E-kw: title has no network term ('Geotechnical Engineer, Data Center Development') |

## Misses

- **F04** 2026 Data Center OpenHouse, Eastland, Texas: label unsure, verdict skip (COSTLY ERROR (fit/unsure dropped)). E-kw: E-kw: title has no network term ('2026 Data Center OpenHouse, Eastland, Texas')

## Exposure

- **F19**: Claude Code saw eval_gate's verdict on F19's export sentence at 14:40 (FRICTIONAL F7c); Prathamesh's label was made blind.

## What this sample can and cannot show

- It can show whether the evaluator lets not_fit postings through (0 of 29 did) and whether it drops a posting Prathamesh marked fit or unsure.
- It cannot give a recall figure: the sample holds 0 fit and 1 unsure posting(s). One board (OpenAI), one capture (2026-12-13), one labeller, 30 postings: no claim about other boards, dates or labellers.
