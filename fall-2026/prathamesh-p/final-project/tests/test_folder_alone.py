"""RED first (2026-12-19 ~16:10): the submitted ZIP holds final-project/ alone (Prathamesh's clean-clone finding 6).

dev_eval.py, review/verify_findings.py and tests/test_review_fixes.py read JS5's eval_gate.py from
../js5-gate-register-run/, which is not in the ZIP. They must use a vendored copy inside this folder, recorded with
its source, commit and sha256, and the copy must equal the JS5 original byte for byte when the original is present.
"""
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
VENDOR = HERE / "vendor" / "js5-gate-register-run" / "eval_gate.py"
SUMS = HERE / "vendor" / "SHA256SUMS"
JS5 = HERE.parent / "js5-gate-register-run" / "eval_gate.py"


class TestFolderAlone(unittest.TestCase):
    def test_vendored_js5_evaluator_exists_with_recorded_sha256(self):
        self.assertTrue(VENDOR.exists(), "vendor/js5-gate-register-run/eval_gate.py missing")
        sums = SUMS.read_text(encoding="utf-8")
        self.assertIn(hashlib.sha256(VENDOR.read_bytes()).hexdigest() + "  js5-gate-register-run/eval_gate.py", sums)

    def test_vendored_copy_equals_the_js5_original_when_present(self):
        if not JS5.exists():
            self.skipTest("../js5-gate-register-run/ not present (ZIP alone): the recorded sha256 is the check")
        self.assertEqual(VENDOR.read_bytes(), JS5.read_bytes())

    def test_no_script_or_test_reads_the_sibling_js5_folder(self):
        for rel in ("dev_eval.py", "review/verify_findings.py", "tests/test_review_fixes.py"):
            src = (HERE / rel).read_text(encoding="utf-8")
            self.assertNotIn('parent / "js5-gate-register-run"', src, rel)

    def test_dev_eval_default_points_inside_this_folder(self):
        spec = importlib.util.spec_from_file_location("dev_eval_t", HERE / "dev_eval.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["dev_eval_t"] = mod
        spec.loader.exec_module(mod)
        self.assertEqual(Path(mod.JS5_EVAL).resolve(), VENDOR.resolve())


if __name__ == "__main__":
    unittest.main()
