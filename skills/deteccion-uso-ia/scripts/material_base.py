"""Separa el material base común del aporte de cada estudiante, por líneas.

Uso:
  python scripts/material_base.py <carpeta_contenido> <carpeta_salida>
         [--original CARPETA] [--frecuencia-base 0.36] [--minimo 4] [--subgrupo 3] [--similitud 0.6]

<carpeta_contenido>: una subcarpeta por estudiante o grupo con el contenido
ya extraído como texto (por ejemplo resultados/preparacion/contenido/<id>/).
--original: carpeta con el material original del docente, también como texto.

Una línea (normalizada: sin espacios sobrantes y en minúsculas) es base común
si está en el material original o si aparece en MÁS del 36 % de las entregas
(--frecuencia-base) y en al menos --minimo entregas. La base es lo que tiene buena
parte del curso: las excepciones son quienes no la tienen.

Una línea que comparte un subgrupo (--subgrupo o más entregas, pero sin pasar el 36 %)
y que no está en el original NO es base: se deja en el aporte de cada uno, con
tipo "subgrupo", y se lista para revisarla a mano (puede ser una indicación verbal,
un recurso que circuló o un plagio en grupo). Una línea propia parecida a una
línea de base (similitud de secuencia > --similitud) se marca como variante.
Los valores son orientativos y se recalibran en cada trabajo.

Salidas en <carpeta_salida>:
  material_base_lineas.csv  líneas comunes o de subgrupo, su frecuencia y su origen:
                            "original" y "frecuencia" son base y se quitan del aporte;
                            "subgrupo" se queda en el aporte y se revisa a mano.
  aporte_lineas/<id>.csv    líneas propias de cada uno: nueva, variante o subgrupo.
"""
import argparse
import difflib
import math
import os
import sys

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import escribir_csv, leer_texto, normalizar_linea  # noqa: E402


def lineas_de_carpeta(carpeta):
    lineas = []
    for actual, carpetas, archivos in os.walk(carpeta):
        carpetas.sort()
        for nombre in sorted(archivos):
            t = leer_texto(os.path.join(actual, nombre))
            if t is None:
                continue
            for linea in t.splitlines():
                n = normalizar_linea(linea)
                if n:
                    lineas.append(n)
    return lineas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("contenido")
    p.add_argument("salida")
    p.add_argument("--original")
    p.add_argument("--frecuencia-base", type=float, default=0.36,
                   help="fracción de entregas que hay que SUPERAR para ser base común (por defecto 0.36)")
    p.add_argument("--minimo", type=int, default=4)
    p.add_argument("--subgrupo", type=int, default=3,
                   help="entregas mínimas para listar una línea compartida como de subgrupo (por defecto 3)")
    p.add_argument("--similitud", type=float, default=0.6)
    a = p.parse_args()

    ids = sorted(d for d in os.listdir(a.contenido) if os.path.isdir(os.path.join(a.contenido, d)))
    if not ids:
        sys.exit("No hay subcarpetas por estudiante en " + a.contenido)
    por_id = {i: lineas_de_carpeta(os.path.join(a.contenido, i)) for i in ids}
    original = set(lineas_de_carpeta(a.original)) if a.original else set()

    frecuencia = {}
    for i in ids:
        for linea in set(por_id[i]):
            frecuencia[linea] = frecuencia.get(linea, 0) + 1
    umbral = max(a.minimo, math.floor(a.frecuencia_base * len(ids)) + 1)
    comunes, subgrupo = {}, {}
    for linea, f in frecuencia.items():
        if linea in original:
            comunes[linea] = "original"
        elif f >= umbral:
            comunes[linea] = "frecuencia"
        elif f >= a.subgrupo:
            subgrupo[linea] = "subgrupo"

    escribir_csv(os.path.join(a.salida, "material_base_lineas.csv"), ["linea", "entregas", "origen"],
                 sorted(([l, frecuencia.get(l, 0), o] for l, o in list(comunes.items()) + list(subgrupo.items())),
                        key=lambda r: (r[2] == "subgrupo", -r[1], r[0])))

    lista_comunes = list(comunes)
    for i in ids:
        filas = []
        for linea in por_id[i]:
            if linea in comunes:
                continue
            if linea in subgrupo:
                filas.append([linea, "subgrupo", "", frecuencia[linea]])
                continue
            mejor, ratio = "", 0.0
            for c in lista_comunes:
                m = difflib.SequenceMatcher(None, linea, c, autojunk=False)
                if m.real_quick_ratio() <= max(ratio, a.similitud) or m.quick_ratio() <= max(ratio, a.similitud):
                    continue
                r = m.ratio()
                if r > ratio:
                    mejor, ratio = c, r
            if ratio > a.similitud:
                filas.append([linea, "variante", mejor, round(ratio, 3)])
            else:
                filas.append([linea, "nueva", "", ""])
        escribir_csv(os.path.join(a.salida, "aporte_lineas", i + ".csv"), ["linea", "tipo", "similar_a", "similitud"], filas)

    por_frec = sum(1 for o in comunes.values() if o == "frecuencia")
    print(f"{len(ids)} entregas; base por frecuencia: {umbral} entregas o más; líneas de base: {len(comunes)} "
          f"({len(comunes) - por_frec} del original, {por_frec} por frecuencia, revisar a mano); "
          f"líneas de subgrupo ({a.subgrupo} a {umbral - 1} entregas, quedan en el aporte): {len(subgrupo)}: revisar a mano.")


if __name__ == "__main__":
    main()
