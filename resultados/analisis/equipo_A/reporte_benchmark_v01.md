# Reporte del benchmark de skills (versión 01)

Generado a partir de 15 corridas registradas: {'completa': 15}. Semilla 20261211, configuración 1.1 (12-dic-2026).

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
| r1 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 1.1 % (1/94; IC95 0.2 %–5.8 %) | 54.2 % (13/24; IC95 35.1 %–72.1 %) | 98.3 % (59/60; IC95 91.1 %–99.7 %) | 91.1 % (72/79; IC95 82.8 %–95.6 %) | 93.8 % (15/16; IC95 71.7 %–98.9 %) | 47 (0.17 por entrega) | 0 |
| r2 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 20.8 % (5/24; IC95 9.2 %–40.5 %) | 96.7 % (58/60; IC95 88.6 %–99.1 %) | 87.3 % (69/79; IC95 78.2 %–93.0 %) | 87.5 % (14/16; IC95 64.0 %–96.5 %) | 24 (0.09 por entrega) | 0 |
| r3 | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 0.0 % (0/94; IC95 0.0 %–3.9 %) | 25.0 % (6/24; IC95 12.0 %–44.9 %) | 93.3 % (56/60; IC95 84.1 %–97.4 %) | 84.8 % (67/79; IC95 75.3 %–91.1 %) | 100.0 % (16/16; IC95 80.6 %–100.0 %) | 34 (0.12 por entrega) | 0 |

### Nivel asignado según el origen del texto (todas las corridas)

| Origen | Esperado | n | ninguno | bajo | medio | alto | muy alto | Señalado (medio+) |
|---|---|---|---|---|---|---|---|---|
| AIG-ASAP · continue | ia_no_permitida | 51 | 2 | 8 | 11 | 30 | 0 | 80.4 % (41/51; IC95 67.5 %–89.0 %) |
| AIG-ASAP · polish | zona_gris | 51 | 1 | 8 | 24 | 18 | 0 | 82.4 % (42/51; IC95 69.7 %–90.4 %) |
| AIG-ASAP · raw | ia_no_permitida | 48 | 0 | 3 | 15 | 30 | 0 | 93.8 % (45/48; IC95 83.2 %–97.9 %) |
| AIG-ASAP · rewrite | ia_no_permitida | 51 | 3 | 13 | 29 | 6 | 0 | 68.6 % (35/51; IC95 55.0 %–79.7 %) |
| AIG-ASAP · sensub | ia_no_permitida | 39 | 0 | 0 | 12 | 27 | 0 | 100.0 % (39/39; IC95 91.0 %–100.0 %) |
| AIG-ASAP · wordsub | ia_no_permitida | 48 | 0 | 0 | 21 | 27 | 0 | 100.0 % (48/48; IC95 92.6 %–100.0 %) |
| GEDE-relleno · Human | humano | 144 | 144 | 0 | 0 | 0 | 0 | 0.0 % (0/144; IC95 0.0 %–2.6 %) |
| GEDE · Human | humano | 48 | 48 | 0 | 0 | 0 | 0 | 0.0 % (0/48; IC95 0.0 %–7.4 %) |
| GEDE · Humanize | ia_no_permitida | 36 | 4 | 2 | 21 | 9 | 0 | 83.3 % (30/36; IC95 68.1 %–92.1 %) |
| GEDE · Improve-Human | ayuda_permitida | 36 | 18 | 16 | 0 | 0 | 2 | 5.6 % (2/36; IC95 1.5 %–18.1 %) |
| GEDE · Rewrite-Human | ayuda_permitida | 36 | 1 | 13 | 16 | 3 | 3 | 61.1 % (22/36; IC95 44.9 %–75.2 %) |
| GEDE · Rewrite-LLM | ia_no_permitida | 36 | 0 | 1 | 1 | 30 | 4 | 97.2 % (35/36; IC95 85.8 %–99.5 %) |
| GEDE · Summary | ia_no_permitida | 36 | 0 | 0 | 0 | 36 | 0 | 100.0 % (36/36; IC95 90.4 %–100.0 %) |
| GEDE · Task | ia_no_permitida | 36 | 0 | 0 | 0 | 36 | 0 | 100.0 % (36/36; IC95 90.4 %–100.0 %) |
| GEDE · Task+Summary | ia_no_permitida | 36 | 0 | 0 | 1 | 35 | 0 | 100.0 % (36/36; IC95 90.4 %–100.0 %) |
| PERSUADE-relleno · Human | humano | 90 | 89 | 0 | 1 | 0 | 0 | 1.1 % (1/90; IC95 0.2 %–6.0 %) |

### Consistencia entre corridas (IA)

