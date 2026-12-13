"""test_capture.py: written BEFORE capture.py, from APPROVAL.md D-2 (6 requests: 1 Ashby board + 5 Greenhouse
single postings; no retry room; GATE allow-list). A fake transport counts calls; no network is used.

Interface fixed here: capture.run(root, transport, now, run_id) -> manifest dict (also written to
raw/<day>/capture.<run_id>.json); capture.PLAN (list of (key, url)); capture.MAX_REQUESTS == 6.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import capture  # noqa: E402
import gate  # noqa: E402

T0 = datetime(2026, 12, 13, 16, 0, 0, tzinfo=timezone(timedelta(hours=-5)))


class Resp:
    def __init__(self, status, body=b"{}"):
        self.status, self.body, self.headers, self.final_url = status, body, {}, ""


class TestCapture(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="js5cap_"))
        self.calls = []

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def transport(self, status_for=None):
        def t(url, timeout):
            self.calls.append(url)
            st = (status_for or {}).get(url, 200)
            return Resp(st, b"" if st != 200 else json.dumps({"jobs": []} if "ashby" in url else {"id": 1}).encode())
        return t

    def test_plan_is_exactly_the_approved_six_requests(self):
        # EXPECTED: 1 Ashby openai board + the 5 Cloudflare P4-P8 single-posting URLs; budget 6.
        self.assertEqual(capture.MAX_REQUESTS, 6)
        urls = [u for _, u in capture.PLAN]
        self.assertEqual(len(urls), 6)
        self.assertEqual(urls[0], "https://api.ashbyhq.com/posting-api/job-board/openai")
        for p in ("P4", "P5", "P6", "P7", "P8"):
            self.assertIn(f"https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs/{gate.SCOPE[p][1]}", urls)

    def test_six_calls_no_retry_on_503_or_404(self):
        # EXPECTED: a 503 and a 404 are each requested once (no retry room); exactly 6 calls; statuses recorded.
        bad = {capture.PLAN[1][1]: 503, capture.PLAN[2][1]: 404}
        man = capture.run(self.root, self.transport(bad), T0, "r1")
        self.assertEqual(len(self.calls), 6)
        st = {r["url"]: r["http_status"] for r in man["requests"]}
        self.assertEqual(st[capture.PLAN[1][1]], 503)
        self.assertEqual(st[capture.PLAN[2][1]], 404)
        self.assertTrue((self.root / "raw" / "2026-12-13" / "capture.r1.json").exists())

    def test_raw_files_are_write_once(self):
        # EXPECTED: a second run with the same run_id refuses to overwrite raw evidence.
        capture.run(self.root, self.transport(), T0, "r1")
        with self.assertRaises(FileExistsError):
            capture.run(self.root, self.transport(), T0, "r1")

    def test_off_allow_list_url_refused_before_sending(self):
        # EXPECTED: a URL outside the two approved hosts is refused and never sent.
        with self.assertRaises(capture.HostRefused):
            capture.fetch_one("https://example.com/jobs", self.transport())
        self.assertEqual(self.calls, [])

    def test_pause_file_stops_capture_before_any_request(self):
        # EXPECTED (REGISTER R-4, approved 2026-12-13 14:35:16): PAUSE in the root -> capture.Paused, 0 requests sent,
        # nothing written under raw/.
        (self.root / "PAUSE").write_text("paused by Prathamesh", encoding="utf-8")
        with self.assertRaises(capture.Paused):
            capture.run(self.root, self.transport(), T0, "r1")
        self.assertEqual(self.calls, [])
        self.assertFalse((self.root / "raw").exists())

    def test_manifest_keys_pass_gate_scope(self):
        # EXPECTED: every manifest key is accepted by the gate's scope rule.
        man = capture.run(self.root, self.transport(), T0, "r1")
        for r in man["requests"]:
            gate._key_to_posting(r["key"])
        self.assertEqual(man["label"], "REAL")
        self.assertEqual(man["captured_at"], T0.isoformat())


if __name__ == "__main__":
    unittest.main()
