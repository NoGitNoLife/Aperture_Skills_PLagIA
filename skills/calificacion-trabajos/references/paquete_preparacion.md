# Paquete de preparación: archivos y formato

Este archivo es idéntico en las cuatro skills del producto. Lo produce la preparación y lo leen las demás skills.

Todo se guarda en `resultados/preparacion/` dentro de la carpeta del trabajo. Cada estudiante (o grupo) se identifica con el mismo `id` en todos los archivos: el nombre de su carpeta de entrega, salvo que los parámetros indiquen otro.

| Archivo | Contenido | Lo produce |
|---|---|---|
| `inventario_archivos.csv` | Una fila por archivo: id, grupo, archivo, tipo, bytes, sha256 y alertas. | `scripts/inventario.py` |
| `inventario.csv` | Una fila por estudiante o grupo: id, integrantes (si es grupal), archivos entregados, partes faltantes, enlaces no abiertos, archivos que no corresponden al trabajo, observaciones. | revisión |
| `grupos.csv` | id;grupo, solo en trabajos grupales o con secciones. | revisión |
| `contenido/<id>/` | Contenido extraído como texto, un archivo por archivo de la entrega: texto, código por unidades con salidas y errores, hojas con valores y fórmulas, tablas y notas de lo visto en capturas e imágenes. | revisión |
| `metadatos.csv` | Una fila por archivo: id, archivo, autor, programa, fechas, identificadores únicos, huellas de ejecución y otros campos. | revisión |
| `linea_base.md` | Valores que comparte la mayoría del grupo y por qué no son indicio. | revisión |
| `material_base_lineas.csv`, `aporte_lineas/` | Líneas de base (origen `original` o `frecuencia`) y de subgrupo (origen `subgrupo`, se quedan en el aporte y se revisan), y líneas propias de cada uno (nueva, variante o subgrupo). | `scripts/material_base.py` |
| `material_base.md` | Versiones del material base, si es el original o una reconstrucción, y qué se consideró común. | revisión |
| `aporte/<id>/codigo.txt` | Solo el código propio (nuevo, modificado y de subgrupo), sin material base. | revisión |
| `aporte/<id>/texto.txt` | Solo la redacción propia, sin enunciado ni encabezados comunes. | revisión |
| `aporte/<id>/resumen.md` | Lo nuevo (completo), lo modificado (como diferencia), elementos propios clave y dato asignado. | revisión |
| `elementos_clave.csv` | id;elemento;valor: datos, parámetros, decisiones y resultados propios clave de cada uno. | revisión |
| `hallazgos_seguridad.csv` | Salida de `scripts/contenido_oculto.py`. | `scripts/contenido_oculto.py` |
| `hallazgos_seguridad.md` | Hallazgos confirmados: archivo, ubicación, qué se encontró y si se detuvo su lectura. | revisión |
| `reporte_preparacion.docx` | Reporte del paso 6 al calificador. | revisión |

Si un archivo no aplica (por ejemplo, no hay código), se deja vacío o se omite y se dice en el reporte. Los CSV siguen las convenciones de `formato_salidas.md`.
