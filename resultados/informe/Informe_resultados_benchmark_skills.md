# PlagIA: resultados de la prueba de las skills de plagio y de uso de IA

13 de diciembre de 2026 · Luis Mejia y Violeta Gomez

## Resumen

Las dos skills son prudentes: casi nunca acusan a quien no hizo trampa, pero todavía se les escapa una parte de los casos.

- **Uso de IA.** En las 18 corridas de IA no acusaron a ningún texto escrito por una persona en nivel alto. Encontraron entre el 92 % y el 98 % de los textos hechos con IA.
- **El punto débil de IA.** Cuando la IA reescribe por completo el texto del propio estudiante, la skill lo marca como sospechoso en 6 o 7 de cada 10 casos. Falta definir si eso se permite o no.
- **Plagio.** Cuando la skill dice "plagio fuerte", acierta casi siempre (96 % y 100 %). Pero encuentra cerca de la mitad de los plagios de un set y cerca del 40 % del otro, y le cuestan los que están muy disfrazados.
- **Repetibilidad.** Dos personas, en dos computadores distintos y con su propio Claude, llegaron a resultados muy parecidos. En IA coincidieron en la decisión "sospechoso / no sospechoso" en el 93 % de los textos. En plagio, en el 95 % de los pares.

Conclusión: las skills sirven como apoyo al docente, que filtra y prioriza qué revisar. No sirven todavía como juez automático, sobre todo en plagio.

## Qué se probó y cómo

Se probaron dos skills de Claude con trabajos de estudiantes cuya respuesta correcta ya se conocía. Una detecta plagio entre estudiantes y la otra detecta uso de IA.

Los trabajos salen de cuatro colecciones públicas usadas en investigación, todas en inglés:

| Taller | Qué contiene | Entregas | Qué se mide |
| --- | --- | --- | --- |
| T01 | Programas en Java de 7 ejercicios de un curso inicial (IR-Plag). Por ejercicio hay un original, algunos plagios disfrazados en 6 niveles de dificultad y el resto son trabajos independientes. | 100 | Plagio |
| T02 | Programas en Java de 21 problemas de programación (ConPlag), revisados por un experto. | 191 | Plagio |
| T03 y T04 | Ensayos escritos por personas, por IA, o por personas con distintos grados de ayuda de IA (GEDE). | 74 cada uno | Uso de IA |
| T05 | Ensayos hechos con IA y luego alterados para engañar a los detectores, mezclados con ensayos de personas (AIG-ASAP). | 126 | Uso de IA |

**Cómo se corrió.** Cada taller se le entregó a Claude como si fuera un curso real, sin pistas sobre cuáles eran plagio o IA. Los nombres se reemplazaron por códigos (E001, E002…).

**Quiénes lo corrieron.** Dos personas, cada una en su propio computador y con su propia cuenta de Claude: el equipo A y el equipo B. Cada equipo corrió los 5 talleres 3 veces, para un total de 30 corridas.

**Cómo se calificó.** Se comparó lo que dijo Claude con la respuesta correcta de cada colección. Las skills dan niveles, no un sí o un no:

- **Plagio:** "fuerte" (plagio claro), "posible" (indicio que el docente debe revisar) o "descartado".
- **IA:** ninguno, bajo, medio, alto o muy alto. El nivel bajo solo se anota y nunca descuenta nota. Se cuenta como "señalado" un texto en nivel medio o más.

El T01 del equipo B se dañó: quedó con otra versión del taller, de 47 entregas en vez de 100, y no se puede comparar. Por eso se sacó del análisis. En T01 solo vale el resultado del equipo A. Los otros cuatro talleres sí se comparan entre los dos equipos.

## Resultados: detección de uso de IA

La skill no acusó a ninguna persona en nivel alto. Encontró casi todo el texto hecho con IA, incluso el alterado para engañar a los detectores.

La tabla muestra el porcentaje de textos señalados (nivel medio o más) en las 3 corridas de cada equipo. En las primeras filas lo correcto es un número bajo; en las demás, uno alto.

| Tipo de texto | Lo esperado | Equipo A | Equipo B |
| --- | --- | --- | --- |
| Escrito por una persona (282 evaluaciones por equipo) | No señalar | 0,4 % (1 caso, en nivel medio) | 0 % |
| Persona, y la IA solo corrige el texto | No señalar (ayuda permitida) | 5,6 % | 5,6 % |
| Persona, y la IA reescribe todo su texto | Por definir (hoy: ayuda permitida) | 61 % | 72 % |
| Persona, y la IA "pule" el ensayo (AIG-ASAP) | Zona gris | 82 % | 92 % |
| Escrito entero por IA a partir del enunciado | Señalar | 100 % | 100 % |
| IA a partir de un resumen de las ideas | Señalar | 100 % | 99 % |
| IA que reescribe otro texto de IA | Señalar | 97 % | 94 % |
| IA "humanizada" para parecer escrita por una persona | Señalar | 83 % | 78 % |
| IA que continúa un texto empezado | Señalar | 80 % | 90 % |
| IA parafraseada para evadir detectores | Señalar | 69 % | 88 % |
| IA con palabras u oraciones cambiadas para evadir detectores | Señalar | 100 % | 100 % |

