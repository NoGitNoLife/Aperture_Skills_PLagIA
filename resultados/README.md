# Resultados del benchmark (13 de diciembre de 2026)

| Carpeta | Qué contiene |
|---|---|
| `informe/` | Informe final de resultados: Markdown (para leer en GitHub) y PDF. |
| `analisis/comparacion_A_vs_B.md` | Resumen y comparación de los dos equipos. |
| `analisis/equipo_A/`, `analisis/equipo_B/` | Reporte completo de `evaluar.py` para cada equipo (`reporte_benchmark_v01.md`): metas, métricas de IA y plagio, consistencia y estado de cada corrida. Y `veredictos_v01.csv`: lo que decidió la skill en cada corrida para cada estudiante (nivel de IA) o cada par (clasificación de plagio), solo con identificadores (`corrida;taller;id_a;id_b;resultado`). Con el gabarito que regenera `generar_talleres.py`, permite revisar caso por caso. |
| `calibracion/` | Calibración de umbrales de plagio con la versión final de la skill (`umbrales_v04.md`). El resumen de la primera calibración está en `benchmark/PLAN_BENCHMARK.md`, sección 8. |

Equipo A: 15 corridas (5 talleres × 3). Equipo B: 12 corridas; su T01 quedó con otra versión del taller (47 entregas en vez de 100) y se excluyó.

El repositorio publica los reportes, el análisis y los veredictos, no las salidas completas de cada corrida (CSV de casos con la justificación de cada uno, registro de la corrida, lista de errores graves y métricas en Excel, que repite las tablas del reporte). Los reportes mencionan algunos de esos archivos porque `evaluar.py` los genera junto con el reporte.

**Las corridas completas se pueden entregar si se solicitan** a los autores, por ejemplo para auditar el estudio o recalcular los reportes exactos. Para obtener resultados propios, se reproduce el benchmark con la guía del [README principal](../README.md#cómo-reproducir-el-benchmark).