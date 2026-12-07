"""Synthetic-only consumer trust lab. Not an owner wire contract, real trust root or authority."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from model_ref_resolver import resolve_model_ref, ResolutionError

PROFILE = "wam-documentary-trust-lab-v1"
POLICY = "wam-synthetic-trust-policy-v1"
EXPORT = "wam-synthetic-export-placeholder-v1"
CLASS = "synthetic-fixture"
MODELS = {"wam:fixture-alpha", "wam:fixture-beta"}
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
HEXKEY = re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
PRINCIPAL = re.compile(r"fixture:[a-z0-9][a-z0-9-]{0,62}")
SPKI_PREFIX = bytes.fromhex("302a300506032b6570032100")
DOMAIN = b"wam-documentary-trust-lab-v1\x00"
MAX_BYTES = 2 * 1024 * 1024

class TrustError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(ok, code):
    if not ok:
        raise TrustError(code)

def sha(raw):
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def digest(v):
    need(type(v) is str and DIGEST.fullmatch(v) is not None, "INVALID_DIGEST")

def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "DUPLICATE_KEY")
        out[k] = v
    return out

def bad_number(_):
    raise TrustError("INVALID_NUMBER")

def load(raw, limit=MAX_BYTES):
    need(type(raw) is bytes and 0 < len(raw) <= limit, "INVALID_BYTES")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                          parse_float=bad_number, parse_constant=bad_number)
    except TrustError:
        raise
    except (ValueError, RecursionError):
        raise TrustError("INVALID_JSON") from None

def shape(v, keys):
    need(type(v) is dict and set(v) == set(keys.split()), "INVALID_SHAPE")

def timestamp(v, code="INVALID_TIME"):
    need(type(v) is str and UTC.fullmatch(v) is not None, code)
    try:
        return datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise TrustError(code) from None

def model_shape(v, resolved):
    shape(v, "model_id registry_revision canonical_url model_revision revision_digest")
    need(type(v["model_revision"]) is int and v == resolved, "MODEL_BINDING_MISMATCH")

def synthetic(v, profile):
    need(v["profile"] == profile, "UNSUPPORTED_PROFILE")
    need(v["record_class"] == CLASS, "NON_SYNTHETIC_DISABLED")

def spki(key_hex):
    need(type(key_hex) is str and HEXKEY.fullmatch(key_hex) is not None, "INVALID_ED25519_KEY")
    return SPKI_PREFIX + bytes.fromhex(key_hex)

def policy_keys(policy_raw, expected_policy_digest, evaluated_at):
    """External expected digest and time must come from trusted fixture configuration."""
    digest(expected_policy_digest)
    p = load(policy_raw, 65536)
    need(sha(policy_raw) == expected_policy_digest, "POLICY_PIN_MISMATCH")
    shape(p, "profile record_class valid_from valid_until keys")
    synthetic(p, POLICY)
    now = timestamp(evaluated_at, "EVALUATION_TIME_REQUIRED")
    start, end = timestamp(p["valid_from"]), timestamp(p["valid_until"])
    need(start < end, "INVALID_POLICY_WINDOW")
    need(start <= now < end, "POLICY_OUTSIDE_WINDOW")
    need(type(p["keys"]) is list and 1 <= len(p["keys"]) <= 16, "INVALID_KEYS")
    keys, principal_roles = {}, {}
    for k in p["keys"]:
        shape(k, "key_id public_key_hex principal role model_ids valid_from valid_until revoked")
        digest(k["key_id"])
        need(sha(spki(k["public_key_hex"])) == k["key_id"], "KEY_ID_MISMATCH")
        need(k["key_id"] not in keys, "DUPLICATE_KEY_ID")
        need(type(k["principal"]) is str and PRINCIPAL.fullmatch(k["principal"]) is not None, "INVALID_PRINCIPAL")
        need(k["role"] in ("owner_exporter", "consumer_reviewer"), "INVALID_ROLE")
        need(principal_roles.get(k["principal"], k["role"]) == k["role"], "ROLE_SEPARATION_REQUIRED")
        principal_roles[k["principal"]] = k["role"]
        scope = k["model_ids"]
        need(type(scope) is list and 1 <= len(scope) <= len(MODELS) and
             all(type(x) is str and x in MODELS for x in scope) and len(set(scope)) == len(scope), "INVALID_SCOPE")
        ks, ke = timestamp(k["valid_from"]), timestamp(k["valid_until"])
        need(ks < ke and type(k["revoked"]) is bool, "INVALID_KEY_POLICY")
        keys[k["key_id"]] = (k, ks, ke)
    return keys, now

def verify_signature(statement_raw, signature, public_key_hex):
    """Ed25519 through local OpenSSL; fixed SPKI algorithm and exact signed bytes."""
    need(type(signature) is bytes and len(signature) == 64, "INVALID_SIGNATURE")
    der = spki(public_key_hex)
    openssl = shutil.which("openssl")
    need(openssl is not None, "SIGNATURE_ENGINE_UNAVAILABLE")
    try:
        with tempfile.TemporaryDirectory(prefix="wam-synthetic-verify-") as tmp:
            root = Path(tmp)
            (root / "key.der").write_bytes(der)
            (root / "statement").write_bytes(DOMAIN + statement_raw)
            (root / "signature").write_bytes(signature)
            result = subprocess.run([openssl, "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                                     "-inkey", str(root / "key.der"), "-rawin", "-in", str(root / "statement"),
                                     "-sigfile", str(root / "signature")],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise TrustError("SIGNATURE_ENGINE_FAILURE") from None
    need(result.returncode == 0, "SIGNATURE_INVALID")

def check_statement(statement_raw, signature, role, keys, now, binding, owner_statement_digest):
    s = load(statement_raw, 16384)
    shape(s, "profile record_class role decision key_id policy_digest export_digest context_digest model owner_statement_digest declared_at source_locator")
    synthetic(s, PROFILE)
    need(s["role"] == role, "ROLE_MISMATCH")
    need(s["decision"] in (("attest",) if role == "owner_exporter" else ("accept", "reject")), "INVALID_DECISION")
    for field in ("policy_digest", "export_digest", "context_digest"):
        digest(s[field])
        need(s[field] == binding[field], "STATEMENT_BINDING_MISMATCH")
    model_shape(s["model"], binding["model"])
    need(s["owner_statement_digest"] == owner_statement_digest, "OWNER_STATEMENT_MISMATCH")
    if s["declared_at"] is not None:
        timestamp(s["declared_at"], "INVALID_DECLARED_TIME")
    need(type(s["source_locator"]) is str and s["source_locator"].startswith("fixture:") and
         8 < len(s["source_locator"]) <= 256, "INVALID_FIXTURE_SOURCE")
    digest(s["key_id"])
    need(s["key_id"] in keys, "UNKNOWN_KEY")
    k, start, end = keys[s["key_id"]]
    need(k["role"] == role, "KEY_ROLE_MISMATCH")
    need(binding["model"]["model_id"] in k["model_ids"], "KEY_SCOPE_DENIED")
    need(not k["revoked"], "KEY_REVOKED")
    # Claimed issuance time cannot override the externally selected policy evaluation time.
    need(start <= now < end, "KEY_OUTSIDE_WINDOW")
    verify_signature(statement_raw, signature, k["public_key_hex"])
    return s, k

def review_synthetic_export(*, export_raw, snapshot_raw, expected_ref_raw, context_raw,
                            expected_context_digest, policy_raw, expected_policy_digest,
                            evaluated_at, owner_statement_raw, owner_signature,
                            reviewer_statement_raw=None, reviewer_signature=None):
    """Documentary test receipt only. Never accept an actual export or authorize execution.

    Expected ref, context digest, policy digest and evaluation time are independent caller
    inputs, not inferred from the package or statements. The caller/runtime must protect
    these inputs. This lab does not establish a real trust root, freshness or trusted time.
    """
    keys, now = policy_keys(policy_raw, expected_policy_digest, evaluated_at)
    try:
        resolved = resolve_model_ref(expected_ref_raw, snapshot_raw)
    except ResolutionError as e:
        raise TrustError(e.code) from None
    need(resolved["model_id"] in MODELS, "NON_SYNTHETIC_DISABLED")
    digest(expected_context_digest)
    context = load(context_raw)
    need(sha(context_raw) == expected_context_digest, "CONTEXT_PIN_MISMATCH")
    shape(context, "profile record_class model artifacts adapter_revisions protocol_revisions")
    synthetic(context, "wam-run-binding-context-v1-candidate")
    model_shape(context["model"], resolved)
    export = load(export_raw)
    shape(export, "profile record_class model label")
    synthetic(export, EXPORT)
    model_shape(export["model"], resolved)
    need(export["label"] == "synthetic-placeholder-not-owner-export", "INVALID_FIXTURE_EXPORT")
    binding = {"policy_digest": expected_policy_digest, "export_digest": sha(export_raw),
               "context_digest": expected_context_digest, "model": resolved}
    owner, owner_key = check_statement(owner_statement_raw, owner_signature, "owner_exporter",
                                       keys, now, binding, None)
    need((reviewer_statement_raw is None) == (reviewer_signature is None), "REVIEW_PAIR_REQUIRED")
    reviewer, review_key = None, None
    if reviewer_statement_raw is not None:
        reviewer, review_key = check_statement(reviewer_statement_raw, reviewer_signature,
            "consumer_reviewer", keys, now, binding, sha(owner_statement_raw))
        need(owner["key_id"] != reviewer["key_id"] and owner_key["principal"] != review_key["principal"],
             "ROLE_SEPARATION_REQUIRED")
    review = "missing" if reviewer is None else "accepted_in_fixture" if reviewer["decision"] == "accept" else "rejected_in_fixture"
    return dict(binding, profile=PROFILE, record_class=CLASS, evaluated_at=evaluated_at,
                integrity="selected_fixture_bytes_match", authenticity="not_established",
                provenance="declared_only", authority="synthetic_policy_only", eligibility="unknown",
                policy_freshness="not_established", evaluation_time_trust="not_established",
                owner_signature_valid=True, owner_statement_digest=sha(owner_statement_raw),
                owner_principal=owner_key["principal"], owner_key_id=owner["key_id"],
                owner_signature_digest=sha(owner_signature), owner_declared_at=owner["declared_at"],
                owner_source_locator=owner["source_locator"],
                reviewer_signature_valid=None if reviewer is None else True,
                reviewer_statement_digest=None if reviewer is None else sha(reviewer_statement_raw),
                reviewer_principal=None if reviewer is None else review_key["principal"],
                reviewer_key_id=None if reviewer is None else reviewer["key_id"],
                reviewer_signature_digest=None if reviewer is None else sha(reviewer_signature),
                reviewer_declared_at=None if reviewer is None else reviewer["declared_at"],
                reviewer_source_locator=None if reviewer is None else reviewer["source_locator"],
                documentary_review=review, owner_export_accepted=False, owner_membership_verified=False,
                artifact_bytes_verified=False, source_authenticated=False, execution_authorized=False,
                evaluation_import_authorized=False)
