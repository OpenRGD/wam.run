"""WAM snapshot resolution profile v1 (candidate). Pure offline documentary resolution."""
import hashlib
import json
import re

PROFILE = "wam-registry-snapshot-v1"
MAX_MEMBERS = 4096
MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024
MAX_REF_BYTES = 2048
MODEL = re.compile(r"wam:[a-z0-9]+(?:-[a-z0-9]+)*")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
GIT = re.compile(r"git:[0-9a-f]{40}")

class ResolutionError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def _fail(code):
    raise ResolutionError(code)

def _strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result

def _invalid_number(_):
    raise ValueError("noninteger number")

def _load(raw, limit, code):
    if type(raw) is not bytes or not 0 < len(raw) <= limit:
        _fail(code)
    try:
        return json.loads(raw.decode("utf-8", errors="strict"),
                          object_pairs_hook=_strict_object,
                          parse_float=_invalid_number, parse_constant=_invalid_number)
    except (ValueError, RecursionError):
        _fail(code)

def _shape(value, keys):
    return type(value) is dict and set(value) == set(keys)

def _matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None

def _model_id(value):
    return _matches(MODEL, value) and len(value) <= 128

def canonical_url(model_id):
    return "https://worldactionmodels.org/models/" + model_id[4:] + "/"

def _validated_members(members):
    if type(members) is not list or len(members) > MAX_MEMBERS:
        _fail("SNAPSHOT_INVALID")
    previous = ""
    for item in members:
        if not _shape(item, ("model_id", "revision", "revision_digest")):
            _fail("SNAPSHOT_INVALID")
        model_id, revision, digest = item["model_id"], item["revision"], item["revision_digest"]
        if (not _model_id(model_id) or model_id <= previous or
            type(revision) is not int or not 1 <= revision <= 2147483647 or
            not _matches(DIGEST, digest)):
            _fail("SNAPSHOT_INVALID")
        previous = model_id
    return members

def snapshot_digest(members):
    """Hash a sorted, unique, validated member list; never infer or sort a wire snapshot."""
    members = _validated_members(members)
    h = hashlib.sha256()
    def field(value):
        raw = value.encode("ascii")
        h.update(str(len(raw)).encode("ascii") + b":" + raw)
    field(PROFILE)
    field(str(len(members)))
    for item in members:
        field(item["model_id"])
        field(str(item["revision"]))
        field(item["revision_digest"])
    return "sha256:" + h.hexdigest()

def resolve_model_ref(ref_json, snapshot_json):
    """Resolve bytes to one historical documentary revision. No network or mutable latest fallback."""
    ref = _load(ref_json, MAX_REF_BYTES, "MODELREF_INVALID")
    if not _shape(ref, ("model_id", "registry_revision", "canonical_url")):
        _fail("MODELREF_INVALID")
    model_id, pin, url = ref["model_id"], ref["registry_revision"], ref["canonical_url"]
    if (not _model_id(model_id) or type(url) is not str or url != canonical_url(model_id) or
        not (_matches(DIGEST, pin) or _matches(GIT, pin))):
        _fail("MODELREF_INVALID")
    if _matches(GIT, pin):
        _fail("GIT_BINDING_REQUIRED")
    snap = _load(snapshot_json, MAX_SNAPSHOT_BYTES, "SNAPSHOT_INVALID")
    if (not _shape(snap, ("profile", "registry_revision", "members")) or
        snap["profile"] != PROFILE or not _matches(DIGEST, snap["registry_revision"])):
        _fail("SNAPSHOT_INVALID")
    calculated = snapshot_digest(snap["members"])
    if calculated != snap["registry_revision"]:
        _fail("SNAPSHOT_DIGEST_MISMATCH")
    if pin != calculated:
        _fail("SNAPSHOT_REFERENCE_MISMATCH")
    for item in snap["members"]:
        if item["model_id"] == model_id:
            return {"model_id": model_id, "registry_revision": pin, "canonical_url": url,
                    "model_revision": item["revision"], "revision_digest": item["revision_digest"]}
    _fail("MODEL_NOT_IN_SNAPSHOT")
