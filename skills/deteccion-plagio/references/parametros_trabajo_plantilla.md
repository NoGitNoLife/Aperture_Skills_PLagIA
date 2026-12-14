# Parámetros del trabajo (plantilla)

Este archivo es idéntico en las cuatro skills del producto.

Se llena una vez por trabajo y se guarda como `parametros_trabajo.md` en la carpeta del trabajo. Las cuatro skills lo leen. Si un dato que la skill necesita falta o es ambiguo, se pregunta al calificador y la respuesta se agrega al archivo. Nunca se reutilizan valores de otro trabajo. Un campo marcado "no aplica" se respeta como tal.

## Generales (todas las skills)
- Curso, materia y nivel educativo:
- Idioma de trabajo (vacío = se detecta del curso; sin señal clara, español):
- Ubicación de las entregas y cómo están agrupadas (por estudiante, grupo o sección):
- Modalidad: individual o en grupo. Si es en grupo, integrantes de cada entrega:
- Enunciado del trabajo:
- Material original entregado a los estudiantes (plantillas, código base, datos de ejemplo):
- Datos asignados a cada estudiante (si los hay):
- Aclaraciones dadas al curso por fuera del enunciado (si las hay):

## Calificación (`calificacion-trabajos`)
- Modo de rúbrica: "dada" (adjuntar la rúbrica) o "generar".
- Puntos y pesos (si no hay rúbrica dada; si se deja vacío, se proponen con la rúbrica generada):
- Escala de nota: mínimo, máximo, nota de aprobación, decimales y redondeo:
- Nota para entrega faltante o que no corresponde al trabajo (por defecto 0, con anotación):
- Otras penalizaciones del docente (entrega tardía, formato, etc.) o "no aplica":
- Material de referencia del docente para verificar resultados (si lo hay):

## Plagio (`deteccion-plagio`)
- Entregas de estudiantes de otras cohortes para comparar (por ejemplo, semestres anteriores) o "no aplica". Solo se compara entre estudiantes; no se busca en internet:
- Registros de la plataforma del curso (accesos, equipos, horarios) o "no aplica":
- Modo de revisión: "normal" (por defecto; revisa los pares en banda muy alta y el vecino más cercano de cada estudiante cuando se parece de verdad) o "reforzado" (además revisa todos los pares en banda media y los 3 vecinos más cercanos de cada estudiante; usa más tokens). Los controles esenciales van siempre en los dos modos:
- Efecto en la nota: regla definida (escribirla por clasificación: fuerte, posible) o "solo reportar":

## Uso de IA (`deteccion-uso-ia`)
- Límite permitido (por defecto: se permiten ayudas puntuales, como una duda o un comando, y pulir o corregir con IA la redacción de un texto propio; no se permite que la IA resuelva el trabajo ni escriba su contenido. Si el curso no permite pulir con IA, escribirlo aquí de forma explícita):
- ¿El curso exige declarar el uso de IA? (sí / no):
- Efecto en la nota por nivel (muy alto, alto, medio; el nivel bajo nunca descuenta) o "solo reportar":
