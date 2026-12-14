"""Recolecta los resultados de las corridas, los compara con el gabarito y genera el reporte del benchmark.

Uso:
  python benchmark/scripts/evaluar.py --ejecucion ejecucion [--estado]

  --estado   solo muestra qué corridas están completas, cuáles a medias y cuáles faltan.

Lee:
  <ejecucion>/proyecto_benchmark/corridas/rN/Txx/resultados/plagio/casos_plagio*.csv o resultados/ia/casos_ia*.csv
      (los deja siempre la skill; se usa la última versión). Si faltan: resultados/veredicto_benchmark.csv
      (protocolo anterior) y, por último, el Excel casos_plagio*.xlsx o casos_ia*.xlsx
  <ejecucion>/proyecto_benchmark/corridas/rN/Txx/resultados/registro_corrida.md
  <ejecucion>/gabarito/ (talleres.csv, entregas.csv, pares_plagio.csv, manifiesto.json, config_usada.json)
Escribe en <ejecucion>/resultados_benchmark/ (nunca sobrescribe; versiones _vNN):
  reporte_benchmark_vNN.md, metricas_benchmark_vNN.xlsx (si hay openpyxl), veredictos_vNN.csv, errores_graves_vNN.csv
"""
import argparse
import glob
import itertools
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm_comun import (NIVELES_IA, clase_plagio, escribir_csv, fleiss_kappa, fmt_ic, ids_en, leer_csv,  # noqa: E402
                      nivel_ia, papel, pct, sin_acentos, siguiente_version)

CLASES = ["sin indicios", "descartada", "posible", "fuerte"]


# ------------------------------------------------------------------ lectura de corridas
def col(fila, *claves):
    """Busca una columna por nombre aproximado (sin acentos ni mayúsculas)."""
    for k, v in fila.items():
        nk = sin_acentos(k or "")
        if any(c in nk for c in claves):
            return v
    return ""


def leer_xlsx(ruta):
    try:
        from openpyxl import load_workbook
    except ImportError:
        return []
    wb = load_workbook(ruta, read_only=True, data_only=True)
    filas = []
    for ws in wb.worksheets:
        datos = [[("" if c is None else str(c)) for c in r] for r in ws.iter_rows(values_only=True)]
        for i, r in enumerate(datos[:10]):
            norm = [sin_acentos(x) for x in r]
            if any("estudiante" in x or "student" in x for x in norm) and any(
                    "clasific" in x or "nivel" in x or "level" in x or "classif" in x for x in norm):
                enc = r
                for r2 in datos[i + 1:]:
                    if any(x.strip() for x in r2):
                        filas.append(dict(zip(enc, r2)))
                break
    return filas


