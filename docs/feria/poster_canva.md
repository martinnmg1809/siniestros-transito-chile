# Póster editable para la feria

## Estado comprobado al 01/12/2026

El equipo continuó el diseño original y añadió el logo FARO. Se revisó el PDF
final `PosterDSGrupo3Siniestros.pdf`: una página A1, sin recortes visibles y con
cifras coherentes con las tablas. Diego envió ese PDF y el logo al encargado de
impresión el 30/11 a las 22:53; hubo una reacción del destinatario. El logo adjunto
es PNG de 1.000 × 500 píxeles, relación 2:1. No se acredita impresión terminada
ni carga en la carpeta de Drive, que es un trámite distinto y no fue accesible.

La [revisión final](revision_final_2026_12_01.md) detalla comprobaciones, horario
y pendientes. Las secciones siguientes documentan la preparación del **26/11**;
sus recursos y hashes son el respaldo de aquel borrador, no el PDF final enviado.
El diseño de Canva sigue siendo el mismo, sin duplicarlo ni sustituir su auditoría.

## Borrador y respaldo del 26/11/2026

**Predicción dinámica de siniestros en carreteras chilenas**. El 26/11/2026,
por encargo de Diego y con asistencia de Codex, se completó el borrador en Canva.
Diego revisó la vista previa y autorizó guardarlo. La versión guardada se volvió
a leer: sus textos y elementos coinciden con el borrador aprobado.

El diseño tiene una página y su identificador es `DAHcCV2MjaY`. El enlace de
edición se entregó en el chat del proyecto; no se publica en Git para evitar
difundir un acceso de colaboración. Máximo puede continuar la edición desde ese
enlace. No se creó una segunda versión del diseño.

## Plantilla y contenido

Se importó `Poster_Data_Science_Canva_A1.pptx`, proporcionado por Diego junto con
la guía, la referencia PDF y la rúbrica completa de Data Science. El PDF de
referencia se usó para revisar el diseño; la base editable es el PPTX para Canva.
Los originales permanecen fuera del repositorio y sus hashes se registran en la
[auditoría del póster](../../resultados/feria/poster/auditoria.json).

- Formato de trabajo A1: 59,4 × 84,1 cm; impresión ampliada a A0: 84,1 × 118,9 cm.
- Color de la asignatura: `#6D28D9`. Se conservaron los logos institucionales y la
  banda de Data Science, incluidas sus posiciones y proporciones.
- Nombre oficial, alcance Ruta 5 Sur, cinco correos institucionales confirmados
  por Diego, profesor Andrés Jiménez y Mesa 6.
- El espacio del **logo del proyecto queda en blanco por indicación de Diego**;
  se eliminó el recuadro gris de la plantilla. No se generó un logo.
- 281 palabras editables, además de las etiquetas del gráfico. Se reemplazaron
  los textos guía por problema, datos, preparación, modelo, validación,
  hallazgos, límites, diferenciación, próximos pasos y conclusiones.

[Vista previa aprobada](../../resultados/feria/poster/vista_previa_aprobada.png)
· [Texto editable de respaldo](../../resultados/feria/poster/contenido_poster.md)
· [Gráfico en alta resolución](../../resultados/feria/poster/comparacion_poster.png)
· [QR del repositorio](../../resultados/feria/poster/qr_repositorio.png).

La vista previa corresponde al borrador aprobado y sirve para consultar la
composición. No sustituye un PDF de impresión. El QR abre el repositorio, desde
cuyo README se accede a la demo y a sus instrucciones; no representa un servicio
de alertas en tiempo real.

## Coherencia con los resultados

El gráfico distingue dos políticas de selección de la evaluación histórica
reutilizada de 2024. No son métricas de acierto de las emisiones de noviembre:

