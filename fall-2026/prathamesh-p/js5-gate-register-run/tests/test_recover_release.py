"""test_recover_release.py: written BEFORE recover_release.py, from Prathamesh's recovery decision (FAILURE.md section 4,
recorded 2026-12-13 14:41:08 EST): append the missing log entry, marked as a recovery (who, when, why, the release
file's sha256); never delete the orphan; append only when verify_release reports exactly one orphan (and nothing else
wrong); require --approver Prathamesh and a --statement; refuse otherwise.

Interface fixed here: recover_release.main(["--root", r, "--approver", a, "--statement", s]) -> 0 appended / 1 refused.
All data is hand-written SYNTHETIC; no real or demo root is touched.
"""
import ast
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import recover_release  # noqa: E402
import verify_release  # noqa: E402

FP1, FP2 = "a" * 64, "b" * 64


class TestRecover(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="js5rr_"))
        (self.root / "out").mkdir()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def orphan(self, name="SEEDED-RELEASED-SHORTLIST.aaaaaaaaaaaa.md", fp=FP1):
        p = self.root / "out" / name
        p.write_text(f"# RELEASED SHORTLIST (SEEDED)\n\n- Fingerprint: `{fp}`\n", encoding="utf-8")
        return p

    def run_main(self, approver="Prathamesh", statement="reviewed the disk state; appending, not deleting"):
        args = ["--root", str(self.root), "--approver", approver]
        if statement is not None:
            args += ["--statement", statement]
        return recover_release.main(args)

    def test_appends_marked_entry_for_exactly_one_orphan_then_verify_passes(self):
        # EXPECTED: exit 0; one log line with recovery=true, recovered_by, recovered_at, statement, the file's sha256;
        # the orphan file still exists and is unchanged; verify_release then passes.
        p = self.orphan()
        before = p.read_bytes()
        self.assertFalse(verify_release.scan(self.root)["ok"])
        self.assertEqual(self.run_main(), 0)
        lines = (self.root / "out" / "releases.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        e = json.loads(lines[0])
        self.assertTrue(e["recovery"])
        self.assertEqual(e["fingerprint"], FP1)
        self.assertEqual(e["file"], "out/SEEDED-RELEASED-SHORTLIST.aaaaaaaaaaaa.md")
        self.assertEqual(e["recovered_by"], "Prathamesh")
        self.assertIn("recovered_at", e)
        self.assertIn("appending", e["statement"])
        self.assertEqual(e["release_file_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(p.read_bytes(), before)
        self.assertTrue(verify_release.scan(self.root)["ok"])

    def test_refuses_with_no_orphan(self):
        self.assertEqual(self.run_main(), 1)
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_refuses_with_two_orphans(self):
        self.orphan("SEEDED-RELEASED-SHORTLIST.aaaaaaaaaaaa.md", FP1)
        self.orphan("SEEDED-RELEASED-SHORTLIST.bbbbbbbbbbbb.md", FP2)
        self.assertEqual(self.run_main(), 1)
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_refuses_when_something_else_is_wrong(self):
        # EXPECTED: one orphan plus a log entry with no file (MISSING) -> refused; the log is not touched.
        self.orphan()
        log = self.root / "out" / "releases.jsonl"
        log.write_text(json.dumps({"fingerprint": FP2, "file": "out/RELEASED-SHORTLIST.md"}) + "\n", encoding="utf-8")
        before = log.read_bytes()
        self.assertEqual(self.run_main(), 1)
        self.assertEqual(log.read_bytes(), before)

    def test_refuses_wrong_approver(self):
        self.orphan()
        for who in ("Claude Code", "SEEDED-demo", "prathamesh", ""):
            self.assertEqual(self.run_main(approver=who), 1, who)
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_refuses_without_statement(self):
        self.orphan()
        self.assertEqual(self.run_main(statement=""), 1)
        with self.assertRaises(SystemExit):  # argparse: --statement is required
            self.run_main(statement=None)
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_show_is_read_only(self):
        # EXPECTED: --show prints the disk state and writes nothing (no log is created).
        self.orphan()
        self.assertEqual(recover_release.main(["--root", str(self.root), "--show"]), 0)
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_never_deletes_and_imports_no_gate(self):
        # EXPECTED: the source calls no unlink/remove/rmtree and imports nothing from gate (static check).
        src = (HERE / "recover_release.py").read_text(encoding="utf-8")
        for bad in ("unlink", "os.remove", "rmtree", "rename", "replace("):
            self.assertNotIn(bad, src)
        tree = ast.parse(src)
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names.add((n.module or "").split(".")[0])
        self.assertFalse(names & {"gate", "gate_demo", "trigger_release_crash"}, names)


if __name__ == "__main__":
    unittest.main()
