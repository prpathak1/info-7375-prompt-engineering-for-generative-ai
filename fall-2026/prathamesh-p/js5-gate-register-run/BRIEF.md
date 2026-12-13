# BRIEF: what this agent is for, and what it may do (packet 1 of 10)

> Written by Claude Code, 2026-12-13 ~15:04 EST, from the JS5 brief and the approved APPROVAL.md / REGISTER.md. Prathamesh reviews it when opening the packet (sheet H). Packet index: [PACKET.md](PACKET.md).

## Goal

Watch a small, fixed set of public job boards for network-engineering roles that fit a **fictional** persona (Tanvi Kulkarni: an F-1 student, MS in networking, needs U.S. sponsorship). Skip what does not fit. Show Prathamesh **at most 5 postings per session**, each with quoted evidence. Release a shortlist **only** with Prathamesh's approval of that exact set, and never act on it.

## What it may do (tonight, 2026-12-13)

- 6 GET requests to `api.ashbyhq.com` and `boards-api.greenhouse.io` (approved 14:17:07). Nothing else leaves the machine except the review text sent to Claude (`AUDIT-NOTE.md`).
- Evaluate the 8 postings of the JS3 shortlist (APPROVAL D-1) and propose the ones that pass.
- Write files in this folder only: raw captures (write-once), proposals, approval records, release files.

## What it never does

It never applies, emails, messages or logs in, and never sends a draft (REGISTER §3). It approves nothing itself: only Prathamesh decides (APPROVAL D-5).

## Where this comes from

- The original contract (scope, in, out, refuses): [JS1 CONTRACT §0](../js1-contract-and-watch/CONTRACT.md#0-scope-in-one-line), [§2 Out](../js1-contract-and-watch/CONTRACT.md#2-out), [§3 Refuses](../js1-contract-and-watch/CONTRACT.md#3-refuses).
- What changed since then: one board became five (JS2-JS4). FILTER v0.3 decides what a posting is ([JS3 FILTER.md](../js3-filter-tool-score/FILTER.md)). JS5 adds the human gate ([APPROVAL.md](APPROVAL.md)) and the register ([REGISTER.md](REGISTER.md)).
