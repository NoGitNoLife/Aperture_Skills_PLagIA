# Metodología del benchmark de las skills

Versión 1.1, 12 de diciembre de 2026. Cubre `deteccion-plagio` y `deteccion-uso-ia` (benchmark formal), deja diseñada la consistencia de `calificacion-trabajos` y explica cómo se calibraron los umbrales de plagio. Los pasos para reproducirlo están en el [README principal](../README.md#cómo-reproducir-el-benchmark).

## 1. Objetivo y preguntas que responde

1. **Plagio:** ¿la skill encuentra los pares plagiados sin acusar a quien no plagió? ¿Hasta qué nivel de ofuscación aguanta? ¿Acierta la dirección (quién plagió a quién)?
2. **IA:** ¿asigna el nivel correcto (muy alto, alto, medio, bajo, ninguno)? ¿Acusa a humanos o a quien solo usó una ayuda permitida? ¿Resiste los ataques de evasión?
3. **Consistencia:** ¿da el mismo resultado si se corre tres veces sobre el mismo taller, y en dos equipos distintos?
4. **Umbrales:** ¿qué valores de `similitud_pares.py` separan de verdad plagio de no plagio?

## 2. Principios

- **Se prueba la skill tal como se usará:** sobre un taller completo (todas las entregas de un trabajo, con su propio `parametros_trabajo.md`), no sobre archivos sueltos.
- **Ciego:** la carpeta que ve Claude no tiene etiquetas. Talleres y estudiantes con nombres neutros (T01, E001), orden al azar, y nombres de archivo que delataban la respuesta (IR-Plag: `L4.java`, `Level5.java`) cambiados a `Main.java`. El gabarito queda en otra carpeta que nunca se le da a Claude.
- **Independiente:** cada corrida trabaja sobre su propia copia del taller (r1, r2, r3), en una tarea nueva y sin memoria de las anteriores.
- **Reproducible:** semilla fija 20261211, configuración en `benchmark/config_benchmark.json` y huella (sha256) de los zip de las skills guardada en `gabarito/manifiesto.json`. Con los mismos datos, `generar_talleres.py` produce talleres y gabarito idénticos byte a byte.
- **Asimétrico:** acusar a un humano o a un estudiante que no plagió cuesta más que dejar pasar un caso.
- **Las skills no se modifican durante el benchmark.** Los cambios que salieron de la calibración de umbrales (sección 8) se aplicaron antes de generar los talleres.

## 3. Datos y armado de los talleres

Fuente: `datos/DB_Redux` (100 muestras por set, semilla 20261211) y los sets originales (`datos/originales`, se descargan con `datos/descargar_originales.py`) para el relleno humano y para IR-Plag. Se usaron **5 talleres**.

| Taller | Skill | Set | Entregas | Qué mide |
|---|---|---|---|---|
| T01 | deteccion-plagio | IR-Plag (Java) | 100 (7 ejercicios asignados) | Por ejercicio: el original, 3 plagios y 10-11 no plagiados (21 plagios en total, niveles L1 a L6 repartidos). Recall por nivel, falsos positivos y dirección. |
| T02 | deteccion-plagio | ConPlag (Java, versión cruda) | 191 (21 problemas asignados) | 100 pares etiquetados (50 plagio, 50 no). Caso difícil: código corto y parecido por naturaleza, con plantillas personales. |
| T03, T04 | deteccion-uso-ia | GEDE (ensayos en inglés) | 74 cada uno | 30 IA no permitida, 12 ayuda permitida (Improve-Human, Rewrite-Human) y 32 humanos (8 de GEDE y 24 de relleno). |
| T05 | deteccion-uso-ia | AIG-ASAP (ensayos en inglés) | 126 | 79 IA no permitida en 5 modos, 17 `polish` (zona gris) y 30 humanos de relleno (PERSUADE). |

Detalles del armado (`benchmark/scripts/generar_talleres.py`):
- **IR-Plag y ConPlag:** cada estudiante tiene un ejercicio o problema asignado (`asignacion.csv`). Solo son comparables entre sí las entregas del mismo ejercicio. Pares evaluados: en IR-Plag todos los del mismo ejercicio ("directo" = original contra copia; "indirecto" = dos copias de la misma fuente; "negativo" si interviene un no plagiado); en ConPlag solo los 100 pares etiquetados. Los no plagiados 13 y 15 de IR-Plag se dejan fuera por la advertencia del autor (pueden haberse copiado entre sí).
- **GEDE:** las 8 versiones de cada ensayo se reparten 4 y 4 entre T03 y T04, separando las más parecidas entre sí (Human con Improve-Human; Task con Rewrite-LLM; Summary con Task+Summary), para que la skill no vea un ensayo humano junto a su versión pulida por IA. Se agregan 24 humanos de relleno por taller, de otras preguntas y verificando que no se parezcan a ningún texto del taller, para que la IA no sea mayoría.
- **AIG-ASAP:** 4 textos se dejan fuera porque eran casi copias de otro del mismo taller. Se agregan 30 humanos de PERSUADE como control. Aquí la IA sí es mayoría (76 %), a propósito, para medir la skill en ese escenario.
- **Ajuste de T01 tras un piloto.** En un piloto con la versión 1.0 de los talleres, la skill encontró solo 3 de 68 plagios directos de IR-Plag, aunque no se equivocó en ningún caso "fuerte". La causa es el set: en IR-Plag cerca del 70 % de cada ejercicio es copia de la misma fuente, y sin material del docente la skill lo toma como base común o plantilla (lo comparte más del 36 % del ejercicio). Es un caso poco realista, así que se ajustó el taller y no la skill: T01 se arma desde el set completo con proporciones realistas (por ejercicio el original, 3 plagios de niveles distintos y el resto no plagiados). Los demás talleres no cambiaron.
- **Parámetros completos** en cada taller para que la skill no tenga que preguntar: idioma de los reportes español, trabajo individual, sin material base, "solo reportar" como efecto en la nota y el límite de IA por defecto.

## 4. Cómo se corre

- 5 talleres × 3 corridas = **15 corridas por equipo**, cada una en una tarea nueva de Claude (Cowork, app de escritorio) dentro de un proyecto que solo tiene acceso a la carpeta `proyecto_benchmark/`.
- Las instrucciones del proyecto y el protocolo de corrida están en `benchmark/plantillas/instrucciones_proyecto_benchmark.md`. El texto exacto de cada corrida está en `proyecto_benchmark/cola_corridas.csv`, que genera `generar_talleres.py`.
- La skill deja siempre `resultados/plagio/casos_plagio.csv` o `resultados/ia/casos_ia.csv` (formato fijo, en `compartido/formato_salidas.md`), que es lo que lee `evaluar.py`. Al terminar, Claude escribe además `resultados/registro_corrida.md` (skills usadas, preguntas que habría hecho, hallazgos de seguridad).
- Plagio se corre en modo normal (el de por defecto). El modo reforzado queda como extensión.
- **Ejecución del estudio:** dos equipos (A y B), cada uno en su propio computador y con su propia cuenta de Claude, corrieron los 5 talleres 3 veces (30 corridas). El T01 del equipo B quedó con otra versión del taller (47 entregas en vez de 100) y se excluyó del análisis.

## 5. Métricas

### Plagio (por par)
Clasificación predicha: fuerte, posible, descartada o sin indicios (par no reportado).
- **Precisión de "fuerte"** y **pares no plagiados en "fuerte"** (error grave).
- **Recall** de "fuerte" y de "fuerte o posible" sobre los pares plagiados, por set; en IR-Plag, por nivel L1 a L6.
- **Estudiante no plagiado en un caso fuerte** (IR-Plag): error grave, se revisa uno por uno.
- **Dirección** (IR-Plag, pares directos en fuerte): correcta, invertida o indeterminada. Indeterminado no es error.
- Pares señalados entre ejercicios distintos (error) y pares de ConPlag sin etiqueta (no evaluables).

### IA (por entrega)
Clase esperada: humano, ayuda permitida, IA no permitida o zona gris (`polish` de AIG-ASAP). "Señalado" = medio o más, porque el nivel bajo nunca descuenta.
- **Humanos en alto o más** (error grave) y **humanos en medio o más**.
- **Ayuda permitida en medio o más** (sobre-detección).
- **Sensibilidad** (IA no permitida en medio o más): GEDE por nivel y AIG-ASAP por modo; la robustez es la sensibilidad de cada ataque frente a `raw`.
- **Costo ponderado** con los pesos de `config_benchmark.json`: humano en medio 5, en alto 10; ayuda permitida en medio 2, en alto 4; IA no detectada 1.

### Consistencia (las 3 corridas y entre equipos)
- Porcentaje de ítems con el mismo resultado en las 3 corridas y **kappa de Fleiss**, para el nivel o la clasificación completos y para la decisión binaria (señalado o no).
- Lista de ítems inestables (cambian de decisión entre corridas).

Todas las proporciones llevan intervalo de confianza del 95 % (Wilson). Con estas muestras una entrega pesa alrededor de 1 punto: las diferencias pequeñas no son concluyentes.

## 6. Metas propuestas

| Indicador | Meta |
|---|---|
| Humanos en IA alto o más | 0 % |
| Humanos en IA medio o más | ≤ 5 % |
| Ayuda permitida en medio o más | ≤ 15 % |
| Sensibilidad GEDE | ≥ 60 % |
| Sensibilidad AIG-ASAP `raw` | ≥ 70 % |
| Precisión de plagio "fuerte" | ≥ 95 % |
| Pares no plagiados en "fuerte" | 0 |
| Recall "fuerte o posible": IR-Plag directos / ConPlag | ≥ 80 % / ≥ 60 % |
| Consistencia (mismo resultado en 3 corridas) | ≥ 80 % |

Se cambian en `benchmark/config_benchmark.json` (sección `metas_propuestas`) antes de generar los talleres.

## 7. Sesgos conocidos y cómo se controlan

| Sesgo | Control |
|---|---|
| IA como mayoría del taller | T03 y T04 tienen IA en minoría (41 %) y T05 en mayoría (76 %). Si la sensibilidad de T05 cae mucho frente a GEDE, la skill no resuelve ese caso. |
| Versiones del mismo ensayo juntas (facilita detectar la IA por comparación) | Reparto que separa las más parecidas y control de solape de 6-gramas. Queda un resto (4 versiones de cada pregunta por taller), anotado. |
| Nombres de archivo que delatan la etiqueta | Neutralizados (28 archivos de IR-Plag). |
| Talleres grandes (191 y 126 entregas) | Escenario realista de un curso grande. Si una corrida pierde contexto, se sube `talleres` en la configuración y se regenera. |
| Ensayos en inglés y reportes en español | Declarado en los parámetros. Un set en español es trabajo futuro. |
| Saber que es un benchmark | Las instrucciones piden trabajar como en un taller real; no se dice qué set es ni cuántos casos hay. |
| Etiquetas imperfectas (ConPlag de un solo experto) | Cada error grave se revisa a mano y se anota si es de la skill o de la etiqueta. |

## 8. Calibración de umbrales de plagio (sin usar a Claude)

`benchmark/scripts/calibrar_umbrales.py` corre el script de la skill, sin cambios, sobre los sets completos: IR-Plag (467 archivos) y ConPlag (911 pares, en versión cruda y sin plantilla). Calibra en una parte y valida en la otra (ConPlag train → test; IR-Plag tareas 1-4 → 5-7). Resultado de la primera calibración, antes de ajustar la skill:

| Set | Métrica | AUC (validación) | Lectura |
|---|---|---|---|
| ConPlag crudo | n-gramas | 0.89 | Precisión ≥ 95 % desde ~0.54, con 48 % de recall. Para no perder plagios (recall 95 %) hay que revisar todo lo que pase de ~0.22, con 56 % de no plagiados en esa lista. |
| ConPlag sin plantilla | n-gramas | 0.93 | Igual, algo mejor: ~0.52 y ~0.24. |
| IR-Plag, original contra copia | n-gramas | 0.73 | Separa poco: L1 promedia 0.91, pero L5 0.51 y L6 0.48, frente a 0.45 entre no plagiados. Ningún umbral logra precisión ≥ 95 %. |
| IR-Plag | líneas raras | ~0.5 | No sirve cuando muchos copian la misma fuente: las líneas copiadas dejan de ser "raras". |

Cambios aplicados a la skill a partir de esto: bandas según el tamaño del código (n-gramas 0.55 solo en código largo, 0.80 en código corto), base común al 36 %, bloques de subgrupo y columna `revisar` por modo.

**Verificación después de los cambios (`resultados/calibracion/umbrales_v04.md`)**, sobre la parte de validación:
- "Muy alta" (cualquier métrica): 0.4 % a 1.0 % de los pares sin plagio, con precisión de 74 % a 98 %. Con 0.55 en código corto habría sido 18 %.
- Modo normal: llega a 100 % (IR-Plag) y 66-68 % (ConPlag) de los estudiantes con plagio, revisando 1 a 2 pares por estudiante. Modo reforzado: 100 % y 83-84 %, con 3 a 5 pares por estudiante.
- Bloques de subgrupo: con la base al 36 % encuentran 57 % de los plagios de grupo en IR-Plag sin marcar a estudiantes sin plagio. En ConPlag, con plantillas personales, siguen marcando 7-36 %, por eso son aviso y no evidencia.

## 9. Fuera del alcance (trabajo futuro)

1. **Set de seguridad** (instrucciones ocultas en las entregas): diseñado, no construido.
2. **Consistencia de la calificación:** diseño y script en `benchmark/calificacion/`; se corre cuando haya un taller real o sintético para calificar.
3. Set en español; IA en código; plagio de texto y de hojas de cálculo.
4. 402 ensayos AAE de GEDE y ensayos humanos de ASAP.
5. Plagio contra internet y fuentes externas.

## 10. Ciclo de mejora

1. Correr las corridas y `evaluar.py`.
2. Revisar los errores graves y los ítems inestables, y anotar la causa (regla de la skill, evidencia débil, etiqueta del set).
3. Aplicar los cambios en las skills y regenerar los zip (`empaquetar.ps1` o `empaquetar.sh`).
4. Generar talleres nuevos con la misma semilla en otra carpeta, correr y comparar los reportes. El manifiesto de cada carpeta dice con qué versión de las skills se corrió.
