"""Anillos y paños con muros inclinados (decisión de Sergio, 4-dic-2026). BORRADOR: lo libera la puerta como
`pieza_anillos_poligonales` cuando sus casos de TC-TUBERIA estén aprobados.

Ninguna norma del corpus trata anillos ni paños que no sean rectangulares. Criterio adoptado (supuesto, sin fuente
normativa): a cada anillo o paño poligonal se le asigna su RECTÁNGULO ENVOLVENTE MÍNIMO (girado según el polígono) y con él
se revisa E.2.1.5 (dimensión interior ≤ 4,0 m y largo/ancho ≤ 2). Es del lado seguro: el rectángulo siempre contiene al
polígono, así que sus lados nunca son menores que los del anillo.

Solo se usa cuando hay muros inclinados de carga: con todo a escuadra siguen los métodos ya aprobados de chequeos_co.
Bajo cada muro inclinado de carga del 1.er piso va una viga de cimentación (como bajo los muros a escuadra, E.2.1.4) y
sobre él una viga de amarre (E.4.4), corridas también bajo y sobre sus puertas y ventanas."""
import math
from fractions import Fraction as F
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely import get_parts, set_precision
from shapely.ops import linemerge, polygonize_full, split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chequeos_co as CH  # noqa: E402

PASAJES_CIM = ["NSR10-TituloE#E.2.1.4", "NSR10-TituloE#E.2.1.5"]
PASAJES_AMARRE = ["NSR10-TituloE#E.4.4"]
SUPUESTO = ("anillo o paño con lado inclinado: se revisa con su rectángulo envolvente mínimo (supuesto de la app, "
            "sin fuente normativa; del lado seguro)")
TOL = 0.02                  # m: una viga o muro cubre un borde si está a ≤ 2 cm (como TOL_JUNTA)
MIN_TRAMO = 0.05            # m: tramos sin apoyo más cortos no se reportan


def _une(g):
    """Une en una línea los segmentos que se tocan (linemerge solo acepta multilíneas)."""
    return linemerge(g) if g.geom_type == "MultiLineString" else g


def _red(lineas):
    """Red nodada al milímetro: extremos que distan menos de 1 mm se juntan."""
    return unary_union(set_precision(unary_union(lineas), 0.001))


def _f(v):
    """Número de la entrada (float, int o fracción en texto como '3/2', que es como la escribe proyecto.a_entrada)."""
    return float(F(str(v)))


def _xy(m):
    return tuple(_f(m[k]) for k in ("x0", "y0", "x1", "y1"))


def enteros(inclinados):
    """Une los tramos id~n de un muro inclinado partido por sus vanos: la viga va corrida bajo y sobre los vanos."""
    grupos = {}
    for m in inclinados:
        grupos.setdefault(str(m["id"]).split("~")[0], []).append(m)
    out = []
    for base, ms in grupos.items():
        x0, y0, x1, y1 = _xy(ms[0])
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        s = [((px - x0) * ux + (py - y0) * uy) for m in ms for px, py in (_xy(m)[:2], _xy(m)[2:])]
        a, b = min(s), max(s)
        mm = lambda v: round(v, 3)
        out.append({**ms[0], "id": base, "x0": mm(x0 + ux * a), "y0": mm(y0 + uy * a), "x1": mm(x0 + ux * b), "y1": mm(y0 + uy * b)})
    return out


def vigas_de_inclinados(inclinados, piso, b):
    """Viga bajo (cimentación, piso 1) o sobre (amarre) cada muro inclinado de carga del piso."""
    return [{"x0": m["x0"], "y0": m["y0"], "x1": m["x1"], "y1": m["y1"], "b": b, "inclinada": True, "id": m["id"]}
            for m in enteros(inclinados) if m["piso"] == piso and m.get("estructural")]


def envolvente(pol):
    """(largo, ancho, ángulo en grados del lado largo) del rectángulo envolvente mínimo."""
    r = pol.minimum_rotated_rectangle
    c = list(r.exterior.coords)[:4]
    lados = [(math.dist(c[i], c[(i + 1) % 4]), c[i], c[(i + 1) % 4]) for i in range(2)]
    (l1, a1, b1), (l2, _, _) = lados
    if l1 >= l2:
        largo, ancho, (p, q) = l1, l2, (a1, b1)
    else:
        largo, ancho = l2, l1
        p, q = c[1], c[2]
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180
    return largo, ancho, round(ang, 1)


