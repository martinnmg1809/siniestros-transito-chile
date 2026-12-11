"""Figuras, cifras y textos para Máximo, calculados desde evidencia verificada."""
import argparse
import json
from pathlib import Path
import shutil
import zipfile

import numpy as np
import pandas as pd
from demo_feria import verificar_comparacion
from insumos_piloto import sha256
from normalizar_svg_feria import limpiar

RUTA=Path('resultados/feria')


def figuras(salida,original,politica,ic,horas):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colores=['#087f8c','#6D28D9']
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,axs=plt.subplots(1,2,figsize=(11,5),constrained_layout=True)
    for ax,titulo,valores in [(axs[0],'Política global: 5 % de horas-tramo',original.captura5.to_numpy()*100),
                              (axs[1],'Política fija: 12 de 255 tramos por ventana',politica.captura.to_numpy()*100)]:
        bars=ax.bar(['M1 espacial','Poisson clima'],valores,color=colores,width=.6)
        ax.bar_label(bars,labels=[f'{x:.2f} %' for x in valores],padding=5)
        ax.set(title=titulo,ylabel='Siniestros capturados (%)',ylim=(0,24))
        ax.grid(axis='y',alpha=.15)
    fig.suptitle('Misma base histórica, dos políticas de priorización diferentes')
    fig.supxlabel(f'2024 · Ruta 5 Sur · 2.605 siniestros · Diferencia con 12 tramos: {ic.diferencia_pp:.2f} pp; IC 95 % [{ic.ic95_inf_pp:.2f}, {ic.ic95_sup_pp:.2f}]',fontsize=10)
    guardar(fig,salida,'01_politicas_captura',plt)
    fig,axs=plt.subplots(1,2,figsize=(10,4.7),constrained_layout=True)
    for ax,col,titulo in [(axs[0],'mae_12h_calendario','Error absoluto medio del total por ventana'),
                         (axs[1],'observado_esperado','Relación observado / esperado')]:
        vals=original[col].to_numpy()
        bars=ax.bar(['M1 espacial','Poisson clima'],vals,color=colores,width=.6)
        ax.bar_label(bars,labels=[f'{v:.3f}' for v in vals],padding=5)
        ax.set(title=titulo,ylim=(0,max(vals)*1.35),ylabel='Siniestros por ventana' if col.startswith('mae') else 'O/E (ideal agregado = 1)')
        if col=='observado_esperado':ax.axhline(1,ls='--',color='#64748b',lw=1)
    fig.suptitle('La priorización y la escala de conteos se evalúan por separado')
    fig.supxlabel('2024 reutilizado · Ajuste 2020–2023 · Sin recalibración · Ventanas civiles de 12 h',fontsize=10)
    guardar(fig,salida,'02_escala_conteos',plt)
    fig,ax=plt.subplots(figsize=(10,4.8),constrained_layout=True)
    x=np.arange(len(horas))
    for col,label,color in [('esperados_m1','M1','#087f8c'),('esperados_poisson','Poisson','#6D28D9'),('observados','Observados','#182039')]:
        ax.plot(x,horas[col],'o-',color=color,label=label)
    ax.set(xticks=x,xticklabels=[str(pd.Timestamp(t).hour)+':00' for t in horas.inicio_local],
           xlabel='Inicio de hora local',ylabel='Conteos en toda la ruta',
           title='12 julio 2024, 12:00–24:00 · Comparación ilustrativa')
    ax.legend();ax.grid(alpha=.15)
    fig.supxlabel('Ambos modelos cubren 2 de los 5 siniestros con 12 tramos. Este caso no demuestra superioridad.',fontsize=10)
    guardar(fig,salida,'03_caso_historico',plt)


