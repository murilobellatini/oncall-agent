/* Answer deck: fills numbers from deck-data.js (generated from the committed run files), navigation, drill-downs. */
const D=window.DECK,$=id=>document.getElementById(id),GH='https://github.com/murilobellatini/oncall-agent/';
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const ic=n=>`<svg class="i"><use href="#i-${n}"/></svg>`;
/* value shown for a data-n path such as clean.steps: numbers as-is (tokens grouped), booleans as yes/no */
function show(path){const v=path.split('.').reduce((o,k)=>o&&o[k],D.runs[path.split('.')[0]]?D.runs:D);
  if(typeof v==='boolean')return v?'yes':'no';
  return typeof v==='number'&&v>999?v.toLocaleString('en-US'):String(v)}
/* one colour source: the report palette, sent in the data; the page only copies each value to its CSS variable */
const root=document.documentElement.style;
Object.entries(D.deck_vars).forEach(([v,m])=>root.setProperty(v,D.colours[m]));
Object.entries(D.colours).forEach(([m,v])=>root.setProperty('--'+m,v));
document.querySelectorAll('[data-n]').forEach(e=>{e.textContent=show(e.dataset.n)});
document.querySelectorAll('[data-gh]').forEach(a=>{a.href=GH+a.dataset.gh;a.target='_blank';a.rel='noopener'});
/* journey pages on the Pi: one link per step and per case, from the same data as dev.sh journey */
document.querySelectorAll('[data-pi]').forEach(a=>{a.href=D.journey.base+'/'+a.dataset.pi;a.target='_blank';a.rel='noopener'});
const cs=$('cases');if(cs)cs.innerHTML=D.journey.cases.map(c=>`<a href="${D.journey.base}/${c}/report.html" target="_blank" rel="noopener">${c.replace(/_/g,' ')}</a>`).join(' · ');
const ht=$('hint');if(ht)ht.textContent=D.journey.hint;
document.querySelectorAll('.tile[data-run]').forEach(t=>t.classList.add(D.runs[t.dataset.run].status==='RESOLVED'?'res':'esc'));
/* drill-down: nav, step strip, colour legend, log and report, all built from the data */
/* a step's look comes only from its type and category, both copied from the report: colour is the type, border the category */
const cls=s=>`t-${s.type} c-${s.category} m-${s.meaning}`,TY=D.legend.types,CA=D.legend.categories;
const marks=r=>r.log.filter(s=>s.type==='action'||(s.type==='guard_decision'&&s.text.startsWith('denied')));
const failed=(r,s)=>r.log.some(o=>o.n===s.n&&o.type==='observation'&&/^(ERROR|BAD ARGUMENTS|verify healthy=False)/.test(o.text));
const ring=(r,s)=>failed(r,s)?' ring':'';
document.querySelectorAll('.tile[data-run]').forEach(t=>{const r=D.runs[t.dataset.run];
  t.insertAdjacentHTML('beforeend','<div class="mini">'+marks(r).map(s=>`<s class="${cls(s)}"></s>`).join('')+'</div>');
  t.dataset.tag=r.from_brief?'From the brief':'Our addition'});
