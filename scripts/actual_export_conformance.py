"""Public newly invented fixtures. No SQL/private inputs, real evidence or persistent keys."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
C=ROOT/"contracts"
V=C/"vendor/owner-export"
PINS={
    "revision_content_proof.py":("74a186a5b1e4c22b319f57d2ab7bce726da87ab1","534635e583fc9a5145234f66fffd635379ba3c5fc83920135a98afa2b9e0aea4"),
    "disclosure_boundary.py":("0638680714ac2d7471fd21badee6b93aaedae9fb","e0f3a78f86c23298dc1b48f08e317c131d9cddace0447d917e29776797c67374")}
lock=json.loads((V/"lock.json").read_bytes())
assert lock["owner"]=="OpenRGD/worldactionmodels.org" and lock["source_commit"]=="6f471ea218b3f20298a243af0fa631409c6828a7"
assert len(lock["files"])==len(PINS) and {x["name"] for x in lock["files"]}==set(PINS)
for x in lock["files"]:
    data=(V/x["name"]).read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+bytes([0])+data).hexdigest()
    assert (blob,hashlib.sha256(data).hexdigest())==PINS[x["name"]]==(x["git_blob"],x["sha256"])
    assert x["source_path"]=="contracts/"+x["name"]
sys.path[:0]=[str(C),str(C/"vendor"),str(V)]
import actual_export_trust as adapter
import documentary_trust_lab as trust
import revision_content_proof as proof
import disclosure_boundary as disclosure
from model_ref_resolver import snapshot_digest
assert Path(proof.__file__).resolve()==V/"revision_content_proof.py"
assert Path(disclosure.__file__).resolve()==V/"disclosure_boundary.py"
raw=adapter.raw
def d(c): return "sha256:"+c*64
NOW="2026-07-01T00:00:00Z"
START="2026-01-01T00:00:00Z"
END="2027-01-01T00:00:00Z"

def fixture():
    # Selected fixture constants, never a pin derived from a submitted package.
    # Owner commitment algorithms are reused; independent golden vectors already tested by owner CI.
    m="wam:fixture-alpha"
    pin="git:"+"a"*40
    a={"model_id":m,"artifact_kind":"code","artifact_key":"demo","origin_revision":pin,
       "availability":"unknown","locator":None,"declared_sha256":d("b"),
       "license_statement":None,"license_source_uri":None,"license_source_revision":None,
       "source_uri":"https://example.invalid/sync-public","source_revision":pin,"source_locator":"fixture",
       "catalog_dataset_id":None,"assertion_basis":"Invented public integration fixture","artifact_ref":d("0")}
    a["artifact_ref"]=proof.assertion_digest(a)
    r={"model_id":m,"revision":1,"predecessor_revision":None,"predecessor_digest":None,"scope":"core",
       "classification_revision":pin,"coupling":"joint","substrate":"synthetic","inference_mode":"joint",
       "architecture_basis":"unknown","architecture_summary":"Public synthetic integration only",
       "source_uri":"https://example.invalid/sync-public","source_revision":pin,"source_locator":"fixture",
       "source_paper_id":None,"change_reason":"Initial fixture","artifact_refs":[a["artifact_ref"]],"revision_digest":d("0")}
    r["revision_digest"]=proof.revision_digest(r)
    members=[{"model_id":m,"revision":1,"revision_digest":r["revision_digest"]}]
    snap={"profile":"wam-registry-snapshot-v1","registry_revision":snapshot_digest(members),"members":members}
    ref={"model_id":m,"registry_revision":snap["registry_revision"],"canonical_url":"https://worldactionmodels.org/models/fixture-alpha/"}
    resolved={**ref,"model_revision":1,"revision_digest":r["revision_digest"]}
    export=raw({"profile":proof.PROFILE,"snapshot":snap,"revision":r,"assertions":[a]})
    ep=trust.sha(export)
    p={"profile":disclosure.POLICY_PROFILE,"content_profile":proof.PROFILE,"record_class":trust.CLASS,
       "recipient":"owner-fixture-lab","purpose":disclosure.PURPOSE,"channel":disclosure.CHANNEL,
       "cases":[{"case_id":"public-sync-case","expected_ref":ref,"export_sha256":ep,"revision_digest":r["revision_digest"]}]}
    ctx={"profile":"wam-run-binding-context-v1-candidate","record_class":trust.CLASS,"model":resolved,
         "artifacts":[{"assertion_ref":a["artifact_ref"],"declared_sha256":d("b")}],"adapter_revisions":[],"protocol_revisions":[]}
    context=raw(ctx)
    record={"schema_version":"0.2-candidate","record_class":trust.CLASS,"run_id":"fixture:public-sync",
        "model":ref,"model_revision":1,"revision_digest":r["revision_digest"],"context_digest":trust.sha(context),
        "artifacts":[{"assertion_ref":a["artifact_ref"],"use_state":"unknown","observed_sha256":d("c"),
                      "observation_evidence_digest":d("e")}],"adapter_revision":None,"protocol_revision":None,
        "environment":{"mode":"offline","hardware":None,"runtime":None,"precision":None,"dataset_or_environment_revision":None},
        "seed":None,"outcome":"aborted","outcome_detail":"Synthetic only","provenance":{"runner":None,"affiliation":None,"date":None,"source_locator":None},
        "evidence_type":"unknown","evidence_digests":[d("e")],"measurements":[]}
    return dict(record_raw=raw(record),expected_ref_raw=raw(ref),snapshot_raw=raw(snap),context_raw=context,
        expected_context_digest=trust.sha(context),export_raw=export,expected_export_digest=ep,
        disclosure_policy_raw=raw(p),expected_disclosure_digest=trust.sha(raw(p)),case_id="public-sync-case",
        recipient="owner-fixture-lab",purpose=disclosure.PURPOSE,channel=disclosure.CHANNEL)

class ActualExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(prefix="wam-sync-public-")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root=Path(cls.tmp.name)
        cls.openssl=shutil.which("openssl")
        assert cls.openssl
        cls.keys={}
        for label in ("owner","reviewer"):
            key=cls.root/(label+".pem")
            subprocess.run([cls.openssl,"genpkey","-algorithm","ED25519","-out",str(key)],check=True,timeout=5,
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            der=subprocess.check_output([cls.openssl,"pkey","-in",str(key),"-pubout","-outform","DER"],timeout=5)
            assert len(der)==44 and der[:12]==trust.SPKI_PREFIX
            cls.keys[label]=(key,der[12:].hex(),trust.sha(der))
    def sign(self,obj,label):
        data=raw(obj)
        path=self.root/"statement"; sig=self.root/"signature"
        path.write_bytes(trust.DOMAIN+data)
        subprocess.run([self.openssl,"pkeyutl","-sign","-inkey",str(self.keys[label][0]),"-rawin",
                        "-in",str(path),"-out",str(sig)],check=True,timeout=5,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return data,sig.read_bytes()
    def setUp(self):
        self.inputs=fixture()
        self.policy={"profile":trust.POLICY,"record_class":trust.CLASS,"valid_from":START,"valid_until":END,"keys":[
            {"key_id":self.keys[label][2],"public_key_hex":self.keys[label][1],"principal":"fixture:"+label,
             "role":role,"model_ids":["wam:fixture-alpha"],"valid_from":START,"valid_until":END,"revoked":False}
            for label,role in (("owner","owner_exporter"),("reviewer","consumer_reviewer"))]}
        self.prepare_signed()
    def prepare_signed(self,decision="accept"):
        self.policy_raw=raw(self.policy)
        self.inputs["expected_policy_digest"]=trust.sha(self.policy_raw)
        binding,_=adapter.prepare(**self.inputs)
        def stmt(label,role,outcome,parent):
            return {"profile":adapter.PROFILE,"record_class":trust.CLASS,"role":role,"decision":outcome,
                "key_id":self.keys[label][2],"binding":binding,"owner_statement_digest":parent,
                "declared_at":None,"source_locator":"fixture:public-sync-statement"}
        self.owner,self.osig=self.sign(stmt("owner","owner_exporter","attest",None),"owner")
        self.reviewer,self.rsig=self.sign(stmt("reviewer","consumer_reviewer",decision,trust.sha(self.owner)),"reviewer")
    def invoke(self,**changes):
        args={**self.inputs,"policy_raw":self.policy_raw,"evaluated_at":NOW,"owner_statement_raw":self.owner,
              "owner_signature":self.osig,"reviewer_statement_raw":self.reviewer,"reviewer_signature":self.rsig}
        args.update(changes)
        return adapter.review(**args)
    def denied(self,code,**kw):
        with self.assertRaises(adapter.IntegrationError) as e:
            self.invoke(**kw)
        self.assertEqual(e.exception.code,code)
    def test_exact_export_and_negative_artifact_comparison(self):
        r=self.invoke()
        self.assertEqual(r["documentary_review"],"accepted_in_fixture")
        self.assertEqual(r["signed_binding"]["export_sha256"],self.inputs["expected_export_digest"])
        self.assertTrue(r["stages"]["content"]["sealed_assertion_membership_verified"])
        self.assertEqual(r["stages"]["binding"]["artifact_comparisons"][0]["comparison"],"digest_mismatch")
        self.assertEqual(r["stages"]["binding"]["outcome"],"aborted")
        self.assertTrue(all(r[k] is False for k in adapter.AUTH_FLAGS))
        self.assertFalse(r["disclosure_authorized"])
    def test_export_serialization_tamper(self):
        self.denied("DISCLOSURE_EXPORT_PIN_MISMATCH",export_raw=self.inputs["export_raw"]+b"\n")
    def test_independent_export_pin(self):
        self.denied("EXPECTED_EXPORT_MISMATCH",expected_export_digest=d("0"))
    def test_placeholder_denied(self):
        self.denied("DISCLOSURE_EXPORT_PIN_MISMATCH",export_raw=raw({"profile":trust.EXPORT}))
    def test_disclosure_scope(self):
        self.denied("DISCLOSURE_SCOPE_DENIED",channel="public-web")
    def test_disclosure_policy_drift(self):
        self.denied("POLICY_PIN_MISMATCH",disclosure_policy_raw=self.inputs["disclosure_policy_raw"]+b" ")
    def test_wrong_case(self):
        self.denied("DISCLOSURE_CASE_DENIED",case_id="unknown")
    def test_context_projection_even_with_repin(self):
        c=json.loads(self.inputs["context_raw"]);c["artifacts"][0]["declared_sha256"]=d("f")
        b=raw(c);record=json.loads(self.inputs["record_raw"]);record["context_digest"]=trust.sha(b)
        self.denied("CONTENT_CONTEXT_MISMATCH",context_raw=b,expected_context_digest=trust.sha(b),record_raw=raw(record))
    def test_record_exact_bytes_signed(self):
        self.denied("STATEMENT_BINDING_MISMATCH",record_raw=self.inputs["record_raw"]+b"\n")
    def test_snapshot_exact_bytes_signed(self):
        self.denied("STATEMENT_BINDING_MISMATCH",snapshot_raw=self.inputs["snapshot_raw"]+b"\n")
    def test_invalid_signature(self):
        self.denied("SIGNATURE_INVALID",owner_signature=bytes([self.osig[0]^1])+self.osig[1:])
    def test_legacy_statement_not_accepted(self):
        s=json.loads(self.owner);s["profile"]=trust.PROFILE
        b,sig=self.sign(s,"owner")
        self.denied("UNSUPPORTED_PROFILE",owner_statement_raw=b,owner_signature=sig)
    def test_review_parent_exact_bytes(self):
        s=json.loads(self.owner);s["declared_at"]=START
        b,sig=self.sign(s,"owner")
        self.denied("OWNER_STATEMENT_MISMATCH",owner_statement_raw=b,owner_signature=sig)
    def test_missing_and_negative_review(self):
        self.assertEqual(self.invoke(reviewer_statement_raw=None,reviewer_signature=None)["documentary_review"],"missing")
        self.denied("REVIEW_PAIR_REQUIRED",reviewer_signature=None)
        self.prepare_signed("reject")
        self.assertEqual(self.invoke()["documentary_review"],"rejected_in_fixture")
    def test_revocation_and_external_time(self):
        self.denied("POLICY_OUTSIDE_WINDOW",evaluated_at=END)
        self.policy["keys"][0]["revoked"]=True
        self.prepare_signed()
        self.denied("KEY_REVOKED")
    def test_slot_limit(self):
        self.denied("EXPORT_SLOT_LIMIT",export_raw=b" "*(adapter.MAX_EXPORT+1))
    def test_nonfixture_record(self):
        r=json.loads(self.inputs["record_raw"]);r["record_class"]="actual"
        self.denied("NON_SYNTHETIC_DISABLED",record_raw=raw(r))
    def test_old_trust_cannot_accept_new_export(self):
        with self.assertRaises(trust.TrustError):
            trust.review_synthetic_export(export_raw=self.inputs["export_raw"],snapshot_raw=self.inputs["snapshot_raw"],
              expected_ref_raw=self.inputs["expected_ref_raw"],context_raw=self.inputs["context_raw"],
              expected_context_digest=self.inputs["expected_context_digest"],policy_raw=self.policy_raw,
              expected_policy_digest=self.inputs["expected_policy_digest"],evaluated_at=NOW,owner_statement_raw=self.owner,
              owner_signature=self.osig,reviewer_statement_raw=self.reviewer,reviewer_signature=self.rsig)

if __name__=="__main__":
    unittest.main(verbosity=2)
