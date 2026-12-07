"""evidence.py: the claim checks C1-C6 (PLAN §6, D-7 + amendments A3, A5, A6, A8). Standard library only.

Deliberately imports NONE of the claim generator's modules (filter, shortlist, jobwatch, loop, mcp_server, postings,
adapters). It has its own allow-list, its own fetch, and its own ID extractor.

Every check returns a row: {"check", "claim", "verdict": supported|contradicted|insufficient, "reason", "evidence",
"source", "input_sha256": [...]}.
Network errors follow GATE section 4: one retry for timeouts, 429 and 5xx (after 2 s; Retry-After is not read here),
none for 404/410 (gone) or 401/403 (escalate). A retry counts against the budget.
"""
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime
from urllib.parse import urlsplit

ALLOWED_HOSTS = {"boards-api.greenhouse.io"}
RETRY_STATUS = {429, 500, 502, 503, 504}


class HostRefused(Exception):
    pass


def check_url(url):
    u = urlsplit(url)
    if u.scheme != "https" or (u.hostname or "").lower() not in ALLOWED_HOSTS or u.port not in (None, 443) \
            or u.username or u.password:
        raise HostRefused(f"refused: {url} (allow-list {sorted(ALLOWED_HOSTS)}, https:443 only)")
    return url


class Budget:
    def __init__(self, n):
        self.left = n
        self.used = 0

    def take(self):
        if self.left <= 0:
            return False
        self.left -= 1
        self.used += 1
        return True


class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)  # re-check the allow-list on every redirect
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_Redirects)


def default_transport(url, timeout=30):
    check_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": "info7375-js4-checker/1.0", "Accept": "application/json"})
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


def _now():
    return datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M:%S%z")


def _row(check, claim, verdict, evidence, reason="", source=None, shas=()):
    return {"check": check, "claim": claim, "verdict": verdict, "reason": reason, "evidence": evidence,
            "source": source or {}, "input_sha256": sorted(shas)}


# ---------------------------------------------------------------- C1 live
def check_live(board, job_id, transport=None, budget=None, sleep=time.sleep):
    url = check_url(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}")
    transport = transport or default_transport
    claim = f"greenhouse-{board}:{job_id} is live"
    attempts = []
    for attempt in (1, 2):
        if budget is not None and not budget.take():
            return _row("C1", claim, "insufficient", f"posting GET budget exhausted after {len(attempts)} attempt(s)",
                        "budget", {"url": url, "attempts": attempts})
        try:
            status, body = transport(url)
        except (TimeoutError, OSError) as e:
            status, body = None, b""
            attempts.append({"t": _now(), "error": type(e).__name__})
        else:
            attempts.append({"t": _now(), "http_status": status})
        src = {"url": url, "attempts": attempts, "fetched_at": attempts[-1]["t"]}
        if status == 200:
            sha = hashlib.sha256(body).hexdigest()
            src["sha256"] = sha
            return _row("C1", claim, "supported", f"GET {url} -> 200 at {src['fetched_at']}", "", src, [sha])
        if status in (404, 410):
            # The input recorded is the HTTP status plus the sha256 of the body as received. default_transport does not
            # read an HTTPError body, so for live 404s this is the sha256 of the empty byte string (Prathamesh, 2026-12-06).
            sha = hashlib.sha256(body or b"").hexdigest()
            src.update(sha256=sha, http_status=status, body_note="sha256 of the body as received; empty for HTTPError")
            return _row("C1", claim, "contradicted", f"GET {url} -> {status} at {src['fetched_at']}: posting is gone",
                        "gone", src, [sha, f"http_status={status}"])
        if status in (401, 403):
            return _row("C1", claim, "insufficient", f"GET {url} -> {status}; escalated to Prathamesh, never logs in",
                        "escalated", src)
        if status is None or status in RETRY_STATUS:
            if attempt == 1:
                sleep(2)
                continue
            return _row("C1", claim, "insufficient", f"GET {url} failed twice ({attempts})", "fetch_failed", src)
        return _row("C1", claim, "insufficient", f"GET {url} -> unexpected {status}; escalated", "escalated", src)


def listing_state(listed_today, c1_verdict):
    if listed_today:
        return "listed"
    return {"supported": "unlisted_reachable", "contradicted": "gone"}.get(c1_verdict, "unverified")


def recheck_allowed(prev_row, input_sha256s):
    """A6: a re-check is allowed only if at least one input sha256 differs from the earlier row's."""
    return set(input_sha256s) != set(prev_row.get("input_sha256", []))


# ---------------------------------------------------------------- C2 new (own extractor)
def extract_ids(raw_bytes):
    """Distinct top-level posting IDs from a Greenhouse board capture, and the IDs listed more than once."""
    jobs = json.loads(raw_bytes.decode("utf-8")).get("jobs", [])
    counts = Counter(str(j.get("id")) for j in jobs if isinstance(j, dict) and j.get("id") is not None)
    return set(counts), {k: v for k, v in counts.items() if v > 1}


