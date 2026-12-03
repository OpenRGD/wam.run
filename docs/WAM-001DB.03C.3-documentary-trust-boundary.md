# WAM-001DB.03C.3 — Documentary trust boundary (consumer proposal)

Status: synthetic lab only; NOT an owner-approved export, production trust root, signature profile, real admission or execution authority. The registry owns revision/manifest assertions and its future export contract. This lab's placeholder export has no model content, private database layout or artifact bytes. No change to ModelRef v0.1, RunEvidence v0.1, v0.2 candidate, vendor lock, or existing binder. No public owner approval inferred.

## Five independent dimensions

Integrity: compare exact input bytes with independently selected SHA256 pins, resolve exact historical ModelRef, keep content/membership verification separate. Prior synthetic commitment parity does not authenticate origin; this signature lab does not verify a real revision export or artifact membership.

Authenticity: a valid signature only proves that a key signed those exact bytes under this fixture profile. Real identity-to-key binding, key custody and an independently trusted anchor are not established. Policy is independently pinned by the caller, never obtained from the package. Real trust policy distribution, freshness, key rotation/revocation publication and anti-rollback are owner/regia gates.

Provenance: signed source locator and claimed date are declarations, not evidence that the underlying experiment occurred, an independent witness exists, or that a timestamp is trusted. Unknown remains null.

Authority: distinct synthetic principals and Ed25519 keys for owner_exporter and consumer_reviewer. Each key has exact model scope, validity interval and revocation flag. Owner attests an export/context binding; reviewer accepts/rejects that exact owner statement. No review means missing, not accepted. Neither role can stand in for the other. The reviewed policy and evaluation time must be external inputs. Time windows use UTC [from, until); a claimed issuance date cannot bypass expiry/revocation. Historic verification against an old policy is not proof of current status. No actual reviewer authority is established.

Eligibility: always unknown. Requires separate current evidence of access, licensing, safety, runtime/hardware suitability and permission. A signature is never execution authority, verified artifact bytes or authorization to import into evaluation.

## Fixture profile

Use local OpenSSL Ed25519 solely in the conformance lab. The public key identifier is SHA256 of fixed 44-byte Ed25519 DER SubjectPublicKeyInfo (12-byte prefix + 32-byte key). No algorithms negotiated by input. Exact statement bytes signed with domain prefix ASCII wam-documentary-trust-lab-v1 followed by NUL. Detached signatures must be 64 bytes. Signatures cover role, decision, policy pin, export digest, context digest, exact resolved model, previous owner statement digest (review only), declared time/source. Separate trust policy is strict JSON with role/principal/model scope/window/revocation per key. No keys, URLs or policy fetched from statements. JSON shape/duplicate/size checks; no automatic normalization, repin or fallback. A repeated valid statement remains documentary, not a single-use token; no replay protection for operational actions is implied. A reviewer signature is a fixture decision, not registry owner contract acceptance.

The fixture evaluator requires independently supplied expected ModelRef, context pin, policy pin and evaluation time. These inputs are controlled by the local harness and cannot be established by this function itself. Both owner and reviewer signatures can be valid while every real authority flag remains false. Missing or negative reviews produce distinct receipts; malformed/unbound/expired/revoked/signature-invalid inputs are rejected with errors, not admitted. No persistent quarantine exists yet. The receipt is an unsigned local test result, not a portable trusted attestation. Do not treat it as a new authority or export schema.

## Acceptance gates for the real owner export

1. Registry owner publishes a separately versioned export candidate, immutable revision/manifest proof and public vectors; confirms permitted redistribution and exact compatibility with existing pinned ModelRef.
2. Owner and consumer explicitly review exact commit, export digest/profile and verification semantics; no unilateral owner change or automatic pin. Review decisions must be independently authenticated and bound to that exact subject.
3. Agree governed trust-anchor enrollment, key identity and scope, validity, rotation, revocation, trusted time and anti-rollback/freshness strategy. Offline validation cannot infer current state from old bytes.
4. Verify actual export commitments and authorized artifacts independently from signature/authority; preserve historical negatives, unknowns, withdrawal and supersession. Establish retention and privacy with regia. No inference or evaluation import until separately approved.
5. Conformance across approved exports, SQL and consumer, plus independent security review. No database or infrastructure activation by this lab.

## Test-only execution

Run python3 -X utf8 scripts/documentary_trust_conformance.py (OpenSSL with Ed25519 required; local temp keys generated and cleaned during tests, never committed). Foundation npm test remains unchanged; the CI adds an explicit synthetic trust step. No dependency added to site build/runtime; no network, production keys, credentials, actual exports or model workload.

Receipt traceability: include exact statement and detached-signature digests, key identifiers and synthetic principal labels, with missing review fields null. Policy freshness and evaluation-time trust are explicitly not established even with two valid signatures; an offline caller can supply a historical policy and time, and the verifier cannot discover a more recent policy. Review signature failure/revocation and missing local signature engine fail closed. Signing a context containing a declared assertion is not a proof of registry membership.
