"""Controles de las nuevas políticas: capacidad, empates, observados y calendario."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import shutil
import subprocess
from unittest.mock import patch

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import proyecto
from evaluacion_feria import seleccionar, comparar_ventana, bootstrap_ventanas
from insumos_piloto import calendario
from piloto_feria import cargar_m1
from verificar_feria import manifiesto
from demo_feria import calendario_demo
from insumos_piloto import sha256


class FeriaTests(unittest.TestCase):
    def test_empate_se_resuelve_por_km_no_por_orden_u_observado(self):
        tramos=np.array([10,0,5]);mu=np.array([2.,2.,1.])
        prioridad,sel=seleccionar(tramos,mu,1)
        np.testing.assert_array_equal(prioridad,[2,1,3])
        np.testing.assert_array_equal(sel,[False,True,False])
        r=comparar_ventana(tramos,[9,0,1],{'modelo':mu},1)[0]
        self.assertEqual(r['siniestros_seleccionados'],0)

    def test_12_enteros_son_12_y_no_12_75(self):
        _,sel=seleccionar(np.arange(255)*5,np.ones(255),12)
        self.assertEqual(sel.sum(),12)
        self.assertAlmostEqual(sel.mean(),12/255)
        for n in [0,256,12.5,True]:
            with self.assertRaises(ValueError):seleccionar(np.arange(255),np.ones(255),n)

    def test_sin_eventos_captura_indefinida_y_faltantes_rechazados(self):
        r=comparar_ventana([0,5],[0,0],{'M1':[.1,.2]},1)[0]
        self.assertTrue(np.isnan(r['captura']))
        with self.assertRaises(ValueError):comparar_ventana([0,5],[0,np.nan],{'M1':[.1,.2]},1)
        with self.assertRaises(ValueError):seleccionar([0,5],[0,np.nan],1)

    def test_bootstrap_pareado_igual_no_inventa_diferencia(self):
        r=bootstrap_ventanas(np.ones(30)*2,np.ones(30),np.ones(30),100)
        self.assertEqual(r['diferencia_pp'],0.)
        self.assertEqual(r['ic95_inf_pp'],0.)
        self.assertEqual(r['ic95_sup_pp'],0.)
        r=bootstrap_ventanas(np.zeros(30),np.zeros(30),np.zeros(30),100)
        self.assertIsNone(r['diferencia_pp'])
        with self.assertRaises(ValueError):bootstrap_ventanas(np.ones(30),np.ones(30)*2,np.ones(30),100)

    def test_calendario_cubre_feria_y_mantiene_bloqueo(self):
        c=json.loads((ROOT/'config/piloto_12h.json').read_text())
        registro=[{'anio':2026}]
        fer=[{'countryCode':'CL','date':'2026-12-08'}]
        t=pd.date_range('2026-12-02T12:00Z',periods=12,freq='h')
        with patch('insumos_piloto.leer',return_value=fer):
            self.assertEqual(calendario(ROOT,registro,ROOT/c['calendario'],t,c),['no']*12)
            with tempfile.TemporaryDirectory() as td:
                f=Path(td)/'cal.csv';f.write_text('fecha,dia\n2026-12-06,no\n')
                with self.assertRaisesRegex(ValueError,'cercano a un feriado'):
                    calendario(ROOT,registro,f,pd.date_range('2026-12-06T12:00Z',periods=2,freq='h'),c)

    def test_ampliacion_calendario_demo(self):
        c=json.loads((ROOT/'config/piloto_12h.json').read_text())
        c['calendario']=ROOT/c['calendario']
        cal=calendario_demo(c,ROOT/'config/calendario_piloto_ampliacion.csv')
        self.assertFalse(cal.fecha.duplicated().any())
        self.assertTrue(cal.dia.eq('no').all())
        fechas=pd.to_datetime(cal.fecha)
        for festivo in pd.to_datetime(['2026-12-08','2026-12-25','2027-01-01']):
            self.assertTrue(((fechas-festivo).dt.days.abs()>c['margen_dias_feriado']).all())
        cabecera='fecha,dia,fuente,revision,alcance\n'
        with tempfile.TemporaryDirectory() as td:
            for fila in ['2026-12-05,no,x,2026-12-11,y\n','2026-12-12,inicio,x,2026-12-11,y\n','2026-12-12,no,,2026-12-11,y\n']:
                f=Path(td)/'amp.csv';f.write_text(cabecera+fila)
                with self.assertRaises(ValueError):calendario_demo(c,f)

    def test_m1_alterado_o_periodo_incorrecto_se_rechaza(self):
        ref=pd.DataFrame({'tramo':[0,5]})
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'m1.csv';f.write_text('tramo,tasa_hora\n0,0.1\n5,0.2\n')
            with self.assertRaises(ValueError):cargar_m1(f,{'entrenamiento_m1_sombra':'2020–2023'},ref)

    @unittest.skipUnless(shutil.which('node') and (ROOT/'resultados/feria/demo/index.html').exists(),
                         'Requiere Node y la demo generada para ejecutar su JavaScript')
    def test_demo_interactiva_con_datos_reales(self):
        r=subprocess.run(['node',str(ROOT/'tests/test_demo_feria.js'),
                          str(ROOT/'resultados/feria/demo/index.html')],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

    def test_paquete_detecta_archivo_alterado_y_extra(self):
        with tempfile.TemporaryDirectory() as td:
            r=Path(td);f=r/'texto.md';f.write_text('Resultado comprobado\n')
            pd.DataFrame([dict(archivo='texto.md',sha256=sha256(f))]).to_csv(r/'manifiesto.csv',index=False)
            (r/'auditoria.json').write_text(json.dumps({'manifiesto_sha256':sha256(r/'manifiesto.csv')}))
            manifiesto(r)
            (r/'extra.txt').write_text('No inventariado')
            with self.assertRaisesRegex(ValueError,'extra'):manifiesto(r)
            (r/'extra.txt').unlink()
            f.write_text('Resultado distinto\n')
            with self.assertRaisesRegex(ValueError,'alterado'):manifiesto(r)


if __name__=='__main__':unittest.main()
