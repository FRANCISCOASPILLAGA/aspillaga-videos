// Exporta polígonos (lon/lat) de world-atlas dentro de una caja: node exporta.js 10m|50m lonmin latmin lonmax latmax salida.json
const [res,a,b,c,d,out]=process.argv.slice(2);
const topo=require(`./node_modules/world-atlas/countries-${res}.json`);
const {feature}=require('topojson-client');
const box=[+a,+b,+c,+d];
const fc=feature(topo,topo.objects.countries);
const R=[];
for(const f of fc.features){
  const g=f.geometry; if(!g) continue;
  const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
  const keep=[];
  for(const p of polys){ const ring=p[0];
    if(ring.some(([x,y])=>x>=box[0]&&x<=box[2]&&y>=box[1]&&y<=box[3])) keep.push(ring); }
  if(keep.length) R.push({id:f.id,name:f.properties.name,rings:keep});
}
require('fs').writeFileSync(out,JSON.stringify(R));
console.log(out,R.length,'países:',R.map(r=>r.name+'('+r.rings.reduce((s,q)=>s+q.length,0)+')').join(', '));
