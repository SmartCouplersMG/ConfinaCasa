"""Cantidades de obra ESTIMADAS de la casa, sacadas del mismo modelo del 3D (app/modelo3d.py), para que planos, 3D y
cantidades cuadren. Pedido de Sergio, 3-dic-2026.

    import cantidades
    q = cantidades.cantidades(proyecto, cubierta=None)   # dict: acero, concreto, ladrillo, mortero, supuestos
    python -I -X utf8 app/cantidades.py                  # autoprueba

Acero: cada barra, estribo o malla dibujada en el 3D. Largo de corte = largo del eje de la barra tal como la dibuja el
modelo (con sus ganchos, doblados por el radio del modelo, y con el traslapo de cada empalme, que el modelo ya pone en las
dos barras que se empalman); estribo = largo de su plantilla (lados, dobleces y ganchos). Las barras iguales (mismo
elemento, piso, ejes, diámetro, largo y forma) llevan la misma MARCA, que también sale en la ficha de cada barra del 3D
(modelo3d llama a `marcar`). Masa por metro = 7850 kg/m³ × área nominal (supuesto rotulado: la masa nominal de las tablas
de barras no está en los pasajes aprobados).
Concreto: volumen de cada pieza de concreto del 3D; la losa aligerada o PlacaFácil se descuenta (placa + nervios).
Ladrillo: Bloque N° 5 Santafé en los dos países (pedido de Sergio), DATO DEL FABRICANTE, no norma; área neta = cara de las
piezas de ladrillo del 3D (los vanos, columnetas y vigas ya no son ladrillo) más las cuchillas.
Desperdicios: supuestos rotulados (5 %), no norma.
"""
import io
import math
import sys
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent / "motor"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

RHO_ACERO = 7850.0                                    # kg/m³ (supuesto rotulado)
DESPERDICIO = {"acero": 5, "concreto": 5, "ladrillo": 5, "mortero": 5}   # % (supuesto rotulado)
# Mortero: DECIDIDO por Sergio el 5-dic-2026 que queda en 5 %, el mismo parejo del resto, y no en el
# 10 % de la tabla II.1.9 de CAPECO. Antes salía sin desperdicio.
BLOQUE5 = {"tipo": "Bloque N°5 Santafé (BL5)", "largo_m": 0.330, "ancho_m": 0.115, "alto_m": 0.230, "peso_kg": 6.2,
           "unidades_por_m2": 12.25, "junta_m": 0.010, "resistencia_MPa": 3.0, "perforacion": "horizontal (PH)",
           "aplicacion": "muros divisorios (según la ficha)", "normas": "ASTM C56, C212, C216",
           "fuente": "Santafe-FT-Bloque5 (fabricante, no norma)"}
DIAM = {"CO": {0.004: "4,0 mm", 0.0064: "No. 2", 0.0095: "No. 3", 0.0127: "No. 4", 0.0159: "No. 5", 0.0191: "No. 6"},
        "PE": {0.004: "4,0 mm", 0.006: "6 mm", 0.00635: "1/4\"", 0.008: "8 mm", 0.0095: "3/8\"", 0.0127: "1/2\"",
               0.0159: "5/8\""}}
# prefijo de marca y nombre por pieza que contiene el acero (padre)
PIEZA = {"columna": ("C", ("columneta", "columna de confinamiento")), "viga": ("VA", ("viga de amarre", "solera")),
         "cimiento": ("VC", ("viga de cimentación", "cimiento corrido")), "dintel": ("D", ("dintel", "dintel")),
         "losa": ("L", ("losa", "losa")), "sobrecimiento": ("SC", ("sobrecimiento", "sobrecimiento")),
         "viga_cierre": ("VI", ("viga de cierre", "viga solera inclinada"))}
ORDEN = ["cimiento", "sobrecimiento", "columna", "viga", "dintel", "losa", "viga_cierre"]


def _diam(pais, db):
    return next((v for k, v in DIAM[pais].items() if abs(k - db) < 1e-5), f"{db * 1000:.1f} mm".replace(".", ","))


def _kg_m(db):
    return RHO_ACERO * math.pi * db ** 2 / 4


def _plen(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def _tramos(pts, db):
    """Lados rectos de una barra dibujada (los dobleces vienen como segmentos cortos y se descartan)."""
    out, cur, u0 = [], 0.0, None
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q)
        if L < 1e-9:
            continue
        u = tuple((b - a) / L for a, b in zip(p, q))
        if u0 is not None and sum(a * b for a, b in zip(u, u0)) > 0.9999:
            cur += L
        else:
            if cur:
                out.append(cur)
            cur = L
        u0 = u
    out.append(cur)
    return [x for x in out if x > 3 * db]


def _cm(v):
    return f"{v * 100:.1f}".replace(".", ",")


