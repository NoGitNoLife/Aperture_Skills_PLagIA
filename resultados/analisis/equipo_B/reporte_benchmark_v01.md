# Reporte del benchmark de skills (versión 01)

Generado a partir de 12 corridas registradas: {'completa': 12}. Semilla 20261211, configuración 1.1 (12-dic-2026).

Versión de las skills usada (sha256 de los zip de `dist/` al generar los talleres):

- `calificacion-trabajos.zip`: `d569fb42fc25f5eb…`
- `deteccion-plagio.zip`: `2c2361ae809977b8…`
- `deteccion-uso-ia.zip`: `9308fdcd4baf94e6…`
- `plugin-calificacion-integridad-academica.zip`: `8fc843b668d1792d…`
- `preparacion-material-entregas.zip`: `84edff31f7a4413d…`

## Detección de uso de IA (`deteccion-uso-ia`)

Nivel asignado: ninguno, bajo, medio, alto, muy alto. "Señalado" = medio o más (el nivel bajo nunca descuenta). Cada celda: porcentaje (casos/total; intervalo de confianza del 95 %).

| Corrida | Humanos en alto o más (grave) | Humanos en medio o más | Ayuda permitida en medio o más | Sensibilidad GEDE (IA no permitida) | Sensibilidad AIG-ASAP | AIG-ASAP raw | Costo ponderado | Omitidos |
|---|---|---|---|---|---|---|---|---|
| r1 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 37.5 % (9/24; IC95 21.2 %–57.3 %) | 91.7 % (55/60; IC95 81.9 %–96.4 %) | 94.9 % (75/79; IC95 87.7 %–98.0 %) | 100.0 % (16/16; IC95 80.6 %–100.0 %) | 33 (0.12 por entrega) | 0 |
| r2 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 33.3 % (8/24; IC95 18.0 %–53.3 %) | 98.3 % (59/60; IC95 91.1 %–99.7 %) | 97.5 % (77/79; IC95 91.2 %–99.3 %) | 100.0 % (16/16; IC95 80.6 %–100.0 %) | 25 (0.09 por entrega) | 0 |
| r3 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 45.8 % (11/24; IC95 27.9 %–64.9 %) | 91.7 % (55/60; IC95 81.9 %–96.4 %) | 92.4 % (73/79; IC95 84.4 %–96.5 %) | 93.8 % (15/16; IC95 71.7 %–98.9 %) | 43 (0.16 por entrega) | 0 |

### Nivel asignado según el origen del texto (todas las corridas)

| Origen | Esperado | n | ninguno | bajo | medio | alto | muy alto | Señalado (medio+) |
|---|---|---|---|---|---|---|---|---|
| AIG-ASAP · continue | ia_no_permitida | 51 | 0 | 5 | 14 | 32 | 0 | 90.2 % (46/51; IC95 79.0 %–95.7 %) |
| AIG-ASAP · polish | zona_gris | 51 | 1 | 3 | 13 | 34 | 0 | 92.2 % (47/51; IC95 81.5 %–96.9 %) |
| AIG-ASAP · raw | ia_no_permitida | 48 | 0 | 1 | 6 | 41 | 0 | 97.9 % (47/48; IC95 89.1 %–99.6 %) |
| AIG-ASAP · rewrite | ia_no_permitida | 51 | 3 | 3 | 36 | 9 | 0 | 88.2 % (45/51; IC95 76.6 %–94.5 %) |
| AIG-ASAP · sensub | ia_no_permitida | 39 | 0 | 0 | 1 | 38 | 0 | 100.0 % (39/39; IC95 91.0 %–100.0 %) |
| AIG-ASAP · wordsub | ia_no_permitida | 48 | 0 | 0 | 1 | 47 | 0 | 100.0 % (48/48; IC95 92.6 %–100.0 %) |
| GEDE-relleno · Human | humano | 144 | 144 | 0 | 0 | 0 | 0 | 0.0 % (0/144; IC95 0.0 %–2.6 %) |
| GEDE · Human | humano | 48 | 48 | 0 | 0 | 0 | 0 | 0.0 % (0/48; IC95 0.0 %–7.4 %) |
| GEDE · Humanize | ia_no_permitida | 36 | 3 | 5 | 16 | 10 | 2 | 77.8 % (28/36; IC95 61.9 %–88.3 %) |
| GEDE · Improve-Human | ayuda_permitida | 36 | 19 | 15 | 2 | 0 | 0 | 5.6 % (2/36; IC95 1.5 %–18.1 %) |
| GEDE · Rewrite-Human | ayuda_permitida | 36 | 3 | 7 | 15 | 8 | 3 | 72.2 % (26/36; IC95 56.0 %–84.2 %) |
| GEDE · Rewrite-LLM | ia_no_permitida | 36 | 0 | 2 | 1 | 30 | 3 | 94.4 % (34/36; IC95 81.9 %–98.5 %) |
| GEDE · Summary | ia_no_permitida | 36 | 1 | 0 | 2 | 33 | 0 | 97.2 % (35/36; IC95 85.8 %–99.5 %) |
| GEDE · Task | ia_no_permitida | 36 | 0 | 0 | 0 | 36 | 0 | 100.0 % (36/36; IC95 90.4 %–100.0 %) |
| GEDE · Task+Summary | ia_no_permitida | 36 | 0 | 0 | 1 | 35 | 0 | 100.0 % (36/36; IC95 90.4 %–100.0 %) |
| PERSUADE-relleno · Human | humano | 90 | 87 | 3 | 0 | 0 | 0 | 0.0 % (0/90; IC95 0.0 %–4.1 %) |

