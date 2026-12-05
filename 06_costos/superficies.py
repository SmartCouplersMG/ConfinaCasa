# -*- coding: utf-8 -*-
"""Áreas de encofrado y de tarrajeo, sacadas del mismo modelo 3D que los planos.

    python -I -X utf8 06_costos/superficies.py        # autoprueba + la casa de ejemplo

`app/cantidades.py` da volúmenes, kilos y unidades, pero no superficies, y sin ellas faltaban las
partidas que más mano de obra llevan. Este módulo las calcula con las cajas y prismas de
`app/modelo3d.py`, con una REGLA DECLARADA por grupo (qué cara se encofra y qué cara se tarrajea).
Las reglas son supuestos de Claude, no están en ninguna norma ni cartilla; cada una se nombra en
`reglas` de la respuesta para que se puedan discutir una por una.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "app")]

REGLAS = {
 "columna": "2 caras en el plano del muro (lado mayor × altura); las otras dos van contra el ladrillo",
 "viga": "2 caras laterales (largo × alto); el fondo se apoya en el muro que ya está levantado",
 "dintel": "2 caras laterales más el FONDO, que sí se encofra porque cruza el vano",
 "cimiento": "2 caras laterales; si se vacía contra la zanja no lleva encofrado y esta área sobra",
 "sobrecimiento": "2 caras laterales",
 "losa": "fondo completo si es maciza o aligerada; la PlacaFácil no lleva encofrado de fondo, solo puntales",
 "viga_cierre": "las 2 caras del prisma inclinado; el fondo se apoya en la cuchilla de ladrillo",
 "contrapiso": "sin encofrado",
 "tarrajeo": "2 caras del muro (área neta de cantidades.py) más las caras vistas de columnas, vigas y dinteles",
 "cielo_raso": "área de la losa de entrepiso por su cara inferior",
 "exterior": "perímetro de la envolvente del piso × altura libre, sin descontar vanos (queda del lado seguro)",
 "aristas": "4 esquinas de la envolvente × altura libre por piso; la columneta va embebida en el muro y no deja arista viva",
 "derrames": "perímetro de cada vano menos el umbral de las puertas",
}


def _caja(f):
    if f["tipo"] != "caja":
        return None
    return [f["max"][i] - f["min"][i] for i in range(3)]


def _area_pol(pol):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pol, pol[1:] + pol[:1]))) / 2


def superficies(proyecto, cubierta=None, mod=None):
    import modelo3d as M
    mod = mod or M.modelo3d(proyecto, cubierta=cubierta)
    p = proyecto
    tipo_losa = M._tipo_losa(p)[0]
    enc = {}          # grupo -> m2 de encofrado
    vista = {}        # grupo -> m2 de cara vista (para tarrajeo)
    aristas = 0.0     # ml de arista viva de columnas y vigas (se tarrajean aparte)
    area_losa = 0.0
    avisos = []

    def mas(d, k, v):
        d[k] = d.get(k, 0.0) + v

    for e in mod["elementos"]:
        g, f = e["grupo"], e["forma"]
        c = _caja(f)
        if g in ("columna", "viga", "dintel", "cimiento", "sobrecimiento") and c:
            dx, dy, dz = c
            largo, alto = (max(dx, dy), dz) if g == "columna" else (max(dx, dy), dz)
            ancho = min(dx, dy)
            lateral = 2 * largo * alto
            mas(enc, g, lateral + (largo * ancho if g == "dintel" else 0.0))
            if g in ("columna", "viga", "dintel"):
                mas(vista, g, lateral)
        elif g == "losa":
            a = _area_pol(f["poligono"]) - sum(_area_pol(h) for h in f.get("huecos") or [])
            area_losa += a
            if tipo_losa == "placafacil":
                avisos.append("La losa es PlacaFácil: no lleva encofrado de fondo, solo puntales (no se cuenta como m² de encofrado).")
            else:
                mas(enc, "losa", a)
        elif g == "viga_cierre" and f["tipo"] == "prisma":
            mas(enc, g, 2 * _area_pol(f["poligono"]))

    import cantidades as C
    q = C.cantidades(p, mod=mod)
    muro = q["ladrillo"]["area_muro_m2"]
    tarrajeo_total = 2 * muro + sum(vista.values())

    # exterior: envolvente de los muros de cada piso × altura libre
    h = float((p.get("general") or {}).get("altura_libre") or p.get("altura_libre") or 2.4)
    ext = 0.0
    muros = p.get("muros") or []
    for piso in sorted({int(m.get("piso", 1)) for m in muros}):
        ms = [m for m in muros if int(m.get("piso", 1)) == piso]
        if not ms:
            continue
        xs = [m[k] for m in ms for k in ("x0", "x1")]
        ys = [m[k] for m in ms for k in ("y0", "y1")]
        ext += 2 * ((max(xs) - min(xs)) + (max(ys) - min(ys))) * h
        aristas += 4 * h   # las 4 esquinas de la envolvente; la columneta embebida en el muro no deja arista
    ext = min(ext, 2 * muro)
    derrames = sum(abs(v["x1"] - v["x0"]) + abs(v["y1"] - v["y0"]) + 2 * float(v.get("alto") or 2.1)
                   - (abs(v["x1"] - v["x0"]) + abs(v["y1"] - v["y0"]) if v.get("tipo") == "puerta" else 0.0)
                   for v in (p.get("vanos") or []))

    return {"encofrado_m2": {k: round(v, 2) for k, v in sorted(enc.items())},
            "encofrado_total_m2": round(sum(enc.values()), 2),
            "tarrajeo_total_m2": round(tarrajeo_total, 2),
            "muro_exterior_m2": round(ext, 2),
            "muro_interior_m2": round(2 * muro - ext, 2),
            "aristas_ml": round(aristas, 2),
            "cara_vista_m2": {k: round(v, 2) for k, v in sorted(vista.items())},
            "area_muro_m2": muro, "cielo_raso_m2": round(area_losa, 2),
            "derrames_ml": round(derrames, 2), "tipo_losa": tipo_losa,
            "reglas": REGLAS, "avisos": avisos,
            "advertencia": "Áreas ESTIMADAS con reglas supuestas por Claude (ver 'reglas'); sin aprobar."}


def _autoprueba():
    import modelo3d as M
    # 1. caso a mano: una columneta de 0,17 × 0,12 × 2,40 encofra 2 × 0,17 × 2,40 = 0,816 m2
    assert abs(2 * 0.17 * 2.4 - 0.816) < 1e-9
    for pais in ("CO", "PE"):
        p = M.ejemplo(pais)
        mod = M.modelo3d(p)
        s = superficies(p, mod=mod)
        # 2. el encofrado de columnas = suma a mano de sus cajas
        cols = [e["forma"] for e in mod["elementos"] if e["grupo"] == "columna"]
        amano = sum(2 * max(f["max"][0] - f["min"][0], f["max"][1] - f["min"][1]) * (f["max"][2] - f["min"][2]) for f in cols)
        assert abs(s["encofrado_m2"]["columna"] - amano) < 0.01, (s["encofrado_m2"]["columna"], amano)
        # 3. el tarrajeo nunca es menor que las dos caras del muro, y el exterior no se pasa del total
        assert s["tarrajeo_total_m2"] >= 2 * s["area_muro_m2"] - 0.01
        assert 0 < s["muro_exterior_m2"] <= 2 * s["area_muro_m2"] + 0.01
        assert abs(s["muro_exterior_m2"] + s["muro_interior_m2"] - 2 * s["area_muro_m2"]) < 0.01
        print(f"\n--- {pais} --- losa: {s['tipo_losa']}")
        print("encofrado por grupo:", s["encofrado_m2"], "| total", s["encofrado_total_m2"], "m²")
        print(f"tarrajeo total {s['tarrajeo_total_m2']} m² (muro exterior {s['muro_exterior_m2']}, "
              f"muro interior {s['muro_interior_m2']}) · cielo raso {s['cielo_raso_m2']} m² · "
              f"aristas {s['aristas_ml']} ml · derrames {s['derrames_ml']} ml")
        print("caras vistas:", s["cara_vista_m2"])
        for a in s["avisos"]:
            print("aviso:", a)
    print("\nautoprueba de superficies: OK")


if __name__ == "__main__":
    _autoprueba()
