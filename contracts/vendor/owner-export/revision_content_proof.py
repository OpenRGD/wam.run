"""Synthetic-only offline revision content proof; no authority or artifact access."""
import hashlib
import json
import re
from model_ref_resolver import resolve_model_ref, ResolutionError

PROFILE = "wam-revision-content-proof-v1-candidate"
ARTIFACT_DOMAIN = "wam-artifact-assertion-v1"
REVISION_DOMAIN = "wam-model-revision-v1"
MAX_EXPORT_BYTES = 16 * 1024 * 1024
MAX_ARTIFACTS = 256
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
PIN = re.compile(r"(?:git:[0-9a-f]{40}|sha256:[0-9a-f]{64})")
MODEL = re.compile(r"wam:fixture-[a-z0-9]+(?:-[a-z0-9]+)*")
KEY = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
URI = re.compile(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?(?:/[^\s?#]*)?")
ARTIFACT_FIELDS = ("model_id","artifact_kind","artifact_key","origin_revision","availability",
    "locator","declared_sha256","license_statement","license_source_uri","license_source_revision",
    "source_uri","source_revision","source_locator","catalog_dataset_id","assertion_basis")
REVISION_FIELDS = ("model_id","revision","predecessor_revision","predecessor_digest","scope",
    "classification_revision","coupling","substrate","inference_mode","architecture_basis",
    "architecture_summary","source_uri","source_revision","source_locator","source_paper_id","change_reason")

class ProofError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(condition, code):
    if not condition:
        raise ProofError(code)

def match(pattern, x):
    return type(x) is str and pattern.fullmatch(x) is not None

def shape(value, keys):
    return type(value) is dict and set(value) == set(keys)

def raw_digest(raw):
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def framed_sha256(fields):
    """Portable content commitment. Null and empty remain distinct, no normalization."""
    h = hashlib.sha256()
    for v in fields:
        if v is None:
            h.update(b"-1:")
        else:
            need(type(v) is str and "\x00" not in v, "FIELD_INVALID")
            try:
                raw = v.encode("utf-8", "strict")
            except UnicodeError:
                raise ProofError("FIELD_INVALID") from None
            h.update(str(len(raw)).encode("ascii") + b":" + raw)
    return "sha256:" + h.hexdigest()

def _pairs(items):
    result = {}
    for k,v in items:
        need(k not in result, "EXPORT_INVALID")
        result[k] = v
    return result

def _invalid(_):
    raise ProofError("EXPORT_INVALID")

def _bounded_int(value):
    # All wire numbers are bounded 32-bit revision integers; reject huge
    # lexical numbers before conversion even on Python versions without a digit cap.
    need(len(value)<=11,"EXPORT_INVALID")
    return int(value)

def load(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_EXPORT_BYTES, "EXPORT_INVALID")
    try:
        # All scalar content is checked again by the typed validators.
        return json.loads(raw.decode("utf-8","strict"), object_pairs_hook=_pairs,
                          parse_int=_bounded_int,parse_float=_invalid,parse_constant=_invalid)
    except (ValueError, RecursionError, UnicodeError):
        raise ProofError("EXPORT_INVALID") from None

def json_bytes(x):
    return json.dumps(x,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")

def text(x, limit, code, nullable=False):
    if x is None and nullable:
        return
    need(type(x) is str and 0 < len(x) <= limit and bool(x.strip(" ")) and "\x00" not in x, code)
    try:
        x.encode("utf-8","strict")
    except UnicodeError:
        raise ProofError(code) from None

def pin(x, code, nullable=False):
    need((nullable and x is None) or match(PIN,x),code)

def digest(x, code, nullable=False):
    need((nullable and x is None) or match(DIGEST,x),code)

def uuid(x, code):
    need(x is None or match(UUID,x),code)

def uri(x, code, nullable=False):
    if nullable and x is None:
        return
    text(x,2048,code)
    need(match(URI,x),code)
    # Candidate intentionally restricted to synthetic locator namespace.
    # Do not dereference or reinterpret the locator, including license locators.
    from urllib.parse import urlsplit
    try:
        u=urlsplit(x)
        host=u.hostname
        port=u.port
    except ValueError:
        raise ProofError(code) from None
    need(host is not None and (host=="example.invalid" or host.endswith(".example.invalid"))
         and port in (None,443) and u.username is None and u.password is None,code)

def model(x,code):
    need(match(MODEL,x) and len(x)<=128,code)

def integer(x,code):
    need(type(x) is int and 1<=x<=2147483647,code)

def assertion_digest(a):
    """Validate all exact assertion fields, then recompute the declaration hash."""
    code="ASSERTION_INVALID"
    need(shape(a,ARTIFACT_FIELDS+("artifact_ref",)),code)
    model(a["model_id"],code)
    need(a["artifact_kind"] in ("code","weights","dataset","configuration"),code)
    need(match(KEY,a["artifact_key"]) and len(a["artifact_key"])<=124,code)
    pin(a["origin_revision"],code,True)
    need(a["availability"] in ("unknown","reported_available","reported_unavailable","restricted"),code)
    uri(a["locator"],code,True)
    need(a["availability"]!="reported_available" or a["locator"] is not None,code)
    digest(a["declared_sha256"],code,True)
    text(a["license_statement"],4096,code,True)
    uri(a["license_source_uri"],code,True)
    pin(a["license_source_revision"],code,True)
    license_values=(a["license_statement"],a["license_source_uri"],a["license_source_revision"])
    need(all(x is None for x in license_values) or all(x is not None for x in license_values),code)
    uri(a["source_uri"],code)
    pin(a["source_revision"],code)
    text(a["source_locator"],1024,code)
    uuid(a["catalog_dataset_id"],code)
    need(a["catalog_dataset_id"] is None or a["artifact_kind"]=="dataset",code)
    text(a["assertion_basis"],8192,code)
    digest(a["artifact_ref"],code)
    return framed_sha256([ARTIFACT_DOMAIN]+[a[k] for k in ARTIFACT_FIELDS])

def revision_digest(r):
    """Validate the revision preimage and its sealed ordered assertion references."""
    code="REVISION_INVALID"
    need(shape(r,REVISION_FIELDS+("artifact_refs","revision_digest")),code)
    model(r["model_id"],code)
    integer(r["revision"],code)
    if r["revision"]==1:
        need(r["predecessor_revision"] is None and r["predecessor_digest"] is None,code)
    else:
        integer(r["predecessor_revision"],code)
        need(r["predecessor_revision"]==r["revision"]-1,code)
        digest(r["predecessor_digest"],code)
    need(r["scope"] in ("core","enabling-world-model","boundary-candidate","out-of-scope","unknown"),code)
    pin(r["classification_revision"],code)
    for k in ("coupling","substrate","inference_mode"):
        text(r[k],128,code)
    need(r["architecture_basis"] in ("publisher_reported","third_party_reported","curator_inferred","unknown"),code)
    text(r["architecture_summary"],16384,code)
    uri(r["source_uri"],code)
    pin(r["source_revision"],code)
    text(r["source_locator"],1024,code)
    uuid(r["source_paper_id"],code)
    text(r["change_reason"],8192,code)
    refs=r["artifact_refs"]
    need(type(refs) is list and len(refs)<=MAX_ARTIFACTS,code)
    for x in refs:
        digest(x,code)
    need(refs==sorted(set(refs)),code)
    digest(r["revision_digest"],code)
    scalar=[str(r[k]) if type(r[k]) is int else r[k] for k in REVISION_FIELDS]
    return framed_sha256([REVISION_DOMAIN]+scalar+[str(len(refs))]+refs)

def _snapshot_bytes(snap):
    # Preflight shape and size before reserializing an untrusted nested object.
    # Frozen resolver remains the authority for snapshot syntax/commitments.
    code="SNAPSHOT_INVALID"
    need(shape(snap,("profile","registry_revision","members")),code)
    need(type(snap["profile"]) is str and len(snap["profile"])<=128,code)
    digest(snap["registry_revision"],code)
    members=snap["members"]
    need(type(members) is list and len(members)<=4096,code)
    for m in members:
        need(shape(m,("model_id","revision","revision_digest")),code)
        need(type(m["model_id"]) is str and len(m["model_id"])<=128,code)
        integer(m["revision"],code)
        digest(m["revision_digest"],code)
    return json_bytes(snap)

def verify(expected_ref_json, expected_export_sha256, export_json, required_artifact_ref=None):
    """Verify exact caller-pinned synthetic export bytes, content and full membership.

    The caller must independently obtain the expected ModelRef and export hash.
    This function cannot authenticate their provenance or confer any authority.
    """
    digest(expected_export_sha256,"EXPECTED_EXPORT_PIN_INVALID")
    if required_artifact_ref is not None:
        digest(required_artifact_ref,"ARTIFACT_REQUEST_INVALID")
    need(type(export_json) is bytes and 0<len(export_json)<=MAX_EXPORT_BYTES,"EXPORT_INVALID")
    need(raw_digest(export_json)==expected_export_sha256,"EXPORT_DIGEST_MISMATCH")
    export=load(export_json)
    need(shape(export,("profile","snapshot","revision","assertions")) and export["profile"]==PROFILE,"EXPORT_INVALID")
    snap=export["snapshot"]
    try:
        resolved=resolve_model_ref(expected_ref_json,_snapshot_bytes(snap))
    except ResolutionError as e:
        raise ProofError(e.code) from None
    # Guard the whole snapshot: no real model identity in a synthetic candidate export.
    for item in snap["members"]:
        model(item["model_id"],"SYNTHETIC_MODEL_REQUIRED")
    r=export["revision"]
    rd=revision_digest(r)
    need(r["model_id"]==resolved["model_id"] and r["revision"]==resolved["model_revision"],"REVISION_REFERENCE_MISMATCH")
    need(rd==r["revision_digest"],"REVISION_DIGEST_MISMATCH")
    need(rd==resolved["revision_digest"],"REVISION_REFERENCE_MISMATCH")
    assertions=export["assertions"]
    need(type(assertions) is list and len(assertions)<=MAX_ARTIFACTS,"ASSERTION_SET_INVALID")
    refs=[]
    slots=set()
    by_ref={}
    for a in assertions:
        ad=assertion_digest(a)
        need(a["model_id"]==r["model_id"],"ASSERTION_MODEL_MISMATCH")
        need(ad==a["artifact_ref"],"ASSERTION_DIGEST_MISMATCH")
        slot=(a["artifact_kind"],a["artifact_key"])
        need(slot not in slots,"ASSERTION_SLOT_CONFLICT")
        slots.add(slot)
        need(not refs or ad>refs[-1],"ASSERTION_SET_INVALID")
        refs.append(ad)
        by_ref[ad]={"artifact_ref":ad,"artifact_kind":a["artifact_kind"],"artifact_key":a["artifact_key"],
                    "declared_sha256":a["declared_sha256"],"availability_declaration":a["availability"],
                    "license_declaration":a["license_statement"]}
    need(refs==r["artifact_refs"],"ASSERTION_SET_MISMATCH")
    if required_artifact_ref is not None:
        need(required_artifact_ref in by_ref,"ARTIFACT_NOT_IN_REVISION")
    return {"profile":PROFILE,"scope":"synthetic_only","resolved_model":resolved,
            "export_sha256":expected_export_sha256,"revision_content_commitment_verified":True,
            "snapshot_commitment_verified":True,"sealed_assertion_membership_verified":True,
            "artifact_assertions":[by_ref[x] for x in refs],
            "requested_assertion":by_ref.get(required_artifact_ref),
            "predecessor_history_verified":False,"trust_anchor_authenticated":False,
            "owner_approval_verified":False,"source_authenticity_verified":False,
            "source_bytes_verified":False,"artifact_bytes_verified":False,
            "license_clearance_verified":False,"artifact_access_verified":False,
            "current_eligibility_verified":False,"execution_authority":False,
            "publication_authority":False,"import_authority":False}
