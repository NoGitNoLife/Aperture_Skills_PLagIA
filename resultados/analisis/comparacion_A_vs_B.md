# Análisis comparativo: corridas A contra corridas B (13-dic-2026)

Fuente: `evaluar.py` sobre las corridas de los equipos A y B (3 rondas cada una), contra el gabarito del benchmark. El T01 de B se descartó por estar dañado (otra versión del taller, 47 entregas en vez de 100); en T01 solo cuenta A. Detalle por equipo en el reporte de `equipo_A/` y `equipo_B/`.

## Uso de IA (T03, T04, T05; 274 textos por ronda)

| Indicador | A | B |
|---|---|---|
| Humanos en alto o más | 0 de 282 | 0 de 282 |
| Humanos en medio o más | 1 de 282 (0,4 %) | 0 de 282 |
| Ayuda permitida en medio o más (Improve + Rewrite-Human) | 33,3 % | 38,9 % |
| Improve-Human en medio o más | 2 de 36 (5,6 %) | 2 de 36 (5,6 %) |
| Rewrite-Human en medio o más | 22 de 36 (61 %) | 26 de 36 (72 %) |
| Sensibilidad GEDE (IA no permitida) | 96,1 % | 93,9 % |
| Sensibilidad AIG-ASAP (5 modos) | 87,8 % | 94,9 % |
| AIG-ASAP raw | 93,8 % | 97,9 % |
| AIG-ASAP rewrite (paráfrasis) | 68,6 % | 88,2 % |
| AIG-ASAP polish (zona gris) señalado | 82,4 % | 92,2 % |
| Mismo nivel en las 3 rondas | 75,2 % (kappa 0,75) | 83,6 % (kappa 0,83) |
| Misma decisión señalado/no en las 3 rondas | 87,6 % (kappa 0,83) | 94,2 % (kappa 0,92) |

Acuerdo A contra B (mismo texto, misma ronda, 822 comparaciones): mismo nivel 80,5 %; misma decisión señalado/no 92,8 %; a un nivel o menos 97,7 %.

Con Rewrite-Human como zona gris, la ayuda permitida señalada queda en 5,6 % en ambos equipos (meta ≤ 15 %).

## Plagio

| Indicador | A · T02 ConPlag | B · T02 ConPlag | A · T01 IR-Plag |
|---|---|---|---|
| Pares positivos | 50 | 50 | 21 directos + 21 indirectos |
| Fuerte o posible (promedio por ronda) | 46,0 % | 46,0 % | 39,7 % (directos) |
| Fuerte | 42,0 % | 40,0 % | 11,1 % (7 de 63) |
| Hallado en al menos una ronda | 27 de 50 | 26 de 50 | 10 de 21 |
| Hallado en las 3 rondas | 20 de 50 | 21 de 50 | 6 de 21 |
| Precisión de fuerte | 100 % | 100 % | 70 % (7 de 10) |
| No plagiados en fuerte | 0 | 0 | 1 par (E041-E081) en las 3 rondas |
| No plagiados en posible | 1 de 150 | 1 de 150 | 30 de 1869 (1,6 %) |
| Indirectos (dos copias) fuerte o posible | — | — | 44,4 % |

IR-Plag (A) por nivel de ofuscación, fuerte o posible: L1 75 %, L2 25 %, L3 50 %, L4 22 %, L5 22 %, L6 33 % (9 a 12 pares por nivel).

Consistencia plagio: A (T01 + T02) misma clasificación 91,6 % (kappa 0,85), misma decisión 96,7 %; B (solo T02) 86,0 % (kappa 0,85), misma decisión 94,0 %. Acuerdo A contra B en T02 (pares etiquetados): misma decisión 94,7 %.

Pares señalados sin etiqueta en ConPlag (no evaluables, revisar a mano): A 12, B 16 (suma de las 3 rondas).

## Metas (A / B)

Cumple A 6 de 11; B 8 de 10 (sin la meta de IR-Plag). Fallan en ambos: ayuda permitida (salvo que Rewrite-Human sea zona gris) y recall de ConPlag (46 % contra 60 %). A además falla recall IR-Plag (40 % contra 80 %), no plagiados en fuerte (E041-E081) y consistencia de nivel IA (75 % contra 80 %).

## Errores graves

- A: E041-E081 en fuerte en las 3 rondas (no plagiados según IR-Plag; mismo error i*1609 y mismo encabezado: posible error de etiqueta o ejemplo del enunciado); 24 casos de ayuda permitida en medio o más (T03/T04); 1 humano PERSUADE en medio (T05, r1).
- B: 28 casos de ayuda permitida en medio o más (T03/T04). Ningún humano ni no plagiado en fuerte.
