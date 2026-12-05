"""Chequeos de planta del Título E que faltaban: aberturas, columnas, anillos de vigas, cimentación y losa aligerada.
La puerta los libera solo si sus casos de TC-CHEQUEOS-CO están aprobados y pasan.

Medidas en m, ejes X/Y ortogonales (ponytail: muros inclinados no se admiten). Cada muro: {"id", "piso", "direccion",
"x0","y0","x1","y1","t", "estructural"}; un muro con vano se envía partido (el hueco no es muro).
Columnas: {"x","y","piso","bx","by"} (centro y sección; sin sección se toma 0,15 × 0,15). Vanos: {"id","piso",
"direccion","eje","desde","hasta","alto"}.

Decisiones de Sergio (30-nov-2026): C-C1 solo muros estructurales piden columna; C-C2 columna a cada lado de todo vano
(la viga de alféizar solo se advierte); C-C4 t nominal; C-C5 la sección de la columna debe cubrir el punto; C-C6 columnas
muy juntas solo se advierten; E.4.3.3 se mide a ejes con h = altura libre. C-D1 una viga sin muro cierra el anillo y se
reporta para el ingeniero; C-D2 sin tolerancia de desfase; C-D3 cubierta liviana: no se evalúa ese nivel; C-D4 el borde
de un vacío exige viga.

Uso: python -I -X utf8 motor/chequeos_co.py          # autoprueba y casos de TC-CHEQUEOS-CO
"""
import math
import sys
from fractions import Fraction as F
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos as M

fr = M.fr
RAIZ = Path(__file__).resolve().parent.parent
TOL_EJE = F(5, 100)         # dos piezas están en el mismo eje si distan ≤ 5 cm
TOL_JUNTA = F(2, 100)       # dos piezas se tocan si las separa ≤ 2 cm
TOL_CRUCE = F(10, 100)      # un muro que remata contra la cara de otro queda a ≤ 10 cm de su eje
SECCION = F(15, 100)


def _res(criterio, pasajes, faltas, avisos=(), **extra):
    return {"criterio": criterio, "estado": "hallazgo" if faltas else "cumple_requisito", "pasajes": pasajes,
            "faltas": list(faltas), "avisos": list(avisos), **extra}


def _seg(m):
    """(direccion, eje, inicio, fin) de un muro o viga."""
    x0, y0, x1, y1 = (fr(m[k]) for k in ("x0", "y0", "x1", "y1"))
    if abs(y0 - y1) <= TOL_EJE and x0 != x1:
        return "X", (y0 + y1) / 2, min(x0, x1), max(x0, x1)
    if abs(x0 - x1) <= TOL_EJE and y0 != y1:
        return "Y", (x0 + x1) / 2, min(y0, y1), max(y0, y1)
    raise ValueError(f"elemento {m.get('id')} inclinado o de longitud nula")


def _cadenas(piezas):
    """Une piezas colineales que se tocan. piezas = [(dir, eje, a, b, dato)] -> [{"dir","eje","a","b","piezas"}]."""
    out = []
    for d, c, a, b, dato in sorted(piezas, key=lambda p: (p[0], p[1], p[2])):
        for g in out:
            if g["dir"] == d and abs(g["eje"] - c) <= TOL_EJE and a <= g["b"] + TOL_JUNTA and b >= g["a"] - TOL_JUNTA:
                g["a"], g["b"] = min(g["a"], a), max(g["b"], b)
                g["piezas"].append((a, b, dato))
                break
        else:
            out.append({"dir": d, "eje": c, "a": a, "b": b, "piezas": [(a, b, dato)]})
    return out


def _punto(d, c, s):
    return (s, c) if d == "X" else (c, s)


# ================================================================ E.3.4 aberturas
def co_aberturas(muros, vanos, altura):
    """E.3.4.1-E.3.4.3 por paño de muro completo (cadena de muro y vanos): Σ anchos < mitad de la longitud; Σ áreas de
    vanos ≤ 35 % del área; entre vanos > 0,50 m y ≥ la mitad de la menor dimensión; ningún vano en esquina (sin muro
    entre el vano y un muro perpendicular en el extremo). altura = {piso: altura libre del muro}."""
    pas = ["NSR10-TituloE#E.3.4.1", "NSR10-TituloE#E.3.4.2-E.3.4.3"]
    faltas, avisos = [], []
    for piso in sorted({v["piso"] for v in vanos}):
        segs = [(*_seg(m), m["id"]) for m in muros if m["piso"] == piso]
        huecos = [(v["direccion"], fr(v["eje"]), fr(v["desde"]), fr(v["hasta"]), v) for v in vanos if v["piso"] == piso]
        h = fr(altura[piso])
        for g in _cadenas([(d, c, a, b, None) for d, c, a, b, _ in segs] + huecos):
            vs = sorted((p for p in g["piezas"] if p[2] is not None), key=lambda p: p[0])
            if not vs:
                continue
            nombre = f"piso {piso} eje {g['dir']} {float(g['eje']):.2f} [{float(g['a']):.2f}–{float(g['b']):.2f}]"
            L = g["b"] - g["a"]
            anchos = [b - a for a, b, _ in vs]
            if sum(anchos) >= L / 2:
                faltas.append(f"{nombre}: vanos {float(sum(anchos)):.2f} m de {float(L):.2f} m (deben ser menos de la mitad)")
            sin_alto = [v["id"] for _, _, v in vs if v.get("alto") in (None, "")]
            if sin_alto:
                raise KeyError(f"alto de los vanos {sin_alto}")
            area = sum((b - a) * fr(v["alto"]) for a, b, v in vs) / (L * h)
            if area > F(35, 100):
                faltas.append(f"{nombre}: los vanos son el {float(area):.0%} del área (máximo 35 %)")
            for (a0, b0, v0), (a1, b1, v1) in zip(vs, vs[1:]):
                sep = a1 - b0
                # la mitad de la dimensión mínima de CADA vano; rige la mayor exigencia (lectura conservadora)
                menor = max(min(b0 - a0, fr(v0["alto"])), min(b1 - a1, fr(v1["alto"])))
                if not (sep > F(1, 2) and sep >= menor / 2):
                    faltas.append(f"{nombre}: {v0['id']}–{v1['id']} separados {float(sep):.2f} m "
                                  f"(más de 0,50 y no menos de {float(menor / 2):.2f})")
            for a, b, v in vs:
                for extremo, borde in ((g["a"], a), (g["b"], b)):
                    if abs(borde - extremo) <= TOL_JUNTA and any(
                            d != g["dir"] and abs(c - extremo) <= TOL_CRUCE and p - TOL_CRUCE <= g["eje"] <= q + TOL_CRUCE
                            for d, c, p, q, _ in segs):
                        faltas.append(f"{nombre}: {v['id']} está en la esquina (sin muro entre el vano y el muro perpendicular)")
            if any(fr(v["alto"]) < h for _, _, v in vs):
                avisos.append(f"{nombre}: confirme vigas alrededor de cada vano (E.3.4.3; la de alféizar solo se advierte)")
    return _res("Aberturas E.3.4", pas, faltas, avisos)


