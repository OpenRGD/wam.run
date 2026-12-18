"""Portable candidate conformance. All model handles/digests here are synthetic."""
from copy import deepcopy
from pathlib import Path
import json
from model_ref_resolver import PROFILE, ResolutionError, resolve_model_ref, snapshot_digest

root = Path(__file__).resolve().parent
def raw(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
def expect(code, ref, snap):
    try:
        resolve_model_ref(ref, snap)
    except ResolutionError as e:
        assert e.code == code, (code, e.code)
    else:
        raise AssertionError("Unexpected resolution: " + code)

snap = json.loads((root / "snapshot-fixture.json").read_bytes())
wire = (root / "snapshot-fixture.json").read_bytes()
ref = {"model_id": "wam:fixture-alpha", "registry_revision": snap["registry_revision"],
       "canonical_url": "https://worldactionmodels.org/models/fixture-alpha/"}
assert snapshot_digest(snap["members"]) == "sha256:c1de0bbe7b9488954b6ea39f6395a5d5d9fec990e34bde35465001be334d57f8"
assert snapshot_digest([]) == "sha256:b80d7105e61c30361a6c6373107517a4de65b94ce6864e8db39d2f46b0ff0ad3"
assert resolve_model_ref(raw(ref), wire) == {**ref, "model_revision": 1, "revision_digest": "sha256:" + "a"*64}
beta = {**ref, "model_id": "wam:fixture-beta", "canonical_url": "https://worldactionmodels.org/models/fixture-beta/"}
assert resolve_model_ref(raw(beta), wire)["model_revision"] == 2

newer = {"profile": PROFILE, "registry_revision": "sha256:849580748d568bdd42448c30da4b2c8458de7f690cd09c4327122f8e9b0c1030",
         "members": [{"model_id": ref["model_id"], "revision": 2, "revision_digest": "sha256:" + "c"*64}]}
assert snapshot_digest(newer["members"]) == newer["registry_revision"]
assert resolve_model_ref(raw({**ref, "registry_revision": newer["registry_revision"]}), raw(newer))["model_revision"] == 2
expect("SNAPSHOT_REFERENCE_MISMATCH", raw(ref), raw(newer))
assert resolve_model_ref(raw(ref), wire)["model_revision"] == 1

for bad_ref in [
    {**ref, "canonical_url": beta["canonical_url"]},
    {**ref, "canonical_url": ref["canonical_url"] + "?x=1"},
    {**ref, "registry_revision": "latest"},
    {**ref, "model_id": "wam:fixture-alpha\n"},
    {**ref, "extra": True},
    {k:v for k,v in ref.items() if k != "canonical_url"},
]:
    expect("MODELREF_INVALID", raw(bad_ref), wire)
expect("MODELREF_INVALID", b'{"model_id":"x","model_id":"y"}', wire)
expect("MODELREF_INVALID", b" " * 2049, wire)
expect("GIT_BINDING_REQUIRED", raw({**ref, "registry_revision": "git:" + "a"*40}), wire)

tamper = deepcopy(snap); tamper["members"][0]["revision"] = 2
expect("SNAPSHOT_DIGEST_MISMATCH", raw(ref), raw(tamper))
tamper = deepcopy(snap); tamper["registry_revision"] = "sha256:" + "0"*64
expect("SNAPSHOT_DIGEST_MISMATCH", raw(ref), raw(tamper))
for members in [
    list(reversed(snap["members"])),
    [snap["members"][0], snap["members"][0]],
    [{**snap["members"][0], "revision": True}],
    [{**snap["members"][0], "revision": 1.0}],
    [{**snap["members"][0], "revision": 2147483648}],
    [{**snap["members"][0], "revision": 0}],
    [{**snap["members"][0], "revision_digest": "git:" + "a"*40}],
    [{**snap["members"][0], "unexpected": None}],
    [{**snap["members"][0], "model_id": "wam:" + "a"*125}],
    [snap["members"][0]] * 4097,
]:
    expect("SNAPSHOT_INVALID", raw(ref), raw({**snap, "members": members}))
expect("SNAPSHOT_INVALID", raw(ref), raw({**snap, "profile": "unknown"}))
expect("SNAPSHOT_INVALID", raw(ref), b'{"profile":"x","profile":"y"}')
expect("SNAPSHOT_INVALID", raw(ref), b"\xff")
expect("SNAPSHOT_INVALID", raw(ref), b" " * (2*1024*1024+1))
absent = {**ref, "model_id":"wam:fixture-absent", "canonical_url":"https://worldactionmodels.org/models/fixture-absent/"}
expect("MODEL_NOT_IN_SNAPSHOT", raw(absent), wire)
empty = {"profile":PROFILE, "registry_revision":snapshot_digest([]), "members":[]}
expect("MODEL_NOT_IN_SNAPSHOT", raw({**ref,"registry_revision":empty["registry_revision"]}), raw(empty))
print("PASS ModelRef candidate offline conformance: golden snapshots, historical resolution, malformed/tampered/wrong pins, no fallback")
