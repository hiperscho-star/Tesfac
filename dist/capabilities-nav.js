document.querySelectorAll('.cap-dropdown').forEach(menu=>{
 const btn=menu.querySelector('.cap-trigger'),panel=menu.querySelector('.cap-list'),first=panel.querySelector('a');
 let pinned=false;
 const setOpen=v=>{menu.dataset.open=String(v);btn.setAttribute('aria-expanded',String(v));if(!v)pinned=false;};
 menu.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')setOpen(true)});
 menu.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!pinned&&!menu.contains(document.activeElement))setOpen(false)});
 btn.addEventListener('click',()=>{if(pinned){setOpen(false)}else{setOpen(true);pinned=true;}});
 btn.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();setOpen(true);pinned=true;first.focus()}});
 menu.addEventListener('keydown',e=>{if(e.key==='Escape'){setOpen(false);btn.focus()}});
 menu.addEventListener('focusout',e=>{if(!menu.contains(e.relatedTarget))setOpen(false)});
 document.addEventListener('pointerdown',e=>{if(!menu.contains(e.target))setOpen(false)});
 panel.addEventListener('click',e=>{if(e.target.closest('a'))setOpen(false)});
});