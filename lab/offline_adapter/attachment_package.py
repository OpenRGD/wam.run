"""EXEC-001B.2: local candidate packaging/conformance, not a private replay dispatcher or custody service.

All expectations and the envelope commitment function come from the trusted lab caller.
No DB, persistence, uploaded code, network or new semantic verifier.
"""
import hashlib
from pathlib import Path
import platform
import re
import shutil
import sys

import conformance as offline
import mock_adapter
import actual_export_trust as engine
import documentary_trust_lab as trust
import resource_admission as admission
import run_evidence_binding
import model_ref_resolver
import revision_content_proof
import disclosure_boundary
import transfer_budget as budget

PROFILE = "wam-private-attachment-replay-v4-candidate"  # Reserved by regia; local proposal only.
V3 = "wam-private-bounded-replay-v3-candidate"
V2 = "wam-private-actual-export-replay-v2-candidate"
ROLES = ("protocol", "stimulus", "trace")
FIELDS = "profile manifest v3_inputs scope selection attachments"
SCOPE_FIELDS = "source_ref attempt_ref envelope_digest record_digest"
SELECTION_FIELDS = "expected_run_id expected_adapter_revision expected_protocol_revision expected_stimulus_digest"
V2_FIELDS = ("profile manifest expected_ref_hex expected_context_digest expected_export_digest "
             "expected_disclosure_digest disclosure_policy_hex case_id recipient purpose channel "
             "expected_policy_digest evaluated_at")
PINS = {
    "conformance": (offline, "37b7642e2e757e835eb23b48c488c299664be0e7"),
    "mock_adapter": (mock_adapter, "8bd102a5c0c5c932bbcc53b35d6821ad4b1ad279"),
    "actual_export_trust": (engine, "1922be906b9000cbdb7e737801e5f1bbb0e77726"),
    "documentary_trust_lab": (trust, "e47c310b457dad4ea3062eaebb695afae18713d8"),
    "resource_admission": (admission, "06d6e46a0a2e37a75b299e611f7831196d7050f4"),
    "run_evidence_binding": (run_evidence_binding, "51687db0f7ebf9fdce2e4c09493bc94a6ad263c0"),
    "model_ref_resolver": (model_ref_resolver, "9ef50417ed48ac67a09a8c16a66b5df3959a912f"),
    "revision_content_proof": (revision_content_proof, "74a186a5b1e4c22b319f57d2ab7bce726da87ab1"),
    "disclosure_boundary": (disclosure_boundary, "0638680714ac2d7471fd21badee6b93aaedae9fb"),
    "transfer_budget": (budget, "bb3aff94cda457bf23897defd94a13c4303536d7"),
}
PROTOCOL_BLOB = "ded6c3bbe54e7073acf83b5f932cad5a76fcfdca"
HEX = re.compile(r"[0-9a-f]*")

class PackageError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(ok, code):
    if not ok:
        raise PackageError(code)

def shape(obj, fields, code):
    need(type(obj) is dict and set(obj) == set(fields.split()), code)

def pin(value):
    need(type(value) is str and offline.PIN.fullmatch(value) is not None, "PACKAGE_PIN_INVALID")

def label(value):
    need(type(value) is str and offline.RUN_ID.fullmatch(value) is not None, "PACKAGE_SCOPE_LABEL")

def blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+bytes([0])+data).hexdigest()

def fingerprint(path, expected=None):
    data = path.read_bytes()
    git = blob(data)
    if expected is not None:
        need(git == expected, "PACKAGE_SOURCE_PIN_MISMATCH")
    return {"git_blob":git, "sha256":trust.sha(data)}

def executable_sha(path):
    # Trusted local executable, not an uploaded dependency or incoming path.
    with Path(path).open("rb") as f:
        return "sha256:"+hashlib.file_digest(f,"sha256").hexdigest()

def local_manifest():
    sources = {name:fingerprint(Path(module.__file__).resolve(),expected)
               for name,(module,expected) in PINS.items()}
    sources["protocol_fixture"] = fingerprint(offline.PROTOCOL,PROTOCOL_BLOB)
    sources["attachment_package"] = fingerprint(Path(__file__).resolve())
    openssl = shutil.which("openssl")
    need(openssl is not None, "PACKAGE_VERIFIER_UNAVAILABLE")
    return {"budget_profile":budget.PROFILE, "sources":sources,
            "runtime":{"python":platform.python_implementation()+" "+platform.python_version(),
                       "python_binary_sha256":executable_sha(sys.executable),
                       "openssl_binary_sha256":executable_sha(openssl)}}

