# Predicción dinámica de siniestros en carreteras chilenas

Proyecto de Ciencia de Datos para estimar conteos de siniestros por tramo y hora
y apoyar la priorización de vigilancia en ventanas de 12 horas.

**Problemática:** conocer los puntos con más siniestros históricos ayuda a ubicar
zonas prioritarias, pero no describe cómo cambia su frecuencia según la hora,
el calendario y la lluvia. El proyecto estudia esa variación para orientar dónde
concentrar recursos de vigilancia y cuántos siniestros esperar en una ventana.

**Alcance actual:** el proyecto tiene un nombre general para carreteras chilenas;
la evaluación técnica de la Entrega III se concentra en **Ruta 5 Sur**. El prototipo
multirruta es un antecedente y no amplía por sí solo el alcance validado.

La Entrega III compara Poisson, Gradient Boosting y Random Forest con calendario,
lluvia y un proxy de circulación. El experimento actual utiliza **14.420 siniestros,
255 tramos de 5 km y datos de 2020–2024**. La candidata seleccionada con validación
anterior a 2024 es **Poisson_clima**. El flujo disponible cubre 153 tramos y no
constituye exposición por vehículo-km. La evaluación es retrospectiva.

## Empezar aquí

- [Feria: demo, integración técnica y material para Máximo](docs/feria/README.md).
- [Revisión final del 01/12: comprobaciones y cierre para la feria](docs/feria/revision_final_2026_12_01.md).
- [Póster aprobado en Canva: respaldo y guía de exportación](docs/feria/poster_canva.md).
- [Notebook final ejecutado](notebooks/EntregaFinal_Proyecto_DS.ipynb) · [versión HTML](notebooks/EntregaFinal_Proyecto_DS.html) · [cómo reproducirlo](notebooks/README.md).
- [Ejecutarlo en Google Colab](notebooks/COLAB.md): el mismo notebook, con datos y código incorporados.
- [Estado de la entrega, responsables y pendientes](docs/cierre/00_estado_entrega3.md).
- [Resultados, comparación de modelos y limitaciones](docs/resultados.md).
- [EDA y decisiones de calidad de datos](docs/eda.md).
- [Guía de reproducción de Diego](docs/cierre/01_reproducibilidad.md).
- [Ficha de datos y flujo de Vicente](docs/cierre/02_datos_flujo.md).
- [Modelo final: selección y versiones, aporte de Martín](docs/cierre/03_modelo_final.md).
- [Ficha breve del modelo para la entrega](docs/cierre/03b_ficha_modelo.md).
- [Integración de Martín y comprobación con artefactos originales](docs/cierre/integracion_martin.md).
- [Ficha final de evaluación e interpretación](docs/cierre/04_interpretacion.md).
- [Aporte de Cristóbal: integración, comprobaciones e interpretación](docs/cierre/integracion_cristobal.md).
- [Fuentes CONASET para actualizar datos y evaluar el piloto](docs/fuentes_conaset.md).
- [EDA separado de CONASET 2025 y condiciones de incorporación](docs/eda_conaset_2025.md).
- [Ubicación vial: ensayo ejecutado, resultados y decisión sobre 2025](docs/validacion_ubicacion_vial.md).
- [Cierre de la ampliación 2025 y alcance final 2020–2024](docs/cierre_ubicacion_2025.md).
- [Piloto de 12 horas en modo sombra, primera emisión y límites](docs/piloto_12h.md).
- [Sensibilidad urbana y de lluvia: experimentos y hallazgos](docs/sensibilidad.md).
- [Plan del equipo para dos días](docs/planificacion/Plan_cierre_tecnico_2_dias.pdf).

[Nombre oficial y estado del cambio en GitHub](docs/identidad_proyecto.md).

## Organización

```text
codigo/             Código organizado por función
  datos/            Fuentes, limpieza, calendario, clima y flujo
  modelos/          Modelos de conteo, entrenamiento y reajuste
  evaluacion/       Métricas, EDA y verificaciones de cierre
  visualizacion/    Tablas, figuras y resúmenes
  historico/        Scripts del prototipo y experimentos anteriores
data/               Siniestros, fuentes originales, calendario y cachés
resultados/         Tablas, figuras, auditorías y modelos locales
docs/               Fichas del equipo, resultados, planificación y antecedentes
notebooks/          Notebook final ejecutado, versión HTML y guía de reproducción
tests/              Pruebas de datos, modelos, métricas e integración
config/             Trazabilidad de la reorganización
proyecto.py         Punto de entrada para ejecutar el código
index.html          Prototipo histórico conservado para GitHub Pages
```

