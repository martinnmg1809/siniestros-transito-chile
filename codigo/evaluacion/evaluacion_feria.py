"""Comparación histórica con 12 tramos enteros y M1 portable para emisiones nuevas."""
import argparse
import json
from pathlib import Path
import subprocess

import joblib
import numpy as np
import pandas as pd
from datos_modelado import preparar_experimento, agrupar_modelado, atributos, expandir_prediccion
from modelos_conteo import ModeloConteo
from validar_ruta5 import resumen
from insumos_piloto import sha256
from verificar_cierre import verificar_tablas
from proyecto import RAIZ


def seleccionar(tramos, esperados, cantidad=12):
    tramos, esperados = np.asarray(tramos), np.asarray(esperados, float)
    if (tramos.ndim != 1 or esperados.shape != tramos.shape or not len(tramos)
            or len(np.unique(tramos)) != len(tramos) or not np.isfinite(esperados).all()
            or (esperados < 0).any() or isinstance(cantidad, bool)
            or not isinstance(cantidad, (int, np.integer)) or not 1 <= cantidad <= len(tramos)):
        raise ValueError('Tramos, predicciones o capacidad inválidos')
    orden = np.lexsort((tramos, -esperados))
    prioridad = np.empty(len(tramos), int)
    prioridad[orden] = np.arange(1, len(tramos)+1)
    return prioridad, prioridad <= cantidad


def comparar_ventana(tramos, y, predicciones, cantidad=12):
    y = np.asarray(y, float)
    if y.shape != np.asarray(tramos).shape or not np.isfinite(y).all() or (y < 0).any():
        raise ValueError('Observaciones inválidas; un faltante no equivale a cero')
    if not predicciones:
        raise ValueError('Faltan modelos para comparar')
    filas = []
    for nombre, mu in predicciones.items():
        _, seleccion = seleccionar(tramos, mu, cantidad)
        total, dentro = float(y.sum()), float(y[seleccion].sum())
        filas.append(dict(modelo=nombre, siniestros=total, siniestros_seleccionados=dentro,
                          captura=dentro/total if total else np.nan,
                          esperados=float(np.asarray(mu).sum()), tramos_seleccionados=cantidad,
                          fraccion_red=cantidad/len(tramos)))
    return filas


def bootstrap_ventanas(observados, dentro_m1, dentro_poisson, replicas=2000):
    """Remuestreo semanal pareado; sin eventos devuelve captura indefinida."""
    arrays = [np.asarray(x, float) for x in [observados, dentro_m1, dentro_poisson]]
    if (any(x.ndim != 1 or x.shape != arrays[0].shape or not np.isfinite(x).all() or (x<0).any() for x in arrays)
            or len(arrays[0]) < 2 or replicas < 2
            or any((x > arrays[0]).any() for x in arrays[1:])):
        raise ValueError('Conteos de ventanas incompatibles')
    bloque = np.arange(len(arrays[0])) // 14
    total, base, candidata = [np.bincount(bloque, weights=x) for x in arrays]
    if len(total) < 2:
        raise ValueError('Se requieren al menos dos bloques semanales')
    idx = np.random.default_rng(42).integers(0, len(total), (replicas, len(total)))
    den = total[idx].sum(axis=1)
    valido = den > 0
    if not valido.any():
        return dict(diferencia_pp=None, ic95_inf_pp=None, ic95_sup_pp=None, replicas_validas=0)
    dif = 100*(candidata-base)[idx].sum(axis=1)[valido]/den[valido]
    lo, hi = np.quantile(dif, [.025,.975])
    return dict(diferencia_pp=float(100*(candidata-base).sum()/total.sum()),
                ic95_inf_pp=float(lo), ic95_sup_pp=float(hi), replicas_validas=int(valido.sum()))


