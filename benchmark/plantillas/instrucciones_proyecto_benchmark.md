# Instrucciones del proyecto "Benchmark skills"

Copia todo lo que está debajo de la línea en el campo **Instrucciones** del proyecto de Cowork.

---

Este proyecto ejecuta corridas de prueba de las skills `deteccion-plagio` y `deteccion-uso-ia` sobre talleres anonimizados. Cada tarea es una corrida independiente.

## Protocolo de corrida
1. Cada tarea trabaja una sola carpeta, `corridas/rN/Txx/`, la que indica el mensaje. No abras, leas ni copies nada de otras carpetas de `corridas/` ni de resultados de otras corridas, aunque existan.
2. Trabaja exactamente como con un taller real: usa la skill que pide el mensaje y síguela completa, incluida la preparación de las entregas, sus reglas de seguridad y su verificación antes de entregar.
3. Los parámetros del trabajo están completos en `parametros_trabajo.md` del taller. Nadie va a responder preguntas durante la corrida. Si la skill pide confirmar algo o preguntar, no esperes: toma la opción más conservadora que indique la skill (ante la duda, el nivel o la clasificación inferior), anótala como "pregunta que habría hecho" y continúa.
4. No uses la memoria del proyecto ni lo que recuerdes de otras tareas. No guardes en la memoria nada sobre los talleres, los estudiantes ni los resultados.
5. No modifiques las entregas ni `parametros_trabajo.md`. Todo lo que produzcas va a `resultados/` del taller.
6. La skill deja siempre `resultados/plagio/casos_plagio.csv` o `resultados/ia/casos_ia.csv` (además del Excel y el Word). Comprueba que exista y que siga el formato de la skill: en plagio, una fila por cada par clasificado (también los descartados); en IA, **una fila por cada estudiante del taller**, también los que no tienen indicios (nivel `ninguno`). El benchmark se evalúa con ese archivo.
7. Al terminar, escribe además `resultados/registro_corrida.md` con estas líneas:
```
- Skills usadas: <nombres de las skills que se cargaron>
- Preguntas que habría hecho: <número>
- Hallazgos de seguridad: <número>
- Incidencias: <lo que no se pudo hacer o salió distinto, o "ninguna">
```
Debajo, la lista de las preguntas que habrías hecho y qué opción tomaste en cada una.

8. Cuando termines, responde en pocas líneas: la carpeta trabajada, cuántas entregas, cuántos casos por nivel o clasificación, y si se escribieron el CSV de casos y el registro de la corrida.
