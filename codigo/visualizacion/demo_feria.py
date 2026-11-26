"""Construir una demo interactiva local sin dependencias web ni entrenamiento."""
import argparse
import json
from pathlib import Path

import pandas as pd
from insumos_piloto import sha256
from piloto_feria import reproducir


def verificar_comparacion(carpeta):
    a=json.loads((carpeta/'auditoria.json').read_text())
    for f,h in a['salidas_sha256'].items():
        if sha256(carpeta/f)!=h:
            raise ValueError('Una tabla histórica fue alterada: '+f)
    for f,h in a['fuentes_sha256'].items():
        if sha256(f)!=h:
            raise ValueError('Un insumo histórico cambió: '+f)
    return a


def construir(comparacion,salida,sombra=None):
    a=verificar_comparacion(comparacion)
    t=pd.read_csv(comparacion/'caso_historico.csv')
    historico=dict(nombre='Histórico · 12 julio 2024',tipo='historico',
                   inicio=a['caso_inicio_local'],fin=a['caso_fin_local'],emision=None,
                   clima='ERA5: reanálisis meteorológico histórico',
                   ajuste='2020–2023',fuente='CONASET, fuente y cuarentena originales',
                   tramos=t.to_dict(orient='records'),
                   horas=pd.read_csv(comparacion/'horas_historicas.csv').to_dict(orient='records'))
    casos=[historico]
    fuentes={str(comparacion/'auditoria.json'):sha256(comparacion/'auditoria.json')}
    if sombra is not None:
        s=reproducir(sombra)
        t=pd.read_csv(sombra/'plan_tramos.csv').rename(columns={'esperados_12h':'esperados_poisson'})
        t['observados']=None
        h=pd.read_csv(sombra/'por_hora.csv').rename(columns={'esperados':'esperados_poisson','inicio_local':'inicio_local'})
        h['observados']=None
        casos.append(dict(nombre='Piloto · emisión registrada',tipo='sombra',inicio=s['inicio_local'],
                          fin=s['fin_local'],emision=s['emision_utc'],clima='ECMWF IFS vía Open-Meteo: pronóstico capturado antes de emitir',
                          ajuste='2020–2024',fuente='Predicciones generadas con pronóstico meteorológico capturado antes de la emisión; fecha y horizonte registrados',
                          tramos=t.to_dict(orient='records'),horas=h.to_dict(orient='records')))
        fuentes[str(sombra/'auditoria.json')]=sha256(sombra/'auditoria.json')
    payload=dict(casos=casos,anual=pd.read_csv(comparacion/'politica_12_tramos_2024.csv').to_dict(orient='records'),
                 ic=pd.read_csv(comparacion/'ic_politica_12.csv').iloc[0].to_dict(),
                 fuentes=fuentes,creacion_utc=pd.Timestamp.now(tz='UTC').isoformat())
    salida.mkdir(parents=True,exist_ok=True)
    contenido=PLANTILLA.replace('__DATOS__',json.dumps(payload,ensure_ascii=False,allow_nan=False).replace('</','<\\/'))
    (salida/'index.html').write_text(contenido)
    auditoria=dict(fuentes_sha256=fuentes,creacion_utc=payload['creacion_utc'],
                   codigo_sha256=sha256(__file__),modo='Archivo HTML autocontenido, sin llamadas de red',
                   salidas_sha256={'index.html':sha256(salida/'index.html')})
    (salida/'auditoria.json').write_text(json.dumps(auditoria,ensure_ascii=False,indent=2)+'\n')
    print('Demo sin conexión:',salida/'index.html')