# ================================================================ E.4.3.3 columnas
def _cubre(col, x, y):
    bx, by = fr(col.get("bx", SECCION)), fr(col.get("by", SECCION))
    return abs(fr(col["x"]) - x) <= bx / 2 + TOL_JUNTA and abs(fr(col["y"]) - y) <= by / 2 + TOL_JUNTA


def _exigidos(muros, vanos, piso):
    """(cadenas de muros estructurales, puntos que exigen columna [(x, y, motivo)])."""
    est = [(*_seg(m), m) for m in muros if m["piso"] == piso and m.get("estructural")]
    cad = _cadenas(est)
    pts = []
    for g in cad:
        pts += [(*_punto(g["dir"], g["eje"], s), "extremo de muro") for s in (g["a"], g["b"])]
    for g in (c for c in cad if c["dir"] == "X"):
        for k in (c for c in cad if c["dir"] == "Y"):
            if g["a"] - TOL_CRUCE <= k["eje"] <= g["b"] + TOL_CRUCE and k["a"] - TOL_CRUCE <= g["eje"] <= k["b"] + TOL_CRUCE:
                pts.append((k["eje"], g["eje"], "intersección"))
    for v in vanos:
        if v["piso"] != piso:
            continue
        d, c = v["direccion"], fr(v["eje"])
        for s in (fr(v["desde"]), fr(v["hasta"])):
            if any(g["dir"] == d and abs(g["eje"] - c) <= TOL_EJE and (abs(g["a"] - s) <= TOL_JUNTA or abs(g["b"] - s) <= TOL_JUNTA)
                   for g in cad):
                pts.append((*_punto(d, c, s), f"jamba de {v['id']}"))
    return cad, pts


def _sin_repetir(pts):
    # primero las intersecciones: un solo punto por nudo (el extremo que remata en él queda cubierto por su columna)
    out = []
    for x, y, m in sorted(pts, key=lambda p: (p[2] != "intersección", p[0], p[1])):
        if not any(abs(x - a) <= TOL_CRUCE and abs(y - b) <= TOL_CRUCE for a, b, _ in out):
            out.append((x, y, m))
    return out


def co_columnas(muros, columnas, vanos, h):
    """E.4.3.3 y E.3.4.3: columna en extremos, intersecciones de muros estructurales y jambas; separación a ejes
    ≤ min(35 t; 1,5 h; 4 m). h = {piso: altura libre}."""
    faltas, avisos, faltan, largos = [], [], [], []
    for piso in sorted({m["piso"] for m in muros}):
        cols = [c for c in columnas if c["piso"] == piso]
        cad, pts = _exigidos(muros, vanos, piso)
        cubiertos = lambda x, y: any(_cubre(c, x, y) for c in cols)
        for x, y, motivo in _sin_repetir(pts):
            # en un nudo, un extremo a ≤ 10 cm de una intersección ya cubierta no pide otra columna
            cerca = [(a, b) for a, b, m in pts if m == "intersección" and abs(a - x) <= TOL_CRUCE and abs(b - y) <= TOL_CRUCE]
            if not (cubiertos(x, y) or any(cubiertos(a, b) for a, b in cerca)):
                faltas.append(f"piso {piso}: falta columna en ({float(x):.2f}; {float(y):.2f}), {motivo}")
                faltan.append({"piso": piso, "x": x, "y": y, "motivo": motivo})
        for g in cad:
            j = 1 if g["dir"] == "X" else 0
            sobre = []
            for c in cols:
                xy = (fr(c["x"]), fr(c["y"]))
                ancho = fr(c.get("by" if j else "bx", SECCION))
                s = xy[1 - j]
                if abs(xy[j] - g["eje"]) <= ancho / 2 + TOL_JUNTA and g["a"] - TOL_CRUCE <= s <= g["b"] + TOL_CRUCE:
                    sobre.append(s)
            t = min(fr(m["t"]) for _, _, m in g["piezas"])
            smax = min(35 * t, F(3, 2) * fr(h[piso]), F(4))
            sobre = sorted(set(sobre))
            for a, b in zip(sobre, sobre[1:]):
                if b - a > smax:
                    largos.append({"piso": piso, "direccion": g["dir"], "eje": g["eje"], "desde": a, "hasta": b,
                                   "valor": b - a, "limite": smax})
                    faltas.append(f"piso {piso}: eje {g['dir']} {float(g['eje']):.2f}, columnas en {float(a):.2f} y "
                                  f"{float(b):.2f} separadas {float(b - a):.2f} m (máximo {float(smax):.2f})")
                elif b - a < F(60, 100):
                    avisos.append(f"piso {piso}: columnas a {float(b - a):.2f} m en el eje {g['dir']} {float(g['eje']):.2f}; "
                                  "alinear los muros ahorra columnas")
    return _res("Columnas E.4.3.3", ["NSR10-TituloE#E.4.3.2-E.4.3.4", "NSR10-TituloE#E.3.4.2-E.3.4.3"], faltas, avisos,
                datos={"faltan": faltan, "separaciones": largos})


