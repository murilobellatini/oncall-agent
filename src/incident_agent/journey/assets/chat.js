
const $=id=>document.getElementById(id),m=[$('m1'),$('m2'),$('m3')],lis=[...document.querySelectorAll('#m2 .chk li')],th=document.querySelector('#m2 .thread'),ed=$('ed');
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;let T=[];
function show(e){e.classList.remove('hid');e.classList.add('in')}
function reset(){T.forEach(clearTimeout);T=[];m.forEach(e=>{e.classList.add('hid');e.classList.remove('in')});lis.forEach(e=>{e.classList.add('hid');e.classList.remove('in')});th.classList.add('hid');ed.hidden=true}
function final(){m.forEach(e=>e.classList.remove('hid'));lis.forEach(e=>e.classList.remove('hid'));th.classList.remove('hid');ed.hidden=false}
function play(){reset();if(still){final();return}
 const at=(ms,f)=>T.push(setTimeout(f,ms));
 at(300,()=>show(m[0]));at(2300,()=>show(m[1]));
 lis.forEach((li,k)=>at(2900+k*650,()=>{show(li);ed.hidden=k===0}));
 const e=2900+lis.length*650;at(e,()=>th.classList.remove('hid'));at(e+1500,()=>show(m[2]))}
$('replay').onclick=play;play();