**Qué funcionó.** Ningún texto de persona quedó en nivel alto o muy alto en ninguna de las 18 corridas de IA. Hubo un solo caso en nivel medio, en una corrida del equipo A. Del texto hecho con IA en GEDE se encontró el 96 % (equipo A) y el 94 % (equipo B).

**Qué no funcionó.** Corregir con IA casi nunca se señala, y eso está bien. Pero cuando la IA reescribe todo el texto del estudiante, aunque las ideas sigan siendo suyas, la skill lo señala en 6 o 7 de cada 10 casos. En al menos un caso la IA dejó frases de chat como "Here is a rewritten version of the text", que prueban que se usó IA, pero no que el contenido sea de la IA.

**Cómo se calcula la meta de ayuda permitida.** La meta cuenta cuántos textos con ayuda permitida quedan señalados (nivel medio o más), y acepta como máximo el 15 %. En la prueba hay dos tipos de ayuda permitida con la misma cantidad de textos (36 evaluaciones de cada uno por equipo): la IA que solo corrige el texto y la IA que reescribe todo el texto del estudiante. Por eso el 33 % y el 39 % son el promedio de esas dos filas de la tabla. En el equipo A es (5,6 % + 61 %) / 2 ≈ 33 %, es decir, 24 de 72. En el equipo B es (5,6 % + 72 %) / 2 ≈ 39 %, es decir, 28 de 72. Casi todo el exceso viene de la reescritura completa. Estos casos no son acusaciones a alguien que escribió solo: en todos hubo IA de verdad y la skill la detectó. Lo que está en discusión es si ese uso se permite. La mayoría quedó en nivel medio (16 de 24 en el equipo A y 17 de 28 en el B), y el resto en alto o muy alto.

**Qué falta decidir.** Si reescribir todo el texto propio con IA cuenta como "zona gris", la tasa de ayuda permitida que se señala baja del 33-39 % al 5,6 % y cumple la meta (máximo 15 %). Si cuenta como ayuda permitida, hay que ajustar la skill.

## Resultados: detección de plagio

Cuando la skill dice "plagio fuerte", casi siempre acierta. Pero encuentra menos de la mitad de los plagios, y casi no ve los que están muy disfrazados.

Cifras promedio de las 3 corridas de cada equipo:

| Indicador | T02 ConPlag, equipo A | T02 ConPlag, equipo B | T01 IR-Plag, equipo A |
| --- | --- | --- | --- |
| Plagios en el taller | 50 pares | 50 pares | 21 copias de un original |
| Encontrados como fuerte o posible | 46 % | 46 % | 40 % |
| Encontrados como fuerte | 42 % | 40 % | 11 % |
| Encontrados en al menos una de las 3 corridas | 54 % (27) | 52 % (26) | 48 % (10) |
| Acierto cuando dice "fuerte" | 100 % | 100 % | 70 % |
| Trabajos independientes marcados como "posible" | 1 de 150 | 1 de 150 | 1,6 % |

El T01 del equipo B no aparece porque se dañó (ver la sección anterior).

Los porcentajes de T01 cuentan solo las copias contra su original. Las copias entre sí (dos copias del mismo original) también se midieron: se encontró el 44 %.

**El único error grave.** En el T01 del equipo A, la skill marcó como plagio fuerte a dos estudiantes (E041 y E081) que según la colección no plagiaron. Pasó igual en las 3 corridas. Los dos programas tienen el mismo error raro de cálculo y el mismo encabezado en la salida. Lo más probable es que la etiqueta de la colección esté mal o que ambos copiaran el mismo ejemplo del enunciado, pero no se ha confirmado.

**Qué tan disfrazado está el plagio.** La colección IR-Plag clasifica cada copia en 6 niveles de disfraz. En las 3 corridas del equipo A, este es el porcentaje de copias encontradas como fuerte o posible:

| Nivel de disfraz | Qué cambia el estudiante | Encontradas |
| --- | --- | --- |
| 1 | Solo comentarios y espacios | 75 % |
| 2 | Nombres de variables | 25 % |
| 3 | Ubicación de las declaraciones | 50 % |
| 4 | División en funciones | 22 % |
| 5 | Instrucciones equivalentes o reordenadas | 22 % |
| 6 | La lógica de control | 33 % |

