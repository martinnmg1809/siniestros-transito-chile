"""Diagnóstico prefijado de l2; no reselecciona la candidata ni usa 2024."""
import argparse
import gc
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from datos_modelado import preparar_experimento, agrupar_modelado, atributos, expandir_prediccion
from modelos_conteo import ModeloConteo
from evaluacion import captura, desvianza
from insumos_piloto import sha256
from verificar_cierre import verificar_tablas
from proyecto import RAIZ

L2 = [.01, .03, .1, .3, 1., 3., 10., 30.]


def medidas(datos, filas, claves, tasa, y, e, anios):
    # La captura agrupada es equivalente a la expandida por exposición.
    cap = dict(captura(y, tasa * e, e))[.05]
    mu, yy, ee = expandir_prediccion(claves, tasa, datos, filas, anios)
    v = ee > 0
    dev = desvianza(yy[:, v].ravel(), mu[:, v].ravel()) / (len(filas) * ee.sum())
    return dict(captura5=cap, desvianza_por_hora=dev, siniestros=int(y.sum()),
                horas_exposicion=float(e.sum()), esperados=float((tasa * e).sum()))


def figura(tabla, salida):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for j, anio in enumerate([2022, 2023]):
        for particion, color in [('train', '#6D28D9'), ('validacion', '#087f8c')]:
            t = tabla[(tabla.anio_validacion == anio) & (tabla.particion == particion)]
            axes[0, j].plot(t.l2, t.captura5 * 100, 'o-', color=color, label=particion)
            axes[1, j].plot(t.l2, t.desvianza_por_hora, 'o-', color=color, label=particion)
        for i in range(2):
            axes[i, j].set_xscale('log')
            axes[i, j].axvline(.3, color='#a16207', ls='--', label='l2 vigente = 0,3')
            axes[i, j].set_xlabel('Penalización l2 (escala logarítmica)')
            axes[i, j].grid(alpha=.18)
            axes[i, j].legend(fontsize=8)
        axes[0, j].set_title(f'Entrenamiento 2020–{anio - 1} / validación {anio}')
        axes[0, j].set_ylabel('Captura global al 5 % (%)')
        axes[1, j].set_ylabel('Desvianza por hora de exposición')
    fig.suptitle('Sensibilidad de Poisson_clima a la regularización\nDiagnóstico posterior; no cambia la selección histórica')
    fig.savefig(salida / 'curvas_regularizacion.png', dpi=180)
    fig.savefig(salida / 'curvas_regularizacion.svg')
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--salida', type=Path, default=Path('resultados/feria/regularizacion'))
    a = p.parse_args()
    verificar_tablas(RAIZ)
    fuentes = ['config/protocolo_feria.md', 'codigo/evaluacion/regularizacion_feria.py',
               'codigo/datos/datos_modelado.py', 'codigo/modelos/modelos_conteo.py',
               'codigo/modelos/modelo.py', 'codigo/evaluacion/evaluacion.py',
               'data/siniestros/ruta5_2020_2024.csv.gz', 'data/cache/clima_ruta5.npz',
               'data/calendario/feriados.json', 'resultados/modelos/busqueda_temporal.csv']
    hashes = {f: sha256(f) for f in fuentes}
    inicio = pd.Timestamp.now(tz='UTC').isoformat()
    datos = preparar_experimento()
    original = json.loads(Path('resultados/modelos/auditoria.json').read_text())
    if datos['metadata']['clima_cache_sha256'] != original['datos']['clima_cache_sha256']:
        raise ValueError('El clima no coincide con el experimento original')
    a.salida.mkdir(parents=True, exist_ok=False)
    filas = np.arange(len(datos['tramos']))
    grupos = {y: agrupar_modelado(datos, filas, y) for y in range(2020, 2024)}
    historial = pd.read_csv('resultados/modelos/busqueda_temporal.csv')
    resultados, ajustes = [], []
    for anio in [2022, 2023]:
        kt, yt, et = (np.concatenate([grupos[y][i] for y in range(2020, anio)]) for i in range(3))
        orden = np.argsort(kt)
        kt, yt, et = kt[orden], yt[orden], et[orden]
        kv, yv, ev = grupos[anio]
        ft, fv = atributos(kt, datos), atributos(kv, datos)
        for l2 in L2:
            print(f'Ajustando diagnóstico {anio}: l2={l2}', flush=True)
            m = ModeloConteo('Poisson', 'clima', {'l2': l2}).fit(ft, yt, et)
            ajustes.append(dict(anio_validacion=anio, l2=l2, **m.diagnostico))
            for particion, claves, f, y, e, anios in [
                ('train', kt, ft, yt, et, range(2020, anio)),
                ('validacion', kv, fv, yv, ev, [anio])]:
                r = medidas(datos, filas, claves, m.predict_rate(f), y, e, anios)
                if particion == 'validacion' and l2 in [.3, 3.]:
                    ref = historial[(historial.anio_prueba == anio) &
                                    (historial.cohorte == 'ruta_completa') &
                                    (historial.familia == 'Poisson') & (historial.variante == 'clima')]
                    ref = ref[ref.parametros.map(lambda x: json.loads(x)['l2'] == l2)]
                    if len(ref) != 1:
                        raise ValueError('Configuración original ausente o duplicada')
                    np.testing.assert_allclose(r['captura5'], ref.iloc[0].captura5, rtol=1e-8, atol=1e-10)
                resultados.append(dict(anio_validacion=anio, train_desde=2020, train_hasta=anio-1,
                                       l2=l2, particion=particion, **r))
            pd.DataFrame(resultados).to_csv(a.salida / 'curvas.csv', index=False)
            pd.DataFrame(ajustes).to_csv(a.salida / 'convergencia.csv', index=False)
            del m
            gc.collect()
    tabla = pd.DataFrame(resultados)
    figura(tabla, a.salida)
    if any(sha256(f) != h for f, h in hashes.items()):
        raise ValueError('Un insumo cambió durante el diagnóstico')
    auditoria = dict(inicio_utc=inicio, fin_utc=pd.Timestamp.now(tz='UTC').isoformat(),
                     commit_entrada=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
                     protocolo='config/protocolo_feria.md', grilla_l2=L2, ajustes=16,
                     anios_validacion=[2022,2023], seleccion_modificada=False,
                     conciliacion_original='Captura 0,3/3 en ambos folds, rtol=1e-8 atol=1e-10',
                     fuentes_sha256=hashes,
                     salidas_sha256={f.name: sha256(f) for f in a.salida.iterdir()},
                     versiones=dict(numpy=np.__version__, pandas=pd.__version__))
    (a.salida / 'auditoria.json').write_text(json.dumps(auditoria, ensure_ascii=False, indent=2)+'\n')
    print('Diagnóstico completo:', a.salida, flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=2):
        main()
