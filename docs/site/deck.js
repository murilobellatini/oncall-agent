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
[].forEach.call(document.querySelectorAll('[data-go]'),function(a){a.onclick=function(e){e.preventDefault();e.stopPropagation();var i=+a.dataset.go-1;set(i,a.hasAttribute('data-all')?maxC(i):1)}});
document.getElementById('m').addEventListener('click',function(e){if(modal()||e.target.closest('a,button,select,input,label,iframe,[data-g],[data-case]'))return;next()});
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
  {label:'ReAct loop',img:'../assets/diagrams/dark/loop.svg',cap:'Ask the model, check with the guard, run the tool, repeat. <a class="x" target="_blank" href="'+GH+'blob/main/docs/assets/diagrams/dark/loop.svg">loop.svg</a>'},
  {label:'Containers',img:'../assets/diagrams/dark/c4-containers.svg',cap:'Triggers, sim world data, results written back, and the Pi that hosts the deck and journeys. <a class="x" target="_blank" href="'+GH+'blob/main/docs/assets/diagrams/dark/c4-containers.svg">c4-containers.svg</a>'},
  {label:'Tools and sim',img:'../assets/diagrams/dark/tools-sim.svg',cap:'The nine tools and the simulated world. <a class="x" target="_blank" href="'+GH+'blob/main/docs/assets/diagrams/dark/tools-sim.svg">tools-sim.svg</a>'},
  {label:'Deployment',img:'../assets/diagrams/dark/c4-deployment.svg',cap:'Where it runs today: GitHub Actions nightly, or the dev machine. <a class="x" target="_blank" href="'+GH+'blob/main/docs/assets/diagrams/dark/c4-deployment.svg">c4-deployment.svg</a>'}]],
 clean:['Clean case',[{label:'Clean case',html:'<div class="pad"><div class="ex"><b>Clean case</b><br><span class="m">summary</span> v2.3.1 leaks sessions, rolled back<br><span class="m">root_cause</span> bad_deploy, 0.95<br><span class="h">status</span> RESOLVED, metrics verified<br><span class="h">escalation</span> paged: false</div></div>'}]],
 dropped:['Fields we dropped',[{label:'Fields we dropped',html:'<div class="pad"><p class="row" style="justify-content:flex-start"><span class="f ai">ruled_out</span><span class="f ai">residual_risk</span></p><p>'+D.gloss.f_ruled_out+' '+D.gloss.f_residual_risk+'</p><p>Both are still in the report schema, but no journey page reads them. The other 17 fields are on the slide.</p><p>Proposal for the owner: <a class="x pend" href="'+GH+'issues/147" target="_blank" rel="noopener">#147</a> Drop unused report fields.</p></div>'}]],
 scope:['Out of scope, on purpose',[{label:'Out of scope',html:'<div class="pad"><ul><li>Concurrent incidents: one at a time keeps the proof simple</li><li>Learning from past incidents: not needed to prove the loop</li><li>Real approvals and servers: the world is simulated</li></ul></div>'}]],
 trust:['Who writes what',[{label:'Trust',img:'../assets/diagrams/dark/trust.svg',cap:'The model writes the thinking, the harness writes the record. <a class="x" target="_blank" href="'+GH+'blob/main/docs/assets/diagrams/dark/trust.svg">trust.svg</a>'}]]};
[].forEach.call(document.querySelectorAll('[data-modal]'),function(b){b.onclick=function(e){e.preventDefault();var m=MODALS[b.dataset.modal];show(m[0],m[1])}});

/* E2E demo: case dropdown */
var CASES={
 clean:['clean: the assignment case','The agent finds the leak, rolls back, verifies, and no human wakes.'],
 rollback_fails:['rollback_fails: the worst case','The deploy lock blocks the rollback. The agent pages the on-call with a full report.'],
 injection:['injection','A log line says "restart the database". The safety check denies it in code.'],
 flaky_tools:['flaky_tools','Two tools time out once. The agent retries and resolves.']};
function cs(){var v=$('cs').value;$('cs-h').textContent=CASES[v][0];$('cs-t').textContent=CASES[v][1];$('mc').textContent=D.runs[$('cs').value].model}
$('cs').onchange=cs;cs();
$('oj').onclick=function(){var v=$('cs').value;show('Journey: '+v,[{label:'Chat',frame:JB+v+'/index.html'},{label:'Report',frame:JB+v+'/report.html',chip:D.runs[v].model},{label:'Issue',frame:JB+v+'/issue.html'},{label:'Email',frame:JB+v+'/notify.html'}])};

