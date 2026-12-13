"""test_packet_checks.py: written BEFORE check_claims.py and check_links.py (brief: claim-to-evidence graph with unsupported
claims marked and one orphan removed; ten-document packet with every link validated). SYNTHETIC temp folders only.

Interfaces fixed here:
  check_claims.check(root, claims) -> list of {"id", "status": supported|unsupported|removed, "results": [...]}
    evidence kinds: contains(file, text) / absent(file) / json(file, path, op, value) / jsonl_any(file, field, value)
                    / emails_subset(glob, allowed)
    a claim with "removed": {...} is reported as removed and not checked as a live claim
  check_links.check(root, files) -> list of problems; check_links.packet_rows(text) -> [(n, name, link, quote)]
    a relative link must resolve to an existing file; "#anchor" must match a heading (GitHub slug);
    each packet row's quote must appear in the linked file.
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_claims  # noqa: E402
import check_links  # noqa: E402


class Tmp(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="js5pk_"))

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def w(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


class TestClaims(Tmp):
    def test_supported_and_unsupported(self):
        # EXPECTED: "Ran 6 tests" present -> supported; absent -> unsupported (the orphan pattern found at 15:01).
        self.w("demo/a.txt", "Ran 6 tests\nOK\n")
        self.w("demo/b.txt", "OK\n")
        r = check_claims.check(self.root, [
            {"id": "C1", "claim": "6 tests OK", "evidence": [{"kind": "contains", "file": "demo/a.txt", "text": "Ran 6 tests"}]},
            {"id": "C2", "claim": "6 tests OK", "evidence": [{"kind": "contains", "file": "demo/b.txt", "text": "Ran 6 tests"}]}])
        self.assertEqual([x["status"] for x in r], ["supported", "unsupported"])

    def test_missing_file_is_unsupported_not_a_crash(self):
        r = check_claims.check(self.root, [{"id": "C", "claim": "x", "evidence": [{"kind": "contains", "file": "nope.txt", "text": "a"}]}])
        self.assertEqual(r[0]["status"], "unsupported")

    def test_json_paths_and_ops(self):
        self.w("p.json", json.dumps({"skip_rate": {"skipped": 5, "evaluated": 8},
                                     "requests": [{"key": "a", "http_status": 200}, {"key": "b", "http_status": 404}]}))
        ev = lambda path, op, val: {"kind": "json", "file": "p.json", "path": path, "op": op, "value": val}
        r = check_claims.check(self.root, [
            {"id": "A", "claim": "", "evidence": [ev(["skip_rate", "skipped"], "eq", 5)]},
            {"id": "B", "claim": "", "evidence": [ev(["requests", "key=b", "http_status"], "eq", 404)]},
            {"id": "C", "claim": "", "evidence": [ev(["skip_rate", "evaluated"], "gte", 9)]},
            {"id": "D", "claim": "", "evidence": [ev(["requests", "key=z", "http_status"], "eq", 404)]}])
        self.assertEqual([x["status"] for x in r], ["supported", "supported", "unsupported", "unsupported"])

    def test_all_evidence_must_hold(self):
        self.w("a.txt", "yes")
        r = check_claims.check(self.root, [{"id": "C", "claim": "", "evidence": [
            {"kind": "contains", "file": "a.txt", "text": "yes"}, {"kind": "absent", "file": "a.txt"}]}])
        self.assertEqual(r[0]["status"], "unsupported")

    def test_jsonl_and_emails(self):
        self.w("log.jsonl", '{"recovered_by": "Prathamesh"}\n')
        self.w("raw/x.json", "contact hr@example.com today")
        r = check_claims.check(self.root, [
            {"id": "A", "claim": "", "evidence": [{"kind": "jsonl_any", "file": "log.jsonl", "field": "recovered_by", "value": "Prathamesh"}]},
            {"id": "B", "claim": "", "evidence": [{"kind": "emails_subset", "glob": "raw/*.json", "allowed": ["hr@example.com"]}]},
            {"id": "C", "claim": "", "evidence": [{"kind": "emails_subset", "glob": "raw/*.json", "allowed": []}]}])
        self.assertEqual([x["status"] for x in r], ["supported", "supported", "unsupported"])

    def test_removed_claim_reported_as_removed(self):
        # EXPECTED: a removed orphan stays in the graph as "removed", with its reason; it is not re-checked as live.
        r = check_claims.check(self.root, [{"id": "C", "claim": "x", "evidence": [{"kind": "contains", "file": "n", "text": "a"}],
                                            "removed": {"when": "t", "why": "orphan"}}])
        self.assertEqual(r[0]["status"], "removed")
        self.assertEqual(r[0]["evidence_status_now"], "unsupported")


class TestLinks(Tmp):
    def test_existing_missing_and_anchor(self):
        # EXPECTED: missing file -> problem; bad anchor -> problem; good link + anchor -> none; http links skipped.
        self.w("A.md", "# Title\n\n## 2. The review\n")
        self.w("P.md", "[ok](A.md) [ok2](A.md#2-the-review) [bad](B.md) [badanchor](A.md#nope) [web](https://example.com)\n")
        probs = check_links.check(self.root, ["P.md"])
        self.assertEqual(len(probs), 2, probs)
        self.assertTrue(any("B.md" in p for p in probs))
        self.assertTrue(any("nope" in p for p in probs))

    def test_packet_row_quote_must_be_in_target(self):
        # EXPECTED: a packet row whose quote is not in the linked file -> problem.
        self.w("A.md", "the gate guards one action\n")
        self.w("PACKET.md", "| # | Document | Link | Says |\n|---|---|---|---|\n"
                            "| 1 | brief | [A](A.md) | «the gate guards one action» |\n"
                            "| 2 | plan | [A](A.md) | «not in the file» |\n")
        rows = check_links.packet_rows((self.root / "PACKET.md").read_text(encoding="utf-8"))
        self.assertEqual([r[0] for r in rows], ["1", "2"])
        probs = check_links.check(self.root, ["PACKET.md"])
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("not in the file", probs[0])

    def test_link_to_parent_folder(self):
        # EXPECTED: ../ links resolve relative to the linking file.
        self.w("sub/X.md", "x")
        self.w("sub/inner/P.md", "[up](../X.md)")
        self.assertEqual(check_links.check(self.root, ["sub/inner/P.md"]), [])


if __name__ == "__main__":
    unittest.main()
