"""Revisión del esquema 12 x 10 m que envió Sergio (29-nov-2026).

Geometría digitalizada de la imagen (escala 62,3 px/m, medidas a ejes, redondeadas a 0,05 m).
Comprueba la separación de columnetas (E.070 20.1b / NSR-10 E.4.3.3), corre el motor de densidad
para el esquema original y el propuesto, y genera visor.html (three.js) con los datos incrustados.

    python -I revisar.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent.parent / "motor"))
import motor  # noqa: E402

H = 2.40      # supuesto: distancia vertical entre cimentación y viga solera / de amarre (m)
T = 0.12      # espesor del muro = espesor de la columneta (E.070 20.3; NSR-10 E.4.3.2). Sergio pidió columnetas 12 x 20
# Secciones pedidas por Sergio (29-nov), en m: (espesor, largo a lo largo del muro)
COLUMNETA = (T, 0.20)          # 240 cm2 >= 200 (E.4.3.2); peralte 20 >= 15 cm (E.070 20.5)
COL_AISLADA = (0.20, 0.20)     # columna del cruce de vigas (pórtico: no la cubre el método empírico)
VIGA = (0.12, 0.30)            # vigas del estar-comedor, ancho x peralte
SOLERA = (T, 0.20)             # viga solera / de amarre: ancho = muro (E.070 20.3; E.4.4.2: >= 200 cm2)
# E.070 20.1b: <= 2h y <= 5 m.  NSR-10 E.4.3.3: <= 35 t, <= 1,5 h y <= 4 m.
LIM = {"PE": min(2 * H, 5.0), "CO": min(35 * T, 1.5 * H, 4.0)}

# Muros a ejes: id, x0, y0, x1, y1  (y crece hacia abajo, como en la imagen; y = 0 es el muro superior)
MUROS = [
    ("sup", 0, 0, 12, 0), ("inf", 0, 10, 12, 10), ("izq", 0, 0, 0, 10), ("der", 12, 0, 12, 10),
    ("dorm1-sala", 0, 3.80, 4.30, 3.80), ("dorm1-der", 3.30, 0, 3.30, 3.80),
    ("sala-der", 4.30, 3.80, 4.30, 8.80), ("sala-inf", 0, 8.80, 4.30, 8.80),
    ("dorm2-izq", 5.65, 0, 5.65, 3.80), ("dorm2-inf", 5.65, 3.80, 8.75, 3.80),
    ("dorm2-cocina", 8.75, 0, 8.75, 3.80), ("cocina-inf", 8.75, 3.35, 12, 3.35),
]
# Muro nuevo: baño en el fondo del pasillo, entre los dormitorios (3,30-5,65 x 0-1,90 a ejes)
MUROS_NUEVOS = [("bano-inf", 3.30, 1.90, 5.65, 1.90)]
# Vigas del estar-comedor (7,7 x 6,2 m sin apoyo): id, x0, y0, x1, y1. Pórtico: lo diseña el ingeniero.
VIGAS = [("viga-estar-X", 4.30, 6.30, 12, 6.30), ("viga-estar-Y", 8.75, 3.80, 8.75, 10)]
# Vigas de amarre sin muro debajo que cierran los anillos del diafragma (Sergio, 29-nov; NSR-10 E.4.4.3), sección SOLERA.
# El eje y = 3,85 leído de la imagen se unificó en 3,80 (Sergio, 29-nov) para que el anillo quede recto.
VIGAS_AMARRE = [("amarre-pasillo", 4.30, 3.80, 5.65, 3.80), ("amarre-sala-fachada", 4.30, 8.80, 4.30, 10)]
# Columnetas del dibujo original (cuadros rojos)
COL_ORIG = [(0, 0), (3.30, 0), (5.65, 0), (8.75, 0), (12, 0),
            (0, 3.80), (0, 6.30), (0, 8.80), (3.30, 3.80), (4.30, 3.80), (4.30, 6.30), (4.30, 8.80),
            (2.15, 8.80), (5.65, 3.80), (8.75, 3.80), (8.75, 3.35), (12, 3.35)]
# Ventanas del dibujo original: muro, desde, hasta (coordenada a lo largo del muro)
VENTANAS = [("sup", 1.05, 2.50), ("sup", 6.50, 8.00), ("sup", 9.50, 11.00)]
# Puertas propuestas (no hay ninguna en el original)
PUERTAS = [
    ("inf", 7.00, 8.00, "Ingreso principal 1,00 m"),
    ("dorm1-der", 2.40, 3.20, "Dormitorio 1 al pasillo 0,80 m"),
    ("dorm2-izq", 2.40, 3.20, "Dormitorio 2 al pasillo 0,80 m"),
    ("cocina-inf", 9.40, 10.20, "Cocina al estar-comedor 0,80 m"),
    ("sala-der", 4.60, 5.60, "Sala al estar-comedor 1,00 m"),
    ("bano-inf", 4.10, 4.80, "Baño al pasillo 0,70 m"),
]
# Columnetas que se agregan: esquinas, tramos largos y bordes de vanos (puertas y ventanas)
COL_NUEVAS = [(0, 10), (12, 10),                                   # esquinas inferiores sin columna
              (2.15, 10), (4.30, 10), (5.65, 10),                    # muro inferior de 12 m, en los ejes interiores
              (12, 6.30), (12, 8.80),                                # muro derecho 6,65 m, en los ejes y = 6,30 / 8,80
              (8.75, 6.30), (8.75, 10),                              # cruce de vigas (aislada) y apoyo de viga-estar-Y
              (3.30, 1.90),                                          # esquina del baño
              (0, 1.90),                                             # muro izquierdo 3,80 m > 3,60 m (CO)
              (5.65, 1.90)]                                          # dorm2-izq 3,85 m > 3,60 m (CO)


def _eje(m):
    _, x0, y0, x1, y1 = m
    return ("X", y0, x0, x1) if y0 == y1 else ("Y", x0, y0, y1)


def _vanos(mid, puertas=True):
    v = [(a, b) for w, a, b in VENTANAS if w == mid]
    if puertas:
        v += [(a, b) for w, a, b, _ in PUERTAS if w == mid]
    return sorted(v)


def _cols_en(m, cols):
    d, c, a, b = _eje(m)
    s = sorted({(x if d == "X" else y) for x, y in cols
                if (y if d == "X" else x) == c and a - 1e-6 <= (x if d == "X" else y) <= b + 1e-6})
    return s


def secciones(cols, muros):
    """[x, y, bx, by]: columneta alineada con el muro que la atraviesa (o con el muro X en esquinas);
    la que no está en ningún muro es la columna aislada."""
    out = []
    for x, y in cols:
        en = [(m, _eje(m)) for m in muros]
        en = [(m, e) for m, e in en if (e[1] == (y if e[0] == "X" else x)) and e[2] - 1e-6 <= (x if e[0] == "X" else y) <= e[3] + 1e-6]
        if not en:
            out.append([x, y, *COL_AISLADA]); continue
        pasa = [e for m, e in en if e[2] + 1e-6 < (x if e[0] == "X" else y) < e[3] - 1e-6]
        d = (pasa or [e for m, e in en if e[0] == "X"] or [en[0][1]])[0][0]
        t, L = COLUMNETA
        out.append([x, y, L, t] if d == "X" else [x, y, t, L])
    return out


# Paños de losa: x0, y0, x1, y1, dirección sugerida de viguetas (luz corta). La dirección la define el ingeniero.
PANOS = {
    "propuesto": [(0, 0, 3.30, 3.80, "X"), (3.30, 0, 5.65, 1.90, "Y"), (3.30, 1.90, 5.65, 3.80, "X"), (5.65, 0, 8.75, 3.80, "X"),
                  (8.75, 0, 12, 3.35, "X"), (0, 3.80, 4.30, 8.80, "X"), (0, 8.80, 4.30, 10, "Y"),
                  (4.30, 3.80, 8.75, 6.30, "Y"), (8.75, 3.35, 12, 6.30, "Y"), (4.30, 6.30, 8.75, 10, "Y"), (8.75, 6.30, 12, 10, "Y")],
    "original": [(0, 0, 3.30, 3.80, "X"), (3.30, 0, 5.65, 3.80, "X"), (5.65, 0, 8.75, 3.80, "X"), (8.75, 0, 12, 3.35, "X"),
                 (0, 3.80, 4.30, 8.80, "X"), (0, 8.80, 4.30, 10, "Y"), (4.30, 3.80, 8.75, 10, "Y"), (8.75, 3.35, 12, 10, "Y")],
}


def bordes_libres(panos, apoyos):
    """Diafragma (borradores R-CO-NSR10-E.4.4.3 y R-PE-E070-14): cada borde interior de un paño de losa debe apoyar
    en un muro con solera o en una viga, para que las vigas formen anillos cerrados. Devuelve los tramos sin apoyo,
    fusionando el borde común de dos paños. El perímetro (x = 0, 12; y = 0, 10) tiene muro con solera."""
    libres = {}
    for x0, y0, x1, y1, _ in panos:
        for eje, c, a, b in (("X", y0, x0, x1), ("X", y1, x0, x1), ("Y", x0, y0, y1), ("Y", x1, y0, y1)):
            if c in ((0, 10) if eje == "X" else (0, 12)):
                continue
            sop = sorted((min(m[0], m[2]), max(m[0], m[2])) if eje == "X" else (min(m[1], m[3]), max(m[1], m[3]))
                         for m in apoyos if (m[1] == m[3] == c if eje == "X" else m[0] == m[2] == c))
            p = a
            for s0, s1 in sop:
                if s0 > p + 1e-6 and s0 < b:
                    libres.setdefault((eje, c), []).append((p, s0))
                p = max(p, s1)
            if p < b - 1e-6:
                libres.setdefault((eje, c), []).append((p, b))
    out = []
    for (eje, c), tr in sorted(libres.items()):
        for a, b in sorted(set(tr)):
            u = out[-1] if out else None
            if u and u["eje"] == eje and u["coord"] == c and a <= u["hasta"] + 1e-6:
                u["hasta"] = max(u["hasta"], b); u["L"] = round(u["hasta"] - u["desde"], 2)
            else:
                out.append({"eje": eje, "coord": c, "desde": a, "hasta": b, "L": round(b - a, 2)})
    return out


def separaciones(cols, muros):
    """Tramos entre columnetas consecutivas sobre cada muro (incluye extremos sin columna)."""
    out = []
    for m in muros:
        d, c, a, b = _eje(m)
        s = _cols_en(m, cols)
        puntos = sorted(set([a, b] + s))
        for p, q in zip(puntos, puntos[1:]):
            sin_col = [v for v in (p, q) if v not in s]
            out.append({"muro": m[0], "desde": p, "hasta": q, "L": round(q - p, 2), "sin_columna_en": sin_col,
                        "PE": "ok" if q - p <= LIM["PE"] + 1e-6 and not sin_col else "falla",
                        "CO": "ok" if q - p <= LIM["CO"] + 1e-6 and not sin_col else "falla"})
    return out


def segmentos(con_puertas, muros):
    """Tramos de muro entre vanos -> entradas del motor (cada tramo confinado en sus extremos)."""
    seg = []
    for m in muros:
        d, c, a, b = _eje(m)
        p = a
        for va, vb in _vanos(m[0], con_puertas) + [(b, b)]:
            if va - p > 1e-6:
                ext = [(v, c) if d == "X" else (c, v) for v in (p, va)]
                seg.append({"id": f"{m[0]}[{p:.2f}-{va:.2f}]", "direccion": d, "L": round(va - p, 2), "extremos": ext})
            p = vb
    return seg


def densidad(con_puertas, cols, muros):
    """Un tramo cuenta como confinado solo si tiene columneta en sus dos extremos (E.070 20.1a)."""
    seg = segmentos(con_puertas, muros)
    cs = {(round(x, 2), round(y, 2)) for x, y in cols}
    confinado_ok = lambda s: all((round(x, 2), round(y, 2)) in cs for x, y in s["extremos"])
    base = dict(uso="vivienda", tipologia="mamposteria_confinada", N=1)
    mur_pe = [dict(s, piso=1, t=T, portante=True, confinado=confinado_ok(s), continuo_a_cimentacion=True) for s in seg]
    pe = motor.pe_19_2b(dict(base, pais="PE", Ap_p={1: 120.0}, ubicacion={"provincia": "HUANCAYO", "distrito": "HUANCAYO"},
                             perfil_suelo="S1", muros=mur_pe))
    mur_co = [dict(s, piso=1, confinado=confinado_ok(s), continuo_desde_cimentacion=True, tiene_abertura=False) for s in seg]
    co = {}
    for cub in ("losa_concreto", "liviana"):
        co[cub] = motor.co_e364(dict(base, pais="CO", ubicacion={"departamento": "Meta", "municipio": "Villavicencio"},
                                     tipo_cubierta=cub, area_cubierta=120.0, t_n={1: round(T * 1000)}, muros=mur_co),
                                )
    return {"PE": pe, "CO": co}


def main():
    cols_prop = COL_ORIG + COL_NUEVAS
    # bordes de vanos: columneta en cada jamba (E.070 20.1a: tramo enmarcado; NSR-10 E.3.4.3)
    for w, a, b, *_ in VENTANAS + PUERTAS:
        m = next(x for x in MUROS + MUROS_NUEVOS if x[0] == w)
        d, c, *_ = _eje(m)
        cols_prop += [(v, c) if d == "X" else (c, v) for v in (a, b)]
    cols_prop = sorted(set(cols_prop))

    sep_o, sep_p = separaciones(COL_ORIG, MUROS), separaciones(cols_prop, MUROS + MUROS_NUEVOS)
    res = {"limites_m": LIM, "supuestos": {"h_m": H, "t_m": T, "columneta_m": COLUMNETA, "col_aislada_m": COL_AISLADA, "viga_m": VIGA, "pisos": 1, "Ap_m2": 120.0,
                                           "PE": "Huancayo zona 3, S1", "CO": "Villavicencio Aa 0,35"},
           "original": {"separaciones": sep_o, "densidad": densidad(False, COL_ORIG, MUROS)},
           "propuesto": {"separaciones": sep_p, "densidad": densidad(True, cols_prop, MUROS + MUROS_NUEVOS)}}
    for k, apoyos in (("original", [m[1:] for m in MUROS]), ("propuesto", [m[1:] for m in MUROS + MUROS_NUEVOS] + [v[1:] for v in VIGAS + VIGAS_AMARRE])):
        area = sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1, _ in PANOS[k])
        assert abs(area - 120) < 0.1, f"los paños {k} no cubren la planta: {area:.2f} m2"
        res[k]["diafragma"] = bordes_libres(PANOS[k], apoyos)

    for k in ("original", "propuesto"):
        f = [s for s in res[k]["separaciones"] if s["PE"] == "falla" or s["CO"] == "falla"]
        print(f"\n== {k}: {len(f)} tramos con falla (límite PE {LIM['PE']:.2f} m, CO {LIM['CO']:.2f} m)")
        for s in f:
            print(f"  {s['muro']:13s} {s['desde']:5.2f}-{s['hasta']:5.2f}  L={s['L']:5.2f}  PE {s['PE']:5s} CO {s['CO']:5s}"
                  f"  sin columna en {s['sin_columna_en']}")
        print(f"  diafragma: {len(res[k]['diafragma'])} bordes de losa sin muro ni viga: "
              + "; ".join(f"{b['eje']}={b['coord']} {b['desde']:.2f}-{b['hasta']:.2f}" for b in res[k]["diafragma"]))
        d = res[k]["densidad"]
        print(f"  PE 19.2b: {d['PE']['estado']} req={d['PE'].get('requerido', 0):.4f} "
              + " ".join(f"{a}={v[0]:.4f}" for a, v in d["PE"].get("detalle", {}).items()))
        for cub, r in d["CO"].items():
            print(f"  CO E.3.6.4 ({cub}): {r['estado']} "
                  + " ".join(f"{a}: L={v[0]:.2f} / Lmin={v[1]:.2f}" for a, v in r.get("detalle", {}).items()))

    # autocomprobación de secciones contra el corpus (E.070 19.1a zonas 2-3: t >= h/20; 20.3; 20.5. NSR-10 E.4.3.2,
    # E.4.4.2 y Tabla E.3.5-1: 110 mm en zona alta, 1 piso)
    assert T >= H / 20 - 1e-9 and T * 1000 >= 110
    assert COLUMNETA[0] == T and COLUMNETA[1] >= 0.15 and COLUMNETA[0] * COLUMNETA[1] >= 0.02 - 1e-9
    assert SOLERA[0] == T and SOLERA[0] * SOLERA[1] >= 0.02 - 1e-9
    # autocomprobación: el esquema propuesto no deja tramos fuera de límite
    assert not [s for s in sep_p if "falla" in (s["PE"], s["CO"])], "el propuesto aún tiene tramos que fallan"
    assert not res["propuesto"]["diafragma"], "el propuesto aún tiene bordes de losa sin viga"
    datos = {"muros": MUROS, "muros_nuevos": MUROS_NUEVOS, "vigas": VIGAS, "vigas_amarre": VIGAS_AMARRE, "panos": PANOS, "col_orig": secciones(COL_ORIG, MUROS),
             "col_prop": secciones(cols_prop, MUROS + MUROS_NUEVOS), "viga": VIGA, "solera": SOLERA, "ventanas": VENTANAS,
             "puertas": PUERTAS, "H": H, "T": T, "revision": res}
    html = (AQUI / "visor_plantilla.html").read_text(encoding="utf-8").replace("/*DATOS*/", json.dumps(datos, default=str))
    # visor_artifact.html: cuerpo sin envoltura (la publicación como Artifact la agrega); visor.html: con envoltura, para abrir local
    (AQUI / "visor_artifact.html").write_text(html, encoding="utf-8")
    cab = ('<!doctype html>\n<html lang="es">\n<meta charset="utf-8">\n'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')
    (AQUI / "visor.html").write_text(cab + html + "\n</html>\n", encoding="utf-8")
    (AQUI / "revision.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


if __name__ == "__main__":
    assert bordes_libres([(0, 0, 6, 10, "X"), (6, 0, 12, 10, "X")], []) == [{"eje": "Y", "coord": 6, "desde": 0, "hasta": 10, "L": 10}]
    assert bordes_libres([(0, 0, 6, 10, "X"), (6, 0, 12, 10, "X")], [(6, 0, 6, 10)]) == []
    main()