def _mm5(x):
    """Metros, redondeado hacia arriba a 5 mm."""
    return F(math.ceil(fr(x) * 200), 200)


def seccion_propuesta(muros, x, y, piso):
    """(bx, by) en m de una columna en (x, y), desde los muros estructurales que confina (E.4.3.2: espesor igual al del
    muro y área ≥ 20 000 mm²). En una esquina toma el espesor de cada muro y, si no alcanza el área, se alarga a lo largo
    del muro X. Decisión de Sergio (30-nov-2026): la sección la propone el script según la geometría."""
    x, y, tx, ty = fr(x), fr(y), [], []
    for m in muros:
        if m["piso"] != piso or not m.get("estructural"):
            continue
        d, c, a, b = _seg(m)
        s, q = (x, y) if d == "X" else (y, x)
        if abs(q - c) <= TOL_CRUCE and a - TOL_CRUCE <= s <= b + TOL_CRUCE:
            (tx if d == "X" else ty).append(fr(m["t"]))
    area = F(20000, 10 ** 6)
    if tx and ty:
        by, bx = max(tx), max(ty)
        if bx * by < area:
            bx = _mm5(area / by)
    elif tx:
        by = max(tx); bx = _mm5(area / by)
    elif ty:
        bx = max(ty); by = _mm5(area / bx)
    else:
        return None
    return bx, by


def proponer_columnas(muros, vanos, h, columnas=()):
    """Columnas que faltan para cumplir co_columnas: en los puntos exigidos y en partes iguales donde la separación pase
    el máximo. Devuelve [{"x","y","piso","bx","by","motivo"}], con la sección de seccion_propuesta. Es una propuesta.
    Decisión de Sergio (1-dic-2026): bajo cada columna del 2.º piso (dibujada o propuesta) que no tenga columna debajo se
    propone también la del 1.er piso, si ahí hay un muro estructural del que tomar la sección; por eso se recorre primero
    el 2.º piso y la separación del 1.º se reparte contando ya esas columnas."""
    nuevas = []
    for piso in sorted({m["piso"] for m in muros}, reverse=True):
        cad, pts = _exigidos(muros, vanos, piso)
        hay = [c for c in columnas if c["piso"] == piso]
        if piso == 1:
            for k in [k for k in list(columnas) + nuevas if k["piso"] == 2]:
                x, y = fr(k["x"]), fr(k["y"])
                if not any(_cubre(c, x, y) for c in hay) and seccion_propuesta(muros, x, y, 1):
                    c = {"x": x, "y": y, "piso": 1, "motivo": "debajo de una columna del 2.º piso"}
                    hay.append(c); nuevas.append(c)
        for x, y, motivo in _sin_repetir(pts):
            if not any(_cubre(c, x, y) for c in hay):
                c = {"x": x, "y": y, "piso": piso, "motivo": motivo}
                hay.append(c); nuevas.append(c)
        for g in cad:
            j = 1 if g["dir"] == "X" else 0
            sobre = sorted({(fr(c["x"]), fr(c["y"]))[1 - j] for c in hay
                            if abs((fr(c["x"]), fr(c["y"]))[j] - g["eje"]) <= TOL_CRUCE
                            and g["a"] - TOL_CRUCE <= (fr(c["x"]), fr(c["y"]))[1 - j] <= g["b"] + TOL_CRUCE})
            t = min(fr(m["t"]) for _, _, m in g["piezas"])
            smax = min(35 * t, F(3, 2) * fr(h[piso]), F(4))
            for a, b in zip(sobre, sobre[1:]):
                n = math.ceil((b - a) / smax)
                for i in range(1, n):
                    x, y = _punto(g["dir"], g["eje"], a + (b - a) * i / n)
                    c = {"x": x, "y": y, "piso": piso, "motivo": "separación máxima"}
                    hay.append(c); nuevas.append(c)
    nuevas.sort(key=lambda n: n["piso"])                              # como antes: primero las del 1.er piso
    for n in nuevas:
        s = seccion_propuesta(muros, n["x"], n["y"], n["piso"])
        n["bx"], n["by"] = s if s else (None, None)
    abajo = [k for k in list(columnas) + nuevas if k["piso"] == 1]
    for n in nuevas:
        if n["piso"] == 2 and not any(_cubre(k, fr(n["x"]), fr(n["y"])) for k in abajo):
            n["motivo"] += "; SIN columna debajo: hay que llevarla hasta la cimentación (E.4.3.1)"
    return nuevas


# ================================================================ rejilla común a anillos
def _cubierto(segs, d, c, a, b, tol):
    """Tramos de [a, b] sobre la recta (d, c) que NINGÚN segmento cubre."""
    libres, p = [], a
    for s0, s1 in sorted((s0, s1) for dd, cc, s0, s1 in segs if dd == d and abs(cc - c) <= tol):
        if s0 > p + TOL_JUNTA and p < b:
            libres.append((p, min(s0, b)))
        p = max(p, s1)
    if p < b - TOL_JUNTA:
        libres.append((p, b))
    return libres


