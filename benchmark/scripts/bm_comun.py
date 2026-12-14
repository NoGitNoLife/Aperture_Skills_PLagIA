"""Funciones comunes de los scripts del benchmark (solo biblioteca estándar).

No se usa desde las skills: es del benchmark. Los datos de los sets se leen
como texto y nunca se ejecutan.
"""
import csv
import json
import math
import os
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
csv.field_size_limit(10 ** 9)

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_BENCH = os.path.dirname(AQUI)  # benchmark/


def leer_config(ruta=None):
    ruta = ruta or os.path.join(RAIZ_BENCH, "config_benchmark.json")
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def leer_csv(ruta, sep=None):
    """Lee un CSV detectando el separador (',' o ';') y el BOM."""
    with open(ruta, encoding="utf-8-sig", newline="") as fh:
        muestra = fh.read(4096)
        fh.seek(0)
        if sep is None:
            primera = muestra.splitlines()[0] if muestra else ""
            sep = ";" if primera.count(";") >= primera.count(",") else ","
        return list(csv.DictReader(fh, delimiter=sep))


def escribir_csv(ruta, encabezados, filas):
    """UTF-8 con BOM y ';', como el producto, para que Excel en español lo abra bien."""
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with open(ruta, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(encabezados)
        for f in filas:
            w.writerow([f.get(k, "") for k in encabezados] if isinstance(f, dict) else f)


def siguiente_version(carpeta, base, ext):
    """Devuelve la ruta base_vNN.ext que aún no existe (nunca sobrescribe)."""
    os.makedirs(carpeta, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(carpeta, f"{base}_v{n:02d}.{ext}")):
        n += 1
    return os.path.join(carpeta, f"{base}_v{n:02d}.{ext}"), n


def sin_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower().strip()


# Niveles de IA (ordinal) y clasificaciones de plagio, en español e inglés.
NIVELES_IA = ["ninguno", "bajo", "medio", "alto", "muy alto"]


def nivel_ia(v):
    t = sin_acentos(v)
    if not t or t in {"ninguno", "ninguna", "none", "sin indicios", "no", "-", "n/a", "na", "nulo"}:
        return 0
    if "muy alto" in t or "very high" in t or "casi seguro" in t:
        return 4
    if "alto" in t or "high" in t:
        return 3
    if "medio" in t or "media" in t or "medium" in t or "moderate" in t:
        return 2
    if "bajo" in t or "low" in t:
        return 1
    return None  # no reconocido


CLASES_PLAGIO = ["ausente", "descartada", "posible", "fuerte"]


def clase_plagio(v):
    t = sin_acentos(v)
    if not t:
        return 0
    if "fuerte" in t or "strong" in t or "demostrad" in t or "confirmad" in t:
        return 3
    if "posible" in t or "possible" in t or "sospech" in t or "probable" in t:
        return 2
    if "descart" in t or "dismiss" in t or "discard" in t or "ruled out" in t or "no plagio" in t:
        return 1
    return None


def papel(v):
    t = sin_acentos(v)
    if "origen" in t or "source" in t or "origin" in t:
        return "origen"
    if "receptor" in t or "recipient" in t or "copi" in t:
        return "receptor"
    return "indeterminado"


IDS = re.compile(r"\bE\d{3}\b")


def ids_en(texto):
    return IDS.findall(texto or "")


def palabras(texto):
    return re.findall(r"\w+", (texto or "").lower())


def shingles(texto, n=6):
    w = palabras(texto)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def solape(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def wilson(exitos, n, z=1.96):
    """Intervalo de confianza del 95 % para una proporción (Wilson)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = exitos / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centro - margen), min(1.0, centro + margen))


def fleiss_kappa(tablas):
    """tablas: lista de listas con la cantidad de corridas que asignó cada categoría a un ítem.
    Todos los ítems deben tener el mismo número de corridas."""
    tablas = [t for t in tablas if sum(t) > 1]
    if not tablas:
        return float("nan")
    n = sum(tablas[0])
    if any(sum(t) != n for t in tablas):
        return float("nan")
    N, k = len(tablas), len(tablas[0])
    p_j = [sum(t[j] for t in tablas) / (N * n) for j in range(k)]
    P_i = [(sum(x * x for x in t) - n) / (n * (n - 1)) for t in tablas]
    P_bar = sum(P_i) / N
    P_e = sum(p * p for p in p_j)
    if P_e >= 1:
        return 1.0
    return (P_bar - P_e) / (1 - P_e)


def pct(x):
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f} %"


def fmt_ic(e, n):
    if n == 0:
        return "sin casos"
    lo, hi = wilson(e, n)
    return f"{pct(e / n)} ({e}/{n}; IC95 {pct(lo)}–{pct(hi)})"