[Guía de carpetas y migración](docs/estructura.md) · [Catálogo del código](codigo/README.md).

## Instalación

Entorno comprobado: Python 3.12.14 en Linux. Si ya existe un entorno de trabajo,
conservarlo y crear el nuevo en otra carpeta; no mezclar paquetes del sistema.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-reproduccion.txt
.venv/bin/python -m pip check
```

`requirements.txt` define rangos generales; `requirements-reproduccion.txt` fija
las versiones del entorno verificado. La guía de Diego explica los insumos locales
que no incluye Git y cómo recuperarlos sin mezclar revisiones.

## Ejecución

Todos los comandos pasan por `proyecto.py`, que resuelve el código y trabaja desde
la raíz del repositorio. Los módulos conservan sus nombres para cargar los modelos
guardados anteriormente. No es necesario instalar un paquete Python adicional.

```bash
.venv/bin/python proyecto.py --listar
.venv/bin/python proyecto.py verificar_cierre
.venv/bin/python proyecto.py cierre_flujo --comprobar
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MPLCONFIGDIR=/tmp/siniestros-matplotlib .venv/bin/python -m unittest discover -s tests -v
```

Con las fuentes originales y los artefactos locales:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 .venv/bin/python proyecto.py verificar_cierre --con-artefactos
```

Para entrenamiento o regeneración, consultar la guía de reproducción. No hace
falta reentrenar para verificar tablas, cobertura o modelos existentes.

## Estado y límites

- La ampliación 2025 se investigó y se cierra para esta entrega: redondeo y texto
  recuperan información parcial, sin acreditar una cohorte vial comparable. No fue
  una decisión por data leakage; se conserva 2020–2024 y no se reabre sin evidencia nueva.
- Se corrigieron captura con empates/presupuesto, cuarentena espacial, UTC/DST,
  selección temporal y tratamiento de faltantes. Hay modelos con y sin flujo.
- 2024 ya fue explorado en entregas anteriores; se informa como evaluación histórica
  reutilizada. Se emitió un piloto de sombra 2026 con pronóstico meteorológico real,
  pero aún falta contrastarlo con siniestros observados y evaluar su desempeño.
- La exposición vehicular real y las fechas de publicación histórica DGC siguen
  sin acreditarse. Un proxy trimestral no permite estimar riesgo por conductor.
- Las fichas de datos/flujo e interpretación están completas, con revisión técnica
  realizada por encargo de Diego y asistencia de Codex sobre los aportes de Vicente
  y Cristóbal. La ficha de selección y reproducción independiente de Martín ya
  están integradas y verificadas con los artefactos originales. Quedan la lectura
  y firma del acta por el equipo. Las sensibilidades urbana y de lluvia están ejecutadas; la
  etiqueta urbana aparece solo en 2020–2021 y limita la interpretación geográfica.
- El repositorio conserva un único notebook de entrega, autocontenido y con
  entrenamiento completo activo. Calcula comparación, selección y conclusiones
  desde la corrida que ejecuta el profesor; añade diagnóstico binario auxiliar sin
  cambiar el objetivo de conteos. La presentación sigue a cargo de Máximo.

## Bitácora y colaboración

