"""Retirar espacios finales del SVG generado, registrando ambos hashes sin ajustar modelos."""
import argparse
import json
from pathlib import Path

import pandas as pd
from insumos_piloto import sha256


def limpiar(archivo):
    archivo=Path(archivo)
    anterior=sha256(archivo)
    archivo.write_text('\n'.join(linea.rstrip() for linea in archivo.read_text().splitlines())+'\n')
    return dict(archivo=archivo.name,sha256_generado=anterior,sha256_normalizado=sha256(archivo))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--carpeta',type=Path,default=Path('resultados/feria/regularizacion'))
    a=p.parse_args()
    archivo=a.carpeta/'auditoria.json';audit=json.loads(archivo.read_text())
    pasos=[]
    for nombre,h in audit['salidas_sha256'].items():
        if nombre.endswith('.svg'):
            if sha256(a.carpeta/nombre)!=h:raise ValueError('El SVG cambió antes del postproceso')
            paso=limpiar(a.carpeta/nombre)
            if paso['sha256_generado']!=paso['sha256_normalizado']:
                pasos.append(paso)
                audit['salidas_sha256'][nombre]=paso['sha256_normalizado']
    if pasos:
        audit['postproceso_svg']=dict(fecha_utc=pd.Timestamp.now(tz='UTC').isoformat(),
                                      codigo=str(Path(__file__).relative_to(Path.cwd())),
                                      codigo_sha256=sha256(__file__),pasos=pasos,
                                      alcance='Solo espacios finales del XML; CSV, ajustes y fuente del experimento intactos')
        archivo.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print('SVG normalizados:',len(pasos),'; no se entrenan modelos.')


if __name__=='__main__':main()
