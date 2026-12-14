# Planilla de notas: estructura, versiones y verificación

Todo se guarda en `resultados/calificacion/`. La planilla se crea con `scripts/crear_planilla.py` para que su estructura y sus fórmulas sean siempre las mismas.

## Entradas del script
- `criterios.csv`: criterio;descripcion;peso;niveles (la rúbrica).
- `marcas.csv`: id;nombre; una columna por criterio con la fracción lograda (1 completo, 0.5 parcial, 0 ausente, o el valor del nivel de la rúbrica); penalizacion (en puntos de la escala, vacía si no hay); comentario.
- La escala (mínimo, máximo, aprobación, decimales y redondeo) de `parametros_trabajo.md`.
- `integridad.csv` y `pendientes.csv`, si los hay. `integridad.csv` se arma con `resultados/plagio/casos_plagio.csv` y `resultados/ia/casos_ia.csv` (la última versión de cada uno; si falta un CSV, con su Excel): una fila por estudiante con su clasificación de plagio, su nivel de IA, si el uso fue permitido, la evidencia resumida y el efecto.
- `--idioma en` si el curso es en inglés; por defecto los encabezados van en español.

## Estructura del libro
- **Notas:** una fila por estudiante (la fila 2 muestra los pesos); una columna por criterio con su marca; la nota por criterios con fórmula y sin curva; la penalización por integridad (si aplica); la nota final con fórmula, acotada a la escala y redondeada; el estado (aprobado o no); un comentario breve que dice solo lo que falta o se descontó y por qué.
- **Criterios:** la rúbrica, con pesos editables. Cambiar un peso recalcula todas las notas.
- **Escala:** mínimo, máximo, aprobación, decimales y redondeo.
- **Integridad:** por estudiante, la clasificación de plagio y el nivel de IA, con su evidencia resumida y su efecto (aplicado, solo anotado o pendiente).
- **Pendientes:** decisiones dudosas para el calificador, con la opción sugerida.

## Versiones
- Cada generación se guarda como `notas_vNN.xlsx` (v01, v02...). El script guarda además un respaldo intacto en `versiones/notas_vNN_generada.xlsx` y se niega a sobrescribir un archivo existente.
- Antes de regenerar, se ejecuta `scripts/comparar_versiones.py` entre el respaldo y la última `notas_vNN.xlsx` (la que pudo editar el calificador). Cada diferencia es una edición manual: se conserva en la versión nueva y se lista en el reporte. Si choca con un resultado nuevo, se pregunta.

## Verificación antes de entregar
1. Recalcular la planilla con la herramienta de hojas de cálculo del entorno (por ejemplo, LibreOffice).
2. Ejecutar `scripts/verificar_planilla.py notas_vNN.xlsx --inventario ../preparacion/inventario.csv` (y `--otra` si hay otro archivo de salida con notas). Revisa errores de fórmula, recalcula cada nota de forma independiente, compara con el inventario y exige comentario donde hay descuentos.
3. Si algo falla, corregir, generar la versión siguiente y repetir. Solo se entrega cuando la verificación se supera.
