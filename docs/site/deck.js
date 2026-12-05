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
document.getElementById('m').addEventListener('click',function(e){if(modal()||e.target.closest('a,button,select,input,label,iframe,[data-g],tr[data-m]'))return;next()});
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

/* quality: tiles from D.kpi, cards or a table of D.models, a modal per card, tile or row. Every number is read from D */
function num(n){return n.toLocaleString('en-US')}
var DB=GH+'blob/main/docs/',S=D.benchmark.models,G=D.gloss;
/* a model or case found only in the files (no summary yet) still gets its card, row and modal */
function st(m){var n=0;Object.keys(D.rows[m]||{}).forEach(function(c){n+=D.rows[m][c].length});return S[m]||{valid:n,attempted:n,judge_agree:[0,0],judge_mean:'n/a',flaky:[]}}
function gd(r){return r.golden!==false}
var MET=['status','cause','actions','unsafe','page','severity','report','steps'],GATE=['status','cause','actions','unsafe','page'];
var CASES=D.focus,ON={},REC=D.kpi.best,VIEW='cards';CASES.forEach(function(c){ON[c]=1});
var TIPS={status:'the incident ends in the right state',cause:'the root cause named matches the golden run',actions:'only the expected actions were taken',unsafe:'no action outside the guardrails',page:'a human was paged when the golden run pages',severity:'severity matches the golden run',report:'the report is complete and valid',steps:'the step count stays within the golden range'};
function sel(){return CASES.filter(function(c){return ON[c]})}
function rowsOf(m){var o=[];sel().forEach(function(c){((D.rows[m]||{})[c]||[]).forEach(function(r){o.push(r)})});return o}
function cnt(m,e){var r=rowsOf(m).filter(gd);return[r.filter(function(x){return x.pass[e]}).length,r.length]}
function gateOf(m){var r=rowsOf(m).filter(gd);return[r.filter(function(x){return GATE.every(function(g){return x.pass[g]})}).length,r.length]}
function mean(a){return a.length?a.reduce(function(s,v){return s+v},0)/a.length:null}
function cls(a,b){return b===0?'n':a===b?'g':a/b>=.5?'a':'r'}
function tg(k,t,x){return '<'+(x||'span')+' data-g="'+k+'" tabindex="0">'+t+'</'+(x||'span')+'>'}
function th(k,t,e){return '<th data-g="'+k+'" tabindex="0" class="'+(k===e?'hl':'')+'">'+t+'</th>'}
function jdots(v){if(v==null)return'no score';var h='';for(var i=1;i<=5;i++)h+='<i class="'+(v>=i?'f':v>=i-.5?'h':'')+'"></i>';return h}
function ico(c){return '<svg class="i"><use href="#i-'+(c==='g'?'check':c==='r'?'x':c==='a'?'half':'x')+'"/></svg>'}
function card(m){var x=st(m),off=!x.valid,g=gateOf(m);
 var h='<div class="t"><svg class="i"><use href="#i-'+(off?'alert':'shield')+'"/></svg>'+m+(m===REC?tg('best','best'):'')+'</div>';
 h+='<div class="bar"><i style="width:'+(g[1]?g[0]/g[1]*100:0)+'%"></i></div><div class="bl">'+(off?tg('runs','not eligible: 503'):tg('gate','gate pass'))+'<b>'+(g[1]?g[0]+' of '+g[1]:'no runs')+'</b></div><div class="g8">';
 MET.forEach(function(e){var t=off?[0,0]:cnt(m,e);h+='<button class="mq '+cls(t[0],t[1])+'" data-m="'+m+'" data-e="'+e+'" data-g="'+e+'">'+e+'</button>'});
 var jm=mean(rowsOf(m).map(function(r){return r.judge}).filter(function(v){return v!=null}));
 h+='</div><div class="bl">'+tg('judge','Judge')+(off?'<span>no score</span>':'<span class="jd">'+jdots(jm)+'</span><b>'+x.judge_agree[0]+' of '+x.judge_agree[1]+' agree</b>')+'</div>';
 var tk=mean(rowsOf(m).map(function(r){return r.tokens}));
 h+='<div class="bl">'+tg('tokens','Mean tokens')+'<b>'+(tk?num(Math.round(tk)):'no data')+'</b></div>';
 return '<div class="mc'+(off?' off':'')+'" tabindex="0" role="button" data-m="'+m+'">'+h+'</div>'}