| Política | Mapa estático M1 | Poisson con calendario y lluvia | Diferencia e IC 95 % |
|---|---:|---:|---|
| Global, 5 % de horas-tramo | 14,89 % | 19,00 % | +4,11 pp [2,10; 6,08] |
| 12 tramos enteros por ventana civil de 12 h | 14,55 % | 15,01 % | +0,46 pp [−0,11; 1,04] |

Fuentes: [métricas originales](../../resultados/modelos/metricas.csv),
[bootstrap global](../../resultados/modelos/bootstrap.csv),
[política de 12 tramos](../../resultados/feria/comparacion/politica_12_tramos_2024.csv)
y [su intervalo](../../resultados/feria/comparacion/ic_politica_12.csv).
El gráfico se construyó desde esos CSV sin entrenar ni cambiar modelos.
El intervalo con 12 tramos incluye cero. El O/E de Poisson, 0,772, indica
sobreestimación del conteo agregado en 2024. La lluvia histórica es reanálisis;
el proxy DGC no es exposición vehicular. El póster expresa que no hay observados
completos para medir las emisiones del piloto 2026.

## Correspondencia con la rúbrica completa

La rúbrica recibida contiene seis ítems de igual valor, con un máximo de 24 puntos.
Su lectura sustituye la incertidumbre anterior sobre el contenido de la carpeta.

| Ítem | Evidencia incorporada | Preparación que corresponde al equipo |
|---|---|---|
| Problema y valor | Priorización de vigilancia en Ruta 5 Sur y 14.420 registros analizados | Explicar quién usaría las prioridades y para qué decisión |
| Diferenciación | Comparación con mapa estático y conteos por ventana | Demostrar la diferencia entre conteos y ranking |
| Potencial de uso | Equipos de fiscalización como usuarios potenciales y prueba institucional propuesta | No presentar como realizadas entrevistas, alianzas o adopción sin evidencia |
| Comunicación | Relato breve y gráfico con las dos políticas | Ensayar y asegurar que todos respondan preguntas |
| Datos | Fuentes, tamaño, limpieza, cuarentena y particiones temporales | Justificar límites del flujo, ubicación, UTC/DST y 2024 reutilizado |
| Modelo y resultados | Poisson, modelos comparados, referencia, métricas, IC y límites | Mostrar la demo y explicar la incertidumbre de la mejora con 12 tramos |

La visita prevista es de cuatro minutos de presentación, tres de preguntas y
tres de feedback. El póster apoya la explicación; no reemplaza el ensayo ni la
prueba del computador de feria. El trabajo de diseño de la demo continúa a cargo
de Martín y la comunicación de feria a cargo de Máximo.

## Procedimiento original de exportación y entrega: Máximo

Estado histórico del 26/11; consultar la actualización del 01/12 al inicio.
El aviso posterior amplió el plazo de impresión al 01/12 a las 12:00.

1. Abrir el diseño guardado en Canva desde el enlace del chat. Revisar el texto
   al ampliar, las etiquetas del gráfico y el QR desde otro dispositivo. Si se
   hacen cambios, conservar la distinción entre políticas y los límites del piloto.
2. Descargar desde Canva como **PDF para impresión**. La herramienta conectada
   no permitió exportar ese archivo en esta ejecución: todavía no se ha generado
   ni enviado el PDF final.
3. Comprobar que el PDF tiene una página, mantiene proporciones, incluye el QR y
   no presenta textos cortados. La plantilla A1 está preparada para ampliarse a
   A0 al imprimir, sin deformarla.
4. La guía entregada indica enviar el PDF a **jorge.zambrano@mail.udp.cl hasta el
   domingo 29/11/2026** para impresión por la Escuela. El envío corresponde al
   equipo; no se ha enviado un correo desde esta tarea.

No se modificaron el notebook, las predicciones, el protocolo ni la demo para
preparar el póster. Las comprobaciones de esta actualización fueron contenido
guardado, identidad institucional, cifras contra CSV, recursos y enlaces locales;
no se repitieron entrenamientos ni se afirma una ejecución nueva de toda la suite.
