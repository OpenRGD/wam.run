"""Local Ed25519 conformance, generated ephemeral synthetic keys only."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "contracts"))
from documentary_trust_lab import (review_synthetic_export, TrustError, sha, DOMAIN, SPKI_PREFIX,
                                   PROFILE, POLICY, EXPORT, CLASS)
from model_ref_resolver import resolve_model_ref
from run_evidence_binding import bind_documentary

def raw(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")

def d(ch):
    return "sha256:" + ch * 64

class TrustTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="wam-test-ephemeral-")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        cls.openssl = shutil.which("openssl")
        if cls.openssl is None:
            raise RuntimeError("OpenSSL with Ed25519 is required for this synthetic lab")
        cls.keys = {}
        for label in ("owner", "reviewer", "rotated"):
            priv = cls.root / (label + ".pem")
            subprocess.run([cls.openssl, "genpkey", "-algorithm", "ED25519", "-out", str(priv)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            der = subprocess.check_output([cls.openssl, "pkey", "-in", str(priv), "-pubout", "-outform", "DER"], timeout=5)
            if len(der) != 44 or der[:12] != SPKI_PREFIX:
                raise RuntimeError("Expected fixed Ed25519 SPKI")
            cls.keys[label] = (priv, der[12:].hex(), sha(der))

    def sign(self, obj, label):
        message = raw(obj) if type(obj) is not bytes else obj
        path = self.root / "message"
        out = self.root / "signature"
        path.write_bytes(DOMAIN + message)
        subprocess.run([self.openssl, "pkeyutl", "-sign", "-inkey", str(self.keys[label][0]),
                        "-rawin", "-in", str(path), "-out", str(out)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        return out.read_bytes()

    def key(self, label, role, principal):
        _, public, key_id = self.keys[label]
        return {"key_id":key_id,"public_key_hex":public,"principal":principal,"role":role,
                "model_ids":["wam:fixture-alpha"],"valid_from":"2026-01-01T00:00:00Z",
                "valid_until":"2027-01-01T00:00:00Z","revoked":False}

    def setUp(self):
        self.snapshot = (ROOT / "contracts/vendor/snapshot-fixture.json").read_bytes()
        self.ref = {"model_id":"wam:fixture-alpha","registry_revision":json.loads(self.snapshot)["registry_revision"],
                    "canonical_url":"https://worldactionmodels.org/models/fixture-alpha/"}
        self.model = resolve_model_ref(raw(self.ref), self.snapshot)
        self.context = {"profile":"wam-run-binding-context-v1-candidate","record_class":CLASS,
                        "model":self.model,"artifacts":[],"adapter_revisions":[],"protocol_revisions":[]}
        self.export = {"profile":EXPORT,"record_class":CLASS,"model":self.model,
                       "label":"synthetic-placeholder-not-owner-export"}
        self.policy = {"profile":POLICY,"record_class":CLASS,"valid_from":"2026-01-01T00:00:00Z",
                       "valid_until":"2027-01-01T00:00:00Z","keys":[
                           self.key("owner","owner_exporter","fixture:owner"),
                           self.key("reviewer","consumer_reviewer","fixture:reviewer")]}
        self.now = "2026-07-01T00:00:00Z"
        self.pin_policy = sha(raw(self.policy))
        self.pin_context = sha(raw(self.context))
        self.owner = self.statement("owner","owner_exporter","attest")
        self.reviewer = self.statement("reviewer","consumer_reviewer","accept",sha(raw(self.owner)))

    def statement(self, label, role, decision, parent=None):
        return {"profile":PROFILE,"record_class":CLASS,"role":role,"decision":decision,
                "key_id":self.keys[label][2],"policy_digest":self.pin_policy,"export_digest":sha(raw(self.export)),
                "context_digest":self.pin_context,"model":copy.deepcopy(self.model),"owner_statement_digest":parent,
                "declared_at":None,"source_locator":"fixture:synthetic-statement"}

    def reset_policy_fixture(self):
        # A new external policy pin is selected explicitly by the test harness, never by the verifier.
        self.pin_policy = sha(raw(self.policy))
        self.owner = self.statement("owner","owner_exporter","attest")
        self.reviewer = self.statement("reviewer","consumer_reviewer","accept",sha(raw(self.owner)))

    def invoke(self, **kw):
        args = dict(export_raw=raw(self.export),snapshot_raw=self.snapshot,expected_ref_raw=raw(self.ref),
                    context_raw=raw(self.context),expected_context_digest=self.pin_context,
                    policy_raw=raw(self.policy),expected_policy_digest=self.pin_policy,evaluated_at=self.now,
                    owner_statement_raw=raw(self.owner),owner_signature=self.sign(self.owner,"owner"),
                    reviewer_statement_raw=raw(self.reviewer),reviewer_signature=self.sign(self.reviewer,"reviewer"))
        args.update(kw)
        return review_synthetic_export(**args)

    def denies(self, code, **kw):
        with self.assertRaises(TrustError) as caught:
            self.invoke(**kw)
        self.assertEqual(caught.exception.code,code)

    def assert_no_authority(self, receipt):
        for key in ("owner_export_accepted","owner_membership_verified","artifact_bytes_verified",
                    "source_authenticated","execution_authorized","evaluation_import_authorized"):
            self.assertIs(receipt[key],False)
        self.assertEqual(receipt["eligibility"],"unknown")
        self.assertEqual(receipt["authenticity"],"not_established")
        self.assertEqual(receipt["authority"],"synthetic_policy_only")
        self.assertEqual(receipt["policy_freshness"],"not_established")
        self.assertEqual(receipt["evaluation_time_trust"],"not_established")

    def test_two_signatures_never_grant_real_authority(self):
        r=self.invoke()
        self.assertEqual(r["documentary_review"],"accepted_in_fixture")
        self.assertIs(r["owner_signature_valid"],True)
        self.assertIs(r["reviewer_signature_valid"],True)
        self.assertEqual(r["provenance"],"declared_only")
        self.assertEqual(r["owner_key_id"],self.owner["key_id"])
        self.assertEqual(r["reviewer_key_id"],self.reviewer["key_id"])
        self.assertEqual(r["owner_signature_digest"],sha(self.sign(self.owner,"owner")))
        self.assertEqual(r["reviewer_signature_digest"],sha(self.sign(self.reviewer,"reviewer")))
        self.assert_no_authority(r)
        # Existing binding remains independently synthetic, even with a signed review.
        record={"schema_version":"0.2-candidate","record_class":CLASS,"run_id":"fixture-only",
                "model":self.ref,"model_revision":self.model["model_revision"],"revision_digest":self.model["revision_digest"],
                "context_digest":self.pin_context,"artifacts":[],"adapter_revision":None,"protocol_revision":None,
                "environment":{"mode":"offline","hardware":None,"runtime":None,"precision":None,"dataset_or_environment_revision":None},
                "seed":None,"outcome":"aborted","outcome_detail":"Synthetic only","provenance":{"runner":None,"affiliation":None,"date":None,"source_locator":None},
                "evidence_type":"unknown","evidence_digests":[],"measurements":[]}
        binding=bind_documentary(raw(record),self.snapshot,raw(self.context),self.pin_context)
        self.assertIs(binding["execution_authorized"],False)
        self.assertIs(binding["owner_membership_verified"],False)

    def test_missing_and_negative_review_remain_distinct(self):
        missing=self.invoke(reviewer_statement_raw=None,reviewer_signature=None)
        self.assertEqual(missing["documentary_review"],"missing")
        self.assertIsNone(missing["reviewer_signature_valid"])
        self.assertIsNone(missing["reviewer_key_id"])
        self.assertIsNone(missing["reviewer_signature_digest"])
        self.assert_no_authority(missing)
        self.reviewer["decision"]="reject"
        r=self.invoke()
        self.assertEqual(r["documentary_review"],"rejected_in_fixture")
        self.assertIs(r["reviewer_signature_valid"],True)
        self.assert_no_authority(r)
        self.denies("REVIEW_PAIR_REQUIRED",reviewer_signature=None)

    def test_wrong_signature_and_signature_length(self):
        sig=self.sign(self.owner,"reviewer")
        self.denies("SIGNATURE_INVALID",owner_signature=sig)
        self.denies("INVALID_SIGNATURE",owner_signature=sig[:-1])
        altered=bytes([sig[0]^1])+sig[1:]
        self.denies("SIGNATURE_INVALID",owner_signature=altered)

    def test_signature_covers_exact_bytes(self):
        original=self.sign(self.owner,"owner")
        changed=raw(self.owner)+b"\n"
        self.denies("SIGNATURE_INVALID",owner_statement_raw=changed,owner_signature=original)

    def test_export_tamper(self):
        self.denies("STATEMENT_BINDING_MISMATCH",export_raw=raw(self.export)+b"\n")

    def test_context_tamper_and_self_repin(self):
        self.context["artifacts"]=[{"assertion_ref":d("a"),"declared_sha256":None}]
        self.denies("CONTEXT_PIN_MISMATCH")
        self.denies("STATEMENT_BINDING_MISMATCH",expected_context_digest=sha(raw(self.context)))

    def test_policy_substitution_and_statement_pin(self):
        self.policy["keys"][0]["model_ids"].append("wam:fixture-beta")
        self.denies("POLICY_PIN_MISMATCH")
        self.denies("STATEMENT_BINDING_MISMATCH",expected_policy_digest=sha(raw(self.policy)))

    def test_unknown_key(self):
        self.owner["key_id"]=d("0")
        self.denies("UNKNOWN_KEY")

    def test_wrong_role_with_valid_signature(self):
        self.owner["key_id"]=self.keys["reviewer"][2]
        self.denies("KEY_ROLE_MISMATCH",owner_signature=self.sign(self.owner,"reviewer"))

    def test_wrong_model_scope(self):
        self.policy["keys"][0]["model_ids"]=["wam:fixture-beta"]
        self.reset_policy_fixture()
        self.denies("KEY_SCOPE_DENIED")

    def test_same_principal_cross_role(self):
        self.policy["keys"][1]["principal"]="fixture:owner"
        self.reset_policy_fixture()
        self.denies("ROLE_SEPARATION_REQUIRED")

    def test_same_key_cannot_fill_both_roles(self):
        self.policy["keys"][1]["public_key_hex"]=self.keys["owner"][1]
        self.policy["keys"][1]["key_id"]=self.keys["owner"][2]
        self.reset_policy_fixture()
        self.denies("DUPLICATE_KEY_ID")

    def test_key_id_bound_to_actual_public_key(self):
        self.policy["keys"][0]["public_key_hex"]=self.keys["rotated"][1]
        self.reset_policy_fixture()
        self.denies("KEY_ID_MISMATCH")

    def test_time_required_and_policy_window(self):
        for time,code in [(None,"EVALUATION_TIME_REQUIRED"),("2026-07-01","EVALUATION_TIME_REQUIRED"),
                          ("2025-12-31T23:59:59Z","POLICY_OUTSIDE_WINDOW"),("2027-01-01T00:00:00Z","POLICY_OUTSIDE_WINDOW")]:
            self.denies(code,evaluated_at=time)

    def test_key_window_and_claimed_backdating(self):
        self.policy["keys"][0]["valid_until"]="2026-06-01T00:00:00Z"
        self.reset_policy_fixture()
        self.owner["declared_at"]="2026-02-01T00:00:00Z"
        self.denies("KEY_OUTSIDE_WINDOW")
        self.policy["keys"][0]["valid_until"]="2027-01-01T00:00:00Z"
        self.policy["keys"][0]["valid_from"]="2026-08-01T00:00:00Z"
        self.reset_policy_fixture()
        self.denies("KEY_OUTSIDE_WINDOW")

    def test_revocation_cannot_be_overridden_by_claimed_time(self):
        self.policy["keys"][0]["revoked"]=True
        self.reset_policy_fixture()
        self.owner["declared_at"]="2026-02-01T00:00:00Z"
        self.denies("KEY_REVOKED")

    def test_rotation_requires_explicit_external_policy(self):
        old_policy_pin=self.pin_policy
        self.policy["keys"][0]["revoked"]=True
        self.policy["keys"].append(self.key("rotated","owner_exporter","fixture:owner"))
        self.reset_policy_fixture()
        self.owner=self.statement("rotated","owner_exporter","attest")
        self.reviewer=self.statement("reviewer","consumer_reviewer","accept",sha(raw(self.owner)))
        sig=self.sign(self.owner,"rotated")
        self.denies("POLICY_PIN_MISMATCH",expected_policy_digest=old_policy_pin,owner_signature=sig)
        receipt=self.invoke(owner_signature=sig)
        self.assertEqual(receipt["documentary_review"],"accepted_in_fixture")
        self.assert_no_authority(receipt)

    def test_review_binds_exact_owner_statement(self):
        self.owner["declared_at"]="2026-06-01T00:00:00Z"
        self.denies("OWNER_STATEMENT_MISMATCH")

    def test_review_cannot_transfer_to_another_export(self):
        self.reviewer["export_digest"]=d("0")
        self.denies("STATEMENT_BINDING_MISMATCH")

    def test_external_model_reference_and_wrong_snapshot(self):
        wrong=copy.deepcopy(self.ref)
        wrong["registry_revision"]=d("0")
        self.denies("SNAPSHOT_REFERENCE_MISMATCH",expected_ref_raw=raw(wrong))
        self.export["model"]=dict(self.model,model_revision=True)
        self.denies("MODEL_BINDING_MISMATCH")

    def test_non_synthetic_and_claimed_approval_fields_denied(self):
        self.export["record_class"]="documentary-claim"
        self.denies("NON_SYNTHETIC_DISABLED")
        self.export["record_class"]=CLASS
        self.owner["execution_authorized"]=True
        self.denies("INVALID_SHAPE")

    def test_reviewer_signature_and_revocation_fail_closed(self):
        self.denies("SIGNATURE_INVALID",reviewer_signature=self.sign(self.reviewer,"owner"))
        self.policy["keys"][1]["revoked"]=True
        self.reset_policy_fixture()
        self.denies("KEY_REVOKED")

    def test_local_signature_engine_unavailable(self):
        with patch("documentary_trust_lab.shutil.which", return_value=None):
            self.denies("SIGNATURE_ENGINE_UNAVAILABLE")

    def test_historical_policy_is_not_current_trust(self):
        # Both views may be internally valid; offline code cannot discover the newer one.
        old=self.invoke()
        old_pin=self.pin_policy
        self.policy["keys"][0]["revoked"]=True
        self.reset_policy_fixture()
        self.assertNotEqual(old_pin,self.pin_policy)
        self.denies("KEY_REVOKED")
        self.assertEqual(old["policy_freshness"],"not_established")
        self.assertEqual(old["evaluation_time_trust"],"not_established")
        self.assert_no_authority(old)

    def test_signing_an_assertion_list_does_not_prove_membership(self):
        self.context["artifacts"]=[{"assertion_ref":d("9"),"declared_sha256":d("8")}]
        self.pin_context=sha(raw(self.context))
        self.owner=self.statement("owner","owner_exporter","attest")
        self.reviewer=self.statement("reviewer","consumer_reviewer","accept",sha(raw(self.owner)))
        r=self.invoke()
        self.assertEqual(r["documentary_review"],"accepted_in_fixture")
        self.assert_no_authority(r)

    def test_duplicate_keys_and_invalid_claimed_time(self):
        dup=raw(self.owner)[:-1]+b',"decision":"attest"}'
        self.denies("DUPLICATE_KEY",owner_statement_raw=dup,owner_signature=self.sign(dup,"owner"))
        self.owner["declared_at"]="2026-02-30T00:00:00Z"
        self.denies("INVALID_DECLARED_TIME")

if __name__=="__main__":
    unittest.main(verbosity=2)
