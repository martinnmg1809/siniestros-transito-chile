# Preguntas para preparar la defensa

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