def co_anillos_amarre(panos, muros, vigas):
    """E.4.4.3 (nivel con losa): todo borde de paño de losa y de vacío apoya en muro con viga de amarre o en viga.
    panos = [(x0, y0, x1, y1)] a ejes, incluidos los vacíos (C-D4); muros y vigas = [{x0,y0,x1,y1}]."""
    if not panos:
        raise KeyError("paños de losa del nivel")
    ms, vs = [_seg(m) for m in muros], [_seg(v) for v in vigas]
    bordes = {}
    for x0, y0, x1, y1 in ([fr(v) for v in p] for p in panos):
        for d, c, a, b in (("X", y0, x0, x1), ("X", y1, x0, x1), ("Y", x0, y0, y1), ("Y", x1, y0, y1)):
            bordes.setdefault((d, c), []).append((a, b))
    faltas, avisos = [], []
    for (d, c), tramos in sorted(bordes.items()):
        for g in _cadenas([(d, c, a, b, None) for a, b in tramos]):
            for a, b in _cubierto(ms + vs, d, c, g["a"], g["b"], F(0)):        # C-D2: sin tolerancia de desfase
                cerca = _cubierto(ms + vs, d, c, a, b, TOL_CRUCE)
                motivo = "ejes no alineados (confirme la cota)" if not cerca else "sin muro ni viga"
                faltas.append(f"eje {d} {float(c):.2f}, de {float(a):.2f} a {float(b):.2f} m: {motivo}")
            solo_viga = _cubierto(ms, d, c, g["a"], g["b"], F(0))
            for a, b in solo_viga:
                if not _cubierto(vs, d, c, a, b, F(0)):
                    avisos.append(f"eje {d} {float(c):.2f}, de {float(a):.2f} a {float(b):.2f} m: cierra con viga sin muro; "
                                  "esa viga la diseña el ingeniero")
    if faltas:
        avisos.append("E.4.4.3 b): donde haya losa maciza ≥ 75 mm con el refuerzo de la viga dentro, puede prescindirse de la viga")
    avisos.append("supone una viga de amarre sobre cada muro estructural: no se comprobó que esté en los planos ni su sección")
    return _res("Anillos de vigas de amarre E.4.4.3", ["NSR10-TituloE#E.4.4"], faltas, avisos)


def anillos_cimentacion(vigas):
    """Anillos de la malla de vigas de cimentación: lista de (xmin, ymin, xmax, ymax, ancho_x, ancho_y) interiores y
    número de celdas abiertas al exterior. vigas = [{x0,y0,x1,y1,b}] a ejes."""
    segs = [(*_seg(v), fr(v["b"])) for v in vigas]
    xs = sorted({c for d, c, a, b, _ in segs if d == "Y"})
    ys = sorted({c for d, c, a, b, _ in segs if d == "X"})
    lineas = [s[:4] for s in segs]
    padre = {(i, j): (i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1)}

    def raiz(k):
        while padre[k] != k:
            k = padre[k]
        return k

    abiertas = set()
    for i, j in padre:
        for d, c, a, b, vecino in (("Y", xs[i], ys[j], ys[j + 1], (i - 1, j)), ("Y", xs[i + 1], ys[j], ys[j + 1], (i + 1, j)),
                                   ("X", ys[j], xs[i], xs[i + 1], (i, j - 1)), ("X", ys[j + 1], xs[i], xs[i + 1], (i, j + 1))):
            if _cubierto(lineas, d, c, a, b, TOL_EJE):
                if vecino in padre:
                    padre[raiz((i, j))] = raiz(vecino)
                else:
                    abiertas.add((i, j))
    grupos = {}
    for k in padre:
        grupos.setdefault(raiz(k), []).append(k)
    anillos, sueltas = [], 0
    for celdas in grupos.values():
        if any(k in abiertas for k in celdas):
            sueltas += 1
            continue
        i0, i1 = min(i for i, _ in celdas), max(i for i, _ in celdas) + 1
        j0, j1 = min(j for _, j in celdas), max(j for _, j in celdas) + 1
        borde = lambda d, c: max((w for dd, cc, _, _, w in segs if dd == d and abs(cc - c) <= TOL_EJE), default=F(0))
        ax = xs[i1] - xs[i0] - (borde("Y", xs[i0]) + borde("Y", xs[i1])) / 2
        ay = ys[j1] - ys[j0] - (borde("X", ys[j0]) + borde("X", ys[j1])) / 2
        anillos.append((xs[i0], ys[j0], xs[i1], ys[j1], ax, ay))
    return sorted(anillos), sueltas


