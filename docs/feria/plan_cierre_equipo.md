# Plan de cierre para los cuatro integrantes técnicos

**Predicción dinámica de siniestros en carreteras chilenas**. Actualización
propuesta el 26/11/2026 para Diego, Vicente, Martín y Cristóbal. Máximo conserva
el póster y la presentación. Este reparto describe trabajo pendiente; no implica
que los integrantes lo hayan aceptado o ejecutado.

[PDF para compartir](../planificacion/Plan_cierre_feria_4_integrantes_2026.pdf).

## Punto de partida

El modelamiento, la selección temporal, la comparación histórica, los diagnósticos
de regularización y la emisión en sombra están implementados. El póster ya tiene
un borrador aprobado y guardado en Canva. Falta cerrar el diseño de la demo,
probarla en equipos reales, revisar toda la comunicación y ensayar.

El desempeño de las emisiones nuevas no se ha medido: siguen faltando siniestros
observados completos. Es una dependencia externa, no una tarea de programación
que podamos dar por resuelta. La feria puede mostrar la evaluación histórica
y la emisión experimental fechada, con esta limitación explícita.

## Reparto y condiciones de cierre

### Diego: integración, funcionamiento y respaldo

- Recibir los cuatro entregables y revisar que correspondan a la misma versión.
  Integrar cambios compatibles sin sobrescribir aportes de los demás.
- Probar la demo final en el computador de feria y en un segundo equipo: abrir
  sin internet, alternar histórico/piloto, cambiar capacidad, consultar mapa y
  curvas, exportar CSV y comprobar que no haya errores visibles.
- Regenerar y verificar el paquete después del rediseño, siguiendo los comandos
  de la [guía de feria](README.md). Registrar versión, fecha, equipos probados,
  fallos y correcciones. Una prueba automática no sustituye esta revisión real.
- Grabar un recorrido de 80-90 segundos con la versión final y preparar copias
  locales/USB, cargador, HDMI y adaptador si corresponde.
- Coordinar con Máximo exportación/envíos y el ensayo. Si se decide emitir otra
  ventana, hacerlo desde la hora real con fuentes y controles válidos, archivar
  la captura y conservar la demo anterior como respaldo.

**Entregable:** paquete final, registro de comprobaciones y video de respaldo.
**Cierre propuesto:** pruebas y video el 28/11; congelar código el 30/11.
**Aceptación:** demo sin conexión en dos equipos y cifras coherentes con el visto
bueno de Cristóbal. Una emisión nueva actualiza insumos fechados; no cambia modelos.

### Vicente: datos, límites y comprensión de uso

- Preparar una ficha breve usando la evidencia existente: CONASET 2020-2024,
  14.420 siniestros, 255 tramos, cuarentena, particiones temporales y UTC/DST.
  Explicar por qué 2025 quedó fuera y qué cubre el proxy DGC en 153 tramos.
- Confirmar que el calendario ya revisado cubre la ventana que se vaya a emitir
  para la feria y su margen festivo. No modificarlo ni repetir el EDA por rutina.
- Comprobar que las pantallas distinguen lluvia histórica de pronóstico emitido,
  conteos esperados de observados y Ruta 5 Sur del alcance nacional del título.
- Hacer una prueba breve de comprensión con una persona ajena al grupo: pedirle
  que identifique horizonte, tramos priorizados y conteo esperado. Anotar dudas
  y mejoras. Esta prueba no acredita adopción ni validación institucional.
- Revisar si llegó respuesta de CONASET y entregar a Diego cualquier fuente nueva.
  Solo se evaluará si acredita cobertura, fechas y ubicación; sin ella se mantiene
  el límite documentado y no se sustituyen faltantes por cero.

**Entregable:** ficha de datos para la defensa y notas de la prueba de comprensión.
**Cierre propuesto:** ficha el 27/11; revisión con Cristóbal el 28/11.
**Aceptación:** cada afirmación remite a evidencia y los límites se explican en
lenguaje claro. No se reabre la integración 2025 sin evidencia nueva.

### Martín: diseño y usabilidad de la demo

- Mejorar jerarquía visual, tamaños, contraste, etiquetas y distribución para el
  monitor de feria, conservando mapa, curvas, comparador y exportación.
- Mantener visibles la fecha y la condición archivada de la emisión, los modos
  histórico/piloto y la conclusión sobre observados no disponibles.
- Revisar que cambiar capacidad actualiza las prioridades y que los controles
  se entienden. Los conteos del modelo permanecen fijos al cambiar esa capacidad.
- Editar `codigo/visualizacion/demo_feria.py`, que genera el HTML; no modificar
  solo la copia generada. Coordinar la regeneración y sus hashes con Diego.
- Entregar capturas de buena resolución a Máximo después de probar el diseño.
  No alterar modelos, métricas, particiones o reglas de selección por estética.

