/* Interfaz de actualización. El modo archivado jamás se sustituye por datos vivos. */
let capturaViva=null,ocupado=false,automatico=true,ultimoIntento=0;
const claveCache='faro-pronostico-v1-'+DATA.vivo.modelo_sha256+'-'+DATA.vivo.config.meteorologia;
function limitesFecha() {
  const hoy=FaroLive.local(Date.now()).fecha,fechas=Object.keys(DATA.vivo.calendario).sort();
  const ultima=fechas[fechas.length-1],vencido=ultima<hoy;
  // Nunca un rango imposible: si el calendario venció, el máximo es hoy y el motor lo rechaza con su motivo.
  $('dia').min=hoy;$('dia').max=vencido?hoy:[ultima,FaroLive.sumarDia(hoy,5)].sort()[0];
  if(automatico)$('dia').value=hoy;
  $('cobertura').textContent='Hora de Chile · Ventanas de 12 horas · Calendario revisado hasta '+ultima+
    (vencido?' · Fechas posteriores pendientes de revisión del equipo':' · Días cercanos a feriados bloqueados');
}
function opcionesHora() {
  const anterior=$('hora').value,hoy=FaroLive.local(Date.now()).fecha,base=$('dia').value;
  $('hora').innerHTML='';
  if(base===hoy){const o=document.createElement('option');o.value='ahora';o.textContent='Próximas 12 horas';$('hora').appendChild(o);}
  for(let i=0;i<24;i++) {
    try {FaroLive.ventana(base,String(i),Date.now());}catch(_){continue;}
    const o=document.createElement('option');o.value=String(i);o.textContent=String(i).padStart(2,'0')+':00';$('hora').appendChild(o);
  }
  if([...$('hora').children].some(o=>o.value===anterior))$('hora').value=anterior;
  else $('hora').value=base===hoy?'ahora':$('hora').children[0]?.value||'';
}
function estadoVivo(texto,error=false){$('conexion').textContent=texto;$('conexion').className=error?'live-status error':'live-status';}
function calcularVivo() {
  if($('modo').value!=='actual')return;
  try {
    actual=FaroLive.calcular(DATA.vivo,capturaViva,$('dia').value,$('hora').value,Date.now());
    const lluvia=actual.tramos.reduce((s,r)=>s+r.lluvia_mm,0)/actual.tramos.length;
    $('clima-vivo').textContent='Lluvia media pronosticada: '+fmt(lluvia,2)+' mm acumulados en las 12 horas (promedio de tramos).';
    estadoVivo('Última descarga: '+fecha(capturaViva.completa)+' · Revisión automática cada 30 min.');
  } catch(e) {actual=null;$('clima-vivo').textContent='';estadoVivo(e.message,true);}
  render();
}
async function actualizarVivo() {
  if(ocupado)return;ocupado=true;ultimoIntento=Date.now();$('actualizar').disabled=true;estadoVivo('Consultando el pronóstico de lluvia…');
  try {
    const nueva=await FaroLive.descargar(DATA.vivo,fetch);
    // Validar todas las celdas y el calendario antes de reemplazar una captura válida.
    FaroLive.calcular(DATA.vivo,nueva,$('dia').value,$('hora').value,Date.now());
    capturaViva=nueva;
    try{localStorage.setItem(claveCache,JSON.stringify(nueva));}catch(_){}
    calcularVivo();
  } catch(e) {
    calcularVivo();
    estadoVivo('No se pudo actualizar. '+(actual?'Se muestra la última descarga, con su fecha. ': '')+e.message,true);
  } finally {ocupado=false;$('actualizar').disabled=false;}
}
function verModo() {
  const live=$('modo').value==='actual';$('controles-vivos').hidden=!live;
  $('clima-vivo').hidden=!live;$('descargar-emision').disabled=!live||!actual;
  if(live)calcularVivo();else render();
}
$('modo').addEventListener('change',verModo);
$('dia').addEventListener('change',()=>{automatico=false;opcionesHora();calcularVivo();});
$('hora').addEventListener('change',()=>{automatico=$('hora').value==='ahora';calcularVivo();});
$('hoy').onclick=()=>{automatico=true;limitesFecha();opcionesHora();$('hora').value='ahora';$('modo').value='actual';verModo();if(!actual)actualizarVivo();};
$('actualizar').onclick=actualizarVivo;
$('descargar-emision').onclick=()=>{
  if(!actual)return;
  const contenido={version:1,estado:'Emisión experimental de navegador; sin observados ni evaluación operativa',
    emision_utc:actual.emision,seleccion:actual,capacidad:Number($('capacidad').value),captura:capturaViva,insumos:DATA.vivo};
  descargarArchivo(JSON.stringify(contenido,null,2),'emision_faro_'+actual.emision.replace(/[:.]/g,'-')+'.json','application/json');
};
limitesFecha();opcionesHora();
try {const c=JSON.parse(localStorage.getItem(claveCache));if(c?.modelo_sha256===DATA.vivo.modelo_sha256)capturaViva=c;}catch(_){}
$('modo').value='actual';verModo();
if(typeof fetch==='function')actualizarVivo();
// Al volver a una pestaña o cambiar de día se mantiene Hoy y se comprueba antigüedad.
function relojVivo() {
  if(document.hidden||$('modo').value!=='actual')return;
  limitesFecha();opcionesHora();calcularVivo();
  if(Date.now()-ultimoIntento>=30*60000&&(!capturaViva||Date.now()-Date.parse(capturaViva.completa)>=30*60000))actualizarVivo();
}
setInterval(relojVivo,60000);
document.addEventListener('visibilitychange',relojVivo);
