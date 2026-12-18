// Local UI projection only. No live source ingestion, authentication, scheduling,
// receipt construction, cryptography, authority decision or shared schema.
export const DEMO_SCOPE="fixture:console";
export const DEMO_FRESHNESS_MS=120000; // illustrative UI age threshold, NOT a lease/TTL policy
const ID=/^fixture:[a-z0-9][a-z0-9-]{0,62}$/;
const enrollmentStates=["declared","enrolled","suspended","retired","quarantined"];
const maintenanceStates=["normal","draining","maintenance"];
const qualificationStates=["fixture-probe","unqualified","unknown"];
const workStates=["pending","leased","retryable","exhausted","finalized","revoked","retention_expired","purge_pending","payload_purged","original_unavailable"];
const availabilityStates=["retained","revoked","retention_expired","purge_pending","payload_purged","original_unavailable"];
const dispositions=["fixture_pass","rejected","incomplete","indeterminate"];
const outcomes=["completed","failed","timeout","aborted","unknown"];
const operationalCodes=["WORKER_TIMEOUT","WORKER_FAILED","VERIFIER_UNAVAILABLE","RESULT_DENIED"];
const need=(ok,code)=>{if(!ok)throw new Error(code)};
const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const id=x=>typeof x==="string"&&ID.test(x);
const integer=x=>Number.isSafeInteger(x)&&x>=0;
const text=x=>typeof x==="string"&&x.length>0&&x.length<=120&&!/[\x00-\x1f\x7f]/.test(x);
function nullableInt(x){return integer(x)?x:null}
function choice(x,options){return options.includes(x)?x:"unknown"}
function time(x){return integer(x)&&x<=8640000000000000}
function hardware(raw){
  if(!object(raw))return null;
  let devices=null;
  if(Array.isArray(raw.devices)&&raw.devices.length<=8&&raw.devices.every(d=>object(d)&&text(d.label))){
    devices=raw.devices.map(d=>({label:d.label,memoryBytes:nullableInt(d.memoryBytes)}));
  }
  return {cpuThreads:nullableInt(raw.cpuThreads),ramBytes:nullableInt(raw.ramBytes),
    reservedRamBytes:nullableInt(raw.reservedRamBytes),observedUsedRamBytes:nullableInt(raw.observedUsedRamBytes),devices};
}
function node(n,asOf){
  need(object(n)&&id(n.ref)&&text(n.label)&&n.scope===DEMO_SCOPE,"FIXTURE_NODE_SCOPE");
  const enrollment=choice(n.enrollment,enrollmentStates);
  const maintenance=choice(n.maintenance,maintenanceStates);
  const qualification=choice(n.qualification,qualificationStates);
  const o=n.observation;
  let freshness="unknown",ageSeconds=null,observedAt=null,reportedHardware=null,runtime=null;
  if(o!==null&&o!==undefined){
    if(!object(o)||!id(n.incarnation)||!integer(n.selectedSequence)||!id(o.incarnation)||
       !integer(o.sequence)||!time(o.receivedAt)||o.receivedAt>asOf||
       o.incarnation!==n.incarnation||o.sequence!==n.selectedSequence){
      // Never pick a new incarnation/sequence from the submitted observation.
      freshness="conflict";
    }else{
      observedAt=new Date(o.receivedAt).toISOString();
      const ageMs=asOf-o.receivedAt;
      ageSeconds=Math.floor(ageMs/1000);
      freshness=ageMs<DEMO_FRESHNESS_MS?"fresh":"stale";
      reportedHardware=hardware(o.hardware);
      runtime=object(o.runtime)?{label:text(o.runtime.label)?o.runtime.label:null,
        precision:text(o.runtime.precision)?o.runtime.precision:null}:null;
    }
  }
  // Reasons are presentation diagnostics, not an admission engine.
  const reasons=["Real authority not established"];
  if(enrollment!=="enrolled")reasons.push("Enrollment: "+enrollment);
  if(maintenance!=="normal")reasons.push("Maintenance: "+maintenance);
  if(freshness!=="fresh")reasons.push("Observation: "+freshness);
  if(qualification!=="fixture-probe")reasons.push("Runtime not qualified");
  return {ref:n.ref,label:n.label,enrollment,maintenance,qualification,
    incarnation:id(n.incarnation)?n.incarnation:null,
    selectedSequence:integer(n.selectedSequence)?n.selectedSequence:null,
    freshness,ageSeconds,observedAt,reportedHardware,runtime,
    observationBasis:freshness==="fresh"?"reported-fixture":freshness==="stale"?"historical-fixture":"unavailable",
    authenticated:false,executionAuthorized:false,dispatchEligible:false,reasons};
}
function work(w,refs){
  need(object(w)&&id(w.ref)&&w.scope===DEMO_SCOPE,"FIXTURE_WORK_SCOPE");
  need(w.nodeRef===null||(id(w.nodeRef)&&refs.has(w.nodeRef)),"FIXTURE_WORK_NODE");
  const state=choice(w.workState,workStates),availability=choice(w.availability,availabilityStates);
  const disposition=dispositions.includes(w.receiptDisposition)?w.receiptDisposition:null;
  // No semantic outcome inferred from a job status or operational code.
  const semanticOutcome=disposition!==null&&outcomes.includes(w.semanticOutcome)?w.semanticOutcome:null;
  return {ref:w.ref,nodeRef:w.nodeRef,workState:state,availability,
    receiptDisposition:disposition,semanticOutcome,
    operationalCode:operationalCodes.includes(w.operationalCode)?w.operationalCode:null,
    replayState:availability==="retained"?"not_established_in_view":availability==="unknown"?"unknown":"unavailable",
    semanticReceiptCreated:false,executionAuthorized:false};
}
export function projectFixture(input){
  need(object(input)&&input.mode==="synthetic-presentation"&&input.scope===DEMO_SCOPE,"FIXTURE_ONLY");
  need(time(input.asOf)&&Array.isArray(input.nodes)&&input.nodes.length<=16&&
       Array.isArray(input.work)&&input.work.length<=32,"FIXTURE_BOUND");
  const nodes=input.nodes.map(n=>node(n,input.asOf));
  const refs=new Set(nodes.map(n=>n.ref));
  need(refs.size===nodes.length,"FIXTURE_NODE_DUPLICATE");
  const items=input.work.map(w=>work(w,refs));
  need(new Set(items.map(w=>w.ref)).size===items.length,"FIXTURE_WORK_DUPLICATE");
  const counts={nodes:nodes.length,fresh:nodes.filter(n=>n.freshness==="fresh").length,
    stale:nodes.filter(n=>n.freshness==="stale").length,unknown:nodes.filter(n=>n.freshness==="unknown").length,
    conflict:nodes.filter(n=>n.freshness==="conflict").length,authorized:0};
  // Construct output by allowlist; do not spread arbitrary input or expose credentials/paths.
  return {mode:"synthetic-presentation",asOf:new Date(input.asOf).toISOString(),
    freshnessThresholdSeconds:DEMO_FRESHNESS_MS/1000,counts,nodes,work:items,
    executionAuthorized:false,mutationsEnabled:false};
}