def ajustar_m1(datos, hasta):
    train = datos['tiempo'].year <= hasta
    f = np.zeros((len(datos['tramos']),9)); f[:,0] = np.arange(len(f))
    m = ModeloConteo('Poisson','espacial',{'l2':1.}).fit(
        f, datos['y'][:,train].sum(axis=1), np.full(len(f),datos['expo'][train].sum()))
    return m.predict_rate(f), m.diagnostico


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--salida', type=Path, default=Path('resultados/feria/comparacion'))
    a = p.parse_args()
    verificar_tablas(RAIZ)
    fuentes = ['config/protocolo_feria.md','codigo/evaluacion/evaluacion_feria.py',
               'codigo/datos/datos_modelado.py','codigo/modelos/modelos_conteo.py',
               'codigo/modelos/modelo.py','codigo/evaluacion/validar_ruta5.py',
               'codigo/evaluacion/evaluacion.py','data/siniestros/ruta5_2020_2024.csv.gz',
               'data/cache/clima_ruta5.npz','data/calendario/feriados.json',
               'resultados/modelos/metricas.csv',
               'resultados/modelos/artefactos/ruta_completa_Poisson_clima_2024.joblib']
    hashes = {f:sha256(f) for f in fuentes}
    datos = preparar_experimento()
    audit = json.loads(Path('resultados/modelos/auditoria.json').read_text())
    if datos['metadata']['clima_cache_sha256'] != audit['datos']['clima_cache_sha256']:
        raise ValueError('Caché climático distinto del original')
    modelo = joblib.load(fuentes[-1])
    if modelo.parametros != {'l2':.3} or modelo.variante != 'clima' or modelo.familia != 'Poisson':
        raise ValueError('La candidata no coincide con el protocolo')
    filas = np.arange(len(datos['tramos']))
    claves, _, _ = agrupar_modelado(datos, filas, 2024)
    mu,y,e = expandir_prediccion(claves, modelo.predict_rate(atributos(claves,datos)), datos,filas,[2024])
    tasa1, diag1 = ajustar_m1(datos,2023)
    mu1 = tasa1[:,None] * e
    original = pd.read_csv('resultados/modelos/metricas.csv')
    for nombre,pred in [('M1',mu1),('Poisson_clima',mu)]:
        r = resumen(y,pred,e)
        ref = original[(original.modelo==nombre)&(original.cohorte=='ruta_completa')&
                       (original.particion=='prueba')&(original.anio_prueba==2024)]
        if len(ref)!=1:
            raise ValueError('Métricas originales ausentes o duplicadas')
        for k,v in r.items():
            np.testing.assert_allclose(v,ref.iloc[0][k],rtol=1e-8,atol=1e-10,err_msg=f'{nombre} {k}')
    a.salida.mkdir(parents=True,exist_ok=False)
    tramos = datos['tramos']
    t = datos['tiempo'][datos['tiempo'].year==2024]
    ventanas = []
    for j in range(0,len(t),12):
        observados = y[:,j:j+12].sum(axis=1)
        pred = {'M1':mu1[:,j:j+12].sum(axis=1),'Poisson_clima':mu[:,j:j+12].sum(axis=1)}
        for r in comparar_ventana(tramos,observados,pred):
            ventanas.append(dict(inicio_civil=t[j].isoformat(),horas_reales=float(e[j:j+12].sum()),**r))
    v = pd.DataFrame(ventanas)
    v.to_csv(a.salida/'ventanas_2024.csv',index=False)
    anual = []
    for nombre in ['M1','Poisson_clima']:
        z = v[v.modelo==nombre]
        anual.append(dict(anio=2024,modelo=nombre,tramos_total=len(tramos),tramos_seleccionados=12,
                          fraccion_red=12/len(tramos),ventanas=len(z),siniestros=int(z.siniestros.sum()),
                          seleccionados=int(z.siniestros_seleccionados.sum()),
                          captura=float(z.siniestros_seleccionados.sum()/z.siniestros.sum()),
                          esperados=float(z.esperados.sum()),
                          observado_esperado=float(z.siniestros.sum()/z.esperados.sum()),
                          mae_ventana_civil_12h=float(abs(z.siniestros-z.esperados).mean())))
    pd.DataFrame(anual).to_csv(a.salida/'politica_12_tramos_2024.csv',index=False)
    base,cand = [v[v.modelo==n] for n in ['M1','Poisson_clima']]
    ic = bootstrap_ventanas(base.siniestros,base.siniestros_seleccionados,cand.siniestros_seleccionados)
    pd.DataFrame([dict(anio=2024,modelo='Poisson_clima',referencia='M1',**ic)]).to_csv(a.salida/'ic_politica_12.csv',index=False)
    inicio = pd.Timestamp('2024-07-12 12:00')
    cols = (t>=inicio)&(t<inicio+pd.Timedelta(hours=12))
    if cols.sum()!=12 or not np.all(e[cols]==1):
        raise ValueError('El caso prefijado no tiene doce horas reales')
    ref = pd.read_csv('resultados/modelos/referencia_limpia.csv')
    caso = ref[['tramo','lat','lon']].copy()
    caso['observados'] = y[:,cols].sum(axis=1).astype(int)
    for nombre,pred in [('m1',mu1),('poisson',mu)]:
        caso[f'esperados_{nombre}'] = pred[:,cols].sum(axis=1)
        prioridad,sel = seleccionar(tramos,caso[f'esperados_{nombre}'].to_numpy())
        caso[f'prioridad_{nombre}'],caso[f'seleccionado_{nombre}'] = prioridad,sel
    caso.to_csv(a.salida/'caso_historico.csv',index=False)
    horas = pd.DataFrame(dict(inicio_local=[x.tz_localize('America/Santiago').isoformat() for x in t[cols]],
                              observados=y[:,cols].sum(axis=0),esperados_m1=mu1[:,cols].sum(axis=0),
                              esperados_poisson=mu[:,cols].sum(axis=0)))
    horas.to_csv(a.salida/'horas_historicas.csv',index=False)
    resumen_caso = comparar_ventana(tramos,caso.observados.to_numpy(),
                                   {'M1':caso.esperados_m1.to_numpy(),'Poisson_clima':caso.esperados_poisson.to_numpy()})
    pd.DataFrame(resumen_caso).to_csv(a.salida/'metricas_caso_historico.csv',index=False)
    tasa24,diag24 = ajustar_m1(datos,2024)
    pd.DataFrame(dict(tramo=tramos,tasa_hora=tasa24)).to_csv(a.salida/'m1_reajustado2020_2024.csv',index=False)
    if any(sha256(f)!=h for f,h in hashes.items()):
        raise ValueError('Cambió un insumo durante la comparación')
    auditoria = dict(fecha_utc=pd.Timestamp.now(tz='UTC').isoformat(),
                     commit_entrada=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                     fuentes_sha256=hashes,caso_inicio_local='2024-07-12T12:00:00-04:00',
                     caso_fin_local='2024-07-13T00:00:00-04:00',
                     entrenamiento_historico='2020–2023',evaluacion='2024 reutilizado; reanálisis ERA5',
                     m1_l2=1.,poisson_l2=.3,desempate='Menor kilómetro, independiente de observados',
                     politica='12 tramos enteros por ventana civil de 12 h; 4,705882 % de la red',
                     conciliacion='Nueve métricas originales, ambos modelos, rtol=1e-8 atol=1e-10',
                     bootstrap='2000 réplicas pareadas, bloques de 14 ventanas, semilla 42; no incertidumbre de ajuste',
                     diagnostico_m1_historico=diag1,diagnostico_m1_sombra=diag24,
                     entrenamiento_m1_sombra='2020–2024; uso futuro, nunca evaluar con este ajuste 2024',
                     salidas_sha256={f.name:sha256(f) for f in a.salida.iterdir()})
    (a.salida/'auditoria.json').write_text(json.dumps(auditoria,ensure_ascii=False,indent=2)+'\n')
    print(pd.DataFrame(anual).to_string(index=False))
    print('Comparación terminada:',a.salida)


if __name__=='__main__':
    main()
