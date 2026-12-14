"""Métricas de apoyo para priorizar pares en la detección de plagio entre estudiantes.

Uso:
  python scripts/similitud_pares.py <carpeta_aporte> <salida.csv>
         [--grupos grupos.csv] [--elementos elementos_clave.csv]
         [--entregas CARPETA --nivel N] [--original CARPETA]
         [--externos CARPETA] [--palabras 6] [--min-palabras 50]
         [--frecuencia-base 0.36] [--min-bloque 3]

<carpeta_aporte>: una subcarpeta por estudiante o grupo con su aporte propio
ya sin material base: codigo.txt (código) y texto.txt (redacción).
--grupos: CSV id;grupo de trabajo. Los integrantes del mismo grupo no se comparan.
--elementos: CSV id;elemento;valor con los elementos propios clave.
--entregas: carpeta original de entregas, para comparar imágenes por huella.
--original: material del docente; sus imágenes no cuentan como coincidencia.
--externos: aporte de estudiantes de otras cohortes que aporte el docente
  (misma estructura). Se comparan contra el curso, no entre ellos.

Regla de base común: una línea que está en MÁS del 36 % de las entregas (--frecuencia-base)
se trata como base y no cuenta. Lo que comparte un subgrupo (3 o más entregas, sin
pasar el 36 %) no es base: cuenta para las métricas y además se reporta como bloque de subgrupo.

Métricas (solo filtran y priorizan; la conclusión sale de la revisión a mano):
  código (líneas):        líneas no comunes compartidas / líneas no comunes de la entrega más corta.
                          Sin filtro de rareza: detecta grupos grandes que plagiaron la misma fuente.
  código (líneas raras):  igual, pero solo con líneas que están en pocas entregas
                          (menos de máx(4, 15 % del curso), o --rareza). Es la mejor para pares sueltos.
  código (n-gramas):      fragmentos de 5 símbolos (palabras y signos, sin espacios ni comentarios
                          de línea, sin las líneas de base) compartidos / los de la entrega más corta.
  texto:                  fragmentos de --palabras palabras compartidos / los de la entrega más corta;
                          solo si ambas tienen --min-palabras palabras.
  imagen:                 misma huella SHA-256 (y huella perceptual si Pillow está instalado).
  elementos clave:        elementos con el mismo valor, exclusivos del par.

Bandas (muy alta / media / baja / normal), calibradas con IR-Plag y ConPlag (dic. 2026):
  código (n-gramas)      largo (>= 300 n-gramas): 0.55 / 0.25 / 0.10   corto: 0.80 / 0.60 / 0.40
  código (líneas)        largo (>= 30 líneas):    0.50 / 0.25 / 0.10   corto: 0.70 / 0.50 / 0.30
  código (líneas raras)  0.40 / 0.20 / 0.10
  texto, imagen, elementos clave (sin calibrar aún): 0.80 / 0.25 / 0.10
En código corto las coincidencias altas son normales (programas pequeños se parecen solos),
por eso el umbral es más alto y la revisión del vecino más cercano es obligatoria.
"atípico" marca valores por encima de Q3 + 3 x RIC del mismo tipo; sirve para recalibrar.

Salidas:
  <salida.csv>                       un par por fila y tipo, ordenado por coincidencia. La columna
                                     "revisar" dice qué leer a mano según el modo:
                                     "siempre" (en los dos modos): banda muy alta en cualquier métrica, o
                                       vecino más cercano de un estudiante en banda media o más, que
                                       destaca o con código corto;
                                     "reforzado" (solo en modo reforzado): los demás pares en banda media
                                       y los 3 vecinos más cercanos de cada estudiante.
                                     Medido en IR-Plag y ConPlag (dic. 2026): el modo normal llega a
                                     66-100 % de los estudiantes con plagio con 1 a 2 pares por estudiante;
                                     el reforzado, a 83-100 % con 3 a 5.
  <salida>_grupos_coincidencia.csv   componentes de 3 o más unidos por pares en banda muy alta
  <salida>_bloques_subgrupo.csv      líneas que comparte un subgrupo (no la base): alerta a revisar
  <salida>_vecinos.csv               el par de mayor coincidencia de cada estudiante, por tipo, con
                                     "destaca" (n-gramas y texto: el vecino supera 0.40 y Q3 + 3 x RIC de
                                     sus demás pares) y "corto" (menos de 300 n-gramas propios)
Avisos por estudiante, medidos en IR-Plag y ConPlag (validación, dic. 2026): el bloque de subgrupo encuentra
57 % de los plagios de grupo en IR-Plag sin marcar a estudiantes sin plagio allí (en ConPlag, con plantillas
personales, marca 7-36 %); el vecino que destaca encuentra 50-58 % de los plagios y marca 4-13 % de los sin plagio; en código corto, el vecino más cercano fue el par
de plagio en todos los casos de IR-Plag. Son avisos para revisar a mano, no evidencia.
"""
import argparse
import hashlib
import itertools
import math
import os
import re
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, AQUI)
from comun import escribir_csv, leer_csv, leer_texto, normalizar_linea, palabras, recorrer_entregas  # noqa: E402

IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp"}

# (muy alta, media, baja) por tipo; para código, versión "largo" y "corto" según el tamaño de la entrega más corta.
BANDAS = {
    "código (n-gramas)": {"largo": (0.55, 0.25, 0.10), "corto": (0.80, 0.60, 0.40), "corte": 300},
    "código (líneas)": {"largo": (0.50, 0.25, 0.10), "corto": (0.70, 0.50, 0.30), "corte": 30},
    "código (líneas raras)": {"largo": (0.40, 0.20, 0.10), "corto": (0.40, 0.20, 0.10), "corte": 0},
}
BANDA_GENERAL = (0.80, 0.25, 0.10)
CORTE_CODIGO_CORTO = 300  # n-gramas del aporte; por debajo, la revisión del vecino más cercano es obligatoria


def es_corto(tipo, base):
    b = BANDAS.get(tipo)
    return bool(b) and base < b["corte"]


def banda(v, tipo="", base=0):
    b = BANDAS.get(tipo)
    alta, media, baja = (b["corto"] if base < b["corte"] else b["largo"]) if b else BANDA_GENERAL
    return "muy alta" if v >= alta else "media" if v >= media else "baja" if v >= baja else "normal"


def simbolos(cod):
    sin_coment = re.sub(r"(//|#|--|%).*$", "", (cod or "").lower(), flags=re.M)
    return re.findall(r"[^\W_]+|[^\w\s]", sin_coment)


def cargar_aporte(carpeta, prefijo=""):
    datos = {}
    for d in sorted(os.listdir(carpeta)):
        ruta = os.path.join(carpeta, d)
        if not os.path.isdir(ruta):
            continue
        cod = leer_texto(os.path.join(ruta, "codigo.txt")) if os.path.exists(os.path.join(ruta, "codigo.txt")) else ""
        txt = leer_texto(os.path.join(ruta, "texto.txt")) if os.path.exists(os.path.join(ruta, "texto.txt")) else ""
        datos[prefijo + d] = {"codigo": cod or "", "palabras": palabras(txt or "")}
    return datos


def shingles(pal, n):
    return {" ".join(pal[i:i + n]) for i in range(len(pal) - n + 1)}


def huella_perceptual(ruta):
    try:
        from PIL import Image  # opcional
        with Image.open(ruta) as im:
            im = im.convert("L").resize((8, 8))
            px = list(im.getdata())
        prom = sum(px) / 64
        return sum(1 << i for i, v in enumerate(px) if v > prom)
    except Exception:
        return None


