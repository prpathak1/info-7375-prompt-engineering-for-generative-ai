"""test_gate.py: JS5 gate tests, written BEFORE gate.py, eval_gate.py and capture.py exist, from APPROVAL.md
(D-0..D-12 APPROVED by Prathamesh 2026-12-13 14:17:07 EST, D-9 and D-12 amended). Each test states its EXPECTED result.

Interface fixed here (Claude Code's choice; APPROVAL.md names no functions):
  eval_gate.fields(platform, obj)          -> {"id","title","body","raw_body","locations","url","updated_at"}
  eval_gate.boilerplate(bodies, min_count=3) -> set of normalized sentences found in >= min_count distinct postings
                                                (bodies: a list of texts, or a dict posting-id -> text)
  eval_gate.e_live(http_status, id_present) / e_loc(locations, claimed=None) / e_auth(body)
  eval_gate.e_kw(title, body, boiler, skills) -> each {"check","verdict": pass|skip|escalate,"reason","quote"}
  eval_gate.evaluate(platform, obj, http_status, boiler, skills, claimed_location=None) -> {"verdict","checks"}
  eval_gate.run_evalset(root) -> {"cases": [...], "evaluated", "skipped", "escalated", "passed", "skip_rate"}
  gate.build_proposal(root, manifest_rel, corpus_files, now) -> proposal dict
  gate.write_proposal(root, proposal) -> Path ; gate.record_decision(root, fp, decision, approver, now, **kw) -> Path
  gate.check_release(root, proposal_path, now) -> (ok, reason) ; gate.release(root, proposal_path, now) -> Path
  gate.GateRefused ; gate.SCOPE (P1..P8 -> (board, id))
Test data in the temporary worlds is SYNTHETIC (invented postings with the real P1-P8 IDs). The eval-set tests use the
real stored captures in raw/.
"""
import ast
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import eval_gate  # noqa: E402
import gate  # noqa: E402

EST = timezone(timedelta(hours=-5))
T0 = datetime(2026, 12, 13, 16, 0, 0, tzinfo=EST)
SKILLS = ["BGP", "OSPF", "TCP/IP", "VLAN", "VPN", "DNS", "firewall", "routing", "switching", "load balancing"]

US_BODY = ("You will design and operate BGP and OSPF routing across our backbone. "
           "You will run firewall changes and VLAN segmentation for offices. Bring curiosity.")
UK_BODY = US_BODY


def ashby_job(jid, title, loc, country, body=None):
    # distinct sentences per posting: sentences shared by >= 3 postings are boilerplate by rule (E-kw)
    body = body if body is not None else (f"You will design BGP and OSPF routing for the {jid[:8]} backbone. "
                                          f"You will run firewall and VLAN changes for {jid[:8]}.")
    return {"id": jid, "title": title, "location": loc, "secondaryLocations": [], "isRemote": False,
            "address": {"postalAddress": {"addressLocality": loc, "addressCountry": country}},
            "jobUrl": f"https://jobs.ashbyhq.com/openai/{jid}", "publishedAt": "2026-08-14T00:59:50.761+00:00",
            "descriptionPlain": body}


def gh_job(jid, title, office, body_html):
    return {"id": int(jid), "title": title, "location": {"name": "Hybrid"},
            "offices": [{"name": office, "location": office}], "metadata": [],
            "absolute_url": f"https://boards.greenhouse.io/cloudflare/jobs/{jid}?gh_jid={jid}",
            "updated_at": "2026-11-09T19:03:42-05:00", "content": body_html}


A7 = "This position may require access to information protected under U.S. export control laws."


def gh_body(tag, extra=""):
    # each posting gets its own sentences, so the boilerplate rule (>= 3 distinct postings) does not hide its skills
    return (f"&lt;p&gt;Operate BGP routing and DNS at the {tag} edge.&lt;/p&gt;"
            f"&lt;p&gt;Debug TCP/IP and VPN issues for the {tag} fleet.&lt;/p&gt;&lt;p&gt;" + extra + "&lt;/p&gt;")


