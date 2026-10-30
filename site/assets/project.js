/* Project detail page mini-map. Expects window.HN_PROJECT = {lat,lon,bbox,status,districts,name} */
(async function(){
  const p=window.HN_PROJECT;if(!p||p.lat==null)return;
  const map=L.map('pmap').setView([p.lat,p.lon],11);
  const bm=hnBasemaps();bm.initial.addTo(map);L.control.layers(bm.all).addTo(map);
  const col=SCOL[p.status]||'#0b6e8a';
  if(p.bbox){const r=L.rectangle([[p.bbox[0],p.bbox[1]],[p.bbox[2],p.bbox[3]]],{color:col,weight:2,fillOpacity:.12}).addTo(map).bindTooltip('Licence area (bounding box from DoED coordinates)');
    map.fitBounds(r.getBounds().pad(.6),{maxZoom:13})}
  L.circleMarker([p.lat,p.lon],{radius:8,color:'#fff',weight:2,fillColor:col,fillOpacity:1}).addTo(map).bindTooltip(p.name);
  try{const d=await loadJSON('data/districts.json');
    L.geoJSON(d,{filter:f=>p.districts.includes(f.properties.name),style:{color:'#6b7a86',weight:2,dashArray:'5 4',fill:false}}).addTo(map)}catch(e){}
})();
