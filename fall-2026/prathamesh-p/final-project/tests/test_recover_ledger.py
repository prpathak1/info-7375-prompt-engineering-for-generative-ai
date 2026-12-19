"""RED first (2026-12-19 ~15:06, before the code): the reviewed recovery for the ledger (sheet E3, option (a), 15:01:14).

agent.recover_ledger(root, fp, lost_record, reviewer, statement, now):
- only for a record that runs/decisions.jsonl anchors AND that is missing from approvals/;
- restores the SAME decision that was lost (a recovery cannot turn a refusal into anything else);
- writes runs/ledger-recoveries.jsonl FIRST (who reviewed, what was lost, its anchored sha256), then re-records the
  decision through agent.decide with a statement naming the lost record and the reviewer;
- afterwards verify_ledger PASSES and lists the recovery, and the gate refuses again.
An unreviewed re-recording (no recovery line) still FAILS verify_ledger. SYNTHETIC worlds only.
"""
import importlib.util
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


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestRecoverLedger(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root
        self.agent, self.vl = _load("agent"), _load("verify_ledger")
        self.prop, self.path = self.w.propose()
        self.fp = self.prop["fingerprint"]
        self.agent.decide(self.root, self.fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="yes",
                          resolutions=self.w.resolutions(self.prop))
        self.lost = self.agent.decide(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        self.lost.unlink()  # the trigger
        self.t = T0 + timedelta(minutes=10)

    def tearDown(self):
        self.w.cleanup()

    def recover(self, **kw):
        args = dict(root=self.root, fp=self.fp, lost_record=self.lost.name, reviewer="Prathamesh",
                    statement="I reviewed approvals/ and runs/decisions.jsonl; the refusal was deleted", now=self.t,
                    approver="Prathamesh")
        args.update(kw)
        return self.agent.recover_ledger(**args)

    def test_trigger_state_after_fix_e4(self):
        # Before fix E4 (15:06) the gate said releasable here, as the premortem predicted (FAILURE.md section 3).
        # After E4 (~15:13) the gate itself refuses, naming its own log; verify_ledger still fails independently.
        ok, why = gate.check_release(self.root, self.path, self.t)
        self.assertFalse(ok)
        self.assertIn("out/decisions.jsonl", why)
        self.assertFalse(self.vl.scan(self.root)["ok"])

    def test_recovery_restores_the_refusal_and_verify_passes(self):
        self.recover()
        ok, why = gate.check_release(self.root, self.path, self.t)
        self.assertFalse(ok)
        self.assertIn("a refusal is final", why)
        res = self.vl.scan(self.root)
        self.assertTrue(res["ok"], res["problems"])
        self.assertTrue(any("RECOVERED" in n for n in res["notes"]), res["notes"])

    def test_recovery_line_is_written_before_the_record(self):
        self.recover()
        rec = json.loads((self.root / "runs" / "ledger-recoveries.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(rec["lost_record"], self.lost.name)
        self.assertEqual(rec["reviewer"], "Prathamesh")
        self.assertEqual(rec["restored_decision"], "refuse")
        new = json.loads((self.root / "approvals" / self.lost.name).read_text(encoding="utf-8"))
        self.assertIn(self.lost.name, new["statement"])
        self.assertIn("Prathamesh", new["statement"])

    def test_refused_when_the_record_is_not_missing(self):
        with self.assertRaises(gate.GateRefused):
            self.recover(lost_record=f"{self.fp}.001.approve.json")

    def test_refused_when_the_record_was_never_anchored(self):
        with self.assertRaises(gate.GateRefused):
            self.recover(lost_record=f"{self.fp}.009.refuse.json")

    def test_reviewer_must_be_the_human(self):
        with self.assertRaises(gate.GateRefused):
            self.recover(reviewer="SEEDED-demo")

    def test_unreviewed_rerecording_still_fails_verify(self):
        # Updated 2026-12-19 ~15:45 (review finding 1): the gate now refuses a quiet re-record outright; verify_ledger
        # still fails independently.
        with self.assertRaises(gate.GateRefused):
            self.agent.decide(self.root, self.fp, "refuse", "Prathamesh", self.t, statement="quietly re-recorded")
        res = self.vl.scan(self.root)
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING" in p for p in res["problems"]), res["problems"])


if __name__ == "__main__":
    unittest.main()
