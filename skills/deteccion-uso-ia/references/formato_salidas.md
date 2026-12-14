# Formato de las salidas

Este archivo es idéntico en las cuatro skills del producto.

## Convenciones
- Todo se escribe en el idioma del trabajo (ver la referencia compartida).
- Los CSV usan UTF-8 con BOM y separador punto y coma (`;`), con encabezados en la primera fila, para que Excel en español los abra bien.
- Los archivos existentes nunca se sobrescriben: una regeneración se guarda con el siguiente número de versión (`_v01`, `_v02`...).
- Para crear archivos Excel y Word se usan las herramientas de hojas de cálculo y documentos disponibles en el entorno.

## Registro de casos (Excel)
`resultados/plagio/casos_plagio.xlsx` y `resultados/ia/casos_ia.xlsx`, una fila por caso:

| Columna | Plagio | IA |
|---|---|---|
| Caso | número | número |
| Estudiantes | los del par o grupo de coincidencia | el estudiante |
| Papel | origen probable, receptor probable o indeterminado | no aplica |
| Tipo o partes | código, texto, imagen, valores | partes afectadas |
| Clasificación o nivel | fuerte, posible, descartada | muy alto, alto, medio, bajo |
| Evidencia | archivo y fragmento o valor de cada estudiante | indicios concretos (archivo y fragmento) |
| Métrica o contraindicios | valor de la métrica y banda | contraindicios y uso declarado |
| Grupo de coincidencia | integrantes, si hace parte de uno | no aplica |
| Efecto en la nota | aplicado (cuánto) o solo reportado | aplicado (cuánto) o solo reportado |
| Comentario al estudiante | breve y defendible | breve y defendible |

## Casos en CSV (siempre)
Además del Excel, cada skill deja siempre un CSV con los mismos casos, para leerlo con otras herramientas. Se crea aunque no haya casos (solo con los encabezados). Los valores de clasificación, nivel y papel se escriben tal cual aparecen abajo, sin variantes.

`resultados/plagio/casos_plagio.csv`, una fila por par revisado (también los descartados; un grupo de coincidencia se escribe como sus pares):

| Columna | Contenido |
|---|---|
| caso | número del caso (los pares de un mismo grupo comparten número) |
| id_a, id_b | los dos estudiantes o grupos de trabajo, con el `id` de la preparación |
| clasificacion | `fuerte`, `posible` o `descartada` |
| papel_a, papel_b | `origen probable`, `receptor probable` o `indeterminado` |
| grupo_coincidencia | integrantes separados por coma, o vacío |
| tipo | código, texto, imagen, valores (varios separados por coma) |
| metrica | métrica, valor y banda principales (por ejemplo `código (n-gramas) 0.72 muy alta`) |
| evidencia | archivo y fragmento o valor, breve |
| efecto | aplicado (cuánto) o `solo reportado` |

`resultados/ia/casos_ia.csv`, una fila por estudiante o grupo de trabajo, también los que no tienen indicios:

| Columna | Contenido |
|---|---|
| id | el estudiante o grupo, con el `id` de la preparación |
| nivel | `muy alto`, `alto`, `medio`, `bajo` o `ninguno` |
| partes | partes afectadas, o vacío |
| uso_permitido | `sí` si lo hallado está dentro del límite del trabajo (por ejemplo, pulir la redacción propia), `no` o vacío |
| indicios | indicios concretos, breves |
| contraindicios | contraindicios, breves |
| uso_declarado | lo que declaró el estudiante, o `no declaró` |
| efecto | aplicado (cuánto) o `solo reportado` |

`calificacion-trabajos` lleva estos registros a la hoja de integridad de la planilla. Lee primero el CSV y, si falta, el Excel.

## Reportes al calificador (Word)
`resultados/<skill>/reporte_<skill>_vNN.docx`, con estas secciones:
1. **Resumen:** qué se revisó, cuántas entregas y el resultado principal en pocas líneas.
2. **Resultados:** lo demostrado separado de lo sospechado, con la certeza de cada caso.
3. **Decisiones para el calificador:** cada caso con la opción de endurecerlo o suavizarlo, y las decisiones dudosas pendientes con la opción sugerida.
4. **Notas del proceso:** parámetros usados, umbrales recalibrados, supuestos y lo que no se pudo revisar.

El reporte de preparación agrega los hallazgos de seguridad, los enlaces no abiertos y las entregas faltantes. Los demás reportes no los repiten.