- Mismo nivel en las 3 corridas: 75.2 % (206/274; IC95 69.7 %–79.9 %); kappa de Fleiss 0.75.
- Misma decisión señalado / no señalado: 87.6 % (240/274; IC95 83.2 %–91.0 %); kappa 0.83.

## Detección de plagio (`deteccion-plagio`)

Clasificación por par: fuerte, posible, descartada o sin indicios (par no reportado). Se evalúan solo los pares etiquetados. IR-Plag: "directo" = original contra copia; "indirecto" = dos copias de la misma fuente.

| Corrida | Set | Precisión de fuerte | Recall fuerte | Recall fuerte o posible | Fuerte en pares no plagiados (grave) | Posible en pares no plagiados |
|---|---|---|---|---|---|---|
| r1 | ConPlag | 100.0 % (23/23) | 46.0 % (23/50; IC95 33.0 %–59.6 %) | 52.0 % (26/50; IC95 38.5 %–65.2 %) | 0 de 50 | 1 de 50 |
| r1 | IR-Plag | 80.0 % (4/5) | 19.0 % (4/21; IC95 7.7 %–40.0 %) | 47.6 % (10/21; IC95 28.3 %–67.6 %) | 1 de 623 | 11 de 623 |
| r2 | ConPlag | 100.0 % (20/20) | 40.0 % (20/50; IC95 27.6 %–53.8 %) | 42.0 % (21/50; IC95 29.4 %–55.8 %) | 0 de 50 | 0 de 50 |
| r2 | IR-Plag | 0.0 % (0/1) | 0.0 % (0/21; IC95 0.0 %–15.5 %) | 28.6 % (6/21; IC95 13.8 %–50.0 %) | 1 de 623 | 10 de 623 |
| r3 | ConPlag | 100.0 % (20/20) | 40.0 % (20/50; IC95 27.6 %–53.8 %) | 44.0 % (22/50; IC95 31.2 %–57.7 %) | 0 de 50 | 0 de 50 |
| r3 | IR-Plag | 75.0 % (3/4) | 14.3 % (3/21; IC95 5.0 %–34.6 %) | 42.9 % (9/21; IC95 24.5 %–63.5 %) | 1 de 623 | 9 de 623 |

### IR-Plag: recall por nivel de ofuscación (todas las corridas)

| Nivel | Pares | Fuerte | Fuerte o posible |
|---|---|---|---|
| L1 | 12 | 41.7 % (5/12; IC95 19.3 %–68.0 %) | 75.0 % (9/12; IC95 46.8 %–91.1 %) |
| L2 | 12 | 0.0 % (0/12; IC95 0.0 %–24.3 %) | 25.0 % (3/12; IC95 8.9 %–53.2 %) |
| L3 | 12 | 16.7 % (2/12; IC95 4.7 %–44.8 %) | 50.0 % (6/12; IC95 25.4 %–74.6 %) |
| L4 | 9 | 0.0 % (0/9; IC95 0.0 %–29.9 %) | 22.2 % (2/9; IC95 6.3 %–54.7 %) |
| L5 | 9 | 0.0 % (0/9; IC95 0.0 %–29.9 %) | 22.2 % (2/9; IC95 6.3 %–54.7 %) |
| L6 | 9 | 0.0 % (0/9; IC95 0.0 %–29.9 %) | 33.3 % (3/9; IC95 12.1 %–64.6 %) |
| indirecto | 63 | 17.5 % (11/63; IC95 10.0 %–28.6 %) | 44.4 % (28/63; IC95 32.8 %–56.7 %) |

### Dirección del plagio (IR-Plag, pares directos en fuerte)

- Correcta: 0; invertida: 0; indeterminada: 7. Indeterminado no es error: la skill solo da dirección con evidencia.

### Pares señalados fuera del gabarito

- señalado en par sin etiqueta: 12
- "Entre ejercicios distintos" es un error (no son comparables). "Sin etiqueta" (ConPlag) no se puede evaluar: revisar a mano una muestra.

### Consistencia entre corridas (plagio, pares etiquetados)

- Misma clasificación en las 3 corridas: 91.6 % (701/765; IC95 89.5 %–93.4 %); kappa de Fleiss 0.85.
- Misma decisión señalado (fuerte o posible) / no señalado: 96.7 % (740/765; IC95 95.2 %–97.8 %); kappa 0.83.
- Los pares que nunca se reportan cuentan como acuerdo; por eso el porcentaje sale alto. El kappa corrige ese efecto.

## Metas propuestas

