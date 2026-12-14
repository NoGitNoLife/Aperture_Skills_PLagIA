"""Consistencia entre corridas de calificacion-trabajos (benchmark "soft"): compara las planillas de notas de varias corridas.

Uso:
  python consistencia_calificacion.py --maximo 5 corrida1/notas_v01.xlsx corrida2/notas_v01.xlsx corrida3/notas_v01.xlsx
         [--salida consistencia_calificacion.md]

Lee la hoja "Notas" (o "Grades") que crea scripts/crear_planilla.py: columna ID, una columna por criterio y "Nota final".
Las fórmulas deben estar recalculadas (la skill lo hace en su verificación); si una nota no tiene valor calculado,
ese estudiante se cuenta como "sin valor" y se avisa.
Mide: diferencia máxima de nota por estudiante, porcentaje dentro de ±0.1 y ±0.3 (en escala 0-5; se ajusta a la escala),
coincidencia del estado aprobado / no aprobado, criterios de la rúbrica en cada corrida y diferencia por criterio cuando coinciden.
"""
import argparse
import os
import statistics
import sys

sys.dont_write_bytecode = True


def leer_planilla(ruta):
    from openpyxl import load_workbook
    wb = load_workbook(ruta, data_only=True, read_only=True)
    ws = next((wb[n] for n in wb.sheetnames if n.lower() in ("notas", "grades")), wb.worksheets[0])
    filas = [list(r) for r in ws.iter_rows(values_only=True)]
    enc = [str(c or "").strip() for c in filas[0]]
    low = [e.lower() for e in enc]
    i_id = low.index("id")
    i_final = next(i for i, e in enumerate(low) if e in ("nota final", "final grade"))
    i_estado = next((i for i, e in enumerate(low) if e in ("estado", "status")), None)
    fijas = {"id", "nombre", "name", "nota criterios", "criteria grade", "penalización", "penalty", "nota final",
             "final grade", "estado", "status", "comentario", "comment"}
    criterios = [(i, enc[i]) for i, e in enumerate(low) if e and e not in fijas]
    datos = {}
    for f in filas[2:]:  # la fila 2 tiene los pesos
        if not f or f[i_id] in (None, ""):
            continue
        nota = f[i_final]
        datos[str(f[i_id]).strip()] = {
            "nota": float(nota) if isinstance(nota, (int, float)) else None,
            "estado": str(f[i_estado]).strip().lower() if i_estado is not None and f[i_estado] is not None else "",
            "criterios": {n: f[i] for i, n in criterios if isinstance(f[i], (int, float))}}
    return datos, [n for _, n in criterios]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("planillas", nargs="+")
    p.add_argument("--maximo", type=float, required=True, help="nota máxima de la escala (por ejemplo 5 o 100)")
    p.add_argument("--salida")
    a = p.parse_args()
    if len(a.planillas) < 2:
        sys.exit("Hacen falta al menos dos planillas.")
    esc = a.maximo / 5.0
    corr = [leer_planilla(r) for r in a.planillas]
    ids = sorted(set.intersection(*[set(d) for d, _ in corr]))
    L = ["# Consistencia de la calificación entre corridas", "", f"Planillas: {len(corr)}. Estudiantes en todas: {len(ids)}.", ""]
    for k, (_, crit) in enumerate(corr, 1):
        L.append(f"- Corrida {k}: {len(crit)} criterios: {', '.join(crit)}")
    mismos = all(set(c) == set(corr[0][1]) for _, c in corr)
    L += ["", f"- Rúbrica idéntica en todas las corridas: {'sí' if mismos else 'no'}.", ""]
    difs, sin_valor, estados_iguales = [], 0, 0
    filas = []
    for i in ids:
        notas = [d[i]["nota"] for d, _ in corr]
        if any(n is None for n in notas):
            sin_valor += 1
            continue
        d = max(notas) - min(notas)
        difs.append(d)
        estados_iguales += len({d_[i]["estado"] for d_, _ in corr}) == 1
        filas.append((d, i, notas))
    if difs:
        L += [f"- Diferencia máxima de nota por estudiante: media {statistics.mean(difs):.3f}, mediana {statistics.median(difs):.3f}, máximo {max(difs):.3f}.",
              f"- Dentro de ±{0.1 * esc:g}: {sum(x <= 0.1 * esc + 1e-9 for x in difs)}/{len(difs)}; dentro de ±{0.3 * esc:g}: {sum(x <= 0.3 * esc + 1e-9 for x in difs)}/{len(difs)}.",
              f"- Mismo estado (aprobado / no aprobado) en todas: {estados_iguales}/{len(difs)}.",
              f"- Sin valor calculado (recalcular la planilla): {sin_valor}.", ""]
    if mismos:
        L += ["## Diferencia por criterio (media de la diferencia máxima)", ""]
        for c in corr[0][1]:
            v = [max(x) - min(x) for x in ([d[i]["criterios"].get(c) for d, _ in corr] for i in ids) if None not in x]
            if v:
                L.append(f"- {c}: {statistics.mean(v):.3f} ({len(v)} estudiantes)")
        L.append("")
    L += ["## Estudiantes con más diferencia", "", "| ID | Notas | Diferencia |", "|---|---|---|"]
    for d, i, notas in sorted(filas, reverse=True)[:15]:
        L.append(f"| {i} | {', '.join(f'{n:g}' for n in notas)} | {d:.3f} |")
    texto = "\n".join(L) + "\n"
    if a.salida:
        if os.path.exists(a.salida):
            sys.exit(f"Ya existe {a.salida}; no se sobrescribe.")
        with open(a.salida, "w", encoding="utf-8") as fh:
            fh.write(texto)
    print(texto)


if __name__ == "__main__":
    main()