PLANTILLA = r'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Predicción dinámica de siniestros en carreteras chilenas</title>
<style>
:root{--violet:#6d28d9;--ink:#182039;--muted:#586175;--line:#dce1ed;--teal:#087f8c;--paper:#f3f4fa}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
header{background:#21163b;color:#fff;padding:30px max(24px,calc((100vw - 1280px)/2));border-bottom:5px solid #a78bfa}
.eyebrow{letter-spacing:.12em;font-size:12px;text-transform:uppercase;color:#d2c5f5}h1{font-size:clamp(24px,3vw,34px);line-height:1.2;max-width:950px;margin:9px 0 12px}header p{margin:0;color:#e2daee}
main{max-width:1328px;margin:auto;padding:24px}.controls,.card,.notice{background:white;border:1px solid var(--line);border-radius:14px;padding:20px;margin-bottom:20px}.controls{display:flex;gap:28px;flex-wrap:wrap;align-items:center}label{font-weight:650;display:block}select{font:inherit;padding:9px;border-radius:7px;border:1px solid #aab2c5;max-width:100%}input{accent-color:var(--violet);width:200px}output{font-size:24px;font-weight:750;color:var(--violet)}.small{font-size:13px;color:var(--muted)}.notice{border-left:5px solid #a16207;background:#fff8e8}.meta{display:flex;flex-wrap:wrap;gap:8px 28px;font-size:14px;margin:12px 0}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.stats{display:flex;gap:35px;flex-wrap:wrap}.big{font-size:36px;line-height:1.2;font-weight:750}.tag{font-size:12px;border-radius:15px;padding:4px 10px;background:#eee7fc;display:inline-block;color:#4d1d99}h2{font-size:21px;margin:0 0 12px}h3{font-size:17px;margin:0 0 10px}p{margin:10px 0}.poisson{border-top:4px solid var(--violet)}.m1{border-top:4px solid var(--teal)}.violet{color:var(--violet)}.teal{color:var(--teal)}.scroll{overflow:auto;max-height:370px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid #e9edf4}th{position:sticky;top:0;background:#f8f9fc}.maps{height:230px;width:100%;display:block}svg text{font:12px system-ui;fill:#566078}button{font:inherit;background:var(--violet);color:white;border:0;border-radius:7px;padding:9px 14px;cursor:pointer}details summary{cursor:pointer;font-weight:650}footer{font-size:13px;color:var(--muted);padding:20px 0}.legend{display:flex;gap:20px;font-size:13px}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}.barline{background:#eeeaf6;height:16px;border-radius:5px;margin:5px 0 14px}.bar{background:var(--violet);height:100%;border-radius:5px}@media(max-width:750px){.grid{grid-template-columns:1fr}main{padding:14px}.controls{gap:15px}.big{font-size:29px}}@media print{.controls,button{display:none}.scroll{max-height:none}.card{break-inside:avoid}}
</style></head><body>
<header><div class="eyebrow">Grupo 3 · Feria de proyectos · Caso validado: Ruta 5 Sur</div>
<h1>Predicción dinámica de siniestros en carreteras chilenas</h1>
<p>Una decisión ilustrativa: dónde concentrar vigilancia durante una ventana de 12 horas.</p></header>
<main><div class="controls"><div><label for="modo">Evidencia que quieres explorar</label><select id="modo"></select></div>
<div><label for="capacidad">Tramos a priorizar: <output id="n">12</output></label><input id="capacidad" type="range" min="1" max="40" value="12"><div class="small" id="porcentaje"></div></div>
<button id="reiniciar" type="button">Volver a 12 tramos</button><button id="exportar" type="button">Descargar prioridades CSV</button></div>
<div class="notice" id="aviso"></div><section class="card"><h2 id="ventana"></h2><div class="meta" id="meta"></div><p class="small" id="fuente"></p></section>
<div class="grid"><section class="card m1"><span class="tag">Referencia espacial</span><h2>M1 · mapa estático</h2><p class="small">Promedio histórico por tramo; conserva el mismo ranking entre ventanas.</p><div class="stats" id="stats-m1"></div><svg class="maps" id="mapa-m1" viewBox="0 0 600 230" role="img" aria-label="Tramos de referencia M1"></svg><div class="scroll" id="tabla-m1"></div></section>
<section class="card poisson"><span class="tag">Candidata seleccionada</span><h2>Poisson · calendario y lluvia</h2><p class="small">Estima conteos según tramo, hora, calendario, lluvia y tendencia anual.</p><div class="stats" id="stats-poisson"></div><svg class="maps" id="mapa-poisson" viewBox="0 0 600 230" role="img" aria-label="Tramos priorizados Poisson"></svg><div class="scroll" id="tabla-poisson"></div></section></div>
<div class="legend"><span><i class="dot" style="background:#6d28d9"></i>Priorizado</span><span><i class="dot" style="background:#c3c9d9"></i>Otro tramo</span><span>Ubicación aproximada 2020–2021; sin cartografía de fondo.</span></div>
<section class="card" style="margin-top:20px"><h2>Cómo cambia el conteo dentro de la ventana</h2><svg id="horas" viewBox="0 0 1000 230" role="img" aria-label="Conteos por hora" style="width:100%;height:230px"></svg><div class="legend"><span class="teal">● M1</span><span class="violet">● Poisson</span><span>● Observados: solo en el caso histórico</span></div></section>
<section class="card"><h2>Qué sabemos al evaluar todo 2024</h2><div id="anual"></div><p>El <strong>19,00 %</strong> corresponde a la captura global con presupuesto fraccionario del 5 % de horas-tramo. La comparación de esta sección usa <strong>12 tramos enteros por ventana</strong>. Son políticas diferentes.</p><p class="small">2024 ya se había explorado. La evaluación utiliza clima de reanálisis y no demuestra rendimiento con pronósticos meteorológicos emitidos en operación.</p></section>
<section class="card" id="conclusiones"><h2>Conclusiones y alcance</h2><p>El prototipo implementa la generación de predicciones y la priorización de tramos en ventanas de 12 horas. La evaluación histórica permite contrastar sus resultados con siniestros registrados.</p><p>Para las emisiones de noviembre de 2026 no disponemos de registros completos de siniestros observados. Por ello, su desempeño con datos nuevos aún no se ha medido. Los resultados históricos de 2024 se muestran en la sección anterior.</p></section>
<details class="card"><summary>Interpretación y trazabilidad</summary><p>Los conteos esperados pueden ser decimales: representan una media estimada, no una cantidad exacta de accidentes que necesariamente ocurrirá.</p><p>Cambiar la capacidad modifica la selección de tramos; las predicciones permanecen fijas. Es un explorador ilustrativo, no una optimización con resultados observados. El desempate usa menor kilómetro.</p><p>Poisson es aditivo en el logaritmo y no incluye interacciones: hora y calendario comunes modifican el nivel de conteos, pero por sí solos no cambian el orden de los tramos cuando la categoría de lluvia es igual en toda la ruta. La lluvia diferente entre tramos sí puede cambiar prioridades.</p><p>La herramienta no acredita siniestros evitados ni riesgo por conductor. El flujo trimestral estudiado no equivale a exposición por vehículo-km y la candidata no lo utiliza.</p><p>En modo sombra se muestran predicciones archivadas y fechadas. Una ventana terminada no implica que ya se conozcan todos los siniestros ocurridos.</p><div id="trazabilidad" class="small"></div></details>
<footer>Demostración local autocontenida · Funciona sin conexión · Mesa 6 · Datos, modelos y limitaciones documentados en el repositorio.</footer></main>
<script id="datos" type="application/json">__DATOS__</script>
<script>
const DATA=JSON.parse(document.getElementById('datos').textContent),$=id=>document.getElementById(id),fmt=(x,d=2)=>Number(x).toLocaleString('es-CL',{minimumFractionDigits:d,maximumFractionDigits:d});
const fecha=x=>new Date(x).toLocaleString('es-CL',{timeZone:'America/Santiago',dateStyle:'medium',timeStyle:'short'});
DATA.casos.forEach((c,i)=>{let o=document.createElement('option');o.value=i;o.textContent=c.nombre;$('modo').appendChild(o)});
const anual=DATA.anual.map(a=>`${a.modelo}: <strong>${fmt(a.captura*100)} %</strong> (${a.seleccionados}/${a.siniestros})`).join(' · ');
$('anual').innerHTML=`<p>732 ventanas civiles de 12 h · 255 tramos · 12 priorizados por modelo.</p><p>${anual}</p><p>Diferencia Poisson − M1: <strong>${fmt(DATA.ic.diferencia_pp)} puntos porcentuales</strong>; IC 95 % [${fmt(DATA.ic.ic95_inf_pp)}, ${fmt(DATA.ic.ic95_sup_pp)}]. El intervalo incluye cero: la mejora con esta política es incierta.</p><p class="small">Bootstrap pareado semanal de ventanas civiles; 2.000 réplicas; sin incertidumbre de reentrenamiento. En cambios DST, un bloque civil puede contener 11 o 13 horas reales.</p>`;
$('trazabilidad').textContent='Generado: '+DATA.creacion_utc+' · Auditorías: '+Object.keys(DATA.fuentes).join(' | ');
function caso(){return DATA.casos[Number($('modo').value)]}function orden(c,n){return [...c.tramos].sort((a,b)=>b['esperados_'+n]-a['esperados_'+n]||a.tramo-b.tramo)}
function mapa(c,n,top){let select=new Set(top.map(r=>r.tramo)),lat=c.tramos.map(r=>r.lat),lon=c.tramos.map(r=>r.lon),lo=Math.min(...lon),hi=Math.max(...lon),bottom=Math.min(...lat),upper=Math.max(...lat),x=r=>35+530*(r.lon-lo)/(hi-lo||1),y=r=>200-175*(r.lat-bottom)/(upper-bottom||1);let pts=[...c.tramos].sort((a,b)=>a.tramo-b.tramo);$('mapa-'+n).innerHTML=`<text x="20" y="18">Referencia espacial aproximada de los 255 tramos</text><polyline points="${pts.map(r=>`${x(r)},${y(r)}`).join(' ')}" fill="none" stroke="#dce1ed" stroke-width="2"/>`+pts.map(r=>`<circle cx="${x(r)}" cy="${y(r)}" r="${select.has(r.tramo)?4:2}" fill="${select.has(r.tramo)?'#6d28d9':'#c3c9d9'}"><title>Km ${r.tramo}–${r.tramo+5}: ${fmt(r['esperados_'+n],3)} esperados</title></circle>`).join('')}
function porHora(c){let hs=c.horas,series=[['esperados_m1','#087f8c'],['esperados_poisson','#6d28d9']];if(c.tipo==='historico')series.push(['observados','#182039']);let max=Math.max(.1,...series.flatMap(([k])=>hs.map(r=>r[k]))),x=i=>55+i*880/(hs.length-1),y=v=>190-155*v/max;let s='<line x1="55" y1="190" x2="950" y2="190" stroke="#c3c9d9"/><text x="12" y="28">Conteos</text>';for(let f of [0,.5,1])s+=`<text x="8" y="${y(max*f)+4}">${fmt(max*f,1)}</text>`;for(let [key,color]of series){s+=`<polyline fill="none" stroke="${color}" stroke-width="3" points="${hs.map((r,i)=>`${x(i)},${y(r[key])}`).join(' ')}"/>`+hs.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r[key])}" r="4" fill="${color}"><title>${key}: ${fmt(r[key],3)}</title></circle>`).join('')}hs.forEach((r,i)=>{if(i%2===0)s+=`<text x="${x(i)-20}" y="218">${new Date(r.inicio_local).toLocaleTimeString('es-CL',{timeZone:'America/Santiago',hour:'2-digit',minute:'2-digit'})}</text>`});$('horas').innerHTML=s}
function render(){let c=caso(),n=Number($('capacidad').value),historico=c.tipo==='historico';$('n').textContent=n;$('porcentaje').textContent=fmt(100*n/c.tramos.length)+' % de '+c.tramos.length+' tramos';$('ventana').textContent=fecha(c.inicio)+' → '+fecha(c.fin);$('meta').textContent='Ajuste: '+c.ajuste+' · '+c.clima+(c.emision?' · Emisión UTC: '+c.emision:'');$('fuente').textContent=c.fuente;$('aviso').textContent=historico?'REPRODUCCIÓN HISTÓRICA · Mismo ejemplo de la presentación. Permite contrastar predicciones con observados; una ventana aislada no acredita desempeño general.':'PILOTO EXPERIMENTAL · EMISIÓN ARCHIVADA · Predicciones y prioridades generadas para la ventana indicada.';
for(let model of ['m1','poisson']){let top=orden(c,model).slice(0,n),total=c.tramos.reduce((s,r)=>s+r['esperados_'+model],0),obs=historico?c.tramos.reduce((s,r)=>s+r.observados,0):null,dentro=historico?top.reduce((s,r)=>s+r.observados,0):null;$('stats-'+model).innerHTML=`<div><div class="big">${fmt(total)}</div><div class="small">Siniestros esperados · toda la ruta</div></div><div><div class="big">${historico?dentro+' / '+obs:top.length}</div><div class="small">${historico?'Observados en tramos priorizados':'Tramos priorizados en esta ventana'}</div></div>`;$('tabla-'+model).innerHTML='<table><thead><tr><th>Prioridad</th><th>Tramo (km)</th><th>Esperados 12 h</th>'+(historico?'<th>Observados</th>':'')+'</tr></thead><tbody>'+top.map((r,i)=>`<tr><td>${i+1}</td><td>${r.tramo}–${r.tramo+5}</td><td>${fmt(r['esperados_'+model],3)}</td>${historico?'<td>'+r.observados+'</td>':''}</tr>`).join('')+'</tbody></table>';mapa(c,model,top)}porHora(c)}
$('modo').addEventListener('change',render);$('capacidad').addEventListener('input',render);$('reiniciar').onclick=()=>{$('capacidad').value=12;render()};$('exportar').onclick=()=>{let c=caso(),n=Number($('capacidad').value),rows=['modo,inicio,fin,modelo,prioridad,tramo_km,esperados_12h'];for(let m of ['m1','poisson'])orden(c,m).slice(0,n).forEach((r,i)=>rows.push([c.tipo,c.inicio,c.fin,m,i+1,r.tramo,r['esperados_'+m]].join(',')));let url=URL.createObjectURL(new Blob([rows.join('\n')],{type:'text/csv;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='prioridades_'+c.tipo+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};render();
</script></body></html>'''


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--comparacion',type=Path,default=Path('resultados/feria/comparacion'))
    p.add_argument('--salida',type=Path,default=Path('resultados/feria/demo'))
    p.add_argument('--sombra',type=Path)
    a=p.parse_args();construir(a.comparacion,a.salida,a.sombra)


if __name__=='__main__':main()
