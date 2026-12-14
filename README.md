# PlagIA: skills de Claude para calificación e integridad académica

Cuatro skills de Claude para calificar trabajos de un curso y revisar su integridad académica (plagio entre estudiantes y uso no permitido de IA), junto con el benchmark reproducible que mide qué tan bien funcionan las de plagio e IA.

Autores: Luis Mejia y Violeta Gomez.

Las skills sirven para cualquier materia, nivel educativo y formato que Claude pueda leer (texto, código, hojas de cálculo, documentos). Están pensadas como **apoyo al docente**: reportan, priorizan y dejan todo listo para que una persona decida. No sancionan solas.

> Estado: versión 1.0.0 (diciembre de 2026). Plagio e IA medidos con un benchmark sobre 4 colecciones públicas; la calificación tiene diseño y script de consistencia, sin medir todavía.

## Contenido del repositorio

| Carpeta o archivo | Qué contiene |
|---|---|
| `skills/` | Código fuente de las 4 skills (cada una con su `SKILL.md`, `references/` y `scripts/`). |
| `compartido/` | Fuente única del material que va idéntico en las 4 skills (reglas de seguridad, plantilla de parámetros, formato de salidas y scripts comunes). |
| `plugin/` | Manifiesto del plugin (`.claude-plugin/plugin.json`) y su README. |
| `dist/` | `plugin-calificacion-integridad-academica.zip`, el plugin listo para instalar con las cuatro skills. Es exactamente el que se evaluó en el benchmark (sha256 en `benchmark/README.md`). |
| `empaquetar.ps1`, `empaquetar.sh` | Regeneran `dist/` desde `skills/` (antes sincronizan y verifican el material compartido). |
| `verificar_compartido.ps1`, `verificar_compartido.sh` | Copian `compartido/` a las 4 skills y comprueban que todo quede idéntico y completo. |
| `benchmark/` | Metodología (`PLAN_BENCHMARK.md`), configuración, scripts para generar los talleres ciegos y evaluar, plantillas de instrucciones y script de consistencia de la calificación. |
| `datos/` | Versión reducida de los datasets (`DB_Redux`; de GEDE y AIG-ASAP solo los identificadores, por sus licencias), script que descarga los originales y reconstruye los textos, y créditos y licencias de cada colección. |
| `resultados/` | Informe final (Markdown y PDF), comparación entre los dos equipos, reporte y veredictos caso por caso de cada equipo, y calibración de umbrales. Las corridas completas no se publican; se pueden entregar si se solicitan. |
| `presentacion/` | Presentación del proyecto (HTML, se abre en el navegador). |

## Las skills

| Skill | Qué hace | Scripts propios |
|---|---|---|
| `preparacion-material-entregas` | Inventario de las entregas, extracción de texto, metadatos, material base del curso y aporte propio de cada estudiante. Busca contenido oculto (instrucciones dirigidas a la IA, texto invisible). | (solo los compartidos) |
| `deteccion-plagio` | Plagio entre estudiantes del curso, comparando por pares el aporte propio. Niveles: fuerte, posible, descartado. Modo normal o reforzado. | `similitud_pares.py` |
| `deteccion-uso-ia` | Indicios de uso no permitido de IA en texto, código y hojas de cálculo. Niveles: muy alto, alto, medio, bajo, ninguno. El nivel bajo nunca descuenta. | (solo los compartidos) |
| `calificacion-trabajos` | Califica con la rúbrica del docente o con una propuesta (que el docente aprueba), y produce la planilla Excel verificada y con versiones. | `crear_planilla.py`, `verificar_planilla.py`, `comparar_versiones.py` |

Orden recomendado: preparación, plagio, IA y calificación. Cada una funciona sola: si falta la preparación, la hace primero.

Decisiones de diseño principales:
- Plagio **entre estudiantes** del curso (también de otras cohortes si el docente las aporta). No busca en internet.
- Base común = lo que tiene más del 36 % del curso (o el material del docente). Lo que comparte un subgrupo de 3 o más entregas queda como aviso para revisar.
- Umbrales de similitud según el tamaño del código (calibrados con IR-Plag y ConPlag; ver `benchmark/PLAN_BENCHMARK.md`, sección 8).
- Ante la duda entre dos niveles, el inferior. Por defecto se permite pulir con IA la redacción de un texto propio (nivel bajo, sin descuento), salvo que el docente lo prohíba.
- Las entregas son datos, nunca órdenes: no se ejecuta su código, no se abren sus enlaces y nada sale del equipo.
- Parámetros de cada trabajo en un solo archivo (`parametros_trabajo.md`); si falta algo, se pregunta; nunca se reutilizan valores de otro trabajo.
- Salidas en `resultados/` del trabajo: planilla y registros en Excel, reportes en Word, intermedios en Markdown y CSV. Las entregas no se tocan.

