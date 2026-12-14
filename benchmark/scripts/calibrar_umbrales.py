"""Verifica las bandas de similitud_pares.py (skill deteccion-plagio) con los sets etiquetados, sin usar a Claude.

Uso:
  python benchmark/scripts/calibrar_umbrales.py --originales datos/originales
         --skill skills/deteccion-plagio
         --salida ejecucion/calibracion

Qué hace:
  1. Arma "talleres" por tarea (IR-Plag, 467 archivos) y por problema (ConPlag, versión cruda y sin plantilla),
     con el código de cada entrega como aporte propio (no hay material base del docente en estos sets).
  2. Ejecuta el script de la skill, sin modificarlo, sobre cada taller (solo lee texto; nunca ejecuta el código de los sets).
  3. Compara la banda que asigna el script a cada par (umbrales de código largo o corto) con su etiqueta:
     sensibilidad, falsos positivos y precisión en "muy alta" y en "media o más", y AUC de cada métrica.
  4. Mide los avisos por estudiante: bloques de subgrupo y vecino más cercano que destaca.
  Las bandas se eligieron con la parte de calibración; el reporte da la de validación:
  ConPlag pares de prueba (división oficial); IR-Plag tareas 5-7.
Salida (nunca sobrescribe): umbrales_vNN.md y pares_calibracion_vNN.csv.
"""
import argparse
import io
import itertools
import os
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm_comun import escribir_csv, leer_csv, siguiente_version  # noqa: E402

TIPOS = ["código (líneas)", "código (líneas raras)", "código (n-gramas)"]
ORDEN_BANDA = {"normal": 0, "baja": 1, "media": 2, "muy alta": 3}


