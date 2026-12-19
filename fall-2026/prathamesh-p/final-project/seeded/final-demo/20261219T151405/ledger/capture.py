"""capture.py: tonight's fresh capture of the proposal's postings (APPROVAL.md D-2, APPROVED 2026-12-13 14:17:07 EST).
Standard library only.

Exactly 6 GET requests (the inherited GATE request budget): 1 Ashby board (Ashby has no single-posting endpoint) + the
5 Greenhouse single-posting endpoints of P4-P8. No retry: the budget leaves no room, so a failed request leaves that
posting unverified and the gate skips it (E-live). Allow-list: api.ashbyhq.com and boards-api.greenhouse.io, https:443,
checked before sending and again on every redirect (inherited loop.urllib_transport). Raw bytes are written once and
never overwritten.

  python -I capture.py run          LIVE: 6 GETs; writes raw/<day>/*.json, *.fetch.txt and raw/<day>/capture.<run>.json
"""
import hashlib
import json
import os
import secrets
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gate  # noqa: E402

HOSTS = {"api.ashbyhq.com", "boards-api.greenhouse.io"}
MAX_REQUESTS = 6
TIMEOUT = 30
PLAN = [("ashby-openai", "https://api.ashbyhq.com/posting-api/job-board/openai")] + [
    (f"greenhouse-cloudflare-{gate.SCOPE[p][1]}", f"https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs/{gate.SCOPE[p][1]}")
    for p in ("P4", "P5", "P6", "P7", "P8")]


class HostRefused(Exception):
    pass


class Paused(Exception):
    """A PAUSE file is present: Prathamesh has paused the agent (REGISTER R-4, approved 2026-12-13 14:35:16 EST)."""


def check(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or (u.hostname or "").lower() not in HOSTS or u.port not in (None, 443) or "@" in u.netloc:
        raise HostRefused(f"refused before sending: {url} (allowed: {sorted(HOSTS)}, https:443)")


def fetch_one(url, transport):
    check(url)
    try:
        r = transport(url, TIMEOUT)
        return r.status, r.body, None
    except (TimeoutError, OSError) as e:
        return None, b"", f"{type(e).__name__}: {e}"


def _write_once(root, rel, data):
    path = Path(root) / rel
    if Path(os.path.realpath(root)) == Path(os.path.realpath(HERE)):
        import policy  # inherited GATE write policy: raw/ only, never overwrite evidence
        policy.check_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "xb") as fh:  # FileExistsError if it exists
        fh.write(data)
    return path


def run(root, transport, now, run_id, clock=None):
    if (Path(root) / "PAUSE").exists():
        raise Paused(f"PAUSE file present in {Path(root).name}/: no request sent (REGISTER R-4)")
    day = now.strftime("%Y-%m-%d")
    reqs = []
    sent = 0
    for key, url in PLAN:
        if sent >= MAX_REQUESTS:
            reqs.append({"key": key, "url": url, "http_status": None, "raw_file": None, "sha256": None,
                         "fetched_at": None, "note": "not attempted: budget"})
            continue
        sent += 1
        t = clock() if clock else now  # live runs pass a real clock, tests a fixed time
        status, body, err = fetch_one(url, transport)
        rel = f"raw/{day}/{key}.{run_id}.json"
        digest = hashlib.sha256(body).hexdigest()
        _write_once(root, rel, body)
        meta = (f"file={Path(rel).name}\nurl={url}\nhttp_status={status}\nbytes={len(body)}\nsha256={digest}\n"
                f"fetched_local={t.isoformat()}\nrun_id={run_id}\nerror={err}\n")
        _write_once(root, f"raw/{day}/{key}.{run_id}.fetch.txt", meta.encode("utf-8"))
        reqs.append({"key": key, "url": url, "http_status": status, "raw_file": rel, "sha256": digest,
                     "fetched_at": t.isoformat(), "error": err})
    man = {"run_id": run_id, "label": "REAL", "captured_at": now.isoformat(), "requests_sent": sent,
           "budget": MAX_REQUESTS, "requests": reqs}
    _write_once(root, f"raw/{day}/capture.{run_id}.json", json.dumps(man, indent=1).encode("utf-8"))
    return man


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if argv[:1] != ["run"]:
        print(__doc__)
        return 2
    import loop  # inherited fetch: allow-list re-checked on every redirect
    now = datetime.now().astimezone()
    run_id = now.strftime("%Y%m%dT%H%M%S") + "-" + secrets.token_hex(3)

    def transport(url, timeout):
        return loop.urllib_transport(url, timeout)

    try:
        man = run(HERE, transport, now, run_id, clock=lambda: datetime.now().astimezone())
    except Paused as e:
        print(f"[capture] REFUSED: {e}")
        return 1
    print(f"[capture] LIVE run {run_id} at {now.isoformat()} requests={man['requests_sent']}/{MAX_REQUESTS}")
    for r in man["requests"]:
        print(f"  {r['key']:32} http={r['http_status']} bytes_sha256={(r['sha256'] or '')[:16]} {r.get('error') or ''}")
    print(f"[capture] manifest raw/{now.strftime('%Y-%m-%d')}/capture.{run_id}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
