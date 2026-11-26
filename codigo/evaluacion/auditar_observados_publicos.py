"""Consultar cortes y campos públicos sin descargar ni integrar bases completas."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

import pandas as pd

HOST='https://services3.arcgis.com/vaJl1B5HEzZj7154/arcgis/rest/services'
CAPAS=[('Reporte_diario_2026','Fecha','1=1'),
       ('Reporte_mensual_siniestros','FECHA','1=1'),
       ('Base_SINIESTROS_2020_2025','FECHA','AÑO=2026')]


def obtener(url,archivo):
    with urllib.request.urlopen(url,timeout=30) as r:
        raw=r.read(600_001)
    if len(raw)>600_000:raise ValueError('Respuesta demasiado grande para una consulta de metadatos')
    archivo.write_bytes(raw)
    return json.loads(raw),dict(url=url,archivo=archivo.name,sha256=hashlib.sha256(raw).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fuentes',type=Path,default=Path('data/fuentes/observados/revision_20261126'))
    p.add_argument('--salida',type=Path,default=Path('resultados/feria/observados'))
    a=p.parse_args()
    a.fuentes.mkdir(parents=True,exist_ok=False);a.salida.mkdir(parents=True,exist_ok=False)
    captura=pd.Timestamp.now(tz='UTC').isoformat()
    registros=[];filas=[]
    for servicio,campo,where in CAPAS:
        url=HOST+'/'+servicio+'/FeatureServer/0'
        try:
            meta,r=obtener(url+'?f=json',a.fuentes/(servicio+'_metadata.json'));registros.append(r)
            if meta.get('error'):raise ValueError(str(meta['error']))
            stats=[dict(statisticType=t,onStatisticField=campo,outStatisticFieldName=n)
                   for t,n in [('count','registros'),('min','desde'),('max','hasta')]]
            params=dict(f='json',where=where,returnGeometry='false',outStatistics=json.dumps(stats))
            d,r=obtener(url+'/query?'+urllib.parse.urlencode(params),a.fuentes/(servicio+'_corte.json'));registros.append(r)
            if d.get('error'):raise ValueError(str(d['error']))
            s=d['features'][0]['attributes'];fields=[f['name'] for f in meta['fields']]
            if s['registros']==0:
                motivo='Consulta sin registros; no equivale a cero siniestros observados en las ventanas'
            elif servicio=='Reporte_diario_2026':
                motivo='Mortalidad agregada: faltan hora, ruta y km; no cubre el objetivo de todos los siniestros'
            elif servicio=='Reporte_mensual_siniestros':
                motivo='Faltan ruta y km; contrastar el corte devuelto con la ventana y acreditar completitud'
            else:
                motivo='Candidata pendiente: metadatos y fechas no bastan para acreditar cobertura o calidad vial'
            filas.append(dict(fuente=servicio,consulta=where,registros=s['registros'],
                              desde=s['desde'],hasta=s['hasta'],campos=';'.join(fields),
                              apta_piloto_noviembre=False,motivo=motivo,url=url))
        except Exception as e:
            filas.append(dict(fuente=servicio,apta_piloto_noviembre=False,motivo='Consulta no acreditada: '+str(e),url=url))
    # Una prueba HEAD comprueba acceso técnico, no cobertura ni calidad del contenido.
    urls=['https://www.carabineros.cl/transparencia/tproactiva/rpro_os2.html']
    urls += [f'https://www.carabineros.cl/transparencia/tproactiva/os2/os2_acc_2026_{m}.xlsx' for m in ['08','10','11']]
    def cabeza(url):
        try:
            req=urllib.request.Request(url,method='HEAD')
            with urllib.request.urlopen(req,timeout=15) as r:
                return dict(url=url,estado=r.status,tipo=r.headers.get('Content-Type'),bytes=r.headers.get('Content-Length'),
                            alcance='Solo acceso técnico; no acredita fecha final ni cobertura')
        except Exception as e:return dict(url=url,estado=str(e),alcance='Sin acceso comprobado; no se infiere ausencia de datos')
    con= list(ThreadPoolExecutor(max_workers=2).map(cabeza,urls))
    filas.append(dict(fuente='Carabineros OS2',apta_piloto_noviembre=False,
                       motivo='Portal y posibles enlaces mensuales sometidos solo a HEAD; no se acredita contenido ni cobertura',url=urls[0]))
    pd.DataFrame(filas).to_csv(a.salida/'cortes_publicos.csv',index=False)
    audit=dict(captura_utc=captura,carpeta_fuentes=str(a.fuentes),consultas=registros,acceso_os2=con,
               decision='Las consultas no acreditan una cohorte completa; no calcular métricas sin admisión y revisión de observados',
               codigo_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               csv_sha256=hashlib.sha256((a.salida/'cortes_publicos.csv').read_bytes()).hexdigest())
    (a.salida/'auditoria.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(pd.DataFrame(filas).reindex(columns=['fuente','registros','desde','hasta','apta_piloto_noviembre']).to_string(index=False))
    print(json.dumps(con,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
