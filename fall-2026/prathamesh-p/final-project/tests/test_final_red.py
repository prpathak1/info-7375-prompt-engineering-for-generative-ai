"""Final Project RED tests, written 2026-12-19 BEFORE any implementation or fix (FINAL-GATE.md, every decision DRAFT).

Two groups:
- TestFix1..6: the JS5 review findings chosen for fixing (AUDIT-NOTE section 2), each with the test that proves it fixed.
- TestAgentContract: the one entry point agent.py (FINAL-GATE D-1..D-6). agent.py does not exist yet, so these fail.

Every world here is SYNTHETIC (tests/test_gate.World). No network. If Prathamesh changes a DRAFT decision in
FINAL-GATE.md, the matching test changes BEFORE the code does, and the change is logged in FRICTIONAL.md.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tests"))
import gate  # noqa: E402
import eval_gate  # noqa: E402
import test_gate as tg  # noqa: E402

T0 = tg.T0
LATER = T0 + timedelta(minutes=10)


def _agent():
    path = HERE / "agent.py"
    if not path.exists():
        raise AssertionError("RED: agent.py does not exist yet")
    spec = importlib.util.spec_from_file_location("agent", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["agent"] = mod
    spec.loader.exec_module(mod)
    return mod


class WorldCase(unittest.TestCase):
    def setUp(self):
        self.w = tg.World()
        self.root = self.w.root

    def tearDown(self):
        self.w.cleanup()

    def approved(self):
        prop, path = self.w.propose()
        self.w.approve(prop, now=T0 + timedelta(minutes=1), resolutions=self.w.resolutions(prop))
        return prop, path


# ------------------------------------------------------------------ fix 1 (review F2): what the fingerprint binds
class TestFix1FingerprintBindsVerdictsCodeAndCorpus(WorldCase):
    def test_editing_a_verdict_in_the_proposal_file_is_refused(self):
        prop, path = self.approved()
        p = json.loads(path.read_text(encoding="utf-8"))
        for q in p["postings"]:
            if q["eval"]["verdict"] == "escalate":
                q["eval"]["verdict"] = "pass"
        path.write_text(json.dumps(p), encoding="utf-8")
        ok, why = gate.check_release(self.root, path, LATER)
        self.assertFalse(ok)
        self.assertIn("truth 3", why)

    def test_gate_and_evaluator_code_are_hashed(self):
        for rel in ("gate.py", "eval_gate.py"):
            self.assertIn(rel, gate.CODE_FILES, f"{rel} must be in CODE_FILES (truth 7)")

    def test_changing_the_evaluator_after_approval_is_refused(self):
        prop, path = self.approved()
        f = self.root / "eval_gate.py"
        f.write_text((f.read_text(encoding="utf-8") if f.exists() else "") + "\n# changed after approval\n", encoding="utf-8")
        ok, why = gate.check_release(self.root, path, LATER)
        self.assertFalse(ok)
        self.assertIn("truth 7", why)

    def test_unused_filter_py_is_not_what_binds_the_gate(self):
        self.assertNotIn("filter.py", gate.CODE_FILES, "the gate does not import filter.py; hash what it runs (DRAFT D-8)")


# ------------------------------------------------------------------ fix 2 (review F1): SEEDED is a place, not a field
class TestFix2SeededLabelTiedToSeededRoot(WorldCase):
    def test_seeded_label_outside_seeded_folder_is_refused_at_propose(self):
        self.assertNotIn("seeded", self.root.parts)
        with self.assertRaises(gate.GateRefused):
            gate.build_proposal(self.root, self.w.manifest, {}, T0, label="SEEDED")

    def test_seeded_demo_approver_cannot_approve_a_real_proposal(self):
        # Regression guard (already true in JS5: record_decision refuses it). Not a red test.
        prop, path = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.root, prop["fingerprint"], "approve", "SEEDED-demo", T0, statement="no human",
                                 resolutions=self.w.resolutions(prop))


# ------------------------------------------------------------------ fix 3 (review F3): refusal is final; the ledger detects deletion
class TestFix3RefusalFinalAndLedgerIntact(WorldCase):
    def test_refuse_then_approve_is_never_releasable(self):
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        gate.record_decision(self.root, fp, "refuse", "Prathamesh", T0, statement="no")
        gate.record_decision(self.root, fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="yes",
                             resolutions=self.w.resolutions(prop))
        ok, why = gate.check_release(self.root, path, LATER)
        self.assertFalse(ok)
        self.assertIn("refuse", why)

    def test_deleting_a_middle_record_is_detected(self):
        # Corrected 2026-12-19 ~15:00 (FRICTIONAL F10): the first draft deleted the NEWEST record, which the approved
        # D-10 hash chain cannot see by design (premortem, FAILURE.md section 1). The middle deletion is what D-10 covers.
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="later",
                             defer_until=(T0 + timedelta(minutes=1)).isoformat())
        r2 = gate.record_decision(self.root, fp, "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        gate.record_decision(self.root, fp, "escalate", "Prathamesh", T0 + timedelta(minutes=3), statement="ask",
                             escalate_to="DSO", question="q")
        r2.unlink()
        ok, why = gate.check_release(self.root, path, LATER)
        self.assertFalse(ok, "a deleted record must be detected, not silently skipped")
        self.assertIn("ledger", why)

    def test_deleting_the_newest_refusal_does_not_revive_the_approval(self):
        # The premortem (FAILURE.md section 1, 14:51:26). An expected failure until fix E4 (2026-12-19 ~15:14: the
        # gate's own log out/decisions.jsonl); the marker was removed when it became an unexpected success.
        prop, path = self.approved()
        r = gate.record_decision(self.root, prop["fingerprint"], "refuse", "Prathamesh", T0 + timedelta(minutes=2), statement="no")
        r.unlink()
        ok, why = gate.check_release(self.root, path, LATER)
        self.assertFalse(ok, "a deleted newest refusal revived the approval")

    def test_record_numbering_after_a_deletion_does_not_crash(self):
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        r1 = gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="later",
                                  defer_until=(T0 + timedelta(hours=1)).isoformat())
        gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="later again",
                             defer_until=(T0 + timedelta(hours=2)).isoformat())
        r1.unlink()
        # Same decision as the surviving 002 record: the JS5 count-based number would be 002 again (FileExistsError).
        # Corrected ~15:00 (FRICTIONAL F10): under the approved D-10 a broken ledger is REFUSED with a reason, not
        # silently renumbered; the first draft only asserted "no FileExistsError".
        with self.assertRaises(gate.GateRefused) as cm:
            gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="later a third time",
                                 defer_until=(T0 + timedelta(hours=3)).isoformat())
        self.assertIn("ledger", str(cm.exception))


# ------------------------------------------------------------------ fix 4 (review F4): defer_until is enforced
class TestFix4DeferUntilEnforced(WorldCase):
    def test_approval_before_defer_until_is_refused(self):
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="wait",
                             defer_until=(T0 + timedelta(hours=20)).isoformat())
        gate.record_decision(self.root, fp, "approve", "Prathamesh", T0 + timedelta(minutes=1), statement="ok",
                             resolutions=self.w.resolutions(prop))
        ok, why = gate.check_release(self.root, path, T0 + timedelta(minutes=2))
        self.assertFalse(ok)
        self.assertIn("defer", why)

    def test_approval_after_defer_until_passes_that_truth(self):
        prop, path = self.w.propose()
        fp = prop["fingerprint"]
        gate.record_decision(self.root, fp, "defer", "Prathamesh", T0, statement="wait",
                             defer_until=(T0 + timedelta(minutes=2)).isoformat())
        gate.record_decision(self.root, fp, "approve", "Prathamesh", T0 + timedelta(minutes=3), statement="ok",
                             resolutions=self.w.resolutions(prop))
        ok, why = gate.check_release(self.root, path, T0 + timedelta(minutes=4))
        self.assertTrue(ok, why)


# ------------------------------------------------------------------ fix 5 (review F5): E-auth explicit exclusions
class TestFix5EAuthExplicitExclusions(unittest.TestCase):
    # Expected verdicts are DRAFT (FINAL-GATE D-10). Sentences are the reviewer's (2026-12-13), not posting text.
    CASES = [
        ("Candidates without U.S. citizenship cannot be considered.", "skip"),
        ("This position may require access to information protected under U.S. export control laws and is open to U.S. persons only.", "skip"),
        ("Applicants must be authorized to work in the U.S. without the need for current or future visa sponsorship.", "skip"),
    ]

    def test_reviewer_sentences(self):
        for s, want in self.CASES:
            with self.subTest(s=s[:50]):
                self.assertEqual(eval_gate.e_auth(s)["verdict"], want)

    def test_boundary_sponsorship_offered_still_passes(self):
        s = "We offer visa sponsorship for this role."
        self.assertEqual(eval_gate.e_auth(s)["verdict"], "pass")

    def test_boundary_js5_p6_export_sentence_still_escalates(self):
        # The real JS5 dev sentence (P6/P8, tests/test_gate.A7). Kept as JS5 decided it: escalate, never auto-skip.
        self.assertEqual(eval_gate.e_auth(tg.A7)["verdict"], "escalate")


# ------------------------------------------------------------------ fix 6 (review F7a): country codes are not states
class TestFix6CountryCodesNotStates(unittest.TestCase):
    def test_berlin_de_is_not_delaware(self):
        self.assertFalse(eval_gate._is_us("Berlin, DE"))

    def test_bengaluru_in_is_not_indiana(self):
        # Corrected 2026-12-19 ~15:00 before the fix was run against it: the approved D-13 says an ISO-colliding code
        # ESCALATES rather than passing; the first draft of this test said "skip", contradicting D-13 (FRICTIONAL F10).
        self.assertFalse(eval_gate._is_us("Bengaluru, IN"))
        self.assertEqual(eval_gate.e_loc(["Bengaluru, IN"])["verdict"], "escalate")

    def test_boundary_us_state_codes_still_us(self):
        self.assertTrue(eval_gate._is_us("Austin, TX"))
        self.assertTrue(eval_gate._is_us("Wilmington, DE, United States"))


# ------------------------------------------------------------------ agent.py: the one entry point (FINAL-GATE D-1..D-6)
class FakeResp:
    def __init__(self, status, body):
        self.status, self.body = status, body


class TestAgentContract(unittest.TestCase):
    def setUp(self):
        self.src = tg.World()  # SYNTHETIC responses come from a World's raw files
        man = json.loads((self.src.root / self.src.manifest).read_text(encoding="utf-8"))
        self.responses = {r["url"]: (r["http_status"], (self.src.root / r["raw_file"]).read_bytes()) for r in man["requests"]}
        self.root = Path(tempfile.mkdtemp(prefix="final_agent_"))
        for rel in gate.CODE_FILES:  # test harness (added ~15:00, FRICTIONAL F10): the gate hashes these from root
            if (HERE / rel).exists():
                (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(HERE / rel, self.root / rel)
        self.calls = []

    def tearDown(self):
        self.src.cleanup()
        shutil.rmtree(self.root, ignore_errors=True)

    def transport(self, url, timeout):
        self.calls.append(url)
        st, body = self.responses.get(url, (404, b""))
        return FakeResp(st, body)

    def go(self, **kw):
        agent = _agent()
        kw.setdefault("transport", self.transport)
        kw.setdefault("now", T0)
        kw.setdefault("run_id", "t1")
        return agent, agent.run(self.root, **kw)

    def test_full_loop_stops_at_the_human_gate(self):
        agent, res = self.go()
        self.assertEqual(res["status"], "awaiting_human")
        self.assertEqual(res["exit"], 0)
        self.assertTrue((self.root / res["proposal"]).exists())
        self.assertEqual(list(self.root.glob("out/*RELEASED*")), [], "run never releases; only a human command can")

    def test_every_step_is_traced_and_the_run_recorded(self):
        agent, res = self.go()
        trace = (self.root / res["trace"]).read_text(encoding="utf-8").splitlines()
        steps = [json.loads(x)["step"] for x in trace]
        for s in ("fetch", "filter", "propose", "stop"):
            self.assertIn(s, steps)
        rec = json.loads((self.root / res["record"]).read_text(encoding="utf-8"))
        self.assertEqual(rec["status"], "awaiting_human")

    def test_budget_is_checked_before_each_request(self):
        agent, res = self.go(max_requests=2)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(res["status"], "budget_exhausted")
        self.assertEqual(res["exit"], 4)
        self.assertIsNone(res.get("proposal"), "an incomplete capture is never proposed")

    def test_off_allow_list_host_refused_before_sending(self):
        agent, res = self.go(plan=[("evil", "https://example.com/jobs")])
        self.assertEqual(self.calls, [])
        self.assertEqual(res["status"], "policy_refused")
        self.assertEqual(res["exit"], 6)

    def test_nothing_to_propose_is_a_designed_exit(self):
        self.responses = {u: (404, b"") for u in self.responses}
        agent, res = self.go()
        self.assertEqual(res["status"], "nothing_to_propose")
        self.assertEqual(res["exit"], 5)

    def test_pause_file_stops_before_any_request(self):
        (self.root / "PAUSE").write_text("paused", encoding="utf-8")
        agent, res = self.go()
        self.assertEqual(self.calls, [])
        self.assertEqual(res["status"], "paused")

    def test_stop_condition_is_not_a_model_claim(self):
        agent = _agent()
        src = (HERE / "agent.py").read_text(encoding="utf-8")
        self.assertNotIn("anthropic", src.lower(), "no model call decides when the loop ends (DRAFT D-4)")
        self.assertTrue(set(agent.TERMINAL) >= {"awaiting_human", "budget_exhausted", "policy_refused",
                                                "nothing_to_propose", "error", "paused"})
        self.assertGreater(agent.MAX_STEPS, 0)


if __name__ == "__main__":
    unittest.main()
