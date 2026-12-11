# Piloto con fecha actual y pronóstico actualizado

Por solicitud de Diego del 01/12/2026, la demo abre en **Hoy**, calcula una ventana
de 12 horas reales desde la próxima hora completa y permite elegir fecha y hora.
La zona es `America/Santiago`, aunque el visitante esté en otro país. El caso
histórico conserva sus tablas originales y funciona sin red. Por solicitud de Diego,
la opción «Piloto · emisión registrada» se retiró del selector; sus capturas y
emisiones originales permanecen conservadas como respaldo fuera de la interfaz.

## Uso

1. Abrir `resultados/feria/demo/index.html` en un navegador con internet.
2. Esperar la descarga. Aparecen ventana, fecha de consulta, lluvia prevista,
   conteos esperados, mapa y prioridades. El botón **Hoy** vuelve a la ventana actual.
3. Elegir otra fecha y una hora futura para recalcular, sin entrenar el modelo.
4. **Actualizar pronóstico** consulta otra vez al proveedor. La página lo hace
   automáticamente cada 30 minutos mientras esté abierta y visible. Al volver a
   la pestaña comprueba fecha, vigencia y necesidad de actualizar. No corre un
   servicio de predicción cuando el navegador está cerrado.
5. **Guardar emisión JSON** descarga insumos, respuestas meteorológicas, URLs,
   horas de captura, coeficientes, hash del modelo y predicciones. El CSV exporta
   las prioridades. Conviene conservar el JSON antes de mostrar una emisión en feria.

La página estima **conteos**, no una probabilidad individual de accidente. Cambiar
la capacidad solo cambia la lista seleccionada. La hora y el calendario cambian
el nivel de los conteos; la lluvia espacial puede cambiar las prioridades. No se
introdujeron nuevas interacciones, coeficientes, selección o particiones.

## Fuentes y perfil de la nueva vista

El cálculo usa el mismo `modelo_poisson.json` congelado, su orden de categorías,
los cortes de lluvia 0,1/0,5 mm, tendencia anual y referencia espacial originales.
La referencia M1 es el reajuste 2020–2024 ya auditado para emisiones futuras.
Se conservan las celdas de consulta de 0,25°; las coordenadas son aproximadas.

La **nueva vista** solicita `models=ecmwf_ifs` (ECMWF IFS HRES 9 km) a Open-Meteo,
precipitación horaria en mm y timestamps UTC. La etiqueta del proveedor conserva
el acumulado de la hora anterior, igual que el cálculo original. Es lluvia
pronosticada, no un sensor en tiempo real. La hora de consulta no acredita por sí
sola la inicialización del modelo meteorológico.

El 01/12, al comprobar la fuente anterior `ecmwf_ifs025`, se encontraron valores
de **−0,03 mm** en una celda dentro de la ventana. Se conservó la respuesta local
íntegra y el motor la rechazó. No se corrigieron a cero ni se alteraron emisiones
previas. ECMWF documenta posibles negativos al diferenciar acumulados interpolados;
no se acredita aquí la causa exacta de esa respuesta. Se adoptó el perfil HRES
para esta vista experimental y se comprobó una nueva captura completa. Si también
devuelve faltantes, negativos, unidades inválidas o celdas incompatibles, se bloquea
el cálculo; no hay sustitución automática por otro modelo meteorológico.

- [API ECMWF de Open-Meteo](https://open-meteo.com/en/docs/ecmwf-api): modelos,
  resolución y definición de precipitación.
- [ECMWF: posibles negativos en acumulados interpolados](https://confluence.ecmwf.int/spaces/FCST/pages/114527594/Why+does+accumulated+precipitation+has+sometimes+negative+values).
- [Calendario Nager CL 2026](https://date.nager.at/api/v3/PublicHolidays/2026/CL).

El cambio de entrada meteorológica no constituye una mejora de desempeño medida.
La evaluación histórica mantiene ERA5 y las emisiones anteriores mantienen IFS
0,25°. No se mezclan para afirmar aciertos del piloto actual.

## Fechas, desconexión y trazabilidad

El calendario revisado continúa hasta **05/12/2026**, con el margen de dos días
respecto de feriados y sin posiciones festivas nuevas. Todas las horas de la
ventana deben estar cubiertas: una ventana del 05/12 que termina el 06/12 se
bloquea. La selección se limita además al horizonte del pronóstico. Extender el
calendario requiere una revisión explícita del equipo; no se extrapola como «no».

Desde el 11/12/2026, la demo agrega `config/calendario_piloto_ampliacion.csv`
(11–22/12 y 28–29/12, días ordinarios a más de dos días de 08/12, 25/12 y 01/01),
pendiente de confirmación del responsable del calendario. El calendario original
y su auditoría de fuentes no cambian. Si Hoy no puede calcular un pronóstico, la
página muestra el caso histórico con un aviso explícito en lugar de quedar vacía.

Se conserva solo la última descarga en el almacenamiento local del navegador,
identificada con el hash del modelo. Puede reutilizarse hasta 120 minutos, con
fecha visible. Una falla de red se informa y no se presenta como actualización
exitosa. Si la captura vence, se retiran las estimaciones actuales. El caso histórico
sigue disponible, con su fecha; nunca se presenta como datos de hoy.

Los JSON descargados son un respaldo del navegador, separado de las emisiones
auditadas por el CLI `piloto_feria`. No se admiten automáticamente como evidencia
de evaluación observada. Faltan registros completos de siniestros para medir el
desempeño prospectivo; no se calculan aciertos ni se completan faltantes con cero.

## Comprobaciones

Se ejecuta el JavaScript generado, además del motor separado, desde Node. Las
pruebas contrastan las 255 predicciones y los 12 totales horarios con Python,
cambios de lluvia, UTC/DST, fechas pasadas, feriados, cobertura, errores de red,
capturas vencidas, faltantes y unidades. Una captura real de IFS HRES del 01/12
produjo las mismas estimaciones que Python, con diferencia máxima 1,39e−17.
Las respuestas permiten CORS para acceso desde navegador. La vista previa en
navegador no pudo comprobarse: el host de acceso estaba indisponible. Queda la
revisión visual en el computador de feria, especialmente en móvil y modo sin red.

La generación permanece en `demo_feria.py`, con motor `piloto_vivo.js` e interfaz
`piloto_vivo_ui.js`. Regenerar HTML y material conserva auditorías y paquete:

```bash
.venv/bin/python proyecto.py demo_feria
MPLCONFIGDIR=/tmp/siniestros-matplotlib .venv/bin/python proyecto.py material_feria --actualizar
.venv/bin/python proyecto.py verificar_feria
```
