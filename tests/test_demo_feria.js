// Ejecutar el JavaScript real de la demo con un DOM mínimo, sin navegador ni red.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const payload=html.match(/<script id="datos" type="application\/json">([\s\S]*?)<\/script>/)[1];
const scripts=[...html.matchAll(/<script id="(?:motor-vivo|interfaz)">([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const elements={};
function el(id){return elements[id]??=( {value:id==='capacidad'?'12':id==='modo'?'0':'',textContent:'',innerHTML:'',handlers:{},children:[],
 appendChild(c){this.children.push(c)},addEventListener(n,f){this.handlers[n]=f},click(){this.clicked=true},remove(){}})}
el('datos').textContent=payload;
const blobs=[];const document={getElementById:el,createElement:()=>({value:'',textContent:'',click(){}}),addEventListener(){},body:{appendChild(){}}};
const context=vm.createContext({document,console,Blob,setInterval(){},localStorage:{getItem(){return null;}},setTimeout:f=>f(),URL:{createObjectURL(b){blobs.push(b);return 'blob:test'},revokeObjectURL(){}}});
scripts.forEach(s=>vm.runInContext(s,context));
assert.equal(el('modo').value,'actual');
assert.equal(el('dia').value,vm.runInContext('FaroLive.local(Date.now()).fecha',context));
// Sin red no se inventa un pronóstico actual: se muestra el caso histórico, rotulado.
assert.match(el('aviso').textContent,/NO DISPONIBLE/);assert.match(el('aviso').textContent,/no corresponde a hoy/);
assert.match(el('stats-poisson').innerHTML,/6,34/);assert.doesNotMatch(el('tabla-poisson').innerHTML,/Lluvia 12 h/);
assert.equal(el('exportar').disabled,true);assert.equal(el('descargar-emision').disabled,true);
assert.ok(el('dia').max>=el('dia').min,'Rango de fechas imposible');
el('modo').value='0';el('modo').handlers.change();
assert.equal(el('n').textContent,12);
assert.match(el('stats-m1').innerHTML,/4,04/);
assert.match(el('stats-poisson').innerHTML,/6,34/);
assert.equal((el('tabla-poisson').innerHTML.match(/<tr>/g)||[]).length,13);
assert.equal((el('mapa-poisson').innerHTML.match(/<circle /g)||[]).length,255);
assert.match(el('aviso').textContent,/HISTÓRICA/);
assert.match(el('anual').innerHTML,/incluye cero/);
el('capacidad').value='20';el('capacidad').handlers.input();
assert.equal(el('n').textContent,20);
assert.equal((el('tabla-poisson').innerHTML.match(/<tr>/g)||[]).length,21);
el('reiniciar').onclick();assert.equal(el('n').textContent,12);
const datos=JSON.parse(payload);
assert.equal(datos.casos.length,1);
assert.equal(datos.casos[0].tipo,'historico');
assert.doesNotMatch(html,/Piloto · emisión registrada/);
assert.match(html,/no disponemos de registros completos de siniestros observados/i);
el('exportar').onclick();assert.equal(blobs.length,1);
blobs[0].text().then(csv=>{assert.equal(csv.trim().split('\n').length,25);assert.match(csv,/poisson/);console.log('Demo: modos, capacidad, reinicio, 255 puntos, cifras, observados y CSV correctos; sin navegador.');});
// Recorrido de la interfaz viva con fuentes sintéticas explícitas, sin red.
vm.runInContext(`
Date.now=()=>Date.parse('2026-12-02T12:15Z');
const ts=FaroLive.ventana('2026-12-02','ahora',Date.now());
const sello=new Date(Date.now()).toISOString();
capturaViva={completa:sello,modelo_sha256:DATA.vivo.modelo_sha256,registros:[]};
for(let i=0;i<DATA.vivo.celdas.length;i+=10){
 const celdas=DATA.vivo.celdas.slice(i,i+10);
 capturaViva.registros.push({tipo:'clima',inicio:sello,fin:sello,celdas,datos:celdas.map(c=>({latitude:c[0],longitude:c[1],utc_offset_seconds:0,hourly_units:{precipitation:'mm',time:'unixtime'},hourly:{time:ts.map(t=>t/1000),precipitation:ts.map(()=>0)}}))});
}
capturaViva.registros.push({tipo:'feriados',anio:2026,inicio:sello,fin:sello,datos:[{countryCode:'CL',date:'2026-12-08'}]});
$('dia').value='2026-12-02';$('hora').value='ahora';$('modo').value='actual';verModo();`,context);
assert.match(el('aviso').textContent,/ACTUALIZADO/);
assert.doesNotMatch(el('tabla-poisson').innerHTML,/<th>Observados<\/th>/);
assert.doesNotMatch(el('stats-poisson').innerHTML,/NaN|undefined|null/);
assert.match(el('tabla-poisson').innerHTML,/Lluvia 12 h/);
assert.equal((el('mapa-poisson').innerHTML.match(/<circle /g)||[]).length,255);
assert.equal(el('descargar-emision').disabled,false);
el('descargar-emision').onclick();assert.equal(blobs.length,2);
blobs[1].text().then(s=>{const e=JSON.parse(s);assert.equal(e.seleccion.tramos.length,255);assert.ok(e.captura.registros.length>1);});
const seco=el('stats-poisson').innerHTML;
vm.runInContext("capturaViva.registros.filter(r=>r.tipo==='clima').forEach(r=>r.datos.forEach(v=>v.hourly.precipitation.fill(1)));calcularVivo();",context);
assert.notEqual(el('stats-poisson').innerHTML,seco);
vm.runInContext("capturaViva.registros[0].datos[0].hourly.precipitation[0]=null;calcularVivo();",context);
assert.doesNotMatch(el('tabla-poisson').innerHTML,/Lluvia 12 h/);assert.match(el('aviso').textContent,/NO DISPONIBLE/);assert.equal(el('descargar-emision').disabled,true);
assert.match(el('conexion').textContent,/Falta lluvia/);
el('modo').value='0';el('modo').handlers.change();
assert.match(el('stats-poisson').innerHTML,/6,34/); // El archivo sigue disponible tras un fallo vivo.
console.log('Interfaz viva: fecha, cálculo, lluvia, exportación y retirada de resultados inválidos correctos.');
