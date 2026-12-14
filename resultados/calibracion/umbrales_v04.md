# Verificación de las bandas de `similitud_pares.py`

Se ejecuta el script de la skill, sin cambios, sobre talleres armados con los sets etiquetados (cada archivo es el aporte de un estudiante; el script quita solo la base común por frecuencia). Se mide lo que de verdad ve Claude: la banda que asigna el script (con los umbrales de código largo o corto) frente a la etiqueta. Los umbrales se eligieron con los datos de calibración; las cifras que cuentan son las de validación (IR-Plag tareas 5-7; ConPlag pares de prueba de la división oficial).

Metas: en "muy alta", falsos positivos ≤ 2 % y precisión ≥ 90 %; en "media o más" (se revisa a mano), sensibilidad lo más alta posible.

## IR-Plag (única): solo pares directos (original contra plagio)

| Métrica | Tamaño | Pares (plagio / no) | AUC | Muy alta: sens. / FP / prec. | Media o más: sens. / FP |
|---|---|---|---|---|---|
| código (líneas) | corto | 83 / 866 | 0.830 | 15.7 % / 0.0 % / 100.0 % | 32.5 % / 0.5 % |
| código (líneas) | todos | 155 / 2682 | 0.663 | 8.4 % / 0.0 % / 100.0 % | 17.4 % / 0.1 % |
| código (líneas raras) | largo | 24 / 308 | 0.967 | 70.8 % / 2.6 % / 68.0 % | 100.0 % / 22.4 % |
| código (líneas raras) | todos | 155 / 2682 | 0.528 | 11.0 % / 0.3 % / 68.0 % | 15.5 % / 2.6 % |
| código (n-gramas) | corto | 155 / 2682 | 0.669 | 14.2 % / 0.1 % / 88.0 % | 29.0 % / 2.3 % |
| código (n-gramas) | todos | 155 / 2682 | 0.669 | 14.2 % / 0.1 % / 88.0 % | 29.0 % / 2.3 % |
| cualquiera | todos | 155 / 2682 | 0.677 | 18.1 % / 0.4 % / 73.7 % | 33.5 % / 4.1 % |

"Tamaño" separa los pares que el script marcó como código corto (usa umbrales más altos). Los pares sin ninguna coincidencia solo entran en "todos". "cualquiera" = la banda más alta del par entre las tres métricas.

## IR-Plag (única): todos los pares (incluye plagios de la misma fuente entre sí)

| Métrica | Tamaño | Pares (plagio / no) | AUC | Muy alta: sens. / FP / prec. | Media o más: sens. / FP |
|---|---|---|---|---|---|
| código (líneas) | corto | 1641 / 866 | 0.678 | 11.6 % / 0.0 % / 100.0 % | 21.8 % / 0.5 % |
| código (líneas) | todos | 4083 / 2682 | 0.563 | 4.7 % / 0.0 % / 100.0 % | 8.8 % / 0.1 % |
| código (líneas raras) | largo | 651 / 308 | 0.760 | 48.1 % / 2.6 % / 97.5 % | 65.3 % / 22.4 % |
| código (líneas raras) | todos | 4083 / 2682 | 0.527 | 7.7 % / 0.3 % / 97.5 % | 10.4 % / 2.6 % |
| código (n-gramas) | corto | 4083 / 2682 | 0.525 | 4.1 % / 0.1 % / 98.3 % | 11.9 % / 2.3 % |
| código (n-gramas) | todos | 4083 / 2682 | 0.525 | 4.1 % / 0.1 % / 98.3 % | 11.9 % / 2.3 % |
| cualquiera | todos | 4083 / 2682 | 0.529 | 9.5 % / 0.4 % / 97.5 % | 16.0 % / 4.1 % |

"Tamaño" separa los pares que el script marcó como código corto (usa umbrales más altos). Los pares sin ninguna coincidencia solo entran en "todos". "cualquiera" = la banda más alta del par entre las tres métricas.

## ConPlag (cruda): pares etiquetados

| Métrica | Tamaño | Pares (plagio / no) | AUC | Muy alta: sens. / FP / prec. | Media o más: sens. / FP |
|---|---|---|---|---|---|
| código (líneas) | largo | 99 / 315 | 0.803 | 40.4 % / 1.0 % / 93.0 % | 54.5 % / 6.0 % |
| código (líneas) | corto | 46 / 51 | 0.721 | 32.6 % / 0.0 % / 100.0 % | 37.0 % / 0.0 % |
| código (líneas) | todos | 186 / 495 | 0.687 | 29.6 % / 0.6 % / 94.8 % | 38.2 % / 3.8 % |
| código (líneas raras) | largo | 117 / 235 | 0.850 | 51.3 % / 1.7 % / 93.8 % | 61.5 % / 5.5 % |
| código (líneas raras) | todos | 186 / 495 | 0.682 | 32.3 % / 0.8 % / 93.8 % | 38.7 % / 2.6 % |
| código (n-gramas) | largo | 109 / 394 | 0.878 | 45.9 % / 1.0 % / 92.6 % | 86.2 % / 23.6 % |
| código (n-gramas) | corto | 66 / 101 | 0.911 | 24.2 % / 0.0 % / 100.0 % | 31.8 % / 0.0 % |
| código (n-gramas) | todos | 186 / 495 | 0.839 | 35.5 % / 0.8 % / 94.3 % | 61.8 % / 18.8 % |
| cualquiera | todos | 186 / 495 | 0.838 | 36.6 % / 1.0 % / 93.2 % | 62.4 % / 18.8 % |

