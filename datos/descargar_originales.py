"""Descarga los datasets públicos originales que usa el benchmark, los deja en datos/originales/ y reconstruye
los textos de DB_Redux que no se publican en el repositorio (GEDE y AIG-ASAP, ver reconstruir_redux.py).

Uso:
  python datos/descargar_originales.py                 # las cuatro colecciones (~51 MB) y reconstrucción de DB_Redux
  python datos/descargar_originales.py --solo irplag conplag

Qué deja (la misma estructura que esperan los scripts de benchmark/scripts/):
  originales/irplag/IR-Plag-Dataset.zip, LICENSE, README.md (+ irplag_manifest.csv, que ya viene en el repositorio)
  originales/conplag/conplag.zip
  originales/gede/gede_normalized.csv      (construido desde database.db.zip del repositorio de GEDE)
  originales/aigasap/{raw,polish,continue,rewrite,wordsub,sensub}.csv
  DB_Redux/GEDE/gede_redux.csv y DB_Redux/AIG-ASAP/aigasap_redux.csv     (reconstruidos)

Cada archivo se verifica con su huella (sha256 o md5). Si una huella no coincide, el script lo avisa y termina
con código 1: los talleres generados podrían no ser idénticos a los del estudio.

Solo usa la biblioteca estándar de Python. Los datos descargados son de terceros: no se ejecuta nada de lo que
contienen (ConPlag trae scripts propios; no los corras).
"""
import argparse
import csv
import hashlib
import io
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
DESTINO = os.path.join(AQUI, "originales")
AGENTE = {"User-Agent": "benchmark-skills-descarga/1.0"}

IRPLAG_BASE = "https://raw.githubusercontent.com/oscarkarnalim/sourcecodeplagiarismdataset/master/"
IRPLAG_SHA256 = "1b96b320fd05d164b3a7ee17d8cc36992b728d3be099dc7ec39ddb7fae2ec4a4"
IRPLAG_MANIFEST_SHA256 = "a175144b5b40058ab10893cad99a9939fdb0fcb3f968c2cdb71832e60099a7fa"

CONPLAG_URL = ["https://zenodo.org/api/records/7332790/files/conplag.zip/content",
               "https://zenodo.org/records/7332790/files/conplag.zip?download=1"]
CONPLAG_MD5 = "76451f93984acb0369acc9d8951f82db"

GEDE_DB_URL = ("https://raw.githubusercontent.com/lukasgehring/"
               "Assessing-LLM-Text-Detection-in-Educational-Contexts/main/database/database.db.zip")
# Huella del contenido de gede_normalized.csv usado en el estudio (ver huella_gede()).
GEDE_HUELLA = "389519c8c3ca4bf62601bc906cf1587919eaaccd573e872b575844cf7abc559d"
GEDE_FILAS = 13217

# Los datos de AIG-ASAP están en el PR #3 (sin fusionar) del repositorio xinlinpeng/AIG-ASAP, commit ac31fe9.
AIGASAP_BASE = "https://github.com/xinlinpeng/AIG-ASAP/raw/ac31fe9cbe63ae17ae3e9c85fa560af18e6806ea/data%2Ftest%2F"
AIGASAP_SHA256 = {
    "continue.csv": "20d81a8a26e37e830a4e0fb87817c5776323ea5c91e9b29068ae0807c5fe8dfb",
    "polish.csv": "58c8f8d03bc485213913f85f42613ac27c72b82c218e2216c83197cdc15ba0a7",
    "raw.csv": "64a1d328d06596acb0062ee65ab8ce03996ae8f70bbffbd037b24ecc983add1d",
    "rewrite.csv": "a2436f904130f74a65c294bc50ba83d56f402492b549e3526467fb2d94459c5f",
    "sensub.csv": "7da3a9b287c69b2613a055f1924e93d8c6eb87bd06bca71ecf57fc3a65e99e36",
    "wordsub.csv": "56525556582bd99bb74ddd9a873eef334d6d4f4cf481bcd4c3b9338ee0561a85",
}

errores = []


