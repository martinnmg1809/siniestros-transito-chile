"""Emisión de sombra con M1 y Poisson congelados juntos; no modifica emisiones anteriores."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
from insumos_piloto import sha256, ventana, capturar
from modelo_piloto import cargar
from piloto_12h import referencia, celdas_referencia, calcular_desde_captura, CODIGO as CODIGO_BASE
from evaluacion_feria import seleccionar

CODIGO = CODIGO_BASE + ['codigo/modelos/piloto_feria.py','codigo/evaluacion/evaluacion_feria.py']
COMPARACION = Path('resultados/feria/comparacion')


def cargar_m1(archivo, auditoria, ref):
    if (auditoria.get('entrenamiento_m1_sombra') != '2020–2024; uso futuro, nunca evaluar con este ajuste 2024'
            or auditoria.get('m1_l2') != 1.
            or sha256(archivo) != auditoria['salidas_sha256']['m1_reajustado2020_2024.csv']):
        raise ValueError('M1 no coincide con el reajuste auditado')
    tabla = pd.read_csv(archivo)
    if (not np.array_equal(tabla.tramo.to_numpy(),ref.tramo.to_numpy())
            or not np.isfinite(tabla.tasa_hora).all() or (tabla.tasa_hora<=0).any()):
        raise ValueError('M1 tiene tramos o tasas inválidos')
    return tabla


def tablas(c, modelo, ref, fuente, capturas, emision, m1):
    t,(largo,plan,horas) = calcular_desde_captura(c,modelo,ref,fuente,capturas,emision,fuente/'calendario.csv')
    # Reordenar por kilómetro para alinear M1; selecciona sin observar resultados.
    plan = plan.sort_values('tramo').reset_index(drop=True)
    plan['esperados_m1'] = m1.tasa_hora.to_numpy()*len(t)
    for nombre,col in [('m1','esperados_m1'),('poisson','esperados_12h')]:
        prioridad,sel = seleccionar(plan.tramo.to_numpy(),plan[col].to_numpy(),12)
        plan[f'prioridad_{nombre}'],plan[f'seleccionado_{nombre}'] = prioridad,sel
    horas['esperados_m1'] = float(m1.tasa_hora.sum())
    return t,(largo,plan,horas)


def reproducir(carpeta):
    a = json.loads((carpeta/'auditoria.json').read_text())
    for f,h in a['hashes_codigo'].items():
        if sha256(f)!=h:
            raise ValueError('Código distinto de la emisión; recuperar la versión registrada')
    for f,h in a['salidas_sha256'].items():
        if sha256(carpeta/f)!=h:
            raise ValueError('Una salida congelada fue alterada')
    fuente = Path(a['carpeta_capturas'])
    for f,h in a['insumos_sha256'].items():
        if sha256(fuente/f)!=h:
            raise ValueError('Un insumo congelado fue alterado')
    c = a['config']; ref = referencia(c)
    m1 = cargar_m1(fuente/'m1_reajustado2020_2024.csv',a['auditoria_m1'],ref)
    _,ts = tablas(c,cargar(c),ref,fuente,a['capturas'],a['emision_utc'],m1)
    for f,tabla in zip(['predicciones.csv','plan_tramos.csv','por_hora.csv'],ts):
        pd.testing.assert_frame_equal(pd.read_csv(carpeta/f),tabla,check_dtype=False,rtol=1e-12,atol=1e-14)
    return a


def emitir(config, salida, fuentes, comparacion=COMPARACION):
    c = json.loads(config.read_text())
    modelo,ref = cargar(c),referencia(c)
    audit_m1 = json.loads((comparacion/'auditoria.json').read_text())
    m1_archivo = comparacion/'m1_reajustado2020_2024.csv'
    m1 = cargar_m1(m1_archivo,audit_m1,ref)
    # Congelar bytes antes de capturar y antes del instante declarado de emisión.
    m1_bytes,cal_bytes = m1_archivo.read_bytes(),Path(c['calendario']).read_bytes()
    captura_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    fuente = fuentes/captura_id
    celdas,_ = celdas_referencia(ref,c['grilla_grados'])
    capturas = capturar(fuente,celdas,c)
    (fuente/'m1_reajustado2020_2024.csv').write_bytes(m1_bytes)
    (fuente/'calendario.csv').write_bytes(cal_bytes)
    emision = pd.Timestamp.now(tz='UTC')
    t,ts = tablas(c,modelo,ref,fuente,capturas,emision,m1)
    destino = salida/emision.strftime('%Y%m%dT%H%M%S%fZ')
    destino.mkdir(parents=True,exist_ok=False)
    for nombre,tabla in zip(['predicciones.csv','plan_tramos.csv','por_hora.csv'],ts):
        tabla.to_csv(destino/nombre,index=False)
    pd.DataFrame(columns=['id','instante_utc','tramo','fuente']).to_csv(destino/'plantilla_observaciones.csv',index=False)
    fin = t[-1]+pd.Timedelta(hours=1)
    a = dict(estado='Sombra: observaciones completas pendientes',config=c,
             emision_utc=emision.isoformat(),inicio_utc=t[0].isoformat(),fin_utc=fin.isoformat(),
             inicio_local=t[0].tz_convert(c['zona']).isoformat(),fin_local=fin.tz_convert(c['zona']).isoformat(),
             carpeta_capturas=str(fuente),capturas=capturas,auditoria_m1=audit_m1,
             insumos_sha256={f:sha256(fuente/f) for f in ['calendario.csv','m1_reajustado2020_2024.csv']},
             hashes_codigo={f:sha256(f) for f in CODIGO},
             modelos_congelados_antes_emision=True,observaciones_reales_disponibles=False,
             seleccion='12 de 255, desempate por menor km; misma ventana para ambos modelos',
             limite='ERA5 sustituido por pronóstico; extrapolación a 2026 sin validación observada; no alerta vigente',
             commit_entrada=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
             salidas_sha256={f.name:sha256(f) for f in destino.iterdir()})
    (destino/'auditoria.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
    reproducir(destino)
    print('Emisión congelada y reproducida sin red:',destino)
    print('Horizonte local:',a['inicio_local'],'a',a['fin_local'])
    print('Observaciones y evaluación operativa: pendientes.')
    return destino


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,default=Path('config/piloto_12h.json'))
    p.add_argument('--salida',type=Path,default=Path('resultados/piloto_feria'))
    p.add_argument('--fuentes',type=Path,default=Path('data/fuentes/piloto_feria'))
    p.add_argument('--comparacion',type=Path,default=COMPARACION)
    p.add_argument('--reproducir',type=Path)
    a = p.parse_args()
    if a.reproducir:
        reproducir(a.reproducir)
        print('Reproducción correcta; sin red ni sobrescritura.')
    else:
        emitir(a.config,a.salida,a.fuentes,a.comparacion)


if __name__=='__main__':
    main()