"Tamaño" separa los pares que el script marcó como código corto (usa umbrales más altos). Los pares sin ninguna coincidencia solo entran en "todos". "cualquiera" = la banda más alta del par entre las tres métricas.

## ConPlag (sin plantilla): pares etiquetados

| Métrica | Tamaño | Pares (plagio / no) | AUC | Muy alta: sens. / FP / prec. | Media o más: sens. / FP |
|---|---|---|---|---|---|
| código (líneas) | largo | 76 / 190 | 0.839 | 44.7 % / 0.5 % / 97.1 % | 57.9 % / 2.6 % |
| código (líneas) | corto | 65 / 102 | 0.737 | 26.2 % / 0.0 % / 100.0 % | 29.2 % / 0.0 % |
| código (líneas) | todos | 186 / 495 | 0.721 | 27.4 % / 0.2 % / 98.1 % | 33.9 % / 1.0 % |
| código (líneas raras) | largo | 115 / 181 | 0.851 | 47.8 % / 1.1 % / 96.5 % | 57.4 % / 2.2 % |
| código (líneas raras) | todos | 186 / 495 | 0.706 | 29.6 % / 0.4 % / 96.5 % | 35.5 % / 0.8 % |
| código (n-gramas) | largo | 77 / 292 | 0.939 | 54.5 % / 0.3 % / 97.7 % | 89.6 % / 14.7 % |
| código (n-gramas) | corto | 101 / 203 | 0.883 | 17.8 % / 0.0 % / 100.0 % | 26.7 % / 0.0 % |
| código (n-gramas) | todos | 186 / 495 | 0.875 | 32.3 % / 0.2 % / 98.4 % | 51.6 % / 8.7 % |
| cualquiera | todos | 186 / 495 | 0.875 | 33.9 % / 0.4 % / 96.9 % | 52.2 % / 8.9 % |

"Tamaño" separa los pares que el script marcó como código corto (usa umbrales más altos). Los pares sin ninguna coincidencia solo entran en "todos". "cualquiera" = la banda más alta del par entre las tres métricas.

## Alertas por estudiante (validación)

| Set | Estudiantes (con plagio / sin) | En bloque de subgrupo con su par: plagio | En algún bloque: sin plagio | Vecino destaca: plagio / sin plagio | Código corto |
|---|---|---|---|---|---|
| IR-Plag (única) | 158 / 45 | 57.0 % | 0.0 % | 48.7 % / 4.4 % | 100.0 % |
| ConPlag (cruda) | 246 / 472 | 24.4 % | 36.0 % | 56.1 % / 13.3 % | 12.0 % |
| ConPlag (sin plantilla) | 246 / 472 | 13.0 % | 7.2 % | 58.1 % / 6.4 % | 25.8 % |

Los bloques de subgrupo y el vecino que destaca son avisos para revisar a mano, no evidencia: se espera que encuentren buena parte del plagio y que también marquen a estudiantes sin plagio.

## Modo normal y modo reforzado (columna "revisar" del script)

| Set | Estudiantes con plagio alcanzados: normal / reforzado (validación) | Pares a revisar por estudiante: normal / reforzado (todo el set) |
|---|---|---|
| IR-Plag (única) | 100.0 % / 100.0 % | 2.2 / 4.0 |
| ConPlag (cruda) | 66.3 % / 84.1 % | 0.9 / 5.5 |
| ConPlag (sin plantilla) | 67.5 % / 83.3 % | 0.8 / 3.4 |

"Alcanzado" = al menos uno de sus pares de plagio etiquetados queda marcado para revisar en ese modo. En IR-Plag cuenta también el plagio entre copias de la misma fuente.

## Cómo leer este reporte

- Si en validación "muy alta" supera 2 % de falsos positivos en algún tamaño, subir ese umbral en `BANDAS` (script) y en la tabla del Paso 2 de `plagio_pasos.md`, y volver a correr este script.
- La métrica solo prioriza: lo que importa es que el plagio quede en "media o más" para que Claude lo lea.
- Un AUC cercano a 0.5 indica que la métrica no separa: ahí decide la revisión a mano.