def guardar(fig,salida,nombre,plt):
    fig.savefig(salida/f'{nombre}.png',dpi=220)
    fig.savefig(salida/f'{nombre}.svg')
    limpiar(salida/f'{nombre}.svg')
    plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--salida',type=Path,default=RUTA/'material_maximo')
    p.add_argument('--actualizar',action='store_true',help='Actualizar solo un material previo con manifiesto intacto')
    p.add_argument('--solo-demo',action='store_true',
                   help='Reemplazar solo la copia de la demo en un material intacto, sin redibujar figuras')
    a=p.parse_args()
    comp=RUTA/'comparacion'
    if a.solo_demo:
        from verificar_feria import manifiesto
        manifiesto(a.salida)
        empaquetar(a.salida,comp)
        return
    verificar_comparacion(comp)
    regular=json.loads((RUTA/'regularizacion/auditoria.json').read_text())
    for f,h in regular['salidas_sha256'].items():
        if sha256(RUTA/'regularizacion'/f)!=h:raise ValueError('Curva alterada: '+f)
    t=pd.read_csv('resultados/modelos/metricas.csv')
    base=t[(t.anio_prueba==2024)&(t.particion=='prueba')&(t.cohorte=='ruta_completa')].set_index('modelo').loc[['M1','Poisson_clima']].reset_index()
    politica=pd.read_csv(comp/'politica_12_tramos_2024.csv')
    ic=pd.read_csv(comp/'ic_politica_12.csv').iloc[0]
    horas=pd.read_csv(comp/'horas_historicas.csv')
    curvas=pd.read_csv(RUTA/'regularizacion/curvas.csv')
    convergencia=pd.read_csv(RUTA/'regularizacion/convergencia.csv')
    if len(convergencia)!=16 or not convergencia.convergio.all() or len(curvas)!=32:
        raise ValueError('Diagnóstico de regularización incompleto')
    if a.salida.exists() and a.actualizar:
        from verificar_feria import manifiesto
        manifiesto(a.salida)
    a.salida.mkdir(parents=True,exist_ok=a.actualizar)
    figs=a.salida/'figuras';figs.mkdir(exist_ok=a.actualizar)
    figuras(figs,base,politica,ic,horas)
    for ext in ['png','svg']:
        shutil.copy2(RUTA/f'regularizacion/curvas_regularizacion.{ext}',figs/f'04_regularizacion.{ext}')
    filas=[]
    for _,r in base.iterrows():
        for metric in ['captura5','mae_12h_calendario','observado_esperado','desvianza_por_hora']:
            filas.append(dict(anio=2024,modelo=r.modelo,metrica=metric,valor=r[metric],
                              politica='Global 5 % para captura; total ruta/ventana para MAE',
                              fuente='resultados/modelos/metricas.csv',poblacion='255 tramos; 2605 siniestros'))
    for _,r in politica.iterrows():
        filas.append(dict(anio=2024,modelo=r.modelo,metrica='captura_12_tramos',valor=r.captura,
                          politica='12 tramos enteros por ventana civil',fuente=str(comp/'politica_12_tramos_2024.csv'),
                          poblacion='732 ventanas; 2605 siniestros'))
    pd.DataFrame(filas).to_csv(a.salida/'cifras_verificadas.csv',index=False)
    diccionario=[
        ('Captura global al 5 %','Principal: priorización','Siniestros cubiertos / siniestros evaluables','Presupuesto de horas-tramo; empates fraccionarios; no accuracy'),
        ('Captura de 12 tramos','Complementaria: política de capacidad','Siniestros en tramos seleccionados / total','12 enteros por ventana, desempate por km; indefinida sin eventos'),
        ('MAE total de ventana','Principal: escala de conteos','Promedio |observados totales − esperados totales|','Siniestros por ventana civil; no MAE por tramo'),
        ('O/E','Principal: escala de conteos','Suma observados / suma esperados','O/E < 1: sobreestimación agregada; no calibración local completa'),
        ('Desvianza por hora','Principal: ajuste de conteos','Desvianza Poisson / exposición real tramo-hora','Menor es mejor en población y protocolo comparables'),
        ('Accuracy','Auxiliar: y > 0','(TP + TN) / celdas evaluables','El predominio de ceros puede hacerla alta sin detectar siniestros'),
        ('Precision','Auxiliar: y > 0','TP / (TP + FP)','Proporción de alertas con evento; no es captura de conteos'),
        ('Recall','Auxiliar: y > 0','TP / (TP + FN)','Fracción de celdas positivas detectadas; no igual a captura de eventos'),
        ('F1','Auxiliar: y > 0','2 precision recall / (precision + recall)','Umbral fijado en entrenamiento; no criterio de selección científica'),
        ('ROC-AUC / AP','Auxiliar: ranking binario','Áreas y precisión promedio según implementación','AP se interpreta junto a prevalencia; población y score explícitos')]
    pd.DataFrame(diccionario,columns=['metrica','papel','definicion','interpretacion']).to_csv(a.salida/'diccionario_metricas.csv',index=False)
    bootstrap=pd.read_csv('resultados/modelos/bootstrap.csv')
    b=bootstrap[(bootstrap.anio_prueba==2024)&(bootstrap.cohorte=='ruta_completa')&(bootstrap.modelo=='Poisson_clima')&(bootstrap.referencia=='M1')].iloc[0]
    cv=curvas[curvas.particion=='validacion']
    texto=f'''# Texto base del póster

## Predicción dinámica de siniestros en carreteras chilenas

**Caso validado: Ruta 5 Sur.** Grupo 3 · Mesa 6. Añadir los integrantes, profesor,
logos y encabezado de la plantilla oficial. Máximo conserva la responsabilidad de
diseño y entrega; este material técnico no constituye el póster final aprobado.

### Problema y objetivo
Los mapas históricos muestran dónde se han concentrado los siniestros. Estudiamos
cómo incorporar hora, calendario y lluvia para estimar conteos por tramo y apoyar
la priorización de vigilancia en ventanas de 12 horas.

### Datos y método
14.420 siniestros de 2020–2024, 255 tramos de 5 km. Se aplicaron controles de
ubicación, cuarentena y exposición horaria por cambios de horario. Se compararon
Poisson, Gradient Boosting y Random Forest mediante validación temporal expansiva.
Poisson_clima, l2=0,3, fue seleccionado con evidencia anterior a 2024 y una regla
de simplicidad. El proxy vehicular se estudió, pero la candidata no lo utiliza.

### Resultados: declarar siempre la política
- **Captura global al 5 % en 2024:** Poisson {base.iloc[1].captura5*100:.2f} % frente
  a M1 {base.iloc[0].captura5*100:.2f} %. Diferencia {b.diferencia_pp:.2f} pp;
  IC 95 % [{b.ic95_inf_pp:.2f}, {b.ic95_sup_pp:.2f}]. No es accuracy.
- **12 tramos enteros por ventana:** Poisson {politica.iloc[1].captura*100:.2f} %
  frente a M1 {politica.iloc[0].captura*100:.2f} %, sobre 732 ventanas. Diferencia
  {ic.diferencia_pp:.2f} pp; IC 95 % [{ic.ic95_inf_pp:.2f}, {ic.ic95_sup_pp:.2f}].
  La mejora bajo esta política es incierta: el intervalo incluye cero.
- **Conteos:** Poisson presenta MAE total por ventana de
  {base.iloc[1].mae_12h_calendario:.3f} y O/E {base.iloc[1].observado_esperado:.3f}.
  Sobreestima el total agregado; priorizar y calibrar conteos son objetivos distintos.

### Iteración desde el feedback
Se ejecutaron 16 ajustes de regularización en dos particiones temporales, con
convergencia en todos. Se distinguieron métricas de conteos y diagnósticos binarios,
se compararon políticas con igual capacidad y se construyó una demo sin conexión.

### Demostración y límites
El caso del 12/07/2024 utiliza modelos ajustados hasta 2023 y reanálisis ERA5:
ambos cubren 2 de 5 siniestros con 12 tramos. Una emisión nueva en sombra congela
pronóstico ECMWF y prioridades de ambos modelos. No disponemos de registros
observados completos de esas ventanas para medir su desempeño con datos nuevos.
2024 ya se exploró y no es prueba completamente independiente. Faltan exposición
vehicular real, resultados operativos completos y validación de la extrapolación a
2026. El alcance validado no abarca todas las carreteras del país.
'''
    (a.salida/'texto_poster.md').write_text(texto)
    interpretacion=f'''# Interpretación de regularización

Se ajustaron 8 valores de l2 en cada ventana, sin usar 2024 para seleccionar.
Todos los ajustes convergieron. Los CSV contienen 16 diagnósticos y 32 filas de
métricas (train y validación). Las configuraciones 0,3/3 reproducen las capturas
originales de cada fold a tolerancia rtol=1e-8, atol=1e-10.

En validación 2022, la captura va de {cv[cv.anio_validacion==2022].captura5.min()*100:.3f} %
a {cv[cv.anio_validacion==2022].captura5.max()*100:.3f} %; en 2023, de
{cv[cv.anio_validacion==2023].captura5.min()*100:.3f} % a
{cv[cv.anio_validacion==2023].captura5.max()*100:.3f} %.
La captura cambia poco con penalizaciones bajas/moderadas y cae con l2=30
respecto a 0,3 en ambos años. La desvianza de validación favorece una zona distinta
de la captura: las métricas estudian aspectos diferentes.

La captura de train supera a validación, con diferencias de población y época.
Esto muestra optimismo de entrenamiento y generalización limitada; no basta para
atribuir toda la diferencia a sobreajuste. Una penalización extrema tampoco
resuelve el cambio temporal. No se cambió la candidata ni se eligió un nuevo
parámetro con estos gráficos posteriores al desarrollo.
'''
    (a.salida/'interpretacion_regularizacion.md').write_text(interpretacion)
    (a.salida/'guion_demo.md').write_text('''# Guion de demostración (aproximadamente 80 segundos)

1. «Imaginemos que podemos priorizar 12 de los 255 tramos durante las próximas
   12 horas. Esa capacidad representa el 4,71 % de la red analizada.»
2. Abrir el modo histórico, mantener 12 tramos y mostrar ambos métodos.
   «M1 mantiene una referencia espacial. Poisson incorpora hora, calendario,
   lluvia y tendencia. Ambos predicen para toda la ruta; aquí vemos las prioridades.»
3. «En este ejemplo, ambos cubren 2 de los 5 siniestros. Poisson estima 6,34 en
   toda la ruta y M1 4,04. El caso permite entender la decisión; no demuestra que
   Poisson siempre gane. La evaluación anual aparece debajo con su incertidumbre.»
4. Cambiar brevemente la capacidad y volver a 12. «Esto cambia la selección,
   sin volver a entrenar ni modificar las predicciones.»
5. Volver a Hoy. «Esta vista consulta la lluvia pronosticada y recalcula las
   próximas 12 horas con el mismo modelo. La fecha y la descarga están visibles.
   Podemos guardar la emisión; aún faltan registros completos para medir aciertos.»
6. «El siguiente paso es evaluar varias ventanas con registros completos. La
   herramienta apoya una priorización; todavía no es un sistema operativo validado.»

Antes de la feria: comprobar la demo en el computador que llevarán. En Hoy,
usar «Actualizar pronóstico», comprobar la ventana y guardar la emisión JSON.
No hace falta regenerar el HTML para actualizar esa vista. Sin conexión, mostrar
el caso histórico con su fecha; no presentarlo como pronóstico vigente.
''')
    (a.salida/'preguntas_defensa.md').write_text('''# Preguntas para preparar la defensa

- **¿Predice exactamente cuándo ocurrirá un accidente?** Estima una media de
  conteos por tramo/hora y permite ordenar prioridades; hay incertidumbre.
- **¿El 19 % es accuracy?** Es captura de siniestros con presupuesto global del
  5 % de horas-tramo, una métrica distinta de clasificación y de 12 tramos fijos.
- **¿Siempre mejora al mapa estático?** No. Con 12 tramos, la diferencia anual
  es pequeña y su IC incluye cero; en el caso de julio ambos cubren 2 de 5.
- **¿Por qué Poisson si otro modelo tiene mejor cifra en 2024?** La selección
  se fijó con 2022/2023 y regla de simplicidad, antes de esa comparación.
- **¿Se sobreajustó?** Hay brechas train/validación. Las nuevas curvas muestran
  sensibilidad a l2, pero las diferencias temporales también importan. No se
  concluye el grado de sobreajuste por una métrica aislada.
- **¿La lluvia causa los siniestros?** El modelo encuentra asociaciones
  condicionales; el diseño no demuestra causalidad ni riesgo por conductor.
- **¿La hora cambia por sí sola el ranking?** Este Poisson es aditivo en el
  logaritmo, sin interacciones. Hora y calendario comunes cambian el nivel de
  conteos; con la misma categoría de lluvia en toda la ruta conservan el orden
  espacial. Diferencias de lluvia entre tramos sí pueden cambiar prioridades.
- **¿Qué pasó con el flujo?** El proxy DGC tiene agregación contractual y
  trimestral y no mejoró consistentemente. El anexo 2026 conserva ese límite.
- **¿Por qué no 2025?** No se acreditó una asignación vial comparable; quedó
  fuera por calidad de ubicación, no por ser información nueva en sí misma.
- **¿Qué representa la emisión nueva?** Funcionamiento técnico en sombra con
  datos meteorológicos disponibles al emitir; faltan resultados completos.
- **¿Qué requiere uso operativo?** Más ventanas con observados completos,
  evaluación de pronóstico frente a reanálisis, calibración y una validación de
  recursos, traslados y ubicaciones físicas con una institución usuaria.
''')
    (a.salida/'LEEME.md').write_text('''# Material técnico para Máximo

Leer primero `texto_poster.md`. Usar cifras y figuras con sus políticas y límites.
`figuras/01_politicas_captura` separa las dos políticas; `02_escala_conteos` explica
la calibración; `03_caso_historico` acompaña la demo y `04_regularizacion` responde
al feedback. Los PNG son de alta resolución y los SVG son vectoriales.

`guion_demo.md` y `preguntas_defensa.md` preparan la presentación. El diccionario
separa evaluación de conteos y diagnóstico binario. Las cifras se recalculan desde
las tablas; la revisión gráfica y aprobación final del póster corresponden al equipo.

Abrir `demo/index.html` del paquete en un navegador. No requiere instalar Python
ni entrenar. La vista Hoy consulta lluvia por internet y recalcula las próximas
12 horas; el caso histórico funciona sin conexión. La fuente nueva
es ECMWF IFS HRES 9 km; no cambia las emisiones originales ni demuestra aciertos.
El calendario revisado llega al 05/12/2026. Ver `docs/feria/piloto_actual.md` en el
repositorio para alcance, actualización y respaldo JSON.

Mantener encabezado e identidad institucional, color #6D28D9, Mesa 6 e integrantes.
El correo de impresión y la carga digital de póster y logo PNG 2:1 son gestiones
distintas. Consultar `docs/feria/poster_canva.md` y la revisión final del 01/12
para el estado comprobado; no deducir la carga o impresión a partir de este paquete.
Martín mejorará el diseño de la demo desde `codigo/visualizacion/demo_feria.py`,
conservando datos, fechas y conclusiones sobre los observados no disponibles.
El diseño del póster, logo y archivos de envío quedan a cargo de Máximo.
''')
    empaquetar(a.salida,comp,a.actualizar)


