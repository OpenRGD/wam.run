// Presentation-only scenario. Not telemetry, identity issuance, registry or wire input.
const GiB=1024**3;
const asOf=Date.parse("2026-12-06T14:00:00Z");
const received=seconds=>asOf-seconds*1000;
const observation=(incarnation,sequence,seconds,hardware,runtime)=>({
  incarnation,sequence,receivedAt:received(seconds),hardware,runtime
});
export const fixture={
  mode:"synthetic-presentation",
  scope:"fixture:console",
  asOf,
  nodes:[
    {ref:"fixture:node-cpu",label:"CPU research node",scope:"fixture:console",
     enrollment:"enrolled",maintenance:"normal",incarnation:"fixture:boot-cpu-1",selectedSequence:12,
     qualification:"fixture-probe",observation:observation("fixture:boot-cpu-1",12,20,
       {cpuThreads:8,ramBytes:16*GiB,reservedRamBytes:2*GiB,observedUsedRamBytes:3*GiB,devices:[]},
       {label:"Digest-only fixture",precision:"integer-exact"})},
    {ref:"fixture:node-gpu",label:"GPU research node",scope:"fixture:console",
     enrollment:"declared",maintenance:"normal",incarnation:"fixture:boot-gpu-1",selectedSequence:9,
     qualification:"unqualified",observation:observation("fixture:boot-gpu-1",9,420,
       {cpuThreads:12,ramBytes:32*GiB,reservedRamBytes:null,observedUsedRamBytes:null,
        devices:[{label:"Accelerator 0 (fixture)",memoryBytes:16*GiB}]},
       {label:"GPU runtime not qualified",precision:null})},
    {ref:"fixture:node-drain",label:"Workstation in maintenance",scope:"fixture:console",
     enrollment:"enrolled",maintenance:"draining",incarnation:"fixture:boot-drain-1",selectedSequence:5,
     qualification:"unqualified",observation:observation("fixture:boot-drain-1",5,40,
       {cpuThreads:16,ramBytes:64*GiB,reservedRamBytes:8*GiB,observedUsedRamBytes:10*GiB,
        devices:[{label:"Accelerator 0 (fixture)",memoryBytes:8*GiB},{label:"Accelerator 1 (fixture)",memoryBytes:8*GiB}]},
       {label:"No selected model runtime",precision:null})},
    {ref:"fixture:node-restart",label:"Restart reconciliation",scope:"fixture:console",
     enrollment:"quarantined",maintenance:"normal",incarnation:"fixture:boot-restart-2",selectedSequence:1,
     qualification:"unknown",observation:observation("fixture:boot-restart-1",38,10,
       {cpuThreads:4,ramBytes:8*GiB,reservedRamBytes:null,observedUsedRamBytes:null,devices:null},
       {label:"Previous incarnation",precision:null})},
    {ref:"fixture:node-new",label:"Unobserved node",scope:"fixture:console",
     enrollment:"declared",maintenance:"normal",incarnation:null,selectedSequence:null,
     qualification:"unknown",observation:null}
  ],
  // Existing documentary lifecycle/disposition/outcome vocabulary, projected as examples.
  // Never identify an actual receipt, claim, model, research protocol, or machine.
  work:[
    {ref:"fixture:attempt-pending",scope:"fixture:console",nodeRef:null,
     workState:"pending",availability:"retained",receiptDisposition:null,semanticOutcome:null,operationalCode:null},
    {ref:"fixture:attempt-operational",scope:"fixture:console",nodeRef:"fixture:node-cpu",
     workState:"retryable",availability:"retained",receiptDisposition:null,semanticOutcome:null,operationalCode:"WORKER_TIMEOUT"},
    {ref:"fixture:attempt-history",scope:"fixture:console",nodeRef:"fixture:node-cpu",
     workState:"finalized",availability:"retained",receiptDisposition:"fixture_pass",semanticOutcome:"timeout",operationalCode:null},
    {ref:"fixture:attempt-purged",scope:"fixture:console",nodeRef:null,
     workState:"payload_purged",availability:"payload_purged",receiptDisposition:"incomplete",semanticOutcome:"completed",operationalCode:null}
  ]
};
