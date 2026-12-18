// Fixed technical reference and navigation, not editorial articles or CMS records.
export const config = {
  "pages": [
    {
      "path": "/protocol/",
      "label": "Run protocol",
      "title": "Run specifications and versioning",
      "desc": "Describe a World Action Model run before interpreting its outcome: immutable inputs, execution context, measurement and failure semantics.",
      "eyebrow": "RUN SPECIFICATION",
      "sections": [
        [
          "The specification is a declaration",
          "A run specification identifies the intended workload, selected artifact, adapter, task and environment revisions, input selection, seed, stopping conditions, resource ceilings and measurement procedure. Freeze these choices before execution. A specification is neither a command nor an authorization."
        ],
        [
          "Resolve the exact version",
          "A model name or mutable release tag is not an immutable artifact. Resolve the bytes and their digest, record the adapter and protocol revision, and retain the relation to the model record. Changing preprocessing, weights or a simulator revision may change the question being evaluated."
        ],
        [
          "A result is a separate record",
          "The public RunEvidence v0.1 draft describes offline or simulation records, including model reference, artifact digest, environment, protocol revision, seed, outcome, provenance and evidence digests. Its outcome enum lists completed, failed, timeout and aborted. Schema validity alone neither establishes that a run happened nor proves its authorization or scientific validity. It is not a scheduler, run submission format or accepted execution ABI."
        ],
        [
          "Preserve attempt boundaries",
          "Distinguish the proposed specification, an admitted attempt and its eventual evidence. An aborted or timed-out attempt must not be relabelled completed or silently resumed. Unknown observations must not become zero. A new attempt needs its own context and any applicable authorization."
        ]
      ],
      "related": [
        "/inference/",
        "/environments/",
        "/evidence/",
        "/safety/"
      ],
      "example": {
        "title": "Illustrative run specification",
        "note": "Conceptual planning checklist, not a valid RunEvidence payload, command or admitted run. All values are invented.",
        "items": [
          [
            "Artifact",
            "Exact revision and digest required"
          ],
          [
            "Task",
            "Synthetic observation sequence"
          ],
          [
            "Mode",
            "Offline"
          ],
          [
            "Seed",
            "42 (illustrative)"
          ],
          [
            "Limits",
            "Declared before evaluation"
          ],
          [
            "Outcome",
            "Not run"
          ]
        ]
      },
      "source": true
    },
    {
      "path": "/architecture/",
      "label": "Execution architecture",
      "title": "Execution architecture and trust boundaries",
      "desc": "A proposed architecture separates specification, qualification, execution and evidence custody without implying an available service.",
      "eyebrow": "ARCHITECTURE",
      "sections": [
        [
          "Declare and resolve",
          "The run specification refers to an exact model artifact and protocol. Model lineage and rights are evaluated separately from execution. Research defines hypotheses and measurement design; Knowledge maintains the model description and its provenance."
        ],
        [
          "Qualify before admission",
          "An execution environment needs an independently assessed capability profile. Compatibility, resource availability and authorization are separate decisions. A node may be suitable for an offline workload without being eligible for a particular run."
        ],
        [
          "Bound the attempt",
          "In the proposed architecture a qualified execution boundary would constrain the workload, observe outcomes and terminate on expiry, cancellation or error. The control path and evidence path have different responsibilities; an observation is not an instruction."
        ],
        [
          "Preserve and review evidence",
          "Associate evidence with the exact attempt and context; review completeness, provenance, scope and disclosure before interpretation. Independent currentness and restoration are separate requirements. No persistent node authority or public execution API is claimed."
        ]
      ],
      "related": [
        "/protocol/",
        "/nodes/",
        "/evidence/",
        "/safety/"
      ],
      "flow": [
        "Declare specification",
        "Qualify and authorize",
        "Bounded attempt",
        "Review evidence"
      ]
    },
    {
      "path": "/inference/",
      "label": "Model inference",
      "title": "Model inference for predictive action systems",
      "desc": "Execution requirements for interpreting model inputs, outputs, action proposals and inference measurements.",
      "eyebrow": "INFERENCE",
      "sections": [
        [
          "Define the inference interface",
          "A predictive action model may consume observations, state, task conditioning or candidate actions. Depending on the model, its output may be predicted states, action sequences or scores. Document the actual interface, tensor shapes, units, coordinate conventions and time horizon; do not assume one common model interface."
        ],
        [
          "Control preprocessing and state",
          "Input normalization, tokenization, image transforms, temporal sampling and recurrent or cached state affect reproducibility. Declare initialization and reset behavior, precision, backend and artifact version. Record the boundary between the model and any planner or policy."
        ],
        [
          "Measure the correct interval",
          "Distinguish model forward-pass latency from end-to-end inference, preprocessing and postprocessing. Warm-up, batch size, device placement and asynchronous execution affect the interval being measured. For GPU workloads define the synchronization or device-event timing boundary explicitly; host enqueue time is not necessarily completed GPU computation. Compare equivalent workloads and include failed attempts."
        ],
        [
          "Proposal is not actuation",
          "A model output is evidence or a proposed action until a separate execution and safety authority admits it. This reference does not provide a hosted inference endpoint, supported model list or qualified robot interface."
        ]
      ],
      "related": [
        "/protocol/",
        "/resources/",
        "/benchmarking/",
        "/safety/"
      ],
      "references": [
        [
          "NVIDIA CUDA C++ Best Practices Guide — Timing",
          "https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#timing",
          "Illustrates CPU/GPU timing and asynchronous completion; not a claim of CUDA support in WAM."
        ]
      ]
    },
    {
      "path": "/environments/",
      "label": "Execution environments",
      "title": "Execution environments and isolation",
      "desc": "Record the software and environment conditions that define offline evaluation and simulation.",
      "eyebrow": "ENVIRONMENTS",
      "sections": [
        [
          "Environment identity",
          "Record the operating system, architecture, runtime and dependency versions, relevant drivers, adapter revision, precision and input or environment revision. A container tag alone does not establish immutable dependencies or identical host behavior."
        ],
        [
          "Offline and simulation",
          "Offline evaluation consumes recorded or synthetic inputs without issuing physical commands. Simulation evaluates behavior within a specified virtual environment, including dynamics, observation generation and reset semantics. The documentary RunEvidence draft's mode enum contains only these two values; this is a documentary restriction, not operational admission."
        ],
        [
          "Isolation and lifecycle",
          "A proposed execution boundary needs explicit resource and process constraints, bounded input and output, cancellation and cleanup. Network access, mounted data and process descendants must be considered separately. A language-level timeout alone does not establish hard termination."
        ],
        [
          "Environment qualification",
          "A reproducible build demonstrates a limited property of its build environment. It does not qualify a GPU runtime, simulator, isolation mechanism or physical system. Record unsupported and untested environments rather than silently selecting a fallback."
        ]
      ],
      "related": [
        "/architecture/",
        "/resources/",
        "/benchmarking/",
        "/reproducibility/"
      ]
    },
    {
      "path": "/resources/",
      "label": "Hardware and compute",
      "title": "Hardware capability and resource accounting",
      "desc": "Distinguish observed capacity, workload requirements, resource reservations and execution readiness.",
      "eyebrow": "RESOURCES",
      "sections": [
        [
          "Capacity is not entitlement",
          "CPU parallelism, total RAM, process-constrained memory and currently available memory describe different quantities. A reported unknown constraint is not unlimited capacity. An observation can become stale; it does not reserve resources or authorize a workload."
        ],
        [
          "Accelerator qualification",
          "GPU model names and memory capacity do not establish supported precision, driver and framework compatibility or attainable throughput. Device-local memory differs from host RAM and unified memory; multiple device capacities cannot automatically be pooled for one model."
        ],
        [
          "Measurement scope",
          "Report wall time and CPU time separately. State whether peak memory includes a single process, descendants or the device; specify allocated versus reserved memory where relevant. Include initialization, warm-up, failed attempts and measurement limitations according to the protocol."
        ],
        [
          "Workload-specific admission",
          "A qualification profile should associate an exact workload, runtime, precision, input shape and resource ceilings with a selected environment. Observing host properties alone is not model qualification. No hardware minimum, available fleet, GPU benchmark or resource allocation is asserted here."
        ]
      ],
      "related": [
        "/nodes/",
        "/environments/",
        "/inference/",
        "/benchmarking/"
      ]
    },
    {
      "path": "/benchmarking/",
      "label": "Simulation and benchmarking",
      "title": "Simulation and benchmarking methodology",
      "desc": "Define comparable workloads, reset conditions, resource budgets and outcome accounting before evaluating predictive action systems.",
      "eyebrow": "EVALUATION",
      "sections": [
        [
          "Specify the simulator or task",
          "Record the simulator or environment revision, scene and physics configuration, observation and action interfaces, initial conditions, reset behavior and stopping criteria. Simulation results are conditional on those assumptions and are not physical-world validation."
        ],
        [
          "Match comparisons",
          "Predefine the task family, metrics, units, comparator and input selection. Control or disclose hardware, backend, precision, evaluation budget and warm-up. Paired seeds can reduce variation when meaningful; a seed alone does not guarantee determinism."
        ],
        [
          "Report outcomes and denominators",
          "Separate completed, failed, timed-out and aborted attempts. Define denominators and missing-data handling before aggregating scores. Latency distributions, success criteria and resource use require specified measurement scopes. Do not select only successful runs."
        ],
        [
          "Engineering versus scientific evidence",
          "Synthetic fixtures can test protocol mechanics, malformed input handling and measurement plumbing. They do not establish model accuracy, generalization, physical reliability or independent replication. Research owns experimental hypotheses and scientific conclusions; no qualified public benchmark is available here."
        ]
      ],
      "related": [
        "/protocol/",
        "/resources/",
        "/evidence/",
        "/reproducibility/"
      ]
    },
    {
      "path": "/nodes/",
      "label": "Node architecture",
      "title": "Research nodes and qualification boundaries",
      "desc": "A proposed node architecture separates identity, capability observation, workload qualification and scoped authorization.",
      "eyebrow": "NODES",
      "sections": [
        [
          "A node is not a network address",
          "A prospective node represents an accountable compute resource. Logical identity, current credential binding, operator appointment and host capability are distinct. A private network can transport messages but does not confer workload authority."
        ],
        [
          "Observation before qualification",
          "A bounded observation may report selected host capabilities, with unknown and unavailable values represented explicitly. It does not imply ownership, current availability, model compatibility or permission to schedule work. Evidence must be associated with the selected source and context."
        ],
        [
          "Independent control",
          "The proposed architecture separates an observation or execution host from the authority that approves a bounded session. Freshness, expiry, cancellation and teardown require their own qualification. Restart or restored state must not automatically reinstate authority."
        ],
        [
          "Current boundary",
          "Laboratory fixtures and disposable engineering environments are not enrolled research nodes. There is no public node registry, dispatch service or operational node count. Unavailable authorized information is not evidence that the fleet contains zero nodes."
        ]
      ],
      "related": [
        "/architecture/",
        "/resources/",
        "/safety/",
        "/evidence/"
      ]
    },
    {
      "path": "/evidence/",
      "label": "Run evidence",
      "title": "Run evidence and artifact provenance",
      "desc": "Understand what evidence can establish, how it relates to an artifact and why availability and disclosure matter.",
      "eyebrow": "EVIDENCE",
      "sections": [
        [
          "Current availability",
          "No public run evidence has been published. Internal engineering tests are not independent replication or public benchmark results. No public evidence catalogue is implied by this reference."
        ],
        [
          "Identify bytes and lineage",
          "Use exact artifact and evidence digests, the associated model reference, adapter and protocol revisions. A cryptographic digest can check whether bytes match an independently selected expected digest, subject to the hash algorithm's security assumptions. It does not by itself establish the author, license, truth, currentness or authorization. Missing originals must not be silently reconstructed."
        ],
        [
          "Record provenance and scope",
          "The documentary RunEvidence draft distinguishes author-reported, reproduction-attempt and independent-observation evidence types. These labels describe provenance claims that still require review. Evidence must retain its context, outcome and limitations; the source and applicable rights must be assessed separately."
        ],
        [
          "Disclosure is a separate gate",
          "A retained record, a verified signature or a passing fixture does not authorize public disclosure. Historical custody is not proof of present availability or authority. Preserve the difference between withheld, unavailable, invalid and not measured; never fabricate a result."
        ]
      ],
      "related": [
        "/protocol/",
        "/reproducibility/",
        "/safety/"
      ],
      "source": true
    },
    {
      "path": "/reproducibility/",
      "label": "Reproducibility",
      "title": "Reproducible execution and independent evaluation",
      "desc": "Reproduce the specified experiment rather than merely repeating a command; preserve provenance and uncertainty.",
      "eyebrow": "REPRODUCIBILITY",
      "sections": [
        [
          "Fix the evaluation context",
          "Record exact authorized input and artifact versions, preprocessing, configuration, seed, source revision, runtime and measurement procedure. Separate immutable identity from environment-dependent behavior. A rerun with substituted bytes is a different attempt."
        ],
        [
          "Repeatability and replication",
          "In this reference, repeatability concerns a specified procedure under comparable conditions; evaluating the same artifacts in another environment may expose platform or implementation sensitivity. Independent replication needs independently assessed procedure and evidence, not merely a second run by the same operator. Terminology varies across research communities; name the actual procedure and conditions rather than relying on a label."
        ],
        [
          "Account for variation and failures",
          "Declare tolerances and metric definitions before comparison. Report variation and limitations alongside resource measurements and all attempted outcomes. Distinguish missing measurements from measured zeros. Record relevant random generators and deterministic algorithm settings: identical seeds do not guarantee identical results across platforms or runtime releases. A deterministic fixture does not establish model determinism."
        ],
        [
          "Retain the evidence boundary",
          "The reference schema can document a run but cannot guarantee its truth or reconstruct missing artifacts. A verified digest or passing test is one piece of evidence. Scientific claims require suitable design, actual measurements and review; no such public result is presented here."
        ]
      ],
      "related": [
        "/protocol/",
        "/benchmarking/",
        "/evidence/",
        "/safety/"
      ],
      "source": true,
      "references": [
        [
          "PyTorch 2.12 documentation — Reproducibility",
          "https://docs.pytorch.org/docs/2.12/notes/randomness.html",
          "Framework example of platform, release, random state and determinism limitations; no PyTorch runtime qualification is implied."
        ]
      ]
    },
    {
      "path": "/safety/",
      "label": "Safety and authorization",
      "title": "Execution safety, authorization and qualification",
      "desc": "A predicted action is a proposal; separate identity, capability, current permission and physical safety.",
      "eyebrow": "AUTHORIZATION",
      "sections": [
        [
          "Separate the gates",
          "Artifact integrity, model compatibility, environment qualification, actor identity and current scoped authorization establish different properties. None substitutes for the others. Admission must bind the exact intended workload, target and applicable policy."
        ],
        [
          "Currentness and recovery",
          "An earlier successful check, a valid credential or restored record does not necessarily establish current permission. Expiry, revocation, conflict, unavailable authority and uncertain recovery must fail closed. Historical evidence is not a reusable grant."
        ],
        [
          "Bounded failure handling",
          "A proposed execution design must define stopping conditions, cancellation, process cleanup and evidence retention. A timeout or disconnect alone does not prove that computation stopped. Do not automatically retry under uncertain authority or transform model output into a command."
        ],
        [
          "Physical boundary",
          "Offline and simulated evaluation are not robot actuation. Physical operation requires its own independent controls, supervision and qualification. There is no public runtime, robot control service or authorized physical execution through this site."
        ]
      ],
      "related": [
        "/architecture/",
        "/nodes/",
        "/protocol/",
        "/environments/"
      ]
    }
  ],
  "nav": [
    [
      "/architecture/",
      "Architecture"
    ],
    [
      "/protocol/",
      "Run protocol"
    ],
    [
      "/evidence/",
      "Evidence"
    ],
    [
      "/reproducibility/",
      "Reproducibility"
    ],
    [
      "/safety/",
      "Safety"
    ]
  ]
};