def pares_validos(ids, externos, grupo_de):
    for a, b in itertools.combinations(sorted(ids), 2):
        if a in externos and b in externos:
            continue
        if grupo_de.get(a) and grupo_de.get(a) == grupo_de.get(b):
            continue
        yield a, b


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("aporte")
    p.add_argument("salida")
    p.add_argument("--grupos")
    p.add_argument("--elementos")
    p.add_argument("--entregas")
    p.add_argument("--nivel", type=int, default=1)
    p.add_argument("--original")
    p.add_argument("--externos")
    p.add_argument("--palabras", type=int, default=6)
    p.add_argument("--min-palabras", type=int, default=50)
    p.add_argument("--rareza", type=int, help="máximo de entregas en que puede aparecer una línea rara")
    p.add_argument("--frecuencia-base", type=float, default=0.36,
                   help="una línea en más de esta fracción de las entregas es base común (por defecto 0.36)")
    p.add_argument("--min-bloque", type=int, default=3, help="líneas mínimas de un bloque de subgrupo (por defecto 3)")
    a = p.parse_args()

    datos = cargar_aporte(a.aporte)
    curso = set(datos)
    externos = set()
    if a.externos:
        ext = cargar_aporte(a.externos, "externo:")
        externos = set(ext)
        datos.update(ext)
    grupo_de = {}
    if a.grupos:
        for f in leer_csv(a.grupos):
            grupo_de[f["id"].strip()] = f["grupo"].strip()

    # Frecuencia de cada línea en el curso (las externas no cuentan para decidir qué es base).
    lineas_de = {i: {l for l in (normalizar_linea(x) for x in d["codigo"].splitlines()) if len(l) >= 8}
                 for i, d in datos.items()}
    df = {}
    for i in curso:
        for l in lineas_de[i]:
            df[l] = df.get(l, 0) + 1
    n = max(1, len(curso))
    tope_base = math.floor(a.frecuencia_base * n)  # más de esto = base común
    base = {l for l, f in df.items() if f > tope_base and f >= 4}
    limite_raras = a.rareza or max(4, math.ceil(0.15 * n)) - 1
    for i, d in datos.items():
        d["lineas"] = lineas_de[i] - base
        d["raras"] = {l for l in d["lineas"] if df.get(l, 0) <= limite_raras}
        cod_sin_base = "\n".join(x for x in d["codigo"].splitlines() if normalizar_linea(x) not in base)
        s = simbolos(cod_sin_base)
        d["ngramas"] = {" ".join(s[k:k + 5]) for k in range(len(s) - 4)}
    sh = {i: shingles(d["palabras"], a.palabras) for i, d in datos.items()}

    filas = []

    def agregar(x, y, tipo, cx, cy, minimo):
        base_par = min(len(cx), len(cy))
        if base_par < minimo:
            return
        c = len(cx & cy)
        if c:
            v = c / base_par
            filas.append([x, y, tipo, round(v, 3), c, base_par, banda(v, tipo, base_par),
                          "código corto" if es_corto(tipo, base_par) else ""])

    for x, y in pares_validos(datos, externos, grupo_de):
        agregar(x, y, "código (líneas)", datos[x]["lineas"], datos[y]["lineas"], 3)
        agregar(x, y, "código (líneas raras)", datos[x]["raras"], datos[y]["raras"], 3)
        agregar(x, y, "código (n-gramas)", datos[x]["ngramas"], datos[y]["ngramas"], 30)
        if min(len(datos[x]["palabras"]), len(datos[y]["palabras"])) >= a.min_palabras:
            agregar(x, y, "texto", sh[x], sh[y], 1)

    # Elementos propios clave: valores idénticos exclusivos del par.
    if a.elementos:
        valores = {}
        for f in leer_csv(a.elementos):
            valores.setdefault(f["id"].strip(), set()).add((f["elemento"].strip().lower(), f["valor"].strip().lower()))
        frec = {}
        for v in valores.values():
            for par in v:
                frec[par] = frec.get(par, 0) + 1
        for x, y in pares_validos(valores, externos, grupo_de):
            exclusivos = {e for e in valores[x] & valores[y] if frec[e] == 2}
            base_par = min(len(valores[x]), len(valores[y]))
            if exclusivos and base_par:
                v = len(exclusivos) / base_par
                filas.append([x, y, "elementos clave", round(v, 3), len(exclusivos), base_par, banda(v),
                              "; ".join(f"{e}={val}" for e, val in sorted(exclusivos))[:300]])

    # Imágenes: huella exacta y perceptual.
    if a.entregas:
        excluir = set()
        if a.original:
            for actual, _, archivos in os.walk(a.original):
                for nom in archivos:
                    if os.path.splitext(nom)[1].lower() in IMG_EXT:
                        with open(os.path.join(actual, nom), "rb") as fh:
                            excluir.add(hashlib.sha256(fh.read()).hexdigest())
        imgs = []
        for ident, _, rel, abs_ in recorrer_entregas(a.entregas, a.nivel):
            if os.path.splitext(rel)[1].lower() in IMG_EXT:
                with open(abs_, "rb") as fh:
                    h = hashlib.sha256(fh.read()).hexdigest()
                if h not in excluir:
                    imgs.append((ident, rel, h, huella_perceptual(abs_)))
        for (i1, r1, h1, p1), (i2, r2, h2, p2) in itertools.combinations(imgs, 2):
            if i1 == i2 or (grupo_de.get(i1) and grupo_de.get(i1) == grupo_de.get(i2)):
                continue
            if h1 == h2:
                filas.append([i1, i2, "imagen", 1.0, 1, 1, "muy alta", f"idénticas: {r1} = {r2}"])
            elif p1 is not None and p2 is not None and bin(p1 ^ p2).count("1") <= 5:
                filas.append([i1, i2, "imagen", 0.9, 1, 1, "muy alta", f"casi idénticas (perceptual): {r1} ~ {r2}"])

    # Atípicos por tipo, para recalibrar.
    for tipo in {f[2] for f in filas}:
        vals = sorted(f[3] for f in filas if f[2] == tipo)
        if len(vals) >= 8:
            q = statistics.quantiles(vals, n=4)
            corte = q[2] + 3 * (q[2] - q[0])
            for f in filas:
                if f[2] == tipo and f[3] > corte:
                    f[7] = ("atípico; " + f[7]).strip("; ")
    filas.sort(key=lambda f: (-f[3], f[2], f[0], f[1]))
    raiz = os.path.splitext(a.salida)[0]

    # Grupos de coincidencia: por tipo, componentes de 3 o más unidos por pares en banda muy alta.
    grupos = []
    for tipo in sorted({f[2] for f in filas}):
        vecinos = {}
        for f in filas:
            if f[2] == tipo and f[6] == "muy alta":
                vecinos.setdefault(f[0], set()).add(f[1])
                vecinos.setdefault(f[1], set()).add(f[0])
        vistos = set()
        for nodo in vecinos:
            if nodo in vistos:
                continue
            pila, comp = [nodo], set()
            while pila:
                m = pila.pop()
                if m not in comp:
                    comp.add(m)
                    pila.extend(vecinos[m] - comp)
            vistos |= comp
            if len(comp) >= 3:
                grupos.append((tipo, sorted(comp)))
    escribir_csv(raiz + "_grupos_coincidencia.csv", ["grupo", "tipo", "integrantes"],
                 [[k + 1, t, ", ".join(g)] for k, (t, g) in enumerate(grupos)])

    # Bloques de subgrupo: líneas en 3 o más entregas que no son base común.
    por_conjunto = {}
    for l, f in df.items():
        if 3 <= f and l not in base:
            ids = tuple(sorted(i for i in curso if l in lineas_de[i]))
            if len({grupo_de.get(i) or i for i in ids}) >= 3:  # no cuenta si es un solo grupo de trabajo
                por_conjunto.setdefault(ids, []).append(l)
    bloques = sorted(((ids, ls) for ids, ls in por_conjunto.items() if len(ls) >= a.min_bloque),
                     key=lambda b: (-len(b[1]), -len(b[0]), b[0]))
    escribir_csv(raiz + "_bloques_subgrupo.csv", ["bloque", "integrantes", "entregas", "lineas_compartidas", "ejemplo"],
                 [[k + 1, ", ".join(ids), len(ids), len(ls), sorted(ls, key=len, reverse=True)[0][:150]]
                  for k, (ids, ls) in enumerate(bloques)])

    # Vecino más cercano de cada estudiante del curso, por tipo de código y texto.
    filas_vec = []
    for tipo in ("código (n-gramas)", "código (líneas)", "código (líneas raras)", "texto"):
        valores = {}
        for f in filas:
            if f[2] == tipo:
                valores.setdefault(f[0], []).append((f[3], f[1], f[5]))
                valores.setdefault(f[1], []).append((f[3], f[0], f[5]))
        for i in sorted(curso):
            vals = sorted(valores.get(i, []), reverse=True)
            if not vals:
                continue
            top, vec, base_par = vals[0]
            resto = [v for v, _, _ in vals[1:]]
            n_otros = max(0, len(curso) - 1 - len(vals))  # pares sin coincidencia cuentan como 0
            resto += [0.0] * n_otros
            destaca = False
            if tipo in ("código (n-gramas)", "texto") and len(resto) >= 4 and top >= 0.4:
                q = statistics.quantiles(resto, n=4)
                destaca = top >= q[2] + 3 * (q[2] - q[0])
            corto = tipo.startswith("código") and len(datos[i]["ngramas"]) < CORTE_CODIGO_CORTO
            filas_vec.append([i, vec, tipo, top, banda(top, tipo, base_par), "sí" if destaca else "",
                              "sí" if corto else ""])
    escribir_csv(raiz + "_vecinos.csv", ["id", "vecino", "tipo", "coincidencia", "banda", "destaca", "corto"], filas_vec)

    # Qué pares revisar según el modo. "siempre" = en los dos modos; "reforzado" = solo en modo reforzado.
    siempre, reforzado = set(), set()
    for f in filas:
        par = tuple(sorted(f[:2]))
        if f[6] == "muy alta":
            siempre.add(par)
        elif f[6] == "media":
            reforzado.add(par)
    for i, vec, tipo, top, bnd, destaca, corto in filas_vec:
        if bnd in ("muy alta", "media") or destaca or corto:
            siempre.add(tuple(sorted((i, vec))))
    mejor = {}
    for f in filas:
        for x, y in ((f[0], f[1]), (f[1], f[0])):
            mejor.setdefault(x, {})
            mejor[x][y] = max(mejor[x].get(y, 0.0), f[3])
    for x in curso:
        for y, _ in sorted(mejor.get(x, {}).items(), key=lambda z: (-z[1], z[0]))[:3]:
            reforzado.add(tuple(sorted((x, y))))
    reforzado -= siempre
    for f in filas:
        par = tuple(sorted(f[:2]))
        f.append("siempre" if par in siempre else "reforzado" if par in reforzado else "")
    escribir_csv(a.salida, ["id_a", "id_b", "tipo", "coincidencia", "compartidos", "base", "banda", "notas", "revisar"], filas)

    resumen = {b: sum(1 for f in filas if f[6] == b) for b in ("muy alta", "media", "baja", "normal")}
    cortos = sum(1 for i in curso if datos[i]["codigo"] and len(datos[i]["ngramas"]) < CORTE_CODIGO_CORTO)
    destacan = len({f[0] for f in filas_vec if f[5]})
    print(f"{len(curso)} entregas del curso, {len(externos)} externas; {len(filas)} pares con coincidencia: {resumen}; "
          f"grupos de coincidencia: {len(grupos)}; bloques de subgrupo: {len(bloques)}; "
          f"estudiantes cuyo vecino destaca: {destacan}; con código corto: {cortos}. "
          f"Pares a revisar: modo normal {len(siempre)}; modo reforzado {len(siempre) + len(reforzado)}.")


if __name__ == "__main__":
    main()
