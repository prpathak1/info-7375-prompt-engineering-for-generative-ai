"""RED first (2026-12-19 ~15:23): the four-way evidence split (brief, packet 7) in check_claims.py.

Every live claim in CLAIMS.json carries "type": one of code_inspection, fixture_output, model_output,
human_observation. check_claims.type_problems(claims) lists claims with a missing or unknown type; main() fails on
any. render() shows the type of every claim and a count per type.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import check_claims  # noqa: E402


class TestClaimTypes(unittest.TestCase):
    def test_the_four_types(self):
        self.assertEqual(set(check_claims.TYPES), {"code_inspection", "fixture_output", "model_output", "human_observation"})

    def test_missing_or_unknown_type_is_a_problem(self):
        claims = [{"id": "A", "claim": "x", "type": "code_inspection", "evidence": []},
                  {"id": "B", "claim": "y", "evidence": []},
                  {"id": "C", "claim": "z", "type": "vibes", "evidence": []}]
        self.assertEqual([p.split(":")[0] for p in check_claims.type_problems(claims)], ["B", "C"])

    def test_render_shows_type_and_counts(self):
        claims = [{"id": "A", "claim": "x", "type": "human_observation", "evidence": []}]
        rows = check_claims.check(HERE, claims)
        out = check_claims.render(rows, "now")
        self.assertIn("human observation", out)
        self.assertIn("By evidence type", out)


if __name__ == "__main__":
    unittest.main()