El **11/12/2026**, Martín revisó la demo y vio que **Hoy** no dibujaba mapas.
La causa fue el calendario revisado, que terminaba el 05/12: la página rechazaba la fecha
y dejaba vacíos mapas, tablas y cifras. Además, el selector de día quedaba con
un rango imposible (mínimo 11/12, máximo 05/12). Se aplicaron dos correcciones:
`config/calendario_piloto_ampliacion.csv` agrega días ordinarios del 11–22/12 y
del 28–29/12, solo para la demo, a más de dos días de los feriados 08/12, 25/12 y 01/01.
El calendario auditado original no cambia y la página sigue bloqueando en vivo
los días cercanos a feriados de Nager. Si no hay pronóstico válido, Hoy muestra
el caso histórico con un aviso de que no corresponde a hoy, en vez de quedar vacío.
La demo se regeneró con `--omitir-artefactos-ausentes`: el joblib
`ruta_completa_Poisson_clima_2024.joblib` no estaba en el entorno, las tablas
históricas sí se verificaron y la omisión queda anotada en `resultados/feria/demo/auditoria.json`.
Solo se actualizó la copia de la demo del material de Máximo (`material_feria --solo-demo`),
sin redibujar figuras. Pasaron las pruebas de feria/piloto y la verificación de
feria salvo ese artefacto; un navegador con lluvia simulada dibujó los mapas del 11/12
y mostró el respaldo para fechas sin cobertura. Pendiente: que el responsable del calendario
confirme la ampliación y regenerar la demo donde exista el artefacto.

El **01/12/2026** se realizó la [revisión final para la feria del 02/12](docs/feria/revision_final_2026_12_01.md).
Pasaron las 106 pruebas locales, el cierre científico con artefactos, datos/flujo
y la verificación de feria. En una copia pública aislada pasaron 105 pruebas y
se omitió una por una fuente original descargable no incluida. Se comprobaron
notebook/HTML, sus 26 insumos incorporados, consultas meteorológicas y ventanas
actual/futura. Se revisó el PDF final; el correo acredita envío de póster y logo
el 30/11, y el PNG cumple 2:1. Se corrigieron las instrucciones de actualización
de Hoy y se regeneró el paquete, sin reentrenar. Quedan confirmar Drive e impresión,
probar visualmente el portátil de feria, escanear el QR y ensayar con respaldo.
El entorno local tiene conflictos de dependencias aunque las comprobaciones
funcionaron; la demo HTML no necesita Python. Los observados completos siguen
siendo una limitación externa, no una evaluación realizada.

El **01/12/2026** se retiró de la demo la opción «Piloto · emisión registrada»,
a petición de Diego. Quedan Hoy y el caso histórico de 2024. Las capturas y
emisiones anteriores se conservan como respaldo. Se actualizan generador, prueba
del selector, instrucciones, copia de feria y paquete. Para presentar quedan la
prueba visual en el computador de feria, respaldo en video, PDF/envíos del póster
y ensayo; no se dan esas gestiones humanas por realizadas. La evaluación con
siniestros observados completos sigue siendo una limitación externa.

El **01/12/2026**, a solicitud de Diego, la demo incorpora **Hoy**, selector de
fecha/hora y consulta de lluvia cada 30 minutos mientras está abierta. El mismo
modelo portátil recalcula conteos y prioridades; los archivos conservan sus fechas.
La nueva vista usa ECMWF IFS HRES 9 km: la consulta de IFS 0,25° produjo lluvia
negativa y se rechazó sin imputar. El calendario conserva la cobertura hasta el
05/12 y los bloqueos festivos. Se añadió respaldo JSON y pruebas de equivalencia
con Python, fallos de fuentes y UTC/DST. Una captura real coincide a tolerancia
1e-12; pasaron las 106 pruebas y la comprobación del paquete. No se entrenó ni se afirmó desempeño observado. [Uso y comprobaciones del
piloto actual](docs/feria/piloto_actual.md); revisión visual pendiente por falta de
acceso al navegador en esta ejecución.


El **26/11/2026** se actualizó el [reparto de cierre para los cuatro integrantes
técnicos](docs/feria/plan_cierre_equipo.md), con PDF para compartir. Diego coordina
integración, pruebas reales y respaldo; Vicente, datos y comprensión de uso;
Martín, diseño de la demo; Cristóbal, cifras y defensa técnica. Máximo conserva
póster y presentación. Se propone cierre técnico el 28/11, antes del envío del
póster el 29/11. Las tareas se registran como pendientes, sin reentrenar ni cambiar
la selección científica; la evaluación prospectiva depende de observados completos.

