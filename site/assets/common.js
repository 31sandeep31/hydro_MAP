/* Shared helpers for Hydro Nepal. BASE is set by each page ("" at root, "../" in p/). */
const BASE=window.HN_BASE||'';
const STATUS=[
 {k:'Operating',c:'#1a9850',d:'Generating electricity'},
 {k:'Under construction',c:'#f59e0b',d:'Construction licence issued'},
 {k:'Survey licensed',c:'#2b7bba',d:'Survey licence, feasibility stage'},
 {k:'Government studied',c:'#8e5ea2',d:'Studied by the Government of Nepal'},
 {k:'License cancelled',c:'#8b949e',d:'Licence cancelled or lapsed'}];
const SCOL=Object.fromEntries(STATUS.map(s=>[s.k,s.c]));
const CLASSES=['Micro/Mini (<1 MW)','Small (1–10 MW)','Medium (10–50 MW)','Large (50–100 MW)','Major (100–500 MW)','Mega (500+ MW)'];
const PROVINCES=['Koshi','Madhesh','Bagmati','Gandaki','Lumbini','Karnali','Sudurpashchim'];
const fmtMW=n=>n==null?'–':(n>=100?Math.round(n).toLocaleString():(+n.toFixed(2)).toString());
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const projURL=p=>`${BASE}p/${p.id}-${slug(p.name)}.html`;
const loadJSON=u=>{const d=(window.HN_DATA||{})[u];return d?Promise.resolve(d):fetch(BASE+u).then(r=>{if(!r.ok)throw new Error(u);return r.json()})};
const qs=new URLSearchParams(location.search);

/* ---- filtering ---- */
const EXTRA=['river','promoter','year'];
function matches(p,f){
  if(f.status&&f.status.length&&!f.status.includes(p.status))return false;
  if(f.cls&&p.class!==f.cls)return false;
  if(f.province&&p.province!==f.province)return false;
  if(f.district&&!p.districts.includes(f.district))return false;
  if(f.min!==undefined&&f.min!==''&&p.mw<+f.min)return false;
  if(f.max!==undefined&&f.max!==''&&p.mw>+f.max)return false;
  if(f.river&&(p.river||'(unspecified)')!==f.river)return false;
  if(f.promoter&&(p.promoter||'(unspecified)')!==f.promoter)return false;
  if(f.year&&String(p.issue_year_bs||'(unknown)')!==f.year)return false;
  if(f.q){
    const h=(p.name+' '+(p.river||'')+' '+(p.promoter||'')+' '+p.districts.join(' ')+' '+(p.place||'')+' '+(p.lic||'')).toLowerCase();
    if(!f.q.toLowerCase().split(/\s+/).every(t=>h.includes(t)))return false;
  }
  return true;
}

/* Wires the #f-* controls. opts.checks=true means status is driven externally (legend checkboxes). */
function initFilters(projects,onChange,opts){
  opts=opts||{};
  const $=id=>document.getElementById(id);
  const fill=(el,vals)=>vals.forEach(v=>el.insertAdjacentHTML('beforeend',`<option>${esc(v)}</option>`));
  fill($('f-class'),CLASSES);fill($('f-province'),PROVINCES);
  fill($('f-district'),[...new Set(projects.flatMap(p=>p.districts))].sort());
  if(!opts.checks)fill($('f-status'),STATUS.map(s=>s.k));
  const st={status:[],extra:{}};
  const map={q:'f-q',cls:'f-class',province:'f-province',district:'f-district',min:'f-min',max:'f-max'};
  const urlkey={cls:'class'};
  for(const k in map){const v=qs.get(urlkey[k]||k);if(v!==null)$(map[k]).value=v}
  if(qs.get('status')){st.status=qs.get('status').split('|');if(!opts.checks)$('f-status').value=st.status[0]}
  EXTRA.forEach(k=>{if(qs.get(k))st.extra[k]=qs.get(k)});
  const get=()=>{
    const f={status:opts.checks?st.status:($('f-status').value?[$('f-status').value]:[])};
    for(const k in map)f[k]=$(map[k]).value;
    return Object.assign(f,st.extra);
  };
  const chips=()=>{
    const c=$('f-chips');if(!c)return;c.innerHTML='';
    Object.entries(st.extra).forEach(([k,v])=>{
      const b=document.createElement('button');b.className='chip';b.textContent=`${k}: ${v} ✕`;
      b.onclick=()=>{delete st.extra[k];chips();onChange(get())};c.appendChild(b);
    });
  };
  const fire=()=>{chips();onChange(get())};
  Object.values(map).forEach(id=>$(id).addEventListener('input',fire));
  if(!opts.checks)$('f-status').addEventListener('input',fire);
  $('f-reset').addEventListener('click',()=>{
    Object.values(map).forEach(id=>$(id).value='');st.status=[];st.extra={};
    if(!opts.checks)$('f-status').value='';
    if(opts.onReset)opts.onReset();fire();
  });
  return {get,fire,setStatus(a){st.status=a;fire()},initialStatus:st.status};
}
document.querySelectorAll('.yr').forEach(e=>e.textContent=new Date().getFullYear());

(function(){const b=document.getElementById('theme');if(!b)return;
  const cur=()=>document.documentElement.dataset.theme||'dark';
  const sync=()=>{b.textContent=cur()==='dark'?'☀':'☾';b.setAttribute('aria-label','Switch to '+(cur()==='dark'?'light':'dark')+' theme')};
  b.onclick=()=>{const n=cur()==='dark'?'light':'dark';document.documentElement.dataset.theme=n;try{localStorage.setItem('theme',n)}catch(e){}sync()};sync()})();

/* Basemaps: Esri tiles need no key or Referer (works from file://). OSM's volunteer servers block requests without a Referer, so OSM is optional. */
function hnBasemaps(){
  const dark=(document.documentElement.dataset.theme||'dark')==='dark';
  const esri=(path,max,attr)=>L.tileLayer(`https://server.arcgisonline.com/ArcGIS/rest/services/${path}/MapServer/tile/{z}/{y}/{x}`,{maxZoom:19,maxNativeZoom:max,attribution:attr||'Tiles &copy; Esri'});
  const light=esri('Canvas/World_Light_Gray_Base',16),night=esri('Canvas/World_Dark_Gray_Base',16);
  const street=esri('World_Street_Map',19),topo=esri('World_Topo_Map',19),sat=esri('World_Imagery',18);
  const osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'});
  return {initial:dark?night:light,all:{'Light':light,'Dark':night,'Streets':street,'Terrain':topo,'Satellite':sat,'OpenStreetMap':osm}};
}
