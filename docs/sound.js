const $=id=>document.getElementById(id);
const ic=(n,c)=>`<svg class="i ${c||''}"><use href="#i-${n}"/></svg>`;
/* ---------- sound: synthesized AI / sci-fi effects, off by default ---------- */
const Snd={on:true,ctx:null,bus:null,
  init(){try{if(!this.ctx){const C=window.AudioContext||window.webkitAudioContext;if(!C)return;const c=this.ctx=new C();
      const out=this.bus=c.createGain();out.gain.value=.9;out.connect(c.destination);
      const d=c.createDelay(.8);d.delayTime.value=.21;const fb=c.createGain();fb.gain.value=.4;const wet=c.createGain();wet.gain.value=.5;
      out.connect(d);d.connect(fb);fb.connect(d);d.connect(wet);wet.connect(c.destination)}
    if(this.ctx.state==='suspended')this.ctx.resume()}catch(e){}},
  tone(f,d,type,v,t0,to){if(!this.ctx)return;const c=this.ctx,o=c.createOscillator(),g=c.createGain(),t=c.currentTime+(t0||0);
    o.type=type||'sine';o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+d);
    g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v||.05,t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+d);
    o.connect(g).connect(this.bus);o.start(t);o.stop(t+d+.03)},
  fm(f,mod,idx,d,v,t0){if(!this.ctx)return;const c=this.ctx,t=c.currentTime+(t0||0),car=c.createOscillator(),m=c.createOscillator(),mg=c.createGain(),g=c.createGain();
    car.frequency.value=f;m.frequency.value=mod;mg.gain.setValueAtTime(idx,t);mg.gain.exponentialRampToValueAtTime(1,t+d);m.connect(mg).connect(car.frequency);
    g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.02);g.gain.exponentialRampToValueAtTime(.0001,t+d);
    car.connect(g).connect(this.bus);car.start(t);m.start(t);car.stop(t+d+.03);m.stop(t+d+.03)},
  warp(){if(!this.ctx)return;const c=this.ctx,t=c.currentTime,o=c.createOscillator(),lfo=c.createOscillator(),rm=c.createGain(),lg=c.createGain(),lp=c.createBiquadFilter(),env=c.createGain();
    o.type='sawtooth';o.frequency.setValueAtTime(90,t);o.frequency.exponentialRampToValueAtTime(1500,t+.55);
    lfo.frequency.setValueAtTime(26,t);lfo.frequency.exponentialRampToValueAtTime(210,t+.55);rm.gain.value=0;lg.gain.value=.55;lfo.connect(lg).connect(rm.gain);
    lp.type='lowpass';lp.Q.value=6;lp.frequency.setValueAtTime(400,t);lp.frequency.exponentialRampToValueAtTime(7000,t+.55);
    env.gain.setValueAtTime(.0001,t);env.gain.exponentialRampToValueAtTime(.1,t+.1);env.gain.exponentialRampToValueAtTime(.0001,t+.7);
    o.connect(rm);rm.connect(lp).connect(env).connect(this.bus);o.start(t);lfo.start(t);o.stop(t+.75);lfo.stop(t+.75);
    [1568,2093,2637,3136].forEach((f,i)=>this.tone(f*(i%2?1.012:.988),.06,'sine',.03,.14+i*.07));this.tone(64,.5,'sine',.08,0,40)},
  play(n,arg){if(!this.on||!this.ctx)return;
    if(n==='tick')this.tone(1320,.04,'sine',.02);
    else if(n==='mode'){const f={investigate:660,act:440,verify:880,report:523,alert:300,block:200}[arg]||600;this.fm(f,f*1.5,260,.28,.05);this.tone(f*2,.08,'sine',.02,.1)}
    else if(n==='go'){this.fm(392,588,200,.25,.05);this.fm(523,785,200,.25,.045,.1)}
    else if(n==='ok'){[523,659,784,1047,1319].forEach((f,i)=>this.fm(f,f*2,80,.35,.04,i*.08))}
    else if(n==='deny'){this.fm(150,75,500,.4,.06);this.tone(120,.35,'sawtooth',.03,0,60)}
    else if(n==='warn'){this.fm(660,330,150,.2,.04);this.fm(494,247,150,.3,.04,.14)}
    else if(n==='scroll'){this.tone(1760,.05,'sine',.011);this.tone(2349,.06,'sine',.007,.05)}
    else if(n==='warp')this.warp();
    else if(n==='on'){this.fm(880,1320,220,.3,.05);this.tone(1760,.12,'sine',.03,.12)}}};
function setSound(on){Snd.on=on;if(on)Snd.init();
  const a=$('snd'),b=$('snd2');[a,b].forEach(x=>{x.setAttribute('aria-pressed',on);x.querySelector('svg use').setAttribute('href',on?'#i-vol':'#i-mute')});
  a.querySelector('span').textContent=on?'Sound on':'Sound off';b.querySelector('span').textContent=on?'Sound on':'Sound off';
  if(on)Snd.play('on')}
$('snd').onclick=$('snd2').onclick=()=>setSound(!Snd.on);
['pointerdown','keydown','touchend'].forEach(ev=>addEventListener(ev,()=>{if(Snd.on)Snd.init()},{once:true,passive:true}));

