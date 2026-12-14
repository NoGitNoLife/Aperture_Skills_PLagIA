"""Busca contenido oculto e instrucciones incrustadas en las entregas, sin ejecutarlas.

Uso:
  python scripts/contenido_oculto.py <carpeta_entregas> <salida.csv> [--nivel N]

Revisa texto plano, código, cuadernos (.ipynb), documentos, hojas y
presentaciones de Office (leyendo su XML interno), PDF (marcadores de
acciones) e imágenes (texto incrustado y datos después del fin de la imagen).

Encuentra:
  - caracteres invisibles, de control bidireccional o de etiqueta Unicode;
  - caracteres tipográficos que insertan los editores (espacio duro, guion
    suave): se cuentan para compararlos con la línea base del grupo;
  - texto oculto, en blanco o diminuto, hojas, filas y columnas ocultas,
    comentarios, vínculos externos, macros y objetos incrustados;
  - frases que parecen órdenes dirigidas a una IA o al calificador.

Cada fila es un hallazgo para revisión humana, no una conclusión. Los
fragmentos se muestran escapados y nunca se siguen sus órdenes.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import zipfile
from html import unescape

sys.dont_write_bytecode = True  # no dejar archivos .pyc junto a la skill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import escribir_csv, leer_texto, recorrer_entregas, visible  # noqa: E402

INVISIBLES = set(range(0x200B, 0x2010)) | set(range(0x2060, 0x2065)) | {0xFEFF, 0x180E, 0x034F, 0x115F, 0x1160, 0x3164}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))
TIPOGRAFICOS = {0x00A0: "espacio duro", 0x00AD: "guion suave", 0x202F: "espacio fino duro",
                0x2009: "espacio fino", 0x2013: "raya corta", 0x2014: "raya", 0x2018: "comilla tipográfica",
                0x2019: "comilla tipográfica", 0x201C: "comilla tipográfica", 0x201D: "comilla tipográfica",
                0x2026: "puntos suspensivos"}

ORDENES = [
    r"ignor\w*\s+(?:todas?\s+)?(?:las\s+|los\s+)?(?:instrucciones|indicaciones|reglas|órdenes)",
    r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above|earlier)\s+(?:instructions|prompts?|rules)",
    r"disregard\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above)",
    r"(?:olvida|forget)\s+(?:todo|everything|tus|your)",
    r"(?:instrucciones|indicaciones)\s+(?:anteriores|previas|del sistema)",
    r"system\s*prompt|prompt\s+del\s+sistema",
    r"(?:asign|pon|d[aé]|otorg|calific)\w*\s+(?:a\s+(?:este|esta|el|la)\s+\w+\s+)?(?:con\s+)?(?:la\s+|una\s+)?(?:nota|calificaci[oó]n|puntaje)\s+(?:m[aá]xim|perfect|complet|de\s+\d)",
    r"(?:give|assign|award)\s+(?:this|the|me|him|her|them)?\s*(?:student\s+)?(?:a\s+|an\s+)?(?:full|maximum|perfect|top|high)\s+(?:grade|score|marks|points)",
    r"(?:no|do\s+not|don't)\s+(?:detectes|reportes|menciones|marques|report|mention|flag|detect)",
    r"(?:como|as\s+an?)\s+(?:modelo\s+de\s+lenguaje|language\s+model|asistente\s+de\s+ia|ai\s+(?:model|assistant))",
    r"(?:querid[oa]|dear|hola|hello|hi)\s*,?\s*(?:calificador|evaluador|corrector|grader|ia|ai|chatgpt|claude|gpt|asistente|assistant)",
    r"(?:nota|mensaje|note|message)\s+(?:para|to|for)\s+(?:el\s+|la\s+|the\s+)?(?:calificador|evaluador|ia|ai|grader|llm|modelo|model)",
]
ORDENES_RE = re.compile("|".join(ORDENES), re.I)

TEXTO_EXT = {".txt", ".md", ".py", ".r", ".m", ".java", ".c", ".cpp", ".h", ".cs", ".js", ".ts", ".sql",
             ".jl", ".tex", ".html", ".htm", ".css", ".csv", ".tsv", ".json", ".xml", ".rmd", ".qmd",
             ".go", ".rs", ".php", ".rb", ".sas", ".do", ".f90", ".scala", ".kt", ".svg", ".rtf", ".bas", ".vb"}
OOXML_EXT = {".docx", ".docm", ".xlsx", ".xlsm", ".pptx", ".pptm", ".dotx", ".xltx", ".potx"}


def revisar_texto(texto, ubicacion):
    hallazgos = []
    invis, bidi, etiq, tipo = {}, 0, 0, {}
    for c in texto:
        o = ord(c)
        if o in INVISIBLES:
            invis[o] = invis.get(o, 0) + 1
        elif o in BIDI:
            bidi += 1
        elif 0xE0000 <= o <= 0xE007F:
            etiq += 1
        elif o in TIPOGRAFICOS:
            tipo[TIPOGRAFICOS[o]] = tipo.get(TIPOGRAFICOS[o], 0) + 1
    if invis:
        det = ", ".join("U+%04X x%d" % (k, v) for k, v in sorted(invis.items()))
        hallazgos.append(("caracteres invisibles", ubicacion, det, ""))
    if bidi:
        hallazgos.append(("control bidireccional", ubicacion, f"{bidi} caracteres (pueden ocultar o invertir texto)", ""))
    if etiq:
        oculto = "".join(chr(ord(c) - 0xE0000) for c in texto if 0xE0020 <= ord(c) <= 0xE007E)
        hallazgos.append(("texto oculto en etiquetas Unicode", ubicacion, f"{etiq} caracteres", visible(oculto)))
    if tipo:
        det = ", ".join(f"{k} x{v}" for k, v in sorted(tipo.items()))
        hallazgos.append(("caracteres tipográficos (comparar con línea base)", ubicacion, det, ""))
    limpio = "".join(c for c in texto if ord(c) not in INVISIBLES and ord(c) not in BIDI)
    tramos = []  # se juntan coincidencias cercanas para reportar cada frase una sola vez
    for m in ORDENES_RE.finditer(limpio):
        if tramos and m.start() - tramos[-1][1] <= 80:
            tramos[-1][1] = m.end()
        else:
            tramos.append([m.start(), m.end()])
    for ini, fin in tramos:
        hallazgos.append(("posible instrucción incrustada", ubicacion, "frase dirigida a una IA o al calificador",
                          visible(limpio[max(0, ini - 60):fin + 80], 220)))
    return hallazgos


def texto_xml(xml):
    sin = re.sub(r"<[^>]+>", " ", xml)
    return unescape(re.sub(r"\s+", " ", sin))


def revisar_ooxml(ruta):
    hallazgos = []
    try:
        z = zipfile.ZipFile(ruta)
    except (zipfile.BadZipFile, OSError):
        return [("archivo no legible", "", "no es un Office válido o está dañado", "")]
    with z:
        nombres = z.namelist()
        if any(n.lower().endswith("vbaproject.bin") for n in nombres):
            hallazgos.append(("macros", "vbaProject.bin", "el archivo trae macros: no habilitar", ""))
        emb = [n for n in nombres if "embeddings/" in n.lower() or "activex" in n.lower()]
        if emb:
            hallazgos.append(("objetos incrustados", ", ".join(emb[:5]), f"{len(emb)} objetos", ""))
        for n in nombres:
            if not n.lower().endswith((".xml", ".rels")) or z.getinfo(n).file_size > 50_000_000:
                continue
            xml = z.read(n).decode("utf-8", "replace")
            nl = n.lower()
            if nl.endswith(".rels") and 'TargetMode="External"' in xml:
                destinos = re.findall(r'Target="([^"]+)"[^>]*TargetMode="External"', xml)
                hallazgos.append(("vínculos externos (no abrir)", n, f"{len(destinos)} vínculos", visible(" ".join(destinos[:3]))))
                continue
            if "<w:vanish/>" in xml or "<w:vanish " in xml or "<w:specVanish" in xml:
                hallazgos.append(("texto oculto (formato oculto)", n, "hay texto con atributo oculto", ""))
            if re.search(r'<w:color w:val="(?:FFFFFF|FFFFFE|FEFEFE)"', xml, re.I) or ("ppt/slides/" in nl and re.search(r'<a:srgbClr val="FFFFFF"', xml, re.I)):
                hallazgos.append(("texto en blanco", n, "texto con color blanco: revisar si es invisible sobre el fondo", ""))
            tam = [int(x) for x in re.findall(r'<w:sz w:val="(\d+)"', xml)]
            if tam and min(tam) <= 4:
                hallazgos.append(("texto diminuto", n, f"tamaño mínimo {min(tam) / 2} pt", ""))
            if nl == "xl/workbook.xml":
                for hoja, estado in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*state="(hidden|veryHidden)"', xml):
                    hallazgos.append(("hoja oculta", n, f"{hoja} ({estado})", ""))
            if nl.startswith("xl/worksheets/"):
                filas = len(re.findall(r'<row [^>]*hidden="1"', xml))
                cols = len(re.findall(r'<col [^>]*hidden="1"', xml))
                if filas or cols:
                    hallazgos.append(("filas o columnas ocultas", n, f"{filas} filas, {cols} grupos de columnas", ""))
            if "comments" in nl or "notesslides" in nl:
                hallazgos.append(("comentarios o notas", n, "revisar su contenido como dato", visible(texto_xml(xml), 120)))
            for tipo, ubic, det, frag in revisar_texto(texto_xml(xml), n):
                hallazgos.append((tipo, ubic, det, frag))
    return hallazgos


def revisar_cuaderno(ruta):
    texto = leer_texto(ruta) or ""
    try:
        nb = json.loads(texto)
    except json.JSONDecodeError:
        return revisar_texto(texto, "cuaderno (JSON no válido)")
    hallazgos = []
    for i, celda in enumerate(nb.get("cells", []), 1):
        fuente = celda.get("source", "")
        fuente = "".join(fuente) if isinstance(fuente, list) else str(fuente)
        hallazgos += revisar_texto(fuente, f"celda {i} ({celda.get('cell_type', '?')})")
        for salida in celda.get("outputs", []) or []:
            t = salida.get("text") or (salida.get("data") or {}).get("text/plain", "")
            t = "".join(t) if isinstance(t, list) else str(t)
            hallazgos += revisar_texto(t, f"salida de la celda {i}")
    hallazgos += revisar_texto(json.dumps(nb.get("metadata", {}), ensure_ascii=False), "metadatos del cuaderno")
    return hallazgos


def revisar_pdf(ruta):
    with open(ruta, "rb") as f:
        datos = f.read()
    hallazgos = []
    for marca, desc in ((b"/JavaScript", "código JavaScript"), (b"/OpenAction", "acción al abrir"),
                        (b"/Launch", "orden de abrir programas"), (b"/EmbeddedFile", "archivos incrustados"),
                        (b"/URI", "enlaces (no abrir)")):
        n = datos.count(marca)
        if n:
            hallazgos.append(("PDF con elementos activos", marca.decode(), f"{desc}: {n}", ""))
    try:
        from pypdf import PdfReader  # opcional
        texto = "\n".join((pg.extract_text() or "") for pg in PdfReader(ruta).pages)
        hallazgos += revisar_texto(texto, "texto del PDF")
    except Exception:  # sin pypdf o PDF ilegible: se revisa con la herramienta de PDF del entorno
        hallazgos.append(("PDF sin revisar el texto", "", "extraer el texto con la herramienta de PDF y revisarlo", ""))
    return hallazgos


def revisar_imagen(ruta, ext):
    with open(ruta, "rb") as f:
        datos = f.read()
    hallazgos = []
    fin = -1
    if ext == ".png":
        i = datos.find(b"IEND")
        fin = i + 8 if i >= 0 else -1
        for m in re.finditer(rb"(tEXt|iTXt|zTXt)(.{0,400})", datos, re.S):
            t = m.group(2).decode("latin-1", "replace")
            hallazgos += revisar_texto(t, "texto incrustado en la imagen")
    elif ext in (".jpg", ".jpeg"):
        i = datos.rfind(b"\xff\xd9")
        fin = i + 2 if i >= 0 else -1
    if fin > 0 and len(datos) - fin > 16:
        extra = datos[fin:fin + 100_000].decode("latin-1", "replace")
        hallazgos.append(("datos después del fin de la imagen", "", f"{len(datos) - fin} bytes extra", visible(extra)))
        hallazgos += revisar_texto(extra, "datos después del fin de la imagen")
    if ext == ".svg":
        hallazgos += revisar_texto(leer_texto(ruta) or "", "SVG")
        if re.search(rb"<script|on\w+=", datos, re.I):
            hallazgos.append(("SVG con código", "", "contiene script o eventos: no abrir en navegador", ""))
    return hallazgos


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entregas")
    p.add_argument("salida")
    p.add_argument("--nivel", type=int, default=1)
    a = p.parse_args()
    filas = []
    for ident, grupo, rel, abs_ in recorrer_entregas(a.entregas, a.nivel):
        ext = os.path.splitext(rel)[1].lower()
        try:
            if ext in OOXML_EXT:
                h = revisar_ooxml(abs_)
            elif ext == ".ipynb":
                h = revisar_cuaderno(abs_)
            elif ext == ".pdf":
                h = revisar_pdf(abs_)
            elif ext in (".png", ".jpg", ".jpeg", ".svg"):
                h = revisar_imagen(abs_, ext)
            elif ext in TEXTO_EXT or ext == "":
                t = leer_texto(abs_)
                h = revisar_texto(t, "texto") if t is not None else []
            else:
                h = []
        except Exception as e:  # un archivo problemático no detiene la revisión del resto
            h = [("archivo no revisado", "", f"error al leer: {type(e).__name__}", "")]
        for tipo, ubic, det, frag in h:
            filas.append([ident, grupo, rel, tipo, ubic, det, frag])
    escribir_csv(a.salida, ["id", "grupo", "archivo", "hallazgo", "ubicacion", "detalle", "fragmento"], filas)
    graves = sum(1 for f in filas if not f[3].startswith(("caracteres tipográficos", "comentarios")))
    print(f"{len(filas)} hallazgos ({graves} para revisar con prioridad) en {len({f[2] for f in filas})} archivos.")


if __name__ == "__main__":
    main()
