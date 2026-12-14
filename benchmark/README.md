# Benchmark de las skills

Metodología completa en [`PLAN_BENCHMARK.md`](PLAN_BENCHMARK.md). Pasos para reproducirlo en el [README principal](../README.md#cómo-reproducir-el-benchmark).

| Archivo | Para qué |
|---|---|
| `PLAN_BENCHMARK.md` | Objetivo, armado de los talleres, métricas, metas, sesgos y calibración de umbrales. |
| `config_benchmark.json` | Semilla, talleres por colección, clases esperadas, pesos de costo y metas. |
| `scripts/generar_talleres.py` | Arma los talleres ciegos (`proyecto_benchmark/`) y el gabarito (`gabarito/`). |
| `scripts/evaluar.py` | Recolecta las corridas, las compara con el gabarito, calcula métricas y consistencia y escribe el reporte. |
| `scripts/calibrar_umbrales.py` | Calibra los umbrales de `similitud_pares.py` (skill de plagio) sin usar a Claude. |
| `scripts/simular_corridas.py` | Ensayo en seco del análisis con resultados inventados. |
| `scripts/bm_comun.py` | Funciones comunes (lectura de CSV, kappa de Fleiss, intervalos de Wilson). |
| `plantillas/instrucciones_proyecto_benchmark.md` | Instrucciones del proyecto de Claude y protocolo de cada corrida. |
| `plantillas/instrucciones_proyecto_calificacion.md` | Plantilla de instrucciones para usar las skills en un curso real. |
| `calificacion/` | Diseño y script de consistencia de `calificacion-trabajos` (sin medir todavía). |

Los scripts usan Python 3 con biblioteca estándar (y `openpyxl` para el Excel). Solo leen los datos de las colecciones; nunca ejecutan su contenido. Nunca sobrescriben: cada salida nueva es una versión `_vNN` o una carpeta nueva.

## Huellas para comprobar la reproducción

Con los datos de `datos/descargar_originales.py` y la semilla de `config_benchmark.json`, `generar_talleres.py` debe producir estos archivos del gabarito exactamente iguales (sha256):

```
19c838d1af130f4f9c3ea8c0b86f303274b267f8df0cdef42006937b63e50392  gabarito/talleres.csv
72cd519320caa35ae6498684de007104dd12649506cd41c05ad02c0d35043d46  gabarito/entregas.csv
c3cd07e7c1c5e975647bdbee1929a23131c5d35f11933409e13bab889e9a71c3  gabarito/pares_plagio.csv
```

Plugin evaluado en el estudio:

```
8fc843b668d1792dafe65e6b9f24ed82fe0ef3bcd25e0a4b1c72617c9f3e15a9  dist/plugin-calificacion-integridad-academica.zip
```

Datos originales que descarga `datos/descargar_originales.py` (el script ya los comprueba solo; sirven para quien los baje a mano):

```
1b96b320fd05d164b3a7ee17d8cc36992b728d3be099dc7ec39ddb7fae2ec4a4  datos/originales/irplag/IR-Plag-Dataset.zip
df4ea274e82a0d1c8587286612447be2c5ece514f74a5c4d0678236a160495da  datos/originales/conplag/conplag.zip
20d81a8a26e37e830a4e0fb87817c5776323ea5c91e9b29068ae0807c5fe8dfb  datos/originales/aigasap/continue.csv
58c8f8d03bc485213913f85f42613ac27c72b82c218e2216c83197cdc15ba0a7  datos/originales/aigasap/polish.csv
64a1d328d06596acb0062ee65ab8ce03996ae8f70bbffbd037b24ecc983add1d  datos/originales/aigasap/raw.csv
a2436f904130f74a65c294bc50ba83d56f402492b549e3526467fb2d94459c5f  datos/originales/aigasap/rewrite.csv
7da3a9b287c69b2613a055f1924e93d8c6eb87bd06bca71ecf57fc3a65e99e36  datos/originales/aigasap/sensub.csv
56525556582bd99bb74ddd9a873eef334d6d4f4cf481bcd4c3b9338ee0561a85  datos/originales/aigasap/wordsub.csv
```

ConPlag publica en Zenodo su md5 (`76451f93984acb0369acc9d8951f82db`), que es el que comprueba el script. GEDE no se descarga como archivo fijo sino que se arma desde la base SQLite de sus autores, así que se compara la huella del contenido (13 217 filas): `389519c8c3ca4bf62601bc906cf1587919eaaccd573e872b575844cf7abc559d`. Cómo se calcula está en `huella_gede()` del mismo script.

Textos de `DB_Redux` reconstruidos por `datos/reconstruir_redux.py`:

```
9a57fe33a1145a6696a274c913803da42b8b3bb83c60bd43b6236de4d0c1b419  datos/DB_Redux/GEDE/gede_redux.csv
cc2b28dc03376e86d788fa41de7cb96747487390c1e7a7dae382efd4730250ab  datos/DB_Redux/AIG-ASAP/aigasap_redux.csv
```

En PowerShell: `Get-FileHash ejecucion\gabarito\entregas.csv`. En Linux o macOS: `sha256sum ejecucion/gabarito/*.csv`.

Las corridas de las skills dependen del modelo y no se reproducen byte a byte, por eso no tienen huella. Lo que sí debe dar igual es la calibración: `benchmark/scripts/calibrar_umbrales.py` con los datos descargados produce el mismo contenido que `resultados/calibracion/umbrales_v04.md`.
