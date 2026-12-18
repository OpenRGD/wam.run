"""Public invented mock fixtures, local package candidate only. No private DB or dispatcher."""
import copy
import hashlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import offline_adapter_conformance as previous
import actual_export_conformance as fixtures

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/"lab/offline_adapter"
sys.path.insert(0,str(LAB))
import attachment_package as package
import conformance as offline
import mock_adapter
import actual_export_trust as engine
import documentary_trust_lab as trust
import transfer_budget as budget

raw=engine.raw
# Independent test oracle for the already specified envelope commitment, not an
# alternative production function. Regia supplies its existing exact implementation.
def fixture_commitment(parts):
    fields=[b"wam-evidence-envelope-lab-v1",*parts]
    encoded=b"".join(b"-1:" if x is None else str(len(x)).encode("ascii")+b":"+x for x in fields)
    return "sha256:"+hashlib.sha256(encoded).hexdigest()

class AttachmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous.OfflineAdapterTests.setUpClass()
        cls.addClassCleanup(previous.OfflineAdapterTests.doClassCleanups)
        cls.manifest=package.local_manifest()

    def setUp(self):
        self.h=previous.OfflineAdapterTests()
        self.h.setUp()
        self.h.run_id="fixture:attachment-conformance"
        self.case("complete")

    def case(self,scenario,seed=13,decision="accept",missing_review=False):
        self.h.package(scenario,seed=seed,decision=decision)
        self.select(missing_review=missing_review)

    def select(self,missing_review=False):
        args=self.h.inputs()
        if missing_review:
            args.update(reviewer_statement_raw=None,reviewer_signature=None)
        self.parts=[args[k] for k in ("record_raw","expected_ref_raw","snapshot_raw","context_raw","export_raw","policy_raw",
                    "owner_statement_raw","owner_signature","reviewer_statement_raw","reviewer_signature")]
        self.scope={"source_ref":"fixture:attachment-local","attempt_ref":"fixture:attempt-001",
                    "envelope_digest":fixture_commitment(self.parts),"record_digest":trust.sha(self.parts[0])}
        self.selection={"expected_run_id":self.h.run_id,"expected_stimulus_digest":self.h.stimulus_pin,**self.h.pins}
        # Only the public invented manifest stands in for private historical runtime data.
        # Exact shape/bytes exercised; actual v3 manifest acceptance is regia's gate.
        inner={"profile":package.V2,"manifest":{"fixture":"public-v2-manifest-not-private-runtime"},
               "expected_ref_hex":args["expected_ref_raw"].hex(),"disclosure_policy_hex":args["disclosure_policy_raw"].hex()}
        for k in ("expected_context_digest","expected_export_digest","expected_disclosure_digest",
                  "expected_policy_digest","case_id","recipient","purpose","channel","evaluated_at"):
            inner[k]=args[k]
        self.v3=raw({"profile":package.V3,"manifest":{"fixture":"public-v3-manifest-not-private-runtime",
                     "budget_profile":budget.PROFILE},"v2_inputs":inner})
        self.attachments={"protocol":self.h.protocol,"stimulus":self.h.stimulus,"trace":self.h.trace}
        self.data=self.build()

    def build(self,**changes):
        args={"v3_raw":self.v3,"scope":self.scope,"selection":self.selection,
              "attachments":self.attachments,"manifest":self.manifest}
        args.update(changes)
        return package.make_package(**args)

    def args(self):
        return {"parts":self.parts,"expected_v3_raw":self.v3,"expected_scope":self.scope,
                "expected_selection":self.selection,"expected_manifest":self.manifest,
                "envelope_commitment":fixture_commitment}

    def invoke(self,data=None,**changes):
        args=self.args()
        args.update(changes)
        return package.review_package(self.data if data is None else data,**args)

    def obj(self):
        return trust.load(self.data)

    def mutate(self,edit):
        obj=self.obj()
        edit(obj)
        return raw(obj)

    def denied(self,code,error=package.PackageError,data=None,**changes):
        with self.assertRaises(error) as e:
            self.invoke(data,**changes)
        self.assertEqual(e.exception.code,code)

    def entry(self,role,data):
        return {"role":role,"byte_length":len(data),"bytes_hex":data.hex(),"sha256":trust.sha(data)}

    def test_roundtrip_exact_v3_bytes_and_actual_attachments(self):
        outer,decoded,documentary,usage=package.decode_package(self.data,**self.args())
        self.assertEqual(raw(outer["v3_inputs"]),self.v3)
        self.assertEqual(decoded,self.attachments)
        self.assertEqual(documentary["record_raw"],self.parts[0])
        self.assertEqual(documentary["expected_ref_raw"],self.parts[1])
        self.assertEqual(usage["inputs"]["bytes"],len(self.data))
        self.assertEqual(usage["total_tokens"],budget.combined_tokens(
            budget.inspect_envelope(self.parts)["envelope_tokens"],budget.inspect_inputs(self.data)["tokens"],
            budget.inspect_disclosure(documentary["disclosure_policy_raw"])["tokens"],
            *(budget.inspect_inputs(self.attachments[r])["tokens"] for r in package.ROLES)))
        self.assertEqual(usage["ipc_request_bytes"],sum(len(x) for x in self.parts if x is not None)+len(self.data)+44)
        result=self.invoke()
        self.assertEqual(result["documentary"],self.h.harness.invoke())
        s=result["attachment_conformance"]
        self.assertEqual(s["v3_inputs_sha256"],trust.sha(self.v3))
        self.assertEqual(s["package_sha256"],trust.sha(self.data))
        self.assertEqual(s["scope"],self.scope)
        self.assertTrue(s["attachment_bytes_and_roles_match"])
        self.assertEqual(s["availability"],"provided_for_local_check")
        for k in (*engine.AUTH_FLAGS,"durable_custody_established","custodian_authenticated",
                  "historical_replay_established","readback_established","disclosure_authorized","redistribution_authorized"):
            self.assertIs(s[k],False)
        self.assertEqual(s["eligibility"],"unknown")
        self.assertEqual(trust.load(self.parts[0])["evidence_digests"],
                         [trust.sha(self.attachments["stimulus"]),trust.sha(self.attachments["trace"])])
        self.assertNotIn(trust.sha(self.attachments["protocol"]),trust.load(self.parts[0])["evidence_digests"])
        self.assertEqual(trust.load(decoded["trace"])["checksum"],25)  # 13 + 12

    def test_all_five_outcomes_and_review_independence(self):
        for scenario,outcome,steps in (("complete","completed","4"),("fail","failed","0"),("timeout","timeout","1"),
                                        ("abort","aborted","2"),("unknown","unknown",None)):
            with self.subTest(scenario=scenario):
                self.case(scenario)
                result=self.invoke()
                self.assertEqual(result["attachment_conformance"]["semantic_outcome"],outcome)
                self.assertEqual(trust.load(self.parts[0])["measurements"][0]["value"],steps)
                self.assertEqual(result["attachment_conformance"]["documentary_review"],"accepted_in_fixture")
        self.case("complete",decision="reject")
        self.assertEqual(self.invoke()["attachment_conformance"]["documentary_review"],"rejected_in_fixture")
        self.case("complete",missing_review=True)
        self.assertEqual(self.invoke()["attachment_conformance"]["documentary_review"],"missing")

    def test_determinism_same_exact_package(self):
        self.assertEqual(self.build(),self.data)
        self.assertEqual(raw(self.invoke()),raw(self.invoke()))

    def test_canonical_json_duplicate_and_unknown_fields(self):
        self.denied("PACKAGE_CANONICAL_JSON",data=self.data+b"\n")
        dup=self.data[:-1]+b',"profile":"wam-private-attachment-replay-v4-candidate"}'
        self.denied("DUPLICATE_KEY",error=trust.TrustError,data=dup)
        self.denied("PACKAGE_SHAPE",data=self.mutate(lambda o:o.update(extra=True)))
        self.denied("PACKAGE_PROFILE",data=self.mutate(lambda o:o.update(profile=package.V3)))

    def test_v3_exact_independently_selected_and_old_shape(self):
        self.denied("PACKAGE_V3_SELECTION_MISMATCH",data=self.mutate(lambda o:o["v3_inputs"]["manifest"].update(forged=True)))
        self.denied("PACKAGE_V3_PROFILE",data=self.mutate(lambda o:o["v3_inputs"].update(profile=package.V2)))
        self.denied("PACKAGE_V2_SHAPE",data=self.mutate(lambda o:o["v3_inputs"]["v2_inputs"].update(extra=True)))
        self.denied("PACKAGE_V3_SELECTION_MISMATCH",expected_v3_raw=self.v3+b"\n")

    def test_scope_and_selection_cannot_self_repin(self):
        for key in ("source_ref","attempt_ref","envelope_digest","record_digest"):
            v="fixture:other" if key.endswith("_ref") else fixtures.d("0")
            self.denied("PACKAGE_SCOPE_MISMATCH",data=self.mutate(lambda o:o["scope"].update({key:v})))
        for key in package.SELECTION_FIELDS.split():
            v="fixture:other" if key=="expected_run_id" else fixtures.d("0")
            self.denied("PACKAGE_SELECTION_MISMATCH",data=self.mutate(lambda o:o["selection"].update({key:v})))

    def test_scope_checks_actual_envelope_and_record_bytes(self):
        p=list(self.parts);p[0]+=b"\n"
        self.denied("PACKAGE_RECORD_DIGEST_MISMATCH",parts=p)
        p=list(self.parts);p[7]=bytes([p[7][0]^1])+p[7][1:]
        self.denied("PACKAGE_ENVELOPE_DIGEST_MISMATCH",parts=p)
        p=list(self.parts);p[1]+=b"\n"
        self.denied("PACKAGE_MODELREF_MISMATCH",parts=p)
        p=list(self.parts);p[0]=None
        self.denied("PACKAGE_RECORD_MISSING",parts=p)
        self.denied("PACKAGE_COMMITMENT_REQUIRED",envelope_commitment=None)

    def test_manifest_incompatibility_and_actual_source_fingerprint(self):
        self.denied("PACKAGE_MANIFEST_MISMATCH",data=self.mutate(lambda o:o["manifest"]["runtime"].update(python="other")))
        m=copy.deepcopy(self.manifest);m["runtime"]["python"]="other"
        self.denied("PACKAGE_VERIFIER_MANIFEST_MISMATCH",data=self.build(manifest=m),expected_manifest=m)
        with patch.object(package,"PROTOCOL_BLOB","0"*40):
            self.denied("PACKAGE_SOURCE_PIN_MISMATCH")

    def test_roles_missing_duplicate_extra_unknown_or_reordered(self):
        self.denied("PACKAGE_ROLE_COUNT",data=self.mutate(lambda o:o["attachments"].pop()))
        self.denied("PACKAGE_ROLE_COUNT",data=self.mutate(lambda o:o["attachments"].append(copy.deepcopy(o["attachments"][0]))))
        self.denied("PACKAGE_ROLE_DUPLICATE",data=self.mutate(lambda o:o["attachments"][2].update(role="protocol")))
        self.denied("PACKAGE_ROLE_UNKNOWN",data=self.mutate(lambda o:o["attachments"][2].update(role="adapter")))
        self.denied("PACKAGE_ROLE_ORDER",data=self.mutate(lambda o:o["attachments"].reverse()))
        self.denied("PACKAGE_ATTACHMENT_SHAPE",data=self.mutate(lambda o:o["attachments"][0].update(locator="elsewhere")))

    def test_exact_lengths_hex_and_absent_vs_empty(self):
        self.denied("PACKAGE_ATTACHMENT_LENGTH",data=self.mutate(lambda o:o["attachments"][0].update(byte_length=True)))
        self.denied("PACKAGE_ATTACHMENT_LENGTH_MISMATCH",data=self.mutate(lambda o:o["attachments"][0].update(byte_length=1)))
        for bad in ("aa ","AA","a","zz",None):
            self.denied("PACKAGE_ATTACHMENT_HEX",data=self.mutate(lambda o:o["attachments"][0].update(bytes_hex=bad)))
        self.denied("PACKAGE_ATTACHMENT_EMPTY",data=self.mutate(lambda o:o["attachments"].__setitem__(2,self.entry("trace",b""))))
        self.denied("PACKAGE_ROLE_COUNT",data=self.mutate(lambda o:o["attachments"].pop(2)))

    def test_byte_tamper_and_role_swap(self):
        obj=self.obj()
        p=self.attachments["trace"]+b"\n"
        obj["attachments"][2].update(byte_length=len(p),bytes_hex=p.hex())
        self.denied("PACKAGE_ATTACHMENT_DIGEST_MISMATCH",data=raw(obj))
        obj=self.obj()
        obj["attachments"][0]=self.entry("protocol",self.attachments["stimulus"])
        obj["attachments"][1]=self.entry("stimulus",self.attachments["protocol"])
        self.denied("PACKAGE_PROTOCOL_DIGEST_MISMATCH",data=raw(obj))
        obj=self.obj()
        obj["attachments"][1]=self.entry("stimulus",self.attachments["stimulus"]+b"\n")
        self.denied("PACKAGE_STIMULUS_DIGEST_MISMATCH",data=raw(obj))

    def test_trace_reencoding_even_with_new_digest(self):
        obj=self.obj()
        obj["attachments"][2]=self.entry("trace",self.attachments["trace"]+b"\n")
        self.denied("MOCK_TRACE_REPLAY_MISMATCH",error=offline.ConformanceError,data=raw(obj))

    def test_coordinated_forgery_and_resign_not_semantic_pass(self):
        forged=trust.load(self.h.trace);forged["checksum"]=999
        bad=raw(forged)
        def edit(r):
            r["evidence_digests"][1]=trust.sha(bad)
            r["measurements"][0]["evidence_digest"]=trust.sha(bad)
        self.h.modify_record(edit)
        self.h.trace=bad
        self.select()  # A separately selected new envelope, not self-repin of a received one.
        self.assertEqual(self.h.harness.invoke()["documentary_review"],"accepted_in_fixture")
        self.denied("MOCK_TRACE_REPLAY_MISMATCH",error=offline.ConformanceError)

    def test_exact_record_revisions_and_measurement_mapping(self):
        self.h.modify_record(lambda r:r.update(protocol_revision=None))
        self.select()
        self.denied("MOCK_RECORD_PROTOCOL_REVISION_MISMATCH",error=offline.ConformanceError)
        self.case("unknown")
        self.h.modify_record(lambda r:r["measurements"][0].update(value="0"))
        self.select()
        self.denied("MOCK_RECORD_MEASUREMENTS_MISMATCH",error=offline.ConformanceError)

    def test_complete_serialization_cap_and_plus_one(self):
        # Stand-in manifest padding tests exact serialized capacity, not private v3 acceptance.
        v=trust.load(self.v3)
        v["manifest"]["fixture_padding"]=""
        b=self.build(v3_raw=raw(v))
        v["manifest"]["fixture_padding"]="x"*(budget.MAX_INPUTS-len(b))
        v3=raw(v)
        exact=self.build(v3_raw=v3)
        self.assertEqual(len(exact),budget.MAX_INPUTS)
        _,_,_,usage=package.decode_package(exact,**{**self.args(),"expected_v3_raw":v3})
        self.assertEqual(usage["inputs"]["bytes"],budget.MAX_INPUTS)
        self.denied("RESOURCE_INPUT_BYTES",error=budget.BudgetError,data=exact+b" ",expected_v3_raw=v3)
        v["manifest"]["fixture_padding"]+="x"
        with self.assertRaises(budget.BudgetError) as e:
            self.build(v3_raw=raw(v))
        self.assertEqual(e.exception.code,"RESOURCE_INPUT_BYTES")
        # Raw bytes may fit the old local sidecar limit but not their serialized hex.
        with self.assertRaises(budget.BudgetError) as e:
            self.build(attachments={**self.attachments,"trace":b'"'+b"x"*(budget.MAX_INPUTS//2)+b'"'})
        self.assertEqual(e.exception.code,"RESOURCE_INPUT_BYTES")

    def test_preflight_before_decoding_hashing_and_semantics(self):
        with patch.object(engine,"review",side_effect=AssertionError("semantic engine must not run")), \
             patch.object(mock_adapter,"execute",side_effect=AssertionError("mock must not run")), \
             patch.object(package,"local_manifest",side_effect=AssertionError("manifest hashing must not run")):
            self.denied("RESOURCE_INPUT_BYTES",error=budget.BudgetError,data=b" "*(budget.MAX_INPUTS+1))
            p=list(self.parts);p[0]=b" "*(budget.SLOT_LIMITS[0]+1)
            self.denied("RESOURCE_SLOT_RECORD",error=budget.BudgetError,parts=p)
            obj=self.obj();obj["attachments"][2]=self.entry("trace",b"["*33+b"0"+b"]"*33)
            self.denied("RESOURCE_JSON_DEPTH",error=budget.BudgetError,data=raw(obj))
            obj=self.obj();obj["attachments"][2]=self.entry("trace",b"1"*65)
            self.denied("RESOURCE_JSON_ATOM",error=budget.BudgetError,data=raw(obj))
            # Each scanned document within its own cap, aggregate exceeds combined cap.
            p=list(self.parts);p[0]=b"["+b"0,"*32000+b"0]";p[2]=p[0]
            obj=self.obj();obj["attachments"][2]=self.entry("trace",b"["+b"0,"*4000+b"0]")
            self.denied("RESOURCE_TOTAL_TOKENS",error=budget.BudgetError,data=raw(obj),parts=p)

    def test_disclosure_hex_amplification_and_malformed_encoding(self):
        for value in ("A0","ff ","a","zz","00"*(budget.MAX_DISCLOSURE_POLICY+1)):
            v=trust.load(self.v3);v["v2_inputs"]["disclosure_policy_hex"]=value
            obj=self.obj();obj["v3_inputs"]=v
            data=raw(obj)
            self.denied("PACKAGE_DISCLOSURE_HEX",data=data,expected_v3_raw=raw(v))

    def test_invalid_signature_and_actual_worker_failure_no_result(self):
        p=list(self.parts);p[7]=bytes([p[7][0]^1])+p[7][1:]
        s={**self.scope,"envelope_digest":fixture_commitment(p)}
        obj=self.obj();obj["scope"]=s
        with patch.object(mock_adapter,"execute",side_effect=AssertionError("mock must not run")):
            self.denied("SIGNATURE_INVALID",error=engine.IntegrationError,data=raw(obj),parts=p,expected_scope=s)
        # Actual supervisor is regia-owned. A propagated operational error is not a scripted timeout.
        with patch.object(offline,"review_fixture",side_effect=TimeoutError("fixture-operational-failure")):
            with self.assertRaises(TimeoutError):
                self.invoke()

    def test_result_cap_and_static_site_exclusion(self):
        with patch.object(budget,"MAX_RESULT",1):
            with self.assertRaises(budget.BudgetError):
                self.invoke()
        dist=ROOT/"dist"
        self.assertTrue(dist.is_dir())
        for p in dist.rglob("*"):
            self.assertFalse(p.name in ("attachment_package.py","protocol-fixture.json","mock_adapter.py","conformance.py") or p.suffix==".py")
        evidence = (dist / "evidence/index.html").read_text(encoding="utf-8")
        self.assertIn("No public run evidence has been published", evidence)
        self.assertIn('<meta name="robots" content="noindex,follow">', evidence)

if __name__=="__main__":
    unittest.main(verbosity=2)
