"""Reuse the actual-export synthetic harness; no alternate proof implementation."""
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
C=ROOT/"contracts"
V=C/"vendor/transfer-budget"
LOCK={"owner":"OpenRGD/worldactionmodels.org","source_commit":"0381bdae8f2f0e0b0ec0b6c69a7c86cd74f0ec05",
      "source_path":"contracts/transfer_budget.py","git_blob":"bb3aff94cda457bf23897defd94a13c4303536d7",
      "profile":"wam-transfer-budget-v1-candidate","status":"synthetic_candidate_only"}
assert json.loads((V/"lock.json").read_bytes())==LOCK
data=(V/"transfer_budget.py").read_bytes()
assert hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+bytes([0])+data).hexdigest()==LOCK["git_blob"]
sys.path[:0]=[str(C),str(V)]
import actual_export_conformance as fixtures
import resource_admission as gate
import transfer_budget as budget
assert Path(budget.__file__).resolve()==V/"transfer_budget.py"

class ResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.ActualExportTests.setUpClass()
        cls.addClassCleanup(fixtures.ActualExportTests.doClassCleanups)
    def setUp(self):
        self.case=fixtures.ActualExportTests()
        self.case.setUp()
        self.inputs={**self.case.inputs,"policy_raw":self.case.policy_raw,"evaluated_at":fixtures.NOW,
            "owner_statement_raw":self.case.owner,"owner_signature":self.case.osig,
            "reviewer_statement_raw":self.case.reviewer,"reviewer_signature":self.case.rsig}
    def denied(self,code,**kw):
        with patch.object(gate.engine,"review",side_effect=AssertionError("semantic verifier must not run")):
            with self.assertRaises(budget.BudgetError) as e:
                gate.review(**{**self.inputs,**kw})
        self.assertEqual(e.exception.code,code)
    def test_existing_receipt_identical(self):
        result,usage=gate.review(**self.inputs)
        self.assertEqual(result,self.case.invoke())
        self.assertEqual(usage["profile"],budget.PROFILE)
        self.assertEqual(usage["result"]["bytes"],len(gate.engine.raw(result)))
    def test_oversized_export_denied_before_engine(self):
        self.denied("RESOURCE_SLOT_EXPORT",export_raw=b" "*(budget.SLOT_LIMITS[4]+1))
    def test_aggregate_denied_before_engine(self):
        self.denied("RESOURCE_ENVELOPE_TOTAL",export_raw=b" "*budget.SLOT_LIMITS[4],
            record_raw=b" "*budget.SLOT_LIMITS[0],snapshot_raw=b" "*budget.SLOT_LIMITS[2])
    def test_deep_json_denied_before_engine(self):
        self.denied("RESOURCE_JSON_DEPTH",record_raw=b"["*33+b"0"+b"]"*33)
    def test_atom_flood_denied_before_engine(self):
        self.denied("RESOURCE_JSON_ATOM",record_raw=b"1"*65)
    def test_token_flood_denied_before_engine(self):
        self.denied("RESOURCE_JSON_TOKENS",record_raw=b"["+b"0,"*65536+b"0]")
    def test_oversized_policy_denied_before_engine(self):
        self.denied("RESOURCE_DISCLOSURE_BYTES",disclosure_policy_raw=b" "*(budget.MAX_DISCLOSURE_POLICY+1))
    def test_selection_denied_before_engine(self):
        self.denied("RESOURCE_SELECTION",case_id="x"*257)
    def test_result_limit(self):
        with patch.object(gate.engine,"review",return_value={"large":"x"*(budget.MAX_RESULT+1)}):
            with self.assertRaises(budget.BudgetError) as e:gate.review(**self.inputs)
        self.assertEqual(e.exception.code,"RESOURCE_RESULT_BYTES")
    def test_semantics_still_required(self):
        with self.assertRaises(gate.engine.IntegrationError) as e:
            gate.review(**{**self.inputs,"export_raw":self.inputs["export_raw"]+b" "})
        self.assertEqual(e.exception.code,"DISCLOSURE_EXPORT_PIN_MISMATCH")

if __name__=="__main__":
    unittest.main(verbosity=2)
