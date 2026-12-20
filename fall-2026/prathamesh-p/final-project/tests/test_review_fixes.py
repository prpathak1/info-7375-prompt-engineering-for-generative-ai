"""RED first (2026-12-19, from 15:41): the review findings Prathamesh chose to fix (AUDIT-NOTE section 3, 15:40:50).

Finding 5 (a regression made in this project): the exclusion phrases "not sponsor", "will not sponsor" and
"unable to sponsor" were commented out by the fix-5 edit. One regression test per phrase, plus a check that every
JS5 exclusion phrase is still in the list. SYNTHETIC sentences, written for these tests.
"""
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import eval_gate  # noqa: E402


class TestFinding5RestoredPhrases(unittest.TestCase):
    def test_not_sponsor(self):
        self.assertEqual(eval_gate.e_auth("We do not sponsor H-1B visas.")["verdict"], "skip")  # isolates "not sponsor" (tightened 15:42, before the fix)
        self.assertEqual(eval_gate.e_auth("We are not sponsoring visas.")["verdict"], "pass",
                         "boundary: the JS5 phrase is 'not sponsor', whole word; 'not sponsoring' was never in the list")

    def test_will_not_sponsor(self):
        r = eval_gate.e_auth("Cloudflare will not sponsor work visas for this role.")
        self.assertEqual(r["verdict"], "skip")

    def test_unable_to_sponsor(self):
        r = eval_gate.e_auth("We are unable to sponsor H-1B visas.")
        self.assertEqual(r["verdict"], "skip")

    def test_every_js5_phrase_is_still_active(self):
        js5 = (HERE / "vendor" / "js5-gate-register-run" / "eval_gate.py").read_text(encoding="utf-8")  # vendored, finding 6
        block = js5.split("_EXCL = [")[1].split("]\n")[0]
        phrases = re.findall(r'r"([^"]+)"', block)
        self.assertGreaterEqual(len(phrases), 16)
        for ph in phrases:
            self.assertIn(ph, eval_gate._EXCL, f"JS5 exclusion phrase {ph!r} is missing from the active list")


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------- findings 1, 2, 3, 4, 9, 10 (RED first, ~15:44)
import json  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, str(HERE / "tests"))
import gate  # noqa: E402
import test_gate as tg  # noqa: E402

T0 = tg.T0
LATER = T0 + timedelta(minutes=10)