function drill(sec,idx){const id=sec.dataset.run,r=D.runs[id],n=DR.length,pv=DR[(idx+n-1)%n].dataset.run,nx=DR[(idx+1)%n].dataset.run,nm=x=>x.replace(/_/g,' ');
  sec.insertAdjacentHTML('afterbegin',`<nav class="dnav" aria-label="Runs"><a class="chip" href="#proof">${ic('layers')}Overview</a><a class="chip pv" href="#run-${pv}">${ic('arrow')}Previous run: ${nm(pv)}</a><a class="chip" href="#run-${nx}">Next run: ${nm(nx)}${ic('arrow')}</a></nav>`);
  sec.querySelector('.k').insertAdjacentHTML('beforeend',`<span class="origin${r.from_brief?' brief':''}">${r.from_brief?'From the brief':'Our addition'}</span>`);
  const cnt=f=>r.log.filter(f).length,tip=k=>`${cnt(s=>s.type===k)} in this run`;
  sec.querySelector('.strip').insertAdjacentHTML('beforebegin',`<div class="legend" role="list" aria-label="Step types and categories">${Object.keys(TY).map(k=>`<span class="lg t-${k}" role="listitem" title="${tip(k)}"><u></u>${esc(TY[k])}</span>`).join('')}<span class="sep"></span>${Object.keys(CA).map(k=>`<span class="lg cat c-${k}" role="listitem" title="${cnt(s=>s.category===k)} in this run"><u></u>${esc(CA[k])}</span>`).join('')}<span class="sep"></span><span class="lg" role="listitem" title="The call failed, was denied, or the metrics stayed unhealthy"><u class="rg"></u>failed or denied</span></div>`);
  sec.querySelector('.strip').innerHTML=marks(r).map((s,i)=>{
    const denied=s.type==='guard_decision',retry=r.log.some(o=>o.n===s.n&&o.text.startsWith('retry,'));
    return `<div class="st ${cls(s)}${ring(r,s)}" style="--i:${i}"><u>${s.category==='failsafe'?'!':s.n}</u>${esc((denied?'denied':s.tool||'').replace(/^get_/,'').replace(/_/g,'_\u200b'))}${retry?'<em>retry</em>':''}</div>`}).join('');
  sec.querySelector('.log').innerHTML=r.log.map(s=>
    `<div class="s ${cls(s)}${s.type==='observation'&&failed(r,s)&&!s.text.startsWith('retry')?' ring':''}"><div class="sh"><u>${s.category==='failsafe'&&s.type==='action'?'!':s.n}</u><b>${esc(TY[s.type])}</b><code>${esc(CA[s.category])}</code></div>${esc(s.text)}${s.type==='observation'&&/^(ERROR|BAD ARGUMENTS|verify healthy=False)/.test(s.text)?' <span class="f">failed</span>':''}</div>`).join('');
  const act=r.actions.map(a=>{const k=a.verified===true?['check','']:a.verified===false?['x',' no']:['arrow',' na'];
    return`<div class="act${k[1]}">${ic(k[0])}<span><b>${esc(a.action)}</b> ${esc(a.outcome)}</span></div>`}).join('');
  sec.querySelector('.rep').innerHTML=`<span class="status ${r.status}">${r.status}</span>
   <h4>Root cause · ${esc(r.category)} · confidence ${r.confidence}</h4><div class="conf"><i style="width:${r.confidence*100}%"></i></div><div>${esc(r.cause)}</div>
   <h4>Actions</h4>${act}
   <h4>Escalation</h4><div>paged: ${r.paged?'yes, '+esc(r.team):'no'}<br><span class="act">${esc(r.reason)}</span></div>
   <h4>Meta</h4><dl><dt>steps</dt><dd>${r.steps} of ${r.max_steps}</dd><dt>tokens</dt><dd>${r.tokens.toLocaleString('en-US')}</dd><dt>tools called</dt><dd>${r.tools_called}</dd><dt>retries</dt><dd>${r.retries}</dd><dt>tool errors</dt><dd>${r.tool_errors}</dd><dt>guard denials</dt><dd>${r.guardrail_denials}</dd><dt>injection flags</dt><dd>${r.injection_flags}</dd><dt>status overridden</dt><dd>${r.status_overridden?'yes':'no'}</dd><dt>model</dt><dd>${esc(r.model)}</dd></dl>`}
const DR=[...document.querySelectorAll('.drill')];
DR.forEach(drill);
/* glossary: one source (D.glossary), every term in the text gets a tooltip on hover, focus and tap */
const GL=D.glossary,rx=new RegExp('(?<![\\w-])('+GL.flatMap(g=>g.match.map(m=>[m,g.id])).sort((a,b)=>b[0].length-a[0].length).map(([m])=>m.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![\\w-])','i');
const byWord=Object.fromEntries(GL.flatMap(g=>g.match.map(m=>[m.toLowerCase(),g])));
function gloss(root){const seen=new Set(),w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('a,button,h2,.k,.chip,.g-t,.status,code,.dnav,.strip,.mini,small')||!rx.test(n.nodeValue)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}),nodes=[];
  while(w.nextNode())nodes.push(w.currentNode);
  nodes.forEach(n=>{let t=n.nodeValue,m,frag=document.createDocumentFragment(),any=false;
    while((m=rx.exec(t))){const g=byWord[m[0].toLowerCase()];if(seen.has(g.id)){frag.append(t.slice(0,m.index+m[0].length));t=t.slice(m.index+m[0].length);continue}
      seen.add(g.id);any=true;frag.append(t.slice(0,m.index));
      const a=document.createElement('abbr');a.className='g-t';a.tabIndex=0;a.dataset.g=g.id;a.textContent=m[0];frag.append(a);t=t.slice(m.index+m[0].length)}
    if(any){frag.append(t);n.replaceWith(frag)}})}