def co_cimentacion_malla(muros, vigas):
    """E.2.1.4: una viga de cimentación bajo cada muro estructural del 1.er piso y malla sin discontinuidades.
    E.2.1.5: viga intermedia si un anillo tiene largo/ancho > 2 o alguna dimensión interior > 4,0 m."""
    if not vigas:
        raise KeyError("vigas de cimentación")
    # la viga se modela a ejes, pero físicamente llega medio ancho más allá en cada extremo
    lineas = [(d, c, a - fr(v["b"]) / 2, b + fr(v["b"]) / 2) for v in vigas for d, c, a, b in [_seg(v)]]
    faltas = []
    for m in muros:
        if m["piso"] == 1 and m.get("estructural"):
            d, c, a, b = _seg(m)
            a, b = a + TOL_CRUCE, b - TOL_CRUCE                     # la viga llega a ejes; el muro, a la cara
            if a < b and _cubierto(lineas, d, c, a, b, TOL_CRUCE):
                faltas.append(f"E.2.1.4: el muro {m['id']} no tiene viga de cimentación en toda su longitud")
    anillos, sueltas = anillos_cimentacion(vigas)
    avisos = []
    if not anillos:
        faltas.append("E.2.1.4: la malla de cimentación no forma ningún anillo cerrado")
    elif sueltas:
        faltas.append(f"E.2.1.4: {sueltas} zona(s) de la malla sin cerrar en anillo (vigas discontinuas o en voladizo)")
    for x0, y0, x1, y1, ax, ay in anillos:
        largo, corto = max(ax, ay), min(ax, ay)
        motivos = ([f"dimensión interior {float(largo):.3f} m > 4,0"] if largo > 4 else []) + \
                  ([f"largo/ancho {float(largo / corto):.2f} > 2"] if largo > 2 * corto else [])
        if motivos:
            faltas.append(f"E.2.1.5: anillo x {float(x0):.2f}–{float(x1):.2f}, y {float(y0):.2f}–{float(y1):.2f} "
                          f"({float(ax):.3f} × {float(ay):.3f} m interior): " + " y ".join(motivos))
    return _res("Malla de cimentación E.2.1.4-E.2.1.5", ["NSR10-TituloE#E.2.1.4", "NSR10-TituloE#E.2.1.5"], faltas, avisos,
                anillos=len(anillos))


def _malo(anillo):
    *_, ax, ay = anillo
    largo, corto = max(ax, ay), min(ax, ay)
    return largo > 4 or largo > 2 * corto


def proponer_vigas_intermedias(vigas, b, maximo=12):
    """Vigas intermedias para que cada anillo cumpla E.2.1.5 (dimensión interior ≤ 4,0 m y largo/ancho ≤ 2). Es una
    propuesta: no evalúa, el chequeo co_cimentacion_malla lo hace después sobre la malla completa.
    Por anillo que falla: una viga de borde a borde del anillo, perpendicular a su lado largo, en 1/n del largo (n el menor
    número de partes que cumple); si ya hay una viga cortada en ese anillo a ≤ 0,50 m de ese punto, se completa esa.
    Repite hasta que no falle ninguno. ponytail: solo anillos rectangulares; uno en L se corta por su caja y, si la viga
    nueva abre la malla, se deja de proponer en ese anillo."""
    vigas, nuevas, b = list(vigas), [], fr(b)
    for _ in range(maximo):
        anillos, sueltas = anillos_cimentacion(vigas)
        malo = next((a for a in anillos if _malo(a)), None)
        if not malo:
            break
        x0, y0, x1, y1, ax, ay = malo
        d = "Y" if ax >= ay else "X"                         # viga en Y corta el ancho en x
        a, c, corto = (x0, x1, ay) if d == "Y" else (y0, y1, ax)
        n = 2
        while n < 8:
            pieza = ((c - a) - n * b) / n                     # interior de cada parte, descontando las vigas
            # si el otro lado también pasa de 4 m, lo corta la vuelta siguiente: aquí basta que cada parte quede ≤ 4 m
            if pieza <= 4 and (corto > 4 or max(pieza, corto) <= 2 * min(pieza, corto)):
                break
            n += 1
        ideal = a + (c - a) / n
        hay = [cc for dd, cc, s0, s1 in (_seg(v) for v in vigas) if dd == d and a + TOL_EJE < cc < c - TOL_EJE]
        t = min(hay, key=lambda cc: abs(cc - ideal)) if hay and min(abs(cc - ideal) for cc in hay) <= F(1, 2) else ideal
        t = F(round(t * 100), 100)                            # al centímetro
        v = {"x0": t, "y0": y0, "x1": t, "y1": y1, "b": b} if d == "Y" else {"x0": x0, "y0": t, "x1": x1, "y1": t, "b": b}
        if anillos_cimentacion(vigas + [v])[1] > sueltas:
            break
        vigas.append(v)
        nuevas.append(v)
    return nuevas


# ================================================================ valores declarados contra mínimos
CIM = {1: (250, 200), 2: (300, 300)}                        # Tabla E.2.2-1, mampostería: ancho, altura (mm)


def co_cimentacion_medidas(N, d):
    """E.2.2.1, E.2.2.4 y E.2.2.4.2 sobre las medidas del plano (mm, MPa, %). d: {"b_mm","h_mm","fondo_mm",
    "sobresale_mm"} y, si hay ciclópeo bajo la viga, "ciclopeo": {"ancho_mm","alto_mm","piedra_mm","piedra_pct",
    "fc_matriz_MPa","fc_viga_MPa"}."""
    faltas, avisos = [], []
    minimos = [("ancho de la viga de cimentación", d["b_mm"], CIM[N][0], "E.2.2.1"),
               ("altura de la viga de cimentación", d["h_mm"], CIM[N][1], "E.2.2.1"),
               ("profundidad del fondo de la viga", d["fondo_mm"], 500, "E.2.2.4"),
               ("sobrecimiento sobre el piso", d["sobresale_mm"], 80, "E.2.2.4")]
    c = d.get("ciclopeo")
    if isinstance(c, dict):
        minimos += [("ancho del ciclópeo", c["ancho_mm"], 300, "E.2.2.4.2"), ("alto del ciclópeo", c["alto_mm"], 200, "E.2.2.4.2"),
                    ("f'c de la matriz del ciclópeo", c["fc_matriz_MPa"], c["fc_viga_MPa"], "E.2.2.4.2")]
    for nombre, v, lim, num in minimos:
        if fr(v) < fr(lim):
            faltas.append(f"{num}: {nombre} {v} (mínimo {lim})")
    if isinstance(c, dict):
        tope = min(fr(c["ancho_mm"]) / 2, F(250))
        if fr(c["piedra_mm"]) > tope:
            faltas.append(f"E.2.2.4.2: piedra de {c['piedra_mm']} mm (máximo {float(tope):.0f})")
        if fr(c["piedra_pct"]) > 40:
            faltas.append(f"E.2.2.4.2: la piedra es el {c['piedra_pct']} % del volumen (máximo 40 %)")
        avisos.append("E.2.2.4.2 aplica al ciclópeo cuando el suelo competente está a más de 700 mm")
    return _res("Medidas de cimentación E.2.2", ["NSR10-TituloE#E.2.2.1", "NSR10-TituloE#E.2.2.4"], faltas, avisos)