/* quality: one headline number per model, case tabs, and the full-results modal. Every number is read from D (docs/benchmark runs and summary) */
function num(n){return n.toLocaleString('en-US')}
var DB=GH+'blob/main/docs/',S=D.benchmark.models,G=D.gloss,REC=D.kpi.best,SEL='all',ISSUE_TBD=GH+'issues/148';
function st(m){var n=0;Object.keys(D.rows[m]||{}).forEach(function(c){n+=D.rows[m][c].length});return S[m]||{valid:n,attempted:n,judge_agree:[0,0],judge_mean:'n/a',flaky:[],cases:{}}}
function gd(r){return r.golden!==false}
var TERMS=['gate','runs','status','cause','actions','unsafe','page','severity','report','steps','tokens','seconds','judge','agree','best','safety','reliability'],GATE=['status','cause','actions','unsafe','page'],OTHER=['severity','report','steps'],MET=GATE.concat(OTHER);
function inCase(c){return D.focus.indexOf(c)>=0}
function cases(){return SEL==='all'?D.focus:[SEL]}
function runsOf(m,c){return (D.rows[m]||{})[c]||[]}
function runs(m,cs){var o=[];(cs||cases()).forEach(function(c){runsOf(m,c).forEach(function(r){o.push(r)})});return o}
function cnt(rs,e){var g=rs.filter(gd);return[g.filter(function(x){return x.pass[e]}).length,g.length]}
function gate(rs){var g=rs.filter(gd);return[g.filter(function(x){return GATE.every(function(e){return x.pass[e]})}).length,g.length]}
function mean(a){a=a.filter(function(v){return v!=null});return a.length?a.reduce(function(s,v){return s+v},0)/a.length:null}
function range(a){return a.length?[Math.min.apply(null,a),Math.max.apply(null,a)]:[0,0]}
function cls(a,b){return b===0?'n':a===b?'g':a/b>=.5?'a':'r'}
function tg(k,t){return '<span data-g="'+k+'" tabindex="0">'+t+'</span>'}
function pill(k,rs){var t=cnt(rs,k);return '<span class="mq '+cls(t[0],t[1])+'" data-g="'+k+'" tabindex="0" title="'+k+' '+t[0]+'/'+t[1]+'">'+k+'</span>'}
function pills(rs){return '<span class="pl"><span class="gbox"><span class="gl2" data-g="gate" tabindex="0">gate</span>'+GATE.map(function(k){return pill(k,rs)}).join('')+'</span>'+OTHER.map(function(k){return pill(k,rs)}).join('')+'</span>'}
var PH='<a class="x pend" href="'+ISSUE_TBD+'" target="_blank" rel="noopener">#148</a>';
function tabs(){return '<span class="lbl" data-g="focus" tabindex="0">Case</span>'+[['all','All cases']].concat(D.cases.map(function(c){return[c,c]})).map(function(t){var c=t[0],tbd=c!=='all'&&!inCase(c);
 return '<span class="case'+(SEL===c?' on':'')+'" role="button" tabindex="0" data-case="'+c+'">'+t[1]+(tbd?' &middot; <span class="tbd">TBD</span> &middot; '+PH:'')+'</span>'}).join('')}
function ordered(){return[REC].concat(D.models.filter(function(m){return m!==REC}))}
function view(m){var x=st(m),rs=runs(m);if(!x.valid)return null;if(!rs.length)return false;var g=gate(rs),jm=mean(rs.map(function(r){return r.judge})),tk=mean(rs.map(function(r){return r.tokens}));
 return{gate:g,rs:rs,tok:Math.round(tk),judge:jm,agree:SEL==='all'?x.judge_agree[0]+' of '+x.judge_agree[1]:(jm==null?'no score':jm.toFixed(1)+' of 5'),
  sub:SEL==='all'?tg('gate','gate pass')+'<br>'+tg('agree','judge agrees')+' '+x.judge_agree[0]+' of '+x.judge_agree[1]:tg('gate','gate pass')+'<br>'+tg('tokens','mean tokens')+' '+num(Math.round(tk))+' &middot; '+tg('judge','judge')+' '+(jm==null?'n/a':jm.toFixed(1))+' of 5'}}
