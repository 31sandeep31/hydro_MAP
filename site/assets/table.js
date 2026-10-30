/* Project table page */
(async function(){
  const projects=await loadJSON('data/projects.json');
  const $=id=>document.getElementById(id);
  let rows=[],sortK='mw',sortDir=-1,shown=100;
  const cols=[
    {k:'name',t:'Project',f:p=>`<a href="${projURL(p)}">${esc(p.name)}</a>`},
    {k:'mw',t:'MW',num:1,f:p=>fmtMW(p.mw)},
    {k:'status',t:'Status',f:p=>`<span class="dot" style="--c:${SCOL[p.status]}"></span>${esc(p.status)}`},
    {k:'class',hm:1,t:'Class',f:p=>esc(p.class)},
    {k:'river',hm:1,t:'River',f:p=>esc(p.river||'–')},
    {k:'district',hm:1,t:'District',f:p=>esc(p.districts.join(', ')||'–')},
    {k:'province',hm:1,t:'Province',f:p=>esc(p.province||'–')},
    {k:'promoter',hm:1,t:'Promoter',f:p=>esc(p.promoter||'–')},
    {k:'issue_year_bs',hm:1,t:'Licence (BS)',f:p=>esc(p.issue_bs||'–')}];
  $('thead').innerHTML='<tr>'+cols.map(c=>`<th data-k="${c.k}" class="${c.num?'num':''} ${c.hm?'hm':''}">${c.t}</th>`).join('')+'</tr>';
  const cmp=(a,b)=>{let x=a[sortK],y=b[sortK];if(x==null)x=sortDir>0?'￿':'';if(y==null)y=sortDir>0?'￿':'';
    return (typeof x==='number'?x-y:String(x).localeCompare(String(y)))*sortDir};
  function draw(){
    rows.sort(cmp);
    $('tbody').innerHTML=rows.slice(0,shown).map(p=>'<tr>'+cols.map(c=>`<td class="${c.num?'num':''} ${c.hm?'hm':''}">${c.f(p)}</td>`).join('')+'</tr>').join('')
      ||'<tr><td colspan="4">No projects match these filters.</td></tr>';
    $('more').style.display=rows.length>shown?'':'none';
    document.querySelectorAll('th').forEach(th=>th.setAttribute('aria-sort',th.dataset.k===sortK?(sortDir>0?'ascending':'descending'):'none'));
  }
  $('thead').addEventListener('click',e=>{const th=e.target.closest('th');if(!th)return;
    sortDir=th.dataset.k===sortK?-sortDir:1;sortK=th.dataset.k;draw()});
  $('more').onclick=()=>{shown+=200;draw()};
  const F=initFilters(projects,f=>{
    rows=projects.filter(p=>matches(p,f));shown=100;
    $('count').innerHTML=`<b>${rows.length}</b> of ${projects.length} projects · <b>${fmtMW(rows.reduce((s,p)=>s+p.mw,0))} MW</b>`;draw();
  });
  if(innerWidth<=860)document.getElementById('fdet').removeAttribute('open');
  F.fire();
  $('csv').onclick=()=>{
    const h=['Name','Capacity_MW','Status','Class','River','Districts','Province','Promoter','Licence_no','Issue_date_BS','Validity_BS','COD_BS','Lat','Lon','Source'];
    const q=v=>'"'+String(v==null?'':v).replace(/"/g,'""')+'"';
    const csv=[h.join(',')].concat(rows.map(p=>[p.name,p.mw,p.status,p.class,p.river,p.districts.join('; '),p.province,p.promoter,p.lic,p.issue_bs,p.valid_bs,p.cod_bs,p.lat,p.lon,p.src].map(q).join(','))).join('\n');
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['﻿'+csv],{type:'text/csv'}));a.download='nepal-hydropower-projects.csv';a.click();
  };
})().catch(e=>{document.getElementById('count').textContent='Could not load data ('+e.message+'). Try a hard refresh (Ctrl+F5).'});
