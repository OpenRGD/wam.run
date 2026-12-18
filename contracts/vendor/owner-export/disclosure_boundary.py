"""Synthetic disclosure gate: exact bytes and scoped fixtures only; never release authority."""
import re
from revision_content_proof import (verify, ProofError, PROFILE as CONTENT_PROFILE,
    DIGEST, MODEL, MAX_EXPORT_BYTES, raw_digest, load, json_bytes, shape, match)

POLICY_PROFILE="wam-fixture-disclosure-policy-v1-candidate"
RECEIPT_PROFILE="wam-fixture-disclosure-receipt-v1-candidate"
MAX_POLICY_BYTES=65536
MAX_CASES=32
CASE=re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RECIPIENTS={"owner-fixture-lab","private-parity-lab"}
PURPOSE="offline-documentary-parity"
CHANNEL="local-isolated-ci"
ENTRY_KEYS=("case_id","expected_ref","export_sha256","revision_digest")

class DisclosureError(ValueError):
    def __init__(self,code):
        self.code=code
        super().__init__(code)

def need(ok,code):
    if not ok:
        raise DisclosureError(code)

def case_id(x):
    return match(CASE,x) and len(x)<=80

def valid_ref(r):
    return (shape(r,("model_id","registry_revision","canonical_url"))
        and match(MODEL,r["model_id"]) and len(r["model_id"])<=128
        and match(DIGEST,r["registry_revision"])
        and r["canonical_url"]=="https://worldactionmodels.org/models/"+r["model_id"][4:]+"/")

def _policy(raw, expected_pin):
    need(match(DIGEST,expected_pin),"POLICY_PIN_REQUIRED")
    need(type(raw) is bytes and 0<len(raw)<=MAX_POLICY_BYTES,"POLICY_INVALID")
    need(raw_digest(raw)==expected_pin,"POLICY_PIN_MISMATCH")
    try:
        p=load(raw)
    except ProofError:
        raise DisclosureError("POLICY_INVALID") from None
    need(shape(p,("profile","content_profile","record_class","recipient","purpose","channel","cases"))
         and p["profile"]==POLICY_PROFILE and p["content_profile"]==CONTENT_PROFILE
         and p["record_class"]=="synthetic-fixture"
         and type(p["recipient"]) is str and p["recipient"] in RECIPIENTS
         and p["purpose"]==PURPOSE and p["channel"]==CHANNEL,"POLICY_INVALID")
    entries=p["cases"]
    need(type(entries) is list and 0<len(entries)<=MAX_CASES,"POLICY_INVALID")
    previous=""
    pins=set()
    for e in entries:
        need(shape(e,ENTRY_KEYS) and case_id(e["case_id"])
             and e["case_id"]>previous and valid_ref(e["expected_ref"])
             and match(DIGEST,e["export_sha256"]) and match(DIGEST,e["revision_digest"]),"POLICY_INVALID")
        # No aliases for an already-approved byte string within one policy.
        need(e["export_sha256"] not in pins,"POLICY_INVALID")
        pins.add(e["export_sha256"])
        previous=e["case_id"]
    return p

def assess_fixture(expected_policy_sha256,policy_json,selected_case,recipient,purpose,channel,export_json):
    """Return a minimal synthetic receipt, not export bytes or permission to transmit them.

    Caller must independently supply expected policy pin and request scope.
    A syntactically valid policy is not proof of review or authenticated authorization.
    """
    p=_policy(policy_json,expected_policy_sha256)
    need(type(recipient) is str and type(purpose) is str and type(channel) is str
         and recipient==p["recipient"] and purpose==p["purpose"] and channel==p["channel"],"DISCLOSURE_SCOPE_DENIED")
    need(case_id(selected_case),"DISCLOSURE_CASE_DENIED")
    chosen=next((x for x in p["cases"] if x["case_id"]==selected_case),None)
    need(chosen is not None,"DISCLOSURE_CASE_DENIED")
    need(type(export_json) is bytes and 0<len(export_json)<=MAX_EXPORT_BYTES,"EXPORT_INVALID")
    need(raw_digest(export_json)==chosen["export_sha256"],"DISCLOSURE_EXPORT_PIN_MISMATCH")
    try:
        proof=verify(json_bytes(chosen["expected_ref"]),chosen["export_sha256"],export_json)
    except ProofError as e:
        # Fixed code only. Never return free text or locator from a rejected payload.
        raise DisclosureError("CONTENT_PROOF_"+e.code) from None
    need(proof["resolved_model"]["revision_digest"]==chosen["revision_digest"],"DISCLOSURE_REVISION_MISMATCH")
    return {"profile":RECEIPT_PROFILE,"case_id":selected_case,
        "policy_sha256":expected_policy_sha256,"export_sha256":chosen["export_sha256"],
        "registry_revision":proof["resolved_model"]["registry_revision"],
        "revision_digest":chosen["revision_digest"],"assertion_count":len(proof["artifact_assertions"]),
        "scope":"synthetic-only","recipient":recipient,"purpose":purpose,"channel":channel,
        "fixture_policy_match":True,"content_membership_verified":True,
        "trust_anchor_authenticated":False,"owner_approval_verified":False,
        "disclosure_authorized":False,"redistribution_authorized":False,"publication_authority":False,
        "source_authenticity_verified":False,"artifact_bytes_verified":False,"license_clearance_verified":False,
        "current_eligibility_verified":False,"execution_authority":False,"import_authority":False}
