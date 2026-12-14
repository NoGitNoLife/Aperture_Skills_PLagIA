# Datos del benchmark

El benchmark usa cuatro colecciones públicas de investigación. Aquí van:

- `DB_Redux/`: la versión reducida que se usó (100 muestras por colección, semilla 20261211). Ver [`DB_Redux/README.md`](DB_Redux/README.md). Por sus licencias, de GEDE y AIG-ASAP solo se publican los identificadores de la muestra, no los textos.
- `descargar_originales.py`: descarga las cuatro colecciones completas desde sus fuentes oficiales a `originales/`, verifica cada archivo con su huella y reconstruye los textos de `DB_Redux/GEDE` y `DB_Redux/AIG-ASAP` (con `reconstruir_redux.py`), idénticos a los del estudio. Los talleres T01 (IR-Plag) y el relleno humano de T03 a T05 (GEDE) se arman desde los originales; la calibración de umbrales también los usa.

```powershell
py datos\descargar_originales.py    # ~51 MB desde GitHub y Zenodo
```

`originales/` y los dos CSV reconstruidos no se suben al repositorio (están en `.gitignore`).

**Son datos de terceros y no confiables:** nunca ejecutes código ni scripts que vengan dentro (ConPlag trae scripts propios). Los scripts del benchmark solo leen su contenido como texto.

## Colecciones, licencias y cómo citarlas

Cada colección conserva su propia licencia. Si usas estos datos, cita las fuentes originales.

### IR-Plag (plagio de código, Java)
- 467 archivos Java de 7 tareas de programación introductoria: original, no plagiados y plagiados en 6 niveles de ofuscación (Faidhi y Robinson).
- Fuente: https://github.com/oscarkarnalim/sourcecodeplagiarismdataset
- Licencia: Apache-2.0 (copia en `DB_Redux/IR-Plag/LICENSE`).
- Cita: Karnalim, O., Budi, S., Toba, H. y Joy, M. (2019). Source code plagiarism detection in academia with information retrieval: Dataset and the observation. *Informatics in Education*, 18(2), 321-344. https://doi.org/10.15388/infedu.2019.15
- Nota del autor: los no plagiados 13 y 15 se parecen en varias tareas; el benchmark los excluye.

### ConPlag v3 (plagio de código, Java)
- 911 pares de envíos de concursos de programación (251 plagiados, 660 no), en versión cruda y sin plantilla, etiquetados por un experto.
- Fuente: Zenodo, https://doi.org/10.5281/zenodo.7332790
- Licencia: CC BY 4.0.
- Cita: Slobodkin, E. y Sadovnikov, A. (2022). *ConPlag: a Dataset of Programming Contest Plagiarism in Java* (v3) [Conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.7332790

### GEDE (uso de IA en ensayos, inglés)
- Ensayos escritos por estudiantes y versiones generadas o modificadas por LLM en 8 niveles de contribución humana (Human, Improve-Human, Rewrite-Human, Summary, Task, Task+Summary, Rewrite-LLM, Humanize).
- Fuente: https://github.com/lukasgehring/Assessing-LLM-Text-Detection-in-Educational-Contexts (`database/database.db.zip`). `descargar_originales.py` lo convierte a `gede_normalized.csv` (una fila por ensayo, con la columna `acceptable` = 1 para Human, Improve-Human y Rewrite-Human).
- Licencia: CC BY-NC-SA 4.0 (uso no comercial; las obras derivadas, como `DB_Redux/GEDE/`, se comparten con la misma licencia).
- Cita: Gehring, L. y Paaßen, B. (2025). Assessing LLM Text Detection in Educational Contexts: Does Human Contribution Affect Detection? arXiv:2508.08096. https://arxiv.org/abs/2508.08096
- Los ensayos humanos de GEDE vienen de tres corpus con sus propios términos:
  - **BAWE** (British Academic Written English): desarrollado en las universidades de Warwick, Reading y Oxford Brookes bajo la dirección de Hilary Nesi, Sheena Gardner, Paul Thompson y Paul Wickens, con financiación del ESRC (RES-000-23-0800). Se distribuye por el Oxford Text Archive (recurso 2539) para investigación no comercial, y sus condiciones limitan la reproducción de textos completos. Ver https://warwick.ac.uk/fac/soc/al/research/collections/bawe
  - **PERSUADE 2.0**: Crossley, S. A., Baffour, P., Tian, Y., Franklin, A., Benner, M. y Boser, U. (2024). A large-scale corpus for assessing written argumentation: PERSUADE 2.0. *Assessing Writing*. https://doi.org/10.1016/j.asw.2023.100667. Licencia CC BY 4.0 (https://zenodo.org/records/8221504).
  - **Argument Annotated Essays (AAE)**: Stab, C. y Gurevych, I. (2017). https://tudatalib.ulb.tu-darmstadt.de/handle/tudatalib/2422. Sus 402 ensayos humanos no se incluyeron en el estudio (requieren una descarga aparte).

### AIG-ASAP (uso de IA en ensayos, inglés)
- Ensayos generados con ChatGPT y luego alterados para evadir detectores: `raw`, `polish`, `continue`, `rewrite`, `wordsub` y `sensub`. **No trae ensayos humanos**; en el benchmark los humanos de control salen de PERSUADE.
- Fuente: https://github.com/xinlinpeng/AIG-ASAP. Los datos están en el pull request #3 (sin fusionar), commit `ac31fe9`.
- Licencia: el repositorio no declara licencia.
- Cita: Peng, X., Zhou, Y., He, B., Sun, L. y Sun, Y. (2023). Hidding the Ghostwriters: An Adversarial Evaluation of AI-Generated Student Essay Detection. En *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP)*.

## Qué hay en `DB_Redux/` y de dónde sale

| Subcarpeta | Muestras | Colección y licencia |
|---|---|---|
| `IR-Plag/` | 100 archivos Java | IR-Plag, Apache-2.0 |
| `ConPlag/` | 100 pares (400 archivos) | ConPlag v3, CC BY 4.0 |
| `GEDE/` | 100 identificadores (sin texto) | GEDE, CC BY-NC-SA 4.0. La muestra incluye 9 ensayos humanos de BAWE y 7 de PERSUADE, y sus versiones modificadas por LLM. |
| `AIG-ASAP/` | 100 identificadores (sin texto) | AIG-ASAP, sin licencia declarada |

Los nombres de estudiantes de los talleres del benchmark se reemplazaron por códigos (E001, E002...). Las colecciones originales ya vienen anonimizadas.
