const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const d=JSON.parse(fs.readFileSync(0,'utf8'));
const ctx=vm.createContext({Intl,Date,URLSearchParams,AbortController,setTimeout,clearTimeout});
vm.runInContext(fs.readFileSync('codigo/visualizacion/piloto_vivo.js','utf8')+'\nglobalThis.motor=FaroLive;',ctx);
const F=ctx.motor,copy=x=>JSON.parse(JSON.stringify(x));
const c=F.calcular(d.cfg,d.captura,'2026-12-02','ahora',d.ahora);
assert.equal(c.tramos.length,255);assert.equal(c.horas.length,12);
c.tramos.forEach((r,i)=>assert.ok(Math.abs(r.esperados_poisson-d.esperados[i])<1e-11));
c.horas.forEach((r,i)=>assert.ok(Math.abs(r.esperados_poisson-d.horas[i])<1e-11));
assert.ok(c.tramos.every(r=>r.observados===null));
// Un cambio real de lluvia cambia los conteos del modelo fijo, sin reentrenar.
const seca=copy(d.captura);seca.registros.filter(r=>r.tipo==='clima').forEach(r=>r.datos.forEach(v=>v.hourly.precipitation.fill(0)));
const cs=F.calcular(d.cfg,seca,'2026-12-02','ahora',d.ahora);
assert.ok(c.tramos.some((r,i)=>Math.abs(r.esperados_poisson-cs.tramos[i].esperados_poisson)>1e-8));
for(const mutar of [
  v=>{v.registros[0].datos[0].hourly.precipitation[0]=null;},
  v=>{v.registros[0].datos[0].hourly_units.precipitation='inch';},
  v=>{v.registros[0].datos[0].hourly.time[1]=v.registros[0].datos[0].hourly.time[0];},
  v=>{v.registros[0].datos[0].latitude=0;},
  v=>{v.registros[0].datos.pop();},
  v=>{v.registros[0].inicio='2026-12-02T00:00Z';},
  v=>{v.registros[0].fin='2026-12-02T13:00Z';},
  v=>{v.registros=v.registros.filter(r=>r.tipo!=='feriados');},
]) {const v=copy(d.captura);mutar(v);assert.throws(()=>F.calcular(d.cfg,v,'2026-12-02','ahora',d.ahora));}
assert.throws(()=>F.ventana('2026-12-02','8',d.ahora),/futura/);
assert.equal(F.ventana('2026-12-03','12',d.ahora).length,12);
const cf=copy(d.cfg);cf.calendario['2026-12-06']='no';
assert.throws(()=>F.posiciones(cf,d.captura,[Date.parse('2026-12-06T12:00Z')]),/feriado/);
assert.throws(()=>F.posiciones(d.cfg,d.captura,[Date.parse('2026-12-10T12:00Z')]),/calendario revisado/);
// Hora de Chile aunque el visitante tenga otra zona; 12 horas reales en DST.
assert.equal(F.local(Date.parse('2026-12-03T01:00Z')).fecha,'2026-12-02');
const dst=F.ventana('2026-09-05','ahora',Date.parse('2026-09-06T03:30Z'));
assert.equal(dst[11]-dst[0],11*3600000);
assert.throws(()=>F.ventana('2026-09-06','0',Date.parse('2026-09-06T01:00Z')),/inexistente/);
(async()=>{
 await assert.rejects(()=>F.descargar(d.cfg,async()=>({ok:false,status:429}),()=>d.ahora),/429/);
 let llamadas=0;
 const fetcher=async url=>{llamadas++;const r=d.captura.registros[llamadas-1];return {ok:true,json:async()=>r.datos};};
 const capturada=await F.descargar(d.cfg,fetcher,()=>d.ahora);
 assert.equal(capturada.registros.length,d.captura.registros.length);
 assert.equal(F.calcular(d.cfg,capturada,'2026-12-02','ahora',d.ahora).tramos.length,255);
 console.log('Motor vivo: equivalencia Python, lluvia, calendario, fechas, DST, faltantes y fallos de red correctos.');
})().catch(e=>{console.error(e);process.exitCode=1;});
