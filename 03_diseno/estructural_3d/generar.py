"""Prueba (no conectada al flujo): modelo 3D arquitectónico de la app frente al modelo analítico estructural.

  python -X utf8 03_diseno/estructural_3d/generar.py [proyecto.json]     (por defecto la casa de Neiva)

Escribe en esta carpeta: arquitectonico.json (app/modelo3d.py, el mismo del visor de la app), estructural.json y una
copia de app/web/visor3d.html (para servir la carpeta sola). Abrir comparativa.html con «estructural-3d» de launch.json.
El cálculo vive en app/analisis_sismico.py (el mismo que usa la tarjeta de Resultados de la app).
"""
import json
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path[:0] = [str(RAIZ / "app")]
import analisis_sismico as A  # noqa: E402


def generar(ruta):
    ruta = Path(ruta)
    est, arq = A.analizar(json.load(open(ruta, encoding="utf-8")),
                          origen=str(ruta.resolve().relative_to(RAIZ)) if ruta.resolve().is_relative_to(RAIZ) else ruta.name)
    json.dump(arq, open(AQUI / "arquitectonico.json", "w", encoding="utf-8"))
    json.dump(est, open(AQUI / "estructural.json", "w", encoding="utf-8"), ensure_ascii=False)
    shutil.copy(RAIZ / "app" / "web" / "visor3d.html", AQUI / "visor3d.html")
    return est


def _autoprueba(est):
    for P in est["pisos"]:
        for d in "XY":
            s = sum(q["frac"][d] for q in est["panos"] if q["piso"] == P["piso"])
            assert s >= 0.999, (P["piso"], d, s)        # el máximo de los tres casos nunca suma menos de 1
        x0, y0, x1, y1 = P["rect"]
        assert x0 - 1 <= P["cr"][0] <= x1 + 1 and y0 - 1 <= P["cr"][1] <= y1 + 1
    assert all(0 <= q["L_libre_mm"] <= q["L_total_mm"] for q in est["panos"])
    print("autoprueba del modelo estructural: OK")


if __name__ == "__main__":
    est = generar(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "05_demo" / "plano_neiva" / "proyecto.json")
    _autoprueba(est)
    print(f"{len(est['panos'])} paños, {len(est['columnas'])} columnas, {len(est['pisos'])} pisos -> {AQUI}")
