# WAM-EXEC-001C — Pending Custody Consumer Boundary & Recovery Conformance Design

**DESIGN REVIEW ONLY — conditional technical agreement, clarifications required before shared integration.** First local increment (1/3) after WAM-SYNC-02, exact Execution base `376f10639cab86d2c080573757000715d6eb7a4b`, cumulative [wam.run #4](https://github.com/OpenRGD/wam.run/pull/4#issuecomment-7413720307). The regia owns CUST-001B.1/.2/.3, all persistent identities, SQL, claims/leases, storage, worker supervision, reference receipt framing/dispatch and cross-owner acceptance. This document and its companion recovery vectors are requirements, not a normative schema, implementation or approval of v5. No real data, actual inference, owner-contract change, automatic repin, new API, storage activation or release.

## 1. Scope and evidence already available

SYNC-02 was checked against the exact four source tips. The 17 equality groups (40 copies) match their Git blob commitments. The earlier EXEC-001A and EXEC-001B.2 remain unchanged; CUST-001A has passed the isolated synthetic integration with 17 v1, 18 v2, 5 v3 and 14 v4 historical receipts (54 total). Its successful replay is not evidence that an interrupted intake has durable attachment custody. CUST-001B proposes pre-verification small-byte custody; P01–P16 are NOT_RUN at this review.

Reuse exactly these public sources (Git blob SHA, not a new pin or permission):
- `lab/offline_adapter/mock_adapter.py` — `8bd102a5c0c5c932bbcc53b35d6821ad4b1ad279`
- `lab/offline_adapter/protocol-fixture.json` — `ded6c3bbe54e7073acf83b5f932cad5a76fcfdca`
- `lab/offline_adapter/conformance.py` — `37b7642e2e757e835eb23b48c488c299664be0e7`
- `lab/offline_adapter/attachment_package.py` — `e97a33673a675223014b28664e60dceac71af0c5`
- `contracts/resource_admission.py` — `06d6e46a0a2e37a75b299e611f7831196d7050f4`
- `contracts/vendor/transfer-budget/transfer_budget.py` — `bb3aff94cda457bf23897defd94a13c4303536d7`

The existing ModelRef, owner proof/disclosure, documentary binding, Ed25519/trust and budget locks are unchanged. The private v4 runner, worker and lock are already selected in regia's accepted laboratory; their identities were read and checked at SYNC-02, not copied into a second public verifier. Knowledge's specific budget/disclosure review remains a separate gate; Research's scientific protocol/data custody and Knowledge's large model artifacts remain out of scope. Use only the invented mock fixtures. No scientific result, authentic custodian or operational authority is inferred.

## 2. Consumer verdict and unresolved decisions

The proposed single authoritative bounded package before work, separate claim/finalization, and future reference-only receipt are compatible in principle with the current verifier. I would require the following clarifications as explicit acceptance conditions, not new independent interfaces:

- R01 — Independent selection survives process failure. The selected original exact v3 inputs, external scope, run/adapter/protocol/stimulus pins, consumer manifest and full v4 verifier identity must be committed independently of the untrusted submitted package. Recovering a selection from already matched retained bytes is not fresh selection.
- R02 — Actual identity and availability. Resolve actual scoped intake, actual envelope ID/route and original bytes; do not equate run_id, package digest, envelope digest or receipt digest to an authorized custody identity. The v4 package's fixture source/attempt labels do not establish an authenticated scope or tenant.
- R03 — Distinct verifier identities. Require the exact existing local consumer manifest **and** the full previously selected private v4 verifier revision (including its prior manifest/worker dependencies). Neither replaces the other; availability of original source/runtime is a prerequisite, not proven by a digest.
- R04 — Valid computation is insufficient for finalize. Bind the current claim/fence, lease, scoped intake/selection and current grant/policy generation to the transaction that finalizes. A late result is inadmissible even if identical to the new worker's result.
- R05 — Reference-only commitment. Commit the exact canonical v4 result bytes, not selected JSON fields or a normalized substitute. Preserve the existing receipt commitment and historical dispatch, but regia must specify and review the new reference/manifest layout and identity binding. A hash-valid output is not authenticated worker provenance.
- R06 — Availability, error and authorization remain independent. Missing, denied, purged, mismatched and unavailable originals or runtime must not be reconstructed or converted to scientific/semantic outcomes. Current access is checked independently of historical policy/time and of lease validity.

No source pin or contract needs to change to review these conditions. Any future shared format, hashing-domain, identity, authority, custody or budget decision must be returned to regia, with exact Knowledge review where applicable.

## 3. Selected-input recovery, without self-repin

The existing B.2 package contains a single canonical v3 input object, scope, selection, consumer manifest and exactly three bounded original roles: protocol (dependency), stimulus and trace. The signed record already commits to its evidence digests and revision pins. Protocol does not become an extra evidence digest; no uploaded code is executed.

### Before intake (trusted selection)

The independent fixture selector supplies the expected exact canonical v3 bytes and their selected policy/ref/context/export/disclosure commitments and evaluation time; actual route and scope identity; run/adapter/protocol/stimulus pins; and the exact trusted consumer and private v4 verifier manifests. The custody layer must seal the selection separately from incoming claims before admitting the package, using the existing canonical/commitment mechanisms or a centrally reviewed reference commitment. It need not keep another full copy of the package: a separately stored immutable commitment to independently selected canonical v3 bytes plus the necessary scoped identity/selection/verifier commitments may suffice, subject to regia's exact design. Check against the independent values using the unchanged B.2 decoder and existing v4 preflight. Never learn these expected values from an untrusted wrapper, a worker, a retry, the latest policy or current source checkout.

A complete, bounded package and ten exact original envelope slots are admitted under the chosen transaction and policy. Structural/resource preflight is not documentary acceptance. No claim to durable custody until commit is observed; no worker before actual committed readback has been checked.

### After commit (recovery of the original selection)

In a fresh authorized process, use the actual retained scope/intake/envelope identity and the independent sealed selection, not the submitting process's memory:

1. Verify the actual committed envelope ID/digest, source/attempt route, record digest, package digest and length against the selected intake; verify actual receipt linkage if a receipt already exists. An envelope with the same bytes elsewhere is not that intake.
2. Recover the exact original canonical package bytes, not a reconstructed equivalent JSON object. Bound actual envelope/package/decoded material before relevant parsing, decoding and hashing using the unchanged resource gate. Validate actual readback bytes and role/length/digest coverage against the selected commitments.
3. Recover the canonical nested v3 bytes using the existing canonical encoder, require equality to the independently selected bytes or their previously sealed exact-byte commitment. Recover the independently selected scope, selection and consumer manifest; compare all selected values and full v4 verifier revision. Verify the trusted local manifest and historical v3 validation using the existing implementations. Only then may the existing recorded-input recovery path extract already selected inputs for v4.
4. Require the exact authorized locally available verifier/runtime, then dispatch the existing v4 evaluator via the regia-owned supervisor. No fallback to the current source, repin, fetching dependencies or executing received code.

The existing v4 worker may recover recorded selection from its input because the original caller already preflighted the independently selected bundle. **Do not move that convenience to fresh intake or use it as an independent expectation on restart.** Require the same trusted commitment check again before worker invocation on recovery. A coordinated rewrite of all untrusted bytes and valid synthetic signatures must not change the independent expectations. A privileged rewrite of both trust selection and data is outside what hashes alone prove; separate authenticated authority and durable integrity remain release requirements.

Current authorization, lease validity and operational clock are not the historical selected evaluation time. Exact replay uses original selected time and policies for the unchanged computation; current permission to retrieve/verify material must be separately established at use time.

## 4. Original bytes and verifier availability

| Condition | Required consumer interpretation |
| --- | --- |
| Committed originals and exact trusted verifier available, bound and authorized | Eligible to request verification or read-only replay within the relevant claim/access boundary, never operational authority |
| Required role missing | Unavailable original; do not derive substitute from seed, record or digest |
| Empty or altered role / wrong route / different canonical bytes | Explicit invalid material or integrity denial, distinct from missing |
| Access denied, expiry, hold restriction or purge pending | Deny use under current policy, including finalization as applicable; do not disclose unauthorized existence |
| Authorized purge or original unavailable after restore | Explicit unavailable, no original replay claim or automatic resurrection |
| Local source/protocol/runtime cannot match exact selected version | Operationally unavailable; no latest fallback or dynamic dependency import |

Recomputation of an identical mock trace is a useful independent conformance observation, but it does not prove custody of the original trace. Even an already finalized historical receipt does not prove that the original bytes are retrievable now. Preserve permitted historical metadata, not necessarily every raw byte forever. Physical/replica/WAL/backup/legacy raw-data erasure is a separate release blocker; a synthetic payload purge is not full erasure.

## 5. Work interruption and late results

The consumer requires three distinct short transactional boundaries from regia: committed intake/readback, claim, and atomic finalize. The existing supervisor operates outside the custody transaction; do not duplicate it. A work claim is a scoped, expiring permission to try a computation, not proof of authorization or authentic worker identity.

| Scenario | Expected handling |
| --- | --- |
| Interrupted before intake commit | No newly committed partial variant or reservation; no worker or semantic receipt |
| Commit acknowledged ambiguously | Reconcile actual identity and original bytes under current allowed access, not another logical intake |
| Worker interrupted after custody commit | Retain permitted original material and bounded operational history; reclaim with a fresh fence within policy |
| Worker finishes at or after lease expiry, even without replacement | Deny new finalization; correct computation bytes do not revive the claim |
| Worker g finishes after g+1 claims or finalizes | Fence g; discard its late output, no new semantic receipt even if output byte-identical |
| Grant generation changes and later looks equivalent | Old claim remains invalid; recheck current authority before claim/read/finalize |
| Crash after compute, before finalize commits | No partial receipt/link/event; recover original and permitted selection, recompute under new current claim |
| Commit succeeded, acknowledgement lost | Reconcile the exact already committed result/receipt and original finalizing generation under current allowed access; this is a read of committed history, not expired-lease finalization |
| Conflicting finalize, changed input, wrong intake or forged worker output | Deny, preserve conflict without overwriting existing result |

Use DB-side current time and a monotonic fencing generation under the relevant locks for finalization, including strict expiry boundary (at equality no new finalize). Require current scope/grant state again, even if a process held correct original bytes before revocation. Best-effort cancellation does not recall already delivered bytes. Real service identity and authenticated scoped authority remain P16. Exactly-once computation is not required or claimed; regia's test target is idempotent, atomic committed identity and finalization.

## 6. Future reference receipt: required commitments, not field layout

The unchanged v4 result is the computation. A future reference-only receipt represents that computation's link to one authorized retained intake and the actual finalization event. The consumer must not implement v5 or modify v4 result bytes to announce newer custody.

For central review, require the following logical commitments (regia determines the serialization, field names, exact manifest, framing and identity model):

| Layer | Required binding |
| --- | --- |
| Reference identity | Exact scope/intake ID, existing envelope ID/digest and actual route, record digest, original package digest and exact length |
| Selected expectations | Exact independently selected input commitments, v3 and consumer selection/manifest, full v4 verifier revision and original policy/time |
| Computation | SHA256 of the entire exact canonical v4 result bytes returned by existing supervised evaluation; disposition/reason and any minimal outcome/review summary must agree with those bytes |
| Finalization | Exact current claim generation and committed receipt link/event; selected current authority checks separate from historical v4 computation |
| Receipt identity | Existing reviewed receipt commitment over exact new reference input and result bytes, including verifier revision, disposition and reason; actual scoped row/receipt FK binding, not a digest-only lookup |

Hash the original result byte sequence, including the original historical v4 flags and budget usage, rather than a re-encoded subset, rewritten custody flags, worker metrics, receipt clock or the future reference summary. The full existing v4 result already contains its exact input/envelope and verifier bindings. A result SHA256 proves equality to those bytes, not that an authentic worker produced them. Use the existing worker-result binding checks; inconsistent output, reason, manifest or real-authority flags must fail closed.

A reviewed reference input/result must not carry a second full package, attachment hex, nested full v4 result or raw payload. The current lab's historical v4 result has no durable pre-verification claim and must retain that meaning. New custody/readback observations belong to the separate governed lifecycle, not an edit of old computation bytes. A new review/evaluation with different selected inputs is a separate version/variant, never a rewrite.

For a future read-only reference replay: authorize access to actual intake/receipt; check original identity, selection, original bytes and exact historical verifier before dispatch; recover original v4 input and compute using unchanged algorithm; compare the exact result digest plus reference classification, scope, selected verifier and existing receipt commitment. No receipt/event mutation by replay, no current-policy substitution, no unknown-profile fallback. Availability failure is explicit; it does not alter historical result. No new receipt format or commitment implementation is introduced here.

## 7. Semantic versus operational classification

The existing private v4 path already distinguishes preflight from semantic evaluation. Preserve that boundary rather than turning exceptions into a new classification engine.

- When v4 returns a valid bounded semantic result, preserve its actual disposition and reason. A valid mock with documentary review accepted may yield fixture_pass even with scripted failed/timeout/aborted/unknown outcome. Missing review and rejected review remain distinct. A signed but wrong trace may produce the existing rejected result. Unknown steps/measurement stay null.
- Invalid fresh preflight (including wrong selected input, malformed/oversized wrapper or role mismatch) is admission denial; no semantic receipt. If admitted originals later fail recovery or are unavailable, treat as integrity/availability/access failure rather than manufacture a new v4 result.
- A supervisor wall/CPU/AS/file/IPC failure, signature engine unavailable/failure, unavailable exact source/runtime, invalid worker output/binding or unexpected authority/implementation failure is not a scripted timeout or a scientific failed outcome. If no valid semantic result returned, no semantic receipt. Only a bounded authorized operational event, retry/pending/exhausted or denial as appropriate. Do not catch unknown errors and normalize them into an invented result.
- If a valid result is produced but the claim is stale or revoked, it is rejected for finalization, not a semantic experiment failure. A reference receipt can represent only a valid committed finalize.
- Current access/purge/availability failures during replay are distinct from the original historical verification. Historical verification may still be documented while current replay is denied/unavailable. No claim of authenticated custodian, actual inference, rights or execution from any of these states.

All existing real authority flags remain false. Labels here are explanatory, not API enums or a new receipt reason-code registry. The exact existing v4 classification is the oracle; regia owns any new operational event codes and their bounded representation.

## 8. Budget and compatibility requirements

No limit changes. Reuse the pinned transfer budget: complete canonical v4 package <=192 KiB (196608 bytes, including nested v3 and hex), ten-slot envelope <=1 MiB, disclosure <=64 KiB, result <=512 KiB, combined lexical count <=131072; existing per-slot, per-scan, IPC and worker bounds. The reference does not grant another input allowance for the package. Evaluate the original full package at dispatch; bound the reference itself by existing limits without duplicating package bytes in it. The original decoded role/disclosure lexical work stays charged. Actual reservations, aggregate concurrency and quotas belong to regia; per-process caps are not aggregate resource guarantees.

Preserve exact historical v1/v2/v3/v4 dispatcher, verifier sources, receipt bytes, classifications, signatures, manifests and locks. New reference handling must explicitly dispatch without reinterpreting earlier receipts or weakening wrong-verifier/oversize denial. All 54 historical synthetic fixtures remain required central regressions (17+18+5+14). No shared source repin or historical conversion.

## 9. Conformance vectors and dependency handoff

The companion [recovery-conformance vectors](WAM-EXEC-001C-recovery-conformance-vectors.json) are a design inventory of consumer assertions mapped to the existing central P01–P16 identifiers. They are **NOT_RUN**, not a second acceptance plan or executable test suite. Reuse the existing synthetic public mock (seed 13, values [2,-3,4,1], checksum 25; unknown steps null), the same exact B.2 package and v4 oracle. A synthetic mutation of bytes is a negative vector, not actual evidence. Actual atomicity/restart/late-worker checks need independent processes/connections in regia's disposable lab, controlled faults and bounded synchronization, not mocks of persistence.

| Central stage | Required consumer review |
| --- | --- |
| CUST-001B.1 | P01–P05, admission/recovery portions of P11/P12 and P15: actual committed originals, independent selection commitments, exact identity/byte retry, atomic bounded reservations; no new worker/receipt implied |
| CUST-001B.2 | P06–P10, remaining P11/P12/P15 and prerequisite B.1 results: current fence and exact scope/result, operational versus semantic, interrupted/restarted work, explicit reference-only commitment and read-only replay; preserve old engines |
| CUST-001B.3 | P13 plus lifecycle portions of P03/P12/P15; no false replayability or resurrection after permitted synthetic purge |
| Release only | P14/P16, actual authenticated scoped authority, lawful lifecycle and all-copy restoration/erasure and large artifact separation; not solved by B.1/B.2 |

The vectors include proposed dependencies, not alternative central milestone numbering. A dependency can be partially satisfied at the earlier stage only for its relevant scope (for example P11 selection persistence in B.1 before semantic verification in B.2). No full P01–P16 PASS claimed. New tests and actual implementation of the shared design belong to regia. Existing owner-local CI remains a regression check only.

## 10. Decision request and stop boundary

Return this review to regia before shared change. For B.1 require an independently selected, recoverable commitment and actual scoped original readback; agree exact identity, bounded failure/ambiguity/retry behavior before persisting. For B.2 agree exact reference-only input/result and manifest semantics, full v4 result hash and finalize link, stale/expired/revoked claim denial, operational error treatment, read-only replay and exact historical regression. Require Knowledge's separate review of unchanged budget/disclosure; no scientific protocol/dataset adoption, real artifacts or source redistribution. P14/P16 remain release blockers. No new code, SQL, store, queue, worker, supervisor, v5, wire schema, credentials or profile activation in this owner-local increment.

Status: **consumer design reviewed; shared implementation/acceptance pending**. New cycle 1/3 after SYNC-02; return to regia now for the shared boundary, not after using the remaining increments. No formal independent owner approval, deployment, merge or real authority.
