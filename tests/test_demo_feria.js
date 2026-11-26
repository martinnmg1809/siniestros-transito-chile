// Ejecutar el JavaScript real de la demo con un DOM mínimo, sin navegador ni red.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const payload=html.match(/<script id="datos" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const elements={};
function el(id){return elements[id]??=( {value:id==='capacidad'?'12':id==='modo'?'0':'',textContent:'',innerHTML:'',handlers:{},children:[],
 appendChild(c){this.children.push(c)},addEventListener(n,f){this.handlers[n]=f},click(){this.clicked=true},remove(){}})}
el('datos').textContent=payload;
const blobs=[];const document={getElementById:el,createElement:()=>el('new-'+Object.keys(elements).length),body:{appendChild(){}}};
const context=vm.createContext({document,console,Blob,setTimeout:f=>f(),URL:{createObjectURL(b){blobs.push(b);return 'blob:test'},revokeObjectURL(){}}});
vm.runInContext(script,context);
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
if(datos.casos.length>1){
 el('modo').value='1';el('modo').handlers.change();
 assert.match(el('aviso').textContent,/ARCHIVADA/);
 assert.match(el('stats-poisson').innerHTML,/Tramos priorizados en esta ventana/);
 assert.doesNotMatch(el('stats-poisson').innerHTML,/pendiente/i);
 assert.match(html,/no disponemos de registros completos de siniestros observados/i);
 assert.doesNotMatch(el('tabla-poisson').innerHTML,/<th>Observados<\/th>/);
 assert.doesNotMatch(el('stats-poisson').innerHTML,/NaN|undefined|null/);
}
el('exportar').onclick();assert.equal(blobs.length,1);
blobs[0].text().then(csv=>{assert.equal(csv.trim().split('\n').length,25);assert.match(csv,/poisson/);console.log('Demo: modos, capacidad, reinicio, 255 puntos, cifras, observados y CSV correctos; sin navegador.');});
