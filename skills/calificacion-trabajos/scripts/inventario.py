"""Inventario de archivos de las entregas, sin abrir ni ejecutar su contenido.

Uso:
  python scripts/inventario.py <carpeta_entregas> <salida.csv> [--nivel N]

--nivel N: profundidad de la carpeta que identifica al estudiante o grupo
(1 por defecto; 2 si las entregas vienen dentro de carpetas de sección).

Salida: una fila por archivo con id, grupo, ruta, tipo, tamaño, sha256 y
alertas (macros, enlace, ejecutable, comprimido, vacío, duplicado exacto).
Las alertas no son conclusiones: se revisan siguiendo la referencia compartida.
"""
import argparse
import os
import re
import sys
import zipfile

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import escribir_csv, leer_texto, recorrer_entregas, sha256  # noqa: E402

TIPOS = {
    "codigo": {".py", ".r", ".m", ".java", ".c", ".cpp", ".h", ".hpp", ".cs", ".js", ".ts", ".go",
               ".rs", ".jl", ".sql", ".sas", ".do", ".f90", ".scala", ".kt", ".rb", ".php", ".vb",
               ".bas", ".mat", ".sce", ".ino", ".asm", ".html", ".css", ".tex", ".rmd", ".qmd"},
    "cuaderno": {".ipynb"},
    "hoja": {".xlsx", ".xlsm", ".xls", ".ods", ".csv", ".tsv"},
    "documento": {".docx", ".docm", ".doc", ".odt", ".rtf", ".txt", ".md"},
    "presentacion": {".pptx", ".pptm", ".ppt", ".odp"},
    "pdf": {".pdf"},
    "imagen": {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp", ".svg", ".heic"},
    "comprimido": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "enlace": {".url", ".webloc", ".lnk", ".desktop"},
}
EJECUTABLES = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".wsf", ".msi", ".scr",
               ".com", ".jar", ".app", ".sh", ".hta", ".reg"}
MACROS_EXT = {".xlsm", ".docm", ".pptm", ".xlsb", ".dotm", ".xltm", ".potm"}
URL = re.compile(r"^\s*(https?://|www\.)\S+\s*$", re.I)


def tipo_de(ext):
    for tipo, exts in TIPOS.items():
        if ext in exts:
            return tipo
    return "ejecutable" if ext in EJECUTABLES else "otro"


def alertas_de(ruta, ext, tamano):
    alertas = []
    if tamano == 0:
        alertas.append("vacío")
    if ext in EJECUTABLES:
        alertas.append("ejecutable: no abrir ni ejecutar")
    if ext in MACROS_EXT:
        alertas.append("formato con macros: no habilitar")
    if ext in TIPOS["enlace"]:
        alertas.append("acceso directo o enlace: no abrir")
    if ext in TIPOS["comprimido"]:
        alertas.append("comprimido: extraer sin ejecutar y volver a inventariar")
    if zipfile.is_zipfile(ruta) and ext not in TIPOS["comprimido"]:
        try:
            with zipfile.ZipFile(ruta) as z:
                nombres = z.namelist()
            if any(n.lower().endswith("vbaproject.bin") for n in nombres):
                alertas.append("contiene macros (vbaProject): no habilitar")
            if any("embeddings/" in n.lower() for n in nombres):
                alertas.append("objetos incrustados")
        except (zipfile.BadZipFile, OSError):
            alertas.append("archivo dañado o no legible")
    if ext in {".txt", ".md", ""} and 0 < tamano < 2048:
        texto = leer_texto(ruta) or ""
        if URL.match(texto):
            alertas.append("solo contiene un enlace: no abrir, no cuenta como entrega")
    return alertas


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entregas")
    p.add_argument("salida")
    p.add_argument("--nivel", type=int, default=1)
    a = p.parse_args()

    filas, por_hash = [], {}
    for ident, grupo, rel, abs_ in recorrer_entregas(a.entregas, a.nivel):
        ext = os.path.splitext(rel)[1].lower()
        tam = os.path.getsize(abs_)
        h = sha256(abs_)
        por_hash.setdefault(h, set()).add(ident)
        filas.append([ident, grupo, rel, tipo_de(ext), tam, h, alertas_de(abs_, ext, tam)])
    for fila in filas:
        otros = sorted(por_hash[fila[5]] - {fila[0]})
        if otros and fila[4] > 0:
            fila[6].append("idéntico a archivo de: " + ", ".join(otros))
        fila[6] = " | ".join(fila[6])
    escribir_csv(a.salida, ["id", "grupo", "archivo", "tipo", "bytes", "sha256", "alertas"], filas)
    ids = {f[0] for f in filas}
    print(f"{len(filas)} archivos de {len(ids)} estudiantes o grupos. Alertas: {sum(1 for f in filas if f[6])}.")


if __name__ == "__main__":
    main()