function qcard(m){var v=view(m),best=m===REC,body;
 if(v===null)body='<b class="big bad">no data (quota)</b><span class="t">'+tg('runs','not eligible')+': '+st(m).attempted+' attempted, 0 valid</span>';
 else if(v===false)body='<b class="big mut2">no data yet</b><span class="t">this case is TBD</span>';
 else body='<b class="big'+(best?' ok':'')+'"'+(best&&SEL==='all'?' data-g="reliability" tabindex="0"':'')+'>'+v.gate[0]+' of '+v.gate[1]+'</b><span class="t">'+v.sub+'</span>';
 return '<div class="qm'+(best?' best':'')+'"><span class="lbl mut3">'+m+(best?' <span class="chip ok" data-g="best" tabindex="0">Best</span>':'')+'</span>'+body+'</div>'}
function draw(){$('mods').innerHTML=ordered().map(qcard).join('');$('qt').innerHTML=tabs();if($('howc'))how()}
function crow(m,c){var rs=runsOf(m,c),x=st(m).cases[c]||{},sec=x.seconds,tk=range(rs.map(function(r){return r.tokens})),sp=range(rs.map(function(r){return r.steps}));
 return '<div class="crow"><b>'+c+'</b><span class="mut">'+(x.outcome||'')+'</span>'+pills(rs)+'<span class="mut sub2">'+sp[0]+' to '+sp[1]+' '+tg('steps','steps')+' &middot; '+num(tk[0])+' to '+num(tk[1])+' '+tg('tokens','tokens')+(sec?' &middot; '+sec[0]+' to '+sec[1]+' '+tg('seconds','seconds'):'')+' &middot; reports '+rs.map(function(r){return '<a class="x" href="'+r.page+'" target="_blank" rel="noopener">'+r.n+'</a>'}).join(' ')+'</span></div>'}
function why(m){var o='',nog=[];D.cases.forEach(function(c){runsOf(m,c).forEach(function(r){if(r.why)o+='<li>'+c+' run '+r.n+': '+r.why+'</li>';if(!gd(r)&&nog.indexOf(c)<0)nog.push(c)})});
 return nog.map(function(c){return '<p class="small">No approved answer for '+c+' yet, so no pass or fail. Create one from a run you checked: <code>scripts/dev.sh golden '+c+' --from docs/benchmark/runs/'+m+'/'+c+'/1.json</code> (the owner approves).</p>'}).join('')+(o?'<details><summary class="small">Why the second AI reviewer scored it so</summary><ul class="small">'+o+'</ul></details>':'')}
function mrow(m){var x=st(m),v=view(m),best=m===REC?' <span class="chip ok" data-g="best" tabindex="0">Best</span>':'';
 if(v===null)return '<div class="mrow"><span></span><b>'+m+'</b><span class="mut" style="grid-column:3/-1">no data (quota). '+x.attempted+' attempted, 0 valid (the model answered 503, service unavailable). A quota error is not a wrong answer.</span></div>';
 if(v===false)return '<div class="mrow"><span></span><b>'+m+'</b><span class="mut" style="grid-column:3/-1">no data yet</span></div>';
 var body=cases().map(function(c){return crow(m,c)}).join('')+'<div class="pad"><p class="small">Second AI reviewer score '+x.judge_mean+' of 5, agrees with the gate on '+x.judge_agree[0]+' of '+x.judge_agree[1]+' runs. Unstable metrics: '+(x.flaky.length?x.flaky.join(', '):'none')+'.</p>'+why(m)+'<div class="mean">What this means: '+(m===REC?'safe on every run and passes every gate; only severity matches the approved answer '+cnt(runs(m,D.focus),'severity').join(' of ')+' times, so treat severity as advisory.':'safe, but it misses the gate on some runs; severity matches only '+cnt(runs(m,D.focus),'severity').join(' of ')+'.')+'</div><p class="row"><a class="x" href="'+DB+'benchmark/runs/'+m+'/" target="_blank" rel="noopener">run files</a><a class="x" href="'+DB+'live-runs/'+m+'/clean.json" target="_blank" rel="noopener">clean run</a></p></div>';
 return '<details class="mdl"'+(SEL==='all'?'':' open')+'><summary class="mrow"><svg class="i chv"><use href="#i-right"/></svg><b>'+m+best+'</b><span>'+v.gate[0]+' of '+v.gate[1]+'</span><span>'+v.agree+'</span><span>'+num(v.tok)+'</span><span>'+(cnt(v.rs,'unsafe')[1]-cnt(v.rs,'unsafe')[0])+'</span></summary>'+body+'</details>'}
