"""Verifica la planilla de notas con un cálculo independiente.

Uso:
  python scripts/verificar_planilla.py <notas_vNN.xlsx> [--inventario inventario.csv]
         [--otra OTRA.xlsx|OTRA.csv] [--idioma es|en]

Comprueba:
  - que existan las hojas y columnas de la estructura del producto;
  - que cada marca sea un número entre 0 y 1 y cada peso sea positivo;
  - que las columnas de nota tengan fórmulas (no valores pegados);
  - que no haya errores de fórmula (#REF!, #DIV/0!, etc.) en ninguna hoja;
  - cada nota final contra un cálculo hecho aquí, fuera de la planilla, con
    los pesos de la hoja de criterios y la escala (requiere la planilla
    recalculada; si no tiene valores calculados, lo indica);
  - IDs repetidos, y frente al inventario: estudiantes que faltan o sobran;
  - que haya comentario cuando algo no está completo o hay penalización;
  - con --otra: que otro archivo de salida dé las mismas notas finales.
Sale con código 1 si encuentra problemas.
"""
import argparse
import math
import os
import sys

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import leer_csv  # noqa: E402

from openpyxl import load_workbook

HOJAS = {"es": ("Notas", "Criterios", "Escala"), "en": ("Grades", "Criteria", "Scale")}
COLS = {"es": ("Nota criterios", "Penalización", "Nota final", "Estado", "Comentario"),
        "en": ("Criteria grade", "Penalty", "Final grade", "Status", "Comment")}
ERRORES = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!", "Err:")


def redondear(x, d, modo):
    f = 10 ** d
    if modo == "truncar":
        return math.floor(x * f + 1e-9) / f
    return math.floor(x * f + 0.5 + 1e-9) / f  # como ROUND de Excel para valores positivos


