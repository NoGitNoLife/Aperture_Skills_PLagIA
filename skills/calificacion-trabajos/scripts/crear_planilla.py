"""Crea la planilla de notas con fórmulas a partir de CSV, con la estructura fija del producto.

Uso:
  python scripts/crear_planilla.py --criterios criterios.csv --marcas marcas.csv
         --minimo 0 --maximo 5 --aprobacion 3 --decimales 1 [--redondeo normal|truncar]
         [--integridad integridad.csv] [--pendientes pendientes.csv]
         [--idioma es|en] --salida resultados/calificacion/notas_v01.xlsx

criterios.csv: criterio;descripcion;peso;niveles
marcas.csv:    id;nombre;<una columna por criterio, con la fracción lograda 0 a 1>;penalizacion;comentario
               (penalizacion en puntos de la escala; vacía = 0)
integridad.csv y pendientes.csv: cualquier tabla con encabezados; se copian tal cual.

No sobrescribe: si la salida ya existe, se detiene. Guarda además el respaldo
intacto en versiones/<nombre>_generada.xlsx junto a la salida.
Después se recalcula con la herramienta de hojas de cálculo del entorno y se
ejecuta verificar_planilla.py.
"""
import argparse
import os
import shutil
import sys

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import leer_csv  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

TEXTOS = {
    "es": {"notas": "Notas", "criterios": "Criterios", "escala": "Escala", "integridad": "Integridad",
           "pendientes": "Pendientes", "id": "ID", "nombre": "Nombre", "peso": "Peso",
           "nota_criterios": "Nota criterios", "penalizacion": "Penalización", "nota_final": "Nota final",
           "estado": "Estado", "comentario": "Comentario", "aprobado": "Aprobado", "no_aprobado": "No aprobado",
           "parametro": "Parámetro", "valor": "Valor", "minimo": "Mínimo", "maximo": "Máximo",
           "aprobacion": "Aprobación", "decimales": "Decimales", "redondeo": "Redondeo",
           "criterio": "Criterio", "descripcion": "Descripción", "niveles": "Niveles"},
    "en": {"notas": "Grades", "criterios": "Criteria", "escala": "Scale", "integridad": "Integrity",
           "pendientes": "Pending", "id": "ID", "nombre": "Name", "peso": "Weight",
           "nota_criterios": "Criteria grade", "penalizacion": "Penalty", "nota_final": "Final grade",
           "estado": "Status", "comentario": "Comment", "aprobado": "Pass", "no_aprobado": "Fail",
           "parametro": "Parameter", "valor": "Value", "minimo": "Minimum", "maximo": "Maximum",
           "aprobacion": "Passing grade", "decimales": "Decimals", "redondeo": "Rounding",
           "criterio": "Criterion", "descripcion": "Description", "niveles": "Levels"},
}
NEGRITA = Font(bold=True)
GRIS = PatternFill("solid", fgColor="DDDDDD")


def numero(v, campo):
    v = (v or "").strip().replace(",", ".")
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        sys.exit(f"Valor no numérico en {campo}: {v!r}")


