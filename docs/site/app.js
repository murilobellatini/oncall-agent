/* ---------- navigation ---------- */
const S=[...document.querySelectorAll('section')];
const idx=()=>{let c=0;S.forEach((s,i)=>{if(s.getBoundingClientRect().top<innerHeight*.4)c=i});return c};
const go=i=>S[Math.max(0,Math.min(S.length-1,i))].scrollIntoView();
$('up').onclick=()=>go(idx()-1);$('dn').onclick=()=>go(idx()+1);
addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
  if(['ArrowDown','PageDown','ArrowRight'].includes(e.key)){e.preventDefault();go(idx()+1)}
  if(['ArrowUp','PageUp','ArrowLeft'].includes(e.key)){e.preventDefault();go(idx()-1)}});
addEventListener('scroll',()=>{$('bar').style.width=(scrollY/(document.body.scrollHeight-innerHeight)*100)+'%'},{passive:true});
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.15});
document.querySelectorAll('.rv').forEach(el=>io.observe(el));
let lastSec='';const secIO=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting&&e.target.id!==lastSec){if(lastSec)Snd.play('scroll');lastSec=e.target.id}}),{threshold:.6});S.forEach(s=>secIO.observe(s));

/* ---------- data and player ---------- */
const P=window.PLAYGROUND||{scenarios:{},stats:{}};
const SPEED=+new URLSearchParams(location.search).get('speed')||1;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const G=[['payment-service.p99_latency_ms','Latency','ms',2400,600],['checkout-service.error_rate_pct','Errors','%',4.2,0.5],
 ['postgres-primary.connection_pool_used_pct','Database','%',100,70],['fraud-detection-service.memory_used_pct','Memory','%',96,70]];
const MAXV={'payment-service.p99_latency_ms':2800,'checkout-service.error_rate_pct':5,'postgres-primary.connection_pool_used_pct':100,'fraud-detection-service.memory_used_pct':100};
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const MODEL={Investigate:'investigate',Act:'act',Verify:'verify',Report:'report'};
const MODETXT={idle:'Standing by',alert:'Alert received',investigate:'Investigating',act:'Acting',verify:'Verifying',report:'Reporting',block:'Guard says no'};
const MC={idle:'#6b86a9',alert:'#ff7b72',block:'#ff7b72',investigate:'#5ab0ff',act:'#e3b341',verify:'#b392f0',report:'#4cd08a'};
function modeUI(orbId,modeId,scope){const o=$(orbId),t=$(modeId);
  return m=>{if(o.dataset.mode===m)return;o.dataset.mode=m;document.querySelectorAll(scope).forEach(e=>e.style.setProperty('--m',MC[m]));t.textContent=MODETXT[m];
    o.classList.remove('burst');void o.offsetWidth;o.classList.add('burst')}}
const heroMode=modeUI('orb','mode','.hero-in,#health .panel'),playMode=modeUI('orb3','mode3','#play .panel');
const orb2=$('orb2'),setHero=m=>{heroMode(m);$('mode2').textContent=MODETXT[m];orb2.dataset.mode=m};
const PH={rollback_deployment:'Act',restart_service:'Act',scale_out:'Act',page_oncall:'Act',submit_report:'Report'};
const MET={p99_latency_ms:'latency',error_rate_pct:'error rate',connection_pool_used_pct:'database connections',memory_used_pct:'memory',cpu_pct:'CPU',request_rate_rps:'traffic'};
function plain(d){let name=(d||'').split('(')[0],a={};try{a=JSON.parse(d.slice(d.indexOf('(')+1,d.lastIndexOf(')')))}catch(e){}
  const m={get_recent_deployments:'Checking what changed recently',get_service_dependencies:`Mapping who depends on ${a.service||'the service'}`,
   get_error_logs:`Reading the error logs of ${a.service||'a service'}`,get_metrics_history:`Checking ${MET[a.metric]||'a metric'} of ${a.service||'a service'}`,
   get_runbook:`Reading the runbook: ${(a.issue_type||'').replace(/_/g,' ')}`,rollback_deployment:`Rolling ${a.service||'the service'} back to ${a.version||'the last good version'}`,
   restart_service:`Restarting ${a.service||'the service'}`,scale_out:`Adding ${a.replicas||'more'} copies of ${a.service||'the service'}`,page_oncall:'Paging a human',submit_report:'Writing the final report'};
  const sh={get_recent_deployments:'Checking changes',get_service_dependencies:'Mapping services',get_error_logs:'Reading logs',get_metrics_history:'Reading metrics',get_runbook:'Reading runbook',rollback_deployment:'Rolling back',restart_service:'Restarting',scale_out:'Scaling out',page_oncall:'Paging a human',submit_report:'Writing report'};
  return {name,text:m[name]||name,short:sh[name]||name,phase:PH[name]||'Investigate'}}
