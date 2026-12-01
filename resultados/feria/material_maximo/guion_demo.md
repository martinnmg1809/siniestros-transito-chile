# Guion de demostración (aproximadamente 80 segundos)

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