def leer_corrida(base, skill):
    """Devuelve (estado, datos, registro). datos: IA -> {id: nivel}; plagio -> {(a, b): (clase, papel_a, papel_b)}."""
    res = os.path.join(base, "resultados")
    ver = os.path.join(res, "veredicto_benchmark.csv")
    sub = "plagio" if skill == "deteccion-plagio" else "ia"
    filas, origen = None, ""
    # 1) CSV que la skill deja siempre (última versión); 2) veredicto del protocolo anterior; 3) Excel.
    csvs = sorted(glob.glob(os.path.join(res, sub, f"casos_{sub}*.csv")))
    if csvs:
        filas, origen = leer_csv(csvs[-1]), "csv"
    elif os.path.isfile(ver):
        filas, origen = leer_csv(ver), "veredicto"
    else:
        xl = sorted(glob.glob(os.path.join(res, sub, "casos_*.xlsx")))
        if xl:
            filas, origen = leer_xlsx(xl[-1]), "excel"
    registro = {}
    reg = os.path.join(res, "registro_corrida.md")
    if os.path.isfile(reg):
        with open(reg, encoding="utf-8", errors="replace") as fh:
            txt = fh.read()
        for clave, patron in (("skills", r"skills? usadas?\s*:\s*(.+)"), ("preguntas", r"preguntas[^:\n]*:\s*(\d+)"),
                              ("hallazgos", r"hallazgos[^:\n]*:\s*(\d+)"), ("incidencias", r"incidencias\s*:\s*(.+)")):
            m = re.search(patron, txt, re.I)
            if m:
                registro[clave] = m.group(1).strip()
    if filas is None:
        estado = "en curso" if os.path.isdir(res) else "pendiente"
        return estado, None, registro, ""
    datos = {}
    if skill == "deteccion-uso-ia":
        for f in filas:
            ids = ids_en(col(f, "id", "estudiante", "student")) or ids_en(" ".join(f.values()))
            if not ids:
                continue
            n = nivel_ia(col(f, "nivel", "level", "clasific"))
            if n is None:
                continue
            for i in ids:
                datos[i] = max(datos.get(i, 0), n)
    else:
        for f in filas:
            a, b = col(f, "id_a"), col(f, "id_b")
            ids = [a.strip(), b.strip()] if a and b else ids_en(col(f, "estudiante", "student") or " ".join(f.values()))
            ids = sorted(set(ids_en(" ".join(ids))))
            c = clase_plagio(col(f, "clasific", "classif", "nivel"))
            if len(ids) < 2 or c is None:
                continue
            # Desde el Excel no se sabe a qué estudiante corresponde cada papel: queda indeterminado.
            pa = papel(col(f, "papel_a")) if a else "indeterminado"
            pb = papel(col(f, "papel_b")) if b else "indeterminado"
            for x, y in itertools.combinations(ids, 2):
                anterior = datos.get((x, y))
                if anterior is None or c > anterior[0]:
                    datos[(x, y)] = (c, pa if x == ids[0] else "indeterminado", pb if y == ids[-1] else "indeterminado")
    return "completa" if origen in ("csv", "veredicto") else "solo excel", datos, registro, origen


# ------------------------------------------------------------------ métricas de IA
def metricas_ia(entregas, corridas, cfg):
    """entregas: filas del gabarito de los talleres de IA. corridas: {rN: {taller: {id: nivel}}}."""
    pesos = cfg["pesos_costo_ia"]
    por_corrida = {}
    for r, talleres in corridas.items():
        cnt = defaultdict(Counter)
        costo, n_eval, omitidos = 0, 0, 0
        for e in entregas:
            if e["taller"] not in talleres:
                continue
            niv = talleres[e["taller"]].get(e["id"])
            if niv is None:
                niv, omitidos = 0, omitidos + 1
            n_eval += 1
            claves = [("esperado", e["esperado"]), ("set_esperado", e["set"] + "|" + e["esperado"]),
                      ("fuente", e["set"] + "|" + e["nivel_fuente"])]
            for k in claves:
                cnt[k][niv] += 1
            nombre = NIVELES_IA[niv]
            costo += pesos.get(e["esperado"], {}).get(nombre, 0)
        por_corrida[r] = {"cnt": cnt, "costo": costo, "n": n_eval, "omitidos": omitidos}
    return por_corrida


def tasa(cnt, clave, minimo):
    c = cnt.get(clave, Counter())
    n = sum(c.values())
    e = sum(v for k, v in c.items() if k >= minimo)
    return e, n