El **26/11/2026**, por encargo de Diego, se preparó el póster con la plantilla
oficial de Canva y la rúbrica completa de feria. Diego aprobó la vista previa y
el diseño quedó guardado y editable; se comprobó que sus textos y elementos
coinciden con el borrador aprobado. Conserva identidad institucional, los cinco
correos, la distinción entre captura global y 12 tramos, y las limitaciones del
piloto. El logo del proyecto se dejó en blanco por su indicación. Se versionan
texto, gráfico, QR, vista previa y hashes, sin reentrenar ni cambiar resultados.
La [guía del póster](docs/feria/poster_canva.md) dejó a Máximo la edición posterior,
exportación del PDF para impresión y envío; esas gestiones no estaban realizadas
en aquella revisión. Su estado comprobado al 01/12 figura al inicio de la bitácora.

El **26/11/2026**, por indicación de Diego, la demo de feria presenta predicciones
y prioridades generadas, y reemplaza la tarjeta «Pendiente» por la cantidad de
tramos priorizados. La sección visible de conclusiones expresa que no se dispone
de registros observados completos para medir las emisiones de noviembre; se
conservan las métricas históricas y las fechas de emisión. **Martín mejorará el
diseño de la demo** y Máximo preparará póster y presentación con los recursos
verificados. La [guía de diseño e integración](docs/feria/README.md) indica el
generador que debe editarse y cómo regenerar la demo y el paquete.

El **26/11/2026**, al iniciar la evaluación observada, se revisaron cortes y campos
públicos de CONASET y el acceso al portal OS2. No se obtuvo una cohorte completa
para las emisiones de noviembre; no se calcularon aciertos ni se completaron
faltantes con cero. Se prepararon plantillas y un evaluador que exige ventana
terminada, cobertura revisada, evidencia, hashes, IDs, ubicación y zona horaria.
Sus pruebas usan casos sintéticos explícitos, separados de la evidencia real.
Pasaron las **105 pruebas** y se comprobó que una cohorte no admitida termina sin
crear métricas. Ambas emisiones se reprodujeron al preparar sus plantillas.
La [revisión de fuentes y procedimiento](docs/feria/evaluacion_observada.md) explica
el bloqueo de datos y los pasos de admisión. La evaluación prospectiva sigue pendiente.

El **26/11/2026**, por encargo de Diego y con asistencia de Codex, se implementaron
las tareas técnicas previstas para la feria: calendario revisado hasta el 05/12,
auditoría separada DGC 2026, 16 ajustes diagnósticos de regularización y comparación
de M1/Poisson con 12 tramos enteros por ventana. Con esta política la captura de
2024 es 15,01 % frente a 14,55 %; diferencia +0,46 pp, IC 95 % [-0,11; +1,04],
sin evidencia concluyente de mejora. Se conserva la selección histórica y el 19 %
global se identifica como otra política. Se emitió y reprodujo una nueva corrida
en sombra con ambos modelos congelados, sin observados para evaluar aciertos.
Se integraron demo sin conexión, cifras, cuatro figuras PNG/SVG, textos y guion
para Máximo. La [guía de feria](docs/feria/README.md) distingue trabajo comprobado
y pendientes humanos; [comprobación de integración](resultados/feria/comprobaciones.md).
Pasaron las **96 pruebas** ampliadas y el cierre con artefactos originales. El ZIP
se extrajo y comprobó en una carpeta aislada, incluyendo los controles JavaScript.
Quedan revisión visual en navegador/equipo de feria, respaldo en video y ensayo.
El notebook y los resultados de la Entrega III se conservan.

