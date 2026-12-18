import test from 'node:test';
import assert from 'node:assert/strict';
import {readdirSync,readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {fixture} from '../lab/research-node-console/fixture.mjs';
import {projectFixture,DEMO_FRESHNESS_MS} from '../lab/research-node-console/projection.mjs';
import {render} from '../lab/research-node-console/render.mjs';
import {createHostContext,isDisposableCi,collectCiHost,projectHostObservation,HOST_FRESHNESS_MS,MAX_SAMPLE_MS,HOST_LOG_MAX_BYTES} from '../lab/research-node-console/host-capability.mjs';
const input=()=>structuredClone(fixture);
const projection=()=>projectFixture(input());
test("fixture deterministic and no input mutation",()=>{
  const x=input(),before=structuredClone(x);
  assert.deepEqual(projectFixture(x),projectFixture(x));
  assert.deepEqual(x,before);
  assert.deepEqual(projection().counts,{nodes:5,fresh:2,stale:1,unknown:1,conflict:1,authorized:0});
});
test("fixture-only bounded scope and unique identities",()=>{
  let x=input();x.mode="live";assert.throws(()=>projectFixture(x),/FIXTURE_ONLY/);
  x=input();x.nodes[0].scope="fixture:other";assert.throws(()=>projectFixture(x),/FIXTURE_NODE_SCOPE/);
  x=input();x.nodes.push(x.nodes[0]);assert.throws(()=>projectFixture(x),/FIXTURE_NODE_DUPLICATE/);
  x=input();x.nodes=Array(17).fill(x.nodes[0]);assert.throws(()=>projectFixture(x),/FIXTURE_BOUND/);
  x=input();x.work[0].nodeRef="fixture:absent";assert.throws(()=>projectFixture(x),/FIXTURE_WORK_NODE/);
});
test("freshness equality and no current claim from stale report",()=>{
  const x=input();x.nodes[0].observation.receivedAt=x.asOf-DEMO_FRESHNESS_MS;
  const n=projectFixture(x).nodes[0];
  assert.equal(n.freshness,"stale");assert.equal(n.observationBasis,"historical-fixture");
  assert.equal(n.dispatchEligible,false);
});
test("future, wrong incarnation and wrong sequence never selected",()=>{
  for(const change of [o=>{o.receivedAt=fixture.asOf+1},o=>{o.incarnation="fixture:other-boot"},o=>{o.sequence+=1},o=>{o.sequence-=1}]){
    const x=input();change(x.nodes[0].observation);
    const n=projectFixture(x).nodes[0];
    assert.equal(n.freshness,"conflict");assert.equal(n.reportedHardware,null);
    assert.equal(n.dispatchEligible,false);
  }
});
test("unknown is not zero and device capacities remain separate",()=>{
  const v=projection();assert.equal(v.nodes[4].reportedHardware,null);
  assert.equal(v.nodes[0].reportedHardware.devices.length,0);
  assert.equal(v.nodes[2].reportedHardware.devices.length,2);
  assert.equal(v.nodes[2].reportedHardware.devices[0].memoryBytes,8*1024**3);
  assert.equal(v.nodes[1].reportedHardware.reservedRamBytes,null);
  const x=input();x.nodes[0].observation.hardware.ramBytes=-1;
  x.nodes[0].observation.hardware.devices=null;
  const n=projectFixture(x).nodes[0];assert.equal(n.reportedHardware.ramBytes,null);assert.equal(n.reportedHardware.devices,null);
});
test("authority is not derived from reported enrollment or capability",()=>{
  const x=input();x.executionAuthorized=true;
  x.nodes[0].authenticated=true;x.nodes[0].dispatchEligible=true;x.nodes[0].executionAuthorized=true;
  const v=projectFixture(x);
  assert.equal(v.mutationsEnabled,false);assert.equal(v.executionAuthorized,false);
  assert.ok(v.nodes.every(n=>!n.authenticated&&!n.executionAuthorized&&!n.dispatchEligible));
  assert.equal(v.counts.authorized,0);
});
test("operational timeout, semantic timeout and purge history are independent",()=>{
  const v=projection(),op=v.work[1],semantic=v.work[2],purged=v.work[3];
  assert.equal(op.operationalCode,"WORKER_TIMEOUT");assert.equal(op.semanticOutcome,null);assert.equal(op.receiptDisposition,null);
  assert.equal(semantic.semanticOutcome,"timeout");assert.equal(semantic.operationalCode,null);
  assert.equal(purged.receiptDisposition,"incomplete");assert.equal(purged.replayState,"unavailable");
  assert.ok(v.work.every(w=>!w.semanticReceiptCreated&&!w.executionAuthorized));
});
test("untrusted extra fields excluded and text escaped",()=>{
  const x=input();x.nodes[0].credential="never-project-this";x.nodes[0].observation.path="never-project-path";
  x.nodes[0].label="<script>alert(1)</script>";
  const v=projectFixture(x),html=render(v);
  assert.ok(!JSON.stringify(v).includes("never-project"));
  assert.ok(html.includes("&lt;script&gt;"));assert.ok(!html.includes("<script>"));
});
test("read-only HTML with no live routes, no scripts or mutation controls",()=>{
  const html=render(projection());
  assert.match(html,/SYNTHETIC SCENARIO/);assert.match(html,/noindex,nofollow/);
  assert.match(html,/default-src 'none'/);
  assert.doesNotMatch(html,/<(?:script|form|input|button|iframe|img|link)\b/i);
  assert.doesNotMatch(html,/\b(?:src|href)=["'](?:https?:|\/)/i);
  assert.match(html,/Historical review/);assert.match(html,/Unknown/);
});
test("public build retains four historical routes within exactly eleven HTML routes and no prototype",()=>{
  const dist=fileURLToPath(new URL('../dist/',import.meta.url));
  const html=readdirSync(dist,{recursive:true}).filter(x=>String(x).endsWith(".html")).map(x=>String(x).replaceAll("\\","/")).sort();
  assert.deepEqual(html,["architecture/index.html","benchmarking/index.html","environments/index.html","evidence/index.html","index.html","inference/index.html","nodes/index.html","protocol/index.html","reproducibility/index.html","resources/index.html","safety/index.html"]);
  for(const path of ["evidence/index.html","index.html","protocol/index.html","safety/index.html"])assert.ok(html.includes(path));
  const evidence=readFileSync(dist+"/evidence/index.html","utf8");
  assert.match(evidence,/No public run evidence has been published/);
  assert.match(evidence,/<meta name="robots" content="noindex,follow">/);
  for(const path of html)assert.ok(!readFileSync(dist+"/"+path,"utf8").includes("Research Node Console"));
});

test("F.2 documentary evidence is visibly separate from unavailable live readiness",()=>{
  const html=render(projection());
  assert.match(html,/Authorized fixture nodes/);
  assert.match(html,/F\.2 survivor restore — synthetic evidence/);
  assert.match(html,/<dt>F\.2 methods<\/dt><dd>20\/20<\/dd>/);
  assert.match(html,/<dt>Cumulative object methods<\/dt><dd>96\/96<\/dd>/);
  assert.match(html,/<dt>Actual node count<\/dt><dd>Unknown — no authorized source<\/dd>/);
  assert.match(html,/<dt>Actual attempt count<\/dt><dd>Unknown — no authorized source<\/dd>/);
  assert.match(html,/<dt>Provider qualification<\/dt><dd>Full F\/G NOT_RUN<\/dd>/);
  assert.match(html,/not a verified empty fleet/);
});
test("stale, unknown, conflicting or withdrawn fixture observations cannot establish current readiness",()=>{
  for(const variant of [
    n=>{n.observation.receivedAt=fixture.asOf-DEMO_FRESHNESS_MS},
    n=>{n.observation=null},
    n=>{n.observation.incarnation="fixture:old-incarnation"},
    n=>{n.enrollment="suspended"},
    n=>{n.enrollment="retired"},
    n=>{n.enrollment="quarantined"}
  ]){
    const x=input(),n=x.nodes[0];variant(n);
    n.qualification="fixture-probe";
    n.restoreReady=true;n.currentAuthority=true;n.authenticated=true;n.dispatchEligible=true;
    const v=projectFixture(x),p=v.nodes[0],html=render(v);
    assert.equal(p.authenticated,false);assert.equal(p.executionAuthorized,false);
    assert.equal(p.dispatchEligible,false);assert.equal(v.counts.authorized,0);
    assert.ok(!Object.hasOwn(p,"restoreReady")&&!Object.hasOwn(p,"currentAuthority"));
    assert.match(html,/<dt>Current node authority<\/dt><dd>Not established<\/dd>/);
    assert.match(html,/<dt>Dispatch readiness<\/dt><dd>Blocked<\/dd>/);
    assert.equal((html.match(/<td class='warning'>Blocked<\/td>/g)||[]).length,v.nodes.length);
  }
});
test("historical fixture disposition is not rewritten by current unavailability",()=>{
  const v=projection(),old=v.work[2];
  for(const availability of ["revoked","retention_expired","purge_pending","payload_purged","original_unavailable"]){
    const x=input();x.work[2].availability=availability;
    x.work[2].executionAuthorized=true;x.work[2].replayEstablished=true;
    const w=projectFixture(x).work[2];
    assert.equal(w.receiptDisposition,old.receiptDisposition);
    assert.equal(w.semanticOutcome,old.semanticOutcome);
    assert.equal(w.replayState,"unavailable");
    assert.equal(w.executionAuthorized,false);
    assert.equal(w.semanticReceiptCreated,false);
  }
  assert.equal(old.replayState,"not_established_in_view");
});

const hostContext=()=>createHostContext("synthetic-test","a".repeat(40),"b".repeat(40));
function hostSample(context){
  return {kind:context.kind,checkoutCommit:context.checkoutCommit,collectorBlob:context.collectorBlob,
    domain:context.domain,started:100,finished:101,observedAtMs:fixture.asOf,
    values:{parallelism:4,totalMemoryBytes:8*1024**3,constrainedMemoryBytes:0,availableMemoryBytes:0,
      platform:"linux",architecture:"x64",probeNodeVersion:"22.1.0"}};
}
function blockedHost(p){
  assert.equal(p.authenticated,false);assert.equal(p.executionAuthorized,false);
  assert.equal(p.dispatchEligible,false);assert.equal(p.mutationsEnabled,false);
  assert.equal(p.qualification,"unqualified");assert.equal(p.accelerators,"not-probed");
  assert.equal(p.modelRuntime,"not-qualified");assert.equal(p.precision,null);
}
test("host collection requires explicit hosted CI scope and independently selected source pins",()=>{
  const env={GITHUB_ACTIONS:"true",RUNNER_ENVIRONMENT:"github-hosted",RUNNER_OS:"Linux",
    GITHUB_REPOSITORY:"OpenRGD/wam.run",WAM_NODE_CAPABILITY_LAB:"002A-read-only",
    WAM_CAPABILITY_SOURCE_COMMIT:"a".repeat(40),WAM_CAPABILITY_SOURCE_BLOB:"b".repeat(40)};
  assert.equal(isDisposableCi(env),true);
  for(const key of Object.keys(env)){
    const missing={...env};delete missing[key];assert.equal(isDisposableCi(missing),false);
  }
  for(const [key,val] of [["RUNNER_ENVIRONMENT","self-hosted"],["GITHUB_REPOSITORY","other/repo"],
    ["RUNNER_OS","Windows"],["WAM_CAPABILITY_SOURCE_COMMIT","latest"],["WAM_NODE_CAPABILITY_LAB","yes"]]){
    assert.equal(isDisposableCi({...env,[key]:val}),false);
  }
  assert.throws(()=>createHostContext("synthetic-test","latest","b".repeat(40)),/HOST_CONTEXT_INVALID/);
  assert.throws(()=>collectCiHost(hostContext()),/HOST_CI_ONLY/);
});
test("default preview performs no collection and does not infer a live fleet count",()=>{
  const p=projectHostObservation();blockedHost(p);
  assert.equal(p.status,"not_collected");assert.equal(p.parallelism,null);assert.equal(p.source,null);
  const html=render(projection());
  assert.match(html,/No host sample supplied/);
  assert.match(html,/<dt>Actual node count<\/dt><dd>Unknown — no authorized source<\/dd>/);
  assert.doesNotMatch(html,/Disposable CI-host observation/);
});
test("selected synthetic scalar observation is separate from all qualification and authority",()=>{
  const c=hostContext(),raw=hostSample(c),p=projectHostObservation(raw,c,102);
  assert.equal(p.status,"observed");assert.equal(p.parallelism,4);
  assert.equal(p.totalMemoryBytes,8*1024**3);assert.equal(p.constrainedMemoryBytes,null);
  assert.equal(p.availableMemoryBytes,0);assert.equal(p.ageMs,1);
  assert.equal(p.source.kind,"synthetic-test");assert.equal(p.source.checkoutCommit,c.checkoutCommit);
  blockedHost(p);
  const before=projection(),html=render(before,raw,c,102);
  assert.deepEqual(before,projection());
  assert.match(html,/Constructed observation test/);
  assert.match(html,/<dt>CPU parallelism \(OS recommendation\)<\/dt><dd>4<\/dd>/);
  assert.match(html,/<dt>Process memory constraint \(reported\)<\/dt><dd>Unknown<\/dd>/);
  assert.match(html,/<dt>Available memory at sample \(reported\)<\/dt><dd>0 GiB<\/dd>/);
  assert.match(html,/<dt>Host dispatch readiness<\/dt><dd>Blocked<\/dd>/);
});
test("missing and invalid primary or optional scalars stay unknown; no guessed capacity",()=>{
  const c=hostContext(),raw=hostSample(c);
  raw.values.parallelism=-1;raw.values.constrainedMemoryBytes=NaN;
  raw.values.availableMemoryBytes=undefined;
  let p=projectHostObservation(raw,c,102);blockedHost(p);
  assert.equal(p.status,"partial");assert.equal(p.parallelism,null);
  assert.equal(p.constrainedMemoryBytes,null);assert.equal(p.availableMemoryBytes,null);
  raw.values.totalMemoryBytes=Number.MAX_SAFE_INTEGER+1;
  p=projectHostObservation(raw,c,102);assert.equal(p.status,"unavailable");
  assert.equal(p.totalMemoryBytes,null);blockedHost(p);
});
test("source, same-invocation context and observation time are independent expectations",()=>{
  const c=hostContext();
  for(const raw of [
    {...hostSample(c),checkoutCommit:"c".repeat(40)},
    {...hostSample(c),collectorBlob:"c".repeat(40)},
    {...hostSample(c),kind:"ci-disposable-host"},
    {...hostSample(c),started:102},
    {...hostSample(c),finished:100+MAX_SAMPLE_MS+1},
    {...hostSample(c),observedAtMs:NaN}
  ]){
    const p=projectHostObservation(raw,c,10000);
    assert.equal(p.status,"incompatible");assert.equal(p.source,null);assert.equal(p.parallelism,null);blockedHost(p);
  }
  for(const [ctx,tick] of [[hostContext(),102],[null,102],[c,100],[c,null]]){
    const p=projectHostObservation(hostSample(c),ctx,tick);assert.equal(p.status,"incompatible");blockedHost(p);
  }
});
test("stale equality and out-of-profile platform or probe runtime never project current capacity",()=>{
  const c=hostContext(),raw=hostSample(c);
  assert.equal(projectHostObservation(raw,c,101+HOST_FRESHNESS_MS-1).status,"observed");
  const stale=projectHostObservation(raw,c,101+HOST_FRESHNESS_MS);
  assert.equal(stale.status,"stale");assert.equal(stale.parallelism,null);
  assert.equal(stale.totalMemoryBytes,null);assert.ok(stale.observedAt);blockedHost(stale);
  for(const values of [{platform:"win32"},{architecture:"unknown"},{probeNodeVersion:"20.1.0"},{probeNodeVersion:null}]){
    const p=projectHostObservation({...raw,values:{...raw.values,...values}},c,102);
    assert.equal(p.status,"incompatible");assert.equal(p.probeNodeVersion,null);blockedHost(p);
  }
});
test("unqualified accelerator/runtime and injected private fields cannot be promoted or disclosed",()=>{
  const c=hostContext(),raw=hostSample(c);
  Object.assign(raw,{authenticated:true,executionAuthorized:true,dispatchEligible:true,mutationsEnabled:true,
    qualification:"qualified",hostname:"never-project-host",credential:"never-project-secret"});
  Object.assign(raw.values,{devices:[{serial:"never-project-device",memoryBytes:99}],modelRuntime:"ready",
    precision:"fp16",driver:"never-project-driver",path:"never-project-path"});
  const p=projectHostObservation(raw,c,102),html=render(projection(),raw,c,102);
  blockedHost(p);assert.ok(Buffer.byteLength(JSON.stringify(p),"utf8")<=HOST_LOG_MAX_BYTES);
  assert.doesNotMatch(JSON.stringify(p)+html,/never-project/);
  assert.match(html,/<dt>Accelerators \/ VRAM<\/dt><dd>Not probed — unknown<\/dd>/);
  assert.match(html,/<dt>Model runtime<\/dt><dd>Not qualified<\/dd>/);
  assert.doesNotMatch(html,/<(?:script|form|input|button|iframe|img|link)\b/i);
  assert.doesNotMatch(html,/\b(?:src|href)=["'](?:https?:|\/)/i);
});