def _figura(pts, db):
    """Patas rectas en cm al eje de la barra, con el ángulo de cada doblez (convención de despiece por figura)."""
    segs, out = [], []
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q)
        if L > 1e-9:
            segs.append((L, tuple((b - a) / L for a, b in zip(p, q))))
    lados, cur, u0, u_ini = [], 0.0, None, None
    for L, u in segs:                                      # lados rectos con su dirección de entrada y salida
        if u0 is not None and sum(a * b for a, b in zip(u, u0)) > 0.9999:
            cur += L
        else:
            if cur:
                lados.append((cur, u_ini, u0))
            cur, u_ini = L, u
        u0 = u
    lados.append((cur, u_ini, u0))
    lados = [x for x in lados if x[0] > 3 * db]
    for k, (L, ui, uo) in enumerate(lados):
        if k:
            c = max(-1.0, min(1.0, sum(a * b for a, b in zip(lados[k - 1][2], ui))))
            out.append(f"{round(math.degrees(math.acos(c)) / 5) * 5:.0f}°")
        out.append(_cm(L))
    return " · ".join(out)


def _forma_barra(pts, db):
    n = len(_tramos(pts, db))
    return {1: "recta", 2: "L", 3: "U"}.get(n, f"{n} lados")


def _zonas(pos, nivel=False):
    """Estribos por zonas, de abajo arriba (o de un extremo al otro): '1 E a 5,0 + 7 E @ 10 + …' (cm desde la cara de abajo o
    del apoyo; con nivel=True, el primero por su nivel en m, 'N-0,15'). Las separaciones se
    redondean al cm (el modelo corre algún estribo 2–16 mm para que no choque con otra barra)."""
    pos = sorted(pos)
    if not pos:
        return ""
    out, n, s0 = [f"1 E en N{pos[0]:+.2f}".replace(".", ",") if nivel else f"1 E a {_cm(pos[0])}"], 0, None
    for a, b in zip(pos, pos[1:]):
        s = round((b - a) * 100)
        if s == s0:
            n += 1
        else:
            if n:
                out.append(f"{n} E @ {s0:.0f}")
            n, s0 = 1, s
    if n:
        out.append(f"{n} E @ {s0:.0f}")
    return " + ".join(out)


class _Ejes:
    """Ejes de la lámina (lamina._ejes): x numerados, y con letras, con los muros del proyecto."""

    def __init__(self, p):
        import lamina as LA
        self.xs, self.ys = LA._ejes(p["muros"])
        self.letra = LA._letra

    def _x(self, v, tol=0.16):
        k = min(range(len(self.xs)), key=lambda i: abs(self.xs[i] - v), default=None)
        return str(k + 1) if k is not None and abs(self.xs[k] - v) <= tol else f"x={v:.2f}".replace(".", ",")

    def _y(self, v, tol=0.16):
        k = min(range(len(self.ys)), key=lambda i: abs(self.ys[i] - v), default=None)
        return self.letra(k) if k is not None and abs(self.ys[k] - v) <= tol else f"y={v:.2f}".replace(".", ",")

    def _rango(self, lista, a, b, nombre, pasa):
        ks = [i for i, v in enumerate(lista) if a - 0.16 <= v <= b + 0.16]
        return f"{nombre(ks[0])}-{nombre(ks[-1])}" if len(ks) > 1 else nombre(ks[0]) if ks else pasa

    def de(self, caja):
        (x0, y0, _), (x1, y1, _) = caja
        dx, dy, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
        if max(dx, dy) < 0.6:                              # columna o pieza corta: el cruce de ejes
            return f"{self._y(cy)} / {self._x(cx)}"
        if dx >= dy:                                       # a lo largo de x: tramo de ejes numerados sobre un eje con letra
            return f"{self._rango(self.xs, x0, x1, lambda i: str(i + 1), f'x {x0:.2f}-{x1:.2f}'.replace(".", ","))} / {self._y(cy)}"
        return f"{self._rango(self.ys, y0, y1, self.letra, f'y {y0:.2f}-{y1:.2f}'.replace(".", ","))} / {self._x(cx)}"


def _caja(e):
    f = e["forma"]
    if f["tipo"] == "caja":
        return f["min"], f["max"]
    if f["tipo"] == "prisma" and f.get("eje") == "z":
        xs, ys = [q[0] for q in f["poligono"]], [q[1] for q in f["poligono"]]
        return [min(xs), min(ys), f["desde"]], [max(xs), max(ys), f["hasta"]]
    if f["tipo"] == "prisma":                             # viga de cierre inclinada: polígono (u, z) extruido en x o y
        us, zs = [q[0] for q in f["poligono"]], [q[1] for q in f["poligono"]]
        if f["eje"] == "x":
            return [f["desde"], min(us), min(zs)], [f["hasta"], max(us), max(zs)]
        return [min(us), f["desde"], min(zs)], [max(us), f["hasta"], max(zs)]
    return None


def _area(pol):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pol, pol[1:] + pol[:1]))) / 2


def _vol(f):
    if f["tipo"] == "caja":
        return math.prod(f["max"][i] - f["min"][i] for i in range(3))
    return (_area(f["poligono"]) - sum(_area(h) for h in f.get("huecos") or [])) * (f["hasta"] - f["desde"])



# ------------------------------------------------- techo y entrepiso: lo que no es concreto, acero ni ladrillo de muro
# Cifras del fabricante (no norma) y supuestos declarados. Las cantidades salen de las piezas del mismo modelo 3D.
BLOQUELON = {"un_m2": 4.93, "kg_un": 10.0, "medidas": "800 × 228 × 77 mm",
             "fuente": "Manual PlacaFácil Santafé, feb. 2026, p. 4: 4,93 unidades/m², 10 kg (fabricante, no norma)"}
