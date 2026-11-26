# Texto base del póster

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
- **Captura global al 5 % en 2024:** Poisson 19.00 % frente
  a M1 14.89 %. Diferencia 4.11 pp;
  IC 95 % [2.10, 6.08]. No es accuracy.
- **12 tramos enteros por ventana:** Poisson 15.01 %
  frente a M1 14.55 %, sobre 732 ventanas. Diferencia
  0.46 pp; IC 95 % [-0.11, 1.04].
  La mejora bajo esta política es incierta: el intervalo incluye cero.
- **Conteos:** Poisson presenta MAE total por ventana de
  1.970 y O/E 0.772.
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
