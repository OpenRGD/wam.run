"""Synthetic-only documentary binding; no network, execution or owner authority."""
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from model_ref_resolver import resolve_model_ref, ResolutionError

MAX_BYTES = 2 * 1024 * 1024
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
DECIMAL = re.compile(r"-?(0|[1-9][0-9]{0,39})(\.[0-9]{1,30})?")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})")

class BindingError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(condition, code):
    if not condition:
        raise BindingError(code)

def sha(raw):
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def strict_object(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, "DUPLICATE_KEY")
        result[k] = v
    return result

def bad_number(_):
    raise BindingError("INVALID_NUMBER")

def load(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "INVALID_BYTES")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=strict_object,
                          parse_float=bad_number, parse_constant=bad_number)
    except BindingError:
        raise
    except (ValueError, RecursionError):
        raise BindingError("INVALID_JSON") from None

def shape(value, keys):
    need(type(value) is dict and set(value) == set(keys.split()), "INVALID_SHAPE")

def string(value, optional=False):
    if optional and value is None:
        return
    need(type(value) is str and 0 < len(value) <= 2048 and bool(value.strip()), "INVALID_TEXT")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise BindingError("INVALID_TEXT") from None

def digest(value, optional=False):
    if optional and value is None:
        return
    need(type(value) is str and DIGEST.fullmatch(value) is not None, "INVALID_DIGEST")

def enum(value, *values):
    need(type(value) is str and value in values, "INVALID_ENUM")

def bounded(value):
    need(type(value) is list and len(value) <= 256, "INVALID_LIST")

def digests(values):
    bounded(values)
    for value in values:
        digest(value)
    need(len(set(values)) == len(values), "DUPLICATE_DIGEST")
    return set(values)

def date(value):
    if value is None:
        return
    need(type(value) is str and DATE.fullmatch(value) is not None, "INVALID_DATE")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise BindingError("INVALID_DATE") from None

