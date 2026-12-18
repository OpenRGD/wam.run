"""Local test mapping; not a new wire schema, signature profile, adapter registry or persistence API."""
from pathlib import Path
import re
import mock_adapter
import resource_admission as admission
import actual_export_trust as engine
import documentary_trust_lab as trust
import transfer_budget as budget

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol-fixture.json"
RUN_ID = re.compile(r"fixture:[a-z0-9][a-z0-9-]{0,62}")
PIN = re.compile(r"sha256:[0-9a-f]{64}")
FIXTURE = "WAM-EXEC-001A"

class ConformanceError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def need(ok, code):
    if not ok:
        raise ConformanceError(code)

def local_selection():
    """The harness selects this checked-out fixture before receiving submitted evidence."""
    need(Path(mock_adapter.__file__).resolve() == HERE / "mock_adapter.py", "MOCK_MODULE_PATH")
    return {"expected_adapter_revision": trust.sha((HERE / "mock_adapter.py").read_bytes()),
            "expected_protocol_revision": trust.sha(PROTOCOL.read_bytes())}

def selected_pin(v, code):
    need(type(v) is str and PIN.fullmatch(v) is not None, code)

def local_preflight(parts):
    # Local test attachments are not new envelope slots. Charge the existing input
    # allowance conservatively against their total and count tokens together with the envelope.
    sizes = [budget.bounded(x, budget.MAX_INPUTS, "RESOURCE_INPUT_BYTES") for x in parts]
    budget.need(sum(sizes) <= budget.MAX_INPUTS, "RESOURCE_INPUT_BYTES")
    tokens = budget.combined_tokens(*(budget.inspect_inputs(x)["tokens"] for x in parts))
    return {"bytes": sum(sizes), "tokens": tokens}

def project(*, protocol_raw, stimulus_raw, expected_stimulus_digest, expected_adapter_revision,
            expected_protocol_revision, expected_run_id, expected_ref_raw, context_raw,
            expected_context_digest):
    """Generate local fixture record and trace; no signing or assertion of real authority.

    Used by the trusted fixture builder and to derive expected values after the
    submitted documentary bundle has passed the existing signed review.
    """
    local_preflight([protocol_raw, stimulus_raw])
    budget.bounded(expected_ref_raw, budget.SLOT_LIMITS[1], "RESOURCE_SLOT_MODELREF")
    budget.bounded(context_raw, budget.SLOT_LIMITS[3], "RESOURCE_SLOT_CONTEXT")
    budget.scan_json(expected_ref_raw)
    budget.scan_json(context_raw)
    for pin, code in ((expected_stimulus_digest, "STIMULUS_PIN_INVALID"),
                      (expected_adapter_revision, "ADAPTER_PIN_INVALID"),
                      (expected_protocol_revision, "PROTOCOL_PIN_INVALID"),
                      (expected_context_digest, "CONTEXT_PIN_INVALID")):
        selected_pin(pin, code)
    need(type(expected_run_id) is str and RUN_ID.fullmatch(expected_run_id) is not None, "MOCK_RUN_ID_INVALID")
    pins = local_selection()
    need(expected_adapter_revision == pins["expected_adapter_revision"], "MOCK_ADAPTER_PIN_MISMATCH")
    need(expected_protocol_revision == pins["expected_protocol_revision"] and
         protocol_raw == PROTOCOL.read_bytes() and trust.sha(protocol_raw) == expected_protocol_revision,
         "MOCK_PROTOCOL_PIN_MISMATCH")
    need(trust.sha(stimulus_raw) == expected_stimulus_digest, "MOCK_STIMULUS_PIN_MISMATCH")
    need(trust.sha(context_raw) == expected_context_digest, "MOCK_CONTEXT_PIN_MISMATCH")
    # Reuse the existing strict JSON parser; the owner/binder retain semantic authority.
    protocol, stimulus = trust.load(protocol_raw), trust.load(stimulus_raw)
    context, ref = trust.load(context_raw), trust.load(expected_ref_raw)
    need(context["adapter_revisions"] == [expected_adapter_revision] and
         context["protocol_revisions"] == [expected_protocol_revision], "MOCK_CONTEXT_REVISIONS_MISMATCH")
    output = mock_adapter.execute(stimulus, protocol)
    trace = {"fixture": FIXTURE, "record_class": "synthetic-fixture", "run_id": expected_run_id,
             "modelref_sha256": trust.sha(expected_ref_raw), "context_sha256": expected_context_digest,
             "adapter_revision": expected_adapter_revision, "protocol_revision": expected_protocol_revision,
             "stimulus_sha256": expected_stimulus_digest, "seed": stimulus["seed"], **output}
    trace_raw = engine.raw(trace)
    # This digest names actual trace bytes; it is not an assertion ref or a model artifact digest.
    trace_digest = trust.sha(trace_raw)
    model = context["model"]
    steps = output["steps_completed"]
    record = {"schema_version": "0.2-candidate", "record_class": "synthetic-fixture",
              "run_id": expected_run_id, "model": ref, "model_revision": model["model_revision"],
              "revision_digest": model["revision_digest"], "context_digest": expected_context_digest,
              "artifacts": [{"assertion_ref": x["assertion_ref"], "use_state": "not_used",
                             "observed_sha256": None, "observation_evidence_digest": None}
                            for x in context["artifacts"]],
              "adapter_revision": expected_adapter_revision, "protocol_revision": expected_protocol_revision,
              "environment": {"mode": "offline", "hardware": None, "runtime": "fixture:integer-mock",
                              "precision": "integer-exact", "dataset_or_environment_revision": expected_stimulus_digest},
              "seed": stimulus["seed"], "outcome": output["outcome"], "outcome_detail": output["outcome_detail"],
              "provenance": {"runner": "fixture:offline-mock", "affiliation": None, "date": None,
                             "source_locator": "fixture:trace"},
              "evidence_type": "unknown", "evidence_digests": [expected_stimulus_digest, trace_digest],
              "measurements": [{"name": "fixture_steps_completed",
                                "definition": "Scripted mock steps; not a canonical evaluation metric",
                                "value": None if steps is None else str(steps), "unit": "step",
                                "evidence_digest": trace_digest, "source_locator": "fixture:trace/steps_completed"}]}
    budget.inspect_result(trace_raw)
    budget.bounded(engine.raw(record), budget.SLOT_LIMITS[0], "RESOURCE_SLOT_RECORD")
    return record, trace_raw