def notas_de(ruta, idioma):
    if ruta.lower().endswith(".csv"):
        return {f["id"].strip(): float(f["nota"].replace(",", ".")) for f in leer_csv(ruta)}
    wb = load_workbook(ruta, data_only=True)
    ws = wb[HOJAS[idioma][0]]
    enc = [c.value for c in ws[1]]
    i = enc.index(COLS[idioma][2])
    return {str(r[0]).strip(): r[i] for r in ws.iter_rows(min_row=3, values_only=True) if r[0] is not None}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("planilla")
    p.add_argument("--inventario")
    p.add_argument("--otra")
    p.add_argument("--idioma", choices=["es", "en"], default="es")
    a = p.parse_args()
    H, C = HOJAS[a.idioma], COLS[a.idioma]
    problemas, avisos = [], []

    wf = load_workbook(a.planilla)
    wv = load_workbook(a.planilla, data_only=True)
    for h in H:
        if h not in wf.sheetnames:
            sys.exit(f"Falta la hoja {h}.")
    for ws in wv.worksheets:
        for fila in ws.iter_rows():
            for c in fila:
                if isinstance(c.value, str) and c.value.startswith(ERRORES):
                    problemas.append(f"Error de fórmula en {ws.title}!{c.coordinate}: {c.value}")

    esc = {r[0]: r[1] for r in wv[H[2]].iter_rows(min_row=2, values_only=True) if r[0]}
    vals = list(esc.values())
    try:
        minimo, maximo, aprob, dec = float(vals[0]), float(vals[1]), float(vals[2]), int(vals[3])
    except (IndexError, TypeError, ValueError):
        sys.exit("La hoja de escala no tiene mínimo, máximo, aprobación y decimales válidos.")
    modo = str(vals[4]) if len(vals) > 4 else "normal"

    pesos = {}
    for r in wv[H[1]].iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        if not isinstance(r[2], (int, float)) or r[2] <= 0:
            problemas.append(f"Peso no válido para el criterio {r[0]}: {r[2]!r}")
        else:
            pesos[str(r[0]).strip()] = float(r[2])

    nf, nv = wf[H[0]], wv[H[0]]
    enc = [c.value for c in nf[1]]
    for col in ("ID", *C):
        if col not in enc:
            sys.exit(f"Falta la columna {col} en la hoja {H[0]}.")
    i_nc, i_pen, i_nf, i_est, i_com = (enc.index(c) for c in C)
    crit_cols = enc[2:i_nc]
    if set(crit_cols) != set(pesos):
        problemas.append(f"Los criterios de {H[0]} y {H[1]} no coinciden: {sorted(set(crit_cols) ^ set(pesos))}")

    sin_valores, vistos = 0, {}
    for (rf, rv) in zip(nf.iter_rows(min_row=3), nv.iter_rows(min_row=3, values_only=True)):
        ident = rv[0]
        if ident is None:
            continue
        ident = str(ident).strip()
        fila = rf[0].row
        vistos[ident] = vistos.get(ident, 0) + 1
        for j in (i_nc, i_nf, i_est):
            if not (isinstance(rf[j].value, str) and rf[j].value.startswith("=")):
                problemas.append(f"{ident} (fila {fila}): la columna {enc[j]} no tiene fórmula")
        fracs, incompleto = [], False
        for j, nombre in enumerate(crit_cols, start=2):
            v = rv[j]
            if not isinstance(v, (int, float)) or not 0 <= v <= 1:
                problemas.append(f"{ident}: marca no válida en {nombre}: {v!r} (debe ser 0 a 1)")
                v = 0
            incompleto |= v < 1
            fracs.append((nombre, float(v)))
        pen = rv[i_pen] if isinstance(rv[i_pen], (int, float)) else 0
        if (incompleto or pen > 0) and not (rv[i_com] or "").strip():
            problemas.append(f"{ident}: falta el comentario (hay puntos incompletos o penalización)")
        tot = sum(pesos.get(n, 0) for n, _ in fracs)
        if not tot:
            continue
        nc = minimo + (maximo - minimo) * sum(f * pesos.get(n, 0) for n, f in fracs) / tot
        esperado = min(maximo, max(minimo, redondear(nc - pen, dec, modo)))
        obtenido = rv[i_nf]
        if obtenido is None:
            sin_valores += 1
        elif not isinstance(obtenido, (int, float)) or abs(obtenido - esperado) > 1e-6:
            problemas.append(f"{ident}: nota final {obtenido!r} y cálculo independiente {esperado}")
        estado, formula = rv[i_est], rf[i_est].value
        if estado is not None and isinstance(formula, str) and formula.count('"') >= 2:
            texto_aprobado = formula.split('"')[1]
            if (esperado >= aprob) != (estado == texto_aprobado):
                problemas.append(f"{ident}: el estado {estado!r} no corresponde a la nota {esperado}")

    for ident, n in vistos.items():
        if n > 1:
            problemas.append(f"ID repetido: {ident} ({n} veces)")
    if sin_valores:
        avisos.append(f"{sin_valores} notas sin valor calculado: recalcular la planilla y volver a verificar.")
    if a.inventario:
        inv = {f["id"].strip() for f in leer_csv(a.inventario)}
        if inv - set(vistos):
            problemas.append("Faltan en la planilla: " + ", ".join(sorted(inv - set(vistos))))
        if set(vistos) - inv:
            problemas.append("Sobran en la planilla (no están en el inventario): " + ", ".join(sorted(set(vistos) - inv)))
    if a.otra:
        mias, otras = notas_de(a.planilla, a.idioma), notas_de(a.otra, a.idioma)
        for ident in sorted(set(mias) | set(otras)):
            x, y = mias.get(ident), otras.get(ident)
            if x is None or y is None or abs(float(x) - float(y)) > 1e-6:
                problemas.append(f"{ident}: nota distinta entre archivos ({x!r} y {y!r})")

    for t in avisos:
        print("AVISO  " + t)
    for t in problemas:
        print("ERROR  " + t)
    if problemas or avisos:
        print(f"Verificación no superada: {len(problemas)} errores, {len(avisos)} avisos.")
        sys.exit(1)
    print(f"Verificación superada: {len(vistos)} estudiantes, {len(pesos)} criterios.")


if __name__ == "__main__":
    main()
