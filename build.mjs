import {site,esc} from './site.mjs';
const config = {
  "key": "run",
  "nav": [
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
  ],
  "home": {
    "title": "wam.run — Execution protocols and reproducibility",
    "desc": "A proposed reproducibility and execution evidence lab for predictive action systems, with explicit qualification boundaries.",
    "eyebrow": "WAM.RUN",
    "headline": "Execution and reproducibility",
    "lead": "Technical research into reproducible execution of predictive action models. The programme focuses on versioned run specifications, resource accounting and traceable observations.",
    "cta": [
      [
        "/protocol/",
        "Run protocol"
      ],
      [
        "/safety/",
        "Safety and authorization"
      ]
    ],
    "status": "Technical documentation · v0.1",
    "boundary": "This site is not executable. No public runtime or robot control service is available.",
    "diagram": [
      "Declare",
      "Qualify",
      "Observe"
    ],
    "section": "Technical reference",
    "cards": [
      [
        "/protocol/",
        "Run protocol",
        "How to describe an experiment and its execution context."
      ],
      [
        "/evidence/",
        "Run evidence",
        "Observations, failures and the current evidence catalogue."
      ],
      [
        "/reproducibility/",
        "Reproducibility",
        "Artifact versions, measurement conditions and repeatability."
      ]
    ]
  },
  "pages": [
    [
      "/protocol/",
      "Run protocol",
      "A run specification describes the intended experiment and the conditions required to interpret the resulting observations.",
      "EXECUTION",
      "Run protocol",
      "A run specification describes the intended experiment and the conditions required to interpret the resulting observations.",
      [
        [
          "Artifact identity",
          "Identify the model and the exact artifact used. A name, alias or latest-version pointer does not uniquely identify the bytes evaluated."
        ],
        [
          "Execution context",
          "Record the task, inputs, runtime, precision, hardware and resource limits. A comparison is meaningful only within compatible measurement conditions."
        ],
        [
          "Authorization",
          "A run specification is not execution permission. Operator, workload and environment authorization are distinct from artifact identity."
        ],
        [
          "Observations",
          "Record the outcome and measured resources alongside failures, timeouts and unavailable evidence. A successful build does not establish a scientific result."
        ]
      ],
      "/evidence/",
      "Run evidence"
    ],
    [
      "/evidence/",
      "Run evidence",
      "The catalogue will distinguish author-reported results, engineering tests and independently reproduced observations.",
      "EVIDENCE",
      "Run evidence",
      "The catalogue will distinguish author-reported results, engineering tests and independently reproduced observations.",
      [
        [
          "Availability",
          "No public run evidence has been published. Internal engineering tests are not independent replication or public benchmark results."
        ],
        [
          "Evidence",
          "A record needs a specified protocol, artifact identity, execution context, measured outcome and limitations."
        ]
      ],
      "/reproducibility/",
      "Reproducibility"
    ],
    [
      "/reproducibility/",
      "Reproducible execution",
      "Repeating a command is insufficient if the artifact, inputs, environment or interpretation have changed.",
      "MEASUREMENT",
      "Reproducible execution",
      "Repeating a command is insufficient if the artifact, inputs, environment or interpretation have changed.",
      [
        [
          "Inputs and versions",
          "Record exact authorized input and artifact versions, configuration and source revision. Do not silently substitute newer or reconstructed artifacts for missing originals."
        ],
        [
          "Resource measurement",
          "Distinguish wall time, CPU time, memory and the scope of measurement. A per-process measurement may not represent the total resources consumed by a procedure."
        ],
        [
          "Failure accounting",
          "Report failed and unavailable attempts with their context. Comparing only successful rows can misrepresent performance."
        ],
        [
          "Independent replication",
          "A replication claim needs an independently assessed procedure and evidence; a second run under the same operator is not by itself independent replication."
        ]
      ],
      "/safety/",
      "Execution safety"
    ],
    [
      "/safety/",
      "Execution safety",
      "A predicted action is a proposal. Operating a physical system requires a separate authority and safety boundary.",
      "AUTHORIZATION",
      "Execution safety",
      "A predicted action is a proposal. Operating a physical system requires a separate authority and safety boundary.",
      [
        [
          "Qualification",
          "Development begins with bounded fixtures, artifact inspection and offline or simulated evaluation. Laboratory success does not authorize physical operation."
        ],
        [
          "Identity and scope",
          "A network connection, a node identity and a current operator grant are different properties. Valid access must be checked against the exact authorized scope."
        ],
        [
          "Current availability",
          "There is no public robot control service or authorized physical execution. This site provides documentation only."
        ],
        [
          "Failure handling",
          "Missing authority, expired scope or uncertain evidence must not become an automatic retry or a physical action."
        ]
      ],
      "/protocol/",
      "Run protocol"
    ]
  ]
};
const {page,finish}=site({key:config.key,dir:import.meta.url,nav:config.nav});
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const h=config.home;
const diagram='<div class="diagram" aria-label="Conceptual three-step research framework"><p class="diagram-caption">Conceptual illustration</p><svg aria-hidden="true" viewBox="0 0 320 142" fill="none"><path d="M40 104 117 44 203 89 280 25" stroke="#7086a5" stroke-dasharray="4 5" stroke-width="2"/><path d="M40 104 117 44 203 89M117 44 203 25 280 25M117 44 203 124 280 80" stroke="var(--signal)" stroke-width="2" stroke-linecap="round" opacity=".8"/><circle cx="40" cy="104" r="14" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="117" cy="44" r="18" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="89" r="15" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="25" r="6" fill="var(--signal)"/><circle cx="203" cy="124" r="6" fill="var(--signal)"/><circle cx="280" cy="25" r="7" fill="var(--signal)"/><circle cx="280" cy="80" r="7" fill="var(--signal)"/></svg><ol>'+h.diagram.map((label,i)=>'<li>0'+(i+1)+'<strong>'+esc(label)+'</strong></li>').join('')+'</ol></div>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">'+esc(h.eyebrow)+'</p><h1>'+esc(h.headline)+'</h1><p class="lead">'+esc(h.lead)+'</p><div class="actions">'+h.cta.map(([href,label],i)=>a(href,label,i?'button secondary':'button')).join('')+'</div></div>'+diagram+'</div></section><div class="status"><div class="wrap"><strong>'+esc(h.status)+'</strong><p>'+esc(h.boundary)+'</p></div></div><section class="section wrap"><h2>'+esc(h.section)+'</h2><div class="grid">'+h.cards.map(([href,title,desc],i)=>'<a class="card" href="'+esc(href)+'"><span class="index">0'+(i+1)+'</span><h3>'+esc(title)+'</h3><p>'+esc(desc)+'</p><span class="more">View page →</span></a>').join('')+'</div></section>';
page('/',h.title,h.desc,home);
for(const [path,title,desc,eyebrow,heading,lead,sections,next,nextLabel] of config.pages){
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(eyebrow)+'</p><h1>'+esc(heading)+'</h1><p class="lead">'+esc(lead)+'</p></div></div><div class="wrap article-layout"><article class="article-body">'+sections.map(([t,p],i)=>'<section id="section-'+(i+1)+'"><h2>'+esc(t)+'</h2><p>'+esc(p)+'</p></section>').join('')+'</article><aside class="aside"><h2>On this page</h2><ul>'+sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+'</ul><h2>Continue exploring</h2><p>'+a(next,nextLabel)+'</p><p>'+a('/','Return to overview')+'</p><p>Edition v0.1</p></aside></div>';
 page(path,title,desc,body);
}
finish();
