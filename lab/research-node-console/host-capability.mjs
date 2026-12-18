// Owner-local disposable CI observation. Not a wire schema, node identity,
// telemetry service, runtime qualification or authority verifier.
import {availableParallelism,totalmem} from 'node:os';
import {performance} from 'node:perf_hooks';
import {DEMO_FRESHNESS_MS} from './projection.mjs';

export const MAX_SAMPLE_MS=2000; // consistency bound, not a hard deadline
export const HOST_FRESHNESS_MS=DEMO_FRESHNESS_MS; // presentation only
export const HOST_LOG_MAX_BYTES=4096; // local diagnostic bound, not transfer policy
const sha=x=>typeof x==="string"&&/^[a-f0-9]{40}$/.test(x);
const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const integer=x=>Number.isSafeInteger(x)&&x>=0;
const positive=x=>integer(x)&&x>0?x:null;
const nonnegative=x=>integer(x)?x:null;
const mode=x=>x==="ci-disposable-host"||x==="synthetic-test";
const need=(ok,code)=>{if(!ok)throw new Error(code)};
const contextOK=c=>object(c)&&mode(c.kind)&&sha(c.checkoutCommit)&&sha(c.collectorBlob)&&typeof c.domain==="symbol";

// Selected independently before collection. Local symbol is only a same-
// invocation comparison, never a persistent identity or clock attestation.
export function createHostContext(kind,checkoutCommit,collectorBlob){
  need(mode(kind)&&sha(checkoutCommit)&&sha(collectorBlob),"HOST_CONTEXT_INVALID");
  return Object.freeze({kind,checkoutCommit,collectorBlob,domain:Symbol("local-observation")});
}
export function isDisposableCi(env){
  return object(env)&&env.GITHUB_ACTIONS==="true"&&env.RUNNER_ENVIRONMENT==="github-hosted"&&
    env.RUNNER_OS==="Linux"&&typeof env.GITHUB_REPOSITORY==="string"&&
    env.GITHUB_REPOSITORY.toLowerCase()==="openrgd/wam.run"&&
    env.WAM_NODE_CAPABILITY_LAB==="002A-read-only"&&
    sha(env.WAM_CAPABILITY_SOURCE_COMMIT)&&sha(env.WAM_CAPABILITY_SOURCE_BLOB);
}
export function selectedCiContext(){
  need(isDisposableCi(process.env),"HOST_CI_ONLY");
  return createHostContext("ci-disposable-host",process.env.WAM_CAPABILITY_SOURCE_COMMIT,
    process.env.WAM_CAPABILITY_SOURCE_BLOB);
}
export const localTick=()=>Math.floor(performance.now());
function scalar(fn){try{return fn()}catch{return null}}
export function collectCiHost(context){
  // Cooperative trusted workflow guard before host capability calls, not
  // attestation or a security boundary against a hostile host.
  need(contextOK(context)&&context.kind==="ci-disposable-host"&&isDisposableCi(process.env)&&
    context.checkoutCommit===process.env.WAM_CAPABILITY_SOURCE_COMMIT&&
    context.collectorBlob===process.env.WAM_CAPABILITY_SOURCE_BLOB,"HOST_CI_ONLY");
  const started=localTick();
  const values={
    parallelism:scalar(()=>availableParallelism()),
    totalMemoryBytes:scalar(()=>totalmem()),
    constrainedMemoryBytes:scalar(()=>process.constrainedMemory()),
    availableMemoryBytes:scalar(()=>process.availableMemory()),
    platform:process.platform,architecture:process.arch,probeNodeVersion:process.versions.node
  };
  return Object.freeze({kind:context.kind,checkoutCommit:context.checkoutCommit,
    collectorBlob:context.collectorBlob,domain:context.domain,started,finished:localTick(),
    observedAtMs:Date.now(),values:Object.freeze(values)});
}
function empty(status){
  return {status,source:null,observedAt:null,elapsedMs:null,ageMs:null,
    parallelism:null,totalMemoryBytes:null,constrainedMemoryBytes:null,availableMemoryBytes:null,
    platform:null,architecture:null,probeNodeVersion:null,accelerators:"not-probed",
    modelRuntime:"not-qualified",precision:null,qualification:"unqualified",
    authenticated:false,executionAuthorized:false,dispatchEligible:false,mutationsEnabled:false};
}
export function projectHostObservation(sample=null,selected=null,asOfTick=null){
  // Trusted-harness observations and constructed test cases only. Never
  // authenticate input, read hardware or accept a serialized report as current.
  if(sample===null||sample===undefined)return empty("not_collected");
  if(!object(sample)||!contextOK(selected)||sample.kind!==selected.kind||
     sample.checkoutCommit!==selected.checkoutCommit||sample.collectorBlob!==selected.collectorBlob||
     sample.domain!==selected.domain||!integer(sample.started)||!integer(sample.finished)||
     sample.finished<sample.started||sample.finished-sample.started>MAX_SAMPLE_MS||
     !integer(asOfTick)||asOfTick<sample.finished||!integer(sample.observedAtMs)||
     sample.observedAtMs>8640000000000000||!object(sample.values))return empty("incompatible");
  const v=sample.values;
  // Collector profile only, not a model ABI.
  if(v.platform!=="linux"||!["x64","arm64"].includes(v.architecture)||
     typeof v.probeNodeVersion!=="string"||!/^22\.[0-9]{1,3}\.[0-9]{1,3}$/.test(v.probeNodeVersion))
    return empty("incompatible");
  const result=empty("stale");
  result.source={kind:selected.kind,checkoutCommit:selected.checkoutCommit,collectorBlob:selected.collectorBlob};
  result.observedAt=new Date(sample.observedAtMs).toISOString();
  result.elapsedMs=sample.finished-sample.started;result.ageMs=asOfTick-sample.finished;
  if(result.ageMs>=HOST_FRESHNESS_MS)return result; // no stale capacity as current
  result.platform=v.platform;result.architecture=v.architecture;result.probeNodeVersion=v.probeNodeVersion;
  result.parallelism=positive(v.parallelism);result.totalMemoryBytes=positive(v.totalMemoryBytes);
  // Zero constraint means unknown or none; never infer unlimited.
  result.constrainedMemoryBytes=positive(v.constrainedMemoryBytes);
  result.availableMemoryBytes=nonnegative(v.availableMemoryBytes);
  result.status=result.parallelism!==null&&result.totalMemoryBytes!==null?"observed":
    result.parallelism===null&&result.totalMemoryBytes===null?"unavailable":"partial";
  return result;
}