PERFIL_PF = {"kg_m": 4.77,
             "fuente": "Manual PlacaFácil Santafé, feb. 2026, p. 5: Perfil Entrepiso h = 9 cm, 4,77 kg/m (fabricante)"}
ALIGERANTE = {"largo_m": 0.30, "sep_m": 0.40,
              "fuente": "SUPUESTO: ladrillo de techo de 0,30 m de largo entre viguetas; el largo real lo da el proveedor"}
TEJA_TRASLAPO = 0.10     # SUPUESTO: 10 % de más por traslapos y cortes; el formato de la teja lo define el proveedor


def _largo_pieza(f):
    """Largo de una pieza alargada: la arista mayor de su caja, o la altura de extrusión del prisma."""
    if f["tipo"] == "prisma":
        return abs(f["hasta"] - f["desde"])
    return max(f["max"][i] - f["min"][i] for i in range(3))


def _ancho_inclinado(f):
    """Para un faldón de teja: el lado mayor de su sección, que es el largo del agua medido sobre la pendiente."""
    pol = f["poligono"]
    return max(math.dist(a, b) for a, b in zip(pol, pol[1:] + pol[:1]))


def _kg_m_correa(h_mm, b_mm, e_mm):
    """Masa del perfil tubular en el catálogo Metaltub ya transcrito (04_reglas/tablas); None si no está esa medida."""
    import csv
    f = AQUI.parent / "04_reglas" / "tablas" / "TAB-ACESCO-Metaltub.csv"
    if not f.exists():
        return None
    for r in csv.DictReader(io.open(f, encoding="utf-8")):
        if (float(r["H_mm"]), float(r["B_mm"]), float(r["t_mm"])) == (h_mm, b_mm, e_mm):
            return float(r["peso_negro_kg_m"])
    return None


def cubierta_entrepiso(proyecto, cubierta=None, mod=None):
    """Teja, correas y el aligeramiento del entrepiso: lo que `cantidades` no cuenta porque no es concreto, acero ni
    ladrillo de muro. Mismas piezas del modelo 3D que dibujan los planos; cada fila dice de dónde sale su factor."""
    import modelo3d as M3
    mod = mod or M3.modelo3d(proyecto, cubierta=cubierta)
    els = mod["elementos"]
    filas, avisos = [], []

    teja_m2 = sum(_ancho_inclinado(e["forma"]) * _largo_pieza(e["forma"])
                  for e in els if e["grupo"] == "teja")
    if teja_m2:
        filas.append({"insumo": "teja de cubierta", "cantidad": round(teja_m2 * (1 + TEJA_TRASLAPO), 2),
                      "unidad": "m2", "grupo": "Techo",
                      "fuente": f"faldones del modelo 3D ({teja_m2:.2f} m² de superficie inclinada) "
                                f"+ {TEJA_TRASLAPO:.0%} por traslapos y cortes (SUPUESTO)"})
        avisos.append("la teja se pide por m² de superficie inclinada; el traslapo depende del formato de la teja "
                      "que se compre, así que el 10 % de más es un supuesto de la app.")

    correa_ml = sum(_largo_pieza(e["forma"]) for e in els if e["grupo"] == "correa")
    if correa_ml:
        import memoria as MEM
        c = MEM.correa_elegida(proyecto, cubierta)
        kg_m = _kg_m_correa(c["h_mm"], c["b_mm"], c["e_mm"]) if c else None
        perfil = (f"{c['nombre']} {c['h_mm']:.0f} × {c['b_mm']:.0f} × {c['e_mm']} mm" if c else "perfil sin elegir")
        if kg_m:
            filas.append({"insumo": "perfil tubular para correa", "cantidad": round(correa_ml * kg_m, 1),
                          "unidad": "kg", "grupo": "Techo",
                          "fuente": f"{correa_ml:.2f} ml de correa del modelo 3D × {kg_m} kg/m del catálogo "
                                    f"Metaltub ya transcrito · perfil elegido en la memoria: {perfil}"})
        else:
            filas.append({"insumo": "perfil tubular para correa", "cantidad": round(correa_ml, 2), "unidad": "ml",
                          "grupo": "Techo", "fuente": f"correas del modelo 3D · perfil {perfil}, sin kg/m en el "
                                                      f"catálogo: la cantidad queda en metros"})

    tipo, _ = M3._tipo_losa(proyecto)
    area_losa = sum((_area(e["forma"]["poligono"]) - sum(_area(h) for h in e["forma"].get("huecos") or []))
                    for e in els if e["grupo"] == "losa")
    if area_losa and tipo == "placafacil":
        perfil_ml = sum(_largo_pieza(e["forma"]) for e in els if e["grupo"] == "perfil")
        if perfil_ml:
            filas.append({"insumo": "perfil entrepiso placafacil", "cantidad": round(perfil_ml, 2),
                          "unidad": "ml", "grupo": "Entrepiso",
                          "fuente": f"perfiles del modelo 3D a 0,89 m entre ejes; {PERFIL_PF['kg_m']} kg/m, "
                                    f"unos {round(perfil_ml * PERFIL_PF['kg_m'])} kg · {PERFIL_PF['fuente']}"})
        filas.append({"insumo": "bloquelon",
                      "cantidad": math.ceil(area_losa * BLOQUELON["un_m2"]), "unidad": "unidad",
                      "grupo": "Entrepiso",
                      "fuente": f"{area_losa:.2f} m² de losa × {BLOQUELON['un_m2']} un/m² · {BLOQUELON['fuente']}"})
    elif area_losa and tipo == "aligerada":
        al = (proyecto.get("losa_aligerada") or {})
        sep = (al.get("separacion_viguetas_mm") or ALIGERANTE["sep_m"] * 1000) / 1000
        un = math.ceil(area_losa / (sep * ALIGERANTE["largo_m"]))
        filas.append({"insumo": "ladrillo de techo", "cantidad": un, "unidad": "unidad",
                      "grupo": "Entrepiso",
                      "fuente": f"{area_losa:.2f} m² de losa, viguetas a {sep:.2f} m · {ALIGERANTE['fuente']}"})
    elif area_losa:
        avisos.append("la losa es maciza: no lleva piezas de aligeramiento, y su concreto y su acero ya están contados.")
    return {"filas": filas, "avisos": avisos, "tipo_losa": tipo, "area_losa_m2": round(area_losa, 2),
            "nota": "El concreto y el acero de la losa (torta o maciza, malla y viguetas) ya van en el concreto y en "
                    "el acero; aquí solo va lo que no es ninguno de los dos."}