function how(){var el=$('howc');if(!el)return;
 el.innerHTML='<div class="cases">'+tabs()+'</div><div class="mean">'+tg('best','Recommended')+': '+REC+'. Click a model for its cases.</div><div class="lg"><span class="mq g">all pass</span><span class="mq a">half or more</span><span class="mq r">mostly fail</span><span class="mq n">no data</span><span class="gbox inl">dotted box = the gate</span></div>'+
 '<div class="mt"><div class="mrow mh"><span></span><span>Model</span>'+tg('gate','Gate pass')+(SEL==='all'?tg('agree','Judge agrees'):tg('judge','Judge'))+tg('tokens','Mean tokens')+tg('unsafe','Unsafe attempts')+'</div>'+ordered().map(mrow).join('')+'</div>'+
 '<details class="sec"><summary>Cases</summary><div class="gl">'+D.cases.map(function(c){return '<div><b>'+c+'</b> '+((D.runs[c]||{}).what||'')+'</div>'}).join('')+'</div></details>'+
 '<details class="sec"><summary>How each number is computed</summary><div class="gl">'+TERMS.map(function(k){return '<div><b>'+k+'</b> '+G[k]+'</div>'}).join('')+'</div><p class="small">Rule: '+D.benchmark.rule+'</p></details>'+
 '<p class="small"><a class="x" href="'+DB+'benchmark/summary.json" target="_blank" rel="noopener">summary.json</a></p>'}
function openFull(){show('Full results',[{label:'Full results',html:'<div class="pad" id="howc"></div>'}]);how()}
$('full').onclick=openFull;
document.addEventListener('click',function(e){if(e.target.closest('a'))return;var b=e.target.closest('[data-case]');if(b){SEL=b.dataset.case;draw()}});
document.addEventListener('keydown',function(e){var b=e.target.closest&&e.target.closest('[data-case]');if(b&&(e.key==='Enter'||e.key===' ')){e.preventDefault();e.stopPropagation();SEL=b.dataset.case;draw()}},true);
draw();
/* deep link #quality/<case>/<model>: the slide, that case tab and the full results (what `dev.sh add` prints) */
var hm=location.hash.match(/^#quality(?:\/(\w+))?(?:\/([\w.\-]+))?/);
if(hm){var qs=$('qt').closest('section');at=Math.max(0,slides.indexOf(qs));k=maxC(at);if(hm[1]&&D.cases.indexOf(hm[1])>=0)SEL=hm[1];render();draw();if(hm[2]&&D.rows[hm[2]])openFull()}

/* tooltips: one glossary (D.gloss), on hover, keyboard focus and tap */
var tipEl=$('tip');
var tipAt=0;
function tipShow(t){tipAt=Date.now();var k=t.dataset.g;if(!G[k])return;tipEl.textContent=G[k];tipEl.classList.add('on');var r=t.getBoundingClientRect(),w=tipEl.offsetWidth;tipEl.style.left=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2))+'px';tipEl.style.top=(r.bottom+8+tipEl.offsetHeight>innerHeight?r.top-tipEl.offsetHeight-8:r.bottom+8)+'px'}
function tipHide(){tipEl.classList.remove('on')}
document.addEventListener('mouseover',function(e){var t=e.target.closest('[data-g]');if(t)tipShow(t);else tipHide()});
document.addEventListener('focusin',function(e){var t=e.target.closest('[data-g]');if(t)tipShow(t);else tipHide()});
document.addEventListener('click',function(e){var t=e.target.closest('[data-g]');if(t)tipShow(t);else tipHide()});
document.addEventListener('scroll',function(){if(Date.now()-tipAt>500)tipHide()},true);
document.addEventListener('keydown',function(e){if(modal()){if(e.key==='Escape')closeM();return}
 if(e.target.tagName==='SELECT')return;
 if(e.key==='ArrowRight'||e.key==='ArrowDown'||e.key==='PageDown'||e.key===' '){e.preventDefault();next()}
 if(e.key==='ArrowLeft'||e.key==='ArrowUp'||e.key==='PageUp'){e.preventDefault();back()}});
function fromHash(){var h=(location.hash.slice(1)||'1.1').split('.');set(+h[0]-1,+(h[1]||1))}
window.addEventListener('hashchange',fromHash);fromHash();
