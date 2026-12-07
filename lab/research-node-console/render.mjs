// Standalone offline read-only prototype. Stdout only; never included in dist.
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import {esc} from '../../site.mjs';
import {fixture} from './fixture.mjs';
import {projectFixture} from './projection.mjs';
import {projectHostObservation} from './host-capability.mjs';
const css=":root{color-scheme:dark;--bg:#101b25;--panel:#172733;--ink:#e5efef;--accent:#67d8c3;--line:#486071;--muted:#b3c9d1;--warning:#f5c57a;font:15px/1.6 system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--ink)}*{box-sizing:border-box}body{margin:0}header,main,footer{max-width:1280px;margin:auto;padding:1.2rem 1.6rem}header{border-bottom:1px solid var(--line);display:flex;gap:1rem;align-items:center;justify-content:space-between;flex-wrap:wrap}a{color:var(--accent);text-decoration:none}a:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:4px}nav{display:flex;gap:1.1rem;flex-wrap:wrap}.brand{font-weight:800;letter-spacing:-.03em}.eyebrow,.tag{font:.77rem/1.5 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.07em;color:var(--accent)}h1{font-size:clamp(2rem,4vw,3rem);line-height:1.1;letter-spacing:-.04em;margin:.4rem 0}h2{font-size:1.35rem;margin:0 0 .75rem}h3{margin:.5rem 0}p{margin:.6rem 0;color:var(--muted)}section{margin:1.7rem 0}.notice{border-left:3px solid var(--warning);background:var(--panel);padding:.8rem 1rem;margin:1.1rem 0;color:var(--ink)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:.8rem}.panel{background:var(--panel);border:1px solid var(--line);padding:1rem;border-radius:12px;min-width:0}.value{font-size:1.9rem;font-weight:700;font-variant-numeric:tabular-nums}.muted{color:var(--muted)}.warning{color:var(--warning)}.table-wrap{overflow:auto;border:1px solid var(--line);border-radius:12px}table{width:100%;border-collapse:collapse;font-size:.88rem;text-align:left}th,td{padding:.75rem .8rem;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:650;background:var(--panel)}tr:last-child td{border-bottom:0}code{font: .79rem ui-monospace,monospace;overflow-wrap:anywhere}details{margin:.55rem 0;border:1px solid var(--line);border-radius:10px;padding:.7rem 1rem;background:var(--panel)}summary{cursor:pointer;font-weight:650}dl{display:grid;grid-template-columns:minmax(125px,200px) 1fr;gap:.45rem 1rem}dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}.two{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.skip{position:absolute;left:1rem;top:-10rem;background:var(--panel);padding:.6rem}.skip:focus{top:1rem}footer{border-top:1px solid var(--line);color:var(--muted);font-size:.85rem}@media(max-width:720px){header,main,footer{padding:1rem}.two{grid-template-columns:1fr}dl{grid-template-columns:1fr;gap:.2rem}dd{margin-bottom:.55rem}}";
const h=x=>esc(x===null||x===undefined?"Unknown":x);
const mem=x=>x===null||x===undefined?"Unknown":(x/(1024**3)).toLocaleString("en-US",{maximumFractionDigits:2})+" GiB";
const row=(k,v)=>"<dt>"+h(k)+"</dt><dd>"+h(v)+"</dd>";
const metric=(label,value)=>'<div class="panel"><div class="muted">'+h(label)+'</div><div class="value">'+h(value)+'</div></div>';
const code=x=>"<code>"+h(x)+"</code>";
function deviceList(devices){
  if(devices===null)return "Unknown";
  if(!devices.length)return "None reported";
  return devices.map(x=>x.label+": "+mem(x.memoryBytes)).join(" · ");
}
function nodeRow(n){
  const hw=n.reportedHardware;
  return "<tr><td><strong>"+h(n.label)+"</strong><br>"+code(n.ref)+"</td><td>"+h(n.enrollment)+" / "+h(n.maintenance)+"</td><td>"+h(n.freshness)+(n.ageSeconds===null?"":" · "+h(n.ageSeconds)+" s")+"</td><td>"+h(hw?.cpuThreads)+" threads<br>"+h(mem(hw?.ramBytes))+" RAM<br><span class='muted'>"+h(n.observationBasis)+"</span></td><td>"+h(deviceList(hw?.devices??null))+"</td><td>"+h(n.qualification)+"</td><td class='warning'>Blocked</td></tr>";
}
function detail(n){
  const hw=n.reportedHardware;
  return "<details><summary>"+h(n.label)+" — "+h(n.freshness)+"</summary><dl>"+
    row("Logical fixture identity",n.ref)+row("Enrolled principal","Not authenticated")+
    row("Selected fixture incarnation",n.incarnation)+row("Selected observation sequence",n.selectedSequence)+
    row("Received at",n.observedAt)+row("Observation basis",n.observationBasis)+
    row("Declared RAM (report)",mem(hw?.ramBytes))+row("Reported reserved RAM",mem(hw?.reservedRamBytes))+
    row("Reported used RAM",mem(hw?.observedUsedRamBytes))+row("Per-device memory",deviceList(hw?.devices??null))+
    row("Reported runtime",n.runtime?.label)+row("Reported precision",n.runtime?.precision)+
    row("Current node authority","Not established")+row("Restore/currentness reconciliation","No authorized live source")+row("Dispatch readiness","Blocked")+row("Readiness diagnostics",n.reasons.join("; "))+"</dl></details>";
}
function hostSection(host){
  const source=host.source;
  const kind=source?.kind==="ci-disposable-host"?"Disposable CI-host observation":
    source?.kind==="synthetic-test"?"Constructed observation test":"No host sample supplied";
  return '<section id="host-capability"><h2>Offline capability evidence</h2><div class="panel"><h3>'+h(kind)+'</h3>'+
    '<p>Separate from the fictional nodes above and from any actual fleet. Only fixed scalar host observations; no device inventory or workload test. Currentness is local to the same observation invocation, not authenticated time or permission.</p><dl>'+
    row("Observation status",host.status)+row("Observed at (reported UTC)",host.observedAt)+
    row("Capture duration (ms)",host.elapsedMs)+row("Age at projection (ms)",host.ageMs)+
    row("Checkout commit",source?.checkoutCommit)+row("Collector Git blob",source?.collectorBlob)+
    row("CPU parallelism (OS recommendation)",host.parallelism)+row("OS-reported total RAM",mem(host.totalMemoryBytes))+
    row("Process memory constraint (reported)",mem(host.constrainedMemoryBytes))+
    row("Available memory at sample (reported)",mem(host.availableMemoryBytes))+
    row("Platform",host.platform)+row("Architecture",host.architecture)+row("Probe Node.js version",host.probeNodeVersion)+
    row("Accelerators / VRAM","Not probed — unknown")+row("Model runtime","Not qualified")+
    row("Precision",host.precision)+row("Capability qualification","Unqualified")+
    row("Host dispatch readiness","Blocked")+
    '</dl><p>Parallelism is not a physical core count or CPU quota. Reported memory figures are not reservations or a proven available workload budget. No model or GPU runtime is qualified, even when an observation is fresh.</p></div></section>';
}
function workRow(w){
  return "<tr><td>"+code(w.ref)+"</td><td>"+code(w.nodeRef)+"</td><td>"+h(w.workState)+"</td><td>"+h(w.availability)+"</td><td>"+h(w.receiptDisposition)+"</td><td>"+h(w.semanticOutcome)+"</td><td>"+h(w.operationalCode)+"</td><td>"+h(w.replayState)+"</td></tr>";
}
export function render(view,sample=null,selected=null,asOfTick=null){
  const c=view.counts;
  const host=projectHostObservation(sample,selected,asOfTick);
  return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>wam.run | Research Node Console (synthetic design)</title><style>'+css+'</style></head><body>'+
    '<a class="skip" href="#main">Skip to content</a><header><span class="brand">wam.run <span class="tag">/ execution lab</span></span><nav aria-label="Console sections"><a href="#nodes">Nodes</a><a href="#work">Work &amp; evidence</a><a href="#gates">Readiness</a></nav><span class="tag">READ ONLY</span></header>'+
    '<main id="main"><p class="eyebrow">WAM-EXEC-NODE-002A / local design</p><h1>Research Node Console</h1><p>Fleet observations, execution readiness and historical evidence, with authority and availability kept separate.</p>'+
    '<div class="notice"><strong>SYNTHETIC SCENARIO — no real telemetry.</strong> All node, workload and receipt examples are invented presentation fixtures. A separate disposable-host sample, if supplied by the CI harness, is an observation only. No registration, grants, assignment, inference, custody or live connection. Snapshot '+h(view.asOf)+'; illustrative freshness threshold '+h(view.freshnessThresholdSeconds)+' s, not a lease policy.</div>'+
    '<div class="grid">'+metric("Fixture nodes",c.nodes)+metric("Fresh reports",c.fresh)+metric("Stale reports",c.stale)+metric("Unknown / conflict",c.unknown+c.conflict)+metric("Authorized fixture nodes",c.authorized)+'</div>'+
    '<section id="nodes"><h2>Node inventory</h2><p>Reported capacity, observation freshness and enrollment are independent. Qualification labels describe the fixture, not current attestation. Stale values are historical; unknown is not zero. Memory of separate accelerators is not pooled.</p>'+
    '<div class="table-wrap"><table><thead><tr><th>Node</th><th>Identity / maintenance</th><th>Observation</th><th>Reported host</th><th>Per-device memory</th><th>Fixture qualification</th><th>Dispatch</th></tr></thead><tbody>'+view.nodes.map(nodeRow).join("")+'</tbody></table></div>'+
    '<h3>Node detail</h3>'+view.nodes.map(detail).join("")+'</section>'+hostSection(host)+
    '<section id="work"><h2>Work &amp; evidence</h2><p>Illustrations of the existing documentary worker, historical disposition, semantic outcome and current availability. They are not actual model jobs or receipts. Operational timeout is not a scripted semantic timeout. Retained metadata is not proof of current access or replay; an unavailable original does not rewrite the historical receipt. These examples do not represent disclosure of actual denied records.</p>'+
    '<div class="table-wrap"><table><thead><tr><th>Attempt</th><th>Node</th><th>Work state</th><th>Availability</th><th>Historical review</th><th>Semantic outcome</th><th>Operational error</th><th>Replay</th></tr></thead><tbody>'+view.work.map(workRow).join("")+'</tbody></table></div></section>'+
    '<section id="gates"><h2>Readiness — pinned SYNC-05 / 05B evidence</h2><div class="two"><div class="panel"><h3>Accepted laboratory evidence</h3><dl>'+
    row("Central checkpoint","03fa799860913c8ef772e92e17dbbb47d0f482fd")+row("B–E object methods","76/76")+row("Historical pre-lifecycle replay","64/64")+row("Execution regression baseline","99/99")+row("Central plan coverage","22/29 bounded synthetic vectors")+
    '</dl></div><div class="panel"><h3 class="warning">No real execution authority</h3><dl>'+row("Provider qualification","Full F/G NOT_RUN")+row("Authority / all-copy lifecycle","P14/P16 blocked")+row("Loader / state / runtime","AB06/09/10 open")+row("Actual model admission","HOLD")+row("Scientific allocation","Not authorized")+'</dl></div></div>'+
    '<div class="two" style="margin-top:1rem"><div class="panel"><h3>F.2 survivor restore — synthetic evidence</h3><dl>'+
    row("Exact acceptance commit","0eb2b65502748d1c615181213a7ed023e52619c0")+row("F.2 methods","20/20")+row("Cumulative object methods","96/96")+row("Actual stale SQLite snapshot restores","18")+row("Restore scope","Same enrolled surviving object/binding topology, same boot")+row("Independent expected head","Trusted fixture only; not a production authority")+
    '</dl><p>Old grants remain fenced. Missing or uncertain current authority blocks access. Historical receipt integrity is independent of current permission and availability.</p></div>'+
    '<div class="panel"><h3 class="warning">Live readiness — not established</h3><dl>'+
    row("Current node authority","Not established")+row("Actual node count","Unknown — no authorized source")+row("Actual attempt count","Unknown — no authorized source")+row("Node / principal binding","Not approved")+row("Restore incarnation / current observation","Not qualified")+row("Scoped read / attempt-to-node mapping","Unresolved")+
    '</dl><p>F.3 metadata rehearsal deliberately leaves execution sources empty. An empty schema or missing read path is not a verified empty fleet. Fixture freshness, an earlier accepted receipt, or a retained object cannot authorize dispatch. No real node readiness is asserted.</p></div></div>'+
    '<p>Sources: exact SYNC-05 coordination/baseline, F.2 acceptance at 0eb2b655, F.3 source-readiness report at abc4dd1 and historical acceptance reports. These figures are pinned documentary observations, not live telemetry or values calculated from the fictional nodes above.</p></section>'+
    '</main><footer>Local design prototype · no service endpoints · no writes · no automatic refresh · not a public route.</footer></body></html>';
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  process.stdout.write(render(projectFixture(fixture))+"\n");
}
