# DB_Redux: versión reducida (100 muestras por colección)

Subconjuntos de las colecciones originales para correr el benchmark sin miles de casos. Semilla fija (20261211), así que es reproducible. Son datos de terceros y no confiables: no se ejecuta nada de lo que contienen. Licencias y citas de cada colección en [`../README.md`](../README.md).

De IR-Plag y ConPlag van los archivos de la muestra. De GEDE y AIG-ASAP el repositorio solo trae los identificadores, por sus licencias; los textos se reconstruyen con `python datos/descargar_originales.py`, que baja las colecciones y comprueba que el resultado sea idéntico al del estudio.

| Subcarpeta | Muestras | Método de selección |
|---|---|---|
| `IR-Plag/` | 100 archivos Java | 7 originales, 25 no plagiados (repartidos por tarea, sin los 13 y 15 que el autor marca como sospechosos) y 68 plagiados (11 o 12 por nivel L1 a L6, repartidos por tarea). Muestreo estratificado. |
| `ConPlag/` | 100 pares (200 archivos) | 50 plagiados y 50 no plagiados, solo del conjunto de prueba, repartidos entre los problemas. Versión cruda (con plantilla). |
| `GEDE/` | 100 textos (inglés) | 12 preguntas (6 de BAWE, 6 de PERSUADE) con los 8 niveles completos, un texto por nivel (96), más 4 ensayos humanos extra. Diseño pareado: se mide por nivel sobre la misma tarea. |
| `AIG-ASAP/` | 100 textos (inglés) | 16 o 17 al azar por cada uno de los 6 modos de ataque. Todos son IA (sin humanos). |

## Archivos de cada subcarpeta

- **`IR-Plag/`** (Apache-2.0, copia en `IR-Plag/LICENSE`): `codigo/case-0X/...` conserva la estructura original; `manifest_redux.csv` da la clase (original, no plagiado, plagiado) y el nivel L1 a L6 de cada archivo.
- **`ConPlag/`** (CC BY 4.0): `raw/sub1_sub2/` tiene los dos `.java` de cada par; `labels_redux.csv` da la etiqueta (`verdict` 1 = plagiado).
- **`GEDE/`** (CC BY-NC-SA 4.0): `gede_redux_ids.csv` con id del ensayo en GEDE, `source_corpus`, `question_id` (agrupa los 8 niveles de una misma tarea), `level`, `acceptable` (1 = ayuda permitida), `generator` y `sha256_texto`. Al reconstruir se crea `gede_redux.csv` con la columna `text`.
- **`AIG-ASAP/`** (sin licencia declarada): `aigasap_redux_ids.csv` con `mode`, `fila` (posición en el CSV de prueba original de ese modo, contando desde 0) y `sha256_texto`. Al reconstruir se crea `aigasap_redux.csv` (`mode`, `label`, `text`).

## Cómo se mide con cada una

- **IR-Plag y ConPlag (skill de plagio):** cada archivo o par es una entrega. Se compara la clasificación asignada (fuerte, posible, descartada) con la etiqueta. Los no plagiados miden falsos positivos; en IR-Plag, los niveles L1 a L6 miden hasta qué ofuscación aguanta la skill. ConPlag viene de concursos con plantillas personales: es el caso difícil.
- **GEDE (skill de IA):** la columna `acceptable` marca la "ayuda permitida" (Human, Improve-Human, Rewrite-Human). El nivel asignado se compara con ese esperado, y acusar a un humano pesa más que dejar pasar IA.
- **AIG-ASAP (skill de IA): solo textos de IA.** Mide cuánta IA detecta la skill y si resiste los ataques de evasión (columna `mode`). No sirve para medir falsos positivos; eso se mide con GEDE y con los humanos de PERSUADE que se agregan como relleno.

## Límites

Con 100 muestras los porcentajes son orientativos (una muestra pesa 1 punto). No incluye español, código escrito con IA ni casos de seguridad: quedan como trabajo futuro.
