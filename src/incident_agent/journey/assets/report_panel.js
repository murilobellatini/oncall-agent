const panel=document.getElementById('panel'),scrim=document.getElementById('scrim');let last=null;
function open(k,el){last=el||last;document.getElementById('pbody').innerHTML=P[k].html;document.getElementById('purl').textContent=P[k].url;panel.classList.add('on');scrim.classList.add('on');document.getElementById('close').focus()}
function close(){panel.classList.remove('on');scrim.classList.remove('on');last&&last.focus()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-open]');if(b)open(b.dataset.open,b.closest('#panel')?last:b)});
document.getElementById('close').onclick=close;scrim.onclick=close;
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.classList.contains('on'))close()});
