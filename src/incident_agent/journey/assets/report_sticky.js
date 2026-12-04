
(function(){var l=document.querySelector('details.all>.lg');if(!l)return;function f(){var t=l.getBoundingClientRect().top;l.classList.toggle('stuck',t<=0.5&&document.querySelector('details.all').open)}addEventListener('scroll',f,{passive:true});addEventListener('resize',f)})();
