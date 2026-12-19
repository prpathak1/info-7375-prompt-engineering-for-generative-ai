"""RED first (2026-12-19 ~15:02, before the code): review F10, and sheet E1 (runs/decisions.jsonl + verify_ledger.py).

F10 (approved 15:01:14): one release at a time (a lock taken BEFORE the check, released after the log append and the
file write), and a naive captured_at is refused with GateRefused instead of crashing with TypeError.
E1 (approved 15:01:14): every decision made through agent.py appends one line to runs/decisions.jsonl (append-only);
verify_ledger.py imports nothing from gate.py and compares approvals/ with that anchor and with out/releases.jsonl.
All worlds are SYNTHETIC (tests/test_gate.World). No network.
"""
import importlib.util
import json
import sys
import threading
import time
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
    path = HERE / f"{name}.py"
    if not path.exists():
        raise AssertionError(f"RED: {name}.py does not exist yet")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class WorldCase(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root

    def tearDown(self):
        self.w.cleanup()


# ------------------------------------------------------------------ F10
class TestF10ReleaseLock(WorldCase):
    def test_two_concurrent_releases_log_exactly_once(self):
        prop, path = self.w.propose()
        self.w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(prop))
        orig = gate.check_release
        in_check = threading.Event()

        def slow_check(*a, **k):  # widen the window between the check and the log append
            r = orig(*a, **k)
            in_check.set()
            time.sleep(0.3)
            return r
        results = []

        def go():
            try:
                gate.release(self.root, path, T0 + timedelta(minutes=5))
                results.append("released")
            except gate.GateRefused as e:
                results.append(f"refused: {e}")
        gate.check_release = slow_check
        try:
            t1 = threading.Thread(target=go)
            t1.start()
            in_check.wait(2)
            t2 = threading.Thread(target=go)
            t2.start()
            t1.join(5)
            t2.join(5)
        finally:
            gate.check_release = orig
        log = (self.root / "out" / "releases.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len([l for l in log if l.strip()]), 1, f"both releases logged: {results}")
        self.assertEqual(sorted(r.split(":")[0] for r in results), ["refused", "released"])

    def test_a_stale_lock_refuses_until_a_person_removes_it(self):
        prop, path = self.w.propose()
        self.w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(prop))
        (self.root / "out").mkdir(exist_ok=True)
        (self.root / "out" / "release.lock").write_text("left by a crash", encoding="utf-8")
        with self.assertRaises(gate.GateRefused) as cm:
            gate.release(self.root, path, T0 + timedelta(minutes=5))
        self.assertIn("lock", str(cm.exception))
        self.assertFalse((self.root / "out" / "releases.jsonl").exists())

    def test_lock_is_released_after_a_normal_release(self):
        prop, path = self.w.propose()
        self.w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(prop))
        gate.release(self.root, path, T0 + timedelta(minutes=5))
        self.assertFalse((self.root / "out" / "release.lock").exists())

    def test_naive_captured_at_is_refused_not_a_typeerror(self):
        m = json.loads((self.root / self.w.manifest).read_text(encoding="utf-8"))
        m["captured_at"] = "2026-12-13T16:00:00"
        (self.root / self.w.manifest).write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(gate.GateRefused) as cm:
            gate.build_proposal(self.root, self.w.manifest, {}, T0)
        self.assertIn("time zone", str(cm.exception))


# ------------------------------------------------------------------ E1: the anchor and the independent check
class TestDecisionAnchor(WorldCase):
    def test_each_agent_decision_appends_one_anchor_line(self):
        agent = _load("agent")
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        agent.decide(self.root, fp, "defer", "Prathamesh", T0, statement="later",
                     defer_until=(T0 + timedelta(minutes=1)).isoformat())
        agent.decide(self.root, fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        lines = [json.loads(l) for l in (self.root / "runs" / "decisions.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(l["seq"], l["decision"]) for l in lines], [(1, "defer"), (2, "refuse")])
        recs = gate.records(self.root, fp)
        self.assertEqual([l["record_sha256"] for l in lines], [r["_sha256"] for r in recs])

    def test_a_refused_decision_writes_no_anchor_line(self):
        agent = _load("agent")
        prop, path = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            agent.decide(self.root, prop["fingerprint"], "approve", "SEEDED-demo", T0, statement="x")
        self.assertFalse((self.root / "runs" / "decisions.jsonl").exists())


class TestVerifyLedger(WorldCase):
    def setUp(self):
        super().setUp()
        self.agent = _load("agent")
        self.vl = _load("verify_ledger")
        self.prop, self.path = self.w.propose()
        self.fp = self.prop["fingerprint"]

    def approve_then_refuse(self):
        self.agent.decide(self.root, self.fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="yes",
                          resolutions=self.w.resolutions(self.prop))
        return self.agent.decide(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")

    def test_imports_nothing_from_gate(self):
        src = (HERE / "verify_ledger.py").read_text(encoding="utf-8")
        for bad in ("import gate", "from gate", '"gate"', "'gate'", "import agent", "from agent"):
            self.assertNotIn(bad, src)

    def test_consistent_ledger_passes(self):
        self.approve_then_refuse()
        self.assertTrue(self.vl.scan(self.root)["ok"])

    def test_deleting_the_newest_record_fails(self):
        r = self.approve_then_refuse()
        r.unlink()
        res = self.vl.scan(self.root)
        self.assertFalse(res["ok"])
        self.assertTrue(any("MISSING" in p for p in res["problems"]), res["problems"])

    def test_editing_a_record_fails(self):
        r = self.approve_then_refuse()
        r.write_text(r.read_text(encoding="utf-8").replace('"no"', '"yes"'), encoding="utf-8")
        res = self.vl.scan(self.root)
        self.assertFalse(res["ok"])
        self.assertTrue(any("CHANGED" in p for p in res["problems"]), res["problems"])

    def test_record_without_anchor_fails(self):
        gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="by gate.py directly",
                             defer_until=(T0 + timedelta(minutes=1)).isoformat())
        res = self.vl.scan(self.root)
        self.assertFalse(res["ok"])
        self.assertTrue(any("UNANCHORED" in p for p in res["problems"]), res["problems"])

    def test_release_log_naming_a_missing_record_fails(self):
        (self.root / "out").mkdir(exist_ok=True)
        (self.root / "out" / "releases.jsonl").write_text(json.dumps(
            {"fingerprint": self.fp, "record": f"{self.fp}.001.approve.json", "file": "out/RELEASED-SHORTLIST.md"}) + "\n",
            encoding="utf-8")
        res = self.vl.scan(self.root)
        self.assertFalse(res["ok"])
        self.assertTrue(any("RELEASE" in p for p in res["problems"]), res["problems"])

    def test_cli_exit_codes(self):
        self.approve_then_refuse()
        self.assertEqual(self.vl.main(["--root", str(self.root)]), 0)
        (self.root / "approvals" / f"{self.fp}.002.refuse.json").unlink()
        self.assertEqual(self.vl.main(["--root", str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
