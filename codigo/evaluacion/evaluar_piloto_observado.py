"""Evaluar una emisión congelada solo tras acreditar una cohorte observada completa."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from insumos_piloto import sha256, utc
from piloto_12h import reproducir as reproducir_original
from piloto_feria import reproducir as reproducir_feria


def leer_emision(carpeta):
    a=json.loads((carpeta/'auditoria.json').read_text())
    if 'auditoria_m1' in a:reproducir_feria(carpeta)
    else:reproducir_original(carpeta)
    plan=pd.read_csv(carpeta/'plan_tramos.csv').sort_values('tramo').reset_index(drop=True)
    if len(plan)!=255 or not np.array_equal(plan.tramo,np.arange(0,1275,5)):
        raise ValueError('Dominio de la emisión inesperado')
    return a,plan


def preparar(emision,salida):
    a,plan=leer_emision(emision)
    salida.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(columns=['id','instante_utc','tramo','fuente']).to_csv(salida/'observaciones.csv',index=False)
    meta=dict(emision_auditoria_sha256=sha256(emision/'auditoria.json'),
              fuente='',institucion='',url_origen='',ruta='RUTA 5 SUR',
              inicio_cobertura_utc=a['inicio_utc'],fin_cobertura_utc=a['fin_utc'],
              tramos_cubiertos=plan.tramo.astype(int).tolist(),
              cobertura_completa=False,incluye_siniestros_no_fatales=False,
              ubicacion_vial_acreditada=False,revision_aceptada=False,responsable_revision='',
              nota_revision='',fecha_revision_utc=None,corte_confirmado_hasta_utc=None,
              total_siniestros_ventana=None,observaciones_sha256=None,
              evidencia_cobertura_archivo=None,evidencia_cobertura_sha256=None)
    (salida/'cobertura.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    (salida/'LEEME.txt').write_text('Plantilla pendiente, sin observados y sin métricas. Un CSV vacío no acredita cero siniestros.\n'
        'Conservar el original de la institución aparte. Documentar la extracción, ruta/km, zona horaria,\n'
        'cobertura completa y evidencia de cierre antes de aceptar la revisión. Una marca true no demuestra\n'
        'por sí sola completitud: el responsable debe comprobarla contra la evidencia de la fuente.\n')
    print('Preparación pendiente:',salida,'; ningún resultado observado calculado.')


def validar(meta,d,a,tramos,carpeta,ahora=None):
    """Controles mecánicos; la cobertura institucional requiere revisión humana de evidencia."""
    ahora=utc(ahora if ahora is not None else pd.Timestamp.now(tz='UTC'))
    inicio,fin=utc(a['inicio_utc']),utc(a['fin_utc'])
    if ahora<fin:raise ValueError('La ventana todavía no termina; no se puede cerrar la observación')
    flags=['cobertura_completa','incluye_siniestros_no_fatales','ubicacion_vial_acreditada','revision_aceptada']
    if any(meta.get(f) is not True for f in flags):
        raise ValueError('Falta acreditar cobertura completa, ubicación vial y revisión de la fuente')
    for campo in ['fuente','institucion','url_origen','responsable_revision','nota_revision']:
        if not isinstance(meta.get(campo),str) or not meta[campo].strip():
            raise ValueError('Falta procedencia o revisión: '+campo)
    if meta.get('ruta')!='RUTA 5 SUR' or sorted(meta.get('tramos_cubiertos',[]))!=list(tramos):
        raise ValueError('La fuente no acredita el mismo dominio de 255 tramos')
    for campo in ['inicio_cobertura_utc','fin_cobertura_utc','corte_confirmado_hasta_utc','fecha_revision_utc']:
        if not meta.get(campo):raise ValueError('Falta fecha de cobertura/cierre: '+campo)
    if (utc(meta['inicio_cobertura_utc'])>inicio or utc(meta['fin_cobertura_utc'])<fin
            or utc(meta['corte_confirmado_hasta_utc'])<fin):
        raise ValueError('La fuente o su corte no cubren la ventana completa')
    if not fin<=utc(meta['fecha_revision_utc'])<=ahora:
        raise ValueError('Revisión anterior al cierre de ventana o futura')
    if utc(meta['corte_confirmado_hasta_utc'])>ahora:
        raise ValueError('Corte observado fechado en el futuro')
    fichero=meta.get('evidencia_cobertura_archivo')
    if not isinstance(fichero,str) or not fichero:
        raise ValueError('Falta el documento de evidencia de cobertura')
    ruta=Path(fichero)
    if ruta.is_absolute() or '..' in ruta.parts or not (carpeta/ruta).is_file():
        raise ValueError('Evidencia de cobertura local inexistente o ruta inválida')
    if sha256(carpeta/ruta)!=meta.get('evidencia_cobertura_sha256'):
        raise ValueError('La evidencia de cobertura fue alterada')
    if sha256(carpeta/'observaciones.csv')!=meta.get('observaciones_sha256'):
        raise ValueError('Las observaciones no coinciden con su hash revisado')
    columnas={'id','instante_utc','tramo','fuente'}
    if not columnas.issubset(d.columns):raise ValueError('Faltan columnas de observaciones')
    if d[list(columnas)].isna().any().any() or d.id.astype(str).str.strip().eq('').any() or d.id.duplicated().any():
        raise ValueError('IDs duplicados, campos nulos o registros incompletos')
    if not d.fuente.eq(meta['fuente']).all():raise ValueError('Procedencia incompatible en los registros')
    if not d.tramo.isin(tramos).all():raise ValueError('Tramos fuera del dominio; no imputar por cercanía')
    # utc() rechaza timestamps sin offset; no inferir zona ni resolver DST arbitrariamente.
    tiempos=[utc(v) for v in d.instante_utc]
    if any(not inicio<=t<fin for t in tiempos):raise ValueError('Registro fuera de la ventana [inicio, fin)')
    total=meta.get('total_siniestros_ventana')
    if isinstance(total,bool) or not isinstance(total,int) or total<0 or total!=len(d):
        raise ValueError('El total confirmado de la ventana no concilia con la extracción')
    # Solo después de acreditar cobertura se interpretan como cero los tramos sin registros.
    return d.groupby('tramo').size().reindex(tramos,fill_value=0).to_numpy(int)


def evaluar(emision,datos,salida):
    a,plan=leer_emision(emision)
    meta=json.loads((datos/'cobertura.json').read_text())
    if meta.get('emision_auditoria_sha256')!=sha256(emision/'auditoria.json'):
        raise ValueError('La cohorte no corresponde a esta emisión congelada')
    d=pd.read_csv(datos/'observaciones.csv',dtype={'id':str,'fuente':str})
    y=validar(meta,d,a,plan.tramo.to_numpy(),datos)
    modelos=[('Poisson_clima','esperados_12h','seleccionado_12h')]
    if 'auditoria_m1' in a:
        modelos=[('M1','esperados_m1','seleccionado_m1'),
                 ('Poisson_clima','esperados_12h','seleccionado_poisson')]
    filas=[];detalle=plan[['tramo']].copy();detalle['observados']=y
    for nombre,pred,seleccion in modelos:
        sel=plan[seleccion]
        if sel.dtype!=bool or sel.sum()!=12:raise ValueError('La selección congelada no contiene 12 tramos')
        mu=plan[pred].to_numpy(float)
        if not np.isfinite(mu).all() or (mu<0).any() or mu.sum()<=0:raise ValueError('Predicciones inválidas')
        total=int(y.sum());dentro=int(y[sel.to_numpy()].sum());esperado=float(mu.sum())
        filas.append(dict(modelo=nombre,siniestros_observados=total,siniestros_en_priorizados=dentro,
                          captura=dentro/total if total else np.nan,esperados=esperado,
                          error_absoluto_ventana=abs(total-esperado),observado_esperado_ventana=total/esperado,
                          tramos_priorizados=12,tramos_total=len(plan),ventanas_evaluadas=1))
        detalle['esperados_'+nombre]=mu;detalle['seleccionado_'+nombre]=sel
    salida.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(filas).to_csv(salida/'metricas_ventana.csv',index=False)
    detalle.to_csv(salida/'conteos_por_tramo.csv',index=False)
    audit=dict(fecha_evaluacion_utc=pd.Timestamp.now(tz='UTC').isoformat(),inicio_utc=a['inicio_utc'],fin_utc=a['fin_utc'],
               emision_auditoria_sha256=sha256(emision/'auditoria.json'),observaciones_sha256=sha256(datos/'observaciones.csv'),
               cobertura_sha256=sha256(datos/'cobertura.json'),codigo_sha256=sha256(__file__),
               cobertura_declarada_y_revisada=meta,
               limite='Una ventana es un caso observado; no demuestra desempeño general. No calcula MAE agregado ni IC con una sola ventana.',
               salidas_sha256={f.name:sha256(f) for f in salida.iterdir()})
    (salida/'auditoria.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(pd.DataFrame(filas).to_string(index=False))
    print('Caso observado evaluado. No equivale a validación operativa general.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='orden',required=True)
    prep=sub.add_parser('preparar');prep.add_argument('emision',type=Path);prep.add_argument('--salida',type=Path,required=True)
    ev=sub.add_parser('evaluar');ev.add_argument('emision',type=Path);ev.add_argument('--datos',type=Path,required=True);ev.add_argument('--salida',type=Path,required=True)
    a=p.parse_args()
    try:
        if a.orden=='preparar':preparar(a.emision,a.salida)
        else:evaluar(a.emision,a.datos,a.salida)
    except (ValueError,KeyError,FileNotFoundError) as e:p.exit(2,'Evaluación pendiente: '+str(e)+'\n')


if __name__=='__main__':main()