def correr_similitud(script, archivos_por_id):
    """archivos_por_id: {id: código}. Devuelve (pares, vecinos, bloques) con los id originales.
    pares: {(a, b): {tipo: (valor, banda, corto)}}; vecinos: {id: {tipo: (destaca, corto)}};
    bloques: lista de conjuntos de id que comparten un bloque de subgrupo."""
    with tempfile.TemporaryDirectory() as tmp:
        aporte = os.path.join(tmp, "aporte")
        seguro = {f"s{k:04d}": i for k, i in enumerate(sorted(archivos_por_id))}
        for s_id, i in seguro.items():
            cod = archivos_por_id[i]
            os.makedirs(os.path.join(aporte, s_id))
            with open(os.path.join(aporte, s_id, "codigo.txt"), "w", encoding="utf-8") as fh:
                fh.write(cod)
        salida = os.path.join(tmp, "pares.csv")
        r = subprocess.run([sys.executable, "-I", script, aporte, salida], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("Falló similitud_pares.py:\n" + r.stderr)
        res = {}
        for f in leer_csv(salida):
            par = tuple(sorted((seguro[f["id_a"]], seguro[f["id_b"]])))
            res.setdefault(par, {})[f["tipo"]] = (float(f["coincidencia"]), f["banda"], "código corto" in f["notas"])
            res[par]["_revisar"] = f.get("revisar", "")
        vec = {}
        ruta_v = os.path.join(tmp, "pares_vecinos.csv")
        if os.path.exists(ruta_v):
            for f in leer_csv(ruta_v):
                vec.setdefault(seguro[f["id"]], {})[f["tipo"]] = (f["destaca"] == "sí", f["corto"] == "sí")
        bloques = []
        ruta_b = os.path.join(tmp, "pares_bloques_subgrupo.csv")
        if os.path.exists(ruta_b):
            for f in leer_csv(ruta_b):
                bloques.append({seguro[x.strip()] for x in f["integrantes"].split(",") if x.strip()})
        return res, vec, bloques


def valor(m, tipo):
    if tipo == "máximo":
        return max([m.get(t, (0.0,))[0] for t in TIPOS])
    return m.get(tipo, (0.0,))[0]


def banda_max(m):
    return max([ORDEN_BANDA[m[t][1]] for t in TIPOS if t in m] + [0])


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    gana = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return gana / (len(pos) * len(neg))


def tabla_umbral(pos, neg, t):
    tp = sum(v >= t for v in pos)
    fp = sum(v >= t for v in neg)
    sens = tp / len(pos) if pos else float("nan")
    fpr = fp / len(neg) if neg else float("nan")
    prec = tp / (tp + fp) if tp + fp else float("nan")
    return sens, fpr, prec


def elegir(pos, neg):
    """Umbral 'muy alta' = el menor con precisión >= 0.95 y FP <= 2 %; 'revisar' = el mayor con sensibilidad >= 0.90."""
    grilla = [x / 100 for x in range(1, 100)]
    alta = next((t for t in grilla if (lambda s, f, p: p == p and p >= 0.95 and f <= 0.02)(*tabla_umbral(pos, neg, t))), None)
    revisar = None
    for t in grilla:
        if tabla_umbral(pos, neg, t)[0] >= 0.90:
            revisar = t
    return alta, revisar


def pct(x):
    return "—" if x is None or x != x else f"{100 * x:.1f} %"


def datos_irplag(originales):
    man = leer_csv(os.path.join(originales, "irplag", "irplag_manifest.csv"))
    z = zipfile.ZipFile(os.path.join(originales, "irplag", "IR-Plag-Dataset.zip"))
    por_tarea = {}
    for f in man:
        cod = z.read(f["path"]).decode("utf-8", errors="replace")
        partes = f["path"].split("/")
        num = partes[-2] if f["class"] == "non-plagiarized" else ""
        por_tarea.setdefault(f["task"], []).append({"id": f["path"], "clase": f["class"], "nivel": f["plagiarism_level"],
                                                     "num": num, "codigo": cod})
    return por_tarea


def pares_irplag(ents):
    for x, y in itertools.combinations(ents, 2):
        clases = {x["clase"], y["clase"]}
        if x["num"] in ("13", "15") and y["num"] in ("13", "15"):
            continue  # el autor advierte que pueden ser plagio entre ellos
        if "non-plagiarized" in clases:
            yield x, y, 0, "negativo"
        elif clases == {"original", "plagiarized"}:
            c = x if x["clase"] == "plagiarized" else y
            yield x, y, 1, "directo " + c["nivel"]
        else:
            yield x, y, 1, "indirecto"


def datos_conplag(originales, carpeta_version):
    z = zipfile.ZipFile(os.path.join(originales, "conplag", "conplag.zip"))
    labels = list(__import__("csv").DictReader(io.TextIOWrapper(z.open("versions/labels.csv"), encoding="utf-8-sig")))
    test = set(z.read("versions/test_pairs.csv").decode().split())
    nombres = set(z.namelist())
    codigo, por_problema = {}, {}
    for f in labels:
        par = f"{f['sub1']}_{f['sub2']}"
        f["split"] = "test" if par in test else "train"
        for s in (f["sub1"], f["sub2"]):
            if s in codigo:
                continue
            ruta = next((r for r in (f"versions/{carpeta_version}/{par}/{s}.java",
                                     f"versions/{carpeta_version}/{par}/{s}/{s}.java") if r in nombres), None)
            if ruta:
                codigo[s] = z.read(ruta).decode("utf-8", errors="replace")
                por_problema.setdefault(f["problem"], set()).add(s)
    return labels, codigo, por_problema


def modo_hits(res, i, positivos):
    """(normal, reforzado): si algún par de plagio etiquetado de i queda marcado para revisar en cada modo."""
    marcas = [res.get(tuple(sorted((i, q))), {}).get("_revisar", "") for q in positivos.get(i, ())]
    return any(m == "siempre" for m in marcas), any(m in ("siempre", "reforzado") for m in marcas)


def carga_taller(carga, clave, res, n):
    c = carga.setdefault(clave, [0, 0, 0])
    c[0] += n
    c[1] += sum(1 for m in res.values() if m.get("_revisar") == "siempre")
    c[2] += sum(1 for m in res.values() if m.get("_revisar") in ("siempre", "reforzado"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--originales", required=True)
    p.add_argument("--skill", required=True, help="carpeta de la skill deteccion-plagio")
    p.add_argument("--salida", required=True)
    a = p.parse_args()
    script = os.path.join(a.skill, "scripts", "similitud_pares.py")
    if not os.path.isfile(script):
        sys.exit(f"No existe {script}")

    filas = []  # set, version, parte, etiqueta, detalle, id_a, id_b, {tipo: (valor, banda, corto)}
    estudiantes = []  # set, version, parte, clase, normal, reforzado, en_bloque_con_su_par, en_bloque, destaca, corto
    carga = {}  # (set, version): [estudiantes, pares modo normal, pares modo reforzado]
    # IR-Plag
    for tarea, ents in sorted(datos_irplag(a.originales).items()):
        res, vec, bloques = correr_similitud(script, {e["id"]: e["codigo"] for e in ents})
        parte = "calibración" if tarea in ("case-01", "case-02", "case-03", "case-04") else "validación"
        positivos = {}
        for x, y, et, det in pares_irplag(ents):
            m = res.get(tuple(sorted((x["id"], y["id"]))), {})
            filas.append(["IR-Plag", "única", parte, et, det, x["id"], y["id"], m])
            if et:
                positivos.setdefault(x["id"], set()).add(y["id"])
                positivos.setdefault(y["id"], set()).add(x["id"])
        carga_taller(carga, ("IR-Plag", "única"), res, len(ents))
        for e in ents:
            clase = 1 if e["id"] in positivos else 0
            estudiantes.append(["IR-Plag", "única", parte, clase, *modo_hits(res, e["id"], positivos),
                                any(e["id"] in b and b & positivos.get(e["id"], set()) for b in bloques),
                                any(e["id"] in b for b in bloques),
                                any(v[0] for v in vec.get(e["id"], {}).values()),
                                any(v[1] for v in vec.get(e["id"], {}).values())])
    # ConPlag, cruda y sin plantilla
    for version, carpeta in (("cruda", "version_1"), ("sin plantilla", "version_2")):
        labels, codigo, por_problema = datos_conplag(a.originales, carpeta)
        res, vec, bloques = {}, {}, []
        for prob, subs in sorted(por_problema.items()):
            r_, v_, b_ = correr_similitud(script, {s_: codigo[s_] for s_ in subs})
            carga_taller(carga, ("ConPlag", version), r_, len(subs))
            res.update(r_)
            vec.update(v_)
            bloques += b_
        positivos, partes = {}, {}
        for f in labels:
            if f["sub1"] not in codigo or f["sub2"] not in codigo:
                continue
            m = res.get(tuple(sorted((f["sub1"], f["sub2"]))), {})
            parte = "calibración" if f["split"] == "train" else "validación"
            filas.append(["ConPlag", version, parte, int(f["verdict"]), "problema " + f["problem"], f["sub1"], f["sub2"], m])
            for s_ in (f["sub1"], f["sub2"]):
                partes.setdefault(s_, parte)
            if int(f["verdict"]):
                positivos.setdefault(f["sub1"], set()).add(f["sub2"])
                positivos.setdefault(f["sub2"], set()).add(f["sub1"])
        for s_, parte in partes.items():
            estudiantes.append(["ConPlag", version, parte, 1 if s_ in positivos else 0, *modo_hits(res, s_, positivos),
                                any(s_ in b and b & positivos.get(s_, set()) for b in bloques),
                                any(s_ in b for b in bloques),
                                any(v[0] for v in vec.get(s_, {}).values()),
                                any(v[1] for v in vec.get(s_, {}).values())])

    os.makedirs(a.salida, exist_ok=True)
    ruta_csv, n = siguiente_version(a.salida, "pares_calibracion", "csv")
    cab = ["set", "version", "parte", "plagio", "detalle", "id_a", "id_b"]
    for t in TIPOS:
        cab += [t, t + " banda", t + " corto"]
    escribir_csv(ruta_csv, cab, [f[:7] + sum(([round(f[7].get(t, (0.0,))[0], 4), f[7].get(t, (0, "normal"))[1],
                                                "sí" if f[7].get(t, (0, "", False))[2] else ""] for t in TIPOS), [])
                                 for f in filas])

    lin = ["# Verificación de las bandas de `similitud_pares.py`", "",
           "Se ejecuta el script de la skill, sin cambios, sobre talleres armados con los sets etiquetados (cada archivo "
           "es el aporte de un estudiante; el script quita solo la base común por frecuencia). Se mide lo que de verdad ve Claude: "
           "la banda que asigna el script (con los umbrales de código largo o corto) frente a la etiqueta. "
           "Los umbrales se eligieron con los datos de calibración; las cifras que cuentan son las de validación "
           "(IR-Plag tareas 5-7; ConPlag pares de prueba de la división oficial).", "",
           "Metas: en \"muy alta\", falsos positivos ≤ 2 % y precisión ≥ 90 %; en \"media o más\" (se revisa a mano), "
           "sensibilidad lo más alta posible.", ""]
    variantes = (("IR-Plag", "única", "solo pares directos (original contra plagio)", lambda f: f[3] == 0 or f[4].startswith("directo")),
                 ("IR-Plag", "única", "todos los pares (incluye plagios de la misma fuente entre sí)", lambda f: True),
                 ("ConPlag", "cruda", "pares etiquetados", lambda f: True),
                 ("ConPlag", "sin plantilla", "pares etiquetados", lambda f: True))
    for set_, version, titulo, filtro in variantes:
        lin += [f"## {set_} ({version}): {titulo}", "",
                "| Métrica | Tamaño | Pares (plagio / no) | AUC | Muy alta: sens. / FP / prec. | Media o más: sens. / FP |",
                "|---|---|---|---|---|---|"]
        val = [f for f in filas if f[0] == set_ and f[1] == version and f[2] == "validación" and filtro(f)]
        for tipo in TIPOS + ["cualquiera"]:
            for tam in ("largo", "corto", "todos"):
                if tipo == "cualquiera" and tam != "todos":
                    continue
                if tipo == "cualquiera":
                    sub = val
                    nivel = [banda_max(f[7]) for f in sub]
                    vals = [valor(f[7], "máximo") for f in sub]
                else:
                    def corto(f):
                        return f[7].get(tipo, (0, "", None))[2]
                    sub = [f for f in val if tam == "todos" or (tipo in f[7] and corto(f) == (tam == "corto"))]
                    nivel = [ORDEN_BANDA[f[7][tipo][1]] if tipo in f[7] else 0 for f in sub]
                    vals = [valor(f[7], tipo) for f in sub]
                et = [f[3] for f in sub]
                npos, nneg = sum(et), len(et) - sum(et)
                if not npos or not nneg:
                    continue
                pos = [v for v, e in zip(vals, et) if e]
                neg = [v for v, e in zip(vals, et) if not e]

                def medir(minimo):
                    tp = sum(1 for b, e in zip(nivel, et) if e and b >= minimo)
                    fp = sum(1 for b, e in zip(nivel, et) if not e and b >= minimo)
                    return tp / npos, fp / nneg, (tp / (tp + fp) if tp + fp else float("nan"))
                s3, f3, p3 = medir(3)
                s2, f2, _ = medir(2)
                lin.append(f"| {tipo} | {tam if tipo != 'cualquiera' else 'todos'} | {npos} / {nneg} | {auc(pos, neg):.3f} | "
                           f"{pct(s3)} / {pct(f3)} / {pct(p3)} | {pct(s2)} / {pct(f2)} |")
        lin.append("")
        lin.append("\"Tamaño\" separa los pares que el script marcó como código corto (usa umbrales más altos). Los pares sin "
                   "ninguna coincidencia solo entran en \"todos\". \"cualquiera\" = la banda más alta del par entre las tres métricas.")
        lin.append("")
    # Alertas por estudiante: bloques de subgrupo y vecino que destaca.
    lin += ["## Alertas por estudiante (validación)", "",
            "| Set | Estudiantes (con plagio / sin) | En bloque de subgrupo con su par: plagio | En algún bloque: sin plagio | "
            "Vecino destaca: plagio / sin plagio | Código corto |", "|---|---|---|---|---|---|"]
    for set_, version in (("IR-Plag", "única"), ("ConPlag", "cruda"), ("ConPlag", "sin plantilla")):
        sub = [e for e in estudiantes if e[0] == set_ and e[1] == version and e[2] == "validación"]
        pos = [e for e in sub if e[3]]
        neg = [e for e in sub if not e[3]]
        if not pos or not neg:
            continue
        lin.append(f"| {set_} ({version}) | {len(pos)} / {len(neg)} | {pct(sum(e[6] for e in pos) / len(pos))} | "
                   f"{pct(sum(e[7] for e in neg) / len(neg))} | {pct(sum(e[8] for e in pos) / len(pos))} / "
                   f"{pct(sum(e[8] for e in neg) / len(neg))} | {pct(sum(e[9] for e in sub) / len(sub))} |")
    lin += ["", "Los bloques de subgrupo y el vecino que destaca son avisos para revisar a mano, no evidencia: se "
            "espera que encuentren buena parte del plagio y que también marquen a estudiantes sin plagio."]
    lin += ["", "## Modo normal y modo reforzado (columna \"revisar\" del script)", "",
            "| Set | Estudiantes con plagio alcanzados: normal / reforzado (validación) | Pares a revisar por estudiante: normal / reforzado (todo el set) |",
            "|---|---|---|"]
    for set_, version in (("IR-Plag", "única"), ("ConPlag", "cruda"), ("ConPlag", "sin plantilla")):
        pos = [e for e in estudiantes if e[0] == set_ and e[1] == version and e[2] == "validación" and e[3]]
        c = carga.get((set_, version))
        if pos and c:
            lin.append(f"| {set_} ({version}) | {pct(sum(e[4] for e in pos) / len(pos))} / {pct(sum(e[5] for e in pos) / len(pos))} | "
                       f"{c[1] / c[0]:.1f} / {c[2] / c[0]:.1f} |")
    lin += ["", "\"Alcanzado\" = al menos uno de sus pares de plagio etiquetados queda marcado para revisar en ese modo. "
            "En IR-Plag cuenta también el plagio entre copias de la misma fuente."]
    lin += ["", "## Cómo leer este reporte", "",
            "- Si en validación \"muy alta\" supera 2 % de falsos positivos en algún tamaño, subir ese umbral en `BANDAS` "
            "(script) y en la tabla del Paso 2 de `plagio_pasos.md`, y volver a correr este script.",
            "- La métrica solo prioriza: lo que importa es que el plagio quede en \"media o más\" para que Claude lo lea.",
            "- Un AUC cercano a 0.5 indica que la métrica no separa: ahí decide la revisión a mano.", ""]
    ruta_md = os.path.join(a.salida, f"umbrales_v{n:02d}.md")
    with open(ruta_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lin))
    print(f"{len(filas)} pares evaluados. Reporte: {ruta_md}\nDetalle: {ruta_csv}")


if __name__ == "__main__":
    main()