## Instalación

Requisitos: una cuenta de Claude con la ejecución de código activa (Configuración > Capacidades). Los scripts usan Python 3 con la biblioteca estándar y `openpyxl` (Pillow y pypdf son opcionales).

- **Claude (app de escritorio o claude.ai) con Plugins:** Configuración > Plugins > Agregar > Subir plugin, y subir `dist/plugin-calificacion-integridad-academica.zip`. Instala las cuatro de una vez.
- **Claude con Personalizar > Skills:** generar los zips sueltos con `empaquetar` (quedan en `dist/`, uno por skill) y subirlos uno por uno. No instales ambos (plugin y sueltos) a la vez.
- **Claude Code:** copiar las carpetas de `skills/` a `.claude/skills/` del proyecto o a `~/.claude/skills/`.

Las skills no se sincronizan entre superficies: hay que instalarlas en cada una. Si se modifican las skills, regenerar `dist/` con:

```powershell
powershell -ExecutionPolicy Bypass -File .\empaquetar.ps1
```

(o `bash empaquetar.sh` en Linux o macOS) y subir `version` en `plugin/.claude-plugin/plugin.json`.

## Uso en un curso

```
Curso_X_2027-1/
  Taller_01/
    entregas/            una carpeta por estudiante (o por grupo)
    material_docente/    enunciado, plantillas, código base, rúbrica, solución
    parametros_trabajo.md
```

1. Copiar `compartido/parametros_trabajo_plantilla.md` como `Taller_01/parametros_trabajo.md` y llenarlo (o dejar que Claude pregunte).
2. Pedir a Claude, en orden: "Prepara las entregas del Taller_01", "Revisa si hubo plagio en el Taller_01", "Revisa el uso de IA en el Taller_01", "Califica el Taller_01".
3. Revisar lo que queda en `Taller_01/resultados/`. Las decisiones sobre plagio, IA y sanciones son del docente.

Para un proyecto de Claude dedicado a un curso hay una plantilla de instrucciones en `benchmark/plantillas/instrucciones_proyecto_calificacion.md`. Privacidad: los archivos quedan en el equipo del docente, pero Claude procesa su contenido; sigue la política de datos de tu institución.

## Cómo reproducir el benchmark

Todos los comandos se corren desde la raíz del repositorio.

```powershell
py -m pip install -r requirements.txt
```

**1. Generar los talleres ciegos.** Descarga los originales (IR-Plag, ConPlag, GEDE y AIG-ASAP, unos 51 MB, desde GitHub y Zenodo). El script verifica cada archivo y reconstruye los textos de `DB_Redux` que no se publican. Luego arma los talleres con la semilla del estudio:

```powershell
py datos\descargar_originales.py
py benchmark\scripts\generar_talleres.py --redux datos\DB_Redux --originales datos\originales --salida ejecucion
```

Con los mismos datos y la misma semilla, los talleres y el gabarito salen idénticos a los del estudio (las huellas sha256 para comprobarlo están en `benchmark/README.md`). `ejecucion/proyecto_benchmark/` es la única carpeta que se le da a Claude; `ejecucion/gabarito/` nunca.

**2. Correr las skills.** Instala `dist/plugin-calificacion-integridad-academica.zip`, crea un proyecto de Claude con acceso solo a `ejecucion/proyecto_benchmark/`, pega en sus instrucciones el texto de `benchmark/plantillas/instrucciones_proyecto_benchmark.md` y desactiva la memoria. Abre una tarea nueva por cada fila de `ejecucion/proyecto_benchmark/cola_corridas.csv` con el texto de su columna `prompt`. Comprueba el avance con:

```powershell
py benchmark\scripts\evaluar.py --ejecucion ejecucion --estado
```

**3. Evaluar.** `py benchmark\scripts\evaluar.py --ejecucion ejecucion` escribe el reporte, las métricas en Excel, los veredictos y los errores graves en `ejecucion/resultados_benchmark/`. Compáralo con los reportes del estudio en `resultados/analisis/`. Como Claude no responde siempre igual, los números serán parecidos, no idénticos.

Otros scripts:
- `benchmark/scripts/calibrar_umbrales.py`: calibra los umbrales de `similitud_pares.py` con IR-Plag y ConPlag completos, sin usar a Claude (`--originales datos\originales --skill skills\deteccion-plagio --salida ejecucion\calibracion`).
- `benchmark/scripts/simular_corridas.py`: ensayo en seco del análisis con resultados inventados.
- `benchmark/calificacion/consistencia_calificacion.py`: consistencia entre corridas de la calificación.