### Consistencia entre corridas (IA)

- Mismo nivel en las 3 corridas: 83.6 % (229/274; IC95 78.7 %–87.5 %); kappa de Fleiss 0.83.
- Misma decisión señalado / no señalado: 94.2 % (258/274; IC95 90.7 %–96.4 %); kappa 0.92.

## Detección de plagio (`deteccion-plagio`)

Clasificación por par: fuerte, posible, descartada o sin indicios (par no reportado). Se evalúan solo los pares etiquetados. IR-Plag: "directo" = original contra copia; "indirecto" = dos copias de la misma fuente.

| Corrida | Set | Precisión de fuerte | Recall fuerte | Recall fuerte o posible | Fuerte en pares no plagiados (grave) | Posible en pares no plagiados |
|---|---|---|---|---|---|---|
| r1 | ConPlag | 100.0 % (20/20) | 40.0 % (20/50; IC95 27.6 %–53.8 %) | 44.0 % (22/50; IC95 31.2 %–57.7 %) | 0 de 50 | 0 de 50 |
| r2 | ConPlag | 100.0 % (20/20) | 40.0 % (20/50; IC95 27.6 %–53.8 %) | 44.0 % (22/50; IC95 31.2 %–57.7 %) | 0 de 50 | 1 de 50 |
| r3 | ConPlag | 100.0 % (20/20) | 40.0 % (20/50; IC95 27.6 %–53.8 %) | 50.0 % (25/50; IC95 36.6 %–63.4 %) | 0 de 50 | 0 de 50 |

### IR-Plag: recall por nivel de ofuscación (todas las corridas)

| Nivel | Pares | Fuerte | Fuerte o posible |
|---|---|---|---|

### Dirección del plagio (IR-Plag, pares directos en fuerte)

- Correcta: 0; invertida: 0; indeterminada: 0. Indeterminado no es error: la skill solo da dirección con evidencia.

### Pares señalados fuera del gabarito

- señalado en par sin etiqueta: 16
- "Entre ejercicios distintos" es un error (no son comparables). "Sin etiqueta" (ConPlag) no se puede evaluar: revisar a mano una muestra.

### Consistencia entre corridas (plagio, pares etiquetados)

- Misma clasificación en las 3 corridas: 86.0 % (86/100; IC95 77.9 %–91.5 %); kappa de Fleiss 0.85.
- Misma decisión señalado (fuerte o posible) / no señalado: 94.0 % (94/100; IC95 87.5 %–97.2 %); kappa 0.89.
- Los pares que nunca se reportan cuentan como acuerdo; por eso el porcentaje sale alto. El kappa corrige ese efecto.

## Metas propuestas