TIPO = {"columna": "CT", "vigueta": "VT"}                # piezas que se agrupan por tipo (como un despiece por tipo)


def marcar(mod, p):
    """Agrupa el acero del modelo en marcas y escribe `marca` en cada elemento de acero (y en su ficha). Devuelve la lista
    de barras del despiece. Marca = prefijo de la pieza + piso + número, en orden estable (pieza, ejes o tipo, diámetro, largo).
    Columnetas y viguetas se agrupan por TIPO: las que llevan las mismas barras (diámetro, largo, figura) y los mismos
    estribos por zona son un tipo (CT1-1, VT2-1…); sus marcas cuentan todas las piezas del tipo y llevan las ubicaciones."""
    pais, ip = mod["pais"], 0 if mod["pais"] == "CO" else 1
    els = mod["elementos"]
    por_id = {e["id"]: e for e in els}
    ejes = _Ejes(p)
    tipos = cols = None
    unidades = {}                                         # pieza (columna, vigueta o elemento) -> sus renglones de acero
    for e in sorted(els, key=lambda e: e["forma"]["tipo"] != "barra"):   # barras primero: los estribos buscan su vigueta
        if e["grupo"] != "acero" or not e.get("padre"):
            continue
        f, pz = e["forma"], por_id[e["padre"]]
        g = pz["grupo"]
        elemento = PIEZA.get(g, ("X", (g, g)))[1][ip]
        if g == "columna":
            if tipos is None:
                import lamina as LA
                tipos = LA._tipos(p.get("columnas") or [])
                cols = {(int(c["piso"]), round(float(c["x"]), 3), round(float(c["y"]), 3)): c for c in p.get("columnas") or []}
            r = (pz.get("ref") or "").split(":")
            c = cols.get((int(r[1]), round(float(r[2]), 3), round(float(r[3]), 3))) if len(r) == 4 else None
            if c:
                import lamina as LA
                elemento += " " + tipos[LA._clave(c)]
        cj = _caja(pz)
        donde = "todo el nivel" if g == "losa" else ejes.de(cj) if cj else "—"
        clase, unidad = g, e["id"]
        if g == "columna":
            unidad = pz["id"]
        if g == "viga_cierre":                            # las dos aguas de una culata son una pieza (la línea del muro)
            fz = pz["forma"]
            unidad = ("cierre", fz["eje"], round(fz["desde"], 3), round(fz["hasta"], 3))
            linea = [x for x in els if x["grupo"] == "viga_cierre" and (x["forma"]["eje"], round(x["forma"]["desde"], 3),
                                                                        round(x["forma"]["hasta"], 3)) == unidad[1:]]
            cj = (lambda cs: ([min(c[0][i] for c in cs) for i in range(3)], [max(c[1][i] for c in cs) for i in range(3)]))([_caja(x) for x in linea])
            donde = ejes.de(cj)
        if g == "losa":
            if "igueta" in e["ficha"]["titulo"]:
                clase, elemento = "vigueta", "vigueta"
                if f["tipo"] == "barra":
                    (x0, y0, z0), (x1, y1, _) = f["puntos"][0], f["puntos"][-1]
                    lat = ("y", y0, (x0 + x1) / 2) if abs(x1 - x0) >= abs(y1 - y0) else ("x", x0, (y0 + y1) / 2)
                    donde = ejes.de(([min(x0, x1), min(y0, y1), z0], [max(x0, x1), max(y0, y1), z0]))
                else:
                    i0 = f["instancias"][0]
                    ax_ = 0 if f["normal"] == "x" else 1
                    mid = (min(i[ax_] for i in f["instancias"]) + max(i[ax_] for i in f["instancias"])) / 2
                    lat = ("y", i0[1], mid) if f["normal"] == "x" else ("x", i0[0], mid)
                unidad = (pz["id"], lat[0], round(lat[1], 3), round(lat[2], 3))   # una vigueta: su línea y su paño
                unidad = next((k for k in unidades if isinstance(k, tuple) and k[:2] == unidad[:2] and abs(k[2] - unidad[2]) < 0.03
                               and abs(k[3] - unidad[3]) < 0.3), unidad)   # estribos con las barras de su vigueta (± 3 cm, ± 0,3 m)
            elif f["tipo"] == "barra":
                elemento = "malla de la losa"
        diam = _diam(pais, f["db"])
        u = unidades.setdefault(unidad, {"g": g, "clase": clase, "piso": e["piso"], "elemento": elemento, "donde": donde, "items": []})
        if donde != "todo el nivel" and u["donde"] in ("todo el nivel", "—"):
            u["donde"] = donde
        if f["tipo"] == "barra":
            largo = _plen(f["puntos"])
            fig, fb = _figura(f["puntos"], f["db"]), _forma_barra(f["puntos"], f["db"])
            u["items"].append({"diam": diam, "largo": round(largo, 2), "forma": fb if fb == "recta" else f"{fb} ({fig} cm)",
                               "figura": fig, "n": 1, "id": e["id"], "db": f["db"], "pos": None})
        elif f["tipo"] == "estribos":
            T = f["plantilla"]
            ax = {"z": 2, "x": 0, "y": 1}[f["normal"]]
            base = 0.0 if clase == "columna" else cj[0][ax] if cj else 0.0
            if clase == "vigueta":                         # el vano de la vigueta: desde el primer estribo menos 5 cm
                base = min(i[ax] for i in f["instancias"]) - 0.05
            u["items"].append({"diam": diam, "largo": round(_plen(T), 2),
                               "forma": f"estribo cerrado {2 * f['a'] * 1000 + f['db'] * 1000:.0f} × {2 * f['b'] * 1000 + f['db'] * 1000:.0f} mm "
                                        "(exterior de la barra)", "figura": _figura(T, f["db"]), "n": len(f["instancias"]), "id": e["id"],
                               "db": f["db"], "pos": [i[ax] - base for i in f["instancias"]], "clase": clase})
        elif f["tipo"] == "rectas":                       # mallas: una marca por largo
            nombre = ("malla" if g == "losa" else elemento) + (" (torta inferior)" if "Torta" in e["ficha"]["titulo"] else "")
            u["elemento"] = nombre
            for sg in f["segs"]:
                u["items"].append({"diam": diam, "largo": round(math.dist(sg[:3], sg[3:]), 2), "forma": "recta", "figura": "",
                                   "n": 1, "id": e["id"], "db": f["db"], "pos": None})

    def _junta(items):                                    # renglones iguales de una pieza (estribos de varias familias, barras)
        out = {}
        for it in items:
            k = (it["diam"], it["largo"], it["forma"], it["figura"], it["pos"] is not None)
            o = out.setdefault(k, {**it, "n": 0, "ids": [], "pos": [] if it["pos"] is not None else None})
            o["n"] += it["n"]
            o["ids"].append(it["id"])
            if it["pos"] is not None:
                o["pos"] += it["pos"]
        for o in out.values():
            o["zonas"] = _zonas(o["pos"], o["clase"] == "columna") if o["pos"] is not None else ""
        return list(out.values())

    # tipos de columneta y de vigueta: misma firma = mismo tipo
    firma_tipo, tipo_de, cuenta_t = {}, {}, defaultdict(int)
    orden_u = sorted(unidades, key=lambda k: (unidades[k]["piso"], unidades[k]["clase"], unidades[k]["donde"], str(k)))
    for k in orden_u:
        u = unidades[k]
        u["renglones"] = _junta(u["items"])
        if u["clase"] not in TIPO:
            continue
        firma = (u["clase"], u["piso"], u["elemento"],
                 tuple(sorted((r["diam"], r["largo"], r["figura"], r["n"], r["zonas"]) for r in u["renglones"])))
        if firma not in firma_tipo:
            cuenta_t[(u["clase"], u["piso"])] += 1
            firma_tipo[firma] = f"{TIPO[u['clase']]}{u['piso']}-{cuenta_t[(u['clase'], u['piso'])]}"
        tipo_de[k] = firma_tipo[firma]

    grupos = {}
    for k in orden_u:
        u = unidades[k]
        tipo = tipo_de.get(k)
        for r in u["renglones"]:
            gk = (u["g"], u["piso"], u["elemento"], tipo or u["donde"], r["diam"], r["largo"], r["forma"], r["figura"], r["zonas"])
            q = grupos.setdefault(gk, {"n": 0, "ids": [], "ubic": [], "piezas": set(), "tipo": tipo, "db": r["db"], "clase": u["clase"]})
            q["n"] += r["n"]
            q["ids"] += r["ids"]
            q["piezas"].add(k)
            if u["donde"] not in q["ubic"]:
                q["ubic"].append(u["donde"])
    filas, cuenta = [], defaultdict(int)
    for k in sorted(grupos, key=lambda k: (k[1], ORDEN.index(k[0]) if k[0] in ORDEN else 99, k[2], k[3], k[4], -k[5], k[6], k[7])):
        g, piso, elemento, donde, diam, largo, forma, figura, zonas = k
        pref = PIEZA.get(g, ("X",))[0]
        cuenta[(pref, piso)] += 1
        marca = f"{pref}{piso}-{cuenta[(pref, piso)]:02d}"
        q = grupos[k]
        npz = len(q["piezas"])
        fila = {"marca": marca, "clase": q["clase"], "elemento": elemento, "piso": piso, "ejes": ", ".join(q["ubic"]) if q["tipo"] else donde,
                "tipo": q["tipo"], "piezas": npz if q["tipo"] else None, "n_por_pieza": q["n"] // npz if q["tipo"] else None,
                "diam": diam, "n": q["n"], "largo_m": largo, "largo_cm": round(largo * 100, 1),
                "L_total_cm": round(q["n"] * largo * 100, 1), "forma": forma, "figura_cm": figura, "zonas_cm": zonas,
                "kg": round(q["n"] * largo * _kg_m(q["db"]), 4), "db_m": q["db"], "ids": q["ids"]}   # se redondea solo al mostrar
        filas.append(fila)
        for i in dict.fromkeys(q["ids"]):
            por_id[i].setdefault("marcas", []).append(marca)
    for e in els:
        if e.get("marcas"):
            e["marca"] = ", ".join(e.pop("marcas"))
            e["ficha"]["medidas"] = [["Marca (despiece)", e["marca"]]] + [m for m in e["ficha"]["medidas"] if m[0] != "Marca (despiece)"]
    return filas


