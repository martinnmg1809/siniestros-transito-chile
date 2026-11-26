# Interpretación de regularización

Se ajustaron 8 valores de l2 en cada ventana, sin usar 2024 para seleccionar.
Todos los ajustes convergieron. Los CSV contienen 16 diagnósticos y 32 filas de
métricas (train y validación). Las configuraciones 0,3/3 reproducen las capturas
originales de cada fold a tolerancia rtol=1e-8, atol=1e-10.

En validación 2022, la captura va de 18.492 %
a 19.590 %; en 2023, de
18.547 % a
18.896 %.
La captura cambia poco con penalizaciones bajas/moderadas y cae con l2=30
respecto a 0,3 en ambos años. La desvianza de validación favorece una zona distinta
de la captura: las métricas estudian aspectos diferentes.

La captura de train supera a validación, con diferencias de población y época.
Esto muestra optimismo de entrenamiento y generalización limitada; no basta para
atribuir toda la diferencia a sobreajuste. Una penalización extrema tampoco
resuelve el cambio temporal. No se cambió la candidata ni se eligió un nuevo
parámetro con estos gráficos posteriores al desarrollo.