El **15/11/2026**, para la versión que recibirá el profesor, se unificó la entrega
en `notebooks/EntregaFinal_Proyecto_DS.ipynb` y se retiró la copia `_Colab`.
El documento incorpora fuentes y código verificados, sin modelos preajustados ni
ZIP externo, y entrena por defecto el protocolo completo. Sus conclusiones se
calculan a partir de las métricas de esa ejecución. Se mantienen captura, IC,
MAE, RMSE, O/E y desvianza como evaluación de conteos; accuracy, precision,
recall, F1, matriz de confusión, ROC-AUC y average precision/PR se presentan
como diagnóstico binario auxiliar con umbral fijado en entrenamiento. La pauta
solicita métricas apropiadas al problema; la selección científica no cambia a F1.
Las versiones y auditorías de preparación anteriores se conservan como historia,
no como resultados de esta nueva corrida. Se ejecutaron las **24 celdas de código
sin errores** en un kernel local real: 60 configuraciones, reajuste final y nueve
ajustes de sensibilidad, en **37,3 minutos**. Las 114 filas de las nueve métricas
originales se reproducen con tolerancia 1e-10; se añaden 48 diagnósticos binarios.
Pasaron **88 pruebas** y una preparación adicional desde una carpeta vacía.
La ejecución local usó Python 3.13.3 y Matplotlib 3.9.4 en un entorno temporal,
sin modificar la `.venv` de trabajo. No se afirma ejecución en la cuenta remota
de Colab. Ver [comprobaciones y límites](resultados/entrega_final/ejecucion_autocontenida/comprobaciones.md)
y [guía de entrega](notebooks/README.md).

Como antecedente, el **14/11/2026** se preparó una versión separada para Colab,
sustituida el 15/11 por el único notebook autocontenido descrito arriba, para
facilitar la carga del proyecto y sus originales en la sesión de Diego. Incluye dos
celdas de preparación y un generador de ZIP local con repositorio, fuentes,
modelos y la emisión histórica de ejemplo. La carga verifica un manifiesto y sitúa
el trabajo en la raíz del proyecto. Las dependencias científicas se fijan sin
reemplazar el kernel de Colab; los módulos cargados con versiones anteriores
requieren reiniciar Python. El notebook científico original se conserva.
El acceso remoto a esa sesión no estuvo disponible; se documenta la comprobación
local aislada del paquete y de las celdas de preparación, sin afirmar ejecución en
el Colab de Diego.

Como antecedente sustituido, el **14/11/2026** se construyó el notebook final inicial
con 19 secciones y 58 celdas (26 de código), tras comprobar las integraciones del
equipo. Se ejecutó con kernel real y sin errores en dos niveles: originales locales
(predicciones, métricas, bootstrap y reproducción del piloto) y copia pública
(evidencia versionada, con faltantes locales explícitos). Se exportó HTML con
resultados incorporados y se registraron auditorías de ambas ejecuciones. La lectura
ordinaria no descarga ni reentrena; incluye código para repetir el entrenamiento en
una carpeta nueva. No se modificaron los experimentos científicos. Quedan presentación,
revisión conjunta del equipo y evaluación observada del piloto.

El **14/11/2026** se integró por fast-forward la rama de Martín hasta `df3f6df`,
conservando autoría e historial. Se recibieron las fichas 03/03b, contrastes,
diagnóstico de tendencia y reproducción independiente. Se comprobaron los
artefactos originales sin entrenar: las nueve métricas de 2024 coinciden a 1e-10,
los 56 contrastes mantienen los pares y sus pequeñas diferencias quedan registradas
junto a las dos versiones. El verificador con artefactos pasa y las **85 pruebas**
aprueban sin omisiones. Se completó además la publicación del avance de sensibilidad
y panel del piloto que estaba en curso. La [revisión de integración](docs/cierre/integracion_martin.md)
precisa las limitaciones de la explicación temporal y conserva los archivos recibidos.
Quedan el acta del equipo, el notebook documentado y la presentación; la evaluación
observada del piloto sigue pendiente de datos completos.

El **14/11/2026** se ejecutó la [sensibilidad planificada](docs/sensibilidad.md).
Los 975 eventos urbanos aparecen solo en 2020–2021: no existe prueba urbana en
2022–2024. Además del diagnóstico con ranking congelado, se ajustó un objetivo
rural exploratorio con dominio y parámetros fijos; la captura cambia poco y el
MAE empeora en 2023/2024. Los cortes de lluvia A (0,05/0,5) y B (0,1/1,0)
se aplicaron a entrenamiento y prueba, sin selección: B varía la captura entre
−0,327 y +0,307 pp. Se conservan candidata y cortes originales. Se añadieron
protocolos, tablas, figura y auditorías. Pasan 78 pruebas y el cierre técnico.
El piloto conserva la emisión original, reproducida sin red; `revisar_piloto`
genera un panel local con estados temporales y evaluación observada pendiente.

