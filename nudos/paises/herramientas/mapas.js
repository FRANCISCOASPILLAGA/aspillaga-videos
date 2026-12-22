// Exporta polígonos (lon/lat) de world-atlas 50m dentro de una caja: node mapas.js lonmin latmin lonmax latmax salida.json
const topo=require('./node_modules/world-atlas/countries-50m.json');
const {feature}=require('topojson-client');
const [a,b,c,d,out]=process.argv.slice(2); const box=[+a,+b,+c,+d];
const fc=feature(topo,topo.objects.countries);
const res=[];
for(const f of fc.features){
  const g=f.geometry; if(!g) continue;
  const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
  const keep=[];
  for(const p of polys){ const ring=p[0];
    if(ring.some(([x,y])=>x>=box[0]&&x<=box[2]&&y>=box[1]&&y<=box[3])) keep.push(ring); }
  if(keep.length) res.push({id:f.id,name:f.properties.name,rings:keep});
}
require('fs').writeFileSync(out,JSON.stringify(res));
console.log(out,res.length,'países:',res.map(r=>r.name).join(', '));
