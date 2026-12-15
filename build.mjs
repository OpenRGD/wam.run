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
    "title": "wam.run — execution and evidence",
    "desc": "A proposed reproducibility and execution evidence lab for predictive action systems, with explicit qualification boundaries.",
    "eyebrow": "03 / EXECUTE",
    "headline": "From predicted actions to reproducible evidence.",
    "lead": "A technical research initiative for versioned run protocols, bounded execution and traceable observations. Prediction is not permission.",
    "cta": [
      [
        "/protocol/",
        "Explore the protocol"
      ],
      [
        "/safety/",
        "Read the safety boundary"
      ]
    ],
    "status": "Execution design · v0.1",
    "boundary": "This candidate is not executable. No public runtime, API, enrolled fleet, hosted model or robot control is available.",
    "diagram": [
      "Declare",
      "Qualify",
      "Observe"
    ],
    "section": "The anatomy of evidence",
    "cards": [
      [
        "/protocol/",
        "Run protocol",
        "Separate the intended experiment from the identity, context and authorization needed to perform it."
      ],
      [
        "/evidence/",
        "Evidence registry",
        "Understand how recorded observations differ from claims and why missing evidence matters."
      ],
      [
        "/reproducibility/",
        "Reproducibility",
        "Compare exact artifacts, environments, resource bounds and reported failures."
      ]
    ]
  },
  "pages": [
    [
      "/protocol/",
      "Run protocol",
      "Proposed run context, artifact identity and reproducibility principles for bounded execution.",
      "Protocol / proposal",
      "A run is an evidence record.",
      "A proposed run describes what should be observed. It does not by itself authorize an execution.",
      [
        [
          "Identity",
          "Distinguish a logical model identity from the exact selected artifact and its provenance. A local file or alias is not independent proof of expected identity."
        ],
        [
          "Context",
          "Declare the task, environment, resource limits, runtime, precision and applicable evaluation protocol. Missing evidence remains unknown."
        ],
        [
          "Authorization",
          "Separate operator and workload permissions from artifact identity. No public RunSpec or API is exposed by this informational site."
        ],
        [
          "Result",
          "An observation must retain outcome, failure and resource information under its exact context. A successful build or receipt does not establish a scientific conclusion."
        ]
      ],
      "/evidence/",
      "Explore the evidence boundary"
    ],
    [
      "/evidence/",
      "Execution evidence registry",
      "Evidence classification and public admission status for wam.run.",
      "Evidence / public status",
      "Observe, record, distinguish.",
      "A public evidence record should make its scope, source, limitations and reproducibility clear.",
      [
        [
          "Current status",
          "No public run evidence has been admitted to this candidate. No recorded experiments yet. Internal engineering fixtures are not a public benchmark or independent replication."
        ],
        [
          "Evidence classification",
          "Author reports, controlled lab tests and independently reproduced observations have different meanings. Avoid implying they are equivalent."
        ],
        [
          "Failed observations",
          "Unavailable, unauthorized, invalid or incomplete evidence is not a successful run. Retain the appropriate status and avoid replacing it with an invented value."
        ]
      ],
      "/reproducibility/",
      "Review reproducibility principles"
    ],
    [
      "/reproducibility/",
      "Reproducibility principles",
      "Exact artifact, environment, resource and evidence principles for reproducible model execution.",
      "Reproducibility",
      "Repeat the context, not only the command.",
      "A reproducible procedure needs more than executable code: the selected artifacts, inputs, environment and output interpretation must be traceable.",
      [
        [
          "Version and source",
          "Record exact authorized identities for inputs, configuration and source. An unavailable original cannot silently be replaced with a newer version."
        ],
        [
          "Measurement",
          "Declare resource caps, timing scope, hardware and runtime. Retain all attempts and failures rather than comparing favourable successful rows alone."
        ],
        [
          "Independence",
          "A separate reviewer must assess the evidence and its limits before an independent replication claim can be made."
        ],
        [
          "Scope",
          "The public website is documentation only. No run submission, model loading or execution authority is granted here."
        ]
      ],
      "/safety/",
      "Read safety and qualification"
    ],
    [
      "/safety/",
      "Execution safety and qualification",
      "Non-actuating public boundaries and staged qualification for execution research.",
      "Safety / boundary",
      "Prediction is not permission.",
      "An action suggested by an artificial system is not an instruction to a physical robot without a separately qualified authority and safety boundary.",
      [
        [
          "Offline first",
          "Development begins with bounded fixtures, artifact inspection and offline or simulation scopes. A test pass is not approval for actual actuation."
        ],
        [
          "Identity and scope",
          "A logical node, credential, operator appointment and current authorization are distinct. A connected network is not an identity or grant."
        ],
        [
          "Current status",
          "Actual enrolled execution, P0 pilot launch and physical operation remain unauthorized. This site contains no credentials, endpoint for control or operational console."
        ],
        [
          "Fail closed",
          "Missing authority, expired scope or uncertain evidence must not become an automatic retry or fallback into a physical action."
        ]
      ],
      "/protocol/",
      "Review the run protocol"
    ]
  ]
};
const {page,finish}=site({key:config.key,dir:import.meta.url,nav:config.nav});
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const h=config.home;
const diagram='<div class="diagram" aria-label="Conceptual three-step research framework"><p class="diagram-caption">Conceptual flow · not an execution trace</p><svg aria-hidden="true" viewBox="0 0 320 142" fill="none"><path d="M40 104 117 44 203 89 280 25" stroke="#7086a5" stroke-dasharray="4 5" stroke-width="2"/><path d="M40 104 117 44 203 89M117 44 203 25 280 25M117 44 203 124 280 80" stroke="var(--signal)" stroke-width="2" stroke-linecap="round" opacity=".8"/><circle cx="40" cy="104" r="14" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="117" cy="44" r="18" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="89" r="15" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="25" r="6" fill="var(--signal)"/><circle cx="203" cy="124" r="6" fill="var(--signal)"/><circle cx="280" cy="25" r="7" fill="var(--signal)"/><circle cx="280" cy="80" r="7" fill="var(--signal)"/></svg><ol>'+h.diagram.map((label,i)=>'<li>0'+(i+1)+'<strong>'+esc(label)+'</strong></li>').join('')+'</ol></div>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">'+esc(h.eyebrow)+'</p><h1>'+esc(h.headline)+'</h1><p class="lead">'+esc(h.lead)+'</p><div class="actions">'+h.cta.map(([href,label],i)=>a(href,label,i?'button secondary':'button')).join('')+'</div></div>'+diagram+'</div></section><div class="status"><div class="wrap"><strong>'+esc(h.status)+'</strong><p>'+esc(h.boundary)+'</p></div></div><section class="section wrap"><p class="eyebrow">Explore / 01</p><h2>'+esc(h.section)+'</h2><div class="grid">'+h.cards.map(([href,title,desc],i)=>'<a class="card" href="'+esc(href)+'"><span class="index">0'+(i+1)+'</span><h3>'+esc(title)+'</h3><p>'+esc(desc)+'</p><span class="more">Read more →</span></a>').join('')+'</div></section>';
page('/',h.title,h.desc,home);
for(const [path,title,desc,eyebrow,heading,lead,sections,next,nextLabel] of config.pages){
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(eyebrow)+'</p><h1>'+esc(heading)+'</h1><p class="lead">'+esc(lead)+'</p></div></div><div class="wrap article-layout"><article class="article-body">'+sections.map(([t,p],i)=>'<section id="section-'+(i+1)+'"><h2>'+esc(t)+'</h2><p>'+esc(p)+'</p></section>').join('')+'</article><aside class="aside"><h2>On this page</h2><ul>'+sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+'</ul><h2>Continue exploring</h2><p>'+a(next,nextLabel)+'</p><p>'+a('/','Return to overview')+'</p><p>Version v0.1 · candidate information only.</p></aside></div>';
 page(path,title,desc,body);
}
finish();
