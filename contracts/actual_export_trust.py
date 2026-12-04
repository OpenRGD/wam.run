"""SYNC-01A.3: compose the pinned owner proof, disclosure gate, binder and trust primitives.
Synthetic documentary candidate only. No fetching, execution, legal clearance or real authority.
Caller supplies independently selected expectations and a trusted local module environment.
"""
import json
import documentary_trust_lab as trust
from run_evidence_binding import bind_documentary, BindingError
from revision_content_proof import verify, load as load_export, ProofError
from disclosure_boundary import assess_fixture, DisclosureError

PROFILE = "wam-actual-export-trust-v2-candidate"
CLASS = "synthetic-fixture"
# Interim conservative limit matching the existing retained envelope slot, not a new owner contract.
MAX_EXPORT = 2 * 1024 * 1024
AUTH_FLAGS = ("owner_export_accepted","owner_membership_verified","artifact_bytes_verified",
              "source_authenticated","execution_authorized","evaluation_import_authorized")
DISCLOSURE_FLAGS = ("trust_anchor_authenticated","owner_approval_verified","disclosure_authorized",
    "redistribution_authorized","publication_authority","source_authenticity_verified","artifact_bytes_verified",
    "license_clearance_verified","current_eligibility_verified","execution_authority","import_authority")
PROOF_FLAGS = ("predecessor_history_verified","trust_anchor_authenticated","owner_approval_verified",
    "source_authenticity_verified","source_bytes_verified","artifact_bytes_verified","license_clearance_verified",
    "artifact_access_verified","current_eligibility_verified","execution_authority","publication_authority","import_authority")

class IntegrationError(ValueError):
    def __init__(self,code):
        self.code=code
        super().__init__(code)

def need(ok,code):
    if not ok:
        raise IntegrationError(code)

