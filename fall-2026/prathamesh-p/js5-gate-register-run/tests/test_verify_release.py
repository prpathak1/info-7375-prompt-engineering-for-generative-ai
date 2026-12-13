"""test_verify_release.py: written BEFORE verify_release.py, from Prathamesh's controlled-failure prediction
(FAILURE.md section 1, recorded 2026-12-13 14:35:16 EST): "verify_release.py (separate code that imports nothing from gate.py
and compares the release files on disk with the log) will report a release file with no matching log entry."

Interface fixed here: verify_release.scan(root) -> {"files", "log", "orphans", "missing", "duplicates", "unreadable", "ok"};
verify_release.main(["--root", path]) -> 0 PASS / 1 FAIL.
All test data is hand-written here (SYNTHETIC); gate.py is never called.
"""
import ast
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import verify_release  # noqa: E402

FP1 = "a" * 64
FP2 = "b" * 64


class TestVerifyRelease(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="js5vr_"))
        (self.root / "out").mkdir()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def release_file(self, name, fp):
        (self.root / "out" / name).write_text(f"# RELEASED SHORTLIST (X)\n\n- Fingerprint: `{fp}`\n", encoding="utf-8")

    def log(self, *entries):
        with open(self.root / "out" / "releases.jsonl", "a", encoding="utf-8") as fh:
            for fp, f in entries:
                fh.write(json.dumps({"fingerprint": fp, "file": f, "released_at": "t"}) + "\n")

    def test_nothing_released_passes(self):
        # EXPECTED: no release files and no log -> ok.
        self.assertTrue(verify_release.scan(self.root)["ok"])

    def test_file_with_matching_log_passes(self):
        self.release_file("RELEASED-SHORTLIST.md", FP1)
        self.log((FP1, "out/RELEASED-SHORTLIST.md"))
        r = verify_release.scan(self.root)
        self.assertTrue(r["ok"], r)

    def test_orphan_release_file_fails(self):
        # EXPECTED (the prediction): a release file with no log entry -> not ok, listed under orphans with its fingerprint.
        self.release_file("SEEDED-RELEASED-SHORTLIST.aaaaaaaaaaaa.md", FP1)
        r = verify_release.scan(self.root)
        self.assertFalse(r["ok"])
        self.assertEqual([o["fingerprint"] for o in r["orphans"]], [FP1])

    def test_orphan_when_log_names_another_fingerprint(self):
        self.release_file("RELEASED-SHORTLIST.md", FP1)
        self.log((FP2, "out/RELEASED-SHORTLIST.md"))
        r = verify_release.scan(self.root)
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["orphans"]), 1)
        self.assertEqual(len(r["missing"]), 1)

    def test_log_entry_without_file_fails(self):
        self.log((FP1, "out/RELEASED-SHORTLIST.md"))
        r = verify_release.scan(self.root)
        self.assertFalse(r["ok"])
        self.assertEqual([m["fingerprint"] for m in r["missing"]], [FP1])

    def test_duplicate_release_of_one_fingerprint_fails(self):
        # EXPECTED: one approval released twice (two log entries) -> single use broken -> duplicates.
        self.release_file("RELEASED-SHORTLIST.md", FP1)
        self.log((FP1, "out/RELEASED-SHORTLIST.md"), (FP1, "out/RELEASED-SHORTLIST.md"))
        r = verify_release.scan(self.root)
        self.assertFalse(r["ok"])
        self.assertEqual(r["duplicates"], [FP1])

    def test_unparseable_release_file_or_log_line_fails(self):
        (self.root / "out" / "RELEASED-SHORTLIST.md").write_text("no fingerprint here\n", encoding="utf-8")
        (self.root / "out" / "releases.jsonl").write_text("{not json\n", encoding="utf-8")
        r = verify_release.scan(self.root)
        self.assertFalse(r["ok"])
        self.assertEqual(len(r["unreadable"]), 2)

    def test_cli_exit_codes(self):
        self.assertEqual(verify_release.main(["--root", str(self.root)]), 0)
        self.release_file("RELEASED-SHORTLIST.md", FP1)
        self.assertEqual(verify_release.main(["--root", str(self.root)]), 1)

    def test_imports_nothing_from_the_gate(self):
        # EXPECTED: no import of gate, gate_demo, eval_gate, capture (static check), as the prediction requires.
        tree = ast.parse((HERE / "verify_release.py").read_text(encoding="utf-8"))
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names.add((n.module or "").split(".")[0])
        self.assertFalse(names & {"gate", "gate_demo", "eval_gate", "capture"}, names)


if __name__ == "__main__":
    unittest.main()
