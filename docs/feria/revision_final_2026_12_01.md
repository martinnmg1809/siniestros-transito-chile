# Revisión final para la feria del 02/12/2026

Proyecto: **Predicción dinámica de siniestros en carreteras chilenas**.
Revisión solicitada por Diego y ejecutada con asistencia de Codex el 01/12/2026.
Base examinada: `c68b2e3daa3c09297a78146fcdd3d801ffa9d3fa`, en `main`, inicialmente
limpia y sincronizada con `origin/main`. Los cambios de esta revisión corrigen
instrucciones del material y registran evidencia; no entrenan ni cambian modelos,
particiones, fuentes originales, predicciones o conclusiones científicas.

## Dictamen y alcance

Las comprobaciones ejecutadas no detectaron un error que invalide los resultados
históricos ni los artefactos del proyecto. Hay evidencia suficiente para explicar
la solución, sus comparadores, sus límites y demostrar el prototipo en la feria.
Esto no certifica validación operativa: faltan siniestros observados completos
para medir el desempeño de las nuevas emisiones.

El cierre de feria todavía exige una prueba visual en el computador que se
llevará, comprobar la carga digital y la impresión, y ensayar la exposición.
No se dan por completadas esas gestiones a partir de las pruebas automáticas.

## Comprobaciones técnicas ejecutadas

| Área | Evidencia y resultado |
|---|---|
| Suite local | 106 pruebas ejecutadas; todas correctas. Incluye controles científicos, de datos, UTC/DST y JavaScript de la demo |
| Copia pública | Archivo de Git extraído en carpeta aislada: 106 pruebas, 105 correctas y una omitida por no incluir una fuente original descargable DGC. Usó el intérprete local; no equivale a otro computador ni a una instalación nueva |
| Cierre científico con artefactos | `verificar_cierre --con-artefactos`: CORRECTO. Integridad, 114 filas de métricas, 36 selecciones, 60 búsquedas, 81 contrastes de captura y 360 deciles conciliados |
| Predicciones originales | Modelos originales y recalibrados de 2023/2024 reproducen sus nueve métricas. Reajuste 2020–2024: 1.000 predicciones válidas y persistencia idéntica |
| Datos y flujo | `cierre_flujo --comprobar`: 14.420 eventos y 255 tramos; 153 con contrato de flujo. No se modifica la cohorte ni se interpreta el proxy como vehículo-km |
| Feria y paquete | `verificar_feria --sombra resultados/piloto_feria/20261126T170148122268Z`: CORRECTO. Curvas, políticas, fuentes, calendarios y auditorías; ZIP extraído y comprobado con JavaScript sin red; emisión original reproducida |
| Notebook único | 54 celdas, 24 de código con ejecución registrada, sin errores de salida y con `CIERRE_NOTEBOOK_CORRECTO`. Sintaxis de todas las celdas válida |
| Notebook autocontenido | ZIP incorporado con manifiesto y 26 archivos cuyos SHA256 coinciden; no incluye modelos preajustados. Notebook y HTML coinciden con los hashes de su auditoría de ejecución |
| Piloto actual | Fuente meteorológica real responde. Motor probado con una captura real reciente para la ventana actual y para el 02/12 a las 10:00 de Chile: 255 tramos y 12 horas reales en cada caso, sin usar siniestros futuros |
| Póster final | PDF local de una página A1, renderizado e inspeccionado. Sin recortes ni solapamientos visibles; identidad, integrantes, Mesa 6, cifras y distinción de políticas correctas |
| Logo enviado | Adjunto PNG descargado del correo enviado: 1.000 × 500 píxeles; relación 2:1 correcta |

No se repitió el entrenamiento completo del notebook. Sus salidas y hashes
constituyen evidencia de la ejecución registrada, no de una nueva corrida integral
en esta revisión. La copia pública excluye insumos locales ignorados por Git;
el notebook conserva sus insumos incorporados para la reproducción de la entrega.