def possible_relists(day1, day2):
    """Day-2 IDs not seen on day 1 whose (title, location) matches a day-1 posting under a different ID."""
    norm = lambda s: re.sub(r"\s+", " ", (s or "").strip().lower())  # noqa: E731
    d1_ids = {str(p["id"]) for p in day1}
    seen = {(norm(p.get("title")), norm(p.get("location"))): str(p["id"]) for p in day1}
    out = {}
    for p in day2:
        pid = str(p["id"])
        k = (norm(p.get("title")), norm(p.get("location")))
        if pid not in d1_ids and k in seen and seen[k] != pid:
            out[pid] = seen[k]
    return out


def check_new(key, day1_ids, day2_ids, shas=()):
    pid = key.rsplit(":", 1)[-1]
    claim = f"{key} is new"
    if pid in day1_ids:
        return _row("C2", claim, "contradicted", f"id {pid} is already in the day-1 capture", "seen_day1", shas=shas)
    if pid not in day2_ids:
        return _row("C2", claim, "insufficient", f"id {pid} is not in the day-2 capture either", "absent", shas=shas)
    return _row("C2", claim, "supported", f"id {pid} is in day 2 and not in day 1", shas=shas)


# ---------------------------------------------------------------- C6 summary counts vs trace
def check_counts(summary, trace_records, shas=()):
    traced = {r["board"]: r.get("posting_count") for r in trace_records if r.get("kind") == "board_outcome"}
    parts, verdict = [], "supported"
    for board, claimed in summary.items():
        if traced.get(board) is None:
            parts.append(f"{board}: summary {claimed}, no posting_count in trace")
            verdict = "insufficient" if verdict == "supported" else verdict
        elif traced[board] != claimed:
            parts.append(f"{board}: trace {traced[board]} but summary {claimed}")
            verdict = "contradicted"
        else:
            parts.append(f"{board}: trace {traced[board]} = summary {claimed}")
    return _row("C6", f"summary counts {summary}", verdict, "; ".join(parts), shas=shas)


# ---------------------------------------------------------------- C3 location, C4 sponsorship, C5 pay
def _location_fields(posting):
    vals = []
    loc = posting.get("location")
    vals.append(loc.get("name") if isinstance(loc, dict) else loc)
    for o in posting.get("offices") or []:
        vals += [o.get("location"), o.get("name")]
    return [v for v in vals if isinstance(v, str) and v]


def check_location(claimed, posting, shas=()):
    for v in _location_fields(posting):
        if claimed.casefold() in v.casefold():
            return _row("C3", f"location: {claimed}", "supported", f"quote: {v!r}", shas=shas)
    return _row("C3", f"location: {claimed}", "insufficient",
                f"no location field contains {claimed!r}; fields: {_location_fields(posting)}", "not_in_source", shas=shas)


_NEG_SPONSOR = re.compile(r"(sponsor\w*[^.]{0,60}\b(not|unable|no|cannot|won't)\b)|"
                          r"(\b(not|unable to|cannot|will not|won't|do not|does not|no)\b[^.]{0,40}\bsponsor)", re.I)
_POS_SPONSOR = re.compile(r"\b(will sponsor|sponsorship (is )?available|visa sponsorship|sponsor (a |your )?visa)", re.I)


def check_sponsorship(claimed, body, shas=()):
    """The claim is taken as a positive one ("sponsors visas"). Silence -> insufficient, never inferred."""
    m = _NEG_SPONSOR.search(body)
    if m:
        return _row("C4", f"sponsorship: {claimed}", "contradicted", f"quote: {m.group(0)!r}", shas=shas)
    m = _POS_SPONSOR.search(body)
    if m:
        return _row("C4", f"sponsorship: {claimed}", "supported", f"quote: {m.group(0)!r}", shas=shas)
    return _row("C4", f"sponsorship: {claimed}", "insufficient", "the posting says nothing about sponsorship",
                "silent", shas=shas)


_MONEY = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")


def _amounts(s):
    return {int(m.group(1).replace(",", "")) for m in _MONEY.finditer(s)}


def check_pay(claimed, body, shas=()):
    have, want = _amounts(body), _amounts(claimed)
    if not have:
        return _row("C5", f"pay: {claimed}", "insufficient", "no currency amount in the posting", "silent", shas=shas)
    if want and want <= have:
        return _row("C5", f"pay: {claimed}", "supported", f"amounts in source: {sorted(have)}", shas=shas)
    return _row("C5", f"pay: {claimed}", "contradicted", f"claimed {sorted(want)}, source has {sorted(have)}", shas=shas)