def _inclinado(pol):
    xy = list(pol.exterior.coords)
    return any(abs(xy[i][0] - xy[i + 1][0]) > TOL and abs(xy[i][1] - xy[i + 1][1]) > TOL for i in range(len(xy) - 1))


def anillos(vigas):
    """Anillos de una malla de vigas cualquiera (a ejes): ([{poly, largo, ancho, angulo, inclinado, falla, motivos}],
    zonas sueltas). Interior = polígono a ejes recortado medio ancho de viga (el menor ancho de la malla: lado seguro)."""
    if not vigas:
        return [], 0
    b = min(_f(v["b"]) for v in vigas)
    red = _red([LineString([_xy(v)[:2], _xy(v)[2:]]) for v in vigas])
    caras, colgadas, cortes, _ = polygonize_full(red)
    out = []
    for cara in caras.geoms:
        dentro = cara.buffer(-b / 2, join_style="mitre")
        if dentro.is_empty or dentro.area < 1e-6:
            continue
        largo, ancho, ang = envolvente(dentro)
        motivos = ([f"dimensión interior {largo:.3f} m > 4,0"] if largo > 4 + 1e-9 else []) + \
                  ([f"largo/ancho {largo / ancho:.2f} > 2"] if largo > 2 * ancho + 1e-9 else [])
        out.append({"poly": [[round(x, 3), round(y, 3)] for x, y in list(cara.exterior.coords)[:-1]],
                    "largo": round(largo, 3), "ancho": round(ancho, 3), "angulo": ang, "inclinado": _inclinado(cara),
                    "falla": bool(motivos), "motivos": motivos})
    resto = unary_union([colgadas, cortes])
    sueltas = 0 if resto.is_empty else len(get_parts(_une(resto)))
    return out, sueltas


def _sin_cubrir(linea, apoyos):
    """Tramos de `linea` que no cubre ningún apoyo (a ≤ TOL), de más de MIN_TRAMO."""
    if apoyos.is_empty:
        resto = linea
    else:
        resto = linea.difference(apoyos.buffer(TOL, cap_style="flat"))
    partes = [] if resto.is_empty else list(get_parts(_une(resto)))
    out = []
    for p in (q for q in partes if q.length > MIN_TRAMO):
        (ax, ay), (bx, by) = p.coords[0], p.coords[-1]
        L = p.length
        ux, uy = (bx - ax) / L * 3 * TOL, (by - ay) / L * 3 * TOL   # la tolerancia lo recortó (más contra un apoyo inclinado): se alarga hasta 6 cm por punta sin salir del borde
        larga = LineString([(ax - ux, ay - uy), (bx + ux, by + uy)]).intersection(linea.buffer(1e-6))
        out.append(LineString([larga.coords[0], larga.coords[-1]]) if larga.geom_type == "LineString" else p)
    return out


def _exceso(an):
    return sum(max(0, a["largo"] - 4) + max(0, a["largo"] - 2 * a["ancho"]) for a in an)


def proponer_intermedias(vigas, maximo=6, paso=0.05):
    """Vigas intermedias a escuadra para anillos con lado inclinado que fallan E.2.1.5 (con su envolvente). Por anillo
    que falla prueba cortes en X y en Y cada 5 cm, de borde a borde del anillo, y elige el que más baja el exceso total
    (luego el más centrado); se detiene si ningún corte lo baja o si abre la malla.
    ponytail: búsqueda por fuerza bruta (~200 cortes × polygonize); basta para una casa, no para una planta grande."""
    vigas, nuevas = list(vigas), []
    b = min(_f(v["b"]) for v in vigas)
    for _ in range(maximo):
        an, sueltas = anillos(vigas)
        malo = next((a for a in an if a["falla"]), None)
        if not malo:
            break
        pol = Polygon(malo["poly"])
        x0, y0, x1, y1 = pol.bounds
        base, mejor = _exceso(an), None
        for d, a, c in (("Y", x0, x1), ("X", y0, y1)):
            t = a + 0.3
            while t < c - 0.3:
                linea = LineString([(t, y0 - 1), (t, y1 + 1)] if d == "Y" else [(x0 - 1, t), (x1 + 1, t)])
                corte = linea.intersection(pol)
                partes = [g for g in get_parts(corte) if g.geom_type == "LineString" and g.length > 0.3]
                if partes:
                    g = max(partes, key=lambda q: q.length)
                    (ax, ay), (bx, by) = g.coords[0], g.coords[-1]
                    v = {"x0": round(ax, 2), "y0": round(ay, 3), "x1": round(bx, 2), "y1": round(by, 3), "b": b} if d == "Y" else                         {"x0": round(ax, 3), "y0": round(ay, 2), "x1": round(bx, 3), "y1": round(by, 2), "b": b}
                    an2, s2 = anillos(vigas + [v])
                    if s2 <= sueltas:
                        nota = (round(_exceso(an2), 3), abs(t - (a + c) / 2))
                        if mejor is None or nota < mejor[0]:
                            mejor = (nota, v)
                t = round(t + paso, 4)
        if mejor is None or mejor[0][0] >= base - 1e-6:
            break
        vigas.append(mejor[1])
        nuevas.append(mejor[1])
    return nuevas


