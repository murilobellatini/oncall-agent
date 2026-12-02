/* Answer deck: fills numbers from deck-data.js (generated from the committed run files), navigation, drill-downs. */
const D=window.DECK,$=id=>document.getElementById(id),GH='https://github.com/murilobellatini/oncall-agent/';
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const ic=n=>`<svg class="i"><use href="#i-${n}"/></svg>`;
/* value shown for a data-n path such as clean.steps: numbers as-is (tokens grouped), booleans as yes/no */
function show(path){const v=path.split('.').reduce((o,k)=>o&&o[k],D.runs[path.split('.')[0]]?D.runs:D);
  if(typeof v==='boolean')return v?'yes':'no';
  return typeof v==='number'&&v>999?v.toLocaleString('en-US'):String(v)}
document.querySelectorAll('[data-n]').forEach(e=>{e.textContent=show(e.dataset.n)});
document.querySelectorAll('[data-gh]').forEach(a=>{a.href=GH+a.dataset.gh;a.target='_blank';a.rel='noopener'});
document.querySelectorAll('.tile[data-run]').forEach(t=>t.classList.add(D.runs[t.dataset.run].status==='RESOLVED'?'res':'esc'));
/* drill-down: step strip, log and report built from the data */
const ACTIONS=['rollback_deployment','restart_service','scale_out','page_oncall'];
const kind=s=>{const t=s.tool||'';return s.n===99?'page':t==='submit_report'?'sub':ACTIONS.includes(t)?(s.failed||s.healthy===false?'bad':'act'):s.failed?'bad':''};
document.querySelectorAll('.tile[data-run]').forEach(t=>t.insertAdjacentHTML('beforeend','<div class="mini">'+D.runs[t.dataset.run].log.filter(s=>s.tool||s.guard).map(s=>`<s class="${kind(s)}"></s>`).join('')+'</div>'));
function drill(sec){const r=D.runs[sec.dataset.run];
  sec.querySelector('.strip').innerHTML=r.log.map((s,i)=>{
    const t=s.tool||(s.guard?'harness page':'');if(!t)return'';
    const cls=kind(s);
    return `<div class="st ${cls}" style="--i:${i}"><u>${s.n===99?'!':s.n}</u>${esc(t.replace(/^get_/,'').replace(/_/g,'_\u200b'))}${s.retry?'<em>retry</em>':''}</div>`}).join('');
  sec.querySelector('.log').innerHTML=r.log.map(s=>{
    if(s.n===99)return`<div class="s g"><span class="n">end</span>${esc(s.guard)}</div>`;
    let h=`<div class="s"><span class="n">${String(s.n).padStart(2,'0')}</span>`;
    if(s.reasoning)h+=`<span class="r">${esc(s.reasoning)}</span><br>`;
    if(s.tool)h+=`<span class="c">${esc(s.tool)}(${esc(s.args)})</span><br>`;
    if(s.retry)h+=`<span class="f">retry: ${esc(s.retry)}</span><br>`;
    if(s.result)h+=`<span class="${s.failed?'g':'o'}">${esc(s.result)}</span><br>`;
    if(s.healthy!==undefined)h+=`<span class="${s.healthy?'v':'g'}">verify: healthy=${s.healthy?'yes':'no'}</span>`;
    return h+'</div>'}).join('');
  const act=r.actions.map(a=>{const k=a.verified===true?['check','']:a.verified===false?['x',' no']:['arrow',' na'];
    return`<div class="act${k[1]}">${ic(k[0])}<span><b>${esc(a.action)}</b> ${esc(a.outcome)}</span></div>`}).join('');
  sec.querySelector('.rep').innerHTML=`<span class="status ${r.status}">${r.status}</span>
   <h4>Root cause · ${esc(r.category)} · confidence ${r.confidence}</h4><div class="conf"><i style="width:${r.confidence*100}%"></i></div><div>${esc(r.cause)}</div>
   <h4>Actions</h4>${act}
   <h4>Escalation</h4><div>paged: ${r.paged?'yes, '+esc(r.team):'no'}<br><span class="act">${esc(r.reason)}</span></div>
   <h4>Meta</h4><dl><dt>steps</dt><dd>${r.steps} of ${r.max_steps}</dd><dt>tokens</dt><dd>${r.tokens.toLocaleString('en-US')}</dd><dt>tools called</dt><dd>${r.tools_called}</dd><dt>retries</dt><dd>${r.retries}</dd><dt>tool errors</dt><dd>${r.tool_errors}</dd><dt>guard denials</dt><dd>${r.guardrail_denials}</dd><dt>injection flags</dt><dd>${r.injection_flags}</dd><dt>status overridden</dt><dd>${r.status_overridden?'yes':'no'}</dd><dt>model</dt><dd>${esc(r.model)}</dd></dl>`}
document.querySelectorAll('.drill').forEach(drill);
/* views and navigation */
const S=[...document.querySelectorAll('#main section')],DR=[...document.querySelectorAll('.drill')];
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
  else if(/^[1-6]$/.test(k))go(+k-1)});
$('up').onclick=()=>{const d=DR.findIndex(s=>!s.hidden);d>=0?location.hash='#proof':go(cur()-1)};
$('dn').onclick=()=>{const d=DR.findIndex(s=>!s.hidden);d>=0?location.hash='#'+DR[(d+1)%DR.length].id:go(cur()+1)};
const mark=()=>{const c=cur();document.querySelectorAll('#dots a').forEach((a,i)=>a.classList.toggle('on',i===c));
  $('bar').style.width=(scrollY/Math.max(1,document.body.scrollHeight-innerHeight)*100)+'%'};
addEventListener('scroll',mark,{passive:true});mark();
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)e.target.classList.add('in')}),{threshold:.15});
document.querySelectorAll('.rv').forEach(e=>io.observe(e));
