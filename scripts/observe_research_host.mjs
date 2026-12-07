// Only explicit bounded hosted-CI step. No local preview entrypoint,
// arguments, stdin, persistence, network, GPU/model or external process.
import {selectedCiContext,collectCiHost,localTick,projectHostObservation,HOST_LOG_MAX_BYTES} from '../lab/research-node-console/host-capability.mjs';
import {fixture} from '../lab/research-node-console/fixture.mjs';
import {projectFixture} from '../lab/research-node-console/projection.mjs';
import {render} from '../lab/research-node-console/render.mjs';
const need=(ok,code)=>{if(!ok)throw new Error(code)};
try{
  need(process.argv.length===2,"HOST_ARGUMENTS_DENIED");
  const context=selectedCiContext(),sample=collectCiHost(context),tick=localTick();
  const observed=projectHostObservation(sample,context,tick);
  need(observed.status==="observed"&&observed.parallelism>0&&observed.totalMemoryBytes>0,
    "HOST_PRIMARY_OBSERVATION_UNAVAILABLE");
  need(observed.source.kind==="ci-disposable-host"&&!observed.authenticated&&
    !observed.executionAuthorized&&!observed.dispatchEligible&&!observed.mutationsEnabled&&
    observed.qualification==="unqualified"&&observed.accelerators==="not-probed"&&
    observed.modelRuntime==="not-qualified","HOST_BOUNDARY");
  const view=projectFixture(fixture),html=render(view,sample,context,tick);
  need(view.counts.nodes===5&&view.counts.authorized===0&&html.includes("Disposable CI-host observation")&&
    html.includes("<dt>Actual node count</dt><dd>Unknown — no authorized source</dd>")&&
    html.includes("<dt>Host dispatch readiness</dt><dd>Blocked</dd>")&&
    !/<(?:script|form|input|button|iframe|img|link)\b/i.test(html)&&
    !/\b(?:src|href)=["'](?:https?:|\/)/i.test(html),"HOST_CONSOLE_BOUNDARY");
  const report=JSON.stringify(observed);
  need(Buffer.byteLength(report,"utf8")<=HOST_LOG_MAX_BYTES,"HOST_OUTPUT_BOUND");
  process.stdout.write("WAM_NODE_002A_HOST_OBSERVATION "+report+"\n");
}catch{
  process.stderr.write("WAM_NODE_002A_OBSERVATION_FAILED\n");process.exitCode=1;
}
