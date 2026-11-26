"""Auditoría aislada del anexo DGC 2026 y calendario; no integra datos al modelo."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from insumos_piloto import sha256


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fuentes',type=Path,default=Path('data/fuentes/feria'))
    p.add_argument('--salida',type=Path,default=Path('resultados/feria/fuentes'))
    a=p.parse_args()
    registro=json.loads((a.fuentes/'registro.json').read_text())
    for r in registro:
        if r['estado']=='descargado' and sha256(a.fuentes/r['archivo'])!=r['sha256']:
            raise ValueError('Fuente alterada: '+r['archivo'])
    xls=a.fuentes/'anexo_2026_2t.xls'
    x=pd.ExcelFile(xls)
    nombres=['Transacciones_Viales','Transacciones_portico_mes','TMD y Accidentes - Viales']
    if not set(nombres).issubset(x.sheet_names):
        raise ValueError('Cambió la estructura del anexo')
    trans=pd.read_excel(xls,sheet_name=nombres[0],header=None)
    por_portico=pd.read_excel(xls,sheet_name=nombres[1],header=None)
    tmd=pd.read_excel(xls,sheet_name=nombres[2],header=None)
    if str(tmd.iloc[5,35])!='2026 II' or 'provisorias' not in str(tmd.iloc[64,1]).lower():
        raise ValueError('Corte/unidad del anexo desconocidos')
    filas=[]
    for i in range(19,31):
        nombre=str(trans.iloc[i,1]).strip()
        total=trans.iloc[i,111]
        pp=por_portico.iloc[i,111]
        if not (isinstance(total,(int,float,np.number)) and total>=0 and np.isfinite(total)
                and isinstance(pp,(int,float,np.number)) and np.isfinite(pp) and pp>0):
            raise ValueError('Dato de contrato inválido o faltante')
        filas.append(dict(contrato=nombre,periodo='2026Q2',transacciones_trimestrales=total,
                          transacciones_mensuales_promedio_por_portico=pp,
                          fuente='anexo_2026_2t.xls',fila_excel=i+1,columna_total_excel='DH',
                          admision='Solo contexto: no exposición horaria por tramo ni vehículo-km'))
    festivos=json.loads((a.fuentes/'feriados_2026.json').read_text())
    if not festivos or any(r['countryCode']!='CL' for r in festivos):
        raise ValueError('Calendario de otro país o vacío')
    fechas=pd.to_datetime([r['date'] for r in festivos])
    cal=pd.read_csv('config/calendario_piloto.csv')
    if cal.fecha.duplicated().any() or not cal.dia.eq('no').all():
        raise ValueError('Revisar posiciones del calendario')
    dias=pd.to_datetime(cal.fecha)
    if list(dias)!=list(pd.date_range(dias.min(),dias.max(),freq='D')):
        raise ValueError('Calendario con huecos')
    if any(abs((d-f).days)<=2 for d in dias for f in fechas):
        raise ValueError('Calendario manual próximo a feriado sin validar')
    inventario=[
        dict(fuente='DGC anexo segundo trimestre 2026',unidad='Transacciones trimestrales por contrato / promedio mensual por pórtico',
             ubicacion='Contrato; sin kilómetro de cada evento ni resolución horaria de exposición',
             corte='2026-06-30, provisorio',disponibilidad='Captura actual; primera publicación no acreditada',
             decision='No integrar; no resuelve exposición por tramo-hora/vehículo-km',
             url=next(r['url'] for r in registro if r['archivo']=='anexo_2026_2t.xls')),
        dict(fuente='DGC TMD y accidentes',unidad='TMD por conjunto de vías y accidentes por contrato/trimestre',
             ubicacion='No ID, fecha/hora y km de cada siniestro',corte='2026-06-30, provisorio',
             disponibilidad='Captura actual',decision='No valida observaciones de la ventana del piloto de noviembre/diciembre',
             url=next(r['url'] for r in registro if r['archivo']=='anexo_2026_2t.xls')),
        dict(fuente='Nager CL 2026',unidad='Fechas de feriados',ubicacion='País, código CL',corte='2026',
             disponibilidad='Capturada y contrastada con calendario ordinario',
             decision='Cobertura manual revisada hasta 2026-12-05; margen de 2 días conservado',
             url='https://date.nager.at/api/v3/PublicHolidays/2026/CL')]
    a.salida.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(filas).to_csv(a.salida/'contratos_dgc_2026_2t.csv',index=False)
    pd.DataFrame(inventario).to_csv(a.salida/'inventario_fuentes.csv',index=False)
    audit=dict(fecha_utc=pd.Timestamp.now(tz='UTC').isoformat(),registro_capturas=registro,
               hojas=x.sheet_names,calendario_sha256=sha256('config/calendario_piloto.csv'),
               cobertura_calendario=[cal.fecha.min(),cal.fecha.max()],margen_dias_feriado=2,
               feriado_siguiente='2026-12-08',
               advertencias=['Columnas futuras 2026 III/IV vacías; totales 0 no acreditan observación',
                             'Notas del anexo advierten cambios de concesión/cobro en determinadas vías',
                             'La fecha incluida en una URL no prueba primera publicación',
                             'Gob.cl devolvió HTTP 403 en descarga directa; no se afirma captura de esa página'],
               integracion_modelos=False,fuente_original_sha256=sha256(xls),
               codigo_sha256=sha256(__file__),
               salidas_sha256={f.name:sha256(f) for f in a.salida.iterdir()})
    (a.salida/'auditoria.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print('Auditoría separada:',a.salida,'; 12 contratos, sin integrar al modelo.')


if __name__=='__main__':main()
