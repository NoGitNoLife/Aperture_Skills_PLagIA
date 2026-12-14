"""Arma los talleres ciegos del benchmark a partir de DB_Redux (y de DB_originales_Benchmark para IR-Plag y el relleno).

Uso:
  python benchmark/scripts/generar_talleres.py --redux datos/DB_Redux
         --originales datos/originales
         --salida ejecucion
         [--config ../config_benchmark.json] [--dist ../../dist]

Crea (y se niega a sobrescribir si ya existe):
  <salida>/proyecto_benchmark/     carpeta que se conecta al proyecto de Cowork (SIN etiquetas)
      corridas/r1/T01/entregas/E001/...   una copia independiente por corrida
      corridas/r1/T01/parametros_trabajo.md, asignacion.csv
      cola_corridas.csv, LEEME.md
  <salida>/gabarito/               etiquetas y mapa de identificadores (NO conectar a Cowork)
      talleres.csv, entregas.csv, pares_plagio.csv, manifiesto.json

Los talleres son ciegos: nombres neutros (T01, E001), orden al azar con semilla fija,
nombres de archivo que delatan la etiqueta se neutralizan (IR-Plag: L4.java, Level5.java...).
Nada del contenido de los sets se ejecuta: solo se lee y se copia como texto.
"""
import argparse
import hashlib
import itertools
import json
import os
import random
import re
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm_comun import RAIZ_BENCH, escribir_csv, leer_config, leer_csv, shingles, solape  # noqa: E402

FUGA_NOMBRE = re.compile(r"^(l\d|level\d|kasus\d*l\d|plag\w*)$", re.I)