**Entregable:** generador actualizado, demo revisada en navegador y capturas.
**Cierre propuesto:** primera versión el 27/11; entrega final el 28/11.
**Aceptación:** controles legibles y funcionales, sin pérdida de información ni
cambios científicos. Diego reproduce la salida y confirma el uso sin conexión.

### Cristóbal: resultados, coherencia y defensa técnica

- Cotejar póster, demo y láminas contra los CSV existentes; dejar una ficha única
  con cifra, unidad, política, periodo y fuente. Revisar las láminas cuando Máximo
  las entregue, antes del ensayo.
- Explicar la diferencia entre captura global (19,00 % frente a 14,89 %) y
  selección de 12 tramos por ventana (15,01 % frente a 14,55 %). En esta última,
  el IC 95 % de la diferencia incluye cero: no hay mejora concluyente.
- Explicar O/E=0,772, sobreestimación de conteos, validación temporal, 2024
  reutilizado y selección anterior a 2024. Conservar Poisson_clima y su l2=0,3.
- Revisar el guion de preguntas ya disponible y preparar diez respuestas breves:
  utilidad, Poisson, sobreajuste, regularización, clima, flujo, métricas, 12 tramos,
  alcance y ausencia de observados del piloto. Distinguir conteos del diagnóstico
  binario auxiliar; el 19 % no es accuracy.
- Hacer revisión cruzada de la ficha de Vicente y dar a Máximo las cifras y
  conclusiones autorizadas por la evidencia, sin inventar resultados nuevos.

**Entregable:** ficha de cifras verificadas, revisión de comunicación y diez respuestas.
**Cierre propuesto:** ficha y respuestas el 27/11; visto bueno del póster el 28/11.
**Aceptación:** ninguna cifra cambia de significado entre pantalla, póster y relato;
las conclusiones distinguen evidencia histórica y desempeño prospectivo no medido.

## Calendario y dependencias

Las fechas intermedias siguientes son propuestas de organización. Los plazos
de envío proceden de la guía y avisos ya revisados, recogidos en el plan del 23/11.
El correo organizativo del 23/11 se volvió a leer el 26/11 y recuerda el montaje,
HDMI, presentación y carga adicional. Revalidar cualquier aviso posterior.

| Fecha | Resultado esperado | Responsable |
|---|---|---|
| Jueves 26/11 | Confirmar reparto y trabajar sobre la versión actual | Los cuatro |
| Viernes 27/11 | Demo inicial, ficha de datos y ficha de cifras/respuestas; primera prueba de Diego | Martín, Vicente, Cristóbal y Diego |
| Sábado 28/11 | Cierre técnico, revisión cruzada, capturas y video; material estable para Máximo | Los cuatro; Diego coordina |
| Domingo 29/11 | PDF del póster revisado y enviado para impresión a jorge.zambrano@mail.udp.cl | Máximo; Diego comprueba la entrega |
| Lunes 30/11 | Carga adicional de póster/logo según avisos, código estable y respaldo probado | Máximo y Diego |
| Martes 01/12 | Ensayo con los cinco: exposición objetivo de 4 minutos, preguntas y práctica de la demo | Todo el equipo |
| Miércoles 02/12 | Llegada 09:45, instalación y prueba; Mesa 6, bloque 10:00-12:00, según asignación registrada | Todo el equipo |

El logo permanece en blanco en el póster por instrucción de Diego. La solicitud
administrativa de subir un archivo de logo sigue requiriendo una definición del
equipo con Máximo; este plan no crea ni envía uno. El correo para impresión y
la carga a la carpeta son gestiones distintas.

Martín entrega la demo a Diego; Vicente y Cristóbal revisan el contenido entre sí;
Cristóbal entrega las cifras revisadas a Máximo; Diego prueba y empaqueta la versión
que finalmente se mostrará. Todos deben poder explicar el proyecto completo.

## Qué significa estar listos

- Demo final probada con y sin conexión, en dos computadores, con respaldo en video.
- Póster y láminas consistentes con los resultados; PDF y envíos comprobados.
- Cada integrante distingue conteo esperado, captura, pronóstico y reanálisis.
- Modelo y código identificados; no hay cambios de alcance o selección improvisados.
- Limitación de observados explícita. Una nueva emisión es condicional a conexión,
  calendario y controles; nunca se presenta una archivada como alerta vigente.

No se propone reentrenar, cambiar la candidata, descargar grandes bases ni repetir
experimentos ya comprobados. Si una corrección concreta invalida un resultado,
se revisará su impacto con el protocolo existente antes de actualizarlo.

## Referencias de trabajo

- [Estado de feria y comandos de integración](README.md).
- [Póster aprobado y exportación](poster_canva.md).
- [Condiciones para evaluar observados nuevos](evaluacion_observada.md).
- [Material y guion ya disponibles](../../resultados/feria/material_maximo/LEEME.md).
- [Plan anterior y antecedentes de avisos](../planificacion/Plan_feria_Grupo3_2026.pdf).

Esta actualización organiza el trabajo restante; no registra pruebas en equipos,
envíos, entrevistas o tareas personales como realizadas.