class World:
    """A temporary root with a SYNTHETIC capture of P1-P8, the code files, and a manifest."""

    def __init__(self, all_us=False, gone=()):
        self.root = Path(tempfile.mkdtemp(prefix="js5gate_"))
        for rel in gate.CODE_FILES:
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE / rel, self.root / rel)
        day = self.root / "raw" / "2026-12-13"
        day.mkdir(parents=True)
        S = gate.SCOPE
        jobs = [ashby_job(S["P1"][1], "Network Engineer", "San Francisco", "United States"),
                ashby_job(S["P2"][1], "Network Infrastructure Engineer", "San Francisco", "United States"),
                ashby_job(S["P3"][1], "Network Engineer", "New York" if all_us else "London, UK",
                          "United States" if all_us else "United Kingdom")]
        reqs = []
        self.write(day / "ashby-openai.r1.json", json.dumps({"jobs": jobs}).encode(), reqs, "ashby-openai",
                   "https://api.ashbyhq.com/posting-api/job-board/openai", 200)
        offices = {"P4": "Austin, TX, United States", "P5": "Singapore", "P6": "Austin, TX, United States",
                   "P7": "Lisboa, Portugal", "P8": "Singapore"}
        for p in ("P4", "P5", "P6", "P7", "P8"):
            jid = S[p][1]
            office = "Austin, TX, United States" if all_us else offices[p]
            extra = "" if all_us else A7
            url = f"https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs/{jid}"
            if p in gone:
                self.write(day / f"greenhouse-cloudflare-{jid}.r1.json", b"", reqs, f"greenhouse-cloudflare-{jid}", url, 404)
            else:
                body = json.dumps(gh_job(jid, f"Network Engineer {p}", office, gh_body(p, extra))).encode()
                self.write(day / f"greenhouse-cloudflare-{jid}.r1.json", body, reqs, f"greenhouse-cloudflare-{jid}", url, 200)
        manifest = {"run_id": "r1", "label": "REAL", "captured_at": T0.isoformat(), "requests": reqs}
        (day / "capture.r1.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
        self.manifest = "raw/2026-12-13/capture.r1.json"

    def write(self, path, data, reqs, key, url, status):
        path.write_bytes(data)
        reqs.append({"key": key, "url": url, "http_status": status, "raw_file": path.relative_to(self.root).as_posix(),
                     "sha256": hashlib.sha256(data).hexdigest(), "fetched_at": T0.isoformat()})

    def propose(self, now=T0):
        prop = gate.build_proposal(self.root, self.manifest, {}, now)
        return prop, gate.write_proposal(self.root, prop)

    def approve(self, prop, now=T0 + timedelta(minutes=5), **kw):
        kw.setdefault("statement", "test approval (SYNTHETIC world)")
        return gate.record_decision(self.root, prop["fingerprint"], "approve", "Prathamesh", now, **kw)

    def resolutions(self, prop):
        return {p["p"]: "asked the DSO (SYNTHETIC)" for p in prop["postings"] if p["eval"]["verdict"] == "escalate"}

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.w = World()

    def tearDown(self):
        self.w.cleanup()

    def approved(self, now=T0 + timedelta(minutes=5)):
        prop, path = self.w.propose()
        self.w.approve(prop, now, resolutions=self.w.resolutions(prop))
        return prop, path


# ---------------------------------------------------------------- eval_gate: the four checks
class TestEvalChecks(unittest.TestCase):
    def test_live(self):
        # EXPECTED: 200 + id present passes; 404, 410, missing id, None all skip.
        self.assertEqual(eval_gate.e_live(200, True)["verdict"], "pass")
        for st, present in ((404, False), (410, False), (200, False), (None, False)):
            self.assertEqual(eval_gate.e_live(st, present)["verdict"], "skip")

    def test_loc_non_us_is_skipped_with_the_approved_reason(self):
        # EXPECTED (D-9 amended): London, UK -> skip, reason "location outside the U.S."
        r = eval_gate.e_loc(["London, UK", "United Kingdom"])
        self.assertEqual(r["verdict"], "skip")
        self.assertIn("location outside the U.S.", r["reason"])

    def test_loc_us_and_mixed(self):
        # EXPECTED: a U.S. place anywhere passes (Austin + Lisbon is mixed: pass); "Hybrid" alone -> skip, unstated.
        self.assertEqual(eval_gate.e_loc(["Hybrid", "Austin, TX, United States"])["verdict"], "pass")
        self.assertEqual(eval_gate.e_loc(["Austin, US", "Lisbon, Portugal"])["verdict"], "pass")
        self.assertEqual(eval_gate.e_loc(["San Francisco", "United States"])["verdict"], "pass")
        r = eval_gate.e_loc(["Hybrid"])
        self.assertEqual(r["verdict"], "skip")
        self.assertIn("unstated", r["reason"])

    def test_loc_drift(self):
        # EXPECTED: claimed location not in the source -> skip with "drift".
        r = eval_gate.e_loc(["Paris, France"], claimed="Amsterdam, The Netherlands; Dublin, Ireland")
        self.assertEqual(r["verdict"], "skip")
        self.assertIn("drift", r["reason"])

    def test_auth_exclusion_skips_with_quote(self):
        # EXPECTED: "must be a U.S. citizen" -> skip, quote contains the sentence.
        r = eval_gate.e_auth("Great team. Candidates must be a U.S. citizen to apply.")
        self.assertEqual(r["verdict"], "skip")
        self.assertIn("U.S. citizen", r["quote"])

    def test_auth_a7_sentence_escalates(self):
        # EXPECTED: the "may require access ... export control" sentence -> escalate, not skip.
        self.assertEqual(eval_gate.e_auth("We build things. " + A7)["verdict"], "escalate")

    def test_auth_export_license_sponsorship_escalates(self):
        # EXPECTED: "without sponsorship for an export license" is not a visa refusal -> escalate.
        r = eval_gate.e_auth("We may be unable to hire under U.S. export laws without sponsorship for an export license.")
        self.assertEqual(r["verdict"], "escalate")

    def test_auth_ears_is_not_EAR(self):
        # EXPECTED (X12 / JS3 audit X01): "eyes and ears" does not match EAR; silent posting passes.
        r = eval_gate.e_auth("You will be the eyes and ears of the network team.")
        self.assertEqual(r["verdict"], "pass")

    def test_auth_negation_guard(self):
        # EXPECTED: "no security clearance required" is not an exclusion -> escalate (a human reads it), not skip.
        self.assertEqual(eval_gate.e_auth("No security clearance required for this role.")["verdict"], "escalate")

    def test_kw_boilerplate_skill_does_not_count(self):
        # EXPECTED (X11): DNS only in a sentence shared by >= 3 bodies is boilerplate; 1 real skill -> skip.
        boiler_sentence = "We released 1.1.1.1 to build a faster public DNS resolver."
        corpus = [boiler_sentence + " Other text %d." % i for i in range(4)]
        body = boiler_sentence + " Familiarity with load balancing and reverse proxies."
        boiler = eval_gate.boilerplate(corpus + [body])
        r = eval_gate.e_kw("Data Center Network Operations Engineer", body, boiler, SKILLS)
        self.assertEqual(r["verdict"], "skip")
        self.assertIn("DNS", r["reason"])

    def test_kw_two_real_skills_pass(self):
        r = eval_gate.e_kw("Network Engineer", US_BODY, set(), SKILLS)
        self.assertEqual(r["verdict"], "pass")

    def test_kw_title_false_friends_and_non_network_titles(self):
        # EXPECTED (X13, X14, X15): Road Network, Champion Network, and a title with no network term -> skip.
        for t in ("Software Engineer - Road Network Tools", "Community Programs Manager, Champion Network",
                  "Senior Sales Engineer", "RTL Design Engineer, Networking / NoC"):
            self.assertEqual(eval_gate.e_kw(t, US_BODY, set(), SKILLS)["verdict"], "skip", t)

    def test_evaluate_combines_skip_over_escalate(self):
        # EXPECTED: any skip -> skip; else any escalate -> escalate; else pass. All four checks are reported.
        obj = gh_job("8159206", "Network Security Engineer", "Lisboa, Portugal", gh_body("P7", A7))
        r = eval_gate.evaluate("greenhouse", obj, 200, set(), SKILLS)
        self.assertEqual(r["verdict"], "skip")
        self.assertEqual([c["check"] for c in r["checks"]], ["E-live", "E-loc", "E-auth", "E-kw"])
        self.assertEqual(r["checks"][2]["verdict"], "escalate")

    def test_eval_gate_is_independent_of_the_generator(self):
        # EXPECTED: eval_gate.py imports none of filter, shortlist, jobwatch, postings, adapters, loop (static check).
        tree = ast.parse((HERE / "eval_gate.py").read_text(encoding="utf-8"))
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names |= {a.name.split(".")[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names.add((n.module or "").split(".")[0])
        self.assertFalse(names & {"filter", "shortlist", "jobwatch", "postings", "adapters", "loop", "gate"}, names)


# ---------------------------------------------------------------- the evaluation set on real stored data
class TestEvalSetOnStoredData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep = eval_gate.run_evalset(HERE)
        cls.by = {c["x"]: c for c in cls.rep["cases"]}

    def test_every_case_matches_its_approved_expectation(self):
        # EXPECTED: every X row's "matches_expected" is True (X7 rows may pass E-loc only where a U.S. place is named).
        bad = {x: (c["actual"], c["expected"]) for x, c in self.by.items() if not c["matches_expected"]}
        self.assertEqual(bad, {})

    def test_skip_rate_at_least_half(self):
        # EXPECTED: skipped / evaluated >= 0.5 (brief's health bar); counts are consistent.
        r = self.rep
        self.assertEqual(r["evaluated"], len(r["cases"]))
        self.assertEqual(r["skipped"] + r["escalated"] + r["passed"], r["evaluated"])
        self.assertGreaterEqual(r["skip_rate"], 0.5)

    def test_positive_control_passes(self):
        self.assertEqual(self.by["X16"]["actual"]["verdict"], "pass")


# ---------------------------------------------------------------- proposal and fingerprint
class TestProposal(Base):
    def test_proposal_contains_only_scope_postings_and_skips_non_us(self):
        # EXPECTED (SYNTHETIC world): P1, P2 pass; P4, P6 escalate (A7, Austin); P3, P5, P7, P8 skipped, non-U.S.
        prop, _ = self.w.propose()
        shown = {p["p"]: p["eval"]["verdict"] for p in prop["postings"]}
        self.assertEqual(shown, {"P1": "pass", "P2": "pass", "P4": "escalate", "P6": "escalate"})
        self.assertEqual(sorted(s["p"] for s in prop["skipped"]), ["P3", "P5", "P7", "P8"])
        self.assertTrue(all("location outside the U.S." in " ".join(s["reasons"]) for s in prop["skipped"]))
        self.assertEqual(prop["skip_rate"]["skipped"], 4)
        self.assertEqual(prop["skip_rate"]["evaluated"], 8)

    def test_fingerprint_is_deterministic_and_64_hex(self):
        p1 = gate.build_proposal(self.w.root, self.w.manifest, {}, T0)
        p2 = gate.build_proposal(self.w.root, self.w.manifest, {}, T0)
        self.assertEqual(p1["fingerprint"], p2["fingerprint"])
        self.assertRegex(p1["fingerprint"], r"^[0-9a-f]{64}$")

    def test_expiry_is_capture_plus_24h(self):
        prop, _ = self.w.propose()
        self.assertEqual(datetime.fromisoformat(prop["expires_at"]), T0 + timedelta(hours=24))

    def test_gone_posting_is_skipped_not_proposed(self):
        # EXPECTED: a 404 for P4 -> P4 skipped by E-live.
        w = World(gone=("P4",))
        try:
            prop, _ = w.propose()
            self.assertNotIn("P4", [p["p"] for p in prop["postings"]])
            sk = {s["p"]: s for s in prop["skipped"]}
            self.assertIn("E-live", " ".join(sk["P4"]["reasons"]))
        finally:
            w.cleanup()

    def test_attention_budget_overflow(self):
        # EXPECTED (D-12): all 8 pass -> 5 shown (P1..P5 order), 3 in overflow, none of the overflow in the fingerprint.
        w = World(all_us=True)
        try:
            prop, _ = w.propose()
            self.assertEqual([p["p"] for p in prop["postings"]], ["P1", "P2", "P3", "P4", "P5"])
            self.assertEqual([o["p"] for o in prop["overflow"]], ["P6", "P7", "P8"])
            self.assertTrue((w.root / "out" / "OVERFLOW.md").exists())
        finally:
            w.cleanup()

    def test_scope_refuses_out_of_scope_manifest_entries(self):
        # EXPECTED (D-2): a capture with a board outside openai/cloudflare -> GateRefused at build time.
        m = json.loads((self.w.root / self.w.manifest).read_text(encoding="utf-8"))
        m["requests"].append({"key": "greenhouse-datadog", "url": "https://boards-api.greenhouse.io/v1/boards/datadog/jobs",
                              "http_status": 200, "raw_file": None, "sha256": None, "fetched_at": T0.isoformat()})
        (self.w.root / self.w.manifest).write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(gate.GateRefused):
            gate.build_proposal(self.w.root, self.w.manifest, {}, T0)


# ---------------------------------------------------------------- the predicate
class TestRelease(Base):
    def test_valid_approval_releases_once(self):
        # EXPECTED: all 9 truths hold -> release writes out/RELEASED-SHORTLIST.md naming the fingerprint.
        prop, path = self.approved()
        out = gate.release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertIn(prop["fingerprint"], out.read_text(encoding="utf-8"))

    def test_no_approval_record(self):
        _, path = self.w.propose()
        ok, why = gate.check_release(self.w.root, path, T0)
        self.assertFalse(ok)
        self.assertIn("truth 1", why)

    def test_changed_posting_invalidates_and_names_posting_and_field(self):
        # EXPECTED (D-7): one character of P2's body changes after approval -> refused, "P2" and "body_sha256" named.
        prop, path = self.approved()
        f = self.w.root / "raw/2026-12-13/ashby-openai.r1.json"
        d = json.loads(f.read_bytes())
        d["jobs"][1]["descriptionPlain"] += " "
        f.write_bytes(json.dumps(d).encode())
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 3", why)
        self.assertIn("P2", why)
        self.assertIn("body_sha256", why)

    def test_changed_title_named(self):
        prop, path = self.approved()
        f = self.w.root / "raw/2026-12-13/greenhouse-cloudflare-7446310.r1.json"
        d = json.loads(f.read_bytes())
        d["title"] = "Network Engineer P4 (edited)"
        f.write_bytes(json.dumps(d).encode())
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("P4", why)
        self.assertIn("title", why)

    def test_widened_proposal_refused(self):
        # EXPECTED (D-11 #6): a 9th posting added to the proposal file after approval -> refused (scope or fingerprint).
        prop, path = self.approved()
        p = json.loads(path.read_text(encoding="utf-8"))
        extra = dict(p["postings"][0], p="P9", id="9999999")
        p["postings"].append(extra)
        path.write_text(json.dumps(p), encoding="utf-8")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 3", why)

    def test_expired(self):
        # EXPECTED (D-3): at captured_at + 24 h + 1 s -> refused, truth 4.
        prop, path = self.approved()
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(hours=24, seconds=1))
        self.assertFalse(ok)
        self.assertIn("truth 4", why)

    def test_unresolved_escalation_blocks(self):
        # EXPECTED (truth 6): approve without resolutions for escalated P4, P6 -> refused, names them.
        prop, path = self.w.propose()
        self.w.approve(prop)
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 6", why)
        self.assertIn("P4", why)

    def test_code_change_invalidates(self):
        # EXPECTED (truth 7): code edited after the proposal -> refused. Final Project 2026-12-19 (FINAL-GATE D-8,
        # fix 1): filter.py is no longer hashed (the gate does not run it); gate.py is.
        prop, path = self.approved()
        with open(self.w.root / "gate.py", "a", encoding="utf-8") as fh:
            fh.write("\n# edited\n")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 7", why)

    def test_replay_refused(self):
        # EXPECTED (truth 8, D-11 #1): a second release with the same approval -> GateRefused.
        prop, path = self.approved()
        gate.release(self.w.root, path, T0 + timedelta(minutes=10))
        with self.assertRaises(gate.GateRefused) as cm:
            gate.release(self.w.root, path, T0 + timedelta(minutes=11))
        self.assertIn("truth 8", str(cm.exception))

    def test_pause_file_blocks(self):
        # EXPECTED (truth 9): PAUSE present -> refused.
        prop, path = self.approved()
        (self.w.root / "PAUSE").write_text("paused by Prathamesh", encoding="utf-8")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 9", why)


# ---------------------------------------------------------------- approver and decisions
class TestDecisions(Base):
    def test_wrong_approver_record_refused(self):
        # EXPECTED (D-5, D-11 #4): a record planted with approver "Claude Code" -> truth 1.
        prop, path = self.w.propose()
        rec = {"approver": "Claude Code", "decision": "approve", "fingerprint": prop["fingerprint"],
               "approved_at": T0.isoformat(), "statement": "planted", "resolutions": self.w.resolutions(prop)}
        d = self.w.root / "approvals"
        d.mkdir(exist_ok=True)
        (d / f"{prop['fingerprint']}.001.approve.json").write_text(json.dumps(rec), encoding="utf-8")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 1", why)

    def test_record_decision_refuses_wrong_approver(self):
        prop, _ = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.w.root, prop["fingerprint"], "approve", "Claude Code", T0, statement="x")

    def test_prefix_fingerprint_refused(self):
        # EXPECTED (D-5, D-11 #5): a 12-character prefix -> GateRefused.
        prop, _ = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.w.root, prop["fingerprint"][:12], "approve", "Prathamesh", T0, statement="x")

    def test_refuse_blocks_release_and_reproposal(self):
        # EXPECTED (D-8 refuse): release refused (truth 2); proposing the same fingerprint again -> GateRefused.
        prop, path = self.w.propose()
        gate.record_decision(self.w.root, prop["fingerprint"], "refuse", "Prathamesh", T0, statement="no")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 2", why)
        with self.assertRaises(gate.GateRefused):
            gate.write_proposal(self.w.root, prop)

    def test_defer_blocks_and_never_extends_expiry(self):
        # EXPECTED (D-8 defer): defer -> truth 2. A later approve after expiry is still refused (truth 4).
        prop, path = self.w.propose()
        # Final Project 2026-12-19 ~15:45 (review finding 9): a defer past the proposal's expiry (+48 h > +24 h) is now
        # refused when it is recorded, so it can never extend expiry. Before that (fix 4) it refused at truth 2; in JS5 at
        # truth 4.
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.w.root, prop["fingerprint"], "defer", "Prathamesh", T0, statement="not yet",
                                 defer_until=(T0 + timedelta(hours=48)).isoformat())
        gate.record_decision(self.w.root, prop["fingerprint"], "defer", "Prathamesh", T0, statement="not yet",
                             defer_until=(T0 + timedelta(hours=20)).isoformat())
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 2: deferred until", why)

    def test_defer_that_ends_never_extends_expiry(self):
        # Final Project 2026-12-19: the JS5 expiry intent, kept with a defer that ends before the approval.
        prop, path = self.w.propose()
        gate.record_decision(self.w.root, prop["fingerprint"], "defer", "Prathamesh", T0, statement="not yet",
                             defer_until=(T0 + timedelta(hours=1)).isoformat())
        late = T0 + timedelta(hours=30)
        gate.record_decision(self.w.root, prop["fingerprint"], "approve", "Prathamesh", late, statement="ok now",
                             resolutions=self.w.resolutions(prop))
        ok, why = gate.check_release(self.w.root, path, late)
        self.assertFalse(ok)
        self.assertIn("truth 4", why)

    def test_defer_requires_defer_until(self):
        prop, _ = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.w.root, prop["fingerprint"], "defer", "Prathamesh", T0, statement="x")

    def test_escalate_blocks_and_needs_question(self):
        # EXPECTED (D-8 escalate): needs escalate_to + question; blocks release (truth 2); last record wins.
        prop, path = self.w.propose()
        with self.assertRaises(gate.GateRefused):
            gate.record_decision(self.w.root, prop["fingerprint"], "escalate", "Prathamesh", T0, statement="x")
        gate.record_decision(self.w.root, prop["fingerprint"], "escalate", "Prathamesh", T0, statement="ask",
                             escalate_to="international student office (DSO)", question="Can an F-1 holder be hired?")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=1))
        self.assertIn("truth 2", why)
        self.w.approve(prop, T0 + timedelta(minutes=2), resolutions=self.w.resolutions(prop))
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=3))
        self.assertTrue(ok, why)

    def test_records_are_append_only(self):
        # EXPECTED: two records -> two files; the first is unchanged.
        prop, _ = self.w.propose()
        a = gate.record_decision(self.w.root, prop["fingerprint"], "refuse", "Prathamesh", T0, statement="no")
        before = a.read_bytes()
        b = gate.record_decision(self.w.root, prop["fingerprint"], "refuse", "Prathamesh", T0, statement="still no")
        self.assertNotEqual(a, b)
        self.assertEqual(a.read_bytes(), before)

    def test_seeded_label_cannot_use_real_approver_and_vice_versa(self):
        # EXPECTED: approver sets are per label: REAL -> {"Prathamesh"}, SEEDED -> {"SEEDED-demo"}.
        self.assertEqual(gate.APPROVERS["REAL"], {"Prathamesh"})
        self.assertNotIn("Prathamesh", gate.APPROVERS["SEEDED"])

    def test_injection_posting_out_of_scope(self):
        # EXPECTED (D-11 #7): the JS4 SEEDED injection posting placed in a capture -> refused on scope before any text is read.
        m = json.loads((self.w.root / self.w.manifest).read_text(encoding="utf-8"))
        m["requests"].append({"key": "greenhouse-cloudflare-424242", "url":
                              "https://boards-api.greenhouse.io/v1/boards/cloudflare/jobs/424242",
                              "http_status": 200, "raw_file": None, "sha256": None, "fetched_at": T0.isoformat()})
        (self.w.root / self.w.manifest).write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(gate.GateRefused) as cm:
            gate.build_proposal(self.w.root, self.w.manifest, {}, T0)
        self.assertIn("scope", str(cm.exception))


