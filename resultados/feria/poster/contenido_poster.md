# Contenido del póster aprobado

Texto editable guardado en Canva el 26/11/2026. El gráfico contiene además las etiquetas de resultados.

Predicción dinámica de siniestros<br>
en carreteras chilenas

Conteos y prioridades para 12 horas. Caso: Ruta 5 Sur.

diego.franco@mail.udp.cl

vicente.gonzalez10@mail.udp.cl

martin.mora@mail.udp.cl

cristobal.rivera@mail.udp.cl

maximo.urrutia@mail.udp.cl<br>
Profesor: Andrés Jiménez

DATA SCIENCE   Datos y modelos

Mesa N° 6

Problema y usuario

Fiscalizar una carretera exige concentrar recursos limitados. Estimamos conteos por tramo y hora para priorizar la vigilancia de Ruta 5 Sur.

14.420

CONASET, base depurada.<br>
Ruta 5 Sur, 2020–2024.

De los datos al modelo

1. Datos

CONASET: 2020–2024. ERA5: lluvia horaria. Universo: 255 tramos de 5 km. Proxy DGC: cobertura en 153 tramos.

2. Preparación

Ubicación depurada, 5 registros en cuarentena y exposición UTC/DST. Entrena 2020–2021 y valida 2022. Amplía hasta 2022 y valida 2023. Evalúa 2024 reutilizado.

3. Modelo

Comparamos Poisson, Gradient Boosting y Random Forest. Elegimos Poisson con calendario y lluvia, l2=0,3, por desempeño temporal y simplicidad. Diagnosticamos 16 ajustes de regularización.

4. Validación

Mapa estático M1 como referencia. Captura, MAE, O/E y desvianza. IC 95 % con bootstrap semanal.

Resultados históricos de 2024

Hallazgo principal

La política cambia la conclusión: mejora global de +4,11 pp [2,10; 6,08]. Con 12 tramos: +0,46 pp [−0,11; 1,04], compatible con cero.

Limitaciones

Clima de reanálisis, sin exposición vehicular. Sobreestimación de conteos (O/E=0,772). No hay observados completos del piloto 2026.

Impacto y diferenciación

Incorporamos hora, calendario y lluvia frente al mapa estático. El prototipo entrega conteos y prioridades ajustables sin reentrenar.

Próximos pasos

Equipos de fiscalización como usuarios potenciales. Acordar una prueba institucional y evaluar varias emisiones con observados completos.

Conclusiones

Implementamos conteos y prioridades de 12 horas. La mejora histórica depende de la política de selección. Evaluar la operación requiere observados completos.

Repositorio y demo

Feria de Proyectos EIT · Segundo semestre 2026 · Data Science
