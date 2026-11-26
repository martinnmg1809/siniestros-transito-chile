# Protocolo de trabajo para la feria

Fijado el 26/11/2026 antes de ejecutar los nuevos ajustes. Encargo de Diego,
con asistencia de Codex sobre las tareas previstas para el equipo. No atribuye
ejecución ni aprobación a Vicente, Martín, Cristóbal o Máximo.

- Caso validado: Ruta 5 Sur, 255 tramos, datos 2020–2024. Conservar preparación,
  cuarentena, exposición UTC/DST, fuentes, variables y candidata Poisson_clima.
- Diagnóstico de regularización: l2 = 0,01; 0,03; 0,1; 0,3; 1; 3; 10; 30.
  Dos ventanas expansivas: 2020–2021 -> 2022 y 2020–2022 -> 2023. Captura global
  con presupuesto del 5 % y empates fraccionarios, desvianza horaria por exposición
  real, convergencia y tiempos, tanto en entrenamiento como validación.
  No consultar 2024 para seleccionar parámetros. No reemplazar candidata ni
  resultados originales; estos ajustes son diagnóstico posterior al desarrollo.
- Comparador histórico: reconstruir M1 con l2=1 y usar el Poisson_clima original
  ajustado hasta 2023. Verificar las nueve métricas originales de 2024 antes de
  generar otra lectura. Comparar también todos los bloques civiles de 12 h de
  2024 con exactamente 12 tramos por modelo, desempate por menor kilómetro.
  Es una política distinta del presupuesto fraccionario del 5 %.
- Ejemplo de demostración: 12/07/2024 12:00–24:00, el mismo de la presentación,
  no una ventana elegida por el resultado de esta comparación. Usar todos los
  255 tramos y observados de la fuente original. Los bloques civiles de 12 h
  pueden contener 11/13 horas reales en cambios DST; informar exposición.
- Incertidumbre de la diferencia de captura con 12 tramos: bootstrap pareado
  de bloques consecutivos de 14 ventanas civiles (una semana), 2.000 réplicas,
  semilla 42, ranking congelado. No incluye reentrenamiento ni prueba causal.
- M1 para nuevas emisiones: ajuste espacial con 2020–2024, l2=1, congelado y
  verificado antes de capturar insumos. Nunca utilizar este reajuste para evaluar
  2024. Congelar M1 y Poisson en el mismo instante y horizonte de emisión.
- Calendario: ampliar solo fechas ordinarias revisadas hasta 05/12/2026. Mantener
  el bloqueo de períodos festivos sin posición CONASET validada y el margen de
  dos días. No habilitar sin más el feriado del 08/12 ni completar faltantes.
- Fuentes de tráfico: auditar unidad, frecuencia, carretera, cobertura y corte;
  no incorporar fuentes parciales ni convertir transacciones en vehículo-km.
- Demo local: modos histórico y sombra explícitos; selección ilustrativa de
  capacidad, predicciones fijas y resultados observados solo cuando acreditados.
  Mapa aproximado de referencia, no ubicación física de fiscalización.
- Nuevas emisiones: archivar originales, fechas y hashes; no afirmar aciertos
  hasta obtener observaciones completas. Respaldar la demo sin conexión.
- Guardar código, tablas, figuras, explicaciones y comprobaciones separados de
  Entrega III. Mantener notebook y presentación entregados sin regenerarlos.