def huella_archivo(ruta, algoritmo="sha256"):
    h = hashlib.new(algoritmo)
    with open(ruta, "rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar(urls, ruta, intentos=4):
    """Descarga la primera URL que responda; reintenta con espera creciente (los servidores a veces dan 5xx)."""
    if os.path.isfile(ruta):
        print(f"  ya existe, no se descarga: {os.path.relpath(ruta, AQUI)}")
        return
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".parcial"
    ultimo = None
    for intento in range(intentos):
        for url in ([urls] if isinstance(urls, str) else urls):
            print(f"  descargando {url}" + (f" (intento {intento + 1})" if intento else ""))
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=180) as r, \
                        open(tmp, "wb") as fh:
                    shutil.copyfileobj(r, fh)
                os.replace(tmp, ruta)
                return
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                ultimo = e
                print(f"    falló: {e}")
        time.sleep(5 * 2 ** intento)
    raise SystemExit(f"No se pudo descargar {os.path.basename(ruta)}: {ultimo}. Intenta de nuevo más tarde.")


def verificar(ruta, esperado, algoritmo="sha256"):
    real = huella_archivo(ruta, algoritmo)
    if real == esperado:
        print(f"  OK  {os.path.relpath(ruta, AQUI)} ({algoritmo})")
    else:
        print(f"  AVISO  {os.path.relpath(ruta, AQUI)}: {algoritmo} {real} distinto del esperado {esperado}")
        errores.append(ruta)


def irplag():
    print("IR-Plag (Apache-2.0)")
    d = os.path.join(DESTINO, "irplag")
    descargar(IRPLAG_BASE + "IR-Plag-Dataset.zip", os.path.join(d, "IR-Plag-Dataset.zip"))
    descargar(IRPLAG_BASE + "LICENSE", os.path.join(d, "LICENSE"))
    descargar(IRPLAG_BASE + "README.md", os.path.join(d, "README.md"))
    verificar(os.path.join(d, "IR-Plag-Dataset.zip"), IRPLAG_SHA256)
    man = os.path.join(d, "irplag_manifest.csv")
    if not os.path.isfile(man):
        construir_manifest_irplag(os.path.join(d, "IR-Plag-Dataset.zip"), man)
    verificar(man, IRPLAG_MANIFEST_SHA256)


def construir_manifest_irplag(ruta_zip, ruta_csv):
    """path,task,class,plagiarism_level,file para cada .java del zip (clase y nivel salen de la ruta)."""
    filas = []
    with zipfile.ZipFile(ruta_zip) as z:
        for n in z.namelist():
            if not n.endswith(".java"):
                continue
            partes = n.split("/")
            clase = partes[2]
            nivel = partes[3] if clase == "plagiarized" else ""
            filas.append([n, partes[1], clase, nivel, partes[-1]])
    with open(ruta_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "task", "class", "plagiarism_level", "file"])
        w.writerows(filas)


def conplag():
    print("ConPlag v3 (CC BY 4.0, Zenodo 10.5281/zenodo.7332790)")
    ruta = os.path.join(DESTINO, "conplag", "conplag.zip")
    descargar(CONPLAG_URL, ruta)
    verificar(ruta, CONPLAG_MD5, "md5")


NIVELES_GEDE = {"human": "Human", "improve-human": "Improve-Human", "rewrite-human": "Rewrite-Human",
                "task": "Task", "summary": "Summary", "task+summary": "Task+Summary"}


def nivel_gede(modo):
    modo = (modo or "human").strip()
    if modo in NIVELES_GEDE:
        return NIVELES_GEDE[modo]
    if re.fullmatch(r"rewrite-\d+", modo):
        return "Rewrite-LLM"
    if re.fullmatch(r"dipper-\d+", modo):
        return "Humanize"
    return "other:" + modo


