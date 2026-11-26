"""Verificar integración de feria y paquete sin descargar ni entrenar."""
import argparse
import json
from pathlib import Path
import re
import tempfile
import zipfile
import subprocess
import shutil

import numpy as np
import pandas as pd
from demo_feria import verificar_comparacion
from insumos_piloto import sha256
from piloto_feria import reproducir


def manifiesto(carpeta):
    t=pd.read_csv(carpeta/'manifiesto.csv')
    if t.archivo.duplicated().any():raise ValueError('Manifiesto duplicado')
    for r in t.itertuples():
        p=Path(r.archivo)
        if p.is_absolute() or '..' in p.parts or sha256(carpeta/p)!=r.sha256:
            raise ValueError('Archivo del paquete alterado: '+r.archivo)
    actual={str(p.relative_to(carpeta)) for p in carpeta.rglob('*') if p.is_file()}
    if actual!=set(t.archivo)|{'manifiesto.csv','auditoria.json'}:
        raise ValueError('Archivos faltantes o extra en el paquete')
    a=json.loads((carpeta/'auditoria.json').read_text())
    if sha256(carpeta/'manifiesto.csv')!=a['manifiesto_sha256']:
        raise ValueError('Manifiesto alterado')


def verificar(raiz,material=None,sombra=None):
    r=raiz/'resultados/feria'
    verificar_comparacion(r/'comparacion')
    for nombre in ['regularizacion','fuentes']:
        a=json.loads((r/nombre/'auditoria.json').read_text())
        for f,h in a['salidas_sha256'].items():
            if sha256(r/nombre/f)!=h:raise ValueError('Salida alterada: '+nombre+'/'+f)
        for f,h in a.get('fuentes_sha256',{}).items():
            if sha256(raiz/f)!=h:raise ValueError('Insumo alterado: '+f)
        if nombre=='fuentes':
            if sha256(raiz/'codigo/evaluacion/auditar_fuentes_feria.py')!=a['codigo_sha256']:
                raise ValueError('Cambió el generador de auditoría de fuentes')
            if sha256(raiz/'config/calendario_piloto.csv')!=a['calendario_sha256']:
                raise ValueError('Cambió el calendario revisado')
    curvas=pd.read_csv(r/'regularizacion/curvas.csv')
    conv=pd.read_csv(r/'regularizacion/convergencia.csv')
    if (len(curvas)!=32 or len(conv)!=16 or not conv.convergio.all()
            or curvas.duplicated(['anio_validacion','l2','particion']).any()
            or set(curvas.anio_validacion)!={2022,2023}
            or not np.isfinite(curvas[['captura5','desvianza_por_hora']]).all().all()):
        raise ValueError('Curvas incompletas o inválidas')
    v=pd.read_csv(r/'comparacion/ventanas_2024.csv')
    anual=pd.read_csv(r/'comparacion/politica_12_tramos_2024.csv')
    if len(v)!=1464 or not v.tramos_seleccionados.eq(12).all():
        raise ValueError('Cantidad de ventanas o capacidad incorrecta')
    for a in anual.itertuples():
        x=v[v.modelo==a.modelo]
        if len(x)!=732 or x.siniestros.sum()!=2605 or x.siniestros_seleccionados.sum()!=a.seleccionados:
            raise ValueError('Los denominadores anuales no concilian')
        np.testing.assert_allclose(a.captura,x.siniestros_seleccionados.sum()/x.siniestros.sum(),rtol=1e-12)
    da=json.loads((r/'demo/auditoria.json').read_text())
    for f,h in da['salidas_sha256'].items():
        if sha256(r/'demo'/f)!=h:raise ValueError('Demo alterada')
    for f,h in da['fuentes_sha256'].items():
        if sha256(raiz/f)!=h:raise ValueError('Insumo de demo alterado')
    if sha256(raiz/'codigo/visualizacion/demo_feria.py')!=da['codigo_sha256']:
        raise ValueError('Cambió el generador de demo')
    material=material or r/'material_maximo'
    manifiesto(material)
    ma=json.loads((material/'auditoria.json').read_text())
    for f,h in ma['fuentes_sha256'].items():
        if sha256(raiz/f)!=h:raise ValueError('Insumo del material alterado')
    if sha256(raiz/'codigo/visualizacion/material_feria.py')!=ma['codigo_sha256']:
        raise ValueError('Cambió el generador de material')
    if (material/'demo/index.html').read_bytes()!=(r/'demo/index.html').read_bytes():
        raise ValueError('El paquete contiene otra demo')
    mensajes=['16 ajustes convergentes; 32 filas train/validación; sin 2024 en el diagnóstico.',
              '732 ventanas por modelo, 12 tramos enteros y denominadores conciliados.',
              'Fuentes nuevas aisladas, calendario y salidas comprobados por SHA256.',
              'Demo y material de Máximo concilian con sus auditorías.']
    with tempfile.TemporaryDirectory(prefix='siniestros-feria-') as tmp:
        with zipfile.ZipFile(r/'paquete_maximo.zip') as z:
            for f in z.namelist():
                if Path(f).is_absolute() or '..' in Path(f).parts:raise ValueError('Ruta inválida en ZIP')
            z.extractall(tmp)
        manifiesto(Path(tmp))
        if shutil.which('node'):
            test=subprocess.run(['node',str(raiz/'tests/test_demo_feria.js'),str(Path(tmp)/'demo/index.html')],capture_output=True,text=True)
            if test.returncode:raise ValueError(test.stdout+test.stderr)
            mensajes.append('ZIP extraído en carpeta aislada: hashes y controles JavaScript correctos, sin red.')
        else:
            mensajes.append('Pendiente: Node no disponible para comprobar controles JavaScript.')
    if sombra:
        reproducir(sombra)
        mensajes.append('Emisión nueva M1/Poisson reproducida sin red con tablas idénticas.')
    return mensajes


def main():
    from proyecto import RAIZ
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sombra',type=Path)
    p.add_argument('--salida',type=Path)
    a=p.parse_args()
    mensajes=verificar(RAIZ,sombra=a.sombra)
    texto='# Comprobación de integración de feria\n\nFecha UTC: '+pd.Timestamp.now(tz='UTC').isoformat()+'\n\nEstado: CORRECTO.\n\n'
    texto+='\n'.join('- '+m for m in mensajes)
    texto+='\n\nLa comprobación aislada no equivale a probar en otro computador. El host del navegador no estuvo disponible; quedan revisión visual interactiva, ensayo del equipo y respaldo en video. No se acredita evaluación operativa sin observados completos.\n'
    if a.salida:a.salida.write_text(texto)
    print(texto)


if __name__=='__main__':main()