def co_losa_aligerada(d):
    """E.5.1.5.1: placa superior ≥ 50 mm, vigueta ≥ 80 mm y separación entre ejes ≤ 600 mm."""
    faltas = []
    if fr(d["placa_mm"]) < 50:
        faltas.append(f"E.5.1.5.1.3: placa superior {d['placa_mm']} mm (mínimo 50)")
    if fr(d["vigueta_mm"]) < 80:
        faltas.append(f"E.5.1.5.1.4: vigueta {d['vigueta_mm']} mm (mínimo 80)")
    if fr(d["separacion_mm"]) > 600:
        faltas.append(f"E.5.1.5.1.4: viguetas a {d['separacion_mm']} mm entre ejes (máximo 600)")
    return _res("Losa aligerada E.5.1.5", ["NSR10-TituloE#E.5.1.5"], faltas,
                ["la losa puede diseñarse por el Título C (E.5.1.2 a): con memoria de cálculo, decide el ingeniero"] if faltas else [])


def co_espesor_altura(muros, amenaza, N, h):
    """E.3.5.1 (altura libre ≤ 25 t) y E.3.5.3 + Tabla E.3.5-1 (espesor nominal mínimo) en los muros estructurales.
    amenaza = columna zona_amenaza de la fila del A-4: alta, intermedia o baja."""
    faltas = []
    for piso, t in sorted({(m["piso"], fr(m["t"])) for m in muros if m.get("estructural")}):
        r = M.co_espesor_E35(t * 1000, amenaza.lower(), N, piso)
        if r["estado"] != "cumple_requisito":
            faltas.append(f"E.3.5.3: piso {piso}, espesor {float(t * 1000):.0f} mm (mínimo {float(r['limite']):.0f})")
        a = M.co_altura_libre_E351(h[piso], t)
        if a["estado"] != "cumple_requisito":
            faltas.append(f"E.3.5.1: piso {piso}, altura libre {float(fr(h[piso])):.2f} m (máximo {float(a['limite']):.2f})")
    return _res("Espesor y altura E.3.5", ["NSR10-TituloE#E.3.5", "NSR10-TituloE#E.3.5.1"], faltas,
                ["con culata, E.3.5.1 pide además verificar la altura hasta su punto más alto"])


def co_seccion_columnas(muros, columnas):
    """E.4.3.2: cada columna de un muro estructural tiene al menos 20 000 mm² y el espesor del muro que confina.
    "Igual al del muro": se marca la que es más delgada; si es más gruesa solo se avisa (en una esquina una columna
    rectangular no puede igualar los dos muros)."""
    faltas, avisos = [], []
    segs = [(m, *_seg(m)) for m in muros if m.get("estructural")]
    revisadas = 0
    for k in columnas:
        x, y, bx, by = fr(k["x"]), fr(k["y"]), fr(k["bx"]), fr(k["by"])
        suyos = [(m, d) for m, d, c, a, b in segs if m["piso"] == k["piso"]
                 and abs((y if d == "X" else x) - c) <= (by if d == "X" else bx) / 2 + TOL_JUNTA
                 and a - TOL_CRUCE <= (x if d == "X" else y) <= b + TOL_CRUCE]
        if not suyos:
            continue
        revisadas += 1
        nombre = f"piso {k['piso']}: columna ({float(x):.2f}; {float(y):.2f}) de {float(bx * 100):.0f} × {float(by * 100):.0f} cm"
        if bx * by * 10 ** 6 < 20000:
            faltas.append(f"{nombre}: área {float(bx * by * 10 ** 6):.0f} mm² (mínimo 20000)")
            continue
        delgada = [m for m, d in suyos if (by if d == "X" else bx) < fr(m["t"]) - F(5, 1000)]
        if delgada:
            faltas.append(f"{nombre}: más delgada que el muro {delgada[0]['id']} que confina")
        elif any((by if d == "X" else bx) > fr(m["t"]) + F(5, 1000) for m, d in suyos):
            avisos.append(f"{nombre}: más gruesa que un muro que confina (E.4.3.2 pide el espesor del muro)")
    if not revisadas:
        raise KeyError("ninguna columna sobre un muro estructural: no se ha comprobado nada")
    return _res("Sección de columnas E.4.3.2", ["NSR10-TituloE#E.4.3.2-E.4.3.4"], faltas, avisos)


def co_juntas_cimentacion(muros, vigas=()):
    """E.2.4.1: juntas en la cimentación a distancias no mayores de 30 m (salvo estudio geotécnico del Título H)."""
    segs = [_seg(m) for m in muros if m["piso"] == 1] + [_seg(v) for v in vigas or ()]
    if not segs:
        raise KeyError("muros del primer piso")
    faltas = []
    for eje in ("X", "Y"):
        vals = [z for d, c, a, b in segs for z in ((a, b) if d == eje else (c,))]
        L = max(vals) - min(vals)
        if L > 30:
            faltas.append(f"E.2.4.1: la cimentación mide {float(L):.2f} m en {eje} sin junta declarada (máximo 30)")
    return _res("Juntas de cimentación E.2.4.1", ["NSR10-TituloE#E.2.4"], faltas)