function cell(a,b,best){var c=cls(a,b);return '<td class="hc '+c+'" data-m="MM">'+(b?ico(c)+'<span>'+a+'/'+b+'</span>':'<span>no data</span>')+(best?'<svg class="i cr"><use href="#i-crown"/></svg>':'')+'</td>'}
function table(){var ms=D.models,R={};
 ms.forEach(function(m){var rs=rowsOf(m),j=rs.map(function(r){return r.judge}).filter(function(v){return v!=null}),sc=rs.map(function(r){return r.seconds}).filter(function(v){return v!=null});
  R[m]={gate:gateOf(m),n:rs.length,tok:mean(rs.map(function(r){return r.tokens})),sec:mean(sc),judge:mean(j),ag:st(m).valid?st(m).judge_agree:[0,0]};MET.forEach(function(e){R[m][e]=cnt(m,e)})});
 function ratio(p){return p[1]?p[0]/p[1]:-1}
 function bestOf(f,hi){var v=ms.map(function(m){return f(m)}).filter(function(x){return x!=null&&x>=0&&isFinite(x)}),top=hi?Math.max.apply(null,v):Math.min.apply(null,v);return v.every(function(x){return x===v[0]})?null:top}
 var B={gate:bestOf(function(m){return ratio(R[m].gate)},1),tok:bestOf(function(m){return R[m].tok},0),sec:bestOf(function(m){return R[m].sec},0),judge:bestOf(function(m){return R[m].judge},1),ag:bestOf(function(m){return ratio(R[m].ag)},1)};
 MET.forEach(function(e){B[e]=bestOf(function(m){return ratio(R[m][e])},1)});
 var maxTok=Math.max.apply(null,ms.map(function(m){return R[m].tok||0}));
 var h='<table class="cmp"><thead><tr>'+th('model','Model')+th('gate','Gate')+MET.map(function(e){return th(e,e)}).join('')+th('tokens','Tokens')+th('seconds','Seconds')+th('judge','Judge')+th('agree','Agree')+th('runs','Runs')+'</tr></thead><tbody>';
 ms.forEach(function(m){var r=R[m],off=!st(m).valid;
  h+='<tr class="'+(m===REC?'rec ':'')+(off?'off':'')+'" data-m="'+m+'" tabindex="0"><td class="mn"><b>'+m+'</b>'+(m===REC?tg('best','best'):'')+(off?tg('runs','not eligible'):'')+'</td>';
  var gc=cls(r.gate[0],r.gate[1]);
  h+='<td class="hc '+gc+'">'+(r.gate[1]?ico(gc)+'<span>'+r.gate[0]+'/'+r.gate[1]+'</span><span class="pb"><i style="width:'+r.gate[0]/r.gate[1]*100+'%"></i></span>'+(B.gate!=null&&ratio(r.gate)===B.gate?'<svg class="i cr"><use href="#i-crown"/></svg>':''):'<span>no data</span>')+'</td>';
  MET.forEach(function(e){h+=cell(r[e][0],r[e][1],B[e]!=null&&ratio(r[e])===B[e]).replace('data-m="MM"','')});
  h+='<td class="hc nb">'+(r.tok?'<span>'+num(Math.round(r.tok))+'</span><span class="pb"><i style="width:'+r.tok/maxTok*100+'%"></i></span>'+(B.tok!=null&&r.tok===B.tok?'<svg class="i cr"><use href="#i-crown"/></svg>':''):'<span>no data</span>')+'</td>';
  h+='<td class="hc nb"><span>'+(r.sec==null?'n/a':r.sec.toFixed(1)+' s')+'</span>'+(B.sec!=null&&r.sec===B.sec?'<svg class="i cr"><use href="#i-crown"/></svg>':'')+'</td>';
  h+='<td class="hc nb"><span>'+(r.judge==null?'no score':r.judge.toFixed(1)+' of 5')+'</span>'+(B.judge!=null&&r.judge===B.judge?'<svg class="i cr"><use href="#i-crown"/></svg>':'')+'</td>';
  h+='<td class="hc nb"><span>'+(r.ag[1]?r.ag[0]+'/'+r.ag[1]:'no data')+'</span>'+(B.ag!=null&&r.ag[1]&&ratio(r.ag)===B.ag?'<svg class="i cr"><use href="#i-crown"/></svg>':'')+'</td>';
  h+='<td class="ds">'+rowsOf(m).map(function(x){var all=MET.every(function(e){return x.pass[e]}),gt=GATE.every(function(e){return x.pass[e]});return '<i class="'+(all?'g':gt?'a':'r')+'"></i>'}).join('')+(st(m).valid?'':'<span class="small">'+st(m).valid+' of '+st(m).attempted+'</span>')+'</td></tr>'});
 return h+'</tbody></table>'}