Comandos principales desde la raíz, con `.venv` e insumos locales originales:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MPLCONFIGDIR=/tmp/siniestros-matplotlib .venv/bin/python -m unittest discover -s tests -v
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 .venv/bin/python proyecto.py verificar_cierre --con-artefactos
.venv/bin/python proyecto.py cierre_flujo --comprobar
.venv/bin/python proyecto.py verificar_feria --sombra resultados/piloto_feria/20261126T170148122268Z
```

El parámetro `--sombra` del verificador comprueba el archivo original conservado;
no reincorpora la emisión registrada al selector de la demo.

## Coherencia científica y feedback del profesor

- **Datos:** el caso validado es Ruta 5 Sur, con 255 tramos de 5 km y 14.420
  siniestros de 2020–2024. Se conservan la cuarentena espacial y la exposición
  horaria UTC/DST. El título general no acredita cobertura nacional.
- **Selección:** Poisson con calendario y lluvia, `l2=0,3`, fue seleccionado
  mediante validación anterior a 2024 frente a Gradient Boosting y Random Forest.
  Los 16 ajustes y 32 filas de diagnóstico de regularización responden al feedback;
  no constituyen una nueva selección con 2024.
- **Validación:** entrenamiento 2020–2021/validación 2022 y entrenamiento
  2020–2022/validación 2023. 2024 se declara evaluación histórica reutilizada,
  porque ya fue explorado; no se presenta como prueba intacta.
- **Resultado principal:** captura global al 5 % de horas-tramo de 19,00 % frente
  a 14,89 % de M1; diferencia +4,11 puntos porcentuales, IC 95 % [2,10; 6,08].
- **Decisión con capacidad fija:** 12 de 255 tramos por ventana civil de 12 h:
  15,01 % frente a 14,55 %, diferencia +0,46 puntos, IC 95 % [−0,11; 1,04].
  Incluye cero; no hay evidencia equivalente a la mejora global para esta política.
  Priorizar 12 tramos no significa entrenar con solo esos tramos.
- **Conteos:** O/E de Poisson de 0,772 muestra sobreestimación agregada en 2024.
  La captura y la calibración son aspectos diferentes. Accuracy, precisión, recall,
  F1 y ROC del diagnóstico auxiliar no reemplazan las métricas de conteos.
- **Datos nuevos:** el flujo trimestral DGC no es exposición por conductor. La
  ampliación 2025 se descartó por no acreditar una cohorte vial comparable, no
  simplemente por data leakage. No se inventan observados ni ausencias de siniestros.
- **Uso y negocio:** existe una demostración de priorización y un usuario
  potencial concreto. No se encontraron evidencias de entrevistas, adopción,
  convenios o ahorro económico medido; no presentarlos como logros obtenidos.

Referencias internas: [resultados](../resultados.md),
[interpretación](../cierre/04_interpretacion.md),
[regularización](../../resultados/feria/material_maximo/interpretacion_regularizacion.md),
[política de 12 tramos](../../resultados/feria/comparacion/politica_12_tramos_2024.csv)
y [su intervalo](../../resultados/feria/comparacion/ic_politica_12.csv).
Se revisaron también `G3_Pauta_Evaluación.pdf`, `Guia_poster_para_grupos.pdf`
y `Rubrica_Data_Science.pdf`, proporcionados al proyecto fuera de Git.

## Piloto que se mostrará

Abrir [la demo](../../resultados/feria/demo/index.html) en un navegador con internet.
**Hoy** usa la fecha de Chile y la próxima hora completa, y estima conteos para
12 horas reales. Consulta lluvia pronosticada, no accidentes ni sensores en vivo.
Se actualiza cada 30 minutos mientras la página está abierta y visible; no hay
un servidor trabajando con el navegador cerrado. El modelo no se reentrena.

Antes de exponer, usar **Actualizar pronóstico**, comprobar la ventana y guardar
la emisión JSON. Para actualizar Hoy no es necesario regenerar el HTML. Esta
instrucción estaba desactualizada en el guion; se corrigió el generador y se
regeneró el material y su paquete con las mismas tablas y métricas científicas.
La lectura del material también remite al estado administrativo comprobado,
en lugar de presentar las fechas iniciales de envío como pendientes vigentes.
Tras la corrección volvieron a pasar las 106 pruebas y `verificar_feria` con el
ZIP extraído. Los PNG no cambiaron; los tres SVG regenerados solo difieren en
fecha e identificadores internos, comprobados tras normalizarlos para comparar.

La fuente nueva es ECMWF IFS HRES 9 km vía Open-Meteo; las emisiones archivadas
conservan su fuente original. El cambio no acredita una mejora de precisión.
Una captura vencida, faltante o inválida no se anuncia como pronóstico vigente.
El caso histórico funciona sin conexión con su fecha visible. La cobertura del
calendario revisado llega al 05/12/2026; no extenderla automáticamente.

El acceso automatizado al navegador estuvo indisponible. Las pruebas de Node,
las consultas de red y la equivalencia numérica no certifican apariencia,
descargas ni interacción en el navegador que se usará en feria.
El QR apunta al repositorio; no se acreditó una página pública del piloto alojada
ni se probó el escaneo físico. Una dirección `file:///...` solo sirve en el equipo
que contiene el archivo. Ver [uso y límites del piloto actual](piloto_actual.md).

