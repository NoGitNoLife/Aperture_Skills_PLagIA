# Consistencia de `calificacion-trabajos` (benchmark "soft")

La calificación no tiene benchmark formal contra notas "correctas"; se mide si da el mismo resultado al correrla varias veces sobre el mismo taller. Estado: diseñado, con script listo; se corre cuando haya un taller para calificar.

## Qué se corre
- Un taller real anonimizado (preferible) o uno sintético, con enunciado y, si existe, rúbrica.
- Dos modos, cada uno 3 veces, en tareas separadas de Cowork y sobre copias independientes del taller (mismo esquema r1, r2, r3 del benchmark):
  1. **Rúbrica dada:** mide si la skill se ciñe a la rúbrica y aplica igual los niveles.
  2. **Rúbrica generada:** mide además si la rúbrica que propone es estable. Como la skill pide aprobar la rúbrica antes de calificar, en el benchmark se acepta la propuesta tal cual y se anota.
- Mismo protocolo que el benchmark: parámetros completos, sin memoria entre corridas y sin preguntas (opción conservadora y anotada).

## Qué se mide (`consistencia_calificacion.py`)
| Indicador | Meta propuesta |
|---|---|
| Diferencia máxima de nota final por estudiante (escala 0-5) | mediana ≤ 0.1 y máximo ≤ 0.3 |
| Mismo estado aprobado / no aprobado en las 3 corridas | 100 % |
| Diferencia por criterio (con rúbrica dada) | ≤ 0.1 de fracción en promedio |
| Rúbrica generada: mismos criterios y pesos | igual en las 3, o diferencias menores explicadas |
| Planilla verificada (`verificar_planilla.py` sin errores) | 100 % de las corridas |

## Cómo se corre
```
python benchmark\calificacion\consistencia_calificacion.py --maximo 5 ^
  r1\Taller\resultados\calificacion\notas_v01.xlsx r2\...\notas_v01.xlsx r3\...\notas_v01.xlsx ^
  --salida consistencia_rubrica_dada.md
```
La planilla debe estar recalculada (la skill lo hace al verificar). Los estudiantes con más diferencia se revisan en los reportes de cada corrida para ver qué criterio cambió y por qué.
