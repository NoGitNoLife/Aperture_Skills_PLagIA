"""Encuentra las ediciones manuales del calificador comparando una planilla con su respaldo generado.

Uso:
  python scripts/comparar_versiones.py <versiones/notas_vNN_generada.xlsx> <notas_vNN.xlsx> [--salida cambios.csv]

Compara celda por celda (fórmulas como texto) en todas las hojas, incluidas
hojas agregadas o quitadas. Cada diferencia es una edición manual que debe
conservarse en la versión siguiente o, si choca con un resultado nuevo,
preguntarse al calificador.
"""
import argparse
import os
import re
import sys

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import escribir_csv  # noqa: E402

from openpyxl import load_workbook


def normal(v):
    """Quita las comillas que Excel o LibreOffice agregan o quitan en nombres de hoja simples."""
    if isinstance(v, str) and v.startswith("="):
        return re.sub(r"'([^'\s!]+)'!", r"\1!", v)
    return v


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("generada")
    p.add_argument("actual")
    p.add_argument("--salida")
    a = p.parse_args()
    g, n = load_workbook(a.generada), load_workbook(a.actual)
    cambios = []
    for h in sorted(set(g.sheetnames) | set(n.sheetnames)):
        if h not in n.sheetnames:
            cambios.append([h, "", "hoja eliminada", ""])
            continue
        if h not in g.sheetnames:
            cambios.append([h, "", "", "hoja agregada"])
            continue
        wg, wn = g[h], n[h]
        filas = max(wg.max_row, wn.max_row)
        cols = max(wg.max_column, wn.max_column)
        for r in range(1, filas + 1):
            for c in range(1, cols + 1):
                vg, vn = normal(wg.cell(r, c).value), normal(wn.cell(r, c).value)
                if vg != vn and not (vg in (None, "") and vn in (None, "")):
                    cambios.append([h, wn.cell(r, c).coordinate, "" if vg is None else vg, "" if vn is None else vn])
    if a.salida:
        escribir_csv(a.salida, ["hoja", "celda", "valor_generado", "valor_actual"], cambios)
    for c in cambios[:50]:
        print(f"{c[0]}!{c[1]}: {c[2]!r} -> {c[3]!r}")
    print(f"{len(cambios)} ediciones manuales encontradas.")


if __name__ == "__main__":
    main()