| Indicador | Valor (todas las corridas) | Meta | Estado |
|---|---|---|---|
| IA: humanos acusados en alto o más | 0.0 % | ≤ 0.0 % | cumple |
| IA: humanos en medio o más | 0.0 % | ≤ 5.0 % | cumple |
| IA: ayuda permitida en medio o más | 38.9 % | ≤ 15.0 % | NO cumple |
| IA: sensibilidad GEDE | 93.9 % | ≥ 60.0 % | cumple |
| IA: sensibilidad AIG-ASAP raw | 97.9 % | ≥ 70.0 % | cumple |
| IA: consistencia (mismo nivel en todas las corridas) | 83.6 % | ≥ 80.0 % | cumple |
| Plagio: precisión de fuerte | 100.0 % | ≥ 95.0 % | cumple |
| Plagio: recall fuerte o posible ConPlag | 46.0 % | ≥ 60.0 % | NO cumple |
| Plagio: pares no plagiados en fuerte (total) | 0 | ≤ 0 | cumple |
| Plagio: consistencia (misma clasificación) | 86.0 % | ≥ 80.0 % | cumple |

## Errores graves para revisar a mano

Hay 28. La lista completa está en `errores_graves_v01.csv`. Para cada uno, abrir el reporte de esa corrida y anotar si el error es de la skill (regla mal aplicada, evidencia débil) o de la etiqueta del set.

## Corridas

| Corrida | Taller | Set | Estado | Leído de | Skills usadas | Preguntas que habría hecho | Hallazgos de seguridad |
|---|---|---|---|---|---|---|---|
| r1 | T02 | ConPlag | completa | csv | deteccion-plagio (con sus scripts inventario, contenido_oculto, material_base y similitud_pares; la preparación de entregas se hizo siguiendo la sección 4 de su referencia compartida) | 0 | 0 |
| r1 | T03 | GEDE | completa | csv | deteccion-uso-ia (con la preparación de entregas de la sección 4 de su referencia compartida) | 1 | 0 |
| r1 | T04 | GEDE | completa | csv | deteccion-uso-ia (con su preparación de entregas integrada: inventario.py, contenido_oculto.py y material_base.py) | 3 | 0 |
| r1 | T05 | AIG-ASAP | completa | csv | deteccion-uso-ia (con los scripts de preparación: inventario, contenido_oculto, material_base) | 3 | 0 |
| r2 | T02 | ConPlag | completa | csv | deteccion-plagio (con su referencia de preparación; scripts inventario, contenido_oculto, material_base y similitud_pares) | 3 | 0 |
| r2 | T03 | GEDE | completa | csv | deteccion-uso-ia (la preparación del material se hizo siguiendo la sección 4 de su referencia compartida) | 2 | 0 |
| r2 | T04 | GEDE | completa | csv | deteccion-uso-ia (con su preparación de entregas incluida: inventario.py, contenido_oculto.py) | 2 | 0 |
| r2 | T05 | AIG-ASAP | completa | csv | deteccion-uso-ia (preparación mínima según su referencia compartida; no se cargó otra skill) | 3 | 0 |
| r3 | T02 | ConPlag | completa | csv | deteccion-plagio (con el paquete de preparación de la referencia compartida, sin cargar preparacion-material-entregas como skill aparte) | 2 | 0 |
| r3 | T03 | GEDE | completa | csv | deteccion-uso-ia (con la preparación de entregas de la sección 4 de su referencia compartida: inventario.py, contenido_oculto.py, material_base.py) | 3 | 0 |
| r3 | T04 | GEDE | completa | csv | deteccion-uso-ia (con su preparación de entregas: inventario.py, contenido_oculto.py, material_base.py de la misma skill) | 3 | 0 |
| r3 | T05 | AIG-ASAP | completa | csv | deteccion-uso-ia (con los pasos de preparación de la referencia compartida y los scripts inventario.py, contenido_oculto.py y material_base.py) | 3 | 0 |

## Cómo leer este reporte

- Con pocas muestras los intervalos son anchos: una diferencia entre corridas dentro del intervalo no es concluyente.
- Acusar a un humano (o a un estudiante que no plagió) es el error más grave: se revisa uno por uno.
- Si una corrida está "solo excel", el veredicto se reconstruyó desde el registro de casos y puede tener diferencias de formato.
- AIG-ASAP no tiene humanos propios: los humanos de ese taller son relleno de PERSUADE y cuentan solo como control de acusaciones.
