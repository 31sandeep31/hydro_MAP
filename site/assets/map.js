/* Interactive map page */
(async function(){
  const [projects,prov,dist]=await Promise.all([loadJSON('data/projects.json'),loadJSON('data/provinces.json'),loadJSON('data/districts.json')]);
  const $=id=>document.getElementById(id);

  const bm=hnBasemaps();
  const map=L.map('map',{layers:[bm.initial],zoomControl:true,zoomSnap:.25}).setView([28.3,84.1],7);
  map.fitBounds([[26.3,80.0],[30.5,88.3]],{padding:[4,4]});
  L.control.layers(bm.all,null,{collapsed:true}).addTo(map);
  L.control.scale({imperial:false}).addTo(map);

  const provLayer=L.geoJSON(prov,{style:{color:'#0b6e8a',weight:2,fill:false,opacity:.8},
    onEachFeature:(f,l)=>l.bindTooltip(f.properties.label,{sticky:true})}).addTo(map);
  const distLayer=L.geoJSON(dist,{style:{color:'#6b7a86',weight:1,fillOpacity:0,opacity:.7},
    onEachFeature:(f,l)=>{l.bindTooltip(f.properties.name+' District',{sticky:true});
      l.on('click',()=>{$('f-district').value=f.properties.name;$('f-district').dispatchEvent(new Event('input'))})}});
  const areaLayer=L.layerGroup();
  const pts=L.layerGroup().addTo(map);

  const mapped=projects.filter(p=>p.lat!=null);
  const radius=mw=>Math.min(16,4+Math.sqrt(mw||0)*0.85);
  const popup=p=>`<strong>${esc(p.name)}</strong><br><span class="badge" style="--c:${SCOL[p.status]}">${esc(p.status)}</span><br>
    <b>${fmtMW(p.mw)} MW</b>${p.river?' · '+esc(p.river):''}<br>${esc(p.districts.join(', ')||'District n/a')}${p.province?', '+esc(p.province):''}<br>
    <a href="${projURL(p)}">Full project details &rarr;</a>`;
  const marks=new Map(),areas=new Map();
  mapped.forEach(p=>{
    const m=L.circleMarker([p.lat,p.lon],{radius:radius(p.mw),color:'#fff',weight:1,fillColor:SCOL[p.status],fillOpacity:.88}).bindPopup(popup(p));
    m.bindTooltip(`${p.name} · ${fmtMW(p.mw)} MW`);
    marks.set(p.id,m);
    if(p.bbox)areas.set(p.id,L.rectangle([[p.bbox[0],p.bbox[1]],[p.bbox[2],p.bbox[3]]],{color:SCOL[p.status],weight:1,fillOpacity:.15}));
  });

  /* legend with status checkboxes */
  const counts={};projects.forEach(p=>counts[p.status]=(counts[p.status]||0)+1);
  const active=new Set(STATUS.map(s=>s.k));
  $('legend').innerHTML=STATUS.map(s=>`<label><input type="checkbox" data-k="${esc(s.k)}" checked><span class="dot" style="--c:${s.c}"></span>${esc(s.k)} <small class="note">(${counts[s.k]||0})</small></label>`).join('');
  const F=initFilters(projects,render,{checks:true,onReset:()=>{active.clear();STATUS.forEach(s=>active.add(s.k));
    $('legend').querySelectorAll('input').forEach(i=>i.checked=true)}});
  if(F.initialStatus.length){active.clear();F.initialStatus.forEach(k=>active.add(k));
    $('legend').querySelectorAll('input').forEach(i=>i.checked=active.has(i.dataset.k))}
  $('legend').addEventListener('change',e=>{e.target.checked?active.add(e.target.dataset.k):active.delete(e.target.dataset.k);F.fire()});

  /* layer toggles */
  $('t-dist').onchange=e=>e.target.checked?distLayer.addTo(map):map.removeLayer(distLayer);
  $('t-area').onchange=e=>{e.target.checked?areaLayer.addTo(map):map.removeLayer(areaLayer)};
  $('t-prov').onchange=e=>e.target.checked?provLayer.addTo(map):map.removeLayer(provLayer);

  let first=true;
  function render(f){
    f=Object.assign({},f,{status:[...active]});
    const res=projects.filter(p=>matches(p,f));
    pts.clearLayers();areaLayer.clearLayers();
    const shown=res.filter(p=>marks.has(p.id)).sort((a,b)=>b.mw-a.mw);
    // draw small on top of big so large circles don't hide them
    [...shown].reverse().forEach(p=>{pts.addLayer(marks.get(p.id));if(areas.has(p.id))areaLayer.addLayer(areas.get(p.id))});
    const mw=res.reduce((s,p)=>s+(p.mw||0),0);
    $('summary').innerHTML=`<b>${res.length}</b> projects · <b>${fmtMW(mw)} MW</b>${shown.length<res.length?`<br><span class="note">${res.length-shown.length} without coordinates are not on the map</span>`:''}`;
    $('list').innerHTML=res.slice().sort((a,b)=>b.mw-a.mw).slice(0,60).map(p=>`<li data-id="${p.id}"><span class="dot" style="--c:${SCOL[p.status]}"></span><b>${esc(p.name)}</b><br><small>${fmtMW(p.mw)} MW · ${esc(p.districts[0]||'')}</small></li>`).join('')
      +(res.length>60?`<li class="note">Showing the 60 largest. <a href="${BASE}projects.html">Open the full table</a></li>`:'');
    const filtered=res.length<projects.length;
    if(!first&&filtered&&shown.length)map.fitBounds(L.featureGroup(shown.map(p=>marks.get(p.id))).getBounds().pad(.2),{maxZoom:11});
    first=false;
  }
  $('list').addEventListener('click',e=>{const li=e.target.closest('li[data-id]');if(!li)return;
    const m=marks.get(+li.dataset.id);if(m){map.flyTo(m.getLatLng(),11);m.openPopup()}});
  const ft=$('ftoggle');
  if(ft)ft.onclick=()=>{const o=$('fbody').classList.toggle('open');ft.setAttribute('aria-expanded',o)};
  F.fire();
})().catch(e=>{document.getElementById('map').innerHTML='<p style="padding:20px">Could not load map data ('+e.message+'). Try a hard refresh (Ctrl+F5). If it persists, the data files may be missing from the deployment.</p>'});
