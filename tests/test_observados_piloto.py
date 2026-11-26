"""Las pruebas usan datos sintéticos explícitos; nunca son resultados del piloto."""
import copy
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import proyecto
from evaluar_piloto_observado import validar, evaluar
from insumos_piloto import sha256


class ObservadosTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.a={'inicio_utc':'2026-11-14T22:00Z','fin_utc':'2026-11-15T10:00Z'}
        self.tramos=np.array([0,5]) # Dominio sintético reducido para probar los controles.
        (self.root/'evidencia.txt').write_text('Documento ficticio para pruebas unitarias, no una fuente real.')
        self.meta=dict(cobertura_completa=True,incluye_siniestros_no_fatales=True,
                       ubicacion_vial_acreditada=True,revision_aceptada=True,fuente='PRUEBA',
                       institucion='Institución ficticia',url_origen='https://example.org/prueba',
                       responsable_revision='Revisor de prueba',nota_revision='Fixture sintético',
                       ruta='RUTA 5 SUR',tramos_cubiertos=[0,5],inicio_cobertura_utc=self.a['inicio_utc'],
                       fin_cobertura_utc=self.a['fin_utc'],corte_confirmado_hasta_utc=self.a['fin_utc'],
                       fecha_revision_utc='2026-11-16T00:00Z',evidencia_cobertura_archivo='evidencia.txt',
                       evidencia_cobertura_sha256=sha256(self.root/'evidencia.txt'))
        self.ahora='2026-11-17T00:00Z'

    def datos(self,filas):
        d=pd.DataFrame(filas,columns=['id','instante_utc','tramo','fuente'])
        d.to_csv(self.root/'observaciones.csv',index=False)
        self.meta['observaciones_sha256']=sha256(self.root/'observaciones.csv')
        self.meta['total_siniestros_ventana']=len(d)
        return d

    def comprobar(self,d):
        return validar(self.meta,d,self.a,self.tramos,self.root,self.ahora)

    def test_csv_vacio_sin_cobertura_no_equivale_a_cero(self):
        d=self.datos([]);self.meta['cobertura_completa']=False
        with self.assertRaisesRegex(ValueError,'cobertura completa'):self.comprobar(d)

    def test_cero_confirmado_y_con_fuente_se_admite(self):
        d=self.datos([])
        np.testing.assert_array_equal(self.comprobar(d),[0,0])

    def test_contar_solo_tras_cobertura_y_conservar_tramos_sin_eventos(self):
        d=self.datos([['A','2026-11-14T22:00Z',5,'PRUEBA'],['B','2026-11-15T01:30Z',5,'PRUEBA']])
        np.testing.assert_array_equal(self.comprobar(d),[0,2])

    def test_duplicados_y_tramos_desconocidos_rechazados(self):
        for filas in [[['A','2026-11-14T22:00Z',5,'PRUEBA'],['A','2026-11-14T23:00Z',5,'PRUEBA']],
                      [['A','2026-11-14T22:00Z',10,'PRUEBA']]]:
            with self.subTest(filas=filas):
                with self.assertRaises(ValueError):self.comprobar(self.datos(filas))

    def test_fin_exclusivo_fecha_sin_zona_y_ventana_sin_terminar(self):
        for instante in ['2026-11-15T10:00Z','2026-11-14T21:59Z','2026-11-14T23:00']:
            with self.subTest(instante=instante):
                with self.assertRaises(ValueError):self.comprobar(self.datos([['A',instante,0,'PRUEBA']]))
        d=self.datos([]);self.ahora='2026-11-15T09:00Z'
        with self.assertRaisesRegex(ValueError,'todavía no termina'):self.comprobar(d)

    def test_corte_insuficiente_fuente_parcial_y_totales_inconsistentes(self):
        d=self.datos([['A','2026-11-14T23:00Z',0,'PRUEBA']]);base=copy.deepcopy(self.meta)
        for campo,valor in [('corte_confirmado_hasta_utc','2026-11-15T09:00Z'),
                            ('incluye_siniestros_no_fatales',False),('tramos_cubiertos',[0]),
                            ('total_siniestros_ventana',0)]:
            with self.subTest(campo=campo):
                self.meta=copy.deepcopy(base);self.meta[campo]=valor
                with self.assertRaises(ValueError):self.comprobar(d)

    def test_evidencia_u_observaciones_alteradas_impiden_evaluar(self):
        d=self.datos([])
        (self.root/'evidencia.txt').write_text('Documento modificado')
        with self.assertRaisesRegex(ValueError,'evidencia.*alterada'):self.comprobar(d)
        self.meta['evidencia_cobertura_sha256']=sha256(self.root/'evidencia.txt')
        (self.root/'observaciones.csv').write_text('Otro contenido')
        with self.assertRaisesRegex(ValueError,'observaciones.*hash'):self.comprobar(d)

    def escenario_evaluacion(self):
        tramos=np.arange(15)*5
        self.datos([['A','2026-11-14T23:00Z',0,'PRUEBA'],
                    ['B','2026-11-15T01:00Z',50,'PRUEBA'],
                    ['C','2026-11-15T02:00Z',70,'PRUEBA']])
        self.meta['tramos_cubiertos']=tramos.tolist()
        emision=self.root/'emision';emision.mkdir()
        (emision/'auditoria.json').write_text('Emisión ficticia de prueba')
        self.meta['emision_auditoria_sha256']=sha256(emision/'auditoria.json')
        (self.root/'cobertura.json').write_text(json.dumps(self.meta))
        a={**self.a,'auditoria_m1':{}}
        plan=pd.DataFrame(dict(tramo=tramos,esperados_m1=np.full(15,.1),esperados_12h=np.full(15,.2),
                               seleccionado_m1=np.arange(15)<12,seleccionado_poisson=np.arange(15)>=3))
        return emision,a,plan

    def test_caso_sintetico_admitido_calcula_captura_y_error_sin_mae_general(self):
        emision,a,plan=self.escenario_evaluacion();salida=self.root/'salida'
        with patch('evaluar_piloto_observado.leer_emision',return_value=(a,plan)), redirect_stdout(io.StringIO()):
            evaluar(emision,self.root,salida)
        t=pd.read_csv(salida/'metricas_ventana.csv')
        np.testing.assert_allclose(t.captura,[2/3,2/3])
        np.testing.assert_allclose(t.error_absoluto_ventana,[1.5,0],atol=1e-12)
        self.assertFalse(any('mae' in c.lower() for c in t.columns))

    def test_cohorte_no_admitida_no_escribe_resultados(self):
        emision,a,plan=self.escenario_evaluacion();salida=self.root/'salida'
        self.meta['revision_aceptada']=False
        (self.root/'cobertura.json').write_text(json.dumps(self.meta))
        with patch('evaluar_piloto_observado.leer_emision',return_value=(a,plan)):
            with self.assertRaises(ValueError):evaluar(emision,self.root,salida)
        self.assertFalse(salida.exists())


if __name__=='__main__':unittest.main()
