"""Equivalencia del cálculo navegador/Python; lluvia, UTC/DST y fallos de fuentes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import proyecto
from piloto_12h import atributos_piloto
from modelo_piloto import predecir


@unittest.skipUnless(shutil.which('node'),'Requiere Node para ejecutar el motor del navegador')
class PilotoVivoTests(unittest.TestCase):
    def test_motor_navegador_equivale_a_python_y_rechaza_insumos_invalidos(self):
        html=(ROOT/'resultados/feria/demo/index.html').read_text()
        cfg=json.loads(html.split('<script id="datos" type="application/json">')[1].split('</script>')[0])['vivo']
        now=pd.Timestamp('2026-12-02T12:15:00Z')
        tiempos=pd.date_range(now.floor('h')+pd.Timedelta(hours=1),periods=12,freq='h')
        p=np.array([[(i+j)%7/10 for j in range(12)] for i in range(len(cfg['celdas']))])
        indices=np.array([r['celda'] for r in cfg['referencia']])
        f=atributos_piloto(tiempos,p[indices],['no']*12,cfg['config'])
        esperado=predecir(cfg['modelo'],f).reshape(255,12)
        capture={'modelo_sha256':cfg['modelo_sha256'],'completa':now.isoformat(),'registros':[]}
        for i in range(0,len(cfg['celdas']),10):
            datos=[]
            for k,c in enumerate(cfg['celdas'][i:i+10],i):
                datos.append(dict(latitude=c[0],longitude=c[1],utc_offset_seconds=0,
                                  hourly_units={'time':'unixtime','precipitation':'mm'},
                                  hourly={'time':(tiempos.asi8//10**9).tolist(),'precipitation':p[k].tolist()}))
            capture['registros'].append(dict(tipo='clima',celdas=cfg['celdas'][i:i+10],datos=datos,inicio=(now-pd.Timedelta(seconds=10)).isoformat(),fin=now.isoformat()))
        capture['registros'].append(dict(tipo='feriados',anio=2026,datos=[{'countryCode':'CL','date':'2026-12-08'}],inicio=now.isoformat(),fin=now.isoformat()))
        payload=dict(cfg=cfg,captura=capture,ahora=now.value//10**6,esperados=esperado.sum(axis=1).tolist(),horas=esperado.sum(axis=0).tolist())
        proc=subprocess.run(['node',str(ROOT/'tests/test_piloto_vivo.js')],input=json.dumps(payload),text=True,capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)


if __name__=='__main__':unittest.main()
