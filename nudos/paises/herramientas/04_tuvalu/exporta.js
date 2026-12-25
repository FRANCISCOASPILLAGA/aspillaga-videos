const {feature}=require('topojson-client');
function exporta(file, filtro){
  const topo=require('./node_modules/world-atlas/'+file);
  const fc=feature(topo,topo.objects.countries);
  const res=[];
  for(const f of fc.features){
    const g=f.geometry; if(!g) continue;
    if(!filtro(f)) continue;
    const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
    res.push({id:f.id,name:f.properties.name,rings:polys.map(p=>p[0])});
  }
  return res;
}
const tv=exporta('countries-10m.json',f=>f.properties.name==='Tuvalu');
require('fs').writeFileSync('tuvalu_10m.json',JSON.stringify(tv));
console.log('Tuvalu:',tv.length, tv.map(n=>n.rings.length+' anillos'));
if(tv.length){ for(const r of tv[0].rings){ let xs=r.map(p=>p[0]), ys=r.map(p=>p[1]); console.log((xs.reduce((a,b)=>a+b)/xs.length).toFixed(3),(ys.reduce((a,b)=>a+b)/ys.length).toFixed(3), r.length);} }
const pac=exporta('countries-50m.json',f=>true);
const keep=[];
for(const p of pac){
  const rings=[];
  for(const r of p.rings){
    const rr=r.map(([x,y])=>[x<-20?x+360:x,y]);
    if(rr.some(([x,y])=>x>=95&&x<=300&&y>=-50&&y<=30)) rings.push(rr);
  }
  if(rings.length) keep.push({id:p.id,name:p.name,rings});
}
require('fs').writeFileSync('pacifico_50m.json',JSON.stringify(keep));
console.log('Pacífico:',keep.length, keep.map(k=>k.name).filter(n=>/Tuvalu|Australia|Peru|Fiji|Kiribati|Samoa/.test(n)).join(', '));