CLASE_CUADRO = [("cimiento", "Cimentación"), ("sobrecimiento", "Sobrecimiento"), ("columna", "Columnetas"),
                ("viga", "Vigas de amarre"), ("dintel", "Dinteles"), ("vigueta", "Viguetas"), ("losa", "Losa (mallas)"),
                ("viga_cierre", "Vigas de cierre")]


def cuadro(filas):
    """Cuadro de acero por tipo de elemento, con subtotal por diámetro de cada grupo y total."""
    out = []
    for clase, nombre in CLASE_CUADRO:
        fs = [f for f in filas if f["clase"] == clase]
        if not fs:
            continue
        sub = defaultdict(float)
        for f in fs:
            sub[f["diam"]] += f["kg"]
        out.append({"grupo": nombre, "marcas": [f["marca"] for f in fs], "subtotal_kg": {d: round(v, 4) for d, v in sub.items()},
                    "kg": round(sum(sub.values()), 4)})
    return out


def cantidades(proyecto, cubierta=None, mod=None):
    """Cantidades estimadas del proyecto, con el modelo del 3D (o `mod` si ya está hecho, con sus marcas)."""
    import modelo3d as M
    p = proyecto
    if mod is None:
        mod = M.modelo3d(p, cubierta=cubierta)
    pais, ip = mod["pais"], 0 if mod["pais"] == "CO" else 1
    els = mod["elementos"]
    filas = [{k: v for k, v in f.items() if k not in ("ids", "db_m")} for f in (marcar(mod, p) if not any(e.get("marca") for e in els)
                                                                               else _filas_de(mod, p))]
    por_d = defaultdict(lambda: {"m": 0.0, "kg": 0.0})
    for f in filas:
        por_d[f["diam"]]["m"] += f["n"] * f["largo_m"]
        por_d[f["diam"]]["kg"] += f["kg"]
    # un solo total, con precisión interna: la suma de las marcas. Cada documento redondea solo al mostrar.
    por_d = {d: {"m": round(v["m"], 4), "kg": round(v["kg"], 4)} for d, v in por_d.items()}
    total = round(sum(f["kg"] for f in filas), 4)

    # concreto
    tipo_l = M._tipo_losa(p)[0]
    conc = defaultdict(float)
    nombres = {g: M.NOMBRES[g][ip] for g in M.NOMBRES}
    sup_losa = []
    for e in els:
        g = e["grupo"]
        if g not in M.CONCRETO | {"contrapiso", "viga_cierre"}:
            continue
        v = _vol(e["forma"])
        if g == "losa" and tipo_l != "maciza":
            h = e["forma"]["hasta"] - e["forma"]["desde"]
            area = v / h
            if tipo_l == "placafacil":
                import lamina as LA
                v = area * LA.PLACAFACIL["torta_mm"][0] / 1000
                sup_losa = [f"Losa PlacaFácil: concreto = área × torta de {LA.PLACAFACIL['torta_mm'][0]} mm (fabricante); el perfil "
                            "y el bloquelón no son concreto"]
            else:
                import lamina as LA
                la = p.get("losa_aligerada") if isinstance(p.get("losa_aligerada"), dict) else {}
                placa = float(la.get("placa_mm") or 50) / 1000
                bv = float(la.get("vigueta_mm") or 100) / 1000
                sep = LA._sep_viguetas(p)[0]
                v = area * (placa + (h - placa) * bv / sep)
                sup_losa = [f"Losa aligerada: concreto = área × (placa {placa * 1000:.0f} mm + nervios de {bv * 1000:.0f} mm a "
                            f"{sep * 1000:.0f} mm en el resto del espesor); el ladrillo o casetón de aligerar no se cuenta"]
        conc[(nombres.get(g, g), e["piso"])] += v
    concreto = [{"elemento": k[0], "piso": k[1], "m3": round(v, 3)} for k, v in sorted(conc.items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    conc_tot = round(sum(conc.values()), 2)

    # ladrillo (Bloque N° 5) y mortero de pega
    area = 0.0
    for e in els:
        f = e["forma"]
        if e["grupo"] in ("muro", "divisorio") and f["tipo"] == "caja" and e.get("mamposteria"):
            i = 0 if e["mamposteria"]["eje"] == "x" else 1
            area += (f["max"][i] - f["min"][i]) * (f["max"][2] - f["min"][2])
        elif e["grupo"] in ("muro", "divisorio") and e.get("inclinado"):     # muro inclinado (prisma en planta): largo × alto
            area += e["inclinado"]["largo"] * (f["hasta"] - f["desde"])
        elif e["grupo"] == "cuchilla" and f["tipo"] == "prisma":
            area += _area(f["poligono"])
    b = BLOQUE5
    uds = area * b["unidades_por_m2"]
    dl = DESPERDICIO["ladrillo"]
    junta_m3_m2 = (1 - b["unidades_por_m2"] * b["largo_m"] * b["alto_m"]) * b["ancho_m"]
    ladrillo = {"tipo": b["tipo"], "area_muro_m2": round(area, 2), "unidades_por_m2": b["unidades_por_m2"],
                "unidades": math.ceil(uds), "desperdicio_pct": dl, "unidades_con_desperdicio": math.ceil(uds * (1 + dl / 100)),
                "peso_kg": round(math.ceil(uds) * b["peso_kg"]), "medidas_cm": "33,0 × 11,5 × 23,0", "fuente": b["fuente"]}
    mortero = round(area * junta_m3_m2, 3)

    da, dc = DESPERDICIO["acero"], DESPERDICIO["concreto"]
    supuestos = [
        "Cantidades ESTIMADAS a partir del modelo 3D: no reemplazan el despiece ni el presupuesto del ingeniero.",
        f"Masa del acero = {RHO_ACERO:.0f} kg/m³ × área nominal de la barra (supuesto: la tabla de masas nominales no está en los "
        "pasajes aprobados).",
        "Largo de corte = largo del eje de la barra dibujada en el 3D, con sus ganchos y con el traslapo de cada empalme "
        "(ganchos, traslapos y estribos son los de motor/especificacion.py y del 3D; lo supuesto está rotulado en la ficha de cada barra).",
        "Despiece: figuras en cm al eje de la barra (patas rectas, sin el arco del doblez, con el ángulo de cada doblez); "
        "L de corte en cm con dobleces y ganchos; estribos por zonas 'n E @ s' (piezas y separación en cm, desde la cara de abajo "
        "o del apoyo). Columnetas y viguetas con las mismas barras y estribos se agrupan en un tipo (CT, VT).",
        "Las barras de las columnetas que siguen en el piso de arriba se cuentan en el piso donde arrancan.",
        "Mallas (losa, torta) como barras rectas sueltas, sin traslapos ni desperdicio de corte.",
        "Grafiles o refuerzo en juntas (opción no regulada) no se cuentan.",
        f"Desperdicio supuesto, no norma: acero {da} %, concreto {dc} %, ladrillo {dl} %.",
        f"Ladrillo: {b['tipo']} en los dos países (pedido de Sergio): {b['medidas_cm'] if 'medidas_cm' in b else '33,0 × 11,5 × 23,0'} cm, "
        f"{b['peso_kg']} kg, {b['unidades_por_m2']} un/m² con junta de 1 cm, perforación {b['perforacion']}, {b['resistencia_MPa']} MPa "
        f"promedio; la ficha lo da para {b['aplicacion']}. Dato del fabricante, no norma: el ingeniero confirma si sirve para muros de carga.",
        "Área de muro neta: caras de las piezas de ladrillo del 3D (sin vanos, columnetas, vigas ni dinteles), más las cuchillas.",
        f"Mortero de pega estimado: solo las juntas de 1 cm ({junta_m3_m2 * 1000:.1f} L/m² con el espesor del bloque); sin pañete, "
        "sin relleno de perforaciones y sin desperdicio.",
        "Concreto del cimiento corrido de Perú: medidas ilustrativas del 3D (lo dimensiona el ingeniero)." if pais == "PE" else
        "Concreto de la viga de cimentación y del sobrecimiento con las medidas de la especificación y el fondo supuesto del 3D.",
        "Correas, teja y perfiles de la losa: no se cuentan aquí (la cubierta está en la memoria).",
    ] + sup_losa
    return {"pais": pais, "acero": {"barras": filas, "cuadro": cuadro(filas), "por_diametro": por_d, "total_kg": total,
                                    "desperdicio_pct": da, "total_kg_con_desperdicio": round(total * (1 + da / 100), 4)},
            "concreto": concreto, "concreto_total_m3": conc_tot, "concreto_desperdicio_pct": dc,
            "concreto_total_con_desperdicio_m3": round(conc_tot * (1 + dc / 100), 2),
            "ladrillo": ladrillo, "mortero_m3": mortero, "mortero_desperdicio_pct": DESPERDICIO["mortero"],
            "mortero_m3_con_desperdicio": round(mortero * (1 + DESPERDICIO["mortero"] / 100), 3),
            "mortero_nota": "estimado: solo juntas de pega", "supuestos": supuestos}


def _filas_de(mod, p):
    """El modelo ya trae marcas (modelo3d llamó a marcar): se rehacen las filas sobre una copia sin marcas."""
    import copy
    m2 = copy.deepcopy(mod)
    for e in m2["elementos"]:
        e.pop("marca", None)
    return marcar(m2, p)


def _autoprueba():
    import json
    import time
    import modelo3d as M
    raiz = AQUI.parent
    t0 = time.time()
    casos = {"ejemplo_co": M.ejemplo("CO"), "ejemplo_pe": M.ejemplo("PE")}
    for nombre, p in casos.items():
        mod = M.modelo3d(p)
        q = cantidades(p, mod=mod)
        ac = q["acero"]
        # 1. toda barra, estribo y malla del modelo está en una marca, y la masa cuadra con la suma del modelo
        acero = [e for e in mod["elementos"] if e["grupo"] == "acero"]
        assert all(e.get("marca") for e in acero), "acero sin marca"
        kg_mod = 0.0
        for e in acero:
            f = e["forma"]
            L = (_plen(f["puntos"]) if f["tipo"] == "barra" else _plen(f["plantilla"]) * len(f["instancias"])
                 if f["tipo"] == "estribos" else sum(math.dist(s[:3], s[3:]) for s in f["segs"]))
            kg_mod += L * _kg_m(f["db"])
        assert abs(kg_mod - ac["total_kg"]) < 0.01 * kg_mod + 0.5, (kg_mod, ac["total_kg"])
        # 2. marcas únicas y estables (dos corridas dan lo mismo)
        ms = [f["marca"] for f in ac["barras"]]
        assert len(ms) == len(set(ms))
        q2 = cantidades(p)
        assert [(f["marca"], f["n"], f["largo_m"]) for f in q2["acero"]["barras"]] == [(f["marca"], f["n"], f["largo_m"]) for f in ac["barras"]]
        # 3. concreto = suma de volúmenes; ladrillo = área × 12,25
        assert q["concreto_total_m3"] > 0 and abs(sum(c["m3"] for c in q["concreto"]) - q["concreto_total_m3"]) < 0.02
        L_ = q["ladrillo"]
        assert L_["unidades"] == math.ceil(L_["area_muro_m2"] * 12.25 - 1e-9) or abs(L_["unidades"] - L_["area_muro_m2"] * 12.25) < 1
        # 3b. tipos: cada marca de tipo = piezas × n por pieza; cuadro: subtotales suman el total; estribos con zonas
        for f in ac["barras"]:
            if f["tipo"]:
                assert f["n"] == f["piezas"] * f["n_por_pieza"], f
            if "estribo" in f["forma"]:
                assert f["zonas_cm"].startswith("1 E") and 1 + sum(int(z.split(" E")[0]) for z in f["zonas_cm"].split(" + ")[1:])                     == (f["n_por_pieza"] or f["n"]), f
            assert abs(f["L_total_cm"] - f["n"] * f["largo_cm"]) < 0.5
        assert any(f["tipo"] and f["tipo"].startswith("CT") for f in ac["barras"])
        assert abs(sum(c["kg"] for c in ac["cuadro"]) - ac["total_kg"]) < 0.5, (sum(c["kg"] for c in ac["cuadro"]), ac["total_kg"])
        # 4. masa por metro de una No. 3 / 3/8": 0,556 kg/m
        assert abs(_kg_m(0.0095) - 0.5564) < 0.001
        print(f"{nombre}: {len(ac['barras'])} marcas · acero {ac['total_kg']} kg ({ac['total_kg_con_desperdicio']} con desperdicio) · "
              f"concreto {q['concreto_total_m3']} m³ · ladrillo {L_['area_muro_m2']} m², {L_['unidades']} un "
              f"({L_['unidades_con_desperdicio']} con desperdicio) · mortero {q['mortero_m3']} m³")
        print("   por diámetro:", q["acero"]["por_diametro"])
        print("   ejemplo:", ac["barras"][0])
    # 5a. figura y zonas a mano: barra en L 1,00 + 0,12 m, estribos a 0,05 / 0,15 / 0,25 / 0,45 / 0,65
    assert _figura([(0, 0, 0), (1, 0, 0), (1, 0, 0.12)], 0.0095) == "100,0 · 90° · 12,0"
    assert _zonas([0.05, 0.15, 0.25, 0.45, 0.65]) == "1 E a 5,0 + 2 E @ 10 + 2 E @ 20"
    # 5. caso a mano: muro de 3 × 2,4 m sin vanos = 7,2 m² → 88,2 → 89 bloques
    assert math.ceil(7.2 * BLOQUE5["unidades_por_m2"]) == 89
    # 6. Neiva (si está): marcas ligadas a ejes con letra y número
    neiva = raiz / "05_demo" / "plano_neiva" / "proyecto.json"
    if neiva.exists():
        p = json.loads(neiva.read_text(encoding="utf-8"))
        p = p.get("proyecto", p)
        q = cantidades(p)
        assert any("/" in f["ejes"] for f in q["acero"]["barras"])
        print(f"neiva: {len(q['acero']['barras'])} marcas · acero {q['acero']['total_kg']} kg · concreto {q['concreto_total_m3']} m³ · "
              f"ladrillo {q['ladrillo']['unidades']} un")
    print(f"autoprueba de cantidades: OK ({time.time() - t0:.1f} s)")


if __name__ == "__main__":
    _autoprueba()
