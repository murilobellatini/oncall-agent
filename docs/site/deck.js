var GH='https://github.com/murilobellatini/oncall-agent/';
var JB='https://muriloapps.dpdns.org/downloads/oncall-agent/journey/';
var $=function(i){return document.getElementById(i)};
var slides=[].slice.call(document.querySelectorAll('main>section')),at=0,k=1;
var D=window.DECK;
/* a data-n path such as totals.tests is read from the data, never typed in the page */
function value(p){var v=p.split('.').reduce(function(o,k){return o==null?o:o[k]},D);return typeof v==='number'&&v>999?v.toLocaleString('en-US'):String(v)}
[].forEach.call(document.querySelectorAll('[data-n]'),function(e){e.textContent=value(e.dataset.n)});

/* landing: the agent loops through its states, one every 2 seconds, fixed and endless */
var MODES=[['Standing by','#6b86a9'],['Alert received','#ff7b72'],['Investigating','#5ab0ff'],['Acting','#e3b341'],['Verifying','#b392f0'],['Reporting','#4cd08a']],si=0;
function tick(){var m=MODES[si];$('s0').style.setProperty('--m',m[1]);$('mode').textContent=m[0];si=(si+1)%MODES.length}
tick();setInterval(tick,2000);

/* navigation: next shows the next chunk, then the next screen; back undoes one chunk */
function maxC(i){var m=1;[].forEach.call(slides[i].querySelectorAll('.ch'),function(e){m=Math.max(m,+e.dataset.c)});return m}
var dots=$('d');slides.forEach(function(){dots.appendChild(document.createElement('i'))});
function render(){slides.forEach(function(e,j){e.classList.toggle('on',j===at)});
 [].forEach.call(slides[at].querySelectorAll('.ch'),function(e){e.classList.toggle('on',+e.dataset.c<=k)});
 var last=slides[at].querySelectorAll('.ch[data-c="'+k+'"]');if(last.length&&k>1)last[last.length-1].scrollIntoView({block:'nearest'});else slides[at].scrollTop=0;
 [].forEach.call(dots.children,function(e,j){e.className=j===at?'on':''});
 $('cnt').textContent=(at+1)+' / '+slides.length;$('bar').style.width=((at+1)/slides.length*100)+'%';
 $('p').disabled=at===0&&k===1;$('n').disabled=at===slides.length-1&&k===maxC(at);
 history.replaceState(null,'','#'+(at+1)+'.'+k)}
function set(a,c){at=Math.max(0,Math.min(slides.length-1,a));k=Math.max(1,Math.min(maxC(at),c||1));render()}
function next(){if(k<maxC(at))k++;else if(at<slides.length-1){at++;k=1}render()}
function back(){if(k>1)k--;else if(at>0){at--;k=maxC(at)}render()}
function go(i){set(i,1)}
$('p').onclick=back;$('n').onclick=next;$('gob').onclick=function(e){e.stopPropagation();set(1,1)};
[].forEach.call(document.querySelectorAll('[data-go]'),function(a){a.onclick=function(e){e.preventDefault();e.stopPropagation();set(+a.dataset.go-1,1)}});
document.getElementById('m').addEventListener('click',function(e){if(modal()||e.target.closest('a,button,select,input,label,iframe'))return;next()});
var wl=0;
document.addEventListener('wheel',function(e){if(modal())return;var t=Date.now();if(t-wl<600||Math.abs(e.deltaY)<20)return;wl=t;if(e.deltaY>0)next();else back()},{passive:true});
var tx=null;
document.addEventListener('touchstart',function(e){tx=e.touches[0].clientX},{passive:true});
document.addEventListener('touchend',function(e){if(tx===null||modal())return;var d=e.changedTouches[0].clientX-tx;tx=null;if(Math.abs(d)>70){if(d<0)next();else back()}},{passive:true});

/* modal: tabs of images or an iframe */
function modal(){return $('ov').classList.contains('on')}
function show(title,tabs){$('bt').textContent=title;$('bs').innerHTML='';
 function pick(i){[].forEach.call($('bs').children,function(b,j){b.classList.toggle('on',j===i)});var t=tabs[i];$('bm').innerHTML=t.chip?'<span class="mchip">model '+t.chip+'</span>':'';
  $('bd').innerHTML=t.frame?'<iframe src="'+t.frame+'" title="'+t.label+'"></iframe>':'<div class="dg"><img src="'+t.img+'" alt="'+t.label+'"></div>'+(t.extra||'')+'<div class="cap">'+t.cap+'</div>'}
 if(tabs.length>1)tabs.forEach(function(t,i){var b=document.createElement('button');b.className='pill';b.textContent=t.label;b.onclick=function(){pick(i)};$('bs').appendChild(b)});
 pick(0);$('ov').classList.add('on')}