def gede():
    print("GEDE (CC BY-NC-SA 4.0; ensayos humanos de BAWE y PERSUADE con sus propios términos)")
    d = os.path.join(DESTINO, "gede")
    salida = os.path.join(d, "gede_normalized.csv")
    if os.path.isfile(salida):
        print("  ya existe gede_normalized.csv, no se reconstruye")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            ruta_zip = os.path.join(tmp, "database.db.zip")
            descargar(GEDE_DB_URL, ruta_zip)
            with zipfile.ZipFile(ruta_zip) as z:
                nombre = next(n for n in z.namelist() if n.endswith(".db"))
                ruta_db = os.path.join(tmp, "database.db")
                with z.open(nombre) as src, open(ruta_db, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            construir_gede(ruta_db, salida)
    real = huella_gede(salida)
    if real == GEDE_HUELLA:
        print("  OK  gede_normalized.csv (huella de contenido)")
    else:
        print(f"  AVISO  gede_normalized.csv: huella {real} distinta de la del estudio. "
              "Puede que el repositorio de GEDE haya cambiado; los talleres T03-T05 podrían no ser idénticos.")
        errores.append(salida)


def construir_gede(ruta_db, salida):
    """Una fila por ensayo (tabla answers), ordenada por id. Equivale a database/export_to_csv.py de GEDE,
    con los nombres de nivel del estudio y la columna acceptable (1 = Human, Improve-Human, Rewrite-Human).
    Se omiten los ensayos sin texto: los 402 humanos del corpus AAE vienen vacíos en la base de datos (GEDE pide
    agregarlos aparte con database/add_aae_to_database.py) y el estudio no los usó."""
    con = sqlite3.connect(ruta_db)
    filas = con.execute("""
        SELECT a.id, ds.name, a.question_id, j.prompt_mode, j.model, a.answer
        FROM answers a
        JOIN questions q ON q.id = a.question_id
        JOIN datasets ds ON ds.id = q.dataset_id
        LEFT JOIN jobs j ON j.id = a.job_id
        WHERE a.answer IS NOT NULL AND a.answer <> ''
        ORDER BY a.id""").fetchall()
    con.close()
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "source_corpus", "question_id", "level", "acceptable", "generator", "text"])
        for id_, corpus, qid, modo, modelo, texto in filas:
            nivel = nivel_gede(modo)
            aceptable = 1 if nivel in ("Human", "Improve-Human", "Rewrite-Human") else 0
            generador = "" if nivel == "Human" else ("dipper" if nivel == "Humanize" else (modelo or ""))
            w.writerow([id_, corpus, qid, nivel, aceptable, generador, texto])
    print(f"  escrito {os.path.relpath(salida, AQUI)} ({len(filas)} filas; el estudio usó {GEDE_FILAS})")


def huella_gede(ruta):
    """sha256 de id|corpus|pregunta|nivel|aceptable|generador|sha256(texto), fila por fila y en orden."""
    csv.field_size_limit(1 << 30)
    h = hashlib.sha256()
    with open(ruta, encoding="utf-8", newline="") as fh:
        for x in csv.DictReader(fh):
            campos = [x["id"], x["source_corpus"], x["question_id"], x["level"], x["acceptable"], x["generator"],
                      hashlib.sha256(x["text"].encode("utf-8")).hexdigest()]
            h.update(("|".join(campos) + "\n").encode("utf-8"))
    return h.hexdigest()


def aigasap():
    print("AIG-ASAP (sin licencia declarada; solo para uso de investigación)")
    d = os.path.join(DESTINO, "aigasap")
    for nombre, esperado in AIGASAP_SHA256.items():
        ruta = os.path.join(d, nombre)
        descargar(AIGASAP_BASE + nombre, ruta)
        verificar(ruta, esperado)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--solo", nargs="+", choices=["irplag", "conplag", "gede", "aigasap"])
    a = p.parse_args()
    sets = a.solo or ["irplag", "conplag", "gede", "aigasap"]
    for s in sets:
        globals()[s]()
    if "gede" in sets and "aigasap" in sets:
        print("Reconstrucción de DB_Redux (GEDE y AIG-ASAP)")
        sys.path.insert(0, AQUI)
        import reconstruir_redux
        if reconstruir_redux.main(["--originales", DESTINO]):
            errores.append("DB_Redux")
    if errores:
        print(f"\nTerminado con {len(errores)} aviso(s) de huella. Revisa los mensajes de arriba.")
        sys.exit(1)
    print("\nTodo descargado y verificado en", DESTINO)


if __name__ == "__main__":
    main()