def review_fixture(*, protocol_raw, stimulus_raw, trace_raw, expected_stimulus_digest,
                   expected_adapter_revision, expected_protocol_revision, expected_run_id, **documentary):
    """Local conformance only; preserve existing documentary decision and all authority flags.

    Do not call a mock on an invalid signed bundle. A valid signature alone does not
    establish that evidence bytes, protocol or the deterministic output agree.
    """
    if trace_raw is None:
        raise ConformanceError("MOCK_TRACE_REQUIRED")
    # Existing shared preflight before parsing/hashing; combined local sidecar counts
    # also checked before semantic work. review() reapplies the same pinned gate.
    transfer = admission.preflight(**documentary)
    local = local_preflight([protocol_raw, stimulus_raw, trace_raw])
    total = budget.combined_tokens(transfer["total_tokens"], local["tokens"])
    receipt, usage = admission.review(**documentary)
    need(all(receipt[k] is False for k in engine.AUTH_FLAGS), "UNEXPECTED_AUTHORITY")
    expected_record, expected_trace = project(
        protocol_raw=protocol_raw, stimulus_raw=stimulus_raw,
        expected_stimulus_digest=expected_stimulus_digest,
        expected_adapter_revision=expected_adapter_revision,
        expected_protocol_revision=expected_protocol_revision, expected_run_id=expected_run_id,
        expected_ref_raw=documentary["expected_ref_raw"], context_raw=documentary["context_raw"],
        expected_context_digest=documentary["expected_context_digest"])
    need(trace_raw == expected_trace, "MOCK_TRACE_REPLAY_MISMATCH")
    submitted = trust.load(documentary["record_raw"])
    # The existing signed record retains its exact wire bytes. Compare parsed fields
    # using the existing canonical helper for local equality only (not a wire rule).
    for field, value in expected_record.items():
        need(engine.raw(submitted[field]) == engine.raw(value), "MOCK_RECORD_" + field.upper() + "_MISMATCH")
    summary = {"fixture": FIXTURE, "conformance": "synthetic_mock_mapping_match",
               "trace_sha256": trust.sha(trace_raw), "stimulus_sha256": expected_stimulus_digest,
               "adapter_revision": expected_adapter_revision, "protocol_revision": expected_protocol_revision,
               "documentary_review": receipt["documentary_review"], "outcome": expected_record["outcome"],
               "eligibility": "unknown", "local_attachment_bytes": local["bytes"],
               "combined_input_tokens": total, **{k: False for k in engine.AUTH_FLAGS}}
    # The local combined output is also checked; it is not a new retained receipt.
    budget.inspect_result(engine.raw({"documentary": receipt, "local_conformance": summary}))
    return receipt, summary
