/* Stemboon on the stats page (Dec 2026): article views, Amazon clicks by product and article, visitors by country.
   Reads sb.* from the reach docs (stats/reach all time, stats/reach-YYYY-MM this month), written by /stemboon/stemboon.js.
   Sales and commission are only in Amazon Associates (affiliate-program.amazon.co.uk). */
(()=>{const el=document.getElementById('sbCard');if(!el)return;
const P='aperture-c0961',K='AIzaSyCLMslnXssvPk7S7l_0MuajudNtHRK-VAI',B=`https://firestore.googleapis.com/v1/projects/${P}/databases/(default)/documents/stats/`;
const g=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',year:'numeric',month:'2-digit'}).formatToParts(new Date());const MONTH=g.find(x=>x.type==='year').value+'-'+g.find(x=>x.type==='month').value;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num=v=>+(v&&(v.integerValue??v.doubleValue)||0);
const sbOf=doc=>{const f=(((doc||{}).sb||{}).mapValue||{}).fields||{};const o={};for(const [k,v] of Object.entries(f))o[k]=num(v);return o};
const get=id=>fetch(B+id+'?key='+K).then(r=>r.ok?r.json():{fields:{}}).then(j=>j.fields||{}).catch(()=>({}));
let dn;try{dn=new Intl.DisplayNames(['en'],{type:'region'})}catch(e){}
const cn=c=>{try{return dn.of(c)}catch(e){return c}};const flag=c=>String.fromCodePoint(...[...c].map(x=>127397+x.charCodeAt(0)));
let D={all:{},month:{}},IX={},period='month';
const PAGES={home:'Stemboon home page',about:'About'};
function title(k){const a=IX[k.replace(/_/g,'-')];return a?a.title:(PAGES[k]||k.replace(/_/g,' '))}
const PN={};function pname(k){return PN[k]||k.replace(/_/g,' ')}
function draw(){const d=D[period];const pick=(pre)=>Object.entries(d).filter(([k])=>k.startsWith(pre)).map(([k,n])=>[k.slice(pre.length),n]).sort((a,b)=>b[1]-a[1]);
  const v=pick('v_'),c=pick('c_'),a=pick('k_'),cc=pick('cc_');const sum=x=>x.reduce((s,r)=>s+r[1],0);
  const tv=sum(v),tc=sum(c);const ka=Object.fromEntries(a);
  const btn=(p,l)=>`<button class="rbtn" data-sbp="${p}"${period===p?' style="background:var(--ink);color:#fff"':''}>${l}</button>`;
  el.innerHTML=`<div class="h2row"><h2><a href="/stemboon/">Stemboon</a></h2><small>${btn('month','This month')}${btn('all','All time')}</small></div>
  <div class="tiles"><div class="tile"><span>Page views</span><b>${tv}</b><em>once per page per device per day</em></div><div class="tile"><span>Amazon clicks</span><b>${tc}</b><em>“See it on Amazon” buttons</em></div><div class="tile"><span>Click rate</span><b>${tv?Math.round(100*tc/tv)+'%':'–'}</b><em>clicks per page view</em></div><div class="tile"><span>Countries</span><b>${cc.length}</b><em>${cc.slice(0,3).map(r=>flag(r[0])).join(' ')||'none yet'}</em></div></div>
  <p class="msgnote">Sales and commission show only in <a href="https://affiliate-program.amazon.co.uk/home" target="_blank" rel="noopener">Amazon Associates</a> (store ID twominutegame-21).</p>
  <h3 style="margin:14px 0 6px;font-size:15px">Articles</h3>${v.length?`<table class="rt"><tr><th>Page</th><th class="n">Views</th><th class="n">Amazon clicks</th></tr>${v.map(([k,n])=>`<tr><td>${esc(title(k))}</td><td class="n">${n}</td><td class="n">${ka[k]||0}</td></tr>`).join('')}</table>`:'<p class="msgnote">No views yet.</p>'}
  <h3 style="margin:14px 0 6px;font-size:15px">Products clicked</h3>${c.length?`<table class="rt"><tr><th>Product</th><th class="n">Clicks</th></tr>${c.map(([k,n])=>`<tr><td>${esc(pname(k))}</td><td class="n">${n}</td></tr>`).join('')}</table>`:'<p class="msgnote">No clicks yet.</p>'}
  ${cc.length?`<h3 style="margin:14px 0 6px;font-size:15px">Visitors by country</h3><p class="msgnote">${cc.map(([k,n])=>flag(k)+' '+esc(cn(k))+' '+n).join(' · ')}</p>`:''}`;
  el.querySelectorAll('[data-sbp]').forEach(b=>b.onclick=()=>{period=b.dataset.sbp;draw()})}
el.innerHTML='<p class="msgnote">Loading Stemboon…</p>';
Promise.all([get('reach'),get('reach-'+MONTH),fetch('/stemboon/index.json').then(r=>r.json()).catch(()=>({}))]).then(([a,m,ix])=>{
  IX=ix;for(const art of Object.values(ix))Object.assign(PN,art.picks||{});D={all:sbOf(a),month:sbOf(m)};draw()});
})();