def co_cimentacion_malla_pol(muros, inclinados, vigas):
    """E.2.1.4 y E.2.1.5 con muros inclinados: viga bajo cada muro estructural del piso 1 (también los inclinados, que se
    suponen con su viga) y anillos cerrados que cumplan con su rectángulo envolvente."""
    if not vigas:
        raise KeyError("vigas de cimentación")
    b = min(_f(v["b"]) for v in vigas)
    todas = list(vigas) + vigas_de_inclinados(inclinados, 1, b)
    apoyos = unary_union([LineString([_xy(v)[:2], _xy(v)[2:]]) for v in todas])
    faltas = []
    for m in muros:
        if m["piso"] == 1 and m.get("estructural"):
            x0, y0, x1, y1 = _xy(m)
            L = math.hypot(x1 - x0, y1 - y0)
            if L <= 2 * float(CH.TOL_CRUCE):
                continue
            k = float(CH.TOL_CRUCE) / L                       # la viga llega a ejes; el muro, a la cara
            seg = LineString([(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), (x1 - (x1 - x0) * k, y1 - (y1 - y0) * k)])
            if _sin_cubrir(seg, apoyos):
                faltas.append(f"E.2.1.4: el muro {m['id']} no tiene viga de cimentación en toda su longitud")
    an, sueltas = anillos(todas)
    if not an:
        faltas.append("E.2.1.4: la malla de cimentación no forma ningún anillo cerrado")
    elif sueltas:
        faltas.append(f"E.2.1.4: {sueltas} zona(s) de la malla sin cerrar en anillo (vigas discontinuas o en voladizo)")
    for a in an:
        if a["falla"]:
            xs, ys = [p[0] for p in a["poly"]], [p[1] for p in a["poly"]]
            faltas.append(f"E.2.1.5: anillo {'con lado inclinado ' if a['inclinado'] else ''}x {min(xs):.2f}–{max(xs):.2f}, "
                          f"y {min(ys):.2f}–{max(ys):.2f} (rectángulo envolvente {a['largo']:.3f} × {a['ancho']:.3f} m "
                          f"interior): " + " y ".join(a["motivos"]))
    avisos = [SUPUESTO, f"{len(vigas_de_inclinados(inclinados, 1, b))} viga(s) supuesta(s) bajo los muros inclinados de carga del piso 1"]
    return CH._res("Malla de cimentación E.2.1.4-E.2.1.5 (con muros inclinados)", PASAJES_CIM, faltas, avisos,
                   anillos=len(an))


def _planta(muros_piso, inclinados_piso):
    """Huella del piso: unión de las caras que cierran todos sus muros (también divisorios e inclinados)."""
    segs = [LineString([_xy(m)[:2], _xy(m)[2:]]) for m in list(muros_piso) + enteros(inclinados_piso)]
    if not segs:
        return Polygon()
    caras, *_ = polygonize_full(_red(segs))
    return unary_union(list(caras.geoms)) if not caras.is_empty else Polygon()