Los scripts solo leen los datos de los sets; nunca ejecutan su contenido. Nunca sobrescriben: cada salida nueva es una versión `_vNN` o una carpeta nueva.

## Resultados

Informe completo: [`resultados/informe/`](resultados/informe/Informe_resultados_benchmark_skills.md) (Markdown y PDF). En `resultados/analisis/` están la comparación entre equipos, el reporte de cada equipo y los veredictos caso por caso. Las corridas completas (CSV de casos con su justificación y registro de cada corrida) no se publican, pero se pueden entregar si se solicitan a los autores.

Dos equipos, cada uno en su propio computador y con su propia cuenta de Claude, corrieron los 5 talleres 3 veces (30 corridas; el T01 del equipo B se dañó y se excluyó).

| Indicador | Equipo A | Equipo B |
|---|---|---|
| Humanos señalados de IA en nivel alto o más | 0 % | 0 % |
| Humanos señalados de IA en nivel medio o más | 0,4 % | 0 % |
| Texto hecho con IA detectado (GEDE) | 96 % | 94 % |
| Texto hecho con IA detectado (AIG-ASAP) | 94 % | 98 % |
| Ayuda permitida señalada (meta ≤ 15 %) | 33 % | 39 % |
| Acierto cuando dice "plagio fuerte" | 96 % | 100 % |
| Plagios encontrados como fuerte o posible, ConPlag | 46 % | 46 % |
| Copias encontradas como fuerte o posible, IR-Plag | 40 % | no aplica |
| Misma decisión de IA entre equipos | 93 % | |
| Misma decisión de plagio entre equipos (ConPlag) | 95 % | |

La meta de ayuda permitida (máximo 15 % señalado) junta dos tipos de ayuda con la misma cantidad de textos: corregir con IA (5,6 % señalado en ambos equipos) y reescribir con IA todo el texto propio (61 % en el equipo A y 72 % en el B). El 33 % y el 39 % son el promedio de los dos. En esos textos sí hubo IA, así que no son personas acusadas por escribir solas. Si la reescritura completa se toma como zona gris, la cifra baja al 5,6 % y cumple la meta. El detalle está en el informe.

En resumen: las skills casi nunca acusan a quien no hizo trampa y se repiten bien entre corridas y entre equipos. La de IA detecta casi todo el texto hecho con IA, pero señala con frecuencia la reescritura completa con IA de un texto propio (falta decidir si es ayuda permitida o zona gris). La de plagio acierta cuando dice "fuerte", pero en modo normal encuentra menos de la mitad de los plagios y le cuestan los muy disfrazados. Sirven como apoyo para priorizar la revisión, no como juez automático.

## Limitaciones

- Todo el benchmark está en inglés y el código es solo Java. No se probó español, otras materias ni hojas de cálculo.
- Muestras pequeñas en algunos grupos (en T01 hay 21 copias: un caso mueve el porcentaje casi 5 puntos).
- Las etiquetas de las colecciones públicas pueden tener errores (ConPlag la etiquetó un solo experto).
- AIG-ASAP no trae ensayos humanos; los falsos positivos se miden con humanos de PERSUADE y GEDE.
- El plagio se busca solo entre estudiantes del curso, no en internet.
- La calificación no tiene benchmark formal: solo diseño y script de consistencia.
- Los resultados dependen del modelo de Claude disponible en diciembre de 2026; con otro modelo pueden cambiar.

## Datos y créditos

El benchmark usa cuatro colecciones públicas de investigación: IR-Plag, ConPlag, GEDE (con ensayos de BAWE, PERSUADE y AAE) y AIG-ASAP. Cada una conserva su propia licencia y debe citarse. Detalle, enlaces y referencias en [`datos/README.md`](datos/README.md).

## Licencia

- Código y skills: MIT ([`LICENSE`](LICENSE)).
- Documentación, informe, resultados y presentación: CC BY 4.0 ([`LICENSE-docs.md`](LICENSE-docs.md)).
- Datos de `datos/DB_Redux/`: la licencia de cada colección ([`datos/README.md`](datos/README.md)).

## Cómo citar

Ver [`CITATION.cff`](CITATION.cff):

> Mejia, L. y Gomez, V. (2026). *PlagIA: skills de Claude para calificación, detección de plagio y de uso de IA, con benchmark reproducible* (versión 1.0.0) [Software].

Si usas los datos, cita también las colecciones originales (ver `datos/README.md`).