El **14/11/2026**, a petición de Diego, se completaron la
[ficha 04 de interpretación](docs/cierre/04_interpretacion.md) y la revisión de la
[ficha 02 de datos y flujo](docs/cierre/02_datos_flujo.md), conservando la autoría
original de Cristóbal y Vicente. Se verificaron los dos hashes DGC, cobertura
153/255, 5.100 registros tramo-trimestre, rezago y comparabilidad de cohortes.
Pasan las siete pruebas de modelado relacionadas y el verificador de cierre.
La matriz de compromisos y los pendientes del equipo reflejan el cierre documental;
TMDA, disponibilidad histórica y evaluación operativa siguen sin acreditarse.
No se reentrenó ni se modificaron modelos o tablas de métricas.

El **14/11/2026** se incorporaron por fast-forward los tres commits de Cristóbal
(`07df973`, `dbe7ef7`, `3963bd3`), conservando su autoría. Sus seis CSV se
regeneraron en una carpeta temporal y coinciden byte por byte; la comparación
maestra concilia con las métricas originales a seis decimales. Se revisaron las
dos figuras y se ubicaron los cuatro generadores en `codigo/evaluacion`, accesibles
con `proyecto.py`. Pasan las 71 pruebas y la verificación del cierre. La
[nota de integración](docs/cierre/integracion_cristobal.md) explica los hallazgos,
el alcance de los resúmenes y los documentos aún no recibidos. No se reentrenó.

El **14/11/2026** se emitió una primera corrida experimental del [piloto de 12 horas](docs/piloto_12h.md)
para la ventana local 14/11 19:00–15/11 07:00. Se usó la candidata Poisson_clima,
sin reentrenar, con 2020–2024 y precipitación pronosticada. Priorizó 12 de 255
tramos y estimó 2,615 siniestros esperados en la ruta. Se conservaron localmente
captura, tablas, visualización y auditoría; la reproducción da tablas idénticas. Esto
es una corrida en modo sombra, sin observaciones para medir aciertos, no un piloto
operativo validado. La integración 2025 sigue cerrada por ubicación vial no
comparable acreditada; no por fuga temporal. Cuatro pruebas nuevas cubren la ventana,
atributos, predicción portable, presupuesto y desempates.

El **14/11/2026**, siguiendo la alternativa indicada por Diego, se cerró la
[investigación adicional de 2025](docs/cierre_ubicacion_2025.md) y se conserva
2020–2024 para la entrega. Los escenarios numéricos recuperan los 433 positivos
de borde y llegan a 94,66 % de sensibilidad exploratoria en 2024, sin constituir
otra validación. Se comprobaron direcciones de 2023–2025: hay 2.791 referencias
numéricas concordantes en comuna en 2025, además de caleteras, intersecciones,
unidades no acreditadas y nombres alternativos. La concordancia geográfica cambia;
otras seis capas oficiales no resolvieron los atributos faltantes. No se integró
2025 ni se modificaron modelos, cuarentena o particiones. Quedan código, tablas,
figura y auditoría; pasan 67 pruebas y el cierre anterior. No repetir esta
ampliación sin fuentes o metadatos nuevos que permitan resolver sus límites.

El **14/11/2026** se implementó y ejecutó el [ensayo espacial](docs/validacion_ubicacion_vial.md)
con reglas previas, geometría MOP con medidas M y vías competidoras. El servicio
preferido falló; se usó una instantánea separada de la alternativa oficial: 79
entidades de Ruta 5 y 1.218 de otras vías. Sobre 2024 se recuperan 2.033/2.605
positivos conocidos (78,04 %) y la precisión en etiquetados es 96,95 %, con 64
falsos positivos y 512 propuestas sin etiqueta verificable. Predominan los 433
casos ambiguos por borde de tramo. La concordancia casi exacta de km no acredita
precisión física ni independencia de geocodificación. **No se admite la asignación
de 2025**: falla la sensibilidad fijada y faltan vigencia/cobertura urbana. Se
conservan fuentes, cuarentena y modelos. Hay código reproducible, nueve pruebas
espaciales nuevas, tablas, figura y auditoría; pasan 60 pruebas con el complemento
espacial y la verificación de cierre, sin reentrenar.

