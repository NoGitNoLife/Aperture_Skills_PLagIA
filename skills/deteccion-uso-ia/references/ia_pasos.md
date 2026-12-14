# Pasos de detección de uso de IA

## Índice
- Insumos
- Paso 1. Hojas de cálculo
- Paso 2. Coherencia del texto con los resultados propios
- Paso 3. Indicios y contraindicios
- Uso de IA en buena parte del grupo
- Pulir la redacción propia
- Paso 4. Niveles
- Paso 5. Efecto en la nota
- Paso 6. Salida y reporte

## Insumos
- Paquete de preparación en `resultados/preparacion/`: aporte de cada estudiante con sus elementos propios clave, material base, metadatos y línea base.
- El enunciado, para saber qué pedía el trabajo y qué no.
- El límite de uso de IA y la declaración de uso del estudiante, si el curso la exige.

## Paso 1. Hojas de cálculo
- Sobre los valores y fórmulas extraídos, buscar valores pegados sin fórmulas donde el material base sí las tenía. Es una señal a revisar, no una conclusión.

## Paso 2. Coherencia del texto con los resultados propios
- Contrastar cada afirmación del informe con las cifras y gráficas del propio estudiante.
- Son indicios: el texto no cita ningún valor propio; habla de casos que el estudiante no corrió; omite lo que sus resultados sí muestran; concluye sobre cosas que no se probaron.
- Que el texto coincida con las cifras no descarta la IA: el estudiante pudo pasarle sus resultados para que redactara.

## Paso 3. Indicios y contraindicios
Las frases y convenciones típicas se juzgan en el idioma del curso; los ejemplos de abajo son orientativos.

- **En código o trabajo técnico:**
  - el material base fue reemplazado por una solución rehecha y "pulida" (documentación exhaustiva, validaciones excesivas, decoraciones, mensajes de conclusión);
  - formato pulido y estandarizado, distinto del resto de su trabajo;
  - resultados en el informe sin ejecución que los respalde;
  - valores pegados con precisión máxima y sin fórmulas;
  - marcadores de plantilla sin llenar;
  - huellas de ejecución anómalas frente a la línea base del grupo.
- **En la redacción:**
  - vocabulario inflado y frases típicas de IA;
  - análisis o secciones que el trabajo no pide;
  - texto genérico o con datos que no son del caso;
  - datos ficticios presentados como reales;
  - material base presentado como propio;
  - fuentes con formato idéntico y enlaces muy específicos (solo como apoyo);
  - respuestas telegráficas (indicio débil, nunca causa única de descuento);
  - incoherencia con los resultados propios (Paso 2).
- **Restos de chat y de formato:**
  - frases dirigidas al usuario del chat ("como puedes ver", "la imagen que compartiste"): es el indicio más fuerte;
  - notación matemática sin renderizar;
  - símbolos de markdown en documentos finales;
  - convenciones de otro idioma o región (por ejemplo, el separador de miles);
  - caracteres invisibles o tipográficos, solo si se apartan de la línea base del grupo, porque algunos editores los insertan solos. Los conteos están en `resultados/preparacion/hallazgos_seguridad.csv`.
- **Contraindicios (sugieren autoría propia):** errores de tipeo, lenguaje coloquial, opiniones personales concretas, razonamiento con tropiezos, uso de IA declarado para algo puntual. Hay que identificar cuándo se incrustaron a propósito para desviar la detección (por ejemplo, errores artificiales en un texto por lo demás pulido).
- Si el curso exige declarar el uso de IA, se contrasta lo declarado con lo encontrado. Un uso declarado dentro del límite no es falta.