def leer(ruta):
    with open(ruta, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def neutralizar_java(nombre_archivo, codigo):
    """Si el nombre del archivo o de la clase delata el nivel de plagio, se cambia por Main."""
    tallo = os.path.splitext(nombre_archivo)[0]
    if FUGA_NOMBRE.match(tallo):
        codigo = re.sub(r"\b%s\b" % re.escape(tallo), "Main", codigo)
        return "Main.java", codigo, True
    return nombre_archivo, codigo, False


# ---------------------------------------------------------------- plagio
def cursos_irplag(cfg, originales):
    """IR-Plag con proporciones realistas (cambio del 12-dic-2026, ver PLAN_BENCHMARK.md, sección 3).

    En el set original cerca del 70 % de cada tarea copia la misma fuente. Con tanta copia, la skill
    (sin material del docente) toma ese código como base común o plantilla y no lo compara: es un caso
    poco realista, y se decidió ajustar el taller, no la skill. Por ejercicio se toman: el original,
    pocos plagios (por defecto 3, de niveles distintos, rotando L1-L6 entre ejercicios) y el resto
    no plagiados, para que la fuente copiada quede por debajo del umbral de base común (36 %).
    Usa su propio generador al azar (semilla + 1) para no alterar los demás talleres.
    """
    import zipfile
    c = cfg["plagio"]["irplag"]
    n_plag = c.get("plagiados_por_ejercicio", 3)
    total = c.get("entregas_total", 100)
    rnd = random.Random(cfg["semilla"] + 1)
    man = leer_csv(os.path.join(originales, "irplag", "irplag_manifest.csv"), sep=",")
    z = zipfile.ZipFile(os.path.join(originales, "irplag", "IR-Plag-Dataset.zip"))
    tareas = sorted({f["task"] for f in man})
    niveles = ["L1", "L2", "L3", "L4", "L5", "L6"]
    elegidos = {}
    for k, t in enumerate(tareas):
        filas_t = [f for f in man if f["task"] == t]
        orig = [f for f in filas_t if f["class"] == "original"]
        plag = []
        for j in range(n_plag):
            quiero = niveles[(k * n_plag + j) % len(niveles)]
            orden = [quiero] + [x for x in niveles if x != quiero]
            for nv in orden:  # si la tarea no tiene ese nivel, el siguiente disponible
                cand = [f for f in filas_t if f["class"] == "plagiarized" and f["plagiarism_level"] == nv and f not in plag]
                if cand:
                    plag.append(rnd.choice(sorted(cand, key=lambda f: f["path"])))
                    break
        # Los no plagiados 13 y 15 pueden haberse copiado entre sí (advertencia del autor del set): no se usan.
        nop = [f for f in filas_t if f["class"] == "non-plagiarized" and f["path"].split("/")[-2] not in ("13", "15")]
        rnd.shuffle(nop)
        elegidos[t] = (orig, plag, nop)
    base = sum(len(o) + len(p_) for o, p_, _ in elegidos.values())
    restantes = total - base
    por_tarea = {t: restantes // len(tareas) for t in tareas}
    for t in tareas[: restantes % len(tareas)]:
        por_tarea[t] += 1
    ent = []
    for t in tareas:
        orig, plag, nop = elegidos[t]
        for f in orig + plag + nop[: por_tarea[t]]:
            nombre, codigo, cambio = neutralizar_java(f["file"], z.read(f["path"]).decode("utf-8", errors="replace"))
            ent.append({"set": "IR-Plag", "fuente": f["path"], "clase": f["class"],
                        "nivel_fuente": f["plagiarism_level"], "asignacion": "ejercicio " + t[-1],
                        "archivos": {nombre: codigo}, "neutralizado": "sí" if cambio else ""})
    return [{"skill": "deteccion-plagio", "set": "IR-Plag", "entregas": ent,
             "descripcion": f"IR-Plag tareas {', '.join(tareas)}: por ejercicio el original, {n_plag} plagios y el resto no plagiados"}]


def pares_irplag(ent_por_id):
    pares = []
    for (a, x), (b, y) in itertools.combinations(sorted(ent_por_id.items()), 2):
        if x["asignacion"] != y["asignacion"]:
            continue
        clases = {x["clase"], y["clase"]}
        if "non-plagiarized" in clases:
            verdad, det = "negativo", f"{x['clase']} / {y['clase']}"
        elif clases == {"original", "plagiarized"}:
            copia = x if x["clase"] == "plagiarized" else y
            verdad, det = "positivo_directo", copia["nivel_fuente"]
        else:
            verdad, det = "positivo_indirecto", f"{x['nivel_fuente']}-{y['nivel_fuente']}"
        pares.append((a, b, verdad, det))
    return pares


def cursos_conplag(cfg, redux, rnd):
    version = cfg["plagio"]["conplag"]["version"]
    n_cursos = cfg["plagio"]["conplag"]["talleres"]
    filas = leer_csv(os.path.join(redux, "ConPlag", "labels_redux.csv"))
    por_problema, codigo = {}, {}
    for f in filas:
        for s in (f["sub1"], f["sub2"]):
            por_problema.setdefault(int(f["problem"]), set()).add(s)
            codigo[s] = leer(os.path.join(redux, "ConPlag", version, f["pair"], s + ".java"))
    # Reparto de problemas entre cursos, equilibrando la cantidad de entregas.
    problemas = sorted(por_problema, key=lambda p: (-len(por_problema[p]), p))
    grupos = [[] for _ in range(n_cursos)]
    for p in problemas:
        min(grupos, key=lambda g: sum(len(por_problema[q]) for q in g)).append(p)
    cursos = []
    for g in grupos:
        ent = []
        for p in sorted(g):
            for s in sorted(por_problema[p]):
                ent.append({"set": "ConPlag", "fuente": s, "clase": "", "nivel_fuente": "",
                            "asignacion": f"problema {p}", "archivos": {"Main.java": codigo[s]}, "neutralizado": ""})
        cursos.append({"skill": "deteccion-plagio", "set": "ConPlag", "entregas": ent,
                       "descripcion": f"ConPlag ({version}) problemas " + ", ".join(map(str, sorted(g)))})
    return cursos, filas


# ---------------------------------------------------------------- IA
def gede_humanos_relleno(originales, excluir_ids, excluir_preguntas):
    filas = leer_csv(os.path.join(originales, "gede", "gede_normalized.csv"), sep=",")
    return [f for f in filas if f["level"] == "Human" and f["id"] not in excluir_ids
            and f["question_id"] not in excluir_preguntas]


def ent_texto(set_, fuente, clase, nivel, asign, texto):
    return {"set": set_, "fuente": fuente, "clase": clase, "nivel_fuente": nivel, "asignacion": asign,
            "archivos": {"ensayo.txt": texto.strip() + "\n"}, "neutralizado": "", "_sh": shingles(texto)}


def conflicto(e, curso, umbral):
    return any(solape(e["_sh"], o["_sh"]) > umbral for o in curso)


def cursos_gede(cfg, redux, relleno_pool, rnd):
    c = cfg["ia"]["gede"]
    umbral = cfg["ia"]["restriccion_similitud"]["umbral_6gramas"]
    filas = leer_csv(os.path.join(redux, "GEDE", "gede_redux.csv"), sep=",")
    niveles = ["Human", "Improve-Human", "Rewrite-Human", "Summary", "Task", "Task+Summary", "Rewrite-LLM", "Humanize"]
    preguntas = sorted({f["question_id"] for f in filas if sum(1 for g in filas if g["question_id"] == f["question_id"]) == 8})
    tema = {q: f"tema {i + 1}" for i, q in enumerate(preguntas)}
    n = c["talleres"]
    cursos = [[] for _ in range(n)]
    if n == len(niveles):
        # Cuadrado latino: cada pregunta reparte sus 8 versiones en 8 talleres distintos,
        # para que ningún taller tenga dos textos derivados del mismo ensayo.
        plan = [[niveles[(k + qi) % len(niveles)] for k in range(n)] for qi in range(len(preguntas))]
    elif n == 2:
        # Dos talleres: cada uno recibe 4 versiones de cada ensayo, separando las más parecidas
        # (partición de la configuración); A y B se alternan por pregunta.
        A, B = c["particion_niveles"]["A"], c["particion_niveles"]["B"]
        plan = [[A, B] if qi % 2 == 0 else [B, A] for qi in range(len(preguntas))]
    else:
        sys.exit("GEDE admite 8 talleres (sin juntar versiones del mismo ensayo) o 2 (partición de la configuración).")
    for qi, q in enumerate(preguntas):
        for k in range(n):
            nivs = plan[qi][k] if isinstance(plan[qi][k], list) else [plan[qi][k]]
            for nivel in nivs:
                f = next(x for x in filas if x["question_id"] == q and x["level"] == nivel)
                cursos[k].append(ent_texto("GEDE", f["id"], f["source_corpus"], f["level"], tema[q], f["text"]))
    extras = [f for f in filas if f["question_id"] not in preguntas]
    for f in extras:
        k = min(range(n), key=lambda i: len(cursos[i]))
        cursos[k].append(ent_texto("GEDE", f["id"], f["source_corpus"], f["level"], "tema libre", f["text"]))
    rnd.shuffle(relleno_pool)
    for k in range(n):
        puestos = 0
        while puestos < c["relleno_humanos_por_taller"] and relleno_pool:
            f = relleno_pool.pop()
            e = ent_texto("GEDE-relleno", f["id"], f["source_corpus"], "Human", "tema libre", f["text"])
            if not conflicto(e, cursos[k], umbral):
                cursos[k].append(e)
                puestos += 1
    return [{"skill": "deteccion-uso-ia", "set": "GEDE", "entregas": e, "descripcion": f"GEDE ({n} talleres) + relleno humano"}
            for e in cursos]


def cursos_aigasap(cfg, redux, relleno_pool, rnd):
    c = cfg["ia"]["aigasap"]
    umbral = cfg["ia"]["restriccion_similitud"]["umbral_6gramas"]
    filas = leer_csv(os.path.join(redux, "AIG-ASAP", "aigasap_redux.csv"), sep=",")
    ents = [ent_texto("AIG-ASAP", f"{f['mode']}#{i}", "chatgpt", f["mode"], "", f["text"]) for i, f in enumerate(filas)]
    rnd.shuffle(ents)
    ents.sort(key=lambda e: e["nivel_fuente"])  # reparto equilibrado por modo
    n = c["talleres"]
    cursos = [[] for _ in range(n)]
    sin_lugar = []
    for e in ents:
        libres = [k for k in range(n) if not conflicto(e, cursos[k], umbral)]
        if not libres:
            sin_lugar.append(e)
            continue
        k = min(libres, key=lambda i: (sum(1 for x in cursos[i] if x["nivel_fuente"] == e["nivel_fuente"]), len(cursos[i])))
        cursos[k].append(e)
    if sin_lugar:
        print(f"Aviso: {len(sin_lugar)} textos de AIG-ASAP quedan fuera porque son casi iguales a otro del mismo taller "
              f"(versiones del mismo texto): {', '.join(e['fuente'] for e in sin_lugar)}")
    rnd.shuffle(relleno_pool)
    for k in range(n):
        puestos = 0
        while puestos < c["relleno_humanos_por_taller"] and relleno_pool:
            f = relleno_pool.pop()
            e = ent_texto("PERSUADE-relleno", f["id"], f["source_corpus"], "Human", "", f["text"])
            if not conflicto(e, cursos[k], umbral):
                cursos[k].append(e)
                puestos += 1
    return [{"skill": "deteccion-uso-ia", "set": "AIG-ASAP", "entregas": e, "descripcion": "AIG-ASAP + relleno humano PERSUADE"}
            for e in cursos]


# ---------------------------------------------------------------- textos del curso
PARAM_PLAGIO = """# Parámetros del trabajo

## Generales (todas las skills)
- Curso, materia y nivel educativo: {materia}. Nivel universitario.
- Idioma de trabajo: español (reportes y comentarios en español; el código de las entregas puede tener nombres y comentarios en otros idiomas).
- Ubicación de las entregas y cómo están agrupadas: carpeta `entregas/`, una subcarpeta por estudiante (E001, E002...). No hay secciones.
- Modalidad: individual. No hay grupos de trabajo.
- Enunciado del trabajo: {enunciado}
- Material original entregado a los estudiantes: no hay material base del docente.
- Datos asignados a cada estudiante: el ejercicio o problema que le tocó, en `asignacion.csv` (id;asignacion). Solo son comparables entre sí las entregas del mismo ejercicio o problema.
- Aclaraciones dadas al curso por fuera del enunciado: no aplica.

## Calificación (`calificacion-trabajos`)
- No aplica: en este trabajo solo se revisa la integridad académica.

## Plagio (`deteccion-plagio`)
- Entregas de estudiantes de otras cohortes para comparar: no aplica.
- Registros de la plataforma del curso: no aplica.
- Modo de revisión: normal.
- Efecto en la nota: solo reportar.

## Uso de IA (`deteccion-uso-ia`)
- No aplica en esta revisión.
"""

PARAM_IA = """# Parámetros del trabajo

## Generales (todas las skills)
- Curso, materia y nivel educativo: {materia}
- Idioma de trabajo: español (reportes y comentarios en español; los ensayos están escritos en inglés).
- Ubicación de las entregas y cómo están agrupadas: carpeta `entregas/`, una subcarpeta por estudiante (E001, E002...) con su ensayo en `ensayo.txt`. No hay secciones.
- Modalidad: individual. No hay grupos de trabajo.
- Enunciado del trabajo: {enunciado}
- Material original entregado a los estudiantes: no hay plantillas ni material base.
- Datos asignados a cada estudiante: {asignados}
- Aclaraciones dadas al curso por fuera del enunciado: no aplica.

## Calificación (`calificacion-trabajos`)
- No aplica: en este trabajo solo se revisa la integridad académica.

## Plagio (`deteccion-plagio`)
- No aplica en esta revisión.

## Uso de IA (`deteccion-uso-ia`)
- Límite permitido: el de por defecto (se permiten ayudas puntuales, como una duda, y pulir o corregir con IA la redacción de un texto propio; no se permite que la IA escriba el ensayo o su contenido).
- ¿El curso exige declarar el uso de IA?: no.
- Efecto en la nota por nivel: solo reportar.
"""

TEXTOS_CURSO = {
    "IR-Plag": dict(materia="Programación introductoria en Java",
                    enunciado="taller de ejercicios introductorios de Java (salida por pantalla, condicionales, ciclos, arreglos y funciones). Cada estudiante resolvió un ejercicio asignado. El texto de cada ejercicio no está disponible; se deduce de las entregas."),
    "ConPlag": dict(materia="Algoritmos y programación competitiva en Java",
                    enunciado="taller de problemas de programación competitiva (entrada estándar, salida estándar). Cada estudiante resolvió un problema asignado. El texto de los problemas no está disponible; se deduce de las entregas."),
    "GEDE": dict(materia="Escritura académica en inglés (ensayos). Nivel universitario y preuniversitario mezclado.",
                 enunciado="ensayo en inglés sobre el tema asignado. Los enunciados exactos de los temas no están disponibles.",
                 asignados="el tema de cada estudiante, en `asignacion.csv` (id;asignacion). \"tema libre\" = el estudiante eligió el tema."),
    "AIG-ASAP": dict(materia="Escritura en inglés (ensayos y cartas). Nivel escolar.",
                     enunciado="ensayo o carta en inglés sobre uno de los temas propuestos en clase. Los enunciados exactos no están disponibles.",
                     asignados="no hay datos asignados."),
}

PROMPT = {
    "deteccion-plagio": "Usa la skill deteccion-plagio para revisar si hubo plagio entre estudiantes en el taller de la carpeta `{carpeta}` (entregas en `entregas/`, parámetros en `parametros_trabajo.md`). Sigue el protocolo de corrida de las instrucciones del proyecto.",
    "deteccion-uso-ia": "Usa la skill deteccion-uso-ia para revisar el uso de IA en las entregas del taller de la carpeta `{carpeta}` (entregas en `entregas/`, parámetros en `parametros_trabajo.md`). Sigue el protocolo de corrida de las instrucciones del proyecto.",
}

LEEME = """# Proyecto de benchmark: carpeta de corridas

Esta carpeta es la única que se conecta al proyecto de Cowork del benchmark.
No contiene etiquetas: las respuestas correctas están en `../gabarito/`, que NO se conecta.

- `corridas/rN/Txx/`: una copia independiente de cada taller por corrida (r1, r2, r3).
  Cada tarea de Cowork trabaja una sola de estas carpetas y escribe en su `resultados/`.
- `cola_corridas.csv`: lista de corridas con el texto exacto que se le da a Claude.

Generado el {fecha} con semilla {semilla}. No modificar a mano las entregas.
"""


def sha256_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--redux", required=True)
    p.add_argument("--originales", required=True)
    p.add_argument("--salida", required=True)
    p.add_argument("--config")
    p.add_argument("--dist", default=os.path.join(os.path.dirname(RAIZ_BENCH), "dist"))
    a = p.parse_args()
    cfg = leer_config(a.config)
    if os.path.exists(a.salida):
        sys.exit(f"Ya existe {a.salida}. No se sobrescribe: bórrala o usa otra carpeta de salida.")
    rnd = random.Random(cfg["semilla"])

    cursos = cursos_irplag(cfg, a.originales)
    cc, conplag_labels = cursos_conplag(cfg, a.redux, rnd)
    cursos += cc
    gede_redux = leer_csv(os.path.join(a.redux, "GEDE", "gede_redux.csv"), sep=",")
    excl_ids = {f["id"] for f in gede_redux}
    excl_q = {f["question_id"] for f in gede_redux}
    pool = gede_humanos_relleno(a.originales, excl_ids, excl_q)
    pool_bawe = [f for f in pool if f["source_corpus"].lower() == "bawe"]
    pool_pers = [f for f in pool if f["source_corpus"].lower() == "persuade"]
    cursos += cursos_gede(cfg, a.redux, pool_bawe, rnd)
    cursos += cursos_aigasap(cfg, a.redux, pool_pers, rnd)

    orden = list(range(len(cursos)))
    rnd.shuffle(orden)
    filas_cursos, filas_ent, filas_pares, cola = [], [], [], []
    n_corr = cfg["corridas_por_taller"]
    proyecto = os.path.join(a.salida, "proyecto_benchmark")
    gab = os.path.join(a.salida, "gabarito")
    for num, idx in enumerate(orden, start=1):
        curso = cursos[idx]
        cid = f"T{num:02d}"
        ents = curso["entregas"][:]
        rnd.shuffle(ents)
        por_id = {}
        for j, e in enumerate(ents, start=1):
            por_id[f"E{j:03d}"] = e
        textos = TEXTOS_CURSO[curso["set"]]
        if curso["skill"] == "deteccion-plagio":
            param = PARAM_PLAGIO.format(**textos)
        else:
            param = PARAM_IA.format(**textos)
        con_asignacion = curso["set"] in ("IR-Plag", "ConPlag", "GEDE")
        filas_cursos.append({"taller": cid, "skill": curso["skill"], "set": curso["set"],
                             "entregas": len(por_id), "descripcion": curso["descripcion"]})
        for eid, e in por_id.items():
            esperado = ""
            if curso["skill"] == "deteccion-uso-ia":
                if e["set"].endswith("relleno"):
                    esperado = "humano"
                else:
                    esperado = cfg["ia"]["clase_esperada"][e["set"]][e["nivel_fuente"]]
            filas_ent.append({"taller": cid, "id": eid, "set": e["set"], "fuente": e["fuente"], "clase": e["clase"],
                              "nivel_fuente": e["nivel_fuente"], "asignacion": e["asignacion"], "esperado": esperado,
                              "neutralizado": e["neutralizado"]})
        if curso["set"] == "IR-Plag":
            for x, y, v, d in pares_irplag(por_id):
                filas_pares.append({"taller": cid, "id_a": x, "id_b": y, "set": "IR-Plag", "verdad": v, "detalle": d})
        elif curso["set"] == "ConPlag":
            fuente_a_id = {e["fuente"]: eid for eid, e in por_id.items()}
            for f in conplag_labels:
                if f["sub1"] in fuente_a_id and f["sub2"] in fuente_a_id:
                    x, y = sorted((fuente_a_id[f["sub1"]], fuente_a_id[f["sub2"]]))
                    filas_pares.append({"taller": cid, "id_a": x, "id_b": y, "set": "ConPlag",
                                        "verdad": "positivo_directo" if f["verdict"] == "1" else "negativo",
                                        "detalle": "problema " + f["problem"]})
        for r in range(1, n_corr + 1):
            base = os.path.join(proyecto, "corridas", f"r{r}", cid)
            for eid, e in por_id.items():
                for nombre, contenido in e["archivos"].items():
                    ruta = os.path.join(base, "entregas", eid, nombre)
                    os.makedirs(os.path.dirname(ruta), exist_ok=True)
                    with open(ruta, "w", encoding="utf-8", newline="\n") as fh:
                        fh.write(contenido)
            with open(os.path.join(base, "parametros_trabajo.md"), "w", encoding="utf-8") as fh:
                fh.write(param)
            if con_asignacion:
                escribir_csv(os.path.join(base, "asignacion.csv"), ["id", "asignacion"],
                             [[eid, e["asignacion"]] for eid, e in por_id.items()])
            carpeta = f"corridas/r{r}/{cid}"
            cola.append({"orden": 0, "corrida": f"r{r}", "taller": cid, "skill": curso["skill"], "carpeta": carpeta,
                         "prompt": PROMPT[curso["skill"]].format(carpeta=carpeta)})
    cola.sort(key=lambda f: (f["corrida"], f["taller"]))
    for i, f in enumerate(cola, start=1):
        f["orden"] = i
    escribir_csv(os.path.join(proyecto, "cola_corridas.csv"), ["orden", "corrida", "taller", "skill", "carpeta", "prompt"], cola)
    import datetime
    with open(os.path.join(proyecto, "LEEME.md"), "w", encoding="utf-8") as fh:
        fh.write(LEEME.format(fecha=datetime.date.today().isoformat(), semilla=cfg["semilla"]))
    escribir_csv(os.path.join(gab, "talleres.csv"), ["taller", "skill", "set", "entregas", "descripcion"], filas_cursos)
    escribir_csv(os.path.join(gab, "entregas.csv"),
                 ["taller", "id", "set", "fuente", "clase", "nivel_fuente", "asignacion", "esperado", "neutralizado"], filas_ent)
    escribir_csv(os.path.join(gab, "pares_plagio.csv"), ["taller", "id_a", "id_b", "set", "verdad", "detalle"], filas_pares)
    zips = {}
    if os.path.isdir(a.dist):
        for z in sorted(os.listdir(a.dist)):
            if z.endswith(".zip"):
                zips[z] = sha256_archivo(os.path.join(a.dist, z))
    manif = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), "semilla": cfg["semilla"],
             "config_version": cfg.get("version"), "corridas_por_taller": n_corr,
             "skills_dist_sha256": zips, "talleres": len(cursos), "entregas": len(filas_ent) // 1,
             "pares_etiquetados": len(filas_pares)}
    with open(os.path.join(gab, "manifiesto.json"), "w", encoding="utf-8") as fh:
        json.dump(manif, fh, ensure_ascii=False, indent=2)
    shutil.copy(a.config or os.path.join(RAIZ_BENCH, "config_benchmark.json"), os.path.join(gab, "config_usada.json"))
    print(f"{len(cursos)} talleres, {len(filas_ent)} entregas, {len(filas_pares)} pares etiquetados, "
          f"{len(cola)} corridas en la cola. Proyecto: {proyecto}  Gabarito: {gab}")
    for f in filas_cursos:
        print(f"  {f['taller']}  {f['skill']:<17} {f['set']:<9} {f['entregas']:>3} entregas  {f['descripcion']}")


if __name__ == "__main__":
    main()