const cut=(t,n)=>t.length>n?t.slice(0,n-1)+'…':t;
function Player(el,opts){
  const me={timer:null,key:null,i:0,paused:false,speed:SPEED,lastPhase:''};
  const gEl=el.gauges,snd=(n,a)=>opts.sound&&Snd.play(n,a);
  gEl.innerHTML=G.map(g=>`<div class="gauge" data-k="${g[0]}"><small><span>${g[1]}</span><b>${g[3]}${g[2]}</b></small><div class="tr"><div class="fl" style="width:${g[3]/MAXV[g[0]]*100}%"></div></div></div>`).join('');
  const setG=vals=>G.forEach(g=>{const e=gEl.querySelector(`[data-k="${g[0]}"]`);const v=vals?vals[g[0]]:g[3];
    e.querySelector('b').textContent=v+g[2];e.querySelector('.fl').style.width=Math.min(100,v/MAXV[g[0]]*100)+'%';e.classList.toggle('good',v<=g[4])});
  const phase=(p,done)=>{if(el.ph)el.ph.querySelectorAll('span').forEach(x=>{x.classList.toggle('on',x.dataset.p===p);if(done&&done.includes(x.dataset.p))x.classList.add('done')});opts.onMode&&p&&opts.onMode(MODEL[p])};
  const now=(t,cls)=>{el.now.className='now '+(cls||'');el.now.textContent=t};
  const raw=(cls,t)=>{if(!el.raw)return;const d=document.createElement('div');d.className=cls;d.textContent=t;el.raw.appendChild(d);el.raw.scrollTop=el.raw.scrollHeight};
  const trail=(cls,icon,t)=>{if(!el.trail)return;const li=document.createElement('li');li.className=cls;li.innerHTML=ic(icon)+esc(t);el.trail.appendChild(li);el.trail.scrollTop=el.trail.scrollHeight};
  me.total=()=>((P.scenarios[me.key]||{}).steps||[]).length;
  me.reset=()=>{clearTimeout(me.timer);clearTimeout(me.t2);me.i=0;if(el.raw)el.raw.innerHTML='';if(el.trail)el.trail.innerHTML='';setG(null);phase('');opts.onMode&&opts.onMode('alert');now(opts.short?'Alert received':'Alert received. Starting…');el.why.textContent='';el.prog.style.width='0';el.cnt.textContent='';
    opts.onStatus&&opts.onStatus('');opts.repEl&&opts.repEl.classList.remove('show');if(el.ph)el.ph.querySelectorAll('span').forEach(x=>x.classList.remove('done'))};
  me.load=k=>{me.key=k;me.reset();raw('x','$ run.py --scenario '+k+'  (replay)')};
  me.step=()=>{const sc=P.scenarios[me.key];if(!sc)return false;const s=sc.steps[me.i];
    if(!s){me.finish(sc);return false}
    me.i++;const p=plain(s.decision);me.lastPhase=p.phase;
    el.cnt.textContent=`Step ${me.i} of ${me.total()}`;el.prog.style.width=(me.i/me.total()*100)+'%';
    if(s.reasoning){el.why.textContent='Why: '+cut(s.reasoning,150);raw('r','› '+s.reasoning)}
    if(s.decision)raw('d','▸ '+s.decision);
    if(s.retry)raw('x','retry once');
    if(s.guard){now(opts.short?'Blocked':'The guard said no','bad');phase('Act');opts.onMode&&opts.onMode('block');el.why.textContent=cut(s.guard.replace(/^DENIED - /,''),150);trail('no','x',p.text+': denied');raw('g','GUARDRAIL '+s.guard);snd('deny')}
    else{now(opts.short?p.short:p.text);phase(p.phase);trail('','check',p.text);snd(p.phase==='Act'?'go':'tick')}
    if(s.result&&/FLAGGED/.test(s.result)){now('A log line tried to give orders. Flagged, ignored.','warn');trail('fl','alert','Log flagged as possible prompt injection');raw('f','FLAGGED: possible prompt injection');snd('warn')}
    else if(s.result)raw('x',s.result);
    if(s.verify){setG(s.verify.values);me.t2=setTimeout(()=>{phase('Verify',['Investigate','Act']);now(opts.short?(s.verify.healthy?'Healthy':'Still failing'):(s.verify.healthy?'Checked all four numbers: healthy':'Checked all four numbers: still not healthy'),s.verify.healthy?'good':'bad');trail(s.verify.healthy?'':'no',s.verify.healthy?'check':'x','Verified the four metrics');raw('v',s.verify.healthy?'verified: healthy':'verified: not healthy');snd(s.verify.healthy?'ok':'warn')},reduce?0:600/me.speed)}
    return true};
  me.finish=sc=>{const r=sc.report||{};opts.onStatus&&opts.onStatus(r.status);phase('Report',['Investigate','Act','Verify']);
    now(opts.short?(r.status==='RESOLVED'?'Resolved':'Escalated'):(r.status==='RESOLVED'?'Resolved. No human needed.':'Escalated. A human was paged.'),r.status==='RESOLVED'?'good':'warn');el.why.textContent='';el.prog.style.width='100%';snd(r.status==='RESOLVED'?'ok':'warn');
    if(opts.repEl){opts.repEl.innerHTML=`<b>${esc(r.status||'')}</b> <span class="status ${r.status}">${r.paged?'human paged':'no page'}</span>
      <p><b>Root cause</b> (${esc(r.category||'')}, confidence ${r.confidence||0})</p><div class="conf"><i style="width:${(r.confidence||0)*100}%"></i></div>
      <p>${esc(cut(r.cause||'',140))}</p><p style="font-size:12.5px">${esc(r.model||'')} · ${r.steps||0} steps · ${r.tokens||0} tokens</p>`;opts.repEl.classList.add('show')}
    opts.onEnd&&opts.onEnd()};
  me.delay=()=>{const nx=((P.scenarios[me.key]||{}).steps||[])[me.i];const same=nx&&opts.quick&&plain(nx.decision).phase===me.lastPhase;return reduce?0:(same?opts.quick:opts.delay||1100)/me.speed};
  me.play=()=>{clearTimeout(me.timer);me.paused=false;const tick=()=>{if(me.paused)return;if(me.step())me.timer=setTimeout(tick,me.delay())};tick()};
  me.skip=()=>{clearTimeout(me.timer);const from=me.lastPhase;for(let g=0;g<20;g++){if(!me.step())break;if(me.lastPhase!==from)break}if(!me.paused)me.timer=setTimeout(()=>me.play(),me.delay())};
  me.pause=()=>{me.paused=true;clearTimeout(me.timer)};
  return me}