def panos_partidos(panos, muros_piso, inclinados_piso, vigas):
    """Paños rectangulares [x0, y0, x1, y1] partidos por los muros inclinados de carga del piso, sin lo que queda fuera de
    la planta: [{poly, largo, ancho, angulo, inclinado, libres: [[x0, y0, x1, y1]]}]. Un borde es libre si ningún muro
    de carga (a escuadra o inclinado) ni viga lo cubre a ≤ 2 cm."""
    inc = [m for m in enteros(inclinados_piso) if m.get("estructural")]
    planta = _planta(muros_piso, inclinados_piso)
    cortes = [LineString([_xy(m)[:2], _xy(m)[2:]]) for m in inc]
    apoyos = unary_union([LineString([_xy(m)[:2], _xy(m)[2:]]) for m in muros_piso if m.get("estructural")] + cortes +
                         [LineString([_xy(v)[:2], _xy(v)[2:]]) for v in vigas])
    out = []
    for x0, y0, x1, y1 in ([_f(v) for v in q] for q in panos):
        piezas = [Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])]
        for c in cortes:
            # el muro se alarga 2 cm en cada punta: si remata en la cara de otro, igual parte el paño
            (ax, ay), (bx, by) = c.coords
            L = c.length
            ux, uy = (bx - ax) / L * TOL, (by - ay) / L * TOL
            larga = LineString([(ax - ux, ay - uy), (bx + ux, by + uy)])
            piezas = [g for p in piezas for g in split(p, larga).geoms]
        for p in piezas:
            if p.area < 1e-4 or (not planta.is_empty and not planta.buffer(TOL).contains(p.representative_point())):
                continue
            largo, ancho, ang = envolvente(p)
            libres = [[round(v, 3) for v in (*t.coords[0], *t.coords[-1])] for t in _sin_cubrir(p.exterior, apoyos)]
            out.append({"poly": [[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]],
                        "largo": round(largo, 3), "ancho": round(ancho, 3), "angulo": ang, "inclinado": _inclinado(p),
                        "libres": libres})
    return out


def co_anillos_amarre_pol(panos, muros_piso, inclinados_piso, vigas):
    """E.4.4.3 con muros inclinados: todo borde de paño (rectangular o partido por un muro inclinado) apoya en un muro de
    carga con su viga de amarre o en una viga."""
    if not panos:
        raise KeyError("paños de losa del nivel")
    faltas = []
    for q in panos_partidos(panos, muros_piso, inclinados_piso, vigas):
        for x0, y0, x1, y1 in q["libres"]:
            faltas.append(f"borde de ({x0 + 0:.2f}; {y0 + 0:.2f}) a ({x1 + 0:.2f}; {y1 + 0:.2f}): sin muro ni viga")
    avisos = [SUPUESTO, "supone una viga de amarre sobre cada muro estructural, también los inclinados: no se comprobó que "
                        "esté en los planos ni su sección"]
    if faltas:
        avisos.append("E.4.4.3 b): donde haya losa maciza ≥ 75 mm con el refuerzo de la viga dentro, puede prescindirse de la viga")
    return CH._res("Anillos de vigas de amarre E.4.4.3 (con muros inclinados)", PASAJES_AMARRE, faltas, avisos)


