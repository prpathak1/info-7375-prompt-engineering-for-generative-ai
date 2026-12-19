"""holdout_final.py: the final held-out set is unexposed, reproducible and write-once (FINAL-GATE D-11). Offline."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("holdout_final", HERE / "holdout_final.py")
hf = importlib.util.module_from_spec(spec)
sys.modules["holdout_final"] = hf
spec.loader.exec_module(hf)


class TestHoldoutFinal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = hf.eligible()
        cls.ex = hf.excluded_ids()

    def test_no_eligible_posting_was_exposed_before(self):
        ids = {str(j["id"]) for j in self.pool}
        self.assertEqual(ids & self.ex, set())

    def test_js3_holdout_and_eval_set_ids_are_excluded(self):
        js3 = {r["id"] for r in json.loads((HERE / "holdout/HOLDOUT.json").read_text(encoding="utf-8"))["postings"]}
        self.assertEqual({str(j["id"]) for j in self.pool} & js3, set())

    def test_draw_is_reproducible_from_the_seed(self):
        a = [j["id"] for _, j in hf.draw(20261219, self.pool)[2]]
        b = [j["id"] for _, j in hf.draw(20261219, self.pool)[2]]
        self.assertEqual(a, b)
        self.assertEqual(len(a), 30)
        self.assertEqual(len(set(a)), 30)

    def test_stored_set_matches_the_seeded_draw(self):
        stored = json.loads((HERE / "holdout/HOLDOUT-FINAL.json").read_text(encoding="utf-8"))
        drawn = [str(j["id"]) for _, j in hf.draw(stored["seed"], self.pool)[2]]
        self.assertEqual([r["id"] for r in stored["postings"]], drawn)

    def test_refuses_to_overwrite(self):
        d = Path(tempfile.mkdtemp())
        (d / "h.json").write_text("{}", encoding="utf-8")
        rc = hf.main(["--seed", "1", "--out-json", str(d / "h.json"), "--out-sheet", str(d / "s.md")])
        self.assertEqual(rc, 2)
        self.assertFalse((d / "s.md").exists())

    def test_sheet_shows_no_verdicts(self):
        # eval_gate's check names, case-sensitive (posting text may contain e.g. "single-location" in lower case)
        sheet = (HERE / "LABEL-SHEET-FINAL.md").read_text(encoding="utf-8")
        for word in ("E-live", "E-loc", "E-auth", "E-kw", '"verdict"'):
            self.assertNotIn(word, sheet)


if __name__ == "__main__":
    unittest.main()