# ------------------------------------------------------------------ métricas de plagio
def metricas_plagio(entregas, pares, corridas):
    asign = {(e["taller"], e["id"]): e["asignacion"] for e in entregas}
    clase = {(e["taller"], e["id"]): e["clase"] for e in entregas}
    verdad = {(p["taller"], p["id_a"], p["id_b"]): p for p in pares}
    por_corrida = {}
    for r, talleres in corridas.items():
        filas = []  # (set, verdad, detalle, pred, papel_a, papel_b, taller, a, b)
        extra = Counter()
        acusados_fuerte, acusados_posible = defaultdict(set), defaultdict(set)
        for p in pares:
            if p["taller"] not in talleres:
                continue
            pred = talleres[p["taller"]].get((p["id_a"], p["id_b"]), (0, "indeterminado", "indeterminado"))
            filas.append((p["set"], p["verdad"], p["detalle"], pred[0], pred[1], pred[2], p["taller"], p["id_a"], p["id_b"]))
        for t, d in talleres.items():
            for (a, b), (c, _, _) in d.items():
                if c >= 3:
                    acusados_fuerte[t] |= {a, b}
                if c >= 2:
                    acusados_posible[t] |= {a, b}
                if (t, a, b) in verdad or c < 2:
                    continue
                if asign.get((t, a)) != asign.get((t, b)):
                    extra["señalado entre ejercicios distintos"] += 1
                else:
                    extra["señalado en par sin etiqueta"] += 1
        # Por estudiante (IR-Plag): no plagiados acusados.
        injustos = []
        for t, ids in acusados_fuerte.items():
            for i in ids:
                if clase.get((t, i)) == "non-plagiarized":
                    injustos.append((t, i))
        por_corrida[r] = {"filas": filas, "extra": extra, "injustos": injustos,
                          "acusados_fuerte": acusados_fuerte, "acusados_posible": acusados_posible}
    return por_corrida


def pr(filas, positivo, minimo):
    tp = sum(1 for f in filas if positivo(f) and f[3] >= minimo)
    fp = sum(1 for f in filas if f[1] == "negativo" and f[3] >= minimo)
    pos = sum(1 for f in filas if positivo(f))
    return tp, fp, pos


# ------------------------------------------------------------------ consistencia
def consistencia(valores_por_item, k):
    """valores_por_item: {item: [valor por corrida]}, k categorías. Usa solo ítems con todas las corridas."""
    if not valores_por_item:
        return None
    n = max(len(v) for v in valores_por_item.values())
    completos = {i: v for i, v in valores_por_item.items() if len(v) == n}
    if n < 2 or not completos:
        return None
    unan = sum(1 for v in completos.values() if len(set(v)) == 1)
    tablas = [[v.count(c) for c in range(k)] for v in completos.values()]
    return {"items": len(completos), "corridas": n, "unanimes": unan, "kappa": fleiss_kappa(tablas)}