CHEQUEOS = {"co_seccion_columnas": co_seccion_columnas, "co_juntas_cimentacion": co_juntas_cimentacion,
            "co_aberturas": co_aberturas, "co_columnas": co_columnas, "co_anillos_amarre": co_anillos_amarre,
            "co_cimentacion_malla": co_cimentacion_malla, "co_cimentacion_medidas": co_cimentacion_medidas,
            "co_losa_aligerada": co_losa_aligerada, "co_espesor_altura": co_espesor_altura}


def casos():
    ruta = RAIZ / "04_reglas" / "pruebas" / "TC-CHEQUEOS-CO-plantilla.yaml"
    return yaml.safe_load(open(ruta, encoding="utf-8"))["pruebas"] if ruta.exists() else []


def compara(c):
    """Fallas de un caso: estado y número de faltas contra el esperado del cálculo ciego."""
    ent = dict(c["entradas"])
    for k in ("h", "altura"):
        if k in ent and isinstance(ent[k], dict):
            ent[k] = {int(p): v for p, v in ent[k].items()}
    r = CHEQUEOS[c["metodo"]](**ent)
    pares = (("estado", c["esperado"]["estado"], r["estado"]), ("n_faltas", c["esperado"]["n_faltas"], len(r["faltas"])))
    return [f"{c['id']}: {k} esperado {a}, método {b}" for k, a, b in pares if a != b], r