El **14/11/2026** se investigó cómo recuperar la ubicación vial de 2025. Se
comprobaron dos servicios MOP distintos: el enlazado desde Descargas devuelve
71 entidades de Ruta 5 y la alternativa indexada, 79. Sus muestras geométricas
incluyen medidas M por vértice. Se conservaron atributos completos, consultas y
hashes; no se asumió vigencia, unidad o pertenencia vial por cercanía. El
[procedimiento propuesto](docs/ubicacion_vial_2025.md) separa identificación de
carretera y kilometraje, exige controles con etiquetas conocidas y mantiene los
ambiguos fuera de una asignación automática. Quedan pendientes geometría completa,
versión, unidades y validación espacial; no se asignaron eventos ni cambiaron modelos.

El **14/11/2026** se descargaron instantáneas nacionales comprobadas de CONASET
2024 (72.043 filas) y 2025 (68.994), conservando originales fuera de Git. El
[EDA separado](docs/eda_conaset_2025.md) incluye calidad, cobertura, calendario,
repeticiones, distribuciones y contraste con el histórico: coinciden los 2.605
eventos de Ruta 5 Sur 2024 en los 19 campos comparados. En 2025 todos carecen de
ruta/kilómetro utilizable; los 73 puntos fuera del recuadro continental están
etiquetados Isla de Pascua. La diferencia con el total nacional publicado es de
4.087 siniestros y no se imputó su causa. **2025 no se incorporó al modelo.** Se
añadieron descargador, EDA reproducible, agregados, figura y auditoría; se mantienen
los resultados 2020–2024 y los pendientes operativos del piloto. Pasan 51 pruebas,
incluidas seis nuevas, y la verificación del cierre existente, sin reentrenar.

El **14/11/2026** se revisaron fuentes oficiales de CONASET mediante búsqueda y
consultas REST pequeñas: se confirmó que hay 68.994 registros geográficos de 2025,
pero con ruta en blanco y kilómetro 0. La cartografía de Ruta 5 Sur es una fuente
candidata para investigar su asignación; no se integró 2025 al modelo. La capa
Reporte_diario_2026 llega al 13/07/2026 y carece de la resolución tramo/hora de nuestro
objetivo. Las capas de feriados consultadas abarcan 2020–2024. Se conservaron
[hallazgos, límites y consultas reproducibles](docs/fuentes_conaset.md), sin
descargar bases completas, reentrenar ni modificar datos o resultados vigentes.

El **14/11/2026** se adoptó el nombre oficial **Predicción dinámica de siniestros en
carreteras chilenas** en la documentación vigente, el plan PDF y los títulos del
prototipo y sus generadores. El cambio del identificador y la descripción de GitHub
queda pendiente del propietario: la cuenta conectada tiene escritura, sin administración.
Se mantienen los enlaces actuales hasta completar ese cambio.

El **14/11/2026** se reorganizaron código, datos y documentos por función. Se añadió
el lanzador, se actualizaron rutas y se conservaron las auditorías originales y
la compatibilidad de los modelos. [Detalle y comprobaciones](docs/estructura.md).
Se comprobaron **45 pruebas** con fuentes locales y 18 evaluaciones de modelos de
2024, reproduciendo sus nueve métricas sin reentrenar. En una copia pública pasan
44 pruebas y se omite una por falta del anexo DGC original.

El trabajo anterior se conserva en las [fichas de cierre](docs/cierre/00_estado_entrega3.md)
y en el [README histórico](docs/historico/README_anterior.md), con las cifras y
conclusiones de sus respectivas etapas. No deben mezclarse universos históricos.

El mantenimiento automático autorizado revisa problemas concretos cada cuatro horas
y publica cambios verificados en `main`; sus instrucciones están en [AGENTS.md](AGENTS.md).
Antes de integrar avances del equipo, sincronizar con `git pull --ff-only` y comprobar
el estado local. Los archivos actuales deben colocarse según la guía de carpetas.

Los commits asistidos por Codex conservan la identidad del integrante e incluyen
`Co-authored-by: Codex <noreply@openai.com>` cuando corresponde. Se conserva el historial
publicado y la autoría de los aportes de los integrantes.