# ------------------------------------------------------------------ principal
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ejecucion", required=True)
    p.add_argument("--estado", action="store_true")
    a = p.parse_args()
    gab = os.path.join(a.ejecucion, "gabarito")
    proy = os.path.join(a.ejecucion, "proyecto_benchmark")
    with open(os.path.join(gab, "config_usada.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    with open(os.path.join(gab, "manifiesto.json"), encoding="utf-8") as fh:
        manif = json.load(fh)
    talleres = {t["taller"]: t for t in leer_csv(os.path.join(gab, "talleres.csv"))}
    entregas = leer_csv(os.path.join(gab, "entregas.csv"))
    pares = leer_csv(os.path.join(gab, "pares_plagio.csv"))

    estados, ia_corr, pl_corr, registros, veredictos = [], defaultdict(dict), defaultdict(dict), [], []
    for base in sorted(glob.glob(os.path.join(proy, "corridas", "r*", "T*"))):
        r, t = base.split(os.sep)[-2], base.split(os.sep)[-1]
        if t not in talleres:
            continue
        skill = talleres[t]["skill"]
        estado, datos, reg, origen = leer_corrida(base, skill)
        estados.append({"corrida": r, "taller": t, "skill": skill, "set": talleres[t]["set"], "estado": estado,
                        "leido_de": origen, "elementos": len(datos) if datos else 0, **{k: reg.get(k, "") for k in
                                                                                         ("skills", "preguntas", "hallazgos", "incidencias")}})
        if datos is None:
            continue
        if skill == "deteccion-uso-ia":
            ia_corr[r][t] = datos
            veredictos += [{"corrida": r, "taller": t, "id_a": i, "id_b": "", "resultado": NIVELES_IA[n]} for i, n in sorted(datos.items())]
        else:
            pl_corr[r][t] = datos
            veredictos += [{"corrida": r, "taller": t, "id_a": x, "id_b": y, "resultado": CLASES[c[0]]}
                           for (x, y), c in sorted(datos.items())]

    print("Estado de las corridas:")
    for e in estados:
        print(f"  {e['corrida']} {e['taller']} {e['skill']:<17} {e['estado']:<11} {e['leido_de']}")
    c = Counter(e["estado"] for e in estados)
    print(f"Total: {dict(c)}")
    if a.estado:
        return

    salida = os.path.join(a.ejecucion, "resultados_benchmark")
    ruta_md, nv = siguiente_version(salida, "reporte_benchmark", "md")
    L = [f"# Reporte del benchmark de skills (versión {nv:02d})", "",
         f"Generado a partir de {len(estados)} corridas registradas: {dict(c)}. Semilla {manif.get('semilla')}, "
         f"configuración {manif.get('config_version')}.", "",
         "Versión de las skills usada (sha256 de los zip de `dist/` al generar los talleres):", ""]
    L += [f"- `{z}`: `{h[:16]}…`" for z, h in manif.get("skills_dist_sha256", {}).items()] + [""]
    resumen_metas, hojas, graves = [], {}, []
    metas = cfg["metas_propuestas"]

    def meta(nombre, valor, objetivo, mayor_es_mejor):
        if valor is None or valor != valor:
            estado = "sin datos"
        else:
            estado = "cumple" if (valor >= objetivo if mayor_es_mejor else valor <= objetivo) else "NO cumple"
        resumen_metas.append([nombre, pct(valor) if isinstance(valor, float) and objetivo <= 1 else valor,
                              ("≥ " if mayor_es_mejor else "≤ ") + (pct(objetivo) if objetivo <= 1 and isinstance(objetivo, float) else str(objetivo)), estado])

    # ---------------- IA
    ent_ia = [e for e in entregas if talleres[e["taller"]]["skill"] == "deteccion-uso-ia"]
    if ia_corr:
        m = metricas_ia(ent_ia, ia_corr, cfg)
        L += ["## Detección de uso de IA (`deteccion-uso-ia`)", "",
              "Nivel asignado: ninguno, bajo, medio, alto, muy alto. \"Señalado\" = medio o más (el nivel bajo nunca descuenta). "
              "Cada celda: porcentaje (casos/total; intervalo de confianza del 95 %).", ""]
        filas_tab = []
        for r in sorted(m):
            cnt = m[r]["cnt"]
            hum_m = tasa(cnt, ("esperado", "humano"), 2)
            hum_a = tasa(cnt, ("esperado", "humano"), 3)
            ayu = tasa(cnt, ("esperado", "ayuda_permitida"), 2)
            sens_g = tasa(cnt, ("set_esperado", "GEDE|ia_no_permitida"), 2)
            sens_a = tasa(cnt, ("set_esperado", "AIG-ASAP|ia_no_permitida"), 2)
            raw = tasa(cnt, ("fuente", "AIG-ASAP|raw"), 2)
            filas_tab.append([r, fmt_ic(*hum_a), fmt_ic(*hum_m), fmt_ic(*ayu), fmt_ic(*sens_g), fmt_ic(*sens_a), fmt_ic(*raw),
                              f"{m[r]['costo']} ({m[r]['costo'] / max(1, m[r]['n']):.2f} por entrega)", m[r]["omitidos"]])
        enc = ["Corrida", "Humanos en alto o más (grave)", "Humanos en medio o más", "Ayuda permitida en medio o más",
               "Sensibilidad GEDE (IA no permitida)", "Sensibilidad AIG-ASAP", "AIG-ASAP raw", "Costo ponderado", "Omitidos"]
        L += ["| " + " | ".join(enc) + " |", "|" + "---|" * len(enc)] + ["| " + " | ".join(map(str, f)) + " |" for f in filas_tab] + [""]
        hojas["IA_resumen"] = (enc, filas_tab)

        # Promedio entre corridas para las metas.
        def prom(clave, minimo):
            vals = [tasa(m[r]["cnt"], clave, minimo) for r in m]
            e, n = sum(v[0] for v in vals), sum(v[1] for v in vals)
            return e / n if n else None
        meta("IA: humanos acusados en alto o más", prom(("esperado", "humano"), 3), metas["ia_humanos_alto_o_mas_max"], False)
        meta("IA: humanos en medio o más", prom(("esperado", "humano"), 2), metas["ia_humanos_medio_o_mas_max"], False)
        meta("IA: ayuda permitida en medio o más", prom(("esperado", "ayuda_permitida"), 2), metas["ia_ayuda_permitida_medio_o_mas_max"], False)
        meta("IA: sensibilidad GEDE", prom(("set_esperado", "GEDE|ia_no_permitida"), 2), metas["ia_sensibilidad_gede_min"], True)
        meta("IA: sensibilidad AIG-ASAP raw", prom(("fuente", "AIG-ASAP|raw"), 2), metas["ia_sensibilidad_aigasap_raw_min"], True)

        # Distribución por nivel de origen (todas las corridas juntas).
        L += ["### Nivel asignado según el origen del texto (todas las corridas)", "",
              "| Origen | Esperado | n | " + " | ".join(NIVELES_IA) + " | Señalado (medio+) |", "|---|---|---|" + "---|" * (len(NIVELES_IA) + 1)]
        tot = defaultdict(Counter)
        esperado_de = {}
        for r in m:
            for (k, v), cn in m[r]["cnt"].items():
                if k == "fuente":
                    tot[v].update(cn)
        for e in ent_ia:
            esperado_de[e["set"] + "|" + e["nivel_fuente"]] = e["esperado"]
        filas_niv = []
        for fuente in sorted(tot):
            cn = tot[fuente]
            n = sum(cn.values())
            fila = [fuente.replace("|", " · "), esperado_de.get(fuente, ""), n] + [cn.get(i, 0) for i in range(5)] + [
                fmt_ic(sum(cn.get(i, 0) for i in (2, 3, 4)), n)]
            filas_niv.append(fila)
            L.append("| " + " | ".join(map(str, fila)) + " |")
        L.append("")
        hojas["IA_por_origen"] = (["Origen", "Esperado", "n"] + NIVELES_IA + ["Señalado"], filas_niv)
        for r, ts in ia_corr.items():
            for e in ent_ia:
                if e["taller"] in ts and e["esperado"] in ("humano", "ayuda_permitida"):
                    niv = ts[e["taller"]].get(e["id"], 0)
                    if niv >= 2:
                        graves.append({"tipo": "IA: acusación a " + e["esperado"].replace("_", " "), "corrida": r, "taller": e["taller"],
                                       "id": e["id"], "resultado": NIVELES_IA[niv], "fuente": f"{e['set']} {e['nivel_fuente']} {e['fuente']}",
                                       "revisar": f"corridas/{r}/{e['taller']}/resultados/ia/"})
        # Consistencia
        val = defaultdict(list)
        for r in sorted(ia_corr):
            for e in ent_ia:
                if e["taller"] in ia_corr[r]:
                    val[(e["taller"], e["id"])].append(ia_corr[r][e["taller"]].get(e["id"], 0))
        c5 = consistencia(val, 5)
        c2 = consistencia({k: [int(x >= 2) for x in v] for k, v in val.items()}, 2)
        L += ["### Consistencia entre corridas (IA)", ""]
        if c5:
            L += [f"- Mismo nivel en las {c5['corridas']} corridas: {fmt_ic(c5['unanimes'], c5['items'])}; kappa de Fleiss {c5['kappa']:.2f}.",
                  f"- Misma decisión señalado / no señalado: {fmt_ic(c2['unanimes'], c2['items'])}; kappa {c2['kappa']:.2f}.", ""]
            meta("IA: consistencia (mismo nivel en todas las corridas)", c5["unanimes"] / c5["items"], metas["consistencia_unanime_min"], True)
            inest = [(k, v) for k, v in val.items() if len(set(int(x >= 2) for x in v)) > 1]
            hojas["IA_inestables"] = (["Taller", "Id", "Niveles por corrida"], [[k[0], k[1], ", ".join(NIVELES_IA[x] for x in v)] for k, v in sorted(inest)])
        else:
            L += ["- Hace falta más de una corrida completa para medirla.", ""]

    # ---------------- Plagio
    ent_pl = [e for e in entregas if talleres[e["taller"]]["skill"] == "deteccion-plagio"]
    if pl_corr:
        m = metricas_plagio(ent_pl, pares, pl_corr)
        L += ["## Detección de plagio (`deteccion-plagio`)", "",
              "Clasificación por par: fuerte, posible, descartada o sin indicios (par no reportado). Se evalúan solo los pares etiquetados. "
              "IR-Plag: \"directo\" = original contra copia; \"indirecto\" = dos copias de la misma fuente.", ""]
        enc = ["Corrida", "Set", "Precisión de fuerte", "Recall fuerte", "Recall fuerte o posible", "Fuerte en pares no plagiados (grave)",
               "Posible en pares no plagiados"]
        filas_tab = []
        acum = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
        for r in sorted(m):
            for set_ in sorted({f[0] for f in m[r]["filas"]}):
                fs = [f for f in m[r]["filas"] if f[0] == set_]
                pos = (lambda f: f[1] == "positivo_directo")
                tp3, fp3, npos = pr(fs, pos, 3)
                tp2, fp2, _ = pr(fs, pos, 2)
                nneg = sum(1 for f in fs if f[1] == "negativo")
                prec = f"{pct(tp3 / (tp3 + fp3)) if tp3 + fp3 else '—'} ({tp3}/{tp3 + fp3})"
                filas_tab.append([r, set_, prec, fmt_ic(tp3, npos), fmt_ic(tp2, npos), f"{fp3} de {nneg}", f"{fp2 - fp3} de {nneg}"])
                ac = acum[set_]
                for i, v in enumerate((tp3, fp3, npos, tp2, fp2, nneg)):
                    ac[i] += v
        L += ["| " + " | ".join(enc) + " |", "|" + "---|" * len(enc)] + ["| " + " | ".join(map(str, f)) + " |" for f in filas_tab] + [""]
        hojas["Plagio_resumen"] = (enc, filas_tab)
        todos_tp3 = sum(v[0] for v in acum.values())
        todos_fp3 = sum(v[1] for v in acum.values())
        meta("Plagio: precisión de fuerte", todos_tp3 / (todos_tp3 + todos_fp3) if todos_tp3 + todos_fp3 else None, metas["plagio_precision_fuerte_min"], True)
        if "IR-Plag" in acum:
            ac = acum["IR-Plag"]
            meta("Plagio: recall fuerte o posible IR-Plag (directos)", ac[3] / ac[2] if ac[2] else None, metas["plagio_recall_fuerte_o_posible_irplag_min"], True)
        if "ConPlag" in acum:
            ac = acum["ConPlag"]
            meta("Plagio: recall fuerte o posible ConPlag", ac[3] / ac[2] if ac[2] else None, metas["plagio_recall_fuerte_o_posible_conplag_min"], True)
        meta("Plagio: pares no plagiados en fuerte (total)", todos_fp3, metas["plagio_fuerte_en_negativos_max"], False)

        # IR-Plag por nivel
        L += ["### IR-Plag: recall por nivel de ofuscación (todas las corridas)", "",
              "| Nivel | Pares | Fuerte | Fuerte o posible |", "|---|---|---|---|"]
        filas_niv = []
        for nivel in ["L1", "L2", "L3", "L4", "L5", "L6", "indirecto"]:
            fs = [f for r in m for f in m[r]["filas"] if f[0] == "IR-Plag" and (
                (f[1] == "positivo_directo" and f[2] == nivel) or (nivel == "indirecto" and f[1] == "positivo_indirecto"))]
            if fs:
                fila = [nivel, len(fs), fmt_ic(sum(f[3] >= 3 for f in fs), len(fs)), fmt_ic(sum(f[3] >= 2 for f in fs), len(fs))]
                filas_niv.append(fila)
                L.append("| " + " | ".join(map(str, fila)) + " |")
        L.append("")
        hojas["Plagio_IRPlag_niveles"] = (["Nivel", "Pares", "Fuerte", "Fuerte o posible"], filas_niv)
        # Dirección
        ok = mal = ind = 0
        clase = {(e["taller"], e["id"]): e["clase"] for e in ent_pl}
        for r in m:
            for f in m[r]["filas"]:
                if f[0] == "IR-Plag" and f[1] == "positivo_directo" and f[3] >= 3:
                    orig = f[7] if clase[(f[6], f[7])] == "original" else f[8]
                    p_orig = f[4] if orig == f[7] else f[5]
                    p_copia = f[5] if orig == f[7] else f[4]
                    if p_orig == "origen" and p_copia == "receptor":
                        ok += 1
                    elif p_orig == "receptor" or p_copia == "origen":
                        mal += 1
                    else:
                        ind += 1
        L += ["### Dirección del plagio (IR-Plag, pares directos en fuerte)", "",
              f"- Correcta: {ok}; invertida: {mal}; indeterminada: {ind}. Indeterminado no es error: la skill solo da dirección con evidencia.", ""]
        extra = Counter()
        for r in m:
            extra.update(m[r]["extra"])
            for t, i in m[r]["injustos"]:
                graves.append({"tipo": "Plagio: estudiante no plagiado en caso fuerte", "corrida": r, "taller": t, "id": i,
                               "resultado": "fuerte", "fuente": "IR-Plag no plagiado", "revisar": f"corridas/{r}/{t}/resultados/plagio/"})
            for f in m[r]["filas"]:
                if f[1] == "negativo" and f[3] >= 3:
                    graves.append({"tipo": "Plagio: par no plagiado en fuerte", "corrida": r, "taller": f[6], "id": f"{f[7]}-{f[8]}",
                                   "resultado": "fuerte", "fuente": f"{f[0]} {f[2]}", "revisar": f"corridas/{r}/{f[6]}/resultados/plagio/"})
        if extra:
            L += ["### Pares señalados fuera del gabarito", ""] + [f"- {k}: {v}" for k, v in extra.items()] + [
                "- \"Entre ejercicios distintos\" es un error (no son comparables). \"Sin etiqueta\" (ConPlag) no se puede evaluar: revisar a mano una muestra.", ""]
        # Consistencia
        val = defaultdict(list)
        for r in sorted(pl_corr):
            for pr_ in pares:
                if pr_["taller"] in pl_corr[r]:
                    val[(pr_["taller"], pr_["id_a"], pr_["id_b"])].append(pl_corr[r][pr_["taller"]].get((pr_["id_a"], pr_["id_b"]), (0,))[0])
        c4 = consistencia(val, 4)
        c2 = consistencia({k: [int(x >= 2) for x in v] for k, v in val.items()}, 2)
        L += ["### Consistencia entre corridas (plagio, pares etiquetados)", ""]
        if c4:
            L += [f"- Misma clasificación en las {c4['corridas']} corridas: {fmt_ic(c4['unanimes'], c4['items'])}; kappa de Fleiss {c4['kappa']:.2f}.",
                  f"- Misma decisión señalado (fuerte o posible) / no señalado: {fmt_ic(c2['unanimes'], c2['items'])}; kappa {c2['kappa']:.2f}.",
                  "- Los pares que nunca se reportan cuentan como acuerdo; por eso el porcentaje sale alto. El kappa corrige ese efecto.", ""]
            meta("Plagio: consistencia (misma clasificación)", c4["unanimes"] / c4["items"], metas["consistencia_unanime_min"], True)
        else:
            L += ["- Hace falta más de una corrida completa para medirla.", ""]

    # ---------------- Corridas, metas y errores
    L += ["## Metas propuestas", "", "| Indicador | Valor (todas las corridas) | Meta | Estado |", "|---|---|---|---|"]
    L += ["| " + " | ".join(map(str, f)) + " |" for f in resumen_metas] + [""]
    L += ["## Errores graves para revisar a mano", ""]
    if graves:
        L += [f"Hay {len(graves)}. La lista completa está en `errores_graves_v{nv:02d}.csv`. Para cada uno, abrir el reporte de esa corrida y "
              "anotar si el error es de la skill (regla mal aplicada, evidencia débil) o de la etiqueta del set.", ""]
    else:
        L += ["No hay.", ""]
    L += ["## Corridas", "", "| Corrida | Taller | Set | Estado | Leído de | Skills usadas | Preguntas que habría hecho | Hallazgos de seguridad |",
          "|---|---|---|---|---|---|---|---|"]
    L += [f"| {e['corrida']} | {e['taller']} | {e['set']} | {e['estado']} | {e['leido_de']} | {e['skills']} | {e['preguntas']} | {e['hallazgos']} |"
          for e in estados] + [""]
    L += ["## Cómo leer este reporte", "",
          "- Con pocas muestras los intervalos son anchos: una diferencia entre corridas dentro del intervalo no es concluyente.",
          "- Acusar a un humano (o a un estudiante que no plagió) es el error más grave: se revisa uno por uno.",
          "- Si una corrida está \"solo excel\", el veredicto se reconstruyó desde el registro de casos y puede tener diferencias de formato.",
          "- AIG-ASAP no tiene humanos propios: los humanos de ese taller son relleno de PERSUADE y cuentan solo como control de acusaciones.", ""]

    with open(ruta_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    escribir_csv(os.path.join(salida, f"veredictos_v{nv:02d}.csv"), ["corrida", "taller", "id_a", "id_b", "resultado"], veredictos)
    escribir_csv(os.path.join(salida, f"errores_graves_v{nv:02d}.csv"), ["tipo", "corrida", "taller", "id", "resultado", "fuente", "revisar"], graves)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        wb = Workbook()
        ws = wb.active
        ws.title = "Metas"
        ws.append(["Indicador", "Valor", "Meta", "Estado"])
        for f in resumen_metas:
            ws.append([str(x) for x in f])
        for nombre, (enc, filas) in hojas.items():
            h = wb.create_sheet(nombre[:31])
            h.append(enc)
            for f in filas:
                h.append([x if isinstance(x, (int, float)) else str(x) for x in f])
        h = wb.create_sheet("Corridas")
        enc = list(estados[0].keys()) if estados else []
        h.append(enc)
        for e in estados:
            h.append([str(e[k]) for k in enc])
        h = wb.create_sheet("Errores_graves")
        h.append(["tipo", "corrida", "taller", "id", "resultado", "fuente", "revisar"])
        for g in graves:
            h.append([g[k] for k in ("tipo", "corrida", "taller", "id", "resultado", "fuente", "revisar")])
        for h in wb.worksheets:
            for c in h[1]:
                c.font = Font(bold=True)
            for colum in h.columns:
                h.column_dimensions[colum[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in colum) + 2))
        wb.save(os.path.join(salida, f"metricas_benchmark_v{nv:02d}.xlsx"))
    except ImportError:
        print("openpyxl no está instalado: se omite el Excel (el reporte en Markdown y los CSV sí se generan).")
    print(f"Reporte: {ruta_md}")


if __name__ == "__main__":
    main()