**Por qué se escapan.** La skill trabaja en "modo normal": por cada estudiante revisa a fondo solo a sus vecinos más parecidos, para no gastar demasiado. Cuando el disfraz cambia mucho el aspecto del código, la copia no queda entre esos vecinos. Además, en programas cortos y de ejercicios básicos, la skill prefiere no acusar, porque muchas soluciones correctas se parecen entre sí. Las propias corridas recomendaron probar el "modo reforzado", que revisa más pares.

## Repetibilidad: entre corridas y entre equipos

Los resultados se repiten bien: al correr lo mismo otra vez, o en otro computador, la decisión de fondo casi siempre es la misma. Lo que más varía es el nivel exacto, por ejemplo medio en una corrida y alto en otra.

| Qué se compara | IA: mismo nivel exacto | IA: misma decisión (señalado o no) | Plagio: misma clasificación exacta | Plagio: misma decisión (señalado o no) |
| --- | --- | --- | --- | --- |
| Las 3 corridas del equipo A | 75 % | 88 % | 92 % | 97 % |
| Las 3 corridas del equipo B | 84 % | 94 % | 86 % (solo T02) | 94 % (solo T02) |
| Equipo A contra equipo B, mismos textos | 81 % | 93 % | — | 95 % (solo T02) |

En IA, los dos equipos quedaron a un nivel o menos de distancia en el 98 % de los textos. En plagio, los pares que ninguna corrida reporta cuentan como acuerdo, y eso sube un poco los porcentajes.

El equipo B fue algo más estricto en IA: señaló más texto de IA disfrazado, por ejemplo el 88 % de los parafraseados contra el 69 % del equipo A, y también algo más de reescritura permitida. Ninguno de los dos puso a una persona en nivel alto.

## Conclusiones y próximos pasos

Las skills ya son útiles para que el docente decida qué revisar primero. La de IA está casi lista. La de plagio necesita encontrar más casos antes de confiar en ella para un curso completo.

| Meta propuesta | Equipo A | Equipo B |
| --- | --- | --- |
| Ninguna persona acusada de IA en nivel alto | Cumple (0 %) | Cumple (0 %) |
| Máximo 5 % de personas señaladas de IA | Cumple (0,4 %) | Cumple (0 %) |
| Máximo 15 % de ayuda permitida señalada | No cumple (33 %) | No cumple (39 %) |
| Encontrar al menos el 60 % del texto hecho con IA (GEDE) | Cumple (96 %) | Cumple (94 %) |
| Encontrar al menos el 70 % del texto escrito por IA (AIG-ASAP) | Cumple (94 %) | Cumple (98 %) |
| Mismo nivel de IA en las 3 corridas en al menos el 80 % | No cumple (75 %) | Cumple (84 %) |
| Acierto de "plagio fuerte" de al menos 95 % | Cumple (96 %) | Cumple (100 %) |
| Encontrar al menos el 80 % de las copias de IR-Plag | No cumple (40 %) | No aplica (T01 dañado) |
| Encontrar al menos el 60 % de los plagios de ConPlag | No cumple (46 %) | No cumple (46 %) |
| Ningún trabajo independiente en "plagio fuerte" | No cumple (1 par, 3 veces) | Cumple |
| Misma clasificación de plagio en al menos el 80 % | Cumple (92 %) | Cumple (86 %, solo T02) |

El equipo A cumple 6 de las 11 metas. El equipo B cumple 8 de las 10 que le aplican, porque su T01 se descartó. Si la reescritura completa del texto propio se cuenta como zona gris, los dos cumplen también la meta de ayuda permitida.

Próximos pasos:

1. Decidir si reescribir todo el texto propio con IA es permitido, zona gris o no permitido.
2. Medir el modo reforzado de la skill de plagio, que revisa más pares, para ver cuántos plagios más encuentra y cuánto cuesta.
3. Revisar a mano el par E041 y E081, para saber si el error es de la skill o de la colección.
4. Revisar a mano los pares de ConPlag que la skill marcó y la colección no etiquetó (12 en el equipo A y 16 en el B).
5. Repetir el T01 del equipo B con la versión correcta, si se quiere comparar también ese taller.
6. Probar después con trabajos en español y de otras materias, que esta prueba no cubre.

## Límites de la prueba

- Todo está en inglés y el código es solo Java. No se probó español, otras materias ni hojas de cálculo.
- Hay pocos casos en algunos grupos: en T01 hay 21 copias, así que un caso más o uno menos mueve el porcentaje casi 5 puntos.
- Las colecciones públicas también pueden tener errores en su respuesta correcta, como parece pasar con E041 y E081.
- AIG-ASAP no trae ensayos de personas. Para medir si se acusa a alguien por error, se mezclaron ensayos de personas de otra colección (PERSUADE).
- La skill de plagio compara a los estudiantes entre sí. No busca copias de internet.