# ================================================================ autoprueba
def _autoprueba():
    def mu(i, x0, y0, x1, y1, piso=1, est=True, t="0.12"):
        return {"id": i, "piso": piso, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "t": t, "estructural": est}
    col = lambda x, y, p=1: {"x": x, "y": y, "piso": p, "bx": "0.15", "by": "0.15"}
    caja = [mu("a", 0, 0, 3, 0), mu("b", 3, 0, 3, 3), mu("c", 0, 3, 3, 3), mu("d", 0, 0, 0, 3)]
    esquinas = [col(0, 0), col(3, 0), col(0, 3), col(3, 3)]
    assert co_columnas(caja, esquinas, [], {1: "2.4"})["estado"] == "cumple_requisito"
    assert len(co_columnas(caja, esquinas[:3], [], {1: "2.4"})["faltas"]) == 1
    largo = [mu("l", 0, 0, 8, 0)]                                    # 8 m: 3 tramos de ≤ 3,60
    nuevas = proponer_columnas(largo, [], {1: "2.4"})
    assert len(nuevas) == 4 and co_columnas(largo, nuevas, [], {1: "2.4"})["estado"] == "cumple_requisito"
    s = {(float(n["x"]), float(n["y"])): (n["bx"], n["by"]) for n in proponer_columnas(caja, [], {1: "2.4"})}
    assert s[(0.0, 0.0)] == (F(17, 100), F(12, 100))             # esquina, t 0,12: 0,12 × 0,12 no alcanza; 0,17 a lo largo de X
    assert seccion_propuesta([mu("a", 0, 0, 3, 0, t="0.15")], "1.5", 0, 1) == (F(135, 1000), F(15, 100))
    assert seccion_propuesta([mu("d", 0, 0, 0, 3, t="0.15")], 0, "1.5", 1) == (F(15, 100), F(135, 1000))
    arriba = proponer_columnas([mu("p2", 0, 0, 3, 0, piso=2)], [], {2: "2.4"})
    assert arriba and all("SIN columna debajo" in n["motivo"] for n in arriba)
    # un divisorio no pide columna (C-C1)
    assert co_columnas(caja + [mu("div", "1.5", 0, "1.5", 3, est=False)], esquinas, [], {1: "2.4"})["estado"] == "cumple_requisito"
    # aberturas: muro de 4 m con ventana de 1,0 × 1,0 al centro; sin esquina
    frente = [mu("f1", 0, 0, "1.5", 0), mu("f2", "2.5", 0, 4, 0), mu("lat", 0, 0, 0, 3)]
    v = lambda i, a, b, alto="1.0": {"id": i, "piso": 1, "direccion": "X", "eje": 0, "desde": a, "hasta": b, "alto": alto}
    assert co_aberturas(frente, [v("V1", "1.5", "2.5")], {1: "2.4"})["estado"] == "cumple_requisito"
    r = co_aberturas([mu("f2", "1.0", 0, 4, 0), mu("lat", 0, 0, 0, 3)], [v("P1", 0, "1.0", "2.1")], {1: "2.4"})
    assert len(r["faltas"]) == 1 and "esquina" in r["faltas"][0]
    # anillos: dos paños con borde común sin apoyo
    perim = [mu("a", 0, 0, 6, 0), mu("b", 6, 0, 6, 3), mu("c", 0, 3, 6, 3), mu("d", 0, 0, 0, 3)]
    panos = [(0, 0, 3, 3), (3, 0, 6, 3)]
    assert len(co_anillos_amarre(panos, perim, [])["faltas"]) == 1
    r = co_anillos_amarre(panos, perim, [{"x0": 3, "y0": 0, "x1": 3, "y1": 3}])
    assert r["estado"] == "cumple_requisito" and any("viga sin muro" in a for a in r["avisos"])
    assert "no alineados" in co_anillos_amarre(panos, perim, [{"x0": "3.05", "y0": 0, "x1": "3.05", "y1": 3}])["faltas"][0]
    # cimentación: anillo de 3 × 6 a ejes con vigas de 0,30 → interior 2,70 × 5,70: > 4 m y 2,11 > 2
    vc = lambda x0, y0, x1, y1: {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "b": "0.30"}
    malla = [vc(0, 0, 3, 0), vc(0, 6, 3, 6), vc(0, 0, 0, 6), vc(3, 0, 3, 6)]
    r = co_cimentacion_malla([], malla)
    assert r["anillos"] == 1 and len(r["faltas"]) == 1 and "4,0" in r["faltas"][0] and "> 2" in r["faltas"][0]
    assert co_cimentacion_malla([], malla + [vc(0, 3, 3, 3)])["estado"] == "cumple_requisito"
    ese = co_cimentacion_malla([], [vc(0, 0, 3, 0), vc(0, 0, 0, 3), vc(3, 0, 3, 3)])                   # U abierta
    assert ese["estado"] == "hallazgo" and "ningún anillo" in ese["faltas"][0]
    # E.2.1.4: la viga a ejes (0 a 3) cubre un muro que llega hasta la cara exterior (-0,075 a 3,075); sin viga, falta
    muro = [mu("m", "-0.075", 0, "3.075", 0)]
    assert not any("E.2.1.4" in f for f in co_cimentacion_malla(muro, malla)["faltas"])
    assert any("E.2.1.4" in f for f in co_cimentacion_malla(muro, malla[1:])["faltas"])
    med = {"b_mm": 300, "h_mm": 300, "fondo_mm": 420, "sobresale_mm": 80}
    assert len(co_cimentacion_medidas(2, med)["faltas"]) == 1
    assert len(co_losa_aligerada({"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 650})["faltas"]) == 1
    assert co_espesor_altura(caja, "Alta", 1, {1: "2.4"})["estado"] == "cumple_requisito"
    assert len(co_espesor_altura([mu("x", 0, 0, 3, 0, t="0.09")], "Alta", 1, {1: "2.4"})["faltas"]) == 2
    rect = lambda bx, by: [{"x": 0, "y": 0, "piso": 1, "bx": bx, "by": by}]
    esquina = [mu("a", 0, 0, 3, 0), mu("d", 0, 0, 0, 3)]
    assert len(co_seccion_columnas(esquina, rect("0.12", "0.12"))["faltas"]) == 1            # 14 400 mm²
    assert len(co_seccion_columnas([mu("a", 0, 0, 3, 0, t="0.15")], rect("0.20", "0.12"))["faltas"]) == 1   # delgada
    r = co_seccion_columnas(esquina, rect("0.12", "0.20"))
    assert r["estado"] == "cumple_requisito" and r["avisos"]
    assert co_juntas_cimentacion([mu("a", 0, 0, 30, 0)])["estado"] == "cumple_requisito"
    assert co_juntas_cimentacion([mu("a", 0, 0, "30.5", 0)])["estado"] == "hallazgo"
    # vigas intermedias: caja de 6 × 4 a ejes con vigas de 0,30 → interior 5,70 × 3,70 falla; una viga en x = 3 la parte en dos
    # anillos de 2,70 × 3,70; en 12 × 4 hacen falta tres partes (interior 3,80 × 3,70)
    caja = lambda X, Y: [{"x0": 0, "y0": 0, "x1": X, "y1": 0, "b": "0.3"}, {"x0": 0, "y0": Y, "x1": X, "y1": Y, "b": "0.3"},
                         {"x0": 0, "y0": 0, "x1": 0, "y1": Y, "b": "0.3"}, {"x0": X, "y0": 0, "x1": X, "y1": Y, "b": "0.3"}]
    vi = proponer_vigas_intermedias(caja(6, 4), "0.3")
    assert [(v["x0"], v["x1"], v["y0"], v["y1"]) for v in vi] == [(3, 3, 0, 4)], vi
    assert co_cimentacion_malla([], caja(6, 4) + vi)["estado"] == "cumple_requisito"
    vi = proponer_vigas_intermedias(caja(12, 4), "0.3")
    assert sorted(v["x0"] for v in vi) == [4, 8] and co_cimentacion_malla([], caja(12, 4) + vi)["estado"] == "cumple_requisito", vi
    # una viga cortada dentro del anillo (bajo un muro con paso) se completa en vez de poner otra
    corta = caja(6, 4) + [{"x0": F(13, 5), "y0": 0, "x1": F(13, 5), "y1": 3, "b": "0.3"}]
    assert [(v["x0"], v["y0"], v["y1"]) for v in proponer_vigas_intermedias(corta, "0.3")] == [(F(13, 5), 0, 4)]
    assert proponer_vigas_intermedias(caja(3, 3), "0.3") == []
    # anillo cuadrado de 5 × 5 (interior 4,70 × 4,70): un corte en cada sentido, no ocho tiras de 0,62 m (3-dic)
    vi = proponer_vigas_intermedias(caja(5, 5), "0.3")
    assert len(vi) <= 3 and co_cimentacion_malla([], caja(5, 5) + vi)["estado"] == "cumple_requisito", vi
    assert {(v["x0"], v["y0"]) for v in vi} >= {(F(5, 2), 0)}, vi
    print("autoprueba de chequeos CO: OK")


def _casos():
    todos = casos()
    fallas = [f for c in todos for f in compara(c)[0]]
    for f in fallas:
        print("   ✗", f)
    print(f"casos del cálculo ciego: {len(todos) - len({f.split(':')[0] for f in fallas})}/{len(todos)} coinciden; "
          f"aprobados por Sergio: {sum(c.get('revision') == 'aprobada' for c in todos)}/{len(todos)}")
    if fallas or not todos:
        sys.exit(1)


if __name__ == "__main__":
    _autoprueba()
    _casos()