def empaquetar(salida,comp,actualizar=True):
    """Copiar la demo vigente y rehacer manifiesto, auditoría y ZIP del material."""
    # La demo ya verificó sus tablas; aquí se exige que su auditoría concilie con el HTML.
    da=json.loads((RUTA/'demo/auditoria.json').read_text())
    if sha256(RUTA/'demo/index.html')!=da['salidas_sha256']['index.html']:
        raise ValueError('La demo no concilia con su auditoría')
    demo=salida/'demo';demo.mkdir(exist_ok=actualizar)
    shutil.copy2(RUTA/'demo/index.html',demo/'index.html')
    archivos=sorted(f for f in salida.rglob('*') if f.is_file() and f.name not in ['manifiesto.csv','auditoria.json'])
    pd.DataFrame([dict(archivo=str(f.relative_to(salida)),sha256=sha256(f)) for f in archivos]).to_csv(salida/'manifiesto.csv',index=False)
    audit=dict(creacion_utc=pd.Timestamp.now(tz='UTC').isoformat(),codigo_sha256=sha256(__file__),
               fuentes_sha256={str(f):sha256(f) for f in [comp/'auditoria.json',RUTA/'regularizacion/auditoria.json',RUTA/'demo/auditoria.json',Path('resultados/modelos/metricas.csv'),Path('resultados/modelos/bootstrap.csv')]},
               manifiesto_sha256=sha256(salida/'manifiesto.csv'),
               estado='Material técnico preparado; no acredita carga digital, impresión ni ensayo del equipo')
    (salida/'auditoria.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    paquete=RUTA/'paquete_maximo.zip'
    with zipfile.ZipFile(paquete,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(salida.rglob('*')):
            if f.is_file():z.write(f,str(f.relative_to(salida)))
    print('Material:',salida,'; paquete:',paquete)


if __name__=='__main__':main()