def canonical(obj):
    try:
        return engine.raw(obj)
    except (ValueError,TypeError,UnicodeError,RecursionError):
        raise PackageError("PACKAGE_CANONICAL_JSON") from None

def parse_canonical(data):
    # Caller must apply byte and lexical budget before this function.
    obj=trust.load(data,budget.MAX_INPUTS)
    need(canonical(obj)==data,"PACKAGE_CANONICAL_JSON")
    return obj

def scope_shape(scope):
    shape(scope,SCOPE_FIELDS,"PACKAGE_SCOPE_SHAPE")
    label(scope["source_ref"])
    label(scope["attempt_ref"])
    pin(scope["envelope_digest"])
    pin(scope["record_digest"])

def selection_shape(selection):
    shape(selection,SELECTION_FIELDS,"PACKAGE_SELECTION_SHAPE")
    label(selection["expected_run_id"])
    for k in ("expected_adapter_revision","expected_protocol_revision","expected_stimulus_digest"):
        pin(selection[k])

def v3_shape(v3):
    shape(v3,"profile manifest v2_inputs","PACKAGE_V3_SHAPE")
    need(v3["profile"]==V3 and type(v3["manifest"]) is dict,"PACKAGE_V3_PROFILE")
    v2=v3["v2_inputs"]
    shape(v2,V2_FIELDS,"PACKAGE_V2_SHAPE")
    need(v2["profile"]==V2 and type(v2["manifest"]) is dict,"PACKAGE_V2_PROFILE")
    # Historical manifest validation belongs to the existing private v3 dispatcher.
    # This local check requires exact independent v3 bytes, not a new v3 verifier.
    for k in ("expected_context_digest","expected_export_digest","expected_disclosure_digest","expected_policy_digest"):
        pin(v2[k])
    for k in ("case_id","recipient","purpose","channel","evaluated_at"):
        val=v2[k]
        budget.need(type(val) is str and len(val)<=256,"RESOURCE_SELECTION")
        try:
            budget.need(len(val.encode("utf-8"))<=1024,"RESOURCE_SELECTION")
        except UnicodeError:
            raise budget.BudgetError("RESOURCE_SELECTION") from None
    return v2

def checked_hex(value, maximum, code, *, empty=False):
    # Validate encoded length before bytes.fromhex allocation.
    need(type(value) is str and (empty or bool(value)) and len(value)%2==0 and
         len(value)<=2*maximum and HEX.fullmatch(value) is not None,code)
    return len(value)//2