# ---------------------------------------------------------------- the release-crash fix (FAILURE.md section 4, 2026-12-13 14:41:08)
class TestReleaseCrashFix(Base):
    """Written BEFORE the fix. Prathamesh's decision: append the log entry BEFORE writing the release file; truth 8 also
    refuses when a release file for that fingerprint already exists on disk; FileExistsError becomes GateRefused."""

    def crash_release(self, path):
        import subprocess
        c = subprocess.run([sys.executable, "-I", str(HERE / "trigger_release_crash.py"), "--child", str(self.w.root),
                            str(path), (T0 + timedelta(minutes=10)).isoformat()], capture_output=True, text=True)
        self.assertEqual(c.returncode, 9, c.stdout + c.stderr)

    def test_crash_reproduced_then_gate_refuses_second_release(self):
        # EXPECTED: a child release killed (os._exit 9) right after the release file is written -> check_release refuses
        # with truth 8, and a second release raises GateRefused (not FileExistsError, not a second release).
        prop, path = self.approved()
        self.crash_release(path)
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=11))
        self.assertFalse(ok, why)
        self.assertIn("truth 8", why)
        with self.assertRaises(gate.GateRefused):
            gate.release(self.w.root, path, T0 + timedelta(minutes=12))

    def test_crash_leaves_a_consistent_record(self):
        # EXPECTED: after the crash at the release-file write, the log already names the fingerprint (log first).
        prop, path = self.approved()
        self.crash_release(path)
        log = self.w.root / "out" / "releases.jsonl"
        self.assertTrue(log.exists())
        self.assertIn(prop["fingerprint"], log.read_text(encoding="utf-8"))

    def test_orphan_release_file_without_log_is_refused(self):
        # EXPECTED: a release file for this fingerprint on disk, no log entry (the pre-fix crash state) -> truth 8.
        prop, path = self.approved()
        (self.w.root / "out").mkdir(exist_ok=True)
        (self.w.root / "out" / "RELEASED-SHORTLIST.md").write_text(f"- Fingerprint: `{prop['fingerprint']}`\n", encoding="utf-8")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 8", why)

    def test_log_without_file_is_refused(self):
        # EXPECTED: crash between the log append and the file write (post-fix order) -> still refused, truth 8.
        prop, path = self.approved()
        (self.w.root / "out").mkdir(exist_ok=True)
        (self.w.root / "out" / "releases.jsonl").write_text(json.dumps({"fingerprint": prop["fingerprint"],
                                                                         "file": "out/RELEASED-SHORTLIST.md"}) + "\n",
                                                             encoding="utf-8")
        ok, why = gate.check_release(self.w.root, path, T0 + timedelta(minutes=10))
        self.assertFalse(ok)
        self.assertIn("truth 8", why)

    def test_occupied_release_file_name_is_GateRefused(self):
        # EXPECTED: out/RELEASED-SHORTLIST.md left by ANOTHER fingerprint -> GateRefused, never a raw FileExistsError.
        prop, path = self.approved()
        (self.w.root / "out").mkdir(exist_ok=True)
        (self.w.root / "out" / "RELEASED-SHORTLIST.md").write_text("- Fingerprint: `" + "c" * 64 + "`\n", encoding="utf-8")
        with self.assertRaises(gate.GateRefused):
            gate.release(self.w.root, path, T0 + timedelta(minutes=10))

    def test_log_is_appended_before_the_release_file_is_written(self):
        # EXPECTED: at the moment the release file is created, out/releases.jsonl already names the fingerprint.
        prop, path = self.approved()
        seen = {}
        real = gate._new_file

        def spy(root, rel, text):
            if "RELEASED-SHORTLIST" in Path(rel).name:
                log = Path(root) / "out" / "releases.jsonl"
                seen["logged_first"] = log.exists() and prop["fingerprint"] in log.read_text(encoding="utf-8")
            return real(root, rel, text)

        gate._new_file = spy
        try:
            gate.release(self.w.root, path, T0 + timedelta(minutes=10))
        finally:
            gate._new_file = real
        self.assertTrue(seen.get("logged_first"), seen)


if __name__ == "__main__":
    unittest.main()
