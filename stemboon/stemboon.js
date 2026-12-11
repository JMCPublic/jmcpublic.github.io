/* Stemboon: category filter on the home page, plus its counts for the stats page (Dec 2026).
   Counts go into the site's reach docs (all time and this month) under sb.*:
   sb.v_<page>   one view per page per device per day
   sb.c_<product> each click on a "See it on Amazon" button
   sb.k_<article>  clicks counted by article
   sb.cc_<country> visitors by country, once per device per day
   Uses the same counter as the games (window.tmgReach.bump), so the owner's own devices and Claude's test browser are never counted. */
(()=>{
const ls=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};
const page=document.body.dataset.page||'home';
// category chips
document.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{const c=b.dataset.c;
  document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===b));
  document.querySelectorAll('.grid .card').forEach(a=>{a.hidden=!(c==='All'||a.dataset.c===c)})}));
// counts, once reach.js is ready
const ready=new Promise(res=>{let n=0;const t=setInterval(()=>{if(window.tmgReach||++n>40){clearInterval(t);res(window.tmgReach||null)}},250)});
const day=new Date().toISOString().slice(0,10);
ready.then(r=>{if(!r)return;const f={};
  if(ls('sb-v-'+page)!==day){ls('sb-v-'+page,day);f['sb.v_'+page]=1}
  const cc=r.cc&&r.cc();if(cc&&/^[A-Z]{2}$/.test(cc)&&ls('sb-cc')!==day){ls('sb-cc',day);f['sb.cc_'+cc]=1}
  if(Object.keys(f).length)r.bump(f)});
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[data-p]');if(!a||!window.tmgReach)return;
  window.tmgReach.bump({['sb.c_'+a.dataset.p]:1,['sb.k_'+a.dataset.a]:1})},true);
})();