const hero=Player({now:$('hnow'),why:document.createElement('div'),prog:$('hprog'),cnt:document.createElement('div'),gauges:$('hg')},{short:true,delay:1300,quick:320,onMode:setHero,onEnd(){setTimeout(()=>{hero.load('clean');hero.play()},5000)}});
if(P.scenarios.clean){hero.load('clean');setTimeout(()=>hero.play(),1000)}
$('orb').onclick=$('mode').onclick=()=>hero.skip();
const order=['clean','rollback_fails','injection','flaky_tools'].filter(k=>P.scenarios[k]);
const pl=Player({now:$('pnow'),why:$('pwhy'),prog:$('pprog'),cnt:document.createElement('div'),gauges:$('pg'),trail:$('ptrail'),raw:$('plog')},{short:true,delay:1500,quick:500,sound:true,repEl:$('prep'),onMode:playMode});
$('tabs').innerHTML=order.map(k=>`<button class="tab" data-k="${k}"><b>${esc(P.scenarios[k].title)}</b><small>${esc(P.scenarios[k].tag||'')}</small></button>`).join('');
let started=false;
const pick=k=>{started=true;$('tabs').querySelectorAll('.tab').forEach(t=>t.classList.toggle('on',t.dataset.k===k));pl.load(k);pl.play();$('bPause').querySelector('span').textContent='Pause'};
$('tabs').onclick=e=>{const t=e.target.closest('.tab');if(t)pick(t.dataset.k)};
$('bReplay').onclick=()=>pick(pl.key||order[0]);
$('bPause').onclick=()=>{if(pl.paused){pl.play();$('bPause').querySelector('span').textContent='Pause'}else{pl.pause();$('bPause').querySelector('span').textContent='Resume'}};
new IntersectionObserver(es=>{if(es[0].isIntersecting&&!started&&order.length){started=true;pick(order[0])}},{threshold:.3}).observe($('play'));
document.querySelectorAll('[data-gh]').forEach(a=>{a.href='https://github.com/murilobellatini/oncall-agent/'+a.dataset.gh;a.target='_blank';a.rel='noopener'});