class W(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root
        self.prop, self.path = self.w.propose()
        self.fp = self.prop["fingerprint"]

    def tearDown(self):
        self.w.cleanup()

    def approve_refuse(self):
        self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        return gate.record_decision(self.root, self.fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")


class TestFinding1NoDecisionOnABrokenLog(W):
    def test_record_decision_refuses_after_the_newest_refusal_was_deleted(self):
        self.approve_refuse().unlink()
        with self.assertRaises(gate.GateRefused) as cm:
            gate.record_decision(self.root, self.fp, "approve", "Prathamesh", T0 + timedelta(minutes=3), statement="ok",
                                 resolutions=self.w.resolutions(self.prop))
        self.assertIn("ledger", str(cm.exception))

    def test_a_logged_refusal_is_final_even_if_a_hand_written_record_replaces_it(self):
        r2 = self.approve_refuse()
        r1 = sorted((self.root / "approvals").glob("*.001.approve.json"))[0]
        r2.unlink()
        rec = json.loads(r1.read_text(encoding="utf-8"))
        rec.update(seq=2, prev_sha256=gate.file_sha(r1.parent, r1.name), statement="hand-written")
        (self.root / "approvals" / f"{self.fp}.002.approve.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)
        self.assertIn("ledger", why)


class TestFinding2NewestRecordCannotBeEdited(W):
    def test_editing_the_newest_record_content_is_refused(self):
        r2 = self.approve_refuse()
        d = json.loads(r2.read_text(encoding="utf-8"))
        d["decision"] = "approve"
        d["resolutions"] = self.w.resolutions(self.prop)
        r2.write_text(json.dumps(d, indent=1), encoding="utf-8")
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)
        self.assertIn("ledger", why)

    def test_file_name_and_content_decision_must_agree(self):
        r1 = self.w.approve(self.prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(self.prop))
        r1.rename(r1.with_name(r1.name.replace(".approve.", ".refuse.")))
        ok, why = gate.check_release(self.root, self.path, LATER)
        self.assertFalse(ok)


class TestFinding3OnlyCompleteLabelledCaptures(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root

    def tearDown(self):
        self.w.cleanup()

    def edit_manifest(self, **kw):
        m = json.loads((self.root / self.w.manifest).read_text(encoding="utf-8"))
        for k, v in kw.items():
            if v is None:
                m.pop(k, None)
            else:
                m[k] = v
        (self.root / self.w.manifest).write_text(json.dumps(m), encoding="utf-8")

    def test_incomplete_manifest_is_refused(self):
        self.edit_manifest(complete=False)
        with self.assertRaises(gate.GateRefused):
            gate.build_proposal(self.root, self.w.manifest, {}, T0)

    def test_unlabelled_manifest_is_refused(self):
        self.edit_manifest(label=None)
        with self.assertRaises(gate.GateRefused):
            gate.build_proposal(self.root, self.w.manifest, {}, T0)

    def test_manifest_with_an_unattempted_request_is_refused(self):
        m = json.loads((self.root / self.w.manifest).read_text(encoding="utf-8"))
        m["requests"][-1].update(http_status=None, raw_file=None, note="not attempted: budget")
        (self.root / self.w.manifest).write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(gate.GateRefused):
            gate.build_proposal(self.root, self.w.manifest, {}, T0)


class TestFinding4ProposalsDoNotVouchForThemselves(W):
    def test_seeded_label_in_a_real_root_cannot_be_approved_or_released(self):
        p2 = dict(self.prop)
        p2["label"] = "SEEDED"
        p2["fingerprint"] = gate.proposal_fp(p2)
        path2 = self.root / "proposals" / f"{p2['fingerprint']}.json"
        path2.write_text(json.dumps(p2), encoding="utf-8")
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, p2["fingerprint"], "approve", "SEEDED-demo", T0, statement="x",
                                 resolutions=self.w.resolutions(p2))
        ok, why = gate.check_release(self.root, path2, LATER)
        self.assertFalse(ok)

    def test_edited_verdict_with_recomputed_fingerprint_is_refused(self):
        p3 = json.loads(self.path.read_text(encoding="utf-8"))
        for q in p3["postings"]:
            if q["eval"]["verdict"] == "escalate":
                q["eval"]["verdict"] = "pass"
        p3["fingerprint"] = gate.proposal_fp(p3)
        path3 = self.root / "proposals" / f"{p3['fingerprint']}.json"
        path3.write_text(json.dumps(p3), encoding="utf-8")
        gate.record_decision(self.root, p3["fingerprint"], "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="ok")
        ok, why = gate.check_release(self.root, path3, LATER)
        self.assertFalse(ok)
        self.assertIn("truth 3", why)


class TestFinding9DeferUntilValidated(W):
    def test_naive_defer_until_is_refused(self):
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="x", defer_until="2026-12-20T09:00")

    def test_past_defer_until_is_refused(self):
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="x",
                                 defer_until="2000-01-01T00:00:00-05:00")

    def test_defer_past_expiry_is_refused(self):
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="x",
                                 defer_until=(T0 + timedelta(hours=30)).isoformat())

    def test_unparseable_defer_until_is_refused(self):
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, self.fp, "defer", "Prathamesh", T0, statement="x", defer_until="tomorrow")


class TestFinding10BudgetCapAndDocstring(unittest.TestCase):
    def test_budgets_above_d3_are_refused_before_any_request(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("agent", HERE / "agent.py")
        agent = importlib.util.module_from_spec(spec)
        sys.modules["agent"] = agent
        spec.loader.exec_module(agent)
        root = Path(tempfile.mkdtemp(prefix="f10cap_"))
        calls = []
        try:
            for kw in ({"max_requests": 7}, {"max_seconds": 121}):
                res = agent.run(root, transport=lambda u, t: calls.append(u), now=T0, run_id=f"cap{len(kw)}{list(kw)[0]}", **kw)
                self.assertEqual(res["status"], "policy_refused", kw)
            self.assertEqual(calls, [])
        finally:
            shutil.rmtree(root, ignore_errors=True)

    def test_gate_docstring_no_longer_names_filter_py(self):
        self.assertNotIn("filter.py", (HERE / "gate.py").read_text(encoding="utf-8").split('"""')[1])
