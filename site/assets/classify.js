/* Classification page: group projects by several dimensions, stacked by status */
(async function(){
  const P=await loadJSON('data/projects.json');
  const $=id=>document.getElementById(id);
  const DIMS=[
    {id:'status',t:'Status',key:p=>p.status,param:'status',order:STATUS.map(s=>s.k),
     note:'Licensing stage as published by the Department of Electricity Development (DoED).'},
    {id:'class',t:'Capacity class',key:p=>p.class,param:'class',order:CLASSES,
     note:'Micro/Mini &lt;1 MW · Small 1–10 MW · Medium 10–50 MW · Large 50–100 MW · Major 100–500 MW · Mega 500+ MW. Thresholds are this site\'s own grouping.'},
    {id:'province',t:'Province',key:p=>p.province||'(unlocated)',param:'province',order:PROVINCES,
     note:'Province of the first district listed by DoED (Survey Department boundaries).'},
    {id:'district',t:'District',key:p=>p.district||'(unlocated)',param:'district',top:25,note:'Top 25 districts by project count.'},
    {id:'river',t:'River',key:p=>p.river||'(unspecified)',param:'river',top:25,note:'River as named in the DoED list; spellings are not merged, so a river may appear under more than one name.'},
    {id:'promoter',t:'Promoter',key:p=>p.promoter||'(unspecified)',param:'promoter',top:25,note:'Licence holder / developer as listed by DoED.'},
    {id:'year',t:'Licence year (BS)',key:p=>String(p.issue_year_bs||'(unknown)'),param:'year',sortKey:true,note:'Year the licence was issued, in the Bikram Sambat calendar.'}];
  let dim=DIMS.find(d=>d.id===(qs.get('by')))||DIMS[0],metric='mw';
  $('tabs').innerHTML=DIMS.map(d=>`<button role="tab" data-id="${d.id}">${d.t}</button>`).join('');
  $('metric').addEventListener('change',e=>{metric=e.target.value;draw()});
  $('tabs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;dim=DIMS.find(d=>d.id===b.dataset.id);draw()});
  $('keyline').innerHTML=STATUS.map(s=>`<span><span class="dot" style="--c:${s.c}"></span>${esc(s.k)}</span>`).join('');
  function draw(){
    document.querySelectorAll('#tabs button').forEach(b=>b.setAttribute('aria-selected',b.dataset.id===dim.id));
    $('dimnote').innerHTML=dim.note;
    const g=new Map();
    P.forEach(p=>{const k=dim.key(p);let o=g.get(k);if(!o){o={k,n:0,mw:0,by:{}};g.set(k,o)}
      o.n++;o.mw+=p.mw||0;o.by[p.status]=(o.by[p.status]||{n:0,mw:0});o.by[p.status].n++;o.by[p.status].mw+=p.mw||0});
    let list=[...g.values()];
    if(dim.order)list.sort((a,b)=>{const x=dim.order.indexOf(a.k),y=dim.order.indexOf(b.k);return (x<0?99:x)-(y<0?99:y)});
    else if(dim.sortKey)list.sort((a,b)=>a.k.localeCompare(b.k));
    else list.sort((a,b)=>b.n-a.n);
    if(dim.top)list=list.slice(0,dim.top);
    const max=Math.max(...list.map(o=>o[metric==='mw'?'mw':'n']));
    $('bars').innerHTML=list.map(o=>{
      const tot=o[metric==='mw'?'mw':'n'];
      const segs=STATUS.map(s=>{const v=o.by[s.k];if(!v)return'';const x=metric==='mw'?v.mw:v.n;return `<i style="width:${x/max*100}%;background:${s.c}" title="${esc(s.k)}: ${metric==='mw'?fmtMW(v.mw)+' MW':v.n+' projects'}"></i>`}).join('');
      const href=`${BASE}projects.html?${dim.param}=${encodeURIComponent(o.k)}`;
      return `<a class="bar" href="${href}"><span>${esc(o.k)}</span><span class="track">${segs}</span><span class="v">${o.n} · ${fmtMW(o.mw)} MW</span></a>`}).join('');
  }
  draw();
  // cross-tab: status x province in MW
  const tb=PROVINCES.map(pr=>{const r=P.filter(p=>p.province===pr);
    return `<tr><th scope="row" style="cursor:default">${pr}</th>`+STATUS.map(s=>{const x=r.filter(p=>p.status===s.k);
      return `<td class="num"><a href="${BASE}projects.html?province=${pr}&status=${encodeURIComponent(s.k)}">${fmtMW(x.reduce((a,p)=>a+p.mw,0))}</a></td>`}).join('')+'</tr>'}).join('');
  $('xtab').innerHTML=`<thead><tr><th style="cursor:default">Province (MW)</th>${STATUS.map(s=>`<th class="num" style="cursor:default">${esc(s.k)}</th>`).join('')}</tr></thead><tbody>${tb}</tbody>`;
})().catch(e=>{document.getElementById('bars').textContent='Could not load data ('+e.message+'). Try a hard refresh (Ctrl+F5).'});