def bind_documentary(record_raw, snapshot_raw, context_raw, expected_context_digest):
    """External context pin is a caller input, never inferred from record or context.
    Pin proves local byte equality, NOT owner authenticity or membership proof.
    Non-synthetic records are deliberately disabled pending owner review.
    """
    digest(expected_context_digest)
    record, context = load(record_raw), load(context_raw)
    shape(record, "schema_version record_class run_id model model_revision revision_digest context_digest artifacts adapter_revision protocol_revision environment seed outcome outcome_detail provenance evidence_type evidence_digests measurements")
    shape(context, "profile record_class model artifacts adapter_revisions protocol_revisions")
    need(record["schema_version"] == "0.2-candidate" and context["profile"] == "wam-run-binding-context-v1-candidate", "UNSUPPORTED_VERSION")
    need(record["record_class"] == context["record_class"] == "synthetic-fixture", "NON_SYNTHETIC_DISABLED")
    digest(record["context_digest"])
    need(sha(context_raw) == expected_context_digest == record["context_digest"], "CONTEXT_PIN_MISMATCH")
    string(record["run_id"])
    need(type(record["model_revision"]) is int and 1 <= record["model_revision"] <= 2147483647, "INVALID_REVISION")
    digest(record["revision_digest"])
    try:
        # Owner resolver remains unchanged; raw input already underwent duplicate-key checks.
        resolved = resolve_model_ref(json.dumps(record["model"], ensure_ascii=True).encode("ascii"), snapshot_raw)
    except ResolutionError as e:
        raise BindingError(e.code) from None
    need(record["model_revision"] == resolved["model_revision"] and record["revision_digest"] == resolved["revision_digest"], "REVISION_MISMATCH")
    shape(context["model"], "model_id registry_revision canonical_url model_revision revision_digest")
    need(type(context["model"]["model_revision"]) is int and context["model"] == resolved, "CONTEXT_REVISION_MISMATCH")
    bounded(context["artifacts"])
    assertions = {}
    for item in context["artifacts"]:
        shape(item, "assertion_ref declared_sha256")
        digest(item["assertion_ref"])
        digest(item["declared_sha256"], True)
        need(item["assertion_ref"] not in assertions, "DUPLICATE_ASSERTION")
        assertions[item["assertion_ref"]] = item["declared_sha256"]
    for field in ("adapter", "protocol"):
        allowed = digests(context[field + "_revisions"])
        value = record[field + "_revision"]
        digest(value, True)
        need(value is None or value in allowed, field.upper() + "_REVISION_MISMATCH")
    env = record["environment"]
    shape(env, "mode hardware runtime precision dataset_or_environment_revision")
    enum(env["mode"], "offline", "simulation")
    for field in ("hardware", "runtime", "precision"):
        string(env[field], True)
    digest(env["dataset_or_environment_revision"], True)
    seed = record["seed"]
    need(seed is None or (type(seed) is int and abs(seed) <= 9007199254740991), "INVALID_SEED")
    enum(record["outcome"], "completed", "failed", "timeout", "aborted", "unknown")
    string(record["outcome_detail"], True)
    need(record["outcome"] == "completed" or record["outcome_detail"] is not None, "OUTCOME_DETAIL_REQUIRED")
    provenance = record["provenance"]
    shape(provenance, "runner affiliation date source_locator")
    for field in ("runner", "affiliation", "source_locator"):
        string(provenance[field], True)
    date(provenance["date"])
    enum(record["evidence_type"], "author-reported", "reproduction-attempt", "independent-observation", "unknown")
    evidence = digests(record["evidence_digests"])
    bounded(record["artifacts"])
    seen = set()
    comparisons = []
    for item in record["artifacts"]:
        shape(item, "assertion_ref use_state observed_sha256 observation_evidence_digest")
        ref = item["assertion_ref"]
        digest(ref)
        need(ref not in seen, "DUPLICATE_ASSERTION")
        need(ref in assertions, "ASSERTION_NOT_IN_PINNED_CONTEXT")
        seen.add(ref)
        enum(item["use_state"], "used", "not_used", "unknown")
        observed, receipt = item["observed_sha256"], item["observation_evidence_digest"]
        digest(observed, True)
        digest(receipt, True)
        need((observed is None) == (receipt is None), "OBSERVATION_PAIR_REQUIRED")
        need(receipt is None or receipt in evidence, "EVIDENCE_NOT_REFERENCED")
        declared = assertions[ref]
        state = ("not_checked" if observed is None else
                 "observed_unpinned" if declared is None else
                 "digest_match" if declared == observed else "digest_mismatch")
        comparisons.append({"assertion_ref": ref, "use_state": item["use_state"], "declared_sha256": declared,
                            "observed_sha256": observed, "observation_evidence_digest": receipt, "comparison": state})
    bounded(record["measurements"])
    for item in record["measurements"]:
        shape(item, "name definition value unit evidence_digest source_locator")
        string(item["name"])
        string(item["definition"])
        string(item["unit"], True)
        string(item["source_locator"], True)
        digest(item["evidence_digest"], True)
        value = item["value"]
        need(value is None or (type(value) is str and DECIMAL.fullmatch(value) is not None), "INVALID_MEASUREMENT")
        need(item["evidence_digest"] is None or item["evidence_digest"] in evidence, "EVIDENCE_NOT_REFERENCED")
        need(value is None or (item["evidence_digest"] is not None and item["source_locator"] is not None), "MEASUREMENT_PROVENANCE_REQUIRED")
    return {"record_digest": sha(record_raw), "context_digest": expected_context_digest,
            "resolved_model": resolved, "record_class": record["record_class"], "outcome": record["outcome"],
            "artifact_comparisons": comparisons, "omitted_assertions": sorted(set(assertions) - seen),
            "owner_membership_verified": False, "artifact_bytes_verified": False,
            "source_authenticated": False, "execution_authorized": False, "evaluation_import_authorized": False,
            "status": "synthetic_documentary_binding_only"}