def raw(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def prepare(*, record_raw, expected_ref_raw, snapshot_raw, context_raw, expected_context_digest,
            export_raw, expected_export_digest, disclosure_policy_raw, expected_disclosure_digest,
            case_id, recipient, purpose, channel, expected_policy_digest):
    """Derive the exact signable binding only after the existing documentary validators succeed."""
    need(type(export_raw) is bytes and 0<len(export_raw)<=MAX_EXPORT,"EXPORT_SLOT_LIMIT")
    try:
        for pin in (expected_context_digest,expected_export_digest,expected_disclosure_digest,expected_policy_digest):
            trust.digest(pin)
        # Scope and selected expected export pin come from the caller, not from received bytes.
        disclosure=assess_fixture(expected_disclosure_digest,disclosure_policy_raw,case_id,
                                  recipient,purpose,channel,export_raw)
        need(disclosure["export_sha256"]==expected_export_digest,"EXPECTED_EXPORT_MISMATCH")
        proof=verify(expected_ref_raw,expected_export_digest,export_raw)
        need(all(disclosure[k] is False for k in DISCLOSURE_FLAGS) and
             all(proof[k] is False for k in PROOF_FLAGS),"UNEXPECTED_OWNER_AUTHORITY")
        need(proof["revision_content_commitment_verified"] is True and
             proof["sealed_assertion_membership_verified"] is True and
             disclosure["fixture_policy_match"] is True and disclosure["content_membership_verified"] is True,
             "OWNER_PROOF_INCOMPLETE")
        resolved=proof["resolved_model"]
        need(resolved["model_id"] in trust.MODELS,"NON_SYNTHETIC_DISABLED")
        need(disclosure["revision_digest"]==resolved["revision_digest"] and
             disclosure["registry_revision"]==resolved["registry_revision"],"DISCLOSURE_MODEL_MISMATCH")
        # Require the supplied snapshot to be the same parsed value as the export's snapshot.
        # The frozen binder/resolver also validates its syntax, order, and historical commitment.
        need(raw(trust.load(snapshot_raw))==raw(load_export(export_raw)["snapshot"]),"EXPORT_SNAPSHOT_MISMATCH")
        bound=bind_documentary(record_raw,snapshot_raw,context_raw,expected_context_digest)
        context=trust.load(context_raw)
        projected=[{"assertion_ref":a["artifact_ref"],"declared_sha256":a["declared_sha256"]}
                   for a in proof["artifact_assertions"]]
        need(raw(context["artifacts"])==raw(projected) and raw(bound["resolved_model"])==raw(resolved),
             "CONTENT_CONTEXT_MISMATCH")
        need(all(bound[k] is False for k in AUTH_FLAGS if k in bound),"UNEXPECTED_BINDER_AUTHORITY")
    except (trust.TrustError,DisclosureError,ProofError,BindingError) as e:
        raise IntegrationError(e.code) from None
    # This profile signs a documentary bundle including the submitted record, not a statement
    # that an experiment occurred. Exact bytes (including JSON serialization) matter.
    binding={"model":resolved,"modelref_sha256":trust.sha(expected_ref_raw),
             "snapshot_sha256":trust.sha(snapshot_raw),"record_sha256":trust.sha(record_raw),
             "context_sha256":expected_context_digest,"export_sha256":expected_export_digest,
             "disclosure_policy_sha256":expected_disclosure_digest,
             "disclosure_receipt_sha256":trust.sha(raw(disclosure)),
             "case_id":case_id,"recipient":recipient,"purpose":purpose,"channel":channel,
             "trust_policy_sha256":expected_policy_digest}
    content={"revision_content_commitment_verified":True,"sealed_assertion_membership_verified":True,
             "snapshot_commitment_verified":True,"assertion_count":len(projected),
             "resolved_model":resolved}
    return binding,{"content":content,"disclosure":disclosure,"binding":bound}

def check_statement(statement_raw,signature,role,keys,now,binding,parent):
    # Reuse the reviewed fixed Ed25519 primitive, SPKI/key IDs, policy parser and clock checks.
    # The signed v2 profile and exact additional shape separate this from legacy v1 statements.
    s=trust.load(statement_raw,16384)
    trust.shape(s,"profile record_class role decision key_id binding owner_statement_digest declared_at source_locator")
    need(s["profile"]==PROFILE and s["record_class"]==CLASS,"UNSUPPORTED_PROFILE")
    need(s["role"]==role,"ROLE_MISMATCH")
    need(s["decision"] in (("attest",) if role=="owner_exporter" else ("accept","reject")),"INVALID_DECISION")
    need(raw(s["binding"])==raw(binding),"STATEMENT_BINDING_MISMATCH")
    need(s["owner_statement_digest"]==parent,"OWNER_STATEMENT_MISMATCH")
    if s["declared_at"] is not None:
        trust.timestamp(s["declared_at"],"INVALID_DECLARED_TIME")
    need(type(s["source_locator"]) is str and s["source_locator"].startswith("fixture:") and
         8<len(s["source_locator"])<=256,"INVALID_FIXTURE_SOURCE")
    trust.digest(s["key_id"])
    need(s["key_id"] in keys,"UNKNOWN_KEY")
    k,start,end=keys[s["key_id"]]
    need(k["role"]==role,"KEY_ROLE_MISMATCH")
    need(binding["model"]["model_id"] in k["model_ids"],"KEY_SCOPE_DENIED")
    need(not k["revoked"],"KEY_REVOKED")
    need(start<=now<end,"KEY_OUTSIDE_WINDOW")
    trust.verify_signature(statement_raw,signature,k["public_key_hex"])
    return s,k

def review(*, policy_raw, evaluated_at, owner_statement_raw, owner_signature,
           reviewer_statement_raw=None, reviewer_signature=None, **inputs):
    # Policy pin and selected time are external and remain untrusted for real-world authority.
    try:
        keys,now=trust.policy_keys(policy_raw,inputs["expected_policy_digest"],evaluated_at)
        binding,stages=prepare(**inputs)
        owner,ok=check_statement(owner_statement_raw,owner_signature,"owner_exporter",keys,now,binding,None)
        need((reviewer_statement_raw is None)==(reviewer_signature is None),"REVIEW_PAIR_REQUIRED")
        reviewer,rk=None,None
        if reviewer_statement_raw is not None:
            reviewer,rk=check_statement(reviewer_statement_raw,reviewer_signature,"consumer_reviewer",
                                         keys,now,binding,trust.sha(owner_statement_raw))
            need(owner["key_id"]!=reviewer["key_id"] and ok["principal"]!=rk["principal"],"ROLE_SEPARATION_REQUIRED")
    except trust.TrustError as e:
        raise IntegrationError(e.code) from None
    decision="missing" if reviewer is None else "accepted_in_fixture" if reviewer["decision"]=="accept" else "rejected_in_fixture"
    return {"profile":PROFILE,"record_class":CLASS,"signed_binding":binding,"stages":stages,
            "documentary_review":decision,"evaluated_at":evaluated_at,
            "owner_signature_valid":True,"owner_key_id":owner["key_id"],"owner_principal":ok["principal"],
            "owner_statement_digest":trust.sha(owner_statement_raw),"owner_signature_digest":trust.sha(owner_signature),
            "reviewer_signature_valid":None if reviewer is None else True,
            "reviewer_key_id":None if reviewer is None else reviewer["key_id"],
            "reviewer_principal":None if reviewer is None else rk["principal"],
            "reviewer_statement_digest":None if reviewer is None else trust.sha(reviewer_statement_raw),
            "reviewer_signature_digest":None if reviewer is None else trust.sha(reviewer_signature),
            "eligibility":"unknown","authenticity":"not_established","policy_freshness":"not_established",
            "evaluation_time_trust":"not_established",**{k:False for k in AUTH_FLAGS},
            "disclosure_authorized":False,"redistribution_authorized":False,"publication_authority":False,
            "license_clearance_verified":False}