## Estado comprobado del póster y la organización

Se revisaron los avisos recibidos en el correo institucional y el hilo enviado
por Diego, sin enviar correos ni modificar permisos:

- El 30/11 a las 22:53, Diego envió al encargado de impresión el PDF
  `PosterDSGrupo3Siniestros.pdf` (527.928 bytes) y el logo PNG (62.775 bytes).
  El destinatario reaccionó al correo a las 22:54. Esto acredita envío y una
  reacción del destinatario; no confirma impresión física terminada.
- El último recordatorio amplió el plazo de impresión al 01/12 a las 12:00;
  el envío anterior está dentro de esa ampliación. La lista de pendientes del
  aviso de la tarde del 30/11 era anterior al correo enviado por Diego.
- El aviso de Data Science pide además subir póster y logo PNG 2:1 a Drive para
  la plataforma de evaluación. Es una entrega distinta del correo de impresión.
  La carpeta compartida devolvió «no encontrado/no accesible» con la cuenta
  conectada. **No se puede confirmar ni descartar que los archivos estén subidos.**
- Mesa 6 corresponde al bloque de 10:00–12:00, con llegada a las 09:45, portátil
  y cable/adaptador HDMI. Preparar una explicación de unos cuatro minutos cumple
  el objetivo de 4–5 minutos del aviso y deja espacio a las preguntas.
- La búsqueda del correo a CONASET mostró el mensaje enviado del 18/11 y no
  una respuesta en la cuenta consultada. No se obtuvo una cohorte observada nueva.

La revisión visual corresponde al PDF final local y al contenido vigente de
Canva. Los respaldos de `resultados/feria/poster/` siguen siendo el borrador
aprobado del 26/11 y conservan su auditoría original. No se reemplazan sus hashes
con el PDF final para hacerlos pasar por el mismo artefacto.

## Entorno Python: observación de mantenimiento

La `.venv` local usa Python 3.13.3 y hereda paquetes del sistema.
`pip check` informa dependencias ausentes/conflictivas, incluida la restricción
de Matplotlib 3.8.3 con NumPy 2.2.3 y paquetes ajenos al proyecto. Las pruebas,
los verificadores y una exportación PNG con Matplotlib funcionaron en ese entorno;
eso no convierte su resolución de dependencias en limpia.

Se conserva el entorno funcional. No se reinstalaron paquetes del sistema ni se
rehizo la `.venv` antes de la feria. Para una reproducción desde cero, usar el
entorno aislado fijado en [requirements-reproduccion.txt](../../requirements-reproduccion.txt)
y la [guía de reproducción](../cierre/01_reproducibilidad.md). Abrir el HTML de
la demo no requiere Python. Esta revisión no repitió una instalación desde cero.

## Comprobaciones del equipo antes de salir

| Prioridad | Acción concreta | Responsable de coordinación | Estado |
|---|---|---|---|
| Alta | Abrir la carpeta de entrega con la cuenta correcta y comprobar póster y logo PNG 2:1 | Diego / Máximo | Sin confirmar desde la conexión disponible |
| Alta | Confirmar disponibilidad y retiro del póster impreso | Máximo / Diego | Correo enviado y con reacción; impresión sin confirmar |
| Alta | Abrir Hoy en el portátil de feria, revisar fecha, mapa, selector y ambos botones de descarga; guardar JSON y CSV | Diego / Martín | Falta prueba visual real |
| Alta | Desconectar internet y practicar el caso histórico; copiar el paquete a otro medio y preparar video breve de respaldo | Diego / Martín | No se encontró evidencia de esta prueba ni video de demo entre los archivos revisados |
| Alta | Confirmar diapositivas finales y ensayar cuatro minutos; todos deben responder preguntas | Máximo y todo el equipo | Hay guion y material, pero no se verificó la versión final de feria ni el ensayo |
| Media | Escanear el QR impreso con otro teléfono y comprobar su destino | Vicente / Máximo | Falta prueba física |
| Media | Revisar cifras y frases clave antes de hablar: 19 % no es accuracy, mejora con 12 tramos incierta, conteos no riesgo individual | Cristóbal / Vicente | Evidencia técnica comprobada; defensa oral por ensayar |
| Alta | Llevar cargador, HDMI/adaptador, internet de respaldo y copia local; llegar 09:45 | Todo el equipo | Comprobación humana |

No hacen falta nuevos modelos ni forzar la integración de 2025 para presentar
lo ya construido. El contraste prospectivo con siniestros observados completos
queda como limitación externa explícita y etapa posterior de evaluación.
