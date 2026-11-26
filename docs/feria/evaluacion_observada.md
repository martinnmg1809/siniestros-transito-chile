# Evaluación observada: preparación y bloqueo de datos

Revisión del 26/11/2026 por encargo de Diego. No se han obtenido siniestros
observados completos para las emisiones del piloto. No hay métricas prospectivas
calculadas ni se acredita un piloto operativo validado.

## Fuentes comprobadas

Se consultaron los metadatos y estadísticas mínimas de las capas oficiales,
conservando respuestas y hashes en la carpeta `carpeta_fuentes` indicada en la auditoría.
La [tabla de cortes](../../resultados/feria/observados/cortes_publicos.csv) y su
[auditoría](../../resultados/feria/observados/auditoria.json) contienen los resultados
reproducibles. No se descargaron bases nacionales ni se modificó el entrenamiento.

| Fuente | Comprobación | Admisión para noviembre |
|---|---|---|
| CONASET Reporte_diario_2026 | 702 filas, 01/01–13/07/2026; mortalidad, fecha y región, sin hora/ruta/km | No cubre las ventanas ni todos los siniestros por tramo |
| CONASET Reporte_mensual_siniestros | 481.807 filas, 01/01/2020–30/04/2026; incluye hora, sin ruta/km | No cubre noviembre ni acredita asignación a los 255 tramos |
| Base_SINIESTROS_2020_2025, consulta AÑO=2026 | Cero registros de 2026 en esa consulta | Ausencia de datos, no cero siniestros en las ventanas |
| Carabineros OS2 | El portal devolvió 502 en consulta web y 404 mediante HEAD. Tres posibles URLs mensuales, construidas siguiendo el patrón del código público, devolvieron 404 | No se infiere que la base no exista; no se pudo acreditar su contenido |
| SEDRA | Su página declara registros OS2 hasta agosto de 2026 y georreferenciación propia | Candidata histórica, sin cubrir noviembre ni validación espacial independiente para esta cohorte |

Referencias primarias consultadas:

- [Capa diaria oficial](https://services3.arcgis.com/vaJl1B5HEzZj7154/arcgis/rest/services/Reporte_diario_2026/FeatureServer/0).
- [Capa mensual oficial](https://services3.arcgis.com/vaJl1B5HEzZj7154/arcgis/rest/services/Reporte_mensual_siniestros/FeatureServer/0).
- [Base geográfica oficial](https://services3.arcgis.com/vaJl1B5HEzZj7154/arcgis/rest/services/Base_SINIESTROS_2020_2025/FeatureServer/0).
- [Portal OS2](https://www.carabineros.cl/transparencia/tproactiva/rpro_os2.html).
- [Descripción de SEDRA](https://sedra.cl/siniestros-dashboard/) y su
  [código de procesamiento](https://github.com/arrozxf/siniestros-viales/blob/main/script.py).

Las fechas de corte proceden de consultas estadísticas al campo fecha, no de
inferir cobertura a partir del nombre del servicio o de su fecha de edición.
Los enlaces mensuales OS2 son candidatos inferidos de un patrón público, no
descargas disponibles acreditadas. No se ejecutó código de terceros.

Se revisó el hilo de la solicitud académica del 18/11: solo figura el mensaje
enviado, sin respuesta en el hilo al revisar. Diego confirmó que no dispone de
otros archivos. No se enviaron correos ni se publica el contenido del buzón.

## Estado de las emisiones

- 14/11 19:00–15/11 07:00: ventana terminada; falta una fuente completa y revisada.
  Conserva Poisson original y variante de referencia. M1 no quedó congelado en
  esa emisión, por lo que no se añade retrospectivamente como comparador prospectivo.
- 26/11 15:00–27/11 03:00: emisión M1/Poisson congelada; al preparar esta revisión,
  la ventana no había terminado. Además faltan los observados completos.

La [tabla de estado](../../resultados/feria/observados/estado_ventanas.csv) es una
instantánea fechada. Una ventana puede terminar después y seguir pendiente de datos.
El paso del tiempo no transforma una plantilla vacía en observación de cero eventos.

## Evaluador preparado

`evaluar_piloto_observado` admite únicamente las predicciones originales congeladas.
Antes de calcular exige:

1. Reproducir la emisión y comprobar sus hashes, sin alterar prioridades.
2. Ventana terminada y fuente con corte que la cubra completamente.
3. Mismo universo de tramos, todos los siniestros incluidos los no fatales, y
   ubicación vial acreditada. No asignar por simple proximidad geométrica.
4. Evidencia local de cobertura con hash, procedencia, revisión humana identificada
   y conciliación del total de la extracción. Las marcas del manifiesto son
   declaraciones revisadas; el programa no puede certificar por sí solo una institución.
5. IDs únicos, fecha/hora con offset explícito, tramos válidos, ausencia de campos
   nulos y pertenencia a la ventana [inicio, fin). Los registros rechazados exigen
   resolver la fuente, no borrarlos silenciosamente para mejorar la métrica.

Solo después se cuentan ceros en tramos sin eventos. Con cero eventos confirmados,
la captura permanece indefinida. Por ventana se informan conteos, captura entre
los 12 tramos congelados, error absoluto total y O/E descriptivo. Un caso aislado
no acredita desempeño general; no se calcula MAE agregado ni IC con una sola ventana.

### Uso

Las plantillas ya están preparadas localmente en
`data/fuentes/observados/cohorte_20261114/` y `cohorte_20261126/`, fuera de Git.
Contienen CSV vacío y cobertura no aceptada. Para crear otra preparación:

```bash
.venv/bin/python proyecto.py evaluar_piloto_observado preparar RUTA_EMISION --salida CARPETA_COHORTE_NUEVA
```

Cuando se obtenga una fuente, conservar su original y revisar la extracción antes
de completar `observaciones.csv` y `cobertura.json`. El manifiesto exige el hash
del CSV y un documento de evidencia de cobertura, además de los criterios anteriores.
No aceptar las marcas sin esa comprobación. Entonces:

```bash
.venv/bin/python proyecto.py evaluar_piloto_observado evaluar RUTA_EMISION --datos CARPETA_COHORTE --salida resultados/piloto_observado/IDENTIFICADOR_NUEVO
```

Una cohorte no admitida termina con código 2 y no crea tablas de resultados.
Las evaluaciones observadas quedan locales y separadas de los resultados de 2024.
No se actualizan automáticamente la demo ni los textos de Máximo con resultados
no revisados. Para agregar varias ventanas se deberá verificar comparabilidad,
completitud y solapamiento antes de calcular métricas agregadas e incertidumbre.

## Qué falta para cerrar esta etapa

Obtener registros de las fechas exactas del piloto y evidencia de que la fuente
cubre los 255 tramos y todos los siniestros, con su demora de publicación y
ubicación verificable. Un listado de noticias, fallecidos, algunos contratos o
datos anteriores a noviembre no satisface esa condición. Se mantiene la demo
histórica evaluada y el piloto en sombra mientras falte esa información.