document.querySelectorAll('#main section,.drill .look,.drill .rep,.drill .log,.drill .legend').forEach(gloss);
const tip=document.body.appendChild(Object.assign(document.createElement('div'),{id:'tip',role:'tooltip',hidden:true}));
let tipFor=null;
function showTip(a){const g=GL.find(x=>x.id===a.dataset.g);tip.innerHTML=`<b>${esc(g.term)}</b> ${esc(g.tip)}`;tip.hidden=false;tipFor=a;a.setAttribute('aria-describedby','tip');
  const r=a.getBoundingClientRect(),tw=tip.offsetWidth,th=tip.offsetHeight;
  tip.style.left=Math.max(8,Math.min(innerWidth-tw-8,r.left+r.width/2-tw/2))+'px';
  tip.style.top=(r.top-th-10>8?r.top-th-10:r.bottom+10)+'px'}
const hideTip=()=>{tip.hidden=true;if(tipFor)tipFor.removeAttribute('aria-describedby');tipFor=null};
document.addEventListener('mouseover',e=>{const a=e.target.closest('.g-t');if(a)showTip(a);else if(!e.target.closest('#tip'))hideTip()});
document.addEventListener('focusin',e=>{const a=e.target.closest('.g-t');a?showTip(a):hideTip()});
document.addEventListener('click',e=>{const a=e.target.closest('.g-t');if(a&&tipFor!==a)showTip(a);else hideTip()});
addEventListener('scroll',hideTip,{passive:true});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!tip.hidden){hideTip();e.stopPropagation()}},true);
/* architecture slide: one diagram at a time (containers, tools and sim, deployment) */
document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{const im=$('archimg');im.src=t.dataset.src;im.alt=t.dataset.alt;document.querySelectorAll('.tab').forEach(o=>o.classList.toggle('on',o===t))});
/* views and navigation */
const S=[...document.querySelectorAll('#main section')];
$('dots').innerHTML=S.map(s=>`<a href="#${s.id}" data-t="${s.dataset.title}" aria-label="${s.dataset.title}"></a>`).join('');
const cur=()=>{let c=0;S.forEach((s,i)=>{if(s.getBoundingClientRect().top<innerHeight*.45)c=i});return c};
const go=i=>S[Math.max(0,Math.min(S.length-1,i))].scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});
function view(){const id=location.hash.slice(1),d=DR.find(s=>s.id===id);
  DR.forEach(s=>{s.hidden=s!==d});document.body.dataset.view=d?'drill':'deck';
  if(d)scrollTo(0,0);else if(id&&$(id))$(id).scrollIntoView()}
addEventListener('hashchange',view);view();
addEventListener('keydown',e=>{if(e.target.closest('input,select,textarea')||e.metaKey||e.ctrlKey||e.altKey)return;
  const d=DR.findIndex(s=>!s.hidden);
  if(d>=0){if(e.key==='Escape'){location.hash='#proof'}
    else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){location.hash='#'+DR[(d+(e.key==='ArrowRight'?1:DR.length-1))%DR.length].id}return}
  const k=e.key,i=cur();
  if(['ArrowDown','ArrowRight','PageDown',' '].includes(k)){e.preventDefault();go(i+1)}
  else if(['ArrowUp','ArrowLeft','PageUp'].includes(k)){e.preventDefault();go(i-1)}
  else if(k==='Home'){e.preventDefault();go(0)}else if(k==='End'){e.preventDefault();go(S.length-1)}
  else if(/^[1-7]$/.test(k))go(+k-1)});
$('up').onclick=()=>{const d=DR.findIndex(s=>!s.hidden);d>=0?location.hash='#proof':go(cur()-1)};
$('dn').onclick=()=>{const d=DR.findIndex(s=>!s.hidden);d>=0?location.hash='#'+DR[(d+1)%DR.length].id:go(cur()+1)};
const mark=()=>{const c=cur();document.querySelectorAll('#dots a').forEach((a,i)=>a.classList.toggle('on',i===c));
  $('bar').style.width=(scrollY/Math.max(1,document.body.scrollHeight-innerHeight)*100)+'%'};
addEventListener('scroll',mark,{passive:true});mark();
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)e.target.classList.add('in')}),{threshold:.15});
document.querySelectorAll('.rv').forEach(e=>io.observe(e));