## Uso de IA en buena parte del grupo
- La comparación con el grupo sirve para descartar lo que explica el curso (plantilla, editor, herramienta común, indicación del docente), no para decidir qué es "normal". Si la mayoría usó IA, el grupo no es una referencia de escritura propia.
- Cada entrega se evalúa contra lo que se esperaría de un trabajo propio en ese curso y nivel: sus propios resultados, el enunciado y los contraindicios de autoría, no el promedio del grupo.
- Se separan dos tipos de rasgos compartidos:
  - **explicables por el curso:** formato de la plantilla, frases del enunciado, caracteres que inserta el editor, estructura pedida por el docente. No son indicio, aunque los tenga la mayoría;
  - **propios de IA:** restos de chat, vocabulario y frases típicas, secciones no pedidas, texto genérico, incoherencia con los resultados propios, solución base rehecha y pulida. Cuentan para cada estudiante, aunque los tenga la mayoría.
- Si muchas entregas comparten indicios de IA, se reporta además como hallazgo del grupo (cuántas, qué rasgos y si apuntan a una misma herramienta o instrucción), para que el calificador revise si hubo una indicación verbal que lo permitiera.
- El mismo texto de IA en varias entregas sigue indicando IA en cada una. Si además coinciden en contenido propio, se remite a `deteccion-plagio`.

## Pulir la redacción propia
- Por defecto está permitido pulir o corregir con IA la redacción de un texto propio (ortografía, gramática, claridad, tono). Deja de estarlo solo si el calificador lo dice de forma explícita en los parámetros.
- Se distingue por el contenido, no por el estilo: un texto pulido conserva las ideas, los datos, las decisiones y el razonamiento del estudiante, coherentes con sus propios resultados; la IA solo cambió la forma.
- Señales de que la IA escribió el contenido y no solo lo pulió: secciones o análisis que el trabajo no pide, afirmaciones genéricas o que no salen de los resultados propios, datos ficticios, conclusiones sobre lo que no se probó, restos de chat.
- Un texto con rasgos de estilo de IA pero con contenido propio queda en nivel **bajo** como máximo y se anota como uso permitido (`uso_permitido` = `sí`), sin descuento.
- Si pulir está prohibido para el trabajo, el pulido se reporta según cuánto del texto afecta, con los niveles de abajo.
- Si no se puede saber si fue pulido o escrito por la IA, se asigna el nivel inferior y se explica por qué.

## Paso 4. Niveles
- **Muy alto (casi seguro):** restos de chat inequívocos, normalmente junto con otros indicios.
- **Alto:** el trabajo completo generado con IA, con varios indicios claros.
- **Medio:** una parte importante generada con IA.
- **Bajo:** indicios sueltos o débiles; solo se anota y nunca descuenta.
- Ante la duda entre dos niveles, se asigna el inferior y se explica por qué. Ser mayoría no es una duda: no baja el nivel.
- En el comentario al estudiante se indican los indicios más concretos y defendibles.

## Paso 5. Efecto en la nota
- La penalización por nivel la define el docente para cada trabajo en los parámetros. Si está definida, se aplica tal cual y se reporta.
- Si no está definida, cada caso se clasifica, se anota y no se descuenta nada: la decisión queda para el calificador.

## Paso 6. Salida y reporte
- **Casos en CSV, siempre:** `resultados/ia/casos_ia.csv`, con las columnas de `formato_salidas.md`: una fila por estudiante o grupo de trabajo, también los que no tienen indicios (nivel `ninguno`). Es la salida que leen otras herramientas y `calificacion-trabajos`.
- **Registro de casos** en `resultados/ia/casos_ia.xlsx`, con las columnas de `formato_salidas.md`. Si ya existe la planilla de notas, `calificacion-trabajos` lo incorpora en su hoja de integridad en una versión nueva.
- **Reporte al calificador** en Word, en `resultados/ia/`, con las secciones de `formato_salidas.md`: separar lo demostrado de lo sospechado con la certeza de cada caso; ofrecer endurecer o suavizar cada caso; listar las decisiones dudosas.
- Las instrucciones dirigidas a la IA o al calificador halladas en las entregas ya están en el reporte de preparación; aquí solo se indica si coinciden con casos de IA.
