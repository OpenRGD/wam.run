import {site,esc} from './site.mjs';
import {config} from './technical-reference.mjs';
const {page,finish}=site({key:'run',dir:import.meta.url,nav:config.nav});
const byPath=new Map(config.pages.map(p=>[p.path,p]));
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const schema='https://github.com/OpenRGD/wam.run/blob/b179dd6787ce0ac86aa7f7a623e8a9ff1007a3de/contracts/run-evidence.schema.json';
const flow=(steps)=>'<ol class="technical-flow">'+steps.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ol>';
const diagram='<div class="diagram" aria-label="Proposed execution sequence"><p class="diagram-caption">Proposed architecture · not a live system</p>'+flow(['Declare the run','Qualify and authorize','Bound the attempt','Review evidence'])+'</div>';
const status='<div class="status"><div class="wrap"><strong>Technical reference · v0.1</strong><p>This site is not executable. No public inference runtime, qualified operational node service, benchmark or robot control service is available.</p></div></div>';
const card=p=>'<a class="card" href="'+esc(p.path)+'"><span class="index">'+esc(p.eyebrow)+'</span><h3>'+esc(p.label)+'</h3><p>'+esc(p.desc)+'</p><span class="more">Technical reference →</span></a>';
const cluster=(title,paths)=>'<section class="section wrap"><h2>'+esc(title)+'</h2><div class="grid">'+paths.map(p=>card(byPath.get(p))).join('')+'</div></section>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">WAM.RUN · TECHNICAL REFERENCE V0.1</p><h1>Execution, evaluation and reproducibility</h1><p class="lead">Engineering reference for World Action Models: specify the workload, qualify the environment, bound execution and preserve interpretable evidence. Built for engineers, developers and research laboratories.</p><p class="hero-note">Documentation only · No public execution service.</p><div class="actions">'+a('/protocol/','Run specifications','button')+a('/architecture/','Execution architecture','button secondary')+'</div></div>'+diagram+'</div></section>'+status+
cluster('Execution design',['/architecture/','/protocol/','/inference/','/environments/','/resources/','/nodes/'])+
cluster('Evaluation and evidence',['/benchmarking/','/reproducibility/','/evidence/','/safety/'])+
'<section class="section wrap"><h2>Interpret the maturity of a claim</h2><div class="grid">'+[
['Proposed architecture','A design or candidate specification; not an implemented service.'],
['Laboratory fixture','A bounded constructed test; its result applies to the tested conditions.'],
['Actual observation','A measurement in a specified environment; not automatically a scientific result or an authorization.'],
['Operational capability','Requires separately qualified sources, environment, current authorization and applicable safety review. Not available through this site.']
].map(([t,p])=>'<div class="card"><h3>'+esc(t)+'</h3><p>'+esc(p)+'</p></div>').join('')+'</div></section>'+
'<section class="section wrap"><h2>Research, knowledge and execution</h2><p>For original scientific hypotheses and evaluation design, visit '+a('https://worldactionmodel.org/','Research')+'. For model records, lineage and taxonomy, visit '+a('https://worldactionmodels.org/','Knowledge')+'. This reference focuses on execution and evidence.</p></section>';
page('/','wam.run — World Action Model execution, evaluation and reproducibility','Technical reference for World Action Model inference, run specifications, compute environments, evaluation, reproducibility and safety.',home);
for(const p of config.pages){
 const example=p.example?'<section id="example"><h2>'+esc(p.example.title)+'</h2><p>'+esc(p.example.note)+'</p><dl class="spec-example">'+p.example.items.map(([k,v])=>'<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl></section>':'';
 const sequence=p.flow?'<section id="sequence"><h2>Conceptual sequence</h2><p>Proposed design only. A failed gate stops the attempt; evidence review is not an execution grant.</p>'+flow(p.flow)+'</section>':'';
 const source=p.source?'<section id="source"><h2>Public documentary source</h2><p>'+a(schema,'RunEvidence v0.1 draft (exact source revision)')+'. The schema documents offline and simulation records only; it is not operational authority.</p></section>':'';
 const references=p.references?.length?'<section id="references"><h2>Further technical reading</h2><ul class="reference-list">'+p.references.map(([label,href,note])=>'<li>'+a(href,label)+'<p>'+esc(note)+'</p></li>').join('')+'</ul></section>':'';
 const outline='<nav class="aside page-outline" aria-label="On this page"><h2>On this page</h2><ul>'+p.sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+(p.flow?'<li>'+a('#sequence','Conceptual sequence')+'</li>':'')+(p.example?'<li>'+a('#example','Illustrative specification')+'</li>':'')+(p.source?'<li>'+a('#source','Public documentary source')+'</li>':'')+(references?'<li>'+a('#references','Further technical reading')+'</li>':'')+'</ul></nav>';
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(p.eyebrow)+' · v0.1</p><h1>'+esc(p.title)+'</h1><p class="lead">'+esc(p.desc)+'</p></div></div><div class="wrap article-layout">'+outline+'<article class="article-body">'+p.sections.map(([t,v],i)=>'<section id="section-'+(i+1)+'"><h2>'+esc(t)+'</h2><p>'+esc(v)+'</p></section>').join('')+sequence+example+source+references+'</article><aside class="aside related-topics"><h2>Related technical reference</h2><ul>'+p.related.map(path=>'<li>'+a(path,byPath.get(path).label)+'</li>').join('')+'</ul><p>'+a('/','Return to overview')+'</p><p>Edition v0.1 · documentation only</p></aside></div>';
 page(p.path,p.title,p.desc,body);
}
finish();