def copiar_tabla(ws, filas):
    if not filas:
        return
    enc = list(filas[0].keys())
    ws.append(enc)
    for c in ws[1]:
        c.font = NEGRITA
    for f in filas:
        ws.append([f.get(k, "") for k in enc])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--criterios", required=True)
    p.add_argument("--marcas", required=True)
    p.add_argument("--minimo", type=float, required=True)
    p.add_argument("--maximo", type=float, required=True)
    p.add_argument("--aprobacion", type=float, required=True)
    p.add_argument("--decimales", type=int, required=True)
    p.add_argument("--redondeo", choices=["normal", "truncar"], default="normal")
    p.add_argument("--integridad")
    p.add_argument("--pendientes")
    p.add_argument("--idioma", choices=["es", "en"], default="es")
    p.add_argument("--salida", required=True)
    a = p.parse_args()
    T = TEXTOS[a.idioma]

    if os.path.exists(a.salida):
        sys.exit(f"{a.salida} ya existe: cada generación es una versión nueva (usar el siguiente vNN).")
    criterios = leer_csv(a.criterios)
    marcas = leer_csv(a.marcas)
    nombres = [c["criterio"].strip() for c in criterios]
    if len(set(nombres)) != len(nombres):
        sys.exit("Hay criterios repetidos.")
    faltan = [n for n in nombres if marcas and n not in marcas[0]]
    if faltan:
        sys.exit("marcas.csv no tiene columna para: " + ", ".join(faltan))

    wb = Workbook()
    notas = wb.active
    notas.title = T["notas"]
    crit = wb.create_sheet(T["criterios"])
    esc = wb.create_sheet(T["escala"])

    esc.append([T["parametro"], T["valor"]])
    for fila in ([T["minimo"], a.minimo], [T["maximo"], a.maximo], [T["aprobacion"], a.aprobacion],
                 [T["decimales"], a.decimales], [T["redondeo"], a.redondeo]):
        esc.append(fila)
    crit.append([T["criterio"], T["descripcion"], T["peso"], T["niveles"]])
    for c in criterios:
        crit.append([c["criterio"].strip(), c.get("descripcion", ""), numero(c["peso"], "peso de " + c["criterio"]),
                     c.get("niveles", "")])

    k = len(nombres)
    c_ini, c_fin = 3, 2 + k
    L = get_column_letter
    col_nc, col_pen, col_nf, col_est, col_com = (L(c_fin + i) for i in range(1, 6))
    E = f"{T['escala']}!"  # nombres de hoja sin espacios: sin comillas, como los guarda Excel
    notas.append([T["id"], T["nombre"], *nombres, T["nota_criterios"], T["penalizacion"], T["nota_final"],
                  T["estado"], T["comentario"]])
    notas.append([T["peso"], ""] + [f"={T['criterios']}!C{2 + i}" for i in range(k)] + ["", "", "", "", ""])
    rango_peso = f"{L(c_ini)}$2:{L(c_fin)}$2"
    red = "ROUND" if a.redondeo == "normal" else "ROUNDDOWN"
    for r, m in enumerate(marcas, start=3):
        fracs = [numero(m.get(n), f"{m.get('id')} / {n}") for n in nombres]
        pen = numero(m.get("penalizacion"), f"{m.get('id')} / penalizacion")
        notas.append([m["id"].strip(), m.get("nombre", ""), *fracs,
                      f"={E}$B$2+({E}$B$3-{E}$B$2)*SUMPRODUCT({L(c_ini)}{r}:{L(c_fin)}{r},{rango_peso})/SUM({rango_peso})",
                      pen,
                      f"=MIN({E}$B$3,MAX({E}$B$2,{red}({col_nc}{r}-N({col_pen}{r}),{E}$B$5)))",
                      f'=IF({col_nf}{r}>={E}$B$4,"{T["aprobado"]}","{T["no_aprobado"]}")',
                      m.get("comentario", "")])
    for ws in (notas, crit, esc):
        for c in ws[1]:
            c.font = NEGRITA
    for c in notas[2]:
        c.fill = GRIS
    notas.freeze_panes = "C3"

    if a.integridad:
        copiar_tabla(wb.create_sheet(T["integridad"]), leer_csv(a.integridad))
    if a.pendientes:
        copiar_tabla(wb.create_sheet(T["pendientes"]), leer_csv(a.pendientes))

    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    wb.save(a.salida)
    carpeta_v = os.path.join(os.path.dirname(os.path.abspath(a.salida)), "versiones")
    os.makedirs(carpeta_v, exist_ok=True)
    respaldo = os.path.join(carpeta_v, os.path.splitext(os.path.basename(a.salida))[0] + "_generada.xlsx")
    shutil.copyfile(a.salida, respaldo)
    print(f"Planilla creada: {a.salida} ({len(marcas)} estudiantes, {k} criterios). Respaldo: {respaldo}")


if __name__ == "__main__":
    main()
