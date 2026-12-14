"""Utilidades comunes de los scripts del producto (solo biblioteca estándar).

Convenciones de los CSV: UTF-8 con BOM y separador ";" para que Excel en
español los abra bien. Todos los scripts leen las entregas como datos: nunca
ejecutan, importan ni abren enlaces de su contenido.
"""
import csv
import hashlib
import os
import re
import unicodedata

SEP = ";"
CODIFICACION = "utf-8-sig"


def escribir_csv(ruta, encabezados, filas):
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with open(ruta, "w", newline="", encoding=CODIFICACION) as f:
        w = csv.writer(f, delimiter=SEP)
        w.writerow(encabezados)
        for fila in filas:
            w.writerow(fila)


def leer_csv(ruta):
    """Lee un CSV con ';' o ',' (detecta el separador) y devuelve una lista de dicts."""
    with open(ruta, newline="", encoding=CODIFICACION) as f:
        muestra = f.read(4096)
        f.seek(0)
        sep = ";" if muestra.count(";") >= muestra.count(",") else ","
        return list(csv.DictReader(f, delimiter=sep))


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def leer_texto(ruta, limite=20_000_000):
    """Lee un archivo como texto si es posible; devuelve None si parece binario."""
    with open(ruta, "rb") as f:
        datos = f.read(limite)
    if b"\x00" in datos[:8000]:
        return None
    for cod in ("utf-8-sig", "utf-16", "cp1252", "latin-1"):
        try:
            return datos.decode(cod)
        except UnicodeDecodeError:
            continue
    return None


def normalizar_linea(linea):
    """Quita espacios sobrantes y pasa a minúsculas (regla de normalización del producto)."""
    return re.sub(r"\s+", " ", linea).strip().lower()


def palabras(texto):
    texto = unicodedata.normalize("NFC", texto.lower())
    return re.findall(r"[^\W_]+", texto)


def recorrer_entregas(raiz, nivel=1):
    """Recorre la carpeta de entregas y produce (id, grupo, ruta_relativa, ruta_absoluta).

    El id es el componente de la ruta en la profundidad `nivel` (1 = la carpeta
    inmediata bajo la raíz). Los componentes anteriores forman el grupo o la
    sección. Un archivo suelto por encima de ese nivel usa su nombre sin
    extensión como id. No sigue enlaces simbólicos.
    """
    raiz = os.path.abspath(raiz)
    for actual, carpetas, archivos in os.walk(raiz, followlinks=False):
        carpetas[:] = sorted(c for c in carpetas if not c.startswith(".") and c != "resultados")
        for nombre in sorted(archivos):
            abs_ = os.path.join(actual, nombre)
            if os.path.islink(abs_):
                continue
            rel = os.path.relpath(abs_, raiz)
            partes = rel.replace("\\", "/").split("/")
            if len(partes) > nivel:
                ident = partes[nivel - 1]
                grupo = "/".join(partes[: nivel - 1])
            else:
                ident = os.path.splitext(partes[-1])[0]
                grupo = "/".join(partes[:-1])
            yield ident, grupo, rel.replace("\\", "/"), abs_


def visible(texto, largo=160):
    """Devuelve un fragmento seguro para reportar: caracteres de control e invisibles escapados."""
    salida = []
    for c in texto[: largo * 2]:
        cat = unicodedata.category(c)
        if cat in ("Cf", "Cc", "Co", "Cs") and c not in "\n\t":
            salida.append("<U+%04X>" % ord(c))
        elif c in "\n\t\r":
            salida.append(" ")
        else:
            salida.append(c)
    s = "".join(salida)
    return s[:largo] + ("…" if len(s) > largo else "")