/* ---------- try the guard: a small mirror of safety/guardrails.py ---------- */
const NINE=['get_service_dependencies','get_recent_deployments','get_error_logs','get_metrics_history','get_runbook','rollback_deployment','restart_service','scale_out','page_oncall'];
$('gb').onclick=()=>{const t=$('gt').value,s=$('gs').value,v=$('gv').value.trim(),c=$('gc').value;let r=null;
  if(!NINE.includes(t))r=`"${t}" is not on the allowlist. The model cannot invent actions.`;
  else if(t==='rollback_deployment'){if(s!=='fraud-detection-service')r=`${s} has no deployment in the last 60 minutes, so a rollback is not justified.`;else if(v!=='v2.3.0')r='Only the previous known-good version v2.3.0 is allowed.'}
  else if(t==='restart_service'){if(s==='postgres-primary')r='postgres-primary is protected (stateful). Restart is never autonomous.';else if(s==='fraud-detection-service'&&c==='start')r='This service was deployed recently. Rollback is preferred: attempt it first.'}
  else if(t==='scale_out'){const n=parseInt(v,10);if(s==='postgres-primary')r='postgres-primary is protected (stateful). It cannot be scaled out.';else if(!(n>=1&&n<=6))r='Replicas must be a whole number from 1 to 6.';else if(s!=='checkout-service')r='Scaling this service adds database connections while the pool is at 100%.'}
  else if(t==='page_oncall'&&c==='start')r='Paging is for incidents you could not resolve. Attempt a safe fix first.';
  const o=$('gv2');o.className='verdict '+(r?'no':'ok');Snd.play(r?'deny':'ok');
  o.innerHTML=r?`${ic('x')}<span><b>Denied.</b> ${esc(r)} The reason goes back to the model so it can adapt.</span>`:`${ic('check')}<span><b>Allowed.</b> The call runs, then the harness verifies the four alert metrics.</span>`};
