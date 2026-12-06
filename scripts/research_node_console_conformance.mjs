import test from 'node:test';
import assert from 'node:assert/strict';
import {readdirSync,readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {fixture} from '../lab/research-node-console/fixture.mjs';
import {projectFixture,DEMO_FRESHNESS_MS} from '../lab/research-node-console/projection.mjs';
import {render} from '../lab/research-node-console/render.mjs';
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
test("existing public build remains exactly four HTML routes and no prototype",()=>{
  const dist=fileURLToPath(new URL('../dist/',import.meta.url));
  const html=readdirSync(dist,{recursive:true}).filter(x=>String(x).endsWith(".html")).map(x=>String(x).replaceAll("\\","/")).sort();
  assert.deepEqual(html,["evidence/index.html","index.html","protocol/index.html","safety/index.html"]);
  for(const path of html)assert.ok(!readFileSync(dist+"/"+path,"utf8").includes("Research Node Console"));
});
