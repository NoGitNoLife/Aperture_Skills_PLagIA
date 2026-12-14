"""Reconstruye los textos de DB_Redux que no se publican en el repositorio (GEDE y AIG-ASAP).

Por sus licencias, el repositorio solo trae los identificadores de esas muestras:
  DB_Redux/GEDE/gede_redux_ids.csv          id del ensayo en GEDE y sus metadatos, sin el texto
  DB_Redux/AIG-ASAP/aigasap_redux_ids.csv   modo, fila del CSV original y huella del texto
Este script toma los textos de las colecciones originales y escribe los CSV que usa generar_talleres.py:
  DB_Redux/GEDE/gede_redux.csv
  DB_Redux/AIG-ASAP/aigasap_redux.csv
Cada archivo se compara con la huella (sha256) del que se usó en el estudio.

Uso (descargar_originales.py lo llama solo al terminar):
  python datos/reconstruir_redux.py [--originales datos/originales]
"""
import argparse
import csv
import hashlib
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REDUX = os.path.join(AQUI, "DB_Redux")

SHA256_ESPERADO = {
    "gede_redux.csv": "9a57fe33a1145a6696a274c913803da42b8b3bb83c60bd43b6236de4d0c1b419",
    "aigasap_redux.csv": "cc2b28dc03376e86d788fa41de7cb96747487390c1e7a7dae382efd4730250ab",
}

csv.field_size_limit(1 << 30)


def sha(datos):
    return hashlib.sha256(datos).hexdigest()


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def escribir(ruta, encabezado, filas):
    with open(ruta, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(encabezado)
        w.writerows(filas)


def gede(originales):
    fuente = os.path.join(originales, "gede", "gede_normalized.csv")
    textos = {f["id"]: f["text"] for f in leer(fuente)}
    ids = leer(os.path.join(REDUX, "GEDE", "gede_redux_ids.csv"))
    filas = []
    for f in ids:
        texto = textos.get(f["id"])
        if texto is None:
            raise SystemExit(f"GEDE: el ensayo {f['id']} no está en {fuente}")
        if sha(texto.encode("utf-8")) != f["sha256_texto"]:
            raise SystemExit(f"GEDE: el texto del ensayo {f['id']} no coincide con el del estudio")
        filas.append([f["id"], f["source_corpus"], f["question_id"], f["level"], f["acceptable"], f["generator"], texto])
    salida = os.path.join(REDUX, "GEDE", "gede_redux.csv")
    escribir(salida, ["id", "source_corpus", "question_id", "level", "acceptable", "generator", "text"], filas)
    return salida


def aigasap(originales):
    cache = {}
    filas = []
    for f in leer(os.path.join(REDUX, "AIG-ASAP", "aigasap_redux_ids.csv")):
        modo = f["mode"]
        if modo not in cache:
            cache[modo] = leer(os.path.join(originales, "aigasap", f"{modo}.csv"))
        orig = cache[modo][int(f["fila"])]
        if sha(orig["text"].encode("utf-8")) != f["sha256_texto"]:
            raise SystemExit(f"AIG-ASAP: la fila {f['fila']} de {modo}.csv no coincide con la del estudio")
        filas.append([modo, orig["label"], orig["text"]])
    salida = os.path.join(REDUX, "AIG-ASAP", "aigasap_redux.csv")
    escribir(salida, ["mode", "label", "text"], filas)
    return salida


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--originales", default=os.path.join(AQUI, "originales"))
    a = p.parse_args(argv)
    errores = 0
    for nombre, funcion in (("GEDE", gede), ("AIG-ASAP", aigasap)):
        try:
            ruta = funcion(a.originales)
        except FileNotFoundError as e:
            print(f"{nombre}: falta {e.filename}. Corre antes datos/descargar_originales.py")
            errores += 1
            continue
        with open(ruta, "rb") as fh:
            real = sha(fh.read())
        esperado = SHA256_ESPERADO[os.path.basename(ruta)]
        if real == esperado:
            print(f"OK  {os.path.relpath(ruta, AQUI)} reconstruido, idéntico al del estudio")
        else:
            print(f"AVISO  {os.path.relpath(ruta, AQUI)}: sha256 {real} distinto del esperado {esperado}")
            errores += 1
    return errores


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
