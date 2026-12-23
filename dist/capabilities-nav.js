const menus=[...document.querySelectorAll('.cap-dropdown')];
const controllers=new Map();
menus.forEach(menu=>{
 const btn=menu.querySelector('.cap-trigger'),panel=menu.querySelector('.cap-list'),first=panel.querySelector('a');
 let pinned=false;
 const position=()=>{panel.style.left='0px';const rect=panel.getBoundingClientRect();const delta=rect.right>innerWidth-12?innerWidth-12-rect.right:rect.left<12?12-rect.left:0;panel.style.left=delta+'px';};
 const setOpen=v=>{if(v){for(const [other,close] of controllers)if(other!==menu)close(false);}menu.dataset.open=String(v);btn.setAttribute('aria-expanded',String(v));if(v)position();else pinned=false;};
 controllers.set(menu,setOpen);
 menu.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')setOpen(true)});
 menu.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!pinned&&!menu.contains(document.activeElement))setOpen(false)});
 menu.querySelector('.cap-title').addEventListener('click',()=>setOpen(false));
 btn.addEventListener('click',()=>{if(pinned){setOpen(false)}else{setOpen(true);pinned=true;}});
 btn.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();setOpen(true);pinned=true;first.focus()}});
 menu.addEventListener('keydown',e=>{if(e.key==='Escape'){setOpen(false);btn.focus()}});
 menu.addEventListener('focusout',e=>{if(!menu.contains(e.relatedTarget))setOpen(false)});
 document.addEventListener('pointerdown',e=>{if(!menu.contains(e.target))setOpen(false)});
 panel.addEventListener('click',e=>{if(e.target.closest('a'))setOpen(false)});
 window.addEventListener('resize',()=>{if(menu.dataset.open==='true')position()});
});