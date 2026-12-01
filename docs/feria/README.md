# Integración técnica para la feria

Proyecto: **Predicción dinámica de siniestros en carreteras chilenas**.
Encargo de Diego del 26/11/2026, ejecutado con asistencia de Codex sobre el reparto
del plan del equipo. No implica que los demás integrantes hayan ejecutado o
aprobado estas nuevas tareas. La presentación y el póster siguen a cargo de Máximo.

## Acceso rápido

- [Piloto actual y archivos](../../resultados/feria/demo/index.html): abre en Hoy,
  consulta lluvia por internet y recalcula una ventana futura de 12 horas. Permite
  elegir fecha y hora. Los casos histórico y archivado funcionan sin conexión.
  [Uso, fuentes, calendario y límites](piloto_actual.md).
- [Material técnico para Máximo](../../resultados/feria/material_maximo/LEEME.md):
  texto de póster, figuras PNG/SVG, cifras, diccionario, interpretación y guion.
- [Póster aprobado y guardado en Canva](poster_canva.md): respaldo del contenido,
  vista previa, recursos y exportación para impresión.
- [Reparto actualizado para Diego, Vicente, Martín y Cristóbal](plan_cierre_equipo.md):
  tareas restantes, entregables, revisión cruzada y fechas hasta la feria.
- [Protocolo prefijado](../../config/protocolo_feria.md).
- [Plan del equipo para la feria](../planificacion/Plan_feria_Grupo3_2026.pdf).
- [Comprobación de integración](../../resultados/feria/comprobaciones.md).
- [Evaluación con observados: fuentes revisadas, controles y bloqueo actual](evaluacion_observada.md).

## Cierre por tarea prevista

| Tarea | Implementación y evidencia | Estado / pendiente real |
|---|---|---|
| Vicente: calendario y controles | CSV ampliado 04/11–05/12; contraste Nager CL; pruebas de ventana, fuentes faltantes y margen festivo | Ejecutado; conservar bloqueo cercano al 08/12. No hay posición festiva nueva validada |
| Vicente: fuentes de tráfico | Anexo DGC 2026 II auditado por separado, 12 contratos Ruta 5 | No se integra: falta exposición horaria por tramo y vehículo-km |
| Martín: regularización | Grilla de 8 l2, dos folds, 16 convergencias, 32 filas de métricas, curvas y explicación | Ejecutado; no cambia candidata ni usa 2024 para elegir |
| Martín: diseño de la demo | Encargo de Diego del 26/11; interfaz y recursos técnicos ya disponibles | Martín mejorará presentación visual y usabilidad; conservar fechas, datos y conclusiones |
| Cristóbal: métricas y comparador | Nueve métricas originales verificadas para ambos modelos; 732 ventanas civiles, 12 tramos, IC semanal y caso de julio | Ejecutado; la mejora con 12 tramos es incierta |
| Diego: piloto y demo | Emisión M1/Poisson conjunta, reproducción sin red, selector histórico/sombra, capacidad y CSV | Ejecutado técnicamente; falta revisión visual en el equipo de feria y video |
| Máximo: comunicación | Material técnico disponible; póster en plantilla oficial de Canva aprobado por Diego y guardado; rúbrica completa revisada | Continuar edición si hace falta, exportar y revisar PDF, enviar y ensayar; logo en blanco por indicación de Diego |

## Qué muestran los nuevos resultados

Las curvas no justifican cambiar el modelo final. La captura es relativamente
estable en una zona de penalizaciones bajas/moderadas; l2=30 reduce la captura
respecto a 0,3 en ambos folds. La métrica de desvianza no favorece exactamente lo
mismo que la captura. Las brechas train/validación también reflejan años y
poblaciones distintos, por lo que no permiten cuantificar por sí solas sobreajuste.

Con la política entera de 12 tramos por bloque civil de 12 h, Poisson cubre
391/2.605 siniestros (15,01 %) y M1 379/2.605 (14,55 %). Diferencia +0,46 pp,
IC 95 % [-0,11; +1,04]. Incluye cero. No se intercambia con el 19,00 % de captura
global al 5 % de horas-tramo. La captura usa conteos; no es accuracy binaria.

En el ejemplo prefijado del 12/07/2024 12:00–24:00, ambos cubren 2 de 5 siniestros.
Poisson espera 6,344 y M1 4,043 en toda la ruta. Se usan versiones ajustadas hasta
2023. El reajuste M1 2020–2024 se exporta aparte exclusivamente para nuevas emisiones.

El bootstrap conserva pares de modelos y remuestrea semanas de 14 bloques civiles.
No incorpora incertidumbre de reajuste. En DST los bloques civiles pueden tener
11/13 horas reales; el piloto nuevo siempre utiliza 12 horas reales UTC.

## Diseño de la demo: Martín

Por indicación de Diego, la interfaz muestra el trabajo técnico implementado:
predicciones generadas, prioridades, mapa y evolución horaria. En el modo piloto
se retiró la tarjeta «Pendiente» y se muestra el número de tramos priorizados.
La sección visible «Conclusiones y alcance» explica que no disponemos de registros
observados completos de las ventanas de noviembre y que su desempeño con datos
nuevos no se ha medido. La ausencia de esos registros es una limitación de datos;
no debe confundirse con una falla de la interfaz ni con una evaluación realizada.

Martín trabajará sobre `codigo/visualizacion/demo_feria.py`: `PLANTILLA` contiene
HTML, CSS y JavaScript; `construir()` incorpora las tablas verificadas. La salida
`resultados/feria/demo/index.html` es generada: editar únicamente esa copia se
pierde al regenerar y rompe su auditoría. Mantener los modos histórico/piloto,
la fecha de emisión, los conteos decimales, la distinción de políticas y la
conclusión sobre observados no disponibles. No modificar modelos para rediseñar.

Después del cambio, desde la raíz:

```bash
.venv/bin/python proyecto.py demo_feria --sombra resultados/piloto_feria/20261126T170148122268Z
MPLCONFIGDIR=/tmp/siniestros-matplotlib .venv/bin/python proyecto.py material_feria --actualizar
.venv/bin/python proyecto.py verificar_feria --sombra resultados/piloto_feria/20261126T170148122268Z
node tests/test_demo_feria.js resultados/feria/demo/index.html
```

Estos comandos actualizan el HTML, el paquete de Máximo y sus hashes sin entrenar.
Revisar además la apariencia en navegador, tamaño de pantalla de feria y uso sin
conexión. Máximo conserva el diseño del póster, logo y presentación; Martín mejora
la demo. No se atribuye el rediseño a Martín antes de recibirlo.

## Fuentes revisadas

El [índice oficial DGC](https://concesiones.mop.gob.cl/publicaciones/) enlaza
el [anexo del segundo trimestre de 2026](https://concesiones.mop.gob.cl/uploads/sites/4/2026/09/2026_Anexo_Informe_Trimestral_2T.xls).
Se capturó el original de 556.032 bytes (SHA256
`d88657c894ca2e9f06ceebfb66d1aab7bec2d16b7221e78b53191664e416999d`).
Sus hojas contienen transacciones por contrato/trimestre, promedios mensuales
por pórtico y TMD/accidentes agregados. La nota del archivo declara cifras
provisorias al 30/06/2026. No hay IDs, fecha/hora y km de cada accidente para
evaluar la emisión de noviembre. Las columnas 2026 III/IV sin datos y sus totales
cero no acreditan ausencia de accidentes. No se importan al modelo ni se
convierten en exposición por vehículo-km. La captura actual no prueba publicación
histórica; conservar además las notas de cambios en determinadas concesiones.

Se contrastó el calendario con [Nager CL 2026](https://date.nager.at/api/v3/PublicHolidays/2026/CL).
No hay fechas a menos de tres días de un feriado en la cobertura manual ampliada.
La descarga directa de la página Gob.cl ya citada devolvió 403; se conserva ese
fallo y no se afirma haber archivado su contenido. Los originales y registro están
en `data/fuentes/feria/`, excluidos de Git; los hashes y las tablas se versionan en
`resultados/feria/fuentes/`. El anexo original se conserva intacto.

## Reproducción

Desde la raíz, usando `.venv`, con fuentes originales y artefactos locales:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MPLCONFIGDIR=/tmp/siniestros-matplotlib .venv/bin/python proyecto.py regularizacion_feria --salida resultados/feria/regularizacion_reproduccion
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 .venv/bin/python proyecto.py evaluacion_feria --salida resultados/feria/comparacion_reproduccion
.venv/bin/python proyecto.py auditar_fuentes_feria --salida resultados/feria/fuentes_reproduccion
.venv/bin/python proyecto.py verificar_feria --sombra resultados/piloto_feria/20261126T170148122268Z
```

Los experimentos exigen carpetas nuevas y no sobrescriben la evidencia original.
`normalizar_svg_feria --carpeta CARPETA_REGULARIZACION` retira los espacios finales
del XML generado por Matplotlib, dejando registrados ambos hashes en la auditoría.
No cambia CSV, ajustes ni el código con que se ejecutó el experimento.
La grilla es de diagnóstico; no hace falta repetirla para abrir la demo o preparar
el póster. No se han regenerado el notebook ni la presentación de la Entrega III.

La auditoría de fuentes requiere conservar `data/fuentes/feria/registro.json` y
los tres originales descargados con sus hashes. Su origen y URLs constan en
`resultados/feria/fuentes/auditoria.json`; el XLS es independiente del anexo 2024
usado en entrenamiento. La demo y el paquete de Máximo funcionan sin esos originales.

Para emitir una ventana nueva, se necesita conexión, cobertura del calendario
revisado y los dos modelos exportados existentes. La orden siempre emite desde
el instante actual; no permite simular un pronóstico emitido retrospectivamente:

```bash
.venv/bin/python proyecto.py piloto_feria
.venv/bin/python proyecto.py piloto_feria --reproducir resultados/piloto_feria/IDENTIFICADOR_EMISION
.venv/bin/python proyecto.py demo_feria --sombra resultados/piloto_feria/IDENTIFICADOR_EMISION --salida resultados/feria/demo_nueva
```

Las capturas y emisiones permanecen locales y fechadas. Para inspeccionar una
emisión nueva, abrir la demo recién creada; el modo archivado conserva la emisión
del 26/11 y su fecha visible. Desde el 01/12 también existe la vista Hoy, que
consulta pronósticos y usa el motor portátil en el navegador; ver `piloto_actual.md`. Una ventana vencida no se anuncia como alerta vigente.

La demo explica además un límite estructural de la candidata: al ser aditiva en
el logaritmo y carecer de interacciones, hora/calendario comunes modifican el nivel
de conteos, pero no cambian por sí solos el ranking cuando la categoría de lluvia
es igual en toda la ruta. Diferencias de lluvia entre tramos sí pueden cambiarlo.

## Comprobaciones y cierre humano

La base anterior pasó sus 88 pruebas antes del trabajo. La suite ampliada incorpora
controles de capacidad, empates, ausencia de observados, calendario, comparador
y ejecución del JavaScript real con DOM mínimo. Se comprobaron los artefactos
históricos y se reprodujo la emisión original del 14/11 sin tocar su código.
El ZIP se extrae en otra carpeta, verifica sus hashes y ejecuta controles sin red.
Las figuras se revisan visualmente. Ver resultados exactos en la comprobación.

El host de navegador no estuvo disponible: los controles automáticos de JavaScript
no sustituyen una revisión visual en navegador. Quedan prueba real en el computador
de feria/segundo equipo, video, ensayo del grupo y aprobación de la comunicación.
La ausencia de siniestros observados completos continúa pendiente; no se completa
con ceros ni se afirma evaluación prospectiva.