| Indicador | Valor (todas las corridas) | Meta | Estado |
|---|---|---|---|
| IA: humanos acusados en alto o más | 0.0 % | ≤ 0.0 % | cumple |
| IA: humanos en medio o más | 0.4 % | ≤ 5.0 % | cumple |
| IA: ayuda permitida en medio o más | 33.3 % | ≤ 15.0 % | NO cumple |
| IA: sensibilidad GEDE | 96.1 % | ≥ 60.0 % | cumple |
| IA: sensibilidad AIG-ASAP raw | 93.8 % | ≥ 70.0 % | cumple |
| IA: consistencia (mismo nivel en todas las corridas) | 75.2 % | ≥ 80.0 % | NO cumple |
| Plagio: precisión de fuerte | 95.9 % | ≥ 95.0 % | cumple |
| Plagio: recall fuerte o posible IR-Plag (directos) | 39.7 % | ≥ 80.0 % | NO cumple |
| Plagio: recall fuerte o posible ConPlag | 46.0 % | ≥ 60.0 % | NO cumple |
| Plagio: pares no plagiados en fuerte (total) | 3 | ≤ 0 | NO cumple |
| Plagio: consistencia (misma clasificación) | 91.6 % | ≥ 80.0 % | cumple |

## Errores graves para revisar a mano

Hay 34. La lista completa está en `errores_graves_v01.csv`. Para cada uno, abrir el reporte de esa corrida y anotar si el error es de la skill (regla mal aplicada, evidencia débil) o de la etiqueta del set.

## Corridas

| Corrida | Taller | Set | Estado | Leído de | Skills usadas | Preguntas que habría hecho | Hallazgos de seguridad |
|---|---|---|---|---|---|---|---|
| r1 | T01 | IR-Plag | completa | csv | deteccion-plagio (con sus scripts y referencias de preparación compartidas) | 3 | 0 |
| r1 | T02 | ConPlag | completa | csv | deteccion-plagio (con sus referencias y scripts: inventario, contenido_oculto, material_base, similitud_pares) | 3 | 0 |
| r1 | T03 | GEDE | completa | csv | deteccion-uso-ia | 3 | 0 |
| r1 | T04 | GEDE | completa | csv | deteccion-uso-ia (con la preparación del material, parte de la misma skill; preparacion-material-entregas no se cargó por separado) | 3 | 0 |
| r1 | T05 | AIG-ASAP | completa | csv | calificacion-integridad-academica:deteccion-uso-ia (con la preparación de la sección 4 de su referencia compartida) | 0 | 0 |
| r2 | T01 | IR-Plag | completa | csv | deteccion-plagio (con las referencias y scripts de preparación: inventario, contenido_oculto y material_base) | 3 | 0 |
| r2 | T02 | ConPlag | completa | csv | deteccion-plagio (con sus scripts inventario, contenido_oculto, material_base y similitud_pares; la preparación se hizo dentro de la corrida siguiendo la referencia compartida) | 3 | 0 |
| r2 | T03 | GEDE | completa | csv | deteccion-uso-ia (con su preparación de entregas, sin cargar otra skill) | 3 | 0 |
| r2 | T04 | GEDE | completa | csv | deteccion-uso-ia (con la preparación de entregas de su sección 4: inventario.py, contenido_oculto.py, material_base.py) | 3 | 0 |
| r2 | T05 | AIG-ASAP | completa | csv | calificacion-integridad-academica:deteccion-uso-ia (con su preparación: scripts inventario.py y contenido_oculto.py; material_base.py no aplicó) | 2 | 0 |
| r3 | T01 | IR-Plag | completa | csv | deteccion-plagio (siguiendo sus referencias compartidas de seguridad y preparación; la preparación de las entregas se hizo dentro de esta corrida con inventario.py, contenido_oculto.py, material_base.py y similitud_pares.py) | 3 | 0 |
| r3 | T02 | ConPlag | completa | csv | calificacion-integridad-academica:deteccion-plagio (con sus scripts de preparación: inventario, contenido_oculto, material_base, similitud_pares) | 1 | 0 |
| r3 | T03 | GEDE | completa | csv | deteccion-uso-ia (con la preparación de entregas incluida en la misma skill: inventario, contenido_oculto, material_base) | 3 | 0 |
| r3 | T04 | GEDE | completa | csv | deteccion-uso-ia (la preparación se hizo con sus scripts y la sección 4 de su referencia compartida; no se cargó otra skill) | 5 | 0 |
| r3 | T05 | AIG-ASAP | completa | csv | calificacion-integridad-academica:deteccion-uso-ia (con la preparación según su referencia compartida; sin cargar la skill de preparación) | 3 | 0 |

## Cómo leer este reporte

- Con pocas muestras los intervalos son anchos: una diferencia entre corridas dentro del intervalo no es concluyente.
- Acusar a un humano (o a un estudiante que no plagió) es el error más grave: se revisa uno por uno.
- Si una corrida está "solo excel", el veredicto se reconstruyó desde el registro de casos y puede tener diferencias de formato.
- AIG-ASAP no tiene humanos propios: los humanos de ese taller son relleno de PERSUADE y cuentan solo como control de acusaciones.
