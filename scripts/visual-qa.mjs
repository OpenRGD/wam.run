// Disposable browser smoke test on exact checked-out public static preview.
// No provider connection, credentials, dependency installation or workload.
// Chromium is supplied by the existing hosted CI runner.
import {spawn,spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {readFileSync,mkdtempSync,existsSync} from 'node:fs';
import {rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import assert from 'node:assert/strict';
const policy=JSON.parse(readFileSync('site-policy.json','utf8'));
const vercel=JSON.parse(readFileSync('vercel.json','utf8'));
const preview=spawnSync(process.execPath,['build.mjs'],{env:{...process.env,VERCEL_ENV:'preview',VERCEL_GIT_COMMIT_REF:'visual-qa'},stdio:'inherit'});
assert.equal(preview.status,0,'preview build');
const publicFiles=new Map(policy.owned_routes.map(p=>[p,{path:'dist'+p+'index.html',type:'text/html; charset=utf-8'}]));
for(const [p,t] of [['styles.css','text/css; charset=utf-8'],['favicon.svg','image/svg+xml'],['robots.txt','text/plain; charset=utf-8']])publicFiles.set('/'+p,{path:'dist/'+p,type:t});
const headers=Object.fromEntries(vercel.headers.flatMap(x=>x.headers).map(h=>[h.key,h.value]));
const server=createServer((req,res)=>{
 const file=publicFiles.get(req.url);
 if(!file||!['GET','HEAD'].includes(req.method)){res.writeHead(404,headers).end();return}
 res.writeHead(200,{...headers,'Content-Type':file.type,'Cache-Control':'no-store'});
 res.end(req.method==='HEAD'?undefined:readFileSync(file.path));
});
await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});
const origin='http://127.0.0.1:'+server.address().port;
const temp=mkdtempSync(join(tmpdir(),'wam-visual-'));
let chrome,ws,acceptance;
const pending=new Map();let seq=0,launchError=null;
const check=(condition,message)=>assert.ok(condition,message);
async function retry(fn,label,ms=12000){
 const stop=Date.now()+ms;let last;
 while(Date.now()<stop){try{const x=await fn();if(x)return x}catch(e){last=e}await delay(60)}
 throw Error(label+(last?': '+last.message:''));
}
function command(method,params={}){
 return new Promise((ok,fail)=>{
  const id=++seq,timer=setTimeout(()=>{pending.delete(id);fail(Error('CDP timeout '+method))},10000);
  pending.set(id,{ok,fail,timer});
  ws.send(JSON.stringify({id,method,params}));
 });
}
async function evaluate(expression){
 const x=await command('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
 if(x.exceptionDetails)throw Error('Page evaluation failed: '+JSON.stringify(x.exceptionDetails));
 return x.result.value;
}
async function visit(path){
 const u=origin+path;
 const nav=await command('Page.navigate',{url:u});check(!nav.errorText,'navigation '+path);
 await retry(async()=>await evaluate('location.href==='+JSON.stringify(u)+'&&document.readyState==="complete"&&!!document.querySelector("main")&&getComputedStyle(document.body).backgroundColor!=="rgba(0, 0, 0, 0)"'),'document '+path);
 await evaluate('document.fonts.ready.then(()=>true)');
}
function audit(){
 const errors=[];
 const width=innerWidth;
 const expect=(x,s)=>{if(!x)errors.push(s)};
 expect(document.documentElement.scrollWidth<=width+1,'horizontal document overflow');
 expect(document.querySelectorAll('h1').length===1,'one h1');
 expect(document.documentElement.lang==='en','lang');
 expect(document.querySelector('main')?.getAttribute('tabindex')==='-1','skip target');
 expect(document.querySelector('meta[name=robots]')?.content==='noindex,follow','preview robots');
 expect(document.querySelector('link[rel=canonical]')?.href==='https://wam.run'+location.pathname,'canonical');
 const a=[...document.querySelectorAll('a[href]')];
 expect(a.every(x=>x.innerText.trim()||x.getAttribute('aria-label')),'link names');
 for(const e of document.querySelectorAll('.nav a,.ecosystem-bar nav a,.footer nav a,.button')){
  const r=e.getBoundingClientRect();
  expect(r.height>=24&&r.width>=24,'navigation target '+e.innerText);
 }
 const col=s=>{const a=s.match(/[\d.]+/g)?.map(Number);return a&&a.length>=3?[...a.slice(0,3),a[3]??1]:null};
 const blend=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1);
 const lum=c=>c.slice(0,3).map(v=>{v/=255;return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4}).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
 let min=Infinity,checked=0;
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(walker.nextNode()){
  const n=walker.currentNode,e=n.parentElement;
  if(!n.textContent.trim()||!e||e.closest('.skip,svg,script,style,[hidden]'))continue;
  const st=getComputedStyle(e);
  if(st.visibility==='hidden'||st.display==='none')continue;
  const rg=document.createRange();rg.selectNodeContents(n);
  const rects=[...rg.getClientRects()].filter(r=>r.width>0&&r.height>0);
  if(!rects.length)continue;
  const label=n.textContent.trim().slice(0,55);
  expect(rects.every(r=>r.left>=-1&&r.right<=width+1),'clipped text '+label);
  const chain=[];for(let p=e;p;p=p.parentElement)chain.unshift(p);
  let bg=[255,255,255,1],supported=true;
  for(const p of chain){const v=getComputedStyle(p),c=col(v.backgroundColor);if(!c||v.backgroundImage!=='none'||Number(v.opacity)!==1){supported=false;break}bg=blend(c,bg)}
  const fg=col(st.color);
  if(!supported||!fg){errors.push('unassessed text contrast '+label);continue}
  const a=lum(blend(fg,bg)),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const large=parseFloat(st.fontSize)>=24||(parseFloat(st.fontSize)>=18.66&&parseInt(st.fontWeight,10)>=700);
  checked++;min=Math.min(min,ratio);
  expect(ratio+0.001>=(large?3:4.5),'contrast '+ratio.toFixed(2)+' '+label);
 }
 expect(checked>20,'contrast sample coverage');
 if(location.pathname!=='/'){
  const outline=document.querySelector('.page-outline'),article=document.querySelector('.article-body');
  expect(!!outline&&!!article&&!!(outline.compareDocumentPosition(article)&Node.DOCUMENT_POSITION_FOLLOWING),'outline reading order');
  if(width<=850&&outline&&article)expect(outline.getBoundingClientRect().bottom<=article.getBoundingClientRect().top+1,'mobile outline before article');
 }
 return {errors,width,scrollWidth:document.documentElement.scrollWidth,textSamples:checked,minContrast:Number(min.toFixed(2)),links:a.length};
}
async function key(k,code,num){
 await command('Input.dispatchKeyEvent',{type:'keyDown',key:k,code,windowsVirtualKeyCode:num,nativeVirtualKeyCode:num});
 await command('Input.dispatchKeyEvent',{type:'keyUp',key:k,code,windowsVirtualKeyCode:num,nativeVirtualKeyCode:num});
}
async function keyboard(path,width){
 await command('Page.navigate',{url:'about:blank'});
 await visit(path);await command('Page.bringToFront');
 await key('Tab','Tab',9);
 const focused=await evaluate('(()=>{const e=document.activeElement,r=e.getBoundingClientRect();return e.classList.contains("skip")&&r.top>=0&&r.bottom<=innerHeight&&parseFloat(getComputedStyle(e).outlineWidth)>=2})()');
 check(focused,'visible first keyboard focus '+path+' '+width);
 await key('Enter','Enter',13);
 await retry(()=>evaluate('document.activeElement?.id==="content"&&location.hash==="#content"'),'skip destination '+path+' '+width);
 await key('Tab','Tab',9);
 check(await evaluate('!!document.querySelector("main").contains(document.activeElement)'),'next keyboard focus remains in main '+path);
 console.log('WAM_QA_KEYBOARD '+path+' '+width+' PASS');
}
async function capture(name){
 const shot=await command('Page.captureScreenshot',{format:'jpeg',quality:42,captureBeyondViewport:false,fromSurface:true});
 check(shot.data.length<=180000,'bounded screenshot');
 const chunks=shot.data.match(/.{1,5000}/g);
 chunks.forEach((v,i)=>console.log('WAM_QA_JPEG '+name+' '+(i+1)+'/'+chunks.length+' '+v));
}
try{
 for(const path of policy.owned_routes){
  const res=await fetch(origin+path);check(res.status===200,'local HTTP '+path);
  check(res.headers.get('x-robots-tag')==='noindex, follow','simulated noncanonical header '+path);
  check(res.headers.get('content-security-policy')?.includes("script-src 'none'"),'simulated CSP '+path);
  await res.text();
 }
 check((await fetch(origin+'/sitemap.xml')).status===404,'preview sitemap absent');
 check((await fetch(origin+'/nonexistent/')).status===404,'unknown local route');
 console.log('WAM_QA_HTTP '+policy.owned_routes.length+' pages PASS (local header simulation, not Vercel edge)');
 const binary=['google-chrome','google-chrome-stable','chromium','chromium-browser'].find(n=>spawnSync(n,['--version'],{stdio:'ignore'}).status===0);
 check(binary,'preinstalled Chromium required');
 console.log('WAM_QA_BROWSER '+spawnSync(binary,['--version'],{encoding:'utf8'}).stdout.trim());
 chrome=spawn(binary,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-background-networking','--disable-sync','--no-first-run','--no-default-browser-check','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+temp,'about:blank'],{stdio:['ignore','ignore','pipe'],detached:process.platform==='linux'});
 chrome.stderr.resume();chrome.on('error',e=>{launchError=e});
 const port=await retry(()=>{if(launchError)throw launchError;const f=join(temp,'DevToolsActivePort');return existsSync(f)&&readFileSync(f,'utf8').split('\n')[0]},'DevTools port');
 const page=await retry(async()=>{const x=await fetch('http://127.0.0.1:'+port+'/json/list').then(r=>r.json());return x.find(v=>v.type==='page')},'DevTools page');
 ws=new WebSocket(page.webSocketDebuggerUrl);
 await new Promise((ok,fail)=>{const t=setTimeout(()=>fail(Error('WebSocket open timeout')),5000);ws.addEventListener('open',()=>{clearTimeout(t);ok()},{once:true});ws.addEventListener('error',()=>{clearTimeout(t);fail(Error('WebSocket open error'))},{once:true})});
 ws.addEventListener('message',e=>{const x=JSON.parse(e.data);if(!x.id||!pending.has(x.id))return;const p=pending.get(x.id);pending.delete(x.id);clearTimeout(p.timer);x.error?p.fail(Error(JSON.stringify(x.error))):p.ok(x.result)});
 await command('Page.enable');await command('Runtime.enable');
 const failures=[];let total=0,samples=0,min=Infinity;
 for(const [width,height] of [[1280,800],[768,900],[390,844],[320,720]]){
  await command('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  for(const path of policy.owned_routes){
   await visit(path);
   const v=await evaluate('('+audit.toString()+')()');
   if(v.errors.length)failures.push({path,...v});
   total++;samples+=v.textSamples;min=Math.min(min,v.minContrast);
   console.log('WAM_QA_LAYOUT '+path+' '+width+' '+(v.errors.length?'FAIL '+JSON.stringify(v.errors):'PASS')+' contrast='+v.minContrast+' samples='+v.textSamples);
   if(path==='/'&&(width===1280||width===390))await capture('home-'+width);
   if(path==='/protocol/'&&width===390)await capture('protocol-'+width);
  }
  if(width===1280||width===320)for(const path of ['/','/protocol/'])await keyboard(path,width);
 }
 check(!failures.length,JSON.stringify(failures));
 acceptance='WAM_QA_ACCEPTANCE '+total+' layout cases; '+samples+' rendered text samples; min contrast '+min+'; 4 keyboard cases; PASS';
}finally{
 // Graceful browser shutdown first: Chrome child processes can otherwise
 // recreate profile files while cleanup is in progress.
 for(const p of pending.values()){clearTimeout(p.timer);p.fail(Error('QA teardown'))}
 pending.clear();
 const running=()=>chrome?.pid&&chrome.exitCode===null&&chrome.signalCode===null;
 const waitExit=async(ms)=>{
  const deadline=Date.now()+ms;
  while(running()&&Date.now()<deadline)await delay(50);
  return !running();
 };
 const signalOwnedGroup=signal=>{
  if(!chrome?.pid)return;
  try{
   if(process.platform==='linux')process.kill(-chrome.pid,signal);
   else if(running())chrome.kill(signal);
  }catch(e){if(e.code!=='ESRCH')throw e}
 };
 try{
  if(running()&&ws?.readyState===WebSocket.OPEN){
   // No response is required: Browser.close may close the transport.
   ws.send(JSON.stringify({id:++seq,method:'Browser.close'}));
   await waitExit(5000);
  }
  if(ws&&ws.readyState!==WebSocket.CLOSED)ws.close();
  if(running()){signalOwnedGroup('SIGTERM');await waitExit(2000)}
  // Signal only the isolated process group created by this test, including
  // any remaining helpers, never another browser or an arbitrary PID.
  if(process.platform==='linux'||running())signalOwnedGroup('SIGKILL');
  check(await waitExit(3000),'browser process did not exit');
 }finally{
  server.closeAllConnections();await new Promise(ok=>server.close(ok));
  // Asynchronous bounded retries let the browser finish releasing its profile.
  await rm(temp,{recursive:true,force:true,maxRetries:10,retryDelay:150});
  check(!existsSync(temp),'temporary browser profile remains');
 }
}
check(!!acceptance,'browser acceptance not completed');
console.log('WAM_QA_TEARDOWN PASS');
console.log(acceptance);
