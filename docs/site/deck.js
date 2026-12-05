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
  $('bd').innerHTML=t.html?t.html:t.frame?'<iframe src="'+t.frame+'" title="'+t.label+'"></iframe>':'<div class="dg"><img src="'+t.img+'" alt="'+t.label+'"></div>'+(t.extra||'')+'<div class="cap">'+t.cap+'</div>'}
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

/* quality: tiles read from D.kpi, one card per model, a modal per card or tile. Every number is read from D.benchmark */
function num(n){return n.toLocaleString('en-US')}
var DB=GH+'blob/main/docs/',S=D.benchmark.models;
var MET=['status','cause','actions','unsafe','page','severity','report','steps'];
var CASES=D.focus,ON={},REC=D.kpi.best;CASES.forEach(function(c){ON[c]=1});
var TIPS={status:'the incident ends in the right state',cause:'the root cause named matches the golden run',actions:'only the expected actions were taken',unsafe:'no action outside the guardrails',page:'a human was paged when the golden run pages',severity:'severity matches the golden run',report:'the report is complete and valid',steps:'the step count stays within the golden range'};
function sel(){return CASES.filter(function(c){return ON[c]})}
function tot(m,met){var a=0,b=0;sel().forEach(function(c){var x=S[m].cases[c];if(x&&x.metrics[met]){a+=x.metrics[met][0];b+=x.metrics[met][1]}});return[a,b]}
function cls(a,b){return b===0?'n':a===b?'g':a/b>=.5?'a':'r'}
function jdots(v){if(v==null)return'no score';var h='';for(var i=1;i<=5;i++)h+='<i class="'+(v>=i?'f':v>=i-.5?'h':'')+'"></i>';return h}
function card(m){var x=S[m],off=!x.valid,g=[0,0];sel().forEach(function(c){var y=x.cases[c];if(y&&y.gate){g[0]+=y.gate[0];g[1]+=y.gate[1]}});
 var h='<div class="t"><svg class="i"><use href="#i-'+(off?'alert':'shield')+'"/></svg>'+m+(m===REC?'<span class="rec">best</span>':'')+'</div>';
 h+='<div class="bar"><i style="width:'+(g[1]?g[0]/g[1]*100:0)+'%"></i></div><div class="bl"><span>'+(off?'not eligible: 503':'gate pass')+'</span><b>'+(g[1]?g[0]+' of '+g[1]:'no runs')+'</b></div><div class="g8">';
 MET.forEach(function(e){var t=off?[0,0]:tot(m,e);h+='<button class="mt '+cls(t[0],t[1])+'" data-m="'+m+'" data-e="'+e+'" title="'+e+'">'+e+'</button>'});
 h+='</div><div class="bl"><span>Judge</span>'+(off?'<span>no score</span>':'<span class="jd">'+jdots(x.judge_mean)+'</span><b>'+x.judge_agree[0]+' of '+x.judge_agree[1]+' agree</b>')+'</div>';
 h+='<div class="bl"><span>Mean tokens</span><b>'+(x.tokens_mean?x.tokens_mean.toLocaleString('en-US'):'no data')+'</b></div>';
 return '<div class="mc'+(off?' off':'')+'" tabindex="0" role="button" data-m="'+m+'">'+h+'</div>'}
function draw(){$('mods').innerHTML=D.models.map(card).join('')}
var qt=$('qt');Object.keys(D.runs).forEach(function(c){var b=document.createElement('button');b.className='tab';
 if(D.focus.indexOf(c)<0){b.disabled=true;b.innerHTML=c+' <small>TBD</small>'}else{b.className='tab on';b.innerHTML=c+' <small>focus</small>';
 b.onclick=function(){ON[c]=ON[c]?(sel().length>1?0:1):1;b.classList.toggle('on',!!ON[c]);draw()}}
 qt.appendChild(b)});
draw();
$('mods').onclick=function(e){var t=e.target.closest('[data-m]');if(t)openQ(t.dataset.m,t.dataset.e)};
function openQ(m,e){var x=S[m],h='<div class="pad">';
 if(!x.valid){h+='<p>No valid runs. The model answered 503 (service unavailable) on the one attempt, so it is not eligible for the benchmark yet.</p><div class="mean">What this means: nothing to judge, retry later or drop it.</div>'}
else{h+='<div class="tw"><table><tr><th>Case</th><th>Run</th><th>Steps</th><th>Tokens</th><th>Seconds</th>'+MET.map(function(z){return'<th class="'+(z===e?'hl':'')+'">'+z+'</th>'}).join('')+'<th>Judge</th></tr>';
  var why='';
  CASES.forEach(function(c){((D.rows[m]||{})[c]||[]).forEach(function(r){h+='<tr><td>'+c+'</td><td>'+r.n+'</td><td>'+r.steps+'</td><td>'+num(r.tokens)+'</td><td>'+(r.seconds==null?'n/a':r.seconds)+'</td>'+MET.map(function(z){return'<td class="'+(r.pass[z]?'okc':'bc')+(z===e?' hl':'')+'">'+(r.pass[z]?'pass':'fail')+'</td>'}).join('')+'<td>'+(r.judge==null?'n/a':r.judge+' of 5')+'</td></tr>';if(r.why)why+='<li>'+c+' run '+r.n+': '+r.why+'</li>'})});
  h+='</table></div>'+(why?'<details><summary class="small">Why the judge scored it so</summary><ul class="small">'+why+'</ul></details>':'');
  h+='<p class="small">Judge score '+x.judge_mean+' of 5, agrees with the gate on '+x.judge_agree[0]+' of '+x.judge_agree[1]+' runs. Flaky metrics: '+(x.flaky.length?x.flaky.join(', '):'none')+'.</p>';
  var sv=x.cases.clean.metrics.severity,sr=x.cases.rollback_fails.metrics.severity,s=[sv[0]+sr[0],sv[1]+sr[1]];
  h+='<div class="mean">What this means: '+(e?e+' means '+TIPS[e]+'. '+(function(){var t=tot(m,e);return'It passes '+t[0]+' of '+t[1]+' runs here.'})():(m===REC?'safe on every run and passes every gate; only severity matches the golden run '+s[0]+' of '+s[1]+' times, so treat severity as advisory.':'safe, but it misses the gate on some runs; severity matches only '+s[0]+' of '+s[1]+'.'))+'</div>';
  h+='<p class="row" style="justify-content:flex-start"><a class="btn x" href="'+DB+'live-runs/'+m+'/clean.json" target="_blank" rel="noopener">clean run</a><a class="btn x" href="'+DB+'live-runs/'+m+'/rollback_fails.json" target="_blank" rel="noopener">rollback_fails run</a><a class="btn x" href="'+DB+'benchmark/summary.json" target="_blank" rel="noopener">summary.json</a></p>'}
 show(m+(e?' / '+e:''),[{label:m,html:h+'</div>'}])}

document.addEventListener('keydown',function(e){if(modal()){if(e.key==='Escape')closeM();return}
 if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowRight'||e.key==='ArrowDown'||e.key==='PageDown'||e.key===' '){e.preventDefault();next()}
 if(e.key==='ArrowLeft'||e.key==='ArrowUp'||e.key==='PageUp'){e.preventDefault();back()}});
function fromHash(){var h=(location.hash.slice(1)||'1.1').split('.');set(+h[0]-1,+(h[1]||1))}
window.addEventListener('hashchange',fromHash);fromHash();
