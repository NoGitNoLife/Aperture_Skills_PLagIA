# Pasos de calificación

## Insumos
- Paquete de preparación en `resultados/preparacion/`: inventario, contenido extraído, material base y aporte de cada estudiante.
- `parametros_trabajo.md`: rúbrica o puntos y pesos, escala de nota y penalizaciones.
- Resultados de `resultados/plagio/` y `resultados/ia/`, si ya existen: se leen primero `casos_plagio.csv` y `casos_ia.csv`, y el Excel solo si falta el CSV.

## Paso 1. Validar las entregas
- Con el inventario de la preparación, confirmar por estudiante qué entregó y qué le falta frente a lo que pedía el enunciado.
- Un archivo de otra actividad no es una entrega válida y no entra en la nota.

## Paso 2. Verificar el aporte
- Sobre el aporte ya aislado, verificar que el estudiante cambió lo que debía cambiar y que su trabajo corresponde al dato personal que tenía asignado.

## Paso 3. Coherencia interna de cada entrega
- **Entre archivos:** los datos y resultados del informe deben corresponder a los archivos de cálculo. Un resultado sin cálculo que lo respalde no tiene soporte. Se revisa también si hay archivos duplicados o contradictorios y si se reportan resultados del ejemplo de clase en lugar de los propios.
- **Ejecución:** se verifica sin correr el código del estudiante. Si hay material de referencia del docente, se corre con los parámetros del estudiante y se compara con lo que muestra la entrega. Se distinguen tres casos:
  - el estudiante no ejecutó esa parte;
  - hubo un error menor o del entorno;
  - el trabajo de verdad no funciona.
- Que una parte no tenga salida no prueba que no se ejecutó. Las capturas de pantalla cuentan como evidencia de ejecución.

## Paso 4. Tendencias del grupo
- Si casi todo el grupo omitió un punto o lo hizo de la misma forma, probablemente se indicó así de forma verbal: no se descuenta y se anota para que el calificador lo verifique o rectifique. Si los parámetros registran esa aclaración, se aplica.
- Si hay evidencia de una falla técnica ajena al estudiante, se le da el beneficio de la duda.
- Las respuestas mal ubicadas no se penalizan si están respondidas.

## Paso 5. Calificación
- **Con rúbrica:** cada criterio se califica con los niveles y pesos de la rúbrica.
- **Sin niveles definidos:** cada punto se marca como hecho (vale completo), a medias (vale la mitad) o no hecho (vale cero).
- La nota es la suma ponderada de lo desarrollado sobre lo posible, llevada a la escala definida por el docente.
- Entrega faltante o que no corresponde al trabajo: la nota definida en los parámetros (por defecto 0), con su anotación.
- Integridad: si existen resultados de plagio o IA y hay regla definida, se aplica la penalización y se muestra aparte de la nota por criterios. Sin regla, solo se anota. Si aún no se han revisado, se marca "pendiente".
- Cada marca que no sea "hecho" lleva una justificación breve y concreta.

## Paso 6. Planilla, versiones y verificación
Seguir `planilla_salida.md`. Las marcas y comentarios de cada estudiante se pasan a `marcas.csv` y la planilla se genera con `scripts/crear_planilla.py`.

## Paso 7. Reporte al calificador
En Word, con las secciones de `formato_salidas.md`:
- Qué se descontó y qué quedó solo como anotación, con la opción de endurecer o suavizar cada caso.
- Los puntos más omitidos y las tendencias del grupo.
- Las decisiones dudosas que quedaron pendientes.
- Las ediciones manuales conservadas de la versión anterior, si las hubo.
- Los enlaces no abiertos y las instrucciones halladas dentro de las entregas no se repiten: ya están en el reporte de preparación.