if __name__ == "__main__":
    caja = lambda x0, y0, x1, y1: [{"x0": x0, "y0": y0, "x1": x1, "y1": y0}, {"x0": x1, "y0": y0, "x1": x1, "y1": y1},
                                   {"x0": x0, "y0": y1, "x1": x1, "y1": y1}, {"x0": x0, "y0": y0, "x1": x0, "y1": y1}]
    b = lambda vs, ancho=0.2: [{**v, "b": ancho} for v in vs]
    # 1) rectángulo: mismo resultado que el método aprobado (interior 3,8 × 5,8 → falla por 4 m)
    an, su = anillos(b(caja(0, 0, 4, 6)))
    ap, _ = CH.anillos_cimentacion(b(caja(0, 0, 4, 6)))
    assert su == 0 and len(an) == 1 and (an[0]["largo"], an[0]["ancho"]) == (5.8, 3.8) and an[0]["falla"]
    assert (float(ap[0][4]), float(ap[0][5])) == (3.8, 5.8)
    # 2) esquina en chaflán: 4 × 4 sin la punta (diagonal de (3, 0) a (4, 1)) → envolvente del polígono interior
    v = b([{"x0": 0, "y0": 0, "x1": 3, "y1": 0}, {"x0": 3, "y0": 0, "x1": 4, "y1": 1}, {"x0": 4, "y0": 1, "x1": 4, "y1": 4},
           {"x0": 0, "y0": 4, "x1": 4, "y1": 4}, {"x0": 0, "y0": 0, "x1": 0, "y1": 4}])
    an, su = anillos(v)
    assert su == 0 and len(an) == 1 and an[0]["inclinado"] and an[0]["largo"] <= 3.8 + 1e-6 and not an[0]["falla"], an
    # 3) triángulo largo y angosto: el envolvente lo detecta por relación
    an, _ = anillos(b([{"x0": 0, "y0": 0, "x1": 3.5, "y1": 0}, {"x0": 3.5, "y0": 0, "x1": 0, "y1": 1.2}, {"x0": 0, "y0": 0, "x1": 0, "y1": 1.2}]))
    assert len(an) == 1 and an[0]["falla"] and "largo/ancho" in an[0]["motivos"][-1], an
    # 4) viga en voladizo = zona suelta
    an, su = anillos(b(caja(0, 0, 3, 3) + [{"x0": 3, "y0": 1, "x1": 5, "y1": 1}]))
    assert len(an) == 1 and su == 1
    # 5) cimentación con muro inclinado de carga: la viga supuesta cierra el anillo y el muro no queda sin viga
    muros = [{"id": "M1", "piso": 1, "x0": 0, "y0": 0, "x1": 3, "y1": 0, "estructural": True},
             {"id": "M2", "piso": 1, "x0": 4, "y0": 1, "x1": 4, "y1": 4, "estructural": True},
             {"id": "M3", "piso": 1, "x0": 0, "y0": 4, "x1": 4, "y1": 4, "estructural": True},
             {"id": "M4", "piso": 1, "x0": 0, "y0": 0, "x1": 0, "y1": 4, "estructural": True}]
    inc = [{"id": "I1~1", "piso": 1, "x0": 3, "y0": 0, "x1": 3.3, "y1": 0.3, "estructural": True},     # tramos con una puerta
           {"id": "I1~2", "piso": 1, "x0": 3.8, "y0": 0.8, "x1": 4, "y1": 1, "estructural": True}]
    vx = b([{"x0": m["x0"], "y0": m["y0"], "x1": m["x1"], "y1": m["y1"]} for m in muros])
    r = co_cimentacion_malla_pol(muros, inc, vx)
    assert r["estado"] == "cumple_requisito" and r["anillos"] == 1, r
    assert enteros(inc)[0]["x1"] == 4 and enteros(inc)[0]["y1"] == 1
    sin = co_cimentacion_malla_pol(muros, [dict(i, estructural=False) for i in inc], vx)    # divisorio: sin viga, malla abierta
    assert sin["estado"] == "hallazgo" and any("anillo" in f for f in sin["faltas"]), sin
    # 6) losa: un paño 4 × 4 partido por el chaflán; la punta queda fuera de la planta; todo borde con apoyo
    pz = panos_partidos([[0, 0, 4, 4]], muros, inc, [])
    assert len(pz) == 1 and pz[0]["inclinado"] and pz[0]["libres"] == [], pz
    assert co_anillos_amarre_pol([[0, 0, 4, 4]], muros, inc, [])["estado"] == "cumple_requisito"
    # 7) losa con un muro inclinado interior de carga que parte un paño 4 × 4 en dos triángulos; sin el muro M3 hay borde libre
    diag = [{"id": "I2", "piso": 1, "x0": 0, "y0": 0, "x1": 4, "y1": 4, "estructural": True}]
    caja4 = [dict(m, id=f"C{i}", piso=1, estructural=True) for i, m in enumerate(caja(0, 0, 4, 4))]
    pz = panos_partidos([[0, 0, 4, 4]], caja4, diag, [])
    assert len(pz) == 2 and all(q["libres"] == [] and q["inclinado"] for q in pz), pz
    abierto = [dict(m, estructural=m["id"] != "C2") for m in caja4]         # C2 = y = 4 divisorio
    r = co_anillos_amarre_pol([[0, 0, 4, 4]], abierto, diag, [])
    assert r["estado"] == "hallazgo" and r["faltas"] in (["borde de (0.00; 4.00) a (4.00; 4.00): sin muro ni viga"],
                                                          ["borde de (4.00; 4.00) a (0.00; 4.00): sin muro ni viga"]), r
    # 8. intermedia junto a un muro inclinado: no deja una tira que vuelva a fallar
    caja = [{"x0": 0, "y0": 0, "x1": 6, "y1": 0, "b": 0.25}, {"x0": 6, "y0": 0, "x1": 6, "y1": 5, "b": 0.25},
            {"x0": 6, "y0": 5, "x1": 1, "y1": 5, "b": 0.25}, {"x0": 0, "y0": 0, "x1": 0, "y1": 4, "b": 0.25},
            {"x0": 0, "y0": 4, "x1": 1, "y1": 5, "b": 0.25, "inclinada": True}]
    assert anillos(caja)[0][0]["falla"]
    nv = proponer_intermedias(caja)
    assert nv and not any(a["falla"] for a in anillos(caja + nv)[0]), (nv, anillos(caja + nv)[0])
    print("anillos_pol: autoprueba OK")