def make_package(*, v3_raw, scope, selection, attachments, manifest):
    """Trusted local fixture builder only. No inputs fetched, signed or persisted.
    A future regia caller provides its existing exact v3 object, not a second copy.
    """
    budget.inspect_inputs(v3_raw)
    v3=parse_canonical(v3_raw)
    v3_shape(v3)
    scope_shape(scope)
    selection_shape(selection)
    need(type(attachments) is dict and set(attachments)==set(ROLES),"PACKAGE_ROLE_SET")
    sizes=[budget.bounded(attachments[role],budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES") for role in ROLES]
    budget.need(sum(sizes)<=budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    need(all(sizes),"PACKAGE_ATTACHMENT_EMPTY")
    # Calculate complete canonical length before hex expansion and attachment hashing.
    # Fixed-width digest placeholders and exact byte_length make this bound exact.
    entries=[{"role":role,"byte_length":n,"sha256":"sha256:"+"0"*64,"bytes_hex":""}
             for role,n in zip(ROLES,sizes)]
    outer={"profile":PROFILE,"manifest":manifest,"v3_inputs":v3,
           "scope":scope,"selection":selection,"attachments":entries}
    expected_size=len(canonical(outer))+2*sum(sizes)
    budget.need(expected_size<=budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    for e in entries:
        data=attachments[e["role"]]
        budget.inspect_inputs(data)
        e["sha256"]=trust.sha(data)
        e["bytes_hex"]=data.hex()
    data=canonical(outer)
    need(len(data)==expected_size,"PACKAGE_SERIALIZED_SIZE_MISMATCH")
    budget.inspect_inputs(data)
    return data

def decode_package(data, *, parts, expected_v3_raw, expected_scope, expected_selection,
                   expected_manifest, envelope_commitment):
    """Bound and bind proposed wrapper to independent selection and actual supplied bytes.

    envelope_commitment is a trusted caller-supplied existing commitment implementation.
    Regia must reuse its existing envelope framing; this module does not define another.
    No read-back or persistence claim is made by this in-memory check.
    """
    budget.bounded(data,budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    budget.bounded(expected_v3_raw,budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    transfer=budget.inspect_envelope(parts)
    inspected=budget.inspect_inputs(data)
    budget.need(transfer["envelope_bytes"]+len(data)+11*4<=budget.MAX_IPC_REQUEST,"RESOURCE_IPC_BYTES")
    outer=parse_canonical(data)
    shape(outer,FIELDS,"PACKAGE_SHAPE")
    need(outer["profile"]==PROFILE,"PACKAGE_PROFILE")
    v2=v3_shape(outer["v3_inputs"])
    v3_raw=canonical(outer["v3_inputs"])
    need(v3_raw==expected_v3_raw,"PACKAGE_V3_SELECTION_MISMATCH")
    scope_shape(outer["scope"])
    scope_shape(expected_scope)
    selection_shape(outer["selection"])
    selection_shape(expected_selection)
    need(outer["scope"]==expected_scope,"PACKAGE_SCOPE_MISMATCH")
    need(outer["selection"]==expected_selection,"PACKAGE_SELECTION_MISMATCH")
    need(type(outer["manifest"]) is dict and outer["manifest"]==expected_manifest,"PACKAGE_MANIFEST_MISMATCH")

    entries=outer["attachments"]
    need(type(entries) is list,"PACKAGE_ATTACHMENTS_SHAPE")
    # Exactly three roles, ordered; reject missing/extra/duplicate before decoding.
    need(len(entries)==len(ROLES),"PACKAGE_ROLE_COUNT")
    seen=set()
    sizes=[]
    for e in entries:
        shape(e,"role byte_length sha256 bytes_hex","PACKAGE_ATTACHMENT_SHAPE")
        role=e["role"]
        need(type(role) is str and role in ROLES,"PACKAGE_ROLE_UNKNOWN")
        need(role not in seen,"PACKAGE_ROLE_DUPLICATE")
        seen.add(role)
        need(type(e["byte_length"]) is int and 0<=e["byte_length"]<=budget.MAX_INPUTS,
             "PACKAGE_ATTACHMENT_LENGTH")
        pin(e["sha256"])
        n=checked_hex(e["bytes_hex"],budget.MAX_INPUTS,"PACKAGE_ATTACHMENT_HEX",empty=True)
        need(n==e["byte_length"],"PACKAGE_ATTACHMENT_LENGTH_MISMATCH")
        need(n>0,"PACKAGE_ATTACHMENT_EMPTY")
        sizes.append(n)
    need(tuple(e["role"] for e in entries)==ROLES,"PACKAGE_ROLE_ORDER")
    budget.need(sum(sizes)<=budget.MAX_INPUTS,"RESOURCE_INPUT_BYTES")
    checked_hex(v2["disclosure_policy_hex"],budget.MAX_DISCLOSURE_POLICY,"PACKAGE_DISCLOSURE_HEX")
    checked_hex(v2["expected_ref_hex"],budget.SLOT_LIMITS[1],"PACKAGE_MODELREF_HEX")
    # All lengths and encodings checked before decoding. Charge complete outer JSON,
    # decoded disclosure and all decoded role lexical work once, plus envelope.
    decoded={e["role"]:bytes.fromhex(e["bytes_hex"]) for e in entries}
    disclosure=bytes.fromhex(v2["disclosure_policy_hex"])
    ref=bytes.fromhex(v2["expected_ref_hex"])
    disc_usage=budget.inspect_disclosure(disclosure)
    role_usage={role:budget.inspect_inputs(decoded[role]) for role in ROLES}
    total=budget.combined_tokens(transfer["envelope_tokens"],inspected["tokens"],
                                 disc_usage["tokens"],*(role_usage[x]["tokens"] for x in ROLES))
    usage={"profile":budget.PROFILE,**transfer,"inputs":inspected,"disclosure":disc_usage,
           "attachments":role_usage,"total_tokens":total,
           "ipc_request_bytes":transfer["envelope_bytes"]+len(data)+11*4}

    # Byte/lexical gate precedes all hashing, selected-source/runtime verification
    # and semantic work. Manifest equality alone is not software authenticity.
    need(canonical(outer["manifest"])==canonical(local_manifest()),"PACKAGE_VERIFIER_MANIFEST_MISMATCH")
    need(parts[0] is not None,"PACKAGE_RECORD_MISSING")
    need(parts[1]==ref,"PACKAGE_MODELREF_MISMATCH")
    need(all(parts[i] is not None for i in range(8)),"PACKAGE_ENVELOPE_INCOMPLETE")
    need(trust.sha(parts[0])==expected_scope["record_digest"],"PACKAGE_RECORD_DIGEST_MISMATCH")
    need(callable(envelope_commitment),"PACKAGE_COMMITMENT_REQUIRED")
    need(envelope_commitment(parts)==expected_scope["envelope_digest"],"PACKAGE_ENVELOPE_DIGEST_MISMATCH")
    for e in entries:
        need(trust.sha(decoded[e["role"]])==e["sha256"],"PACKAGE_ATTACHMENT_DIGEST_MISMATCH")
    need(trust.sha(decoded["protocol"])==expected_selection["expected_protocol_revision"],
         "PACKAGE_PROTOCOL_DIGEST_MISMATCH")
    need(trust.sha(decoded["stimulus"])==expected_selection["expected_stimulus_digest"],
         "PACKAGE_STIMULUS_DIGEST_MISMATCH")
    need(expected_selection["expected_adapter_revision"]==offline.local_selection()["expected_adapter_revision"] and
         expected_selection["expected_protocol_revision"]==offline.local_selection()["expected_protocol_revision"],
         "PACKAGE_LOCAL_DEPENDENCY_MISMATCH")
    # Reconstruct existing semantic verifier arguments from selected v3 input and
    # the ten original slots. Do not fetch or derive new expected pins.
    documentary=dict(record_raw=parts[0],expected_ref_raw=ref,snapshot_raw=parts[2],context_raw=parts[3],
                     export_raw=parts[4],policy_raw=parts[5],owner_statement_raw=parts[6],
                     owner_signature=parts[7],reviewer_statement_raw=parts[8],reviewer_signature=parts[9],
                     disclosure_policy_raw=disclosure)
    for k in ("expected_context_digest","expected_export_digest","expected_disclosure_digest",
              "expected_policy_digest","case_id","recipient","purpose","channel","evaluated_at"):
        documentary[k]=v2[k]
    return outer,decoded,documentary,usage

def review_package(data, **selected):
    """No receipt creation. Existing EXEC-001A checks exact evidence and record fields."""
    outer,decoded,documentary,usage=decode_package(data,**selected)
    receipt,local=offline.review_fixture(protocol_raw=decoded["protocol"],
        stimulus_raw=decoded["stimulus"],trace_raw=decoded["trace"],
        **outer["selection"],**documentary)
    need(all(receipt[k] is False and local[k] is False for k in engine.AUTH_FLAGS),
         "PACKAGE_UNEXPECTED_AUTHORITY")
    summary={"profile":PROFILE,"record_class":trust.CLASS,"package_sha256":trust.sha(data),
             "scope":outer["scope"],"selection":outer["selection"],
             "v3_inputs_sha256":trust.sha(canonical(outer["v3_inputs"])),
             "manifest_sha256":trust.sha(canonical(outer["manifest"])),
             "attachment_commitments":[{k:e[k] for k in ("role","byte_length","sha256")}
                                       for e in outer["attachments"]],
             "attachment_bytes_and_roles_match":True,
             "availability":"provided_for_local_check",
             "durable_custody_established":False,"custodian_authenticated":False,
             "historical_replay_established":False,"readback_established":False,
             "eligibility":"unknown","documentary_review":receipt["documentary_review"],
             "semantic_outcome":local["outcome"],"budget_usage":usage,
             **{k:False for k in engine.AUTH_FLAGS},
             "disclosure_authorized":False,"redistribution_authorized":False}
    result={"documentary":receipt,"local_conformance":local,"attachment_conformance":summary}
    budget.inspect_result(canonical(result))
    return result
