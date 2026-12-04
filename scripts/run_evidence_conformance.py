"""Synthetic vectors only. No inference, downloads, DB or execution authority."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "contracts"))
from run_evidence_binding import bind_documentary, BindingError, sha

def raw(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")

def d(char):
    return "sha256:" + char * 64

class BindingTests(unittest.TestCase):
    def setUp(self):
        self.snap = (ROOT / "contracts/vendor/snapshot-fixture.json").read_bytes()
        pin = json.loads(self.snap)["registry_revision"]
        model = {"model_id": "wam:fixture-alpha", "registry_revision": pin,
                 "canonical_url": "https://worldactionmodels.org/models/fixture-alpha/"}
        self.context = {"profile": "wam-run-binding-context-v1-candidate", "record_class": "synthetic-fixture",
                        "model": dict(model, model_revision=1, revision_digest=d("a")),
                        "artifacts": [{"assertion_ref": d("c"), "declared_sha256": d("d")},
                                      {"assertion_ref": d("e"), "declared_sha256": None}],
                        "adapter_revisions": [d("1")], "protocol_revisions": [d("2")]}
        self.record = {"schema_version": "0.2-candidate", "record_class": "synthetic-fixture", "run_id": "fixture-only",
                       "model": model, "model_revision": 1, "revision_digest": d("a"),
                       "context_digest": sha(raw(self.context)),
                       "artifacts": [{"assertion_ref": d("c"), "use_state": "used", "observed_sha256": d("d"),
                                      "observation_evidence_digest": d("f")}],
                       "adapter_revision": d("1"), "protocol_revision": d("2"),
                       "environment": {"mode": "simulation", "hardware": None, "runtime": None, "precision": None,
                                       "dataset_or_environment_revision": None},
                       "seed": 0, "outcome": "completed", "outcome_detail": None,
                       "provenance": {"runner": "synthetic fixture", "affiliation": None, "date": None, "source_locator": None},
                       "evidence_type": "unknown", "evidence_digests": [d("f")],
                       "measurements": [{"name": "fixture-metric", "definition": "synthetic negative result", "value": "0",
                                         "unit": None, "evidence_digest": d("f"), "source_locator": "fixture:1"}]}
        self.pin = self.record["context_digest"]

    def bind(self, record=None, context=None, snap=None, pin=None):
        return bind_documentary(raw(self.record if record is None else record),
                                self.snap if snap is None else snap,
                                raw(self.context if context is None else context),
                                self.pin if pin is None else pin)

    def rejects(self, code, **kwargs):
        with self.assertRaises(BindingError) as caught:
            self.bind(**kwargs)
        self.assertEqual(caught.exception.code, code)

    def repin_fixture_context(self):
        # Only for independent negative synthetic vectors, not production behavior.
        self.pin = self.record["context_digest"] = sha(raw(self.context))

    def test_exact_binding_no_authority(self):
        result = self.bind()
        self.assertEqual(result["resolved_model"]["model_revision"], 1)
        self.assertEqual(result["record_digest"], sha(raw(self.record)))
        self.assertEqual(result["artifact_comparisons"][0]["comparison"], "digest_match")
        self.assertEqual(result["omitted_assertions"], [d("e")])
        for key in ("owner_membership_verified", "artifact_bytes_verified", "source_authenticated",
                    "execution_authorized", "evaluation_import_authorized"):
            self.assertIs(result[key], False)

    def test_revision_and_snapshot_pin(self):
        self.record["revision_digest"] = d("b")
        self.rejects("REVISION_MISMATCH")
        self.record["revision_digest"] = d("a")
        self.record["model"]["registry_revision"] = d("b")
        self.rejects("SNAPSHOT_REFERENCE_MISMATCH")
        self.record["model"]["registry_revision"] = "git:" + "a" * 40
        self.rejects("GIT_BINDING_REQUIRED")

    def test_context_tamper_and_cross_revision(self):
        self.context["artifacts"][0]["declared_sha256"] = d("a")
        self.rejects("CONTEXT_PIN_MISMATCH")
        self.record["context_digest"] = sha(raw(self.context))
        self.rejects("CONTEXT_PIN_MISMATCH")  # cannot self-repin
        self.context["model"]["model_id"] = "wam:fixture-beta"
        self.repin_fixture_context()
        self.rejects("CONTEXT_REVISION_MISMATCH")

    def test_artifact_assertion_is_not_binary_digest(self):
        self.record["artifacts"][0]["assertion_ref"] = d("d")
        self.rejects("ASSERTION_NOT_IN_PINNED_CONTEXT")
        self.record["artifacts"][0]["assertion_ref"] = d("c")
        self.record["artifacts"][0]["observed_sha256"] = d("c")
        self.assertEqual(self.bind()["artifact_comparisons"][0]["comparison"], "digest_mismatch")
        self.record["artifacts"][0]["assertion_ref"] = d("e")
        self.assertEqual(self.bind()["artifact_comparisons"][0]["comparison"], "observed_unpinned")
        self.record["artifacts"][0].update(observed_sha256=None, observation_evidence_digest=None)
        self.assertEqual(self.bind()["artifact_comparisons"][0]["comparison"], "not_checked")

    def test_evidence_and_duplicate_assertions(self):
        self.record["artifacts"][0]["observation_evidence_digest"] = d("0")
        self.rejects("EVIDENCE_NOT_REFERENCED")
        self.record["artifacts"][0]["observation_evidence_digest"] = None
        self.rejects("OBSERVATION_PAIR_REQUIRED")
        self.record["artifacts"][0]["observation_evidence_digest"] = d("f")
        self.record["artifacts"].append(copy.deepcopy(self.record["artifacts"][0]))
        self.rejects("DUPLICATE_ASSERTION")

    def test_adapter_protocol(self):
        self.record["adapter_revision"] = d("0")
        self.rejects("ADAPTER_REVISION_MISMATCH")
        self.record["adapter_revision"] = None
        self.record["protocol_revision"] = d("0")
        self.rejects("PROTOCOL_REVISION_MISMATCH")

    def test_negative_outcomes_and_unknown(self):
        self.record.update(seed=None, adapter_revision=None, protocol_revision=None, artifacts=[],
                           measurements=[], evidence_digests=[], outcome_detail="fixture interruption")
        for value in ("failed", "timeout", "aborted", "unknown"):
            self.record["outcome"] = value
            self.assertEqual(self.bind()["outcome"], value)
        self.record["outcome_detail"] = None
        self.rejects("OUTCOME_DETAIL_REQUIRED")

    def test_non_synthetic_physical_and_bool_seed_denied(self):
        self.record["record_class"] = "documentary-claim"
        self.rejects("NON_SYNTHETIC_DISABLED")
        self.record["record_class"] = "synthetic-fixture"
        self.record["environment"]["mode"] = "physical"
        self.rejects("INVALID_ENUM")
        self.record["environment"]["mode"] = "offline"
        self.record["seed"] = True
        self.rejects("INVALID_SEED")

    def test_measurement_provenance(self):
        self.record["measurements"][0]["value"] = "NaN"
        self.rejects("INVALID_MEASUREMENT")
        self.record["measurements"][0]["value"] = "0"
        self.record["measurements"][0]["evidence_digest"] = None
        self.rejects("MEASUREMENT_PROVENANCE_REQUIRED")
        self.record["measurements"][0]["value"] = None
        self.bind()

    def test_duplicate_keys_and_invalid_date(self):
        with self.assertRaisesRegex(BindingError, "DUPLICATE_KEY"):
            bind_documentary(b'{"run_id":"a","run_id":"b"}', self.snap, raw(self.context), self.pin)
        self.record["provenance"]["date"] = "2026-02-30T12:00:00Z"
        self.rejects("INVALID_DATE")

    def test_unknown_fields_and_version(self):
        self.record["execute"] = True
        self.rejects("INVALID_SHAPE")
        del self.record["execute"]
        self.record["schema_version"] = "0.1"
        self.rejects("UNSUPPORTED_VERSION")

if __name__ == "__main__":
    unittest.main(verbosity=2)