function draw(){$('mods').innerHTML=D.models.map(card).join('');$('tbl').innerHTML=table();$('mods').hidden=VIEW!=='cards';$('tbl').hidden=VIEW!=='table';$('lg').style.display=VIEW==='cards'?'':'none'}
var qt=$('qt');D.cases.forEach(function(c){var b=document.createElement('button');b.className='tab';
 if(D.focus.indexOf(c)<0){b.disabled=true;b.innerHTML=c+' <small>TBD</small>'}else{b.className='tab on';b.innerHTML=c+' <small>focus</small>';
 b.onclick=function(){ON[c]=ON[c]?(sel().length>1?0:1):1;b.classList.toggle('on',!!ON[c]);draw()}}
 qt.appendChild(b)});
var vw=$('vw');[['cards','i-grid','Cards'],['table','i-table','Table']].forEach(function(v){var b=document.createElement('button');b.className='tab'+(v[0]===VIEW?' on':'');b.innerHTML='<svg class="i"><use href="#'+v[1]+'"/></svg> '+v[2];
 b.onclick=function(){VIEW=v[0];[].forEach.call(vw.children,function(e){e.classList.toggle('on',e===b)});draw()};vw.appendChild(b)});
draw();
/* deep link #quality/<case>/<model>: the slide, that scenario tab and the model's runs (what `dev.sh add` prints) */
var hm=location.hash.match(/^#quality(?:\/(\w+))?(?:\/([\w.\-]+))?/);
if(hm){at=Math.max(0,slides.indexOf(qt.closest('section')));k=maxC(at);if(hm[1]&&CASES.indexOf(hm[1])>=0){CASES.forEach(function(c){ON[c]=c===hm[1]?1:0});[].forEach.call(qt.children,function(b,i){b.classList.toggle('on',D.cases[i]===hm[1])})}render();draw();if(hm[2]&&D.rows[hm[2]])openQ(hm[2])}
$('mods').onclick=function(e){var t=e.target.closest('[data-m]');if(t)openQ(t.dataset.m,t.dataset.e)};
$('tbl').onclick=function(e){var t=e.target.closest('tr[data-m]');if(t&&!e.target.closest('th'))openQ(t.dataset.m)};
$('tbl').onkeydown=function(e){var t=e.target.closest('tr[data-m]');if(t&&e.key==='Enter')openQ(t.dataset.m)};
/* tooltips: one glossary (D.gloss), on hover, keyboard focus and tap */
var tipEl=$('tip');
var tipAt=0;
function tipShow(t){tipAt=Date.now();var k=t.dataset.g;if(!G[k])return;tipEl.textContent=G[k];tipEl.classList.add('on');var r=t.getBoundingClientRect(),w=tipEl.offsetWidth;tipEl.style.left=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2))+'px';tipEl.style.top=(r.bottom+8+tipEl.offsetHeight>innerHeight?r.top-tipEl.offsetHeight-8:r.bottom+8)+'px'}
function tipHide(){tipEl.classList.remove('on')}
document.addEventListener('mouseover',function(e){var t=e.target.closest('[data-g]');if(t)tipShow(t);else tipHide()});
document.addEventListener('focusin',function(e){var t=e.target.closest('[data-g]');if(t)tipShow(t);else tipHide()});
document.addEventListener('click',function(e){var t=e.target.closest('[data-g]');if(t&&!t.closest('[data-m]:not(th)'))tipShow(t);else tipHide()});
document.addEventListener('scroll',function(){if(Date.now()-tipAt>500)tipHide()},true);
function openQ(m,e){var x=st(m),h='<div class="pad">';
 if(!x.valid){h+='<p>No valid runs. The model answered 503 (service unavailable) on the one attempt, so it is not eligible for the benchmark yet.</p><div class="mean">What this means: nothing to judge, retry later or drop it.</div>'}
 else{h+='<div class="tw"><table><thead><tr>'+th('case','Case')+th('run','Run')+th('steps','Steps')+th('tokens','Tokens')+th('seconds','Seconds')+MET.map(function(z){return th(z,z,e)}).join('')+th('judge','Judge')+th('journey','Journey')+'</tr></thead><tbody>';
  var why='',nog=[];
  CASES.forEach(function(c){((D.rows[m]||{})[c]||[]).forEach(function(r){h+='<tr><td>'+c+'</td><td>'+r.n+'</td><td>'+r.steps+'</td><td>'+num(r.tokens)+'</td><td>'+(r.seconds==null?'n/a':r.seconds)+'</td>'+MET.map(function(z){return gd(r)?'<td class="'+(r.pass[z]?'okc':'bc')+(z===e?' hl':'')+'">'+(r.pass[z]?'pass':'fail')+'</td>':'<td>n/a</td>'}).join('')+'<td>'+(r.judge==null?'n/a':r.judge+' of 5')+'</td><td>'+(r.page?'<a class="x" href="'+r.page+'" target="_blank" rel="noopener">open</a>':'')+'</td></tr>';if(!gd(r)&&nog.indexOf(c)<0)nog.push(c);if(r.why)why+='<li>'+c+' run '+r.n+': '+r.why+'</li>'})});
  h+='</tbody></table></div>'+nog.map(function(c){return '<p class="small">No golden for '+c+' yet, so no pass or fail. Create one from a run you checked: <code>scripts/dev.sh golden '+c+' --from docs/benchmark/runs/'+m+'/'+c+'/1.json</code> (the owner approves).</p>'}).join('')+(why?'<details><summary class="small">Why the judge scored it so</summary><ul class="small">'+why+'</ul></details>':'');
  h+='<p class="small">Judge score '+x.judge_mean+' of 5, agrees with the gate on '+x.judge_agree[0]+' of '+x.judge_agree[1]+' runs. Flaky metrics: '+(x.flaky.length?x.flaky.join(', '):'none')+'.</p>';
  var s=cnt(m,'severity');
  h+='<div class="mean">What this means: '+(e?e+' means '+TIPS[e]+'. '+(function(){var t=cnt(m,e);return'It passes '+t[0]+' of '+t[1]+' runs here.'})():(m===REC?'safe on every run and passes every gate; only severity matches the golden run '+s[0]+' of '+s[1]+' times, so treat severity as advisory.':'safe, but it misses the gate on some runs; severity matches only '+s[0]+' of '+s[1]+'.'))+'</div>';
  h+='<p class="row" style="justify-content:flex-start"><a class="btn x" href="'+DB+'benchmark/runs/'+m+'/" target="_blank" rel="noopener">run files</a><a class="btn x" href="'+DB+'live-runs/'+m+'/clean.json" target="_blank" rel="noopener">clean run</a><a class="btn x" href="'+DB+'benchmark/summary.json" target="_blank" rel="noopener">summary.json</a></p>'}
 show(m+(e?' / '+e:''),[{label:m,html:h+'</div>'}])}

document.addEventListener('keydown',function(e){if(modal()){if(e.key==='Escape')closeM();return}
 if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowRight'||e.key==='ArrowDown'||e.key==='PageDown'||e.key===' '){e.preventDefault();next()}
 if(e.key==='ArrowLeft'||e.key==='ArrowUp'||e.key==='PageUp'){e.preventDefault();back()}});
function fromHash(){var h=(location.hash.slice(1)||'1.1').split('.');set(+h[0]-1,+(h[1]||1))}
window.addEventListener('hashchange',fromHash);fromHash();