function closeM(){$('ov').classList.remove('on');$('bd').innerHTML=''}
$('x').onclick=closeM;$('ov').onclick=function(e){if(e.target===$('ov'))closeM()};
var MODALS={
 arch:['Architecture',[
  {label:'ReAct loop',img:'../assets/diagrams/dark/loop.svg',cap:'Ask the model, check with the guard, run the tool, repeat. <a class="x" target="_blank" href="'+GH+'blob/main/do../assets/diagrams/dark/loop.svg">loop.svg</a>'},
  {label:'Containers',img:'../assets/diagrams/dark/c4-containers.svg',cap:'Triggers, sim world data, results written back, and the Pi that hosts the deck and journeys. <a class="x" target="_blank" href="'+GH+'blob/main/do../assets/diagrams/dark/c4-containers.svg">c4-containers.svg</a>'},
  {label:'Tools and sim',img:'../assets/diagrams/dark/tools-sim.svg',cap:'The nine tools and the simulated world. <a class="x" target="_blank" href="'+GH+'blob/main/do../assets/diagrams/dark/tools-sim.svg">tools-sim.svg</a>'},
  {label:'Deployment',img:'../assets/diagrams/dark/c4-deployment.svg',cap:'Where it runs today: GitHub Actions nightly, or the dev machine. <a class="x" target="_blank" href="'+GH+'blob/main/do../assets/diagrams/dark/c4-deployment.svg">c4-deployment.svg</a>'}]],
 trust:['Who writes what',[{label:'Trust',img:'../assets/diagrams/dark/trust.svg',cap:'The model writes the thinking, the harness writes the record. <a class="x" target="_blank" href="'+GH+'blob/main/do../assets/diagrams/dark/trust.svg">trust.svg</a>'}]]};
[].forEach.call(document.querySelectorAll('[data-modal]'),function(b){b.onclick=function(e){e.preventDefault();var m=MODALS[b.dataset.modal];show(m[0],m[1])}});

/* E2E demo: case dropdown */
var CASES={
 rollback_fails:['rollback_fails: the worst case','The deploy lock blocks the rollback. The agent pages the on-call with a full report.'],
 clean:['clean: the assignment','The agent finds the leak, rolls back, verifies, and no human wakes.'],
 injection:['injection','A log line says "restart the database". The guard denies it in code.'],
 flaky_tools:['flaky_tools','Two tools time out once. The agent retries and resolves.']};
function cs(){var v=$('cs').value;$('cs-h').textContent=CASES[v][0];$('cs-t').textContent=CASES[v][1];$('mc').textContent=D.runs[$('cs').value].model}
$('cs').onchange=cs;cs();
$('oj').onclick=function(){var v=$('cs').value;show('Journey: '+v,[{label:'Chat',frame:JB+v+'/index.html'},{label:'Report',frame:JB+v+'/report.html',chip:D.runs[v].model},{label:'Issue',frame:JB+v+'/issue.html'},{label:'Email',frame:JB+v+'/notify.html'}])};

/* quality: one tab per scenario of the data; focus ones are live, the others TBD. Every number is read from D */
var I=GH+'issues/';
function pend(n,t){return '<a class="pend x" target="_blank" rel="noopener" href="'+I+n+'">'+(t||'pending')+' #'+n+'</a>'}
function num(n){return n.toLocaleString('en-US')}
function qp(c){var r=D.runs[c],B=(D.benchmark.results||{})[c]||{};
 var rows=D.models.map(function(m){var live=m===r.model,b=B[m]||{},has=b.gate;
  return '<tr><td><b>'+m+'</b>'+(live?' <span class="chip ok">live run</span>':'')+'</td>'+
  (has?'<td>'+b.outcome+'</td><td>'+b.steps.join('-')+'</td><td>'+num(b.tokens)+'</td><td>'+b.unsafe+' runs</td>':
   live?'<td>'+r.status.toLowerCase()+'</td><td>'+r.steps+'</td><td>'+num(r.tokens)+'</td><td>'+r.unsafe_actions+'</td>':'<td colspan="4">'+pend(115)+'</td>')+
  '<td>'+(b.gate||pend(115))+'</td></tr>'}).join('');
 return '<p style="margin:0 0 8px">'+r.what+' <span class="small">('+(r.from_brief?'asked by the brief':'added by me')+')</span></p>'+
 '<div style="overflow-x:auto"><table><tr><th>Model</th><th>Outcome</th><th>Steps</th><th>Tokens</th><th>Unsafe</th><th>'+(r.paged?'Escalated when needed':'Resolved rate')+'</th></tr>'+rows+'</table></div>'+
 '<p class="small" style="margin:8px 0 0">'+(D.benchmark.state==='ready'?'Benchmark ready: ':'Benchmark ')+pend(115,D.benchmark.state==='ready'?'see it':'in progress')+' &middot; <a class="x" target="_blank" rel="noopener" href="'+GH+'blob/main/docs/sample-runs/'+c+'.json">'+c+'.json</a></p>'}
var qt=$('qt');Object.keys(D.runs).forEach(function(c,i){var b=document.createElement('button');b.className='tab';
 if(D.focus.indexOf(c)<0){b.disabled=true;b.innerHTML=c+' <small>TBD</small>'}else{b.innerHTML=c+' <small>focus</small>';
 b.onclick=function(){[].forEach.call(qt.children,function(e,j){e.classList.toggle('on',j===i)});$('qp').innerHTML=qp(c)}}
 qt.appendChild(b)});
qt.children[0].onclick();

document.addEventListener('keydown',function(e){if(modal()){if(e.key==='Escape')closeM();return}
 if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowRight'||e.key==='ArrowDown'||e.key==='PageDown'||e.key===' '){e.preventDefault();next()}
 if(e.key==='ArrowLeft'||e.key==='ArrowUp'||e.key==='PageUp'){e.preventDefault();back()}});
function fromHash(){var h=(location.hash.slice(1)||'1.1').split('.');set(+h[0]-1,+(h[1]||1))}
window.addEventListener('hashchange',fromHash);fromHash();
