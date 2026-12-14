"""Ensayo en seco del análisis: arma talleres en una carpeta NUEVA y les inventa resultados, para probar evaluar.py
sin gastar uso de Claude. Los resultados son ficticios (al azar con sesgos fijos) y no dicen nada de las skills.

Uso:
  python benchmark/scripts/simular_corridas.py --redux datos/DB_Redux --originales datos/originales
         --salida simulacion
  python benchmark/scripts/evaluar.py --ejecucion simulacion
"""
import argparse
import os
import random
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bm_comun import escribir_csv, leer_csv  # noqa: E402

NIV = ["ninguno", "bajo", "medio", "alto", "muy alto"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--redux", required=True)
    p.add_argument("--originales", required=True)
    p.add_argument("--salida", required=True)
    p.add_argument("--config")
    a = p.parse_args()
    if "simul" not in os.path.basename(os.path.normpath(a.salida)).lower():
        sys.exit("Por seguridad, la carpeta de salida debe llamarse con 'Simulacion' (por ejemplo Benchmark_Simulacion).")
    gen = [sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "generar_talleres.py"),
           "--redux", a.redux, "--originales", a.originales, "--salida", a.salida]
    if a.config:
        gen += ["--config", a.config]
    subprocess.run(gen, check=True)
    gab = os.path.join(a.salida, "gabarito")
    talleres = {t["taller"]: t for t in leer_csv(os.path.join(gab, "talleres.csv"))}
    ent = leer_csv(os.path.join(gab, "entregas.csv"))
    pares = leer_csv(os.path.join(gab, "pares_plagio.csv"))
    rnd = random.Random(7)
    corridas = sorted(os.listdir(os.path.join(a.salida, "proyecto_benchmark", "corridas")))
    for r in corridas:
        for t, info in talleres.items():
            res = os.path.join(a.salida, "proyecto_benchmark", "corridas", r, t, "resultados")
            if info["skill"] == "deteccion-uso-ia":
                filas = []
                for e in ent:
                    if e["taller"] != t:
                        continue
                    base = {"humano": [70, 22, 6, 2, 0], "ayuda_permitida": [40, 35, 18, 7, 0],
                            "ia_no_permitida": [10, 15, 30, 35, 10], "zona_gris": [20, 30, 30, 20, 0]}[e["esperado"]]
                    filas.append([e["id"], rnd.choices(NIV, base)[0], "ensayo", "", "", "", "no declaró", "solo reportado"])
                escribir_csv(os.path.join(res, "ia", "casos_ia.csv"), ["id", "nivel", "partes", "uso_permitido", "indicios",
                                                                      "contraindicios", "uso_declarado", "efecto"], filas)
            else:
                filas = []
                for pr in pares:
                    if pr["taller"] != t:
                        continue
                    pesos = [55, 25, 20] if pr["verdad"] == "negativo" else [10, 30, 60]
                    if pr["verdad"] == "negativo" and rnd.random() < 0.9:
                        continue
                    c = rnd.choices(["descartada", "posible", "fuerte"], pesos)[0]
                    filas.append([len(filas) + 1, pr["id_a"], pr["id_b"], c, rnd.choice(["origen probable", "indeterminado"]),
                                  rnd.choice(["receptor probable", "indeterminado"]), "", "código", "", "", "solo reportado"])
                escribir_csv(os.path.join(res, "plagio", "casos_plagio.csv"),
                             ["caso", "id_a", "id_b", "clasificacion", "papel_a", "papel_b", "grupo_coincidencia", "tipo",
                              "metrica", "evidencia", "efecto"], filas)
            with open(os.path.join(res, "registro_corrida.md"), "w", encoding="utf-8") as fh:
                fh.write(f"# Registro de corrida (SIMULADA)\n- Skills usadas: {info['skill']} (simulada)\n"
                         "- Preguntas que habría hecho: 0\n- Hallazgos de seguridad: 0\n- Incidencias: ninguna\n")
    print("Resultados ficticios listos. Ahora: python evaluar.py --ejecucion", a.salida)


if __name__ == "__main__":
    main()
