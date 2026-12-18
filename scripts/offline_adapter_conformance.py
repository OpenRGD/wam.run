"""Consumer-only mock conformance using the existing public fixtures, pins and signing harness."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "lab/offline_adapter"
# Reuse existing fixture setup, owner/budget pin validation, and synthetic Ed25519 keys.
import resource_admission_conformance as baseline
import actual_export_conformance as fixtures
sys.path.insert(0, str(LAB))
import conformance as lab
import mock_adapter
import transfer_budget as budget
import actual_export_trust as engine
import documentary_trust_lab as trust

raw = engine.raw

class OfflineAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.ActualExportTests.setUpClass()
        cls.addClassCleanup(fixtures.ActualExportTests.doClassCleanups)

    def setUp(self):
        self.harness = fixtures.ActualExportTests()
        self.harness.setUp()
        self.protocol = lab.PROTOCOL.read_bytes()
        self.pins = lab.local_selection()
        self.run_id = "fixture:offline-adapter"
        self.package("complete")

    def package(self, scenario, seed=7, decision="accept"):
        self.stimulus = raw({"scenario":scenario,"seed":seed,"values":[2,-3,4,1]})
        self.stimulus_pin = trust.sha(self.stimulus)
        # Independent selection from the existing public fixture before accepting a record.
        self.harness.inputs = fixtures.fixture()
        ctx = trust.load(self.harness.inputs["context_raw"])
        ctx["adapter_revisions"] = [self.pins["expected_adapter_revision"]]
        ctx["protocol_revisions"] = [self.pins["expected_protocol_revision"]]
        self.harness.inputs["context_raw"] = raw(ctx)
        self.harness.inputs["expected_context_digest"] = trust.sha(raw(ctx))
        record, self.trace = lab.project(protocol_raw=self.protocol, stimulus_raw=self.stimulus,
            expected_stimulus_digest=self.stimulus_pin, expected_run_id=self.run_id, **self.pins,
            expected_ref_raw=self.harness.inputs["expected_ref_raw"],
            context_raw=self.harness.inputs["context_raw"],
            expected_context_digest=self.harness.inputs["expected_context_digest"])
        self.harness.inputs["record_raw"] = raw(record)
        self.harness.prepare_signed(decision)

    def inputs(self):
        h = self.harness
        return {**h.inputs,"policy_raw":h.policy_raw,"evaluated_at":fixtures.NOW,
                "owner_statement_raw":h.owner,"owner_signature":h.osig,
                "reviewer_statement_raw":h.reviewer,"reviewer_signature":h.rsig}

    def invoke(self, **changes):
        args = {"protocol_raw":self.protocol,"stimulus_raw":self.stimulus,"trace_raw":self.trace,
                "expected_stimulus_digest":self.stimulus_pin,"expected_run_id":self.run_id,
                **self.pins,**self.inputs()}
        args.update(changes)
        return lab.review_fixture(**args)

    def modify_record(self, edit):
        r = trust.load(self.harness.inputs["record_raw"])
        edit(r)
        self.harness.inputs["record_raw"] = raw(r)
        self.harness.prepare_signed()

    def denies(self, code, error=lab.ConformanceError, **changes):
        with self.assertRaises(error) as e:
            self.invoke(**changes)
        self.assertEqual(e.exception.code,code)

    def test_completed_fixed_arithmetic_and_documentary_receipt(self):
        receipt, local = self.invoke()
        trace = trust.load(self.trace)
        record = trust.load(self.harness.inputs["record_raw"])
        self.assertEqual(trace["checksum"],19)  # independently fixed: 7+2-6+12+4
        self.assertEqual(trace["steps_completed"],4)
        self.assertEqual(record["measurements"][0]["value"],"4")
        self.assertEqual(record["evidence_digests"],[trust.sha(self.stimulus),trust.sha(self.trace)])
        self.assertEqual(local["trace_sha256"],trust.sha(self.trace))
        self.assertEqual(receipt,self.harness.invoke())
        self.assertEqual(receipt["stages"]["binding"]["outcome"],"completed")
        self.assertEqual(receipt["documentary_review"],"accepted_in_fixture")
        for k in engine.AUTH_FLAGS:
            self.assertIs(receipt[k],False)
            self.assertIs(local[k],False)
        for a in receipt["stages"]["binding"]["artifact_comparisons"]:
            self.assertEqual(a["use_state"],"not_used")
            self.assertEqual(a["comparison"],"not_checked")
        self.assertEqual(local["eligibility"],"unknown")

    def test_scripted_negative_and_unknown_cases(self):
        for scenario, outcome, steps in (("fail","failed",0),("timeout","timeout",1),
                                         ("abort","aborted",2),("unknown","unknown",None)):
            with self.subTest(scenario=scenario):
                self.package(scenario)
                receipt, local = self.invoke()
                trace = trust.load(self.trace)
                record = trust.load(self.harness.inputs["record_raw"])
                self.assertEqual(trace["steps_completed"],steps)
                self.assertIsNone(trace["checksum"])
                self.assertEqual(record["measurements"][0]["value"],None if steps is None else str(steps))
                self.assertEqual(receipt["stages"]["binding"]["outcome"],outcome)
                self.assertEqual(local["outcome"],outcome)
                self.assertEqual(local["documentary_review"],"accepted_in_fixture")
                self.assertIs(local["execution_authorized"],False)

    def test_deterministic_replay_and_seed_change(self):
        first = self.trace
        a, b = self.invoke()
        c, d = self.invoke()
        self.assertEqual((a,b),(c,d))
        self.package("complete",seed=8)
        self.assertNotEqual(first,self.trace)
        self.assertEqual(trust.load(self.trace)["checksum"],20)
        self.invoke()

    def test_trace_tamper_missing_and_coordinated_resign(self):
        self.denies("MOCK_TRACE_REQUIRED",trace_raw=None)
        self.denies("MOCK_TRACE_REPLAY_MISMATCH",trace_raw=self.trace+b"\n")
        forged = trust.load(self.trace)
        forged["checksum"]=999
        bad = raw(forged)
        def edit(r):
            r["evidence_digests"][1]=trust.sha(bad)
            r["measurements"][0]["evidence_digest"]=trust.sha(bad)
        self.modify_record(edit)
        self.assertEqual(self.harness.invoke()["documentary_review"],"accepted_in_fixture")
        self.denies("MOCK_TRACE_REPLAY_MISMATCH",trace_raw=bad)

    def test_signed_record_seed_and_environment_mismatch(self):
        self.modify_record(lambda r:r.update(seed=8))
        self.denies("MOCK_RECORD_SEED_MISMATCH")
        self.package("complete")
        self.modify_record(lambda r:r["environment"].update(precision="fp16"))
        self.denies("MOCK_RECORD_ENVIRONMENT_MISMATCH")

    def test_signed_record_protocol_adapter_and_run_id(self):
        # Binder intentionally allows unknown revisions; this particular protocol requires both.
        self.modify_record(lambda r:r.update(adapter_revision=None))
        self.denies("MOCK_RECORD_ADAPTER_REVISION_MISMATCH")
        self.package("complete")
        self.modify_record(lambda r:r.update(protocol_revision=None))
        self.denies("MOCK_RECORD_PROTOCOL_REVISION_MISMATCH")
        self.package("complete")
        self.modify_record(lambda r:r.update(run_id="fixture:other-attempt"))
        self.denies("MOCK_RECORD_RUN_ID_MISMATCH")

    def test_signed_measurement_and_unknown_not_zero(self):
        self.package("unknown")
        self.modify_record(lambda r:r["measurements"][0].update(value="0"))
        self.denies("MOCK_RECORD_MEASUREMENTS_MISMATCH")
        self.package("complete")
        self.modify_record(lambda r:r["measurements"][0].update(unit="ms"))
        self.denies("MOCK_RECORD_MEASUREMENTS_MISMATCH")

    def test_signed_outcome_and_evidence_set_mismatch(self):
        self.modify_record(lambda r:r.update(outcome="failed",outcome_detail="Invented"))
        self.denies("MOCK_RECORD_OUTCOME_MISMATCH")
        self.package("complete")
        self.modify_record(lambda r:r["evidence_digests"].append(fixtures.d("f")))
        self.denies("MOCK_RECORD_EVIDENCE_DIGESTS_MISMATCH")

    def test_signed_artifact_use_claim_not_supported(self):
        self.modify_record(lambda r:r["artifacts"][0].update(use_state="used"))
        self.denies("MOCK_RECORD_ARTIFACTS_MISMATCH")

    def test_external_pins_and_local_protocol_not_self_repinned(self):
        self.denies("MOCK_STIMULUS_PIN_MISMATCH",stimulus_raw=self.stimulus+b"\n")
        protocol=self.protocol+b"\n"
        self.denies("MOCK_PROTOCOL_PIN_MISMATCH",protocol_raw=protocol,
                    expected_protocol_revision=trust.sha(protocol))
        self.denies("MOCK_ADAPTER_PIN_MISMATCH",expected_adapter_revision=fixtures.d("0"))
        # A new caller-selected input is not the previous fixture: even when re-pinned,
        # its recomputed trace cannot agree with the submitted signed evidence.
        stimulus=raw({"scenario":"complete","seed":8,"values":[2,-3,4,1]})
        self.denies("MOCK_TRACE_REPLAY_MISMATCH",stimulus_raw=stimulus,expected_stimulus_digest=trust.sha(stimulus))

    def test_budget_denies_before_mock_or_semantic_engine(self):
        with patch.object(engine,"review",side_effect=AssertionError("semantic review must not run")), \
             patch.object(mock_adapter,"execute",side_effect=AssertionError("mock must not run")):
            self.denies("RESOURCE_INPUT_BYTES",error=budget.BudgetError,trace_raw=b" "*(budget.MAX_INPUTS+1))
            self.denies("RESOURCE_JSON_DEPTH",error=budget.BudgetError,trace_raw=b"["*33+b"0"+b"]"*33)
            self.denies("RESOURCE_SLOT_RECORD",error=budget.BudgetError,
                        record_raw=b" "*(budget.SLOT_LIMITS[0]+1))
            self.denies("RESOURCE_INPUT_BYTES",error=budget.BudgetError,
                        stimulus_raw=b" "*(budget.MAX_INPUTS//2),trace_raw=b" "*(budget.MAX_INPUTS//2))

    def test_invalid_signature_never_runs_mock(self):
        sig=self.harness.osig
        with patch.object(mock_adapter,"execute",side_effect=AssertionError("mock must not run")):
            self.denies("SIGNATURE_INVALID",error=engine.IntegrationError,owner_signature=bytes([sig[0]^1])+sig[1:])

    def test_missing_and_negative_review_remain_distinct(self):
        self.package("complete",decision="reject")
        receipt, local=self.invoke()
        self.assertEqual(receipt["documentary_review"],"rejected_in_fixture")
        self.assertEqual(local["documentary_review"],"rejected_in_fixture")
        self.assertIs(local["execution_authorized"],False)
        receipt, local=self.invoke(reviewer_statement_raw=None,reviewer_signature=None)
        self.assertEqual(local["documentary_review"],"missing")
        self.assertIs(local["owner_export_accepted"],False)

    def test_pure_mock_input_bounds_and_no_dynamic_scenario(self):
        p=trust.load(self.protocol)
        for stimulus, code in (
            ({"scenario":"real","seed":7,"values":[2,-3,4,1]},"MOCK_SCENARIO_UNKNOWN"),
            ({"scenario":"complete","seed":True,"values":[2,-3,4,1]},"MOCK_SEED_INVALID"),
            ({"scenario":"complete","seed":65536,"values":[2,-3,4,1]},"MOCK_SEED_INVALID"),
            ({"scenario":"complete","seed":7,"values":[2,-3,4,17]},"MOCK_VALUES_INVALID"),
            ({"scenario":"complete","seed":7,"values":[2,-3,4]},"MOCK_VALUES_INVALID"),
            ({"scenario":"complete","seed":7,"values":[2,True,4,1]},"MOCK_VALUES_INVALID"),
            ({"scenario":"complete","seed":7,"values":[2,-3,4,1],"command":"run"},"MOCK_STIMULUS_SHAPE")):
            with self.subTest(code=code):
                with self.assertRaises(mock_adapter.MockError) as e:
                    mock_adapter.execute(stimulus,p)
                self.assertEqual(e.exception.code,code)

    def test_fixture_files_not_shipped_in_static_dist(self):
        dist=ROOT/"dist"
        self.assertTrue(dist.is_dir())
        for p in dist.rglob("*"):
            self.assertFalse(p.name in ("protocol-fixture.json","mock_adapter.py","conformance.py") or p.suffix==".py")
        evidence = (dist / "evidence/index.html").read_text(encoding="utf-8")
        self.assertIn("No public run evidence has been published", evidence)
        self.assertIn('<meta name="robots" content="noindex,follow">', evidence)

if __name__=="__main__":
    unittest.main(verbosity=2)
