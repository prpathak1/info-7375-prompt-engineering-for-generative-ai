"""RED first (2026-12-19 ~15:13, before the code): fix E4 (approved 15:01:14), after the controlled failure.

The gate keeps its own decision log, out/decisions.jsonl (one line per record it writes: fingerprint, seq, decision,
record sha256). check_release refuses when that log holds more decisions (distinct seq numbers) for the fingerprint
than approvals/ does: a deleted NEWEST record, which the hash chain alone cannot see (FAILURE.md section 1), is
caught by the gate itself. A reviewed recovery that restores the same seq number makes the counts equal again.
SYNTHETIC worlds only.
"""
import json
import sys
import unittest
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tests"))
import gate  # noqa: E402
import test_gate as tg  # noqa: E402

T0 = tg.T0
LATER = T0 + timedelta(minutes=10)


class TestGateDecisionLog(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root
        self.prop, self.path = self.w.propose()
        self.fp = self.prop["fingerprint"]

    def tearDown(self):
        self.w.cleanup()

    def log(self):
        p = self.root / "out" / "decisions.jsonl"
        return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []

    def test_every_record_is_logged_by_the_gate(self):
        r1 = self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        lines = self.log()
        self.assertEqual([(l["fingerprint"], l["seq"], l["decision"]) for l in lines], [(self.fp, 1, "approve")])
        self.assertEqual(lines[0]["record_sha256"], gate.file_sha(r1.parent, r1.name))

    def test_deleting_the_newest_refusal_is_refused_by_the_gate(self):
        self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        r2 = gate.record_decision(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        r2.unlink()
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)
        self.assertIn("out/decisions.jsonl", why)

    def test_deleting_the_newest_record_of_any_kind_names_the_gate_log(self):
        # Tightened ~15:13 before the code (FRICTIONAL F18): the first draft passed without the fix, because the
        # remaining defer refused on its own. The reason must now name the gate's log.
        gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="later",
                             defer_until=(T0 + timedelta(minutes=1)).isoformat())
        r = gate.record_decision(self.root, self.fp, "escalate", "Prathamesh", T0 + timedelta(minutes=2),
                                 statement="ask", escalate_to="DSO", question="q")
        r.unlink()
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)
        self.assertIn("out/decisions.jsonl", why)

    def test_normal_approval_is_still_releasable(self):
        self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertTrue(ok, why)

    def test_restoring_the_same_seq_makes_the_counts_equal(self):
        self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        r2 = gate.record_decision(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        r2.unlink()
        # Updated 2026-12-19 ~15:45 (review finding 1): a plain re-record after a deletion is now refused; restoring the
        # same seq is allowed only as a reviewed recovery (recovering=<seq>, same decision).
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=3), statement="plain")
        gate.record_decision(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=3), statement="restored",
                             recovering=2)
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)
        self.assertIn("a refusal is final", why)
        self.assertNotIn("out/decisions.jsonl", why)


if __name__ == "__main__":
    unittest.main()
