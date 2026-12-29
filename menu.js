const btn=document.querySelector('header button'),menu=document.querySelector('#menu'),toc=document.querySelector('.toc');
btn.hidden=false;
function toggle(open){btn.setAttribute('aria-expanded',open);menu.classList.toggle('open',open)}
btn.onclick=()=>toggle(!menu.classList.contains('open'));
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){
 if(menu.classList.contains('open')){toggle(false);btn.focus()}
 else if(toc?.open){toc.open=false;toc.querySelector('summary').focus()}
 }
});
document.addEventListener('click',e=>{
 if(!btn.contains(e.target))toggle(false);
 if(e.target.closest('.toc a'))toc.open=false;
});
document.addEventListener('focusin',e=>{if(!e.target.closest('header'))toggle(false)});
