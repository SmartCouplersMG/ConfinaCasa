"""Láminas A3 horizontales (HTML con un SVG por hoja) del proyecto fijado:
E-01 plantas estructurales por piso, E-02 planta de cimentación, E-03 cuadros y detalles, E-04 especificación,
E-05 opciones de unión muro-columna (dentada y grafil en juntas).

Se dibuja solo lo que traen los datos confirmados y la especificación (motor/especificacion.py, BORRADOR sin casos
aprobados). Lo que la especificación deja en `derivar` se rotula "lo define el ingeniero"; los radios de doblez y las
proporciones del cimiento en Perú son ilustrativos y no llevan cifra. Unidades del SVG: mm de papel (viewBox 420 × 297).
Uso: python -X utf8 app/lamina.py      # autoprueba
"""
import math
import random
import re
import sys
import textwrap
from fractions import Fraction
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "motor"))
import especificacion as ESP  # noqa: E402
import proyecto as P  # noqa: E402

ESCALAS = (50, 75, 100, 125, 150, 200, 250, 300)
EJE = ' stroke-dasharray="6 1.2 1 1.2"'
OCULTA = ' stroke-dasharray="2 1"'
PIE = ("BORRADOR. No es un plano para construir: lo dibuja un programa a partir de los datos que usted confirmó; la especificación "
       "da mínimos de la norma (generador con casos revisados), no un diseño; la vivienda necesita planos firmados por un profesional.")
NORMA = {"CO": "COLOMBIA · NSR-10 TÍTULO E", "PE": "PERÚ · E.070-2006 / E.030-2026"}
ZONA = (15, 15, 405, 232)                 # área de dibujo dentro del marco, encima de la banda del rótulo
TMIN = 2.5                                # alto mínimo de letra en papel (mm): por debajo no se lee impreso en A3


# ---------------------------------------------------------------- primitivas
def _n(v):
    return float(v) if v is not None else None


def _m(v, d=2):
    return f"{float(v):.{d}f}".replace(".", ",")


def _g(v):
    if isinstance(v, Fraction):
        v = float(v)
    return f"{v:g}".replace(".", ",") if isinstance(v, float) else "" if v is None else str(v)


_UNI = [(re.compile(r"\bF'C\b"), "f'c"), (re.compile(r"\bMPA\b"), "MPa"), (re.compile(r"\bKGF\b"), "kgf"), (re.compile(r"\bKG\b"), "kg"), (re.compile(r"\bKN\b"), "kN"),
        (re.compile(r"\bMM\b"), "mm"), (re.compile(r"\bCM\b"), "cm"), (re.compile(r"\bM([²³])"), r"m\1"),
        (re.compile(r"(\d)\s?M\b"), r"\1 m")]


def _unidades(s):
    """Al pasar un rótulo a mayúsculas, los símbolos de unidad quedan como se escriben: m, mm, cm, MPa, kN, kgf."""
    for r, b in _UNI:
        s = r.sub(b, s)
    return s


def T(x, y, s, t=2.2, a="start", rot=None, negrita=False, up=True, color="#000"):
    nb = ' font-weight="bold"' if negrita else ""
    t = max(t, TMIN)
    if rot:                                      # girar un grupo: el texto girado con x, y propios se deforma en Chrome
        return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot})">{T(0, 0, s, t, a, None, negrita, up, color)}</g>'
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{t}" text-anchor="{a}" fill="{color}"{nb}>'
            f'{escape(_unidades(str(s).upper()) if up else str(s))}</text>')


def Tn(x, y, lineas, t=1.8, a="start"):
    """Varias líneas de texto, una debajo de otra."""
    t = max(t, TMIN)
    return "".join(T(x, y + i * t * 1.3, s, t, a) for i, s in enumerate(lineas))


def L(x1, y1, x2, y2, w=0.18, extra=""):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#000" stroke-width="{w}"{extra}/>'


def R(x, y, w, h, sw=0.5, fill="none", extra=""):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="#000" stroke-width="{sw}"{extra}/>'


def _tick(x, y):
    return L(x - 0.8, y + 0.8, x + 0.8, y - 0.8, 0.35)


def cota_h(x1, x2, y, txt, t=1.8):
    return L(x1 - 1, y, x2 + 1, y, 0.13) + _tick(x1, y) + _tick(x2, y) + T((x1 + x2) / 2, y - 0.7, txt, t, "middle")


def cota_v(x, y1, y2, txt, t=1.8):
    return (L(x, y1 - 1, x, y2 + 1, 0.13) + _tick(x, y1) + _tick(x, y2)
            + T(x - 0.7, (y1 + y2) / 2, txt, t, "middle", rot=-90))


def burbuja(x, y, s):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="#fff" stroke="#000" stroke-width="0.25"/>'
            + T(x, y + 0.9, s, 2.6, "middle", negrita=True))


def _envuelve(s, n=44):
    return textwrap.wrap(str(s).upper(), n) or [""]


# ---------------------------------------------------------------- geometría de planta
def _agrupa(v, tol=0.05):
    g = []
    for a in sorted(v):
        if g and a - g[-1][-1] <= tol:
            g[-1].append(a)
        else:
            g.append([a])
    return [sum(x) / len(x) for x in g]


def _ejes(muros):
    """Ejes en las coordenadas de los muros ortogonales: x (números) y y (letras). Los muros inclinados no dan eje."""
    xs, ys = [], []
    for m in muros:
        x0, y0, x1, y1 = (_n(m[k]) for k in ("x0", "y0", "x1", "y1"))
        if abs(x0 - x1) < 0.01:
            xs.append((x0 + x1) / 2)
        elif abs(y0 - y1) < 0.01:
            ys.append((y0 + y1) / 2)
    return _agrupa(xs), _agrupa(ys)


def _letra(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _clave(c):
    a, b = round(float(c.get("bx") or 0.2) * 100), round(float(c.get("by") or 0.2) * 100)
    return min(a, b), max(a, b)


def _tipos(cols):
    return {k: f"C-{i + 1}" for i, k in enumerate(sorted({_clave(c) for c in cols}))}


def _con_inclinados(p):
    """Proyecto con los muros inclinados (sus tramos macizos) en `muros` y sus puertas y ventanas en `vanos`, con
    coordenadas: el dibujo de planta y la caja no distinguen el ángulo (4-dic). Cadenas de cotas y ejes los ignoran solos."""
    if not p.get("muros_inclinados"):
        return p
    import proyecto as PR
    mu, va = list(p["muros"]), list(p.get("vanos") or [])
    for m in p["muros_inclinados"]:
        x0, y0, x1, y1 = (_n(m[k]) for k in ("x0", "y0", "x1", "y1"))
        lg = math.hypot(x1 - x0, y1 - y0)
        mu += [dict(q, inclinado=True) for q in PR.piezas_inclinado(m)]
        for v in m.get("vanos") or []:
            a, b = _n(v["desde"]) / lg, _n(v["hasta"]) / lg
            va.append({**{k: v[k] for k in ("id", "tipo") if k in v}, "piso": m["piso"], "inclinado": True,
                       "x0": x0 + (x1 - x0) * a, "y0": y0 + (y1 - y0) * a, "x1": x0 + (x1 - x0) * b, "y1": y0 + (y1 - y0) * b})
    return {**p, "muros": mu, "vanos": va}


def _caja(p):
    p, pts, marg = _con_inclinados(p), [], 0.1
    for k in ("muros", "vanos", "vigas_cimentacion"):
        for x in p.get(k) or []:
            pts += [(_n(x["x0"]), _n(x["y0"])), (_n(x["x1"]), _n(x["y1"]))]
            marg = max(marg, _n(x.get("b") or 0) / 2)
    for c in p.get("columnas") or []:
        pts.append((_n(c["x"]), _n(c["y"])))
        marg = max(marg, float(c.get("bx") or 0.2) / 2, float(c.get("by") or 0.2) / 2)
    marg = max([marg] + [float(v["t"]) / 2 for v in (p.get("niveles") or {}).values()])
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    return min(xs) - marg, min(ys) - marg, max(xs) + marg, max(ys) + marg


def _dist(pt, a, b):
    ax, ay, bx, by = *a, *b
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    u = 0 if l2 == 0 else max(0, min(1, ((pt[0] - ax) * dx + (pt[1] - ay) * dy) / l2))
    return math.hypot(pt[0] - ax - u * dx, pt[1] - ay - u * dy)


def _dentro(pt, pol):
    """Punto estrictamente dentro de un polígono convexo (cualquier sentido de giro)."""
    cr = [(b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0]) for a, b in zip(pol, pol[1:] + pol[:1])]
    return all(c > 1e-12 for c in cr) or all(c < -1e-12 for c in cr)


def _contorno(pols, eps=1e-4):
    """Tramos del borde de la unión de polígonos convexos: cada lado se corta donde lo cruzan los otros y se guarda el
    trozo cuyo lado exterior no cae dentro de otro polígono. Así los cruces de vigas no dejan líneas ocultas de más."""
    out = []
    for i, pol in enumerate(pols):
        otros = pols[:i] + pols[i + 1:]
        c = (sum(q[0] for q in pol) / len(pol), sum(q[1] for q in pol) / len(pol))
        for a, b in zip(pol, pol[1:] + pol[:1]):
            d = (b[0] - a[0], b[1] - a[1])
            lg = math.hypot(*d)
            if lg < 1e-9:
                continue
            ts = {0.0, 1.0}
            for q in otros:
                for e0, e1 in zip(q, q[1:] + q[:1]):
                    f = (e1[0] - e0[0], e1[1] - e0[1])
                    den = d[0] * f[1] - d[1] * f[0]
                    if abs(den) > 1e-12:
                        u = ((e0[0] - a[0]) * f[1] - (e0[1] - a[1]) * f[0]) / den
                        w = ((e0[0] - a[0]) * d[1] - (e0[1] - a[1]) * d[0]) / den
                        if 0 < u < 1 and -1e-9 <= w <= 1 + 1e-9:
                            ts.add(u)
            nrm = (d[1] / lg, -d[0] / lg)
            if nrm[0] * (a[0] - c[0]) + nrm[1] * (a[1] - c[1]) < 0:
                nrm = (-nrm[0], -nrm[1])                                   # normal hacia fuera del polígono
            ts = sorted(ts)
            for t0, t1 in zip(ts, ts[1:]):
                m = (a[0] + d[0] * (t0 + t1) / 2 + nrm[0] * eps, a[1] + d[1] * (t0 + t1) / 2 + nrm[1] * eps)
                if t1 - t0 > 1e-9 and not any(_dentro(m, q) for q in otros):
                    tramo = ((a[0] + d[0] * t0, a[1] + d[1] * t0), (a[0] + d[0] * t1, a[1] + d[1] * t1))
                    if out and math.dist(out[-1][1], tramo[0]) < 1e-9 and abs(
                            (out[-1][1][0] - out[-1][0][0]) * d[1] - (out[-1][1][1] - out[-1][0][1]) * d[0]) < 1e-12:
                        tramo = (out.pop()[0], tramo[1])                   # junta trozos seguidos del mismo lado
                    out.append(tramo)
    return out


def _rotulo_vano(txt, dos, a, b, nv, h, choca, cw):
    """Rótulo del vano (id · dintel) en el primer sitio libre: a cada lado del muro, en una línea o en dos, y en un muro
    vertical corrido hacia uno de los extremos del vano. None si ninguno queda libre (lo pone el que llama)."""
    t, cx, cy = TMIN, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    vert = abs(b[1] - a[1]) > abs(b[0] - a[0])
    for lado in (-1, 1):
        n = (nv[0] * lado, nv[1] * lado)
        for lineas in ([txt],) + ((dos,) if dos else ()):
            w, hh = max(len(x) for x in lineas) * cw, t * (0.8 + 1.3 * (len(lineas) - 1)) + 0.3
            if vert:
                x = cx + n[0] * (h + 1)
                ancla, x0 = ("start", x) if n[0] > 0 else ("end", x - w)
                for f in (0.5, 0.15, 0.85):
                    y = a[1] + (b[1] - a[1]) * f - hh / 2 + 0.8 * t
                    if not choca((x0, y - 0.8 * t, x0 + w, y - 0.8 * t + hh)):
                        return Tn(x, y, lineas, 1.5, ancla)
            else:
                y = cy + n[1] * (h + 1) + (0.8 * t if n[1] > 0 else -hh + 0.8 * t)
                if not choca((cx - w / 2, y - 0.8 * t, cx + w / 2, y - 0.8 * t + hh)):
                    return Tn(cx, y, lineas, 1.5, "middle")
    return None


def _planta(p, piso, ox, oy, s, caja, ejes, tipos, cimentacion=False, capa=None, cortes=None, marcas=None):
    """Una planta. ox, oy: esquina superior izquierda de la caja en el papel; s: mm de papel por metro.
    capa(piso, X, Y, s) -> trazos: planta de losa o de cubierta; los muros de abajo van en línea oculta, sin vanos."""
    p = _con_inclinados(p)
    bx0, by0, bx1, by1 = caja
    X = lambda x: ox + (_n(x) - bx0) * s
    Y = lambda y: oy + (_n(y) - by0) * s
    top, bot, izq, der = Y(by0), Y(by1), X(bx0), X(bx1)
    o = []
    xs, ys = ejes
    cad = 9 if not cimentacion and not capa else 0           # estructural: cadena de cotas de vanos y columnas junto al muro
    # ejes, burbujas y cotas: los ejes hacen de líneas de referencia de las cotas
    alto = [False] * len(xs)
    for i, x in enumerate(xs):
        alto[i] = i > 0 and not alto[i - 1] and X(x) - X(xs[i - 1]) < 7
        yb = top - 19 - cad - (7 if alto[i] else 0)
        o += [L(X(x), yb + 3, X(x), bot + 2, 0.13, EJE), burbuja(X(x), yb, str(i + 1))]
    alto = [False] * len(ys)
    for i, y in enumerate(ys):
        alto[i] = i > 0 and not alto[i - 1] and Y(y) - Y(ys[i - 1]) < 7
        xb = izq - 19 - cad - (7 if alto[i] else 0)
        o += [L(xb + 3, Y(y), der + 2, Y(y), 0.13, EJE), burbuja(xb, Y(y), _letra(i))]
    for a, b in zip(xs, xs[1:]):
        o.append(cota_h(X(a), X(b), top - 6 - cad, _m(b - a)))
    for a, b in zip(ys, ys[1:]):
        o.append(cota_v(izq - 6 - cad, Y(a), Y(b), _m(b - a)))
    if len(xs) > 2:
        o.append(cota_h(X(xs[0]), X(xs[-1]), top - 12 - cad, _m(xs[-1] - xs[0])))
    if len(ys) > 2:
        o.append(cota_v(izq - 12 - cad, Y(ys[0]), Y(ys[-1]), _m(ys[-1] - ys[0])))
    if cad and xs and ys:                                    # muros de fachada: extremos, ejes, bordes de vanos y columnas
        for horiz, c, fijo in ((True, ys[0], top - 6), (True, ys[-1], bot + 9), (False, xs[0], izq - 6), (False, xs[-1], der + 6)):
            o += _cadena(p, piso, horiz, c, xs if horiz else ys, X if horiz else Y, fijo, 1 if fijo > (bot if horiz else der) - 1 else -1)
        extra_b = extra_d = 0                                # ejes interiores con vanos o columnas intermedias: filas rotuladas afuera
        for i, c in enumerate(ys[1:-1], 1):
            tr = _cadena(p, piso, True, c, xs, X, bot + 16 + extra_b, 1, f"EJE {_letra(i)}")
            if tr:
                o += tr
                extra_b += 7
        for i, c in enumerate(xs[1:-1], 1):
            tr = _cadena(p, piso, False, c, ys, Y, der + 13 + extra_d, 1, f"EJE {i + 1}")
            if tr:
                o += tr
                extra_d += 7
        cad += extra_b + 3

    if cimentacion:
        pols = []
        for v in p.get("vigas_cimentacion") or []:
            a, b = (_n(v["x0"]), _n(v["y0"])), (_n(v["x1"]), _n(v["y1"]))
            lg = math.dist(a, b)
            if lg < 1e-6:
                continue
            nx, ny = -(b[1] - a[1]) / lg * _n(v["b"]) / 2, (b[0] - a[0]) / lg * _n(v["b"]) / 2
            pols.append(((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)))
        o += [L(X(p0[0]), Y(p0[1]), X(p1[0]), Y(p1[1]), 0.25, OCULTA) for p0, p1 in _contorno(pols)]
    elif capa:
        t = float(p["niveles"][str(piso)]["t"])
        for m in p["muros"]:
            if m["piso"] != piso:
                continue
            a, b = (_n(m["x0"]), _n(m["y0"])), (_n(m["x1"]), _n(m["y1"]))
            lg = math.dist(a, b)
            if lg < 1e-6:
                continue
            nx, ny = -(b[1] - a[1]) / lg * t / 2, (b[0] - a[0]) / lg * t / 2
            o += [L(X(a[0] + k * nx), Y(a[1] + k * ny), X(b[0] + k * nx), Y(b[1] + k * ny), 0.18, OCULTA) for k in (-1, 1)]
        o += capa(piso, X, Y, s)
    else:
        t = float(p["niveles"][str(piso)]["t"])
        ms = [m for m in p["muros"] if m["piso"] == piso]
        capas = ([], [], [])
        for m in ms:
            a, b = (_n(m["x0"]), _n(m["y0"])), (_n(m["x1"]), _n(m["y1"]))
            lg = math.dist(a, b)
            if lg < 1e-6:
                continue
            u = ((b[0] - a[0]) / lg, (b[1] - a[1]) / lg)
            otros = [((_n(q["x0"]), _n(q["y0"])), (_n(q["x1"]), _n(q["y1"]))) for q in ms if q is not m]
            # el extremo que llega a otro muro se prolonga t/2 para que las esquinas y las T se unan sin muesca
            ea, eb = (t / 2 if any(_dist(pt, *q) < 0.75 * t for q in otros) else 0 for pt in (a, b))
            borde = 0.5 if m.get("estructural") else 0.3
            for capa, ext, w, trazo in ((0, borde / s, t * s + 2 * borde, "#000"), (1, 0, t * s, "#fff"),
                                        (2, 0, t * s, "url(#ach)" if m.get("estructural") else "none")):
                A = (a[0] - u[0] * (ea + ext), a[1] - u[1] * (ea + ext))
                B = (b[0] + u[0] * (eb + ext), b[1] + u[1] * (eb + ext))
                capas[capa].append(f'<line x1="{X(A[0]):.2f}" y1="{Y(A[1]):.2f}" x2="{X(B[0]):.2f}" y2="{Y(B[1]):.2f}" '
                                   f'stroke="{trazo}" stroke-width="{w:.2f}"/>')
        o += capas[0] + capas[1] + capas[2]
        # obstáculos para el rótulo de cada vano: muros, columnas con sus rótulos (C-n, CT) y el barrido de las puertas
        cw = TMIN * 0.6                                          # ancho aproximado de un carácter
        obst = [(min(X(m["x0"]), X(m["x1"])) - t * s / 2, min(Y(m["y0"]), Y(m["y1"])) - t * s / 2,
                 max(X(m["x0"]), X(m["x1"])) + t * s / 2, max(Y(m["y0"]), Y(m["y1"])) + t * s / 2) for m in ms]
        for c in p.get("columnas") or []:
            if c.get("piso") == piso:
                bx, by, cx, cy = float(c.get("bx") or 0.2) * s, float(c.get("by") or 0.2) * s, X(c["x"]), Y(c["y"])
                obst += [(cx - bx / 2, cy - by / 2, cx + bx / 2, cy + by / 2),
                         (cx + bx / 2 + 0.2, cy + by / 2, cx + bx / 2 + 0.6 + 6 * cw, cy + by / 2 + 4.6 + 0.5)]
        for v in p.get("vanos") or []:
            if v["piso"] == piso and v["tipo"] == "puerta":
                a_, b_ = (X(v["x0"]), Y(v["y0"])), (X(v["x1"]), Y(v["y1"]))
                lg_ = math.dist(a_, b_)
                if lg_ > 1e-6:
                    hj = (a_[0] - (b_[1] - a_[1]), a_[1] + (b_[0] - a_[0]))
                    obst.append((min(a_[0], b_[0], hj[0]), min(a_[1], b_[1], hj[1]), max(a_[0], b_[0], hj[0]), max(a_[1], b_[1], hj[1])))
        choca = lambda r: any(r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] for q in obst)
        for v in p.get("vanos") or []:
            if v["piso"] != piso:
                continue
            a, b = (X(v["x0"]), Y(v["y0"])), (X(v["x1"]), Y(v["y1"]))
            lg = math.dist(a, b)
            if lg < 1e-6:
                continue
            u = ((b[0] - a[0]) / lg, (b[1] - a[1]) / lg)
            nv = (-u[1], u[0])
            h = t * s / 2
            if v["tipo"] == "puerta":
                hoja = (a[0] + nv[0] * lg, a[1] + nv[1] * lg)
                giro = 1 if (hoja[0] - a[0]) * (b[1] - a[1]) - (hoja[1] - a[1]) * (b[0] - a[0]) > 0 else 0
                o += [L(a[0], a[1], *hoja, 0.3),
                      f'<path d="M{hoja[0]:.2f},{hoja[1]:.2f} A{lg:.2f},{lg:.2f} 0 0 {giro} {b[0]:.2f},{b[1]:.2f}" '
                      f'fill="none" stroke="#000" stroke-width="0.13"/>']
            else:
                o += [L(a[0] + nv[0] * k, a[1] + nv[1] * k, b[0] + nv[0] * k, b[1] + nv[1] * k, 0.18) for k in (-h, 0, h)]
            mx, my = (a[0] + b[0]) / 2 - nv[0] * (h + 2), (a[1] + b[1]) / 2 - nv[1] * (h + 2)
            dn = next((nom for (x0, y0, x1, y1), _, nom in (marcas or {}).get("dint", [])
                       if _dist(((x0 + x1) / 2, (y0 + y1) / 2), (_n(v["x0"]), _n(v["y0"])), (_n(v["x1"]), _n(v["y1"]))) < 0.15), None)
            txt = (v.get("id") or "") + (f" · {dn}" if dn else "")
            o.append(_rotulo_vano(txt, [v.get("id") or "", dn] if dn else None, a, b, nv, h, choca, cw) or T(mx, my + 0.6, txt, 1.5, "middle"))
    for c in p.get("columnas") or []:
        if c.get("piso") != (1 if cimentacion else piso):
            continue
        bx, by = float(c.get("bx") or 0.2) * s, float(c.get("by") or 0.2) * s
        cx, cy = X(c["x"]), Y(c["y"])
        o += [f'<rect x="{cx - bx / 2:.2f}" y="{cy - by / 2:.2f}" width="{bx:.2f}" height="{by:.2f}" fill="#000"/>',
              T(cx + bx / 2 + 0.4, cy + by / 2 + 1.9, tipos[_clave(c)], 1.5)]          # abajo: arriba van vanos y vigas
        ct = (marcas or {}).get("cols", {}).get((round(_n(c["x"]), 1), round(_n(c["y"]), 1), 1 if cimentacion else piso))
        if ct:
            o.append(T(cx + bx / 2 + 0.4, cy + by / 2 + 4.6, ct, 1.5, color="#1f7fbf"))
    libres = [(_n(c["x"]), _n(c["y"])) for c in p.get("columnas") or [] if c.get("piso") == (1 if cimentacion else piso)]
    libres += [((_n(v["x0"]) + _n(v["x1"])) / 2, (_n(v["y0"]) + _n(v["y1"])) / 2) for v in p.get("vanos") or [] if v["piso"] == piso]
    for (x0, y0, x1, y1), horiz, nom in (marcas or {}).get("vigas", []):
        # el rótulo va en el punto del tramo más lejos de columnas y vanos (sus rótulos ya ocupan esos sitios)
        x, y = max(((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f) for f in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)),
                   key=lambda q: min((math.dist(q, c) for c in libres), default=0))
        o.append(T(X(x), Y(y) - 2.8, nom, 1.6, "middle", negrita=True, color="#1f7fbf") if horiz else
                 T(X(x) - 2.8, Y(y), nom, 1.6, "middle", rot=-90, negrita=True, color="#1f7fbf"))
    if cortes:
        o += _marcas_corte(cortes, X, Y, izq, der, top, bot)
    return o, (izq + der) / 2, bot + (cad + 3 if cad else 0)


def _cadena(p, piso, horiz, c, ejes_l, A, fijo, sgn, rotulo=None):
    """Cadena de cotas parciales (m) de la línea de muro horizontal (y = c) o vertical (x = c): extremos de muro, ejes que
    la cruzan, bordes de vanos y centros de columnas. Si el texto no cabe en su tramo, se corre hacia afuera (sgn)."""
    k, j = (0, 1) if horiz else (1, 0)
    vals, ext = [], []
    for m in p["muros"]:
        a, b = (_n(m["x0"]), _n(m["y0"])), (_n(m["x1"]), _n(m["y1"]))
        if m["piso"] == piso and abs(a[j] - c) < 0.05 and abs(b[j] - c) < 0.05:
            vals += [a[k], b[k]]
            ext.append((min(a[k], b[k]), max(a[k], b[k])))
    if not ext:
        return []
    lo, hi = min(e[0] for e in ext), max(e[1] for e in ext)
    vals += [e for e in ejes_l if lo - 0.01 <= e <= hi + 0.01]
    for v in p.get("vanos") or []:
        a, b = (_n(v["x0"]), _n(v["y0"])), (_n(v["x1"]), _n(v["y1"]))
        if v["piso"] == piso and abs(a[j] - c) < 0.1 and abs(b[j] - c) < 0.1:
            vals += [a[k], b[k]]
    vals += [(_n(q["x"]), _n(q["y"]))[k] for q in p.get("columnas") or [] if q.get("piso") == piso and abs((_n(q["x"]), _n(q["y"]))[j] - c) < 0.1]
    vs = []
    for v in sorted(vals):
        if not vs or v - vs[-1] > 0.02:
            vs.append(v)
    if all(any(abs(v - e) < 0.02 for e in ejes_l) for v in vs):
        return []                                            # solo ejes: ya están en la cota de ejes
    o, corrido = [], False
    if rotulo:
        o.append(T(A(vs[0]) - 2, fijo + 0.9, rotulo, 1.8, "end", negrita=True) if horiz else
                 T(fijo + 0.9, A(vs[0]) - 2, rotulo, 1.8, "start", rot=-90, negrita=True))
    for a, b in zip(vs, vs[1:]):
        pa, pb, txt = A(a), A(b), _m(b - a)
        cabe = abs(pb - pa) > len(txt) * 1.5 + 0.8
        d = 0 if cabe or corrido else sgn * 3.2                # dos tramos cortos seguidos: uno adentro y otro afuera
        corrido = not cabe and not corrido
        if horiz:
            o += [L(pa - 1, fijo, pb + 1, fijo, 0.13), _tick(pa, fijo), _tick(pb, fijo),
                  T((pa + pb) / 2, fijo - 0.7 + d + (3.2 if d > 0 else 0), txt, 1.8, "middle")]
        else:
            o += [L(fijo, pa - 1, fijo, pb + 1, 0.13), _tick(fijo, pa), _tick(fijo, pb),
                  T(fijo - 0.7 + d + (3.2 if d > 0 else 0), (pa + pb) / 2, txt, 1.8, "middle", rot=-90)]
    return o


def _escala(w, h, aw, ah):
    return next((d for d in ESCALAS if w * 1000 / d <= aw and h * 1000 / d <= ah), ESCALAS[-1])


def _plantas(p, pisos, ejes, tipos, cimentacion=False, capa=None, titulo=None, caja=None, cortes=None, marcas=None):
    """Coloca las plantas lado a lado en la zona de dibujo con la mayor escala normalizada que quepa."""
    caja = caja or _caja(p)
    w, h = caja[2] - caja[0], caja[3] - caja[1]
    n = len(pisos)
    celda = (ZONA[2] - ZONA[0]) / n
    aw, ah = celda - 38, ZONA[3] - ZONA[1] - 30 - 18
    den = _escala(w, h, aw, ah)
    s = 1000 / den
    o = []
    for i, piso in enumerate(pisos):
        ox = ZONA[0] + i * celda + 30 + (celda - 30 - w * s) / 2
        oy = ZONA[1] + 30 + (ah - h * s) / 2
        mk = None
        if marcas:
            mk = {"cols": marcas.get("cols", {}), "vigas": marcas.get("cim" if cimentacion else piso, []),
                  "dint": [] if cimentacion else marcas.get(("dint", piso), [])}
        trazos, cx, bot = _planta(p, piso, ox, oy, s, caja, ejes, tipos, cimentacion, capa, cortes, mk)
        tit = titulo(piso) if titulo else "PLANTA DE CIMENTACIÓN" if cimentacion else f"PLANTA ESTRUCTURAL PISO {piso}"
        o += trazos + [T(cx, bot + 9, tit, 3.2, "middle", negrita=True), L(cx - 30, bot + 10.2, cx + 30, bot + 10.2, 0.35),
                       T(cx, bot + 14, f"ESCALA 1:{den}", 2.2, "middle")]
    return o, den, s


# ---------------------------------------------------------------- losas: paños, vigas y viguetas
TOL_LOSA = 0.10           # mismo eje / se tocan en la planta de losas: menos que el espesor de un muro (Neiva trae muros a la cara)
SEP_VIGUETA = 0.40        # supuesto si el proyecto no trae losa_aligerada (vigueta de 0,10 m + bloque de 0,30 m)


def _orto(q):
    """("X", y, a, b) o ("Y", x, a, b) de un segmento a escuadra; None si es inclinado o sin largo."""
    x0, y0, x1, y1 = (_n(q[k]) for k in ("x0", "y0", "x1", "y1"))
    if abs(y0 - y1) < 0.01 and abs(x1 - x0) > 0.01:
        return "X", (y0 + y1) / 2, min(x0, x1), max(x0, x1)
    if abs(x0 - x1) < 0.01 and abs(y1 - y0) > 0.01:
        return "Y", (x0 + x1) / 2, min(y0, y1), max(y0, y1)
    return None


def _vigas_nivel(p, n):
    v = p.get("vigas") or {}
    return list(v.get(str(n)) or v.get(n) or [])


def _apoyos(p, n):
    """(apoyos, todos): segmentos a escuadra de los muros de carga y vigas del nivel n, más las puertas y ventanas de un
    muro de carga (la viga de amarre sigue corrida encima, como dintel); `todos` suma los demás muros y vanos del piso."""
    apo = [o for o in map(_orto, [m for m in p["muros"] if m["piso"] == n and m.get("estructural")] + _vigas_nivel(p, n)) if o]
    vanos = [o for o in map(_orto, [v for v in p.get("vanos") or [] if v["piso"] == n]) if o]
    todos = [o for o in map(_orto, [m for m in p["muros"] if m["piso"] == n]) if o] + vanos
    apo += [v for v in vanos if any(o[0] == v[0] and abs(o[1] - v[1]) <= TOL_LOSA and
                                    (abs(o[3] - v[2]) <= TOL_LOSA or abs(o[2] - v[3]) <= TOL_LOSA) for o in apo)]
    return apo, todos


def panos_losa(p, n):
    """Paños rectangulares de la losa del nivel n (sobre los muros del piso n), deterministas:
    1) malla con las líneas de los muros de carga y vigas del nivel; 2) celda dentro de la planta si en las cuatro
    direcciones topa con un muro del piso; 3) se unen las celdas que no separa un apoyo (muro de carga o viga);
    4) cada zona se parte en rectángulos (por filas o por columnas, lo que deje menos borde sin apoyo).
    Devuelve [{"rect": (x0, y0, x1, y1), "libres": [("X"|"Y", c, a, b)]}] con los bordes de cada paño sin apoyo:
    ahí hace falta una viga (anillo cerrado: NSR-10 E.4.4 / E.070 14). ponytail: solo muros a escuadra."""
    apo, todos = _apoyos(p, n)
    if not apo:
        return []
    xs = _agrupa(tol=TOL_LOSA, v=[o[1] for o in apo if o[0] == "Y"] + [v for o in apo if o[0] == "X" for v in o[2:]])
    ys = _agrupa(tol=TOL_LOSA, v=[o[1] for o in apo if o[0] == "X"] + [v for o in apo if o[0] == "Y" for v in o[2:]])

    def cubierto(d, c, a, b, lista):
        ivs = sorted((o[2], o[3]) for o in lista if o[0] == d and abs(o[1] - c) <= TOL_LOSA)
        if not ivs:                       # 6-dic: sin muro ni viga en la línea no hay apoyo, aunque el tramo mida ≤ TOL_LOSA
            return False
        for i0, i1 in ivs:
            if i0 > a + TOL_LOSA:
                return False
            a = max(a, i1)
        return a >= b - TOL_LOSA

    def topa(x, y, d, k):
        return any(o[0] == d and o[2] - TOL_LOSA <= (x if d == "X" else y) <= o[3] + TOL_LOSA and (o[1] - (y if d == "X" else x)) * k > 0
                   for o in todos)

    def en_pol(x, y, pol):                                      # rayo hacia +x (polígono cualquiera)
        r = False
        for (x0, y0), (x1, y1) in zip(pol, pol[1:] + pol[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                r = not r
        return r

    dg = (p.get("diafragmas") or {}).get(str(n)) or []
    pols = [([(_n(a), _n(b)) for a, b in d["contorno"]], [[(_n(a), _n(b)) for a, b in h] for h in d.get("vacios") or []]) for d in dg]
    # dentro de la losa: el contorno del proyecto si lo trae; si no, la celda topa con un muro en las cuatro direcciones
    adentro = ((lambda x, y: any(en_pol(x, y, c) and not any(en_pol(x, y, h) for h in hs) for c, hs in pols)) if pols else
               (lambda x, y: all(topa(x, y, d, k) for d in "XY" for k in (-1, 1))))
    dentro = {(i, j) for i in range(len(xs) - 1) for j in range(len(ys) - 1) if adentro((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)}
    sep_x = lambda i, j: cubierto("Y", xs[i + 1], ys[j], ys[j + 1], apo)     # borde entre (i, j) y (i + 1, j)
    sep_y = lambda i, j: cubierto("X", ys[j + 1], xs[i], xs[i + 1], apo)     # borde entre (i, j) y (i, j + 1)
    zona, sig = {}, 0
    for c0 in sorted(dentro):
        if c0 in zona:
            continue
        zona[c0], pila = sig, [c0]
        while pila:
            i, j = pila.pop()
            for c, libre in (((i + 1, j), not sep_x(i, j)), ((i - 1, j), i > 0 and not sep_x(i - 1, j)),
                             ((i, j + 1), not sep_y(i, j)), ((i, j - 1), j > 0 and not sep_y(i, j - 1))):
                if libre and c in dentro and c not in zona:
                    zona[c] = sig
                    pila.append(c)
        sig += 1

    def partir(celdas, filas):
        """Rectángulos sin un apoyo por dentro: un muro de carga suelto dentro de la zona también parte el paño."""
        libres, rects = set(celdas), []
        der = lambda i, j: (i + 1, j) in libres and not sep_x(i, j)
        arr = lambda i, j: (i, j + 1) in libres and not sep_y(i, j)
        for c0 in sorted(celdas, key=lambda c: (c[1], c[0]) if filas else c):
            if c0 not in libres:
                continue
            i0, j0 = c0
            if filas:
                i1 = i0
                while der(i1, j0):
                    i1 += 1
                j1 = j0
                while all(arr(i, j1) for i in range(i0, i1 + 1)) and all(not sep_x(i, j1 + 1) for i in range(i0, i1)):
                    j1 += 1
            else:
                j1 = j0
                while arr(i0, j1):
                    j1 += 1
                i1 = i0
                while all(der(i1, j) for j in range(j0, j1 + 1)) and all(not sep_y(i1 + 1, j) for j in range(j0, j1)):
                    i1 += 1
            libres -= {(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)}
            rects.append((xs[i0], ys[j0], xs[i1 + 1], ys[j1 + 1]))
        return rects

    def bordes(r):
        x0, y0, x1, y1 = r
        out = []
        for d, c, a, b in (("X", y0, x0, x1), ("X", y1, x0, x1), ("Y", x0, y0, y1), ("Y", x1, y0, y1)):
            cortes = sorted({a, b} | {v for v in (xs if d == "X" else ys) if a < v < b})
            for u, w in zip(cortes, cortes[1:]):
                if not cubierto(d, c, u, w, apo):
                    if out and out[-1][:2] == (d, c) and abs(out[-1][3] - u) < 1e-9:
                        out[-1] = (d, c, out[-1][2], w)
                    else:
                        out.append((d, c, u, w))
        return out

    out = []
    for z in range(sig):
        cel = [c for c, k in zona.items() if k == z]
        mejor = min((partir(cel, f) for f in (True, False)),
                    key=lambda rs: (sum(b - a for r in rs for _, _, a, b in bordes(r)), len(rs)))
        out += [{"rect": r, "libres": bordes(r)} for r in mejor]
    return sorted(out, key=lambda q: (q["rect"][1], q["rect"][0]))


def _niveles_losa(p):
    N = p["pisos"]
    return [n for n in range(1, N + 1) if n < N or p.get("tipo_cubierta") == "losa_concreto"]


def _tipo_efectivo(p):
    """Tipo de losa que usan TODOS los documentos (planta, detalles, 3D, memoria): modelo3d._tipo_losa."""
    import modelo3d as M3
    return M3._tipo_losa(p)


def _sep_viguetas(p):
    if _tipo_efectivo(p)[0] == "placafacil":
        return PLACAFACIL["sep_mm"] / 1000, "del fabricante"
    la = (p["losa_aligerada"] if isinstance(p.get("losa_aligerada"), dict) else {})
    return (float(la["separacion_mm"]) / 1000, "del proyecto") if la.get("separacion_mm") else (SEP_VIGUETA, "supuesta")


def _capa_losa(p, info):
    """Planta de losa: vigas de amarre sobre los muros de carga (anillos), vigas del proyecto, vigas que faltan en
    bordes de paño sin muro y viguetas de cada paño a lo largo de su luz corta."""
    sep, _ = _sep_viguetas(p)
    tipo = _tipo_efectivo(p)[0]
    nombre = {"placafacil": "PERFILES", "maciza": None}.get(tipo, "VIGUETAS")

    def capa(n, X, Y, s):
        t = float(p["niveles"][str(n)]["t"])
        o = []
        rect = lambda d, c, a, b, w: ((X(a), Y(c - w / 2), (b - a) * s, w * s) if d == "X" else (X(c - w / 2), Y(a), w * s, (b - a) * s))
        o += [R(*rect(*g, t), 0.35, "#d9d9d9") for g in _apoyos(p, n)[0]]
        pan = panos_losa(p, n)
        info[n] = pan
        vistos = set()
        for k, q in enumerate(pan, 1):
            x0, y0, x1, y1 = q["rect"]
            lx, ly = x1 - x0, y1 - y0
            corre_y = lx <= ly                                # viguetas a lo largo de la luz corta
            luz, largo = (lx, ly) if corre_y else (ly, lx)
            nv = max(1, round(largo / sep)) if nombre else 0
            for i in range(nv):
                u = (i + 0.5) * largo / nv
                o.append(L(X(x0 + u), Y(y0) + 0.6, X(x0 + u), Y(y1) - 0.6, 0.25 if tipo == "placafacil" else 0.13) if not corre_y
                         else L(X(x0) + 0.6, Y(y0 + u), X(x1) - 0.6, Y(y0 + u), 0.25 if tipo == "placafacil" else 0.13))
            for g in q["libres"]:
                if g not in vistos:
                    vistos.add(g)
                    o.append(R(*rect(*g, t), 0.45, "#fff", ' stroke-dasharray="1.6 0.8"'))
            cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
            txt = [f"P-{k}", f"ℓ = {_m(luz)} m", f"{nv} {nombre}" if nombre else "MACIZA"]
            ancho = max(len(z) for z in txt) * 1.15 + 2
            if ancho > lx * s - 2 or 9.6 > ly * s - 2:              # paño chico: solo su nombre
                txt, ancho = txt[:1], len(txt[0]) * 1.15 + 1.5
            alto = 2.6 * len(txt) + 0.8
            o += [R(cx - ancho / 2, cy - alto / 2, ancho, alto, 0.2, "#fff"), Tn(cx, cy - alto / 2 + 2.4, txt, 2.0, "middle")]
        return o
    return capa


def _bloque_losa(p, e, info):
    """Notas de la planta de losas: separación de viguetas, mínimos aprobados y espesor mínimo por luz (Perú)."""
    sep, ori = _sep_viguetas(p)
    pais = p["pais"]
    tipo, sup = _tipo_efectivo(p)
    tl = {"placafacil": "PLACAFÁCIL (PERFILES DE ACERO, SIN VIGUETAS DE CONCRETO)", "maciza": "MACIZA", "aligerada": "ALIGERADA"}[tipo]
    notas = [f"TIPO DE LOSA: {tl}" + (" — SUPUESTO: EL MÁS USADO; EL PROYECTO NO LO DECLARA." if sup else " — DEL PROYECTO.")
             + " ES EL MISMO EN LOS DETALLES, EL 3D Y LA MEMORIA.",
             (f"PERFILES A {_m(sep)} m ENTRE EJES ({ori.upper()}), A LO LARGO DE LA LUZ CORTA DE CADA PAÑO (ℓ)." if tipo == "placafacil" else
              "LOSA MACIZA: SIN VIGUETAS." if tipo == "maciza" else
              f"VIGUETAS A {_m(sep)} m ENTRE EJES ({ori.upper()}), DIBUJADAS A LO LARGO DE LA LUZ CORTA DE CADA PAÑO (ℓ)."),
             "VIGA DE AMARRE SOBRE CADA MURO DE CARGA (GRIS): FORMAN ANILLOS CERRADOS ALREDEDOR DE CADA PAÑO "
             + ("(NSR-10 E.4.4)." if pais == "CO" else "(E.070 14)."),
             "RECTÁNGULO DISCONTINUO = BORDE DE PAÑO SIN MURO DE CARGA: AHÍ HACE FALTA UNA VIGA PARA CERRAR EL ANILLO; "
             "SU SECCIÓN Y ACERO LOS DEFINE EL INGENIERO."]
    if pais == "CO" and tipo == "aligerada":
        la = (p["losa_aligerada"] if isinstance(p.get("losa_aligerada"), dict) else {})
        notas.append("LOSA ALIGERADA: PLACA ≥ 50 mm, VIGUETA ≥ 80 mm Y SEPARACIÓN ≤ 600 mm ENTRE EJES (NSR-10 E.5.1.5)"
                     + (f"; DEL PROYECTO: PLACA {la['placa_mm']} mm, VIGUETA {la['vigueta_mm']} mm." if la.get("placa_mm") else
                        "; EL PROYECTO NO TRAE SUS MEDIDAS."))
    elif pais == "CO" and tipo == "placafacil":
        notas.append("PLACAFÁCIL: LUZ ≤ 3,80 m SIN VIGA INTERMEDIA; ESPESOR, CARGA ADMISIBLE Y APUNTALAMIENTO: HOJA DE OPCIONES DE LOSA "
                     "Y MANUAL DEL FABRICANTE (DATOS COMERCIALES, NO NORMA).")
    elif pais == "PE":
        import metodos as MET
        h = (p.get("losa") or {}).get("h_mm")
        for n, pan in info.items():
            for k, q in enumerate(pan, 1):
                x0, y0, x1, y1 = q["rect"]
                hm = float(MET.e060_espesor_minimo(round(min(x1 - x0, y1 - y0) * 1000), "nervada", "simple")["valor"])
                if h and float(h) < hm - 0.5:
                    notas.append(f"NIVEL {n} P-{k}: ESPESOR DEL PROYECTO {h} mm < {hm:.0f} mm (E.060 TABLA 9.1, ALIGERADO, "
                                 "APOYO SIMPLE SUPUESTO).")
        notas.append("ESPESOR MÍNIMO SIN CALCULAR DEFLEXIONES: E.060 TABLA 9.1 CON ℓ = LUZ CORTA A EJES Y APOYO SIMPLE (LADO "
                     "SEGURO)" + (f"; ESPESOR DEL PROYECTO {h} mm." if h else "; EL PROYECTO NO TRAE EL ESPESOR."))
    return notas



# ---------------------------------------------------------------- cubierta liviana (desde app/modelo3d.py)
def _en_planta(forma):
    """Rectángulo en planta (x0, y0, x1, y1) de un prisma de la cubierta: l va a lo largo de `eje`, s a lo ancho."""
    ss = [q[0] for q in forma["poligono"]]
    l0, l1, s0, s1 = forma["desde"], forma["hasta"], min(ss), max(ss)
    return (l0, s0, l1, s1) if forma["eje"] == "x" else (s0, l0, s1, l1)


def cubierta_planta(p, cumbrera="auto"):
    """Elementos de la cubierta a dos aguas en planta, los mismos del 3D. None si la cubierta es una losa."""
    import modelo3d as M3
    mod = M3.modelo3d(p, cubierta={"cumbrera": cumbrera})
    meta = mod["meta"]["cubierta"]
    if meta.get("tipo") != "dos_aguas" or "cumbrera" not in meta:
        return None
    g = {}
    for e in mod["elementos"]:
        if e["grupo"] in ("correa", "cuchilla", "viga_cierre", "teja"):
            g.setdefault(e["grupo"], []).append(_en_planta(e["forma"]))
    return {"meta": meta, "rects": g, "elementos": mod["elementos"], "ladrillo": mod["meta"].get("ladrillo"),
            "avisos": [a for a in mod["meta"]["avisos"] if "cumbrera" in a or "correa" in a.lower()]}


def _caja_cubierta(p, cub):
    x0, y0, x1, y1 = _caja(p)
    for r in cub["rects"].get("teja", []):
        x0, y0, x1, y1 = min(x0, r[0]), min(y0, r[1]), max(x1, r[2]), max(y1, r[3])
    return x0, y0, x1, y1


def _cumbrera_y_aguas(cub, tj, X, Y):
    """Cumbrera y flechas de bajada por rectángulo de teja (una mancha en L no cruza su muesca). Dos aguas: cumbrera en
    la mitad de la envolvente y una flecha por rectángulo hacia su alero. Un agua: sin cumbrera; flecha hacia el lado
    bajo (el de menor coordenada transversal, como lo arma modelo3d)."""
    m = cub["meta"]
    ex, aguas = m["cumbrera"] == "x", m.get("aguas", 2)
    pend = f"{m['pendiente'] * 100:.0f} %"
    S = (lambda r: (r[1], r[3])) if ex else (lambda r: (r[0], r[2]))      # coordenada transversal a la cumbrera
    A = (lambda r: (r[0], r[2])) if ex else (lambda r: (r[1], r[3]))      # coordenada a lo largo de la cumbrera
    s0, s1 = min(S(r)[0] for r in tj), max(S(r)[1] for r in tj)
    mid = (s0 + s1) / 2
    P = (lambda a, sv: (X(a), Y(sv))) if ex else (lambda a, sv: (X(sv), Y(a)))
    o = []
    if aguas == 2:
        tramos = [A(r) for r in tj if min(abs(S(r)[0] - mid), abs(S(r)[1] - mid)) < 0.01]
        for a0, a1 in tramos:
            o.append(L(*P(a0, mid), *P(a1, mid), 0.6, EJE))
        if tramos:
            a0, a1 = max(tramos, key=lambda t: t[1] - t[0])
            x, y = P(a0 + (a1 - a0) * 0.7, mid)          # fuera del centro: ahí se cruzan ejes y columnas; con halo blanco
            t = T(x, y - 1.6, "CUMBRERA", 2.2, "middle", negrita=True) if ex else T(x - 1.6, y, "CUMBRERA", 2.2, "middle", rot=-90, negrita=True)
            o.append(t.replace("<text ", '<text stroke="#fff" stroke-width="1.4" paint-order="stroke" '))
    for r in tj:
        (a0, a1), (b0, b1) = A(r), S(r)
        if a1 - a0 < 1.0 or b1 - b0 < 0.6:                       # rectángulo chico: sin flecha
            continue
        alto, bajo = (b1, b0) if aguas == 1 else ((b0, b1) if abs(b0 - mid) < abs(b1 - mid) else (b1, b0))
        a = a0 + (a1 - a0) * 0.3
        (xa, ya), (xb, yb) = P(a, alto + (bajo - alto) * 0.2), P(a, alto + (bajo - alto) * 0.7)
        d = math.hypot(xb - xa, yb - ya) or 1
        ux, uy = (xb - xa) / d, (yb - ya) / d
        o += [L(xa, ya, xb, yb, 0.3), f'<path d="M{xb - 2 * ux - uy:.2f},{yb - 2 * uy + ux:.2f} L{xb:.2f},{yb:.2f} '
              f'L{xb - 2 * ux + uy:.2f},{yb - 2 * uy - ux:.2f}" fill="none" stroke="#000" stroke-width="0.3"/>',
              T((xa + xb) / 2 + 1.5 * abs(uy), (ya + yb) / 2 - 1.2 * abs(ux), pend, 2.2)]
    return o


def _capa_cubierta(cub):
    def capa(n, X, Y, s):
        o, rc = [], cub["rects"]
        box = lambda r, sw, fill="none", extra="": R(X(r[0]), Y(r[1]), (r[2] - r[0]) * s, (r[3] - r[1]) * s, sw, fill, extra)
        o += [box(r, 0.5) for r in rc.get("teja", [])]
        o += [box(r, 0.35, "#d9d9d9") for r in rc.get("viga_cierre", [])]
        o += [box(r, 0.35, "url(#ach)") for r in rc.get("cuchilla", [])]
        o += [box(r, 0.18, "#fff") for r in rc.get("correa", [])]
        tj = rc.get("teja", [])
        if tj:
            o += _cumbrera_y_aguas(cub, tj, X, Y)
        return o
    return capa


def _conexion_correa(cub, x, y, p=None, cumbrera="auto"):
    """Detalle típico sugerido, a 1:5: correa sobre la viga de cierre con platina embebida y anclajes. Perfil de la correa
    y sección de la viga del mismo modelo del 3D; platina, anclajes y soldadura sin cifra (ninguna norma del corpus los fija)."""
    vc = [e for e in cub["elementos"] if e["grupo"] == "viga_cierre"]
    if not vc:
        return []
    f = vc[0]["forma"]
    pol, b = f["poligono"], abs(f["hasta"] - f["desde"])
    us = [q[0] for q in pol]
    area = abs(sum(pol[i][0] * pol[i - 1][1] - pol[i - 1][0] * pol[i][1] for i in range(len(pol)))) / 2
    th = math.atan(cub["meta"]["pendiente"])
    h = area / ((max(us) - min(us)) / math.cos(th)) if max(us) > min(us) else 0.2          # alto normal a la pendiente
    cr = cub["meta"]["correa"]
    sc = 0.2                                                                                 # 1:5 (mm de papel por mm)
    B, H, hc, bc, ec = b * 1000 * sc, h * 1000 * sc, cr["h_mm"] * sc, cr["b_mm"] * sc, max(cr["e_mm"] * sc, 0.5)
    x0, yv = x + 18, y + 26 + hc + 3                                                         # cara superior de la viga
    xm = x0 + B / 2
    o = _titulo_detalle(x, y, 6, "CONEXIÓN CORREA – VIGA DE CIERRE (TÍPICA SUGERIDA)", "ESCALA 1:5 · CORTE TRANSVERSAL A LA CORREA · MEDIDAS EN mm")
    o += [R(x0, yv, B, H, 0.5, "url(#concreto)"),
          _rotura(x0 - 2, yv + H, x0 + B + 2, yv + H)]
    pl = 1.2                                                                                  # platina: espesor dibujado (ilustrativo)
    o.append(R(x0 + 1.5, yv - pl / 2, B - 3, pl, 0.3, "#555"))
    for k in (-1, 1):                                                                         # anclajes con pata a 90° (ilustrativos)
        xa = xm + k * (B / 2 - 4)
        o.append(f'<polyline points="{xa:.2f},{yv + pl / 2:.2f} {xa:.2f},{yv + H * 0.7:.2f} {xa - k * 3:.2f},{yv + H * 0.7:.2f}" '
                 'fill="none" stroke="#000" stroke-width="0.5"/>')
    yc = yv - pl / 2 - hc
    o += [R(xm - bc / 2, yc, bc, hc, 0.35, "#ddd"), R(xm - bc / 2 + ec, yc + ec, bc - 2 * ec, hc - 2 * ec, 0.25, "#fff")]
    for k in (-1, 1):                                                                         # filete de soldadura a cada lado
        xs = xm + k * bc / 2
        o.append(f'<path d="M{xs:.2f},{yv - pl / 2:.2f} L{xs + k * 1.4:.2f},{yv - pl / 2:.2f} L{xs:.2f},{yv - pl / 2 - 1.4:.2f} Z" fill="#000"/>')
    yt = yc - 1.2                                                                             # teja y su fijación
    o += [L(x0 - 8, yt, x0 + B + 8, yt, 0.5), L(xm, yt - 3, xm, yc + 3, 0.25)]
    o += [cota_h(xm - bc / 2, xm + bc / 2, yt - 6, f"{cr['b_mm']:.0f}"), cota_v(xm + bc / 2 + 7, yc, yc + hc, f"{cr['h_mm']:.0f}"),
          cota_h(x0, x0 + B, yv + H + 6, f"{b * 1000:.0f}")]
    pares = [((x0 + B - 3, yt), "TEJA; FIJACIÓN (GANCHO O TORNILLO) Y TRASLAPOS SEGÚN EL FABRICANTE"),
             ((xm + bc / 2, yc + hc / 2), f"CORREA {cr['nombre'].upper()} {cr['h_mm']:.0f} × {cr['b_mm']:.0f} × {_g(cr['e_mm'])} mm (MEMORIA DE CÁLCULO)"),
             ((xm + bc / 2 + 1.4, yv - pl), "SOLDADURA CORREA–PLATINA: TIPO Y TAMAÑO LOS DEFINE EL INGENIERO"),
             ((x0 + B - 1.5, yv), "PLATINA EMBEBIDA EN LA VIGA AL VACIAR: MEDIDAS ILUSTRATIVAS, LAS DEFINE EL INGENIERO"),
             ((xm + B / 2 - 4, yv + H * 0.7), "ANCLAJES SOLDADOS A LA PLATINA CON PATA A 90°: ILUSTRATIVOS"),
             ((x0 + 2, yv + H - 3), "VIGA DE CIERRE (CONCRETO); SECCIÓN Y ARMADO DEL MODELO 3D (DESPIECE VI)")]
    tr, yy = _rotulos(pares, x, yv + H + 16, ancho=44)                # lista debajo: a la derecha está la planta
    return o + tr + (_fuerzas_correa(p, cumbrera, x, yy + 3) if p else [])


def _fuerzas_correa(p, cumbrera, x, y):
    """Fuerzas por apoyo de la correa elegida, de la memoria de cálculo (mismo cálculo y misma cumbrera): las que debe
    resistir la conexión. La conexión no se diseña (ninguna norma del corpus la fija)."""
    import memoria as MEM
    cor, _ = MEM._correa(p, {"cumbrera": cumbrera})
    el = (cor or {}).get("elegido")
    if not el:
        return []
    filas = [f"NORMAL A LA CUBIERTA, MAYORADA: Vu = {_g(round(el['Vu_kN'], 2))} kN ({el['combinacion']}).",
             f"PARALELA A LA CUBIERTA, MAYORADA: Vuy = {_g(round(el['Vuy_kN'], 2))} kN."]
    filas.append(f"LEVANTAMIENTO POR VIENTO (SUCCIÓN): {_g(round(el['levantamiento_apoyo_kN'], 2))} kN HACIA ARRIBA."
                 if el.get("levantamiento_apoyo_kN") is not None else "VIENTO NO CALCULADO: EL LEVANTAMIENTO LO DEFINE EL INGENIERO.")
    filas.append("LA CONEXIÓN (SOLDADURA, PLATINA Y ANCLAJES) DEBE RESISTIR ESTAS FUERZAS; NO ESTÁ DISEÑADA AQUÍ: LA DISEÑA EL INGENIERO.")
    o, yy = [T(x, y, "FUERZAS POR APOYO DE CADA CORREA (MEMORIA DE CÁLCULO)", TMIN, negrita=True)], y + TMIN * 1.6
    for f in filas:                                       # sin pasar a mayúsculas: Vu, Vuy y la combinación (1.2D+1.6Lr…)
        for ln in textwrap.wrap(f, 52):
            o.append(T(x, yy, ln, TMIN, up=False))
            yy += TMIN * 1.3
        yy += 0.8
    return o


def _notas_cubierta(cub):
    m = cub["meta"]
    cr = m["correa"]
    n = len(cub["rects"].get("correa", []))
    dos = m.get("aguas", 2) == 2
    cab = (f"CUBIERTA LIVIANA A DOS AGUAS, CUMBRERA PARALELA AL EJE {m['cumbrera'].upper()}" if dos else
           f"CUBIERTA LIVIANA A UN AGUA (FLECHA HACIA EL LADO BAJO), BORDE ALTO PARALELO AL EJE {m['cumbrera'].upper()}")
    notas = [cab +
             f"{' (ELEGIDA)' if m.get('cumbrera_pedida') in ('x', 'y') else ' (LADO LARGO)'}; PENDIENTE {m['pendiente'] * 100:.0f} % (SUPUESTA).",
             f"{n} CORREAS {cr['nombre'].upper()} {cr['h_mm']:.0f} × {cr['b_mm']:.0f} × {_g(cr['e_mm'])} mm A {_m(m['separacion_m'])} m "
             + ("MEDIDOS EN LA PENDIENTE: PERFIL ELEGIDO EN LA MEMORIA DE CÁLCULO (CAPÍTULO DE CORREAS); SEPARACIÓN SUPUESTA."
                if cr.get("de_memoria") else
                "MEDIDOS EN LA PENDIENTE: PERFIL Y SEPARACIÓN SUPUESTOS; NINGÚN PERFIL DEL CATÁLOGO CUMPLE EN LA MEMORIA: LO DEFINE EL INGENIERO."),
             "CUCHILLAS (ACHURADO) DE LADRILLO SOBRE LOS MUROS DE CARGA PERPENDICULARES A LA CUMBRERA, CON VIGA DE CIERRE "
             "INCLINADA (GRIS) QUE RECIBE LAS CORREAS.",
             "TEJA TERMOACÚSTICA CON ALEROS SUPUESTOS; FIJACIONES Y TRASLAPOS SEGÚN EL FABRICANTE."]
    return notas + [a.upper() for a in cub["avisos"]]


# ---------------------------------------------------------------- hoja, marco, rótulo
DEFS = ('<defs><pattern id="ach" patternUnits="userSpaceOnUse" width="1.1" height="1.1" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="1.1" stroke="#000" stroke-width="0.12"/></pattern>'
        '<pattern id="suelo" patternUnits="userSpaceOnUse" width="2" height="2" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="2" stroke="#000" stroke-width="0.15"/></pattern>'
        # suelo natural (símbolo de tierra: grupos de tres trazos que alternan de sentido)
        '<pattern id="tierra" patternUnits="userSpaceOnUse" width="6" height="6">'
        '<path d="M0.6,2.4 L2.4,0.6 M1.3,2.7 L2.7,1.3 M2,3 L3,2 M3.6,5.4 L5.4,3.6 M3.3,4.7 L4.7,3.3 M3,4 L4,3" '
        'stroke="#000" stroke-width="0.14"/></pattern>'
        # relleno compactado (grava y finos)
        '<pattern id="relleno" patternUnits="userSpaceOnUse" width="5" height="5">'
        '<circle cx="1.1" cy="1.2" r="0.55" fill="none" stroke="#000" stroke-width="0.12"/>'
        '<circle cx="3.6" cy="3.4" r="0.4" fill="none" stroke="#000" stroke-width="0.12"/>'
        '<circle cx="3.9" cy="0.8" r="0.15" fill="#000"/><circle cx="1.4" cy="3.9" r="0.15" fill="#000"/>'
        '<circle cx="2.5" cy="2.3" r="0.12" fill="#000"/></pattern>'
        # tierra vegetal y suelo suelto
        '<pattern id="vegetal" patternUnits="userSpaceOnUse" width="4" height="3">'
        '<path d="M0.5,2.2 L1,1.2 L1.5,2.2 M2.6,0.9 L3,0.2 L3.4,0.9" fill="none" stroke="#000" stroke-width="0.12"/>'
        '<circle cx="2.6" cy="2.3" r="0.13" fill="#000"/><circle cx="0.4" cy="0.5" r="0.13" fill="#000"/></pattern>'
        # concreto (puntos y agregado angular)
        '<pattern id="concreto" patternUnits="userSpaceOnUse" width="4" height="4">'
        '<path d="M0.6,0.9 L1.3,0.5 L1.2,1.3 Z M2.7,2.6 L3.4,2.9 L2.8,3.4 Z" fill="none" stroke="#000" stroke-width="0.1"/>'
        '<circle cx="3.2" cy="0.8" r="0.12" fill="#000"/><circle cx="1" cy="3" r="0.12" fill="#000"/>'
        '<circle cx="2.1" cy="1.8" r="0.1" fill="#000"/></pattern>'
        # ladrillo trabado (alzados de muros): hiladas de 2,3 mm y juntas verticales alternas, en gris
        '<pattern id="ladrillo" patternUnits="userSpaceOnUse" width="6.6" height="4.6">'
        '<path d="M0,0 H6.6 M0,2.3 H6.6 M0,0 V2.3 M3.3,2.3 V4.6" fill="none" stroke="#999" stroke-width="0.08"/></pattern>'
        # concreto ciclópeo (piedras)
        '<pattern id="ciclopeo" patternUnits="userSpaceOnUse" width="9" height="7">'
        '<path d="M0.8,2 Q1.6,0.4 3.3,0.9 Q4.4,2.2 3.4,3.6 Q1.6,4.2 0.8,2 Z M5,1.2 Q6.6,0.2 8.2,1.4 Q8.6,3 7,3.6 Q5.2,3.2 5,1.2 Z '
        'M2,5 Q3.4,4.2 4.8,5 Q5,6.6 3.4,6.8 Q2,6.6 2,5 Z M6.2,4.6 Q7.6,4.2 8.4,5.4 Q8,6.6 6.6,6.4 Q5.8,5.6 6.2,4.6 Z" '
        'fill="none" stroke="#000" stroke-width="0.12"/></pattern></defs>')


def _irregular(pts, paso=3.0, amp=1.3, semilla=7):
    """Polilínea a mano alzada por los puntos dados (papel, mm): borde de un corte de terreno que continúa.
    Desvío pseudoaleatorio con semilla fija (el dibujo sale igual cada vez); los vértices dados no se mueven."""
    rnd, out = random.Random(semilla), []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d = math.hypot(x2 - x1, y2 - y1)
        n, (nx, ny) = max(2, int(d / paso)), (-(y2 - y1) / d, (x2 - x1) / d)
        out += [(x1 + (x2 - x1) * k / n + nx * j, y1 + (y2 - y1) * k / n + ny * j)
                for k in range(n) for j in [amp * (0.55 * math.sin(0.8 * k + semilla) + rnd.uniform(-0.45, 0.45)) if k else 0.0]]
    return out + [pts[-1]]


def _puntos(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _rotura(x1, y1, x2, y2, a=1.6, sobre=1.5, w=0.18):
    """Línea de rotura (corte de un elemento que continúa): recta con un quiebre en zeta en el medio."""
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    nx, ny, mx, my = -uy, ux, (x1 + x2) / 2, (y1 + y2) / 2
    pts = [(x1 - ux * sobre, y1 - uy * sobre), (mx - ux * 0.9, my - uy * 0.9), (mx - ux * 0.3 + nx * a, my - uy * 0.3 + ny * a),
           (mx + ux * 0.3 - nx * a, my + uy * 0.3 - ny * a), (mx + ux * 0.9, my + uy * 0.9), (x2 + ux * sobre, y2 + uy * sobre)]
    return f'<polyline points="{_puntos(pts)}" fill="none" stroke="#000" stroke-width="{w}"/>'


def _celda(x, y, w, h, rotulo, valor="", t=2.2, negrita=False):
    o = [R(x, y, w, h, 0.25), T(x + 1, y + 2.3, rotulo, 1.5, color="#444")]
    if valor:
        o.append(T(x + 1, y + h - 1.6, valor, t, negrita=negrita))
    return "".join(o)


def _rotulo(ctx, hoja, contenido, escala):
    x, y = 250, 236
    corto = lambda s, k: s if len(s) <= k else s[:k - 1] + "…"
    return "".join([
        R(x, y, 160, 51, 0.7),
        R(x, y, 160, 7, 0.5, fill="#fff"),
        T(x + 80, y + 5, "BORRADOR – NO ES UN PLANO PARA CONSTRUIR", 3, "middle", negrita=True, color="#b3261e"),
        _celda(x, y + 7, 80, 8, "Proyecto", f"VIVIENDA DE {ctx['N']} PISO(S) · MAMPOSTERÍA CONFINADA", 1.8),
        _celda(x + 80, y + 7, 80, 8, "Ubicación", corto(ctx["ubicacion"], 44), 2),
        _celda(x, y + 15, 80, 8, "País y norma", NORMA.get(ctx["pais"], ctx["pais"]), 2),
        _celda(x + 80, y + 15, 80, 8, "Contenido", corto(contenido, 90), 2),
        _celda(x, y + 23, 40, 8, "Escala", escala),
        _celda(x + 40, y + 23, 40, 8, "Fecha de confirmación", ctx["fecha"]),
        _celda(x + 80, y + 23, 30, 8, "Hoja", f"{hoja} DE {ctx['ultima']}", 2.4, True),
        _celda(x + 110, y + 23, 50, 8, "Huella de datos / motor", f"{ctx['huella'][:12]} / {ctx['motor'][:12]}", 2),
        _celda(x, y + 31, 40, 20, "Elaboró"), _celda(x + 40, y + 31, 40, 20, "Revisó"),
        _celda(x + 80, y + 31, 80, 20, "Firma del profesional responsable"),
    ])


def _hoja(ctx, hoja, contenido, escala, cuerpo, banda):
    return (f'<section class="hoja" id="{hoja}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" '
            f'width="420mm" height="297mm" font-family="Arial Narrow, Arial, sans-serif">{DEFS}'
            '<rect width="420" height="297" fill="#fff"/>'
            + R(5, 5, 410, 287, 0.25) + R(10, 10, 400, 277, 0.7) + L(10, 236, 250, 236, 0.5)
            + "".join(cuerpo) + "".join(banda) + "".join(_regla(14, 283)) + _rotulo(ctx, hoja, contenido, escala) + "</svg></section>")


def _regla(x, y):
    """Regla de control de 100 mm: si impresa no mide 100 mm, la impresora cambió el tamaño y las escalas no valen."""
    o = [L(x, y, x + 100, y, 0.35)] + [L(x + k, y, x + k, y - (1.6 if k % 50 == 0 else 0.9), 0.2) for k in range(0, 101, 10)]
    return o + [T(x, y - 2.2, "REGLA DE CONTROL: DEBE MEDIR 100 mm IMPRESA; SI NO, LAS ESCALAS NO VALEN", TMIN, up=False),
                T(x + 102, y + 0.7, "100 mm", TMIN, up=False)]


def _norte_y_escala(x, y, s):
    paso = next(k for k in (0.25, 0.5, 1, 2, 5) if 4 * k * s >= 24)
    o = [f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="none" stroke="#000" stroke-width="0.25"/>',
         f'<path d="M{x:.2f},{y - 5:.2f} L{x + 2:.2f},{y + 3:.2f} L{x:.2f},{y + 1.5:.2f} Z" fill="#000"/>',
         f'<path d="M{x:.2f},{y - 5:.2f} L{x - 2:.2f},{y + 3:.2f} L{x:.2f},{y + 1.5:.2f} Z" fill="#fff" stroke="#000" stroke-width="0.2"/>',
         T(x, y - 6.2, "N", 2.6, "middle", negrita=True), T(x, y + 8.5, "POR CONFIRMAR", 1.5, "middle")]
    x0 = x + 12
    for k in range(4):
        o.append(R(x0 + k * paso * s, y, paso * s, 1.4, 0.2, "#000" if k % 2 == 0 else "#fff"))
        o.append(T(x0 + k * paso * s, y + 4, _g(float(k * paso)), 1.6, "middle"))
    o += [T(x0 + 4 * paso * s, y + 4, f"{_g(float(4 * paso))} m", 1.6, "middle"), T(x0, y - 1.5, "ESCALA GRÁFICA", 1.6)]
    return o


def _leyenda_planta(x, y, cimentacion):
    o = []
    if cimentacion:
        o += [L(x, y, x + 8, y, 0.25, OCULTA), L(x, y + 2, x + 8, y + 2, 0.25, OCULTA),
              T(x + 10, y + 1.6, "VIGA DE CIMENTACIÓN (ANCHO b, OCULTA BAJO EL TERRENO)", 1.8)]
    else:
        o += [R(x, y - 1, 8, 2.4, 0.4, "url(#ach)"), T(x + 10, y + 0.8, "MURO ESTRUCTURAL (MAMPOSTERÍA, ACHURADO)", 1.8),
              R(x, y + 3.5, 8, 2.4, 0.3, "#fff"), T(x + 10, y + 5.3, "MURO DIVISORIO (NO ESTRUCTURAL)", 1.8),
              f'<path d="M{x},{y + 13} L{x},{y + 9} A4,4 0 0 1 {x + 4},{y + 13}" fill="none" stroke="#000" stroke-width="0.2"/>',
              T(x + 10, y + 12, "PUERTA (HOJA Y ARCO DE ABATIMIENTO)", 1.8),
              *[L(x, y + 15 + k, x + 8, y + 15 + k, 0.18) for k in (0, 0.9, 1.8)], T(x + 10, y + 16.6, "VENTANA", 1.8)]
    yy = y + (6 if cimentacion else 20)
    o += [f'<rect x="{x + 2.5}" y="{yy - 1.2}" width="2.4" height="2.4" fill="#000"/>',
          T(x + 10, yy + 0.8, "COLUMNA QUE ARRANCA (C-n: VER CUADRO DE COLUMNAS)" if cimentacion else
            "COLUMNA DE CONFINAMIENTO (C-n: VER CUADRO DE COLUMNAS)", 1.8)]
    return o


def _notas(x, y, lineas, titulo="NOTAS", n=118):
    o, yy = [T(x, y, titulo, 2.2, negrita=True)], y + 3.4
    for i, s in enumerate(lineas):
        for j, r in enumerate(_envuelve(f"{i + 1}. {s}", n)):
            o.append(T(x + (2.5 if j else 0), yy, r, TMIN))
            yy += 2.7
    return o


# ---------------------------------------------------------------- especificación
def _especificacion(p):
    pais, N, n1 = p["pais"], p["pisos"], p["niveles"]["1"]
    try:
        if pais == "CO":
            return ESP.especificacion_co(N, round(n1["t"] * 1000),
                                         entrepiso_losa_maciza=(p.get("declaraciones") or {}).get("E5") == "si")
        if (p.get("losa") or {}).get("h_mm"):
            return ESP.especificacion_pe(N, n1["t"], p["losa"]["h_mm"] / 1000)
    except (ValueError, KeyError, TypeError):
        pass
    return None


def _item(e, pieza, campo):
    return next((i for i in e["piezas"].get(pieza, []) if i["campo"] == campo), None)


def _barras(s):
    """'4 No. 3 (ó 10M) …' → (4, 9.525); '4 φ 8 mm' → (4, 8). Primera opción del texto de la especificación."""
    m = re.match(r"\s*(\d+)\s*(?:φ\s*)?(No\. \d|\d+ mm)", s)
    return int(m[1]), float(ESP.DB[m[2]])


def _db(s):
    return float(ESP.DB[re.search(r"No\. \d|\d+ mm", s)[0]])


def _seccion(x, y, sc, b, h, rec, de, n, db, gancho=True, cota=5):
    """Sección de concreto con estribo cerrado de esquinas redondeadas y barras en las esquinas. Medidas reales en mm."""
    B, H = b * sc, h * sc
    c, r, w = (rec + de / 2) * sc, (de + db) / 2 * sc, de * sc
    o = [R(x, y, B, H, 0.5),
         f'<rect x="{x + c:.2f}" y="{y + c:.2f}" width="{B - 2 * c:.2f}" height="{H - 2 * c:.2f}" rx="{r:.2f}" '
         f'fill="none" stroke="#000" stroke-width="{w:.2f}"/>']
    xi, xd, ys, yi = x + c + r, x + B - c - r, y + c + r, y + H - c - r
    centros = [((x + B / 2), ys), ((x + B / 2), yi)] if n == 2 else [(xi, ys), (xd, ys), (xi, yi), (xd, yi)]
    o += [f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{db / 2 * sc:.2f}" fill="#000"/>' for px, py in centros]
    if gancho:                                      # gancho a 135° en la esquina superior derecha, patas hacia el núcleo
        k, lg = math.sqrt(0.5), 6 * de * sc         # (a la derecha para que su llamada no cruce la sección)
        for (sx, sy), (ex, ey), barrido in (((xd + r, ys), (xd + r * k, ys + r * k), 1), ((xd, ys - r), (xd - r * k, ys - r * k), 0)):
            o.append(f'<path d="M{sx:.2f},{sy:.2f} A{r:.2f},{r:.2f} 0 0 {barrido} {ex:.2f},{ey:.2f} L{ex - lg * k:.2f},{ey + lg * k:.2f}" '
                     f'fill="none" stroke="#000" stroke-width="{w:.2f}" stroke-linecap="round"/>')
    # cotas abajo y a la IZQUIERDA: a la derecha van las llamadas y sus guías no deben cruzar la cota
    o += [L(x, y + H + 1, x, y + H + cota + 1, 0.13), L(x + B, y + H + 1, x + B, y + H + cota + 1, 0.13), cota_h(x, x + B, y + H + cota, _g(float(b))),
          L(x - 6, y, x - 1, y, 0.13), L(x - 6, y + H, x - 1, y + H, 0.13), cota_v(x - 5, y, y + H, _g(float(h)))]
    return o, centros


def _llamadas(xt, yt, pares, t=TMIN, ancho=40):
    """Texto de llamada a la derecha del dibujo, con guía desde el punto señalado. Devuelve (trazos, y libre debajo)."""
    o, yy = [], yt
    for (px, py), txt in sorted(pares, key=lambda q: q[0][1]):
        lineas = _envuelve(txt, ancho)
        yy = max(yy, py + 0.6)                     # el texto baja a la altura de su punto cuando hay sitio: guías casi horizontales
        o += [f'<polyline points="{px:.2f},{py:.2f} {xt - 2:.2f},{yy - 0.6:.2f} {xt - 0.5:.2f},{yy - 0.6:.2f}" fill="none" '
              f'stroke="#000" stroke-width="0.13"/>', f'<circle cx="{px:.2f}" cy="{py:.2f}" r="0.35" fill="#000"/>', Tn(xt, yy, lineas, t)]
        yy += len(lineas) * t * 1.3 + 1.6
    return o, yy


def _titulo_detalle(x, y, num, txt, esc):
    return [f'<circle cx="{x + 3:.2f}" cy="{y - 1:.2f}" r="3" fill="none" stroke="#000" stroke-width="0.35"/>',
            T(x + 3, y, str(num), 2.6, "middle", negrita=True), T(x + 8, y - 0.4, txt, 2.4, negrita=True),
            L(x + 8, y + 0.6, x + 8 + len(txt) * 1.25, y + 0.6, 0.3), T(x + 8, y + 3.4, esc, 1.8)]


def _col(e, pais):
    """Datos de la columna en la especificación, con los nombres de Colombia (Perú los llama distinto)."""
    if pais == "CO":
        return {k: _item(e, "columna", k) for k in ("espesor", "peralte mínimo", "acero longitudinal", "estribos", "gancho del estribo", "recubrimiento")}
    c = {k: _item(e, "columna", k) for k in ("ancho", "peralte mínimo", "acero vertical mínimo", "estribos 1.er piso", "tipo de estribo", "recubrimiento al estribo")}
    return {"espesor": c["ancho"], "peralte mínimo": c["peralte mínimo"], "acero longitudinal": c["acero vertical mínimo"],
            "estribos": c["estribos 1.er piso"], "gancho del estribo": c["tipo de estribo"], "recubrimiento": c["recubrimiento al estribo"]}


def _detalles(p, e):
    pais = p["pais"]
    o = []
    col = _col(e, pais)
    if pais == "CO":
        vg ={k: _item(e, "viga_de_amarre", k) for k in ("ancho", "altura mínima", "acero longitudinal", "estribos", "recubrimiento")}
        b_c, h_c, rec_c = (float(col[k]["valor"]) for k in ("espesor", "peralte mínimo", "recubrimiento"))
        b_v, h_v, rec_v = (float(vg[k]["valor"]) for k in ("ancho", "altura mínima", "recubrimiento"))
        gancho_txt = f"Gancho dibujado a 135°; la especificación admite {col['gancho del estribo']['valor']} {_ref(col['gancho del estribo'])}"
        titulos = ("SECCIÓN MÍNIMA DE COLUMNA DE CONFINAMIENTO", "SECCIÓN MÍNIMA DE VIGA DE AMARRE")
    else:
        vg = {k: _item(e, "solera", k) for k in ("ancho", "peralte mínimo", "acero mínimo", "estribos 1.er piso", "recubrimiento al estribo")}
        vg ={"ancho": vg["ancho"], "altura mínima": vg["peralte mínimo"], "acero longitudinal": vg["acero mínimo"],
              "estribos": vg["estribos 1.er piso"], "recubrimiento": vg["recubrimiento al estribo"]}
        b_c, h_c, rec_c = (float(col[k]["valor"]) for k in ("espesor", "peralte mínimo", "recubrimiento"))
        b_v, h_v, rec_v = (float(vg[k]["valor"]) for k in ("ancho", "altura mínima", "recubrimiento"))
        gancho_txt = f"Estribo {col['gancho del estribo']['valor']} {_ref(col['gancho del estribo'])}; longitud del gancho: la define el ingeniero"
        titulos = ("SECCIÓN MÍNIMA DE COLUMNA DE CONFINAMIENTO", "SECCIÓN MÍNIMA DE SOLERA")
    sc = 0.2                                                                     # 1:5
    # Detalle 1: columna
    n, db = _barras(col["acero longitudinal"]["valor"])
    de = _db(col["estribos"]["valor"])
    x, y = 30, 34
    B, H = b_c * sc, h_c * sc
    trazos, cs = _seccion(x, y, sc, b_c, h_c, rec_c, de, n, db)
    o += _titulo_detalle(18, 22, 1, titulos[0], "ESCALA 1:5 · MEDIDAS EN mm")
    ll, fin = _llamadas(x + B + 12, y + 1, [        # todos los puntos en el borde derecho: las guías no cruzan la sección
        ((cs[1][0] + (de + db) / 2 * sc * 0.7, cs[1][1] - (de + db) / 2 * sc * 0.7), gancho_txt),   # sobre el doblez del gancho
        ((x + B - (rec_c + de / 2) * sc, y + H * 0.4), f"Estribo: {col['estribos']['valor']} {_ref(col['estribos'])}"),
        ((x + B - rec_c * sc / 2, y + H * 0.6), f"Recubrimiento {_g(float(col['recubrimiento']['valor']))} mm {_ref(col['recubrimiento'])}"),
        (cs[-1], f"{col['acero longitudinal']['valor']} {_ref(col['acero longitudinal'])}"),
    ])
    revisar = " Según especificación (revisar con el ingeniero): el peralte mínimo es menor que el espesor." if h_c < b_c else ""
    o += trazos + ll + [Tn(18, max(y + H + 16, fin + 2), _envuelve(
        f"Sección mínima {_g(b_c)} × {_g(h_c)} mm de la especificación.{revisar} Las secciones del proyecto están en el cuadro "
        "de columnas. Esquinas dobladas con radio: ilustrativo.", 52))]
    # Detalle 2: viga de amarre / solera
    n2, db2 = _barras(vg["acero longitudinal"]["valor"])
    de2 = _db(vg["estribos"]["valor"])
    x, y = 30, 128
    B, H = b_v * sc, h_v * sc
    trazos, cs = _seccion(x, y, sc, b_v, h_v, rec_v, de2, n2, db2)
    o += _titulo_detalle(18, 116, 2, titulos[1], "ESCALA 1:5 · MEDIDAS EN mm")
    ll, fin = _llamadas(x + B + 12, y + 1, [
        ((x + B - (rec_v + de2 / 2) * sc, y + H * 0.4), f"Estribo: {vg['estribos']['valor']} {_ref(vg['estribos'])}"),
        ((x + B - rec_v * sc / 2, y + H * 0.6), f"Recubrimiento {_g(float(vg['recubrimiento']['valor']))} mm {_ref(vg['recubrimiento'])}"),
        (cs[-1], f"{vg['acero longitudinal']['valor']} {_ref(vg['acero longitudinal'])}"),
    ])
    o += trazos + ll
    if pais == "CO":
        adv = _item(e, "viga_de_amarre", "advertencia")
        o.append(Tn(18, max(y + H + 16, fin + 2), _envuelve(f"{adv['valor']} {_ref(adv)}", 52)))
    # Detalle 3: arranque
    o += _corte(p, e, col, de, db)
    return o


def _corte(p, e, col, de_c, db_c):
    """Corte del cimiento con el arranque de la columna: dos barras verticales con gancho de 90° de radio hacia fuera,
    con la pata que termina en la cara interior del estribo (o del apoyo ilustrativo en Perú), nunca en el recubrimiento."""
    pais, sc = p["pais"], 0.1                                                    # 1:10
    t = float(col["espesor"]["valor"])
    rec_c = float(col["recubrimiento"]["valor"])
    o = []
    if pais == "CO":
        ci = {k: _item(e, "cimiento", k) for k in ("ancho", "altura", "acero longitudinal", "estribos", "acero para anclaje de muros",
                                                   "recubrimiento al suelo", "solado")}
        bm, hm, rec = (float(ci[k]["valor"]) for k in ("ancho", "altura", "recubrimiento al suelo"))
        cim = p.get("cimentacion") or {}
        declarada = bool(cim.get("b_mm") and cim.get("h_mm"))
        b, h = (float(cim["b_mm"]), float(cim["h_mm"])) if declarada else (bm, hm)
        n, db = _barras(ci["acero longitudinal"]["valor"])
        de = _db(ci["estribos"]["valor"])
        o += _titulo_detalle(138, 22, 3, "ARRANQUE DE COLUMNA EN LA VIGA DE CIMENTACIÓN", "ESCALA 1:10 · MEDIDAS EN mm")
        x, y = 172, 120
        B, H = b * sc, h * sc
        o += [R(x, y + H, B, 4 * sc * 10, 0.25, "url(#ach)")]                   # solado (unos 40 mm, texto de E.6.2)
        trazos, cs = _seccion(x, y, sc, b, h, rec, de, n, db, gancho=False, cota=10)
        o += trazos
        fondo = cim.get("fondo_mm")
        if fondo:
            yn = y + H - fondo * sc
            o += [L(x - 16, yn, x + B + 6, yn, 0.35), R(x - 16, yn, 16 - 0.01, 2, 0, "url(#suelo)"), R(x + B, yn, 6, 2, 0, "url(#suelo)"),
                  T(x - 16, yn - 0.8, "N.T.N.", TMIN), cota_v(x - 11, yn, y + H, _g(float(fondo))),
                  T(x - 16, y + H + 17, f"FONDO {fondo} mm: DATO DECLARADO, NO REVISADO AQUÍ", TMIN)]
        else:
            o.append(T(x - 16, y + H + 17, "PROFUNDIDAD: LA DEFINE EL INGENIERO", TMIN))
        anclaje = ci["acero para anclaje de muros"]
        n_e, s_e = (int(v) for v in re.search(r"los (\d+) primeros a (\d+) mm", col["estribos"]["valor"]).groups())
        alturas = [s_e * (k + 1) for k in range(n_e)]
        lado = rec + de                                                          # cara interior del estribo de la viga
        apoyo = lado + db                                                        # el vertical descansa sobre el acero inferior
        seccion = (f"Viga de cimentación {_g(b)} × {_g(h)} mm: dato declarado, no revisado aquí; mínimo de la especificación "
                   f"{_g(bm)} × {_g(hm)} mm {_ref(ci['ancho'])}" if declarada else
                   f"Viga de cimentación mínima {_g(b)} × {_g(h)} mm {_ref(ci['ancho'])}")
        llam = [f"{seccion}; {ci['acero longitudinal']['valor']} {_ref(ci['acero longitudinal'])}",
                f"Estribos {ci['estribos']['valor']}; recubrimiento al suelo {_g(rec)} mm {_ref(ci['recubrimiento al suelo'])}",
                f"Solado: {ci['solado']['valor']} {_ref(ci['solado'])}",
                f"Anclaje del vertical: {anclaje['valor']} {_ref(anclaje)}; {anclaje['nota']}: lo define el ingeniero",
                f"{n_e} primeros estribos No. 2 a {s_e} mm junto al elemento horizontal {_ref(col['estribos'])}"]
    else:
        ci = {k: _item(e, "cimiento", k) for k in ("dimensiones", "estribos de columna en el sobrecimiento", "profundidad")}
        o += _titulo_detalle(138, 22, 3, "ARRANQUE DE COLUMNA EN SOBRECIMIENTO Y CIMIENTO",
                             "ESCALA 1:10 EN COLUMNA Y ESTRIBOS · CIMIENTO Y SOBRECIMIENTO ILUSTRATIVOS, SIN CIFRA")
        x, y = 172, 150
        B, H = 3 * t * sc, 2.5 * t * sc                                          # ilustrativo: la E.070 no lo fija
        o += [R(x, y, B, H, 0.5), T(x - 1.5, y + H * 0.4, "CIMIENTO (ILUSTRATIVO):", TMIN, "end"),
              T(x - 1.5, y + H * 0.4 + 2.6, "LO DEFINE EL INGENIERO", TMIN, "end")]    # fuera: dentro lo cruzan las barras
        hs = 2 * t * sc                                                          # alto ilustrativo del sobrecimiento
        xs0, xs1 = x + B / 2 - t * sc / 2, x + B / 2 + t * sc / 2
        o += [R(xs0, y - hs, t * sc, hs, 0.5), T(xs0 - 1.5, y - hs / 2, "SOBRECIMIENTO", TMIN, "end"),
              T(xs0 - 1.5, y - hs / 2 + 2.6, "(ILUSTRATIVO)", TMIN, "end")]
        s_sob = int(re.search(r"(\d+)\s*cm", ci["estribos de columna en el sobrecimiento"]["valor"])[1]) * 10
        y_sob = [y - k * s_sob * sc for k in range(1, 20) if k * s_sob * sc < hs - 1]   # a la escala de la columna
        o += [L(xs0 + rec_c * sc, yy, xs1 - rec_c * sc, yy, de_c * sc) for yy in y_sob]
        o.append(T(x - 16, y + H + 8, "PROFUNDIDAD: LA DEFINE EL INGENIERO", TMIN))
        m = re.search(r"1 @ (\d+), (\d+) @ (\d+)", col["estribos"]["valor"])
        apoyo = lado = 50                                                        # ilustrativo, sin cifra en el papel
        alturas = [int(m[1]) * 10] + [int(m[1]) * 10 + int(m[3]) * 10 * (k + 1) for k in range(int(m[2]))]
        anc = _item(e, "columna", "anclaje del vertical")
        llam = [f"Cimiento y sobrecimiento: {ci['dimensiones']['nota']} {_ref(ci['dimensiones'])}",
                f"Estribos de la columna en el sobrecimiento {ci['estribos de columna en el sobrecimiento']['valor']} "
                f"{_ref(ci['estribos de columna en el sobrecimiento'])}",
                f"Profundidad: {ci['profundidad']['nota']} {_ref(ci['profundidad'])}; la define el ingeniero",
                f"Anclaje: {anc['valor']} {_ref(anc)}",
                f"Estribos de la columna {col['estribos']['valor']} {_ref(col['estribos'])}"]
        y_cim = y
        y = y - hs                                                               # la columna arranca sobre el sobrecimiento
        H = hs + H
    # columna sobre el cimiento, cortada arriba con línea de rotura
    cx, alto = x + B / 2, 70 * 10 * sc
    xl, xr, ya = cx - t * sc / 2, cx + t * sc / 2, y - alto
    o += [L(xl, y, xl, ya, 0.5), L(xr, y, xr, ya, 0.5),
          f'<polyline points="{xl - 1:.2f},{ya:.2f} {cx - 1:.2f},{ya:.2f} {cx:.2f},{ya - 1.5:.2f} {cx + 0.6:.2f},{ya + 1.5:.2f} '
          f'{cx + 1.2:.2f},{ya:.2f} {xr + 1:.2f},{ya:.2f}" fill="none" stroke="#000" stroke-width="0.18"/>',
          cota_h(xl, xr, ya - 4, _g(t))]
    for a in alturas:
        if a * sc < alto - 2:
            o.append(L(xl + rec_c * sc, y - a * sc, xr - rec_c * sc, y - a * sc, de_c * sc))
    # dos barras verticales (las dos que se ven en elevación): bajan al fondo y doblan a 90° hacia fuera con radio
    # (ilustrativo, sin cifra); la pata termina en la cara interior del estribo de la viga (o del apoyo ilustrativo en PE)
    yb = y + H - (apoyo + db_c / 2) * sc                                         # descansa sobre el acero inferior
    w = max(db_c * sc, 0.6)
    fin_d = None
    for sgn, xb in ((-1, xl + (rec_c + de_c + db_c / 2) * sc), (1, xr - (rec_c + de_c + db_c / 2) * sc)):
        tope = x + lado * sc + db_c / 2 * sc if sgn < 0 else x + B - lado * sc - db_c / 2 * sc
        hueco = max(0.0, (tope - xb) * sgn)
        rr = min(4 * db_c * sc, hueco)
        xe = xb + sgn * hueco
        o.append(f'<path d="M{xb:.2f},{ya:.2f} L{xb:.2f},{yb - rr:.2f} A{rr:.2f},{rr:.2f} 0 0 {1 if sgn < 0 else 0} '
                 f'{xb + sgn * rr:.2f},{yb:.2f} L{xe:.2f},{yb:.2f}" fill="none" stroke="#000" stroke-width="{w:.2f}" stroke-linecap="round"/>')
        fin_d = (xe, yb)
    o.append(T(cx, ya - 7, "COLUMNA", TMIN, "middle"))
    p_col = (xr - (rec_c * sc) / 2, y - alturas[0] * sc)
    if pais == "CO":
        puntos = [(x + B - 1, y + 2), (x + B - rec * sc / 2, y + H / 2), (x + B - 1, y + H + 2), fin_d, p_col]
    else:
        puntos = [(x + B - 1, y_cim + 3), (xs1 - rec_c * sc, y_sob[0] if y_sob else y_cim - 2), (x + B, y + H), fin_d, p_col]
    ll, _ = _llamadas(x + B + 12, 50, list(zip(puntos, llam)), ancho=32)
    return o + ll



# ---------------------------------------------------------------- corte de cimentación y recomendaciones para cimentar
# (texto, pasaje aprobado, numeral que se imprime). Cada fila resume su pasaje; la autoprueba exige que esté aprobado.
CIMENTAR = {
    "CO": [
        ("Retire escombros, material vegetal y suelo suelto; haga los drenajes interiores y laterales. Si hace falta, "
         "construya una plataforma de suelo mejorado compactado en capas de 100 a 150 mm.", "NSR10-TituloE#E.6.2", "E.6.2.1"),
        ("Cimiente sobre suelo natural firme (estrato portante). El Título E no fija su capacidad: la identifica el estudio "
         "de suelos y la define el ingeniero.", None, "—"),
        ("Fondo de la viga de cimentación al menos 500 mm bajo el nivel de acabado del primer piso; el sobrecimiento "
         "sobresale al menos 80 mm y se ancla a la viga con barras (en esta lámina se dibuja en concreto simple, sin barras propias, por decisión del ingeniero: lo atraviesan las barras de las columnetas; lo confirma el ingeniero).", "NSR10-TituloE#E.2.2.4", "E.2.2.4"),
        ("Saque el material suelto del fondo de la zanja y vacíe un mortero pobre de limpieza de unos 40 mm.", "NSR10-TituloE#E.6.2", "E.6.2.2"),
        ("Acero separado del suelo natural al menos 50 mm en suelo seco y 75 mm en suelo húmedo.", "NSR10-TituloE#E.6.2", "E.6.2.3"),
        ("Malla de vigas en anillos cerrados, una viga bajo cada muro estructural y ningún elemento discontinuo; si un anillo "
         "mide más de 4,0 m por dentro o su largo pasa de dos veces su ancho, va una viga intermedia (mínimo 200 × 200 mm).",
         "NSR10-TituloE#E.2.1.5", "E.2.1.4 Y E.2.1.5"),
        ("Terreno con más de 5 % de pendiente: sobrecimiento escalonado y ninguna viga con fondo inclinado. Más de 20 %: "
         "pilares en las esquinas bajas a no más de 5 m, anclados 1 m en el suelo natural. Cortes y contenciones: Título H.",
         "NSR10-TituloE#E.2.2.3", "E.2.2.3 Y E.2.2.4.1"),
        ("La losa de contrapiso va aislada del sobrecimiento y no forma parte de la cimentación.", "NSR10-TituloE#E.2.2.5", "E.2.2.5"),
        ("Tuberías: nunca dentro de las vigas; por encima de la malla, a través del sobrecimiento o más de 100 mm por debajo "
         "del fondo, con concreto pobre en el cruce.", "NSR10-TituloE#E.2.3.1", "E.2.3.1"),
        ("Juntas de cimentación a no más de 30 m; los muros divisorios también llevan cimiento (con las medidas de un piso).",
         "NSR10-TituloE#E.2.4", "E.2.4"),
    ],
    "PE": [
        ("Todo proyecto necesita estudio de suelos: para vivienda de hasta 3 pisos, menos de 500 m² en planta y sin sótano, "
         "basta un Informe Técnico de Suelos (al menos 3 puntos de exploración a 3 m). Sin estudio no se otorga licencia.",
         "E050-2018#6", "E.050 5.36, 6 Y 10"),
        ("El estudio lo firma un ingeniero civil colegiado y habilitado (Profesional Responsable).", "E050-2018#5.51", "E.050 5.51"),
        ("No cimiente sobre turba, suelo orgánico, tierra vegetal, relleno de desmonte, rellenos sanitarios o industriales "
         "ni rellenos no controlados: se retiran de todo el terreno antes de la obra.", "E050-2018#24", "E.050 24"),
        ("Lo retirado se reemplaza con relleno controlado de material seleccionado (partículas de hasta 7,5 cm, IP no mayor "
         "de 6), compactado y controlado.", "E050-2018#25", "E.050 25"),
        ("Profundidad de cimentación desde el terreno: la define el ingeniero según el estudio, no menor de 0,80 m "
         "(alcance para vivienda por confirmar con el ingeniero).", "E050-2018#26.1-26.2", "E.050 26.1 Y 26.2"),
        ("Suelos colapsables, expansivos (arcillas con LL ≥ 50) o arenas bajo la napa (licuación): los evalúa el estudio; "
         "no construya sin su recomendación.", "E050-2018#38", "E.050 35, 37 Y 38"),
        ("Laderas inestables, huaycos, cavidades u oquedades y ruinas: hace falta un estudio específico (geólogo u otro "
         "especialista).", "E050-2018#4.4", "E.050 4.4"),
        ("Cimiento y sobrecimiento: la E.070 no fija sus medidas; las dimensiona el ingeniero. Estribos de la columna dentro "
         "del sobrecimiento a 10 cm.", "E070-2006#27.3-a.3", "E.070 11.7-11.8 Y 27.3"),
    ]}


def _cuadro_cimentar(pais):
    filas = "".join(f"<tr><td>{i}</td><td>{escape(t)}</td><td>{escape(r)}</td></tr>" for i, (t, _, r) in enumerate(CIMENTAR[pais], 1))
    return (f"<h3>Recomendaciones para cimentar</h3><table><tr><th>N.º</th><th>Recomendación</th><th>Norma</th></tr>{filas}</table>"
            "<p>Resumen de los pasajes aprobados; el texto literal está en la app (cada numeral). Lo que la norma no fija "
            "lo define el ingeniero con el estudio de suelos.</p>")


def _corte_cimentar(p, e):
    """Corte típico del muro de carga del primer piso hasta el suelo portante. CO a escala 1:10 con las medidas de la
    especificación o del proyecto; PE ilustrativo salvo la profundidad mínima citada (E.050 26.2)."""
    pais, sc = p["pais"], 0.1
    t = float(p["niveles"]["1"]["t"]) * 1000
    cim = p.get("cimentacion") or {}
    ox, y0 = 112, 92                                              # eje del muro y nivel de piso terminado (NPT) en el papel
    X, Y = (lambda x: ox + x * sc), (lambda z: y0 - z * sc)
    o = _titulo_detalle(18, 22, 1, "CORTE TÍPICO DE CIMENTACIÓN BAJO MURO DE CARGA",
                        "ESCALA 1:10 · MEDIDAS EN mm" if pais == "CO" else "ILUSTRATIVO: SOLO LA PROFUNDIDAD MÍNIMA LLEVA CIFRA")
    rect = lambda x0, z0, x1, z1, sw=0.5, fill="none", extra="": R(X(x0), Y(z1), (x1 - x0) * sc, (z1 - z0) * sc, sw, fill, extra)
    ext = 900                                                     # medio ancho del corte
    if pais == "CO":
        dec = bool(cim.get("b_mm") and cim.get("h_mm"))
        b, h = (float(cim["b_mm"]), float(cim["h_mm"])) if dec else (float(_item(e, "cimiento", "ancho")["valor"]), float(_item(e, "cimiento", "altura")["valor"]))
        F = float(cim.get("fondo_mm") or 500)
        ntn, sol, rec = -80.0, 40.0, float(_item(e, "cimiento", "recubrimiento al suelo")["valor"])
        n, db = _barras(_item(e, "cimiento", "acero longitudinal")["valor"])
        de = _db(_item(e, "cimiento", "estribos")["valor"])
    else:
        b, h, F, ntn, sol = 3 * t, 2.5 * t, None, -100.0, 0.0       # ilustrativo
    fondo = -(F if F else 800 - ntn)                               # PE: 0,80 m desde el terreno (26.1)
    z_cap = ntn - 300                                              # capa que se retira: espesor ilustrativo
    z_bot, bz = fondo - sol - 350, b / 2 + 150                     # fondo del dibujo; borde superior de la zanja
    poly = lambda fill, *q: f'<polygon points="{_puntos([(X(x), Y(z)) for x, z in q])}" fill="{fill}" stroke="none"/>'
    # macizo de suelo cortado: arriba el terreno (recto); a los lados y abajo, bordes a mano alzada (el suelo sigue)
    izq = _irregular([(X(-ext), Y(-80)), (X(-ext) + 1.5, Y(z_bot))], semilla=3)
    aba = _irregular([(X(-ext) + 1.5, Y(z_bot)), (X(ext) - 1.5, Y(z_bot))], semilla=5)
    der = _irregular([(X(ext) - 1.5, Y(z_bot)), (X(ext), Y(ntn))], semilla=11)
    borde = izq + aba[1:] + der[1:]
    zanja = ((-bz, z_cap), (bz, z_cap), (b / 2, fondo - sol), (-b / 2, fondo - sol))
    o += [f'<clipPath id="cl-suelo"><polygon points="{_puntos(borde + [(X(t / 2), Y(ntn)), (X(t / 2), Y(-80))])}"/></clipPath>',
          '<g clip-path="url(#cl-suelo)">',
          rect(-ext - 60, z_bot - 60, ext + 60, ntn, 0, "#fff"), rect(-ext - 60, z_bot - 60, ext + 60, ntn, 0, "url(#tierra)"),
          # por dentro, relleno compactado en capas hasta el contrapiso; por fuera, la capa vegetal sigue en el terreno
          rect(-ext - 60, z_cap, -t / 2, -80, 0, "#fff"), rect(-ext - 60, z_cap, -t / 2, -80, 0, "url(#relleno)"),
          rect(bz, z_cap, ext + 60, ntn, 0, "#fff"), rect(bz, z_cap, ext + 60, ntn, 0, "url(#vegetal)"),
          # zanja: se excava hasta el fondo y se rellena compactando a los lados de la viga y del sobrecimiento
          poly("#fff", (t / 2, z_cap), (bz, z_cap), (bz, ntn), (t / 2, ntn)),
          poly("url(#relleno)", (t / 2, z_cap), (bz, z_cap), (bz, ntn), (t / 2, ntn)),
          poly("#fff", *zanja), poly("url(#relleno)", *zanja)]
    for k in range(4):                                             # capas del relleno bajo el contrapiso
        zz = z_cap + (k + 1) * (-80 - z_cap) / 5
        o.append(L(X(-ext - 60), Y(zz), X(-bz), Y(zz), 0.13, OCULTA))
    o += [L(X(-ext - 60), Y(z_cap), X(-bz), Y(z_cap), 0.25, OCULTA), L(X(bz), Y(z_cap), X(ext + 60), Y(z_cap), 0.25, OCULTA), "</g>",
          f'<polyline points="{_puntos(borde)}" fill="none" stroke="#000" stroke-width="0.25"/>',
          L(X(t / 2), Y(ntn), X(ext), Y(ntn), 0.5),
          # paredes de la excavación (talud ilustrativo)
          L(X(-bz), Y(z_cap), X(-b / 2), Y(fondo - sol), 0.25, OCULTA), L(X(bz), Y(ntn), X(bz), Y(z_cap), 0.25, OCULTA),
          L(X(bz), Y(z_cap), X(b / 2), Y(fondo - sol), 0.25, OCULTA)]
    # solado, viga o cimiento, sobrecimiento, muro, contrapiso
    if sol:
        o += [rect(-b / 2, fondo - sol, b / 2, fondo, 0.3, "#fff"), rect(-b / 2, fondo - sol, b / 2, fondo, 0.3, "url(#concreto)")]
    o += [rect(-b / 2, fondo, b / 2, fondo + h, 0, "#fff"), rect(-b / 2, fondo, b / 2, fondo + h, 0, "url(#concreto)")]
    if pais == "CO":
        tr, _ = _seccion(X(-b / 2), Y(fondo + h), sc, b, h, rec, de, n, db, gancho=False, cota=4)
        o += tr
    else:
        o.append(rect(-b / 2, fondo, b / 2, fondo + h, 0.5))
    o += [rect(-t / 2, fondo + h, t / 2, 0, 0.5, "#fff"), rect(-t / 2, fondo + h, t / 2, 0, 0.5, "url(#concreto)"),
          # muro: sin borde arriba, donde lo corta la línea de rotura (sigue hacia arriba)
          rect(-t / 2, 0, t / 2, 700, 0, "#fff"), rect(-t / 2, 0, t / 2, 700, 0, "url(#ach)"),
          L(X(-t / 2), Y(0), X(-t / 2), Y(700), 0.5), L(X(t / 2), Y(0), X(t / 2), Y(700), 0.5), L(X(-t / 2), Y(0), X(t / 2), Y(0), 0.5),
          # contrapiso, aislado del sobrecimiento con una junta; a la izquierda sigue (línea de rotura, sin borde)
          rect(-ext, -80, -t / 2 - 10, 0, 0, "#fff"), rect(-ext, -80, -t / 2 - 10, 0, 0, "url(#concreto)"),
          L(X(-ext), Y(0), X(-t / 2 - 10), Y(0), 0.4), L(X(-ext), Y(-80), X(-t / 2 - 10), Y(-80), 0.4),
          L(X(-t / 2 - 10), Y(0), X(-t / 2 - 10), Y(-80), 0.4),
          _rotura(X(-ext), Y(0), X(-ext), Y(-80)),
          _rotura(X(-t / 2), Y(700), X(t / 2), Y(700))]              # el muro sigue hacia arriba
    # niveles y cotas a la izquierda
    xc = X(-ext) - 4
    o += [T(X(-ext), Y(0) - 1.2, "N.P.T. (PISO TERMINADO)", TMIN), T(X(ext), Y(ntn) - 1.2, "N.T.N. (TERRENO)", TMIN, "end")]
    if pais == "CO":
        o += [cota_v(xc, Y(0), Y(fondo), f"{_g(F)}" + ("" if cim.get("fondo_mm") else " (MÍN.)")),
              cota_v(X(ext) + 4, Y(0), Y(ntn), "≥ 80"), L(X(t / 2), Y(0), X(ext) + 5, Y(0), 0.13)]
    else:
        o += [cota_v(X(ext) + 4, Y(ntn), Y(fondo), "≥ 800"), L(X(b / 2), Y(fondo), X(ext) + 5, Y(fondo), 0.13)]
    zz = z_cap - 0.35 * (z_cap - fondo + sol)                     # punto en la zanja, entre la viga y el talud
    pz = (X(b / 2 + 0.5 * 150 * (zz - fondo + sol) / (z_cap - fondo + sol)), Y(zz))
    if pais == "CO":
        llam = [((X(-ext / 2), Y((fondo - sol - 350 + z_cap) / 2)), "SUELO NATURAL FIRME (ESTRATO PORTANTE): LO IDENTIFICA EL ESTUDIO DE SUELOS"),
                ((X(ext * 0.8), Y((z_cap + ntn) / 2)), "TIERRA VEGETAL, ESCOMBROS Y SUELO SUELTO: SIGUEN FUERA DE LA CASA; BAJO ELLA SE RETIRAN (E.6.2.1)"),
                (pz, "ZANJA RELLENADA Y COMPACTADA A LOS LADOS DE LA VIGA (ILUSTRATIVO)"),
                ((X(b / 2 - 20), Y(fondo - sol / 2)), "MORTERO POBRE DE LIMPIEZA, UNOS 40 mm (E.6.2.2)"),
                ((X(b / 2), Y(fondo + h / 2)), f"VIGA DE CIMENTACIÓN {_g(b)} × {_g(h)} mm" + (" (DATO DECLARADO)" if dec else f" MÍNIMA {_ref(_item(e, 'cimiento', 'ancho'))}")
                 + f"; RECUBRIMIENTO AL SUELO {_g(rec)} mm (75 mm SI EL SUELO ES HÚMEDO, E.6.2.3)"),
                ((X(t / 2), Y((fondo + h) / 2)), "SOBRECIMIENTO DE CONCRETO SIMPLE; SOBRESALE ≥ 80 mm. E.2.2.4 PIDE ANCLARLO CON BARRAS; SE DIBUJA EN CONCRETO SIMPLE POR DECISIÓN DEL INGENIERO (LO ATRAVIESAN LAS BARRAS DE LAS COLUMNETAS); LO CONFIRMA EL INGENIERO"),
                ((X(t / 2), Y(40)), "HILADA MADRINA: SOBRECIMIENTO PICADO, LIMPIO Y HÚMEDO; MORTERO CON IMPERMEABILIZANTE INTEGRAL (E.6.3.1)"),
                ((X(t / 2), Y(400)), "MURO DE CARGA (CONTINÚA)")]
    else:
        llam = [((X(-ext / 2), Y(fondo - 200)), "SUELO NATURAL FIRME (ESTRATO PORTANTE): LO IDENTIFICA EL ESTUDIO DE SUELOS (E.050)"),
                ((X(ext * 0.8), Y((z_cap + ntn) / 2)), "TIERRA VEGETAL, RELLENOS NO CONTROLADOS Y DESMONTE: BAJO LA CASA SE RETIRAN (E.050 24)"),
                (pz, "ZANJA RELLENADA Y COMPACTADA A LOS LADOS DEL CIMIENTO (ILUSTRATIVO)"),
                ((X(b / 2), Y(fondo + h / 2)), "CIMIENTO CORRIDO: MATERIAL Y MEDIDAS LOS DEFINE EL INGENIERO (LA E.070 NO LOS FIJA)"),
                ((X(t / 2), Y((fondo + h) / 2)), "SOBRECIMIENTO: MEDIDAS DEL INGENIERO; ESTRIBOS DE LA COLUMNA A 10 cm (E.070 27.3)"),
                ((X(b / 2), Y(fondo)), "PROFUNDIDAD DESDE EL TERRENO ≥ 0,80 m (E.050 26.2): LA DEFINE EL INGENIERO"),
                ((X(t / 2), Y(40)), "PRIMERA HILADA: SOBRECIMIENTO RUGOSO, LIMPIO Y HUMEDECIDO ANTES DE ASENTAR (E.070 10.5)"),
                ((X(t / 2), Y(400)), "MURO PORTANTE (CONTINÚA)")]
    # rótulos de la izquierda dentro de su zona (una guía cruzaría la viga)
    izq = {"CO": ("RELLENO DE SUELO MEJORADO EN CAPAS", "DE 100 A 150 mm, SI HACE FALTA (E.6.2.1)",
                  "CONTRAPISO AISLADO DEL SOBRECIMIENTO (E.2.2.5)"),
           "PE": ("RELLENO CONTROLADO DE MATERIAL", "SELECCIONADO, COMPACTADO (E.050 25)", "FALSO PISO / CONTRAPISO (ILUSTRATIVO)")}[pais]
    xi = X(-ext) + 2
    o += [Tn(xi, Y((z_cap - 80) / 2), izq[:2], TMIN), T(xi, Y(-40) + 0.8, izq[2], TMIN),
          R(X(-ext / 2) - 34, Y(fondo - sol - 200) - 3, 68, 8.2, 0, "#fff"),
          Tn(X(-ext / 2), Y(fondo - sol - 200), ["SUELO NATURAL FIRME (ESTRATO PORTANTE):", "LO IDENTIFICA EL ESTUDIO DE SUELOS"], TMIN, "middle")]
    llam = [q for q in llam if not q[1].startswith("SUELO NATURAL")]
    ll, _ = _llamadas(X(ext) + 14, 30, llam, ancho=34)
    return o + ll


# ---------------------------------------------------------------- detalles de mampostería: cuchilla, pega y mortero
# (texto, pasaje aprobado, numeral que se imprime), agrupadas por tema. La autoprueba exige que cada pasaje esté aprobado.
MAMPOSTERIA = {
    "CO": {
        "Mortero de pega": [
            ("Resistencia mínima a la compresión a 28 días: 7,5 MPa (75 kgf/cm²), medida en cilindros de 75 × 150 mm.",
             "NSR10-TituloE#E.3.3.1", "E.3.3.1"),
            ("Cementante (cemento y cal) y arena cernida por malla No. 8: dosificación no inferior a 1:4 en volumen "
             "(a lo sumo 4 partes de arena por 1 de cementante).", "NSR10-TituloE#E.3.3.1", "E.3.3.1"),
            ("Buena plasticidad y consistencia; debe retener el agua mínima para que el cemento se hidrate.",
             "NSR10-TituloE#E.3.3.1", "E.3.3.1"),
            ("Primera hilada (madrina) y su remate: mortero con impermeabilizante integral.", "NSR10-TituloE#E.6.3.1-E.6.3.2", "E.6.3.1"),
            ("Espesor de la junta: el Título E no lo fija; lo indica el ingeniero.", None, "—"),
        ],
        "Unidades (ladrillo o bloque)": [
            ("De concreto, arcilla cocida o sílico-calcáreas; de perforación vertical, horizontal o macizas, con su norma NTC "
             "(concreto NTC 4026 y 4076; arcilla NTC 4205).", "NSR10-TituloE#E.3.2.1", "E.3.2.1"),
            ("Espesor nominal mínimo del muro de carga, sin pañetes (mm) · un piso / dos pisos, 1.er y 2.º nivel: amenaza alta "
             "110 / 110 / 100; intermedia 100 / 110 / 95; baja 95 / 110 / 95.", "NSR10-TituloE#E.3.5", "TABLA E.3.5-1"),
            ("Altura libre del muro de carga entre diafragmas: no más de 25 veces su espesor efectivo.", "NSR10-TituloE#E.3.5", "E.3.5.1"),
        ],
        "Cuchillas y cubierta": [
            ("Las culatas laterales (cuchillas) y los anclajes de cubierta se hacen en la misma fase que las vigas de amarre y soleras.",
             "NSR10-TituloE#E.6.5", "E.6.5.1"),
            ("Remate de culata con cinta de amarre: (a) concreto de 100 mm de alto o más, ancho igual al muro, 2 No. 3; o (b) pieza "
             "en U con 2 No. 3 o 1 No. 4 e inyección de 7,5 MPa o más. Monolítica con lo que remata; barras ancladas en los extremos.",
             "NSR10-TituloE#E.4.5", "E.4.5.1 Y E.4.5.2"),
            ("Barras de columnas, vigas y cintas: terminan en gancho estándar de 90° dentro del elemento transversal.",
             "NSR10-TituloE#E.6.5", "E.6.5.2"),
            ("Las correas se anclan a la solera que amarra el muro (viga o cinta de amarre) y deben pasarle cargas verticales y "
             "horizontales.", "NSR10-TituloE#E.5.2", "E.5.2.2"),
        ],
        "Cómo se levanta el muro": [
            ("Sobrecimiento picado, limpio y humedecido antes de la primera hilada; se sigue el patrón de colocación y se dejan los "
             "espacios de las columnas.", "NSR10-TituloE#E.6.3.1-E.6.3.2", "E.6.3.1"),
            ("Columnas: el concreto toca la cara terminal del muro, limpia y sin rebabas.", "NSR10-TituloE#E.6.3.1-E.6.3.2", "E.6.3.2"),
            ("Muros divisorios: primera hilada con mortero sobre el contrapiso; sus conectores se anclan en las juntas de pega y se "
             "amarran a los muros perpendiculares y a los diafragmas.", "NSR10-TituloE#E.6.3.4", "E.6.3.4 Y E.3.1.3"),
        ],
    },
    "PE": {
        "Mortero (Tabla 4, proporción en volumen cemento : cal : arena)": [
            ("P1, muros portantes: 1 : 0 a ¼ : 3 a 3½.", "E070-2006#6.4-Tabla4", "TABLA 4"),
            ("P2, muros portantes: 1 : 0 a ½ : 4 a 5.", "E070-2006#6.4-Tabla4", "TABLA 4"),
            ("NP, muros no portantes: 1 : — : hasta 6.", "E070-2006#6.4-Tabla4", "TABLA 4"),
            ("Sin cal hidratada normalizada: mortero sin cal con la misma proporción cemento-arena. Otras mezclas o morteros "
             "industriales solo con ensayos de pilas y muretes.", "E070-2006#6.4-Tabla4", "6.4 a) Y b)"),
            ("El mortero se retempla una sola vez, reponiendo el agua evaporada, antes de su fragua inicial.", "E070-2006#10.1-10.3", "10.3"),
        ],
        "Juntas de pega": [
            ("Todas las juntas, horizontales y verticales, completamente llenas de mortero.", "E070-2006#10.1-10.3", "10.2"),
            ("Espesor de 10 mm como mínimo; máximo 15 mm o dos veces la tolerancia de altura de la unidad más 4 mm, lo que sea mayor.",
             "E070-2006#10.1-10.3", "10.2"),
            ("Junta con refuerzo horizontal: al menos 6 mm más el diámetro de la barra.", "E070-2006#10.1-10.3", "10.2"),
        ],
        "Unidades (ladrillo)": [
            ("Zonas sísmicas 2 y 3, muro portante de 1 a 3 pisos: sólido artesanal sí, hasta dos pisos; sólido industrial sí; alveolar "
             "con celdas parcialmente rellenas de grout; hueco y tubular, no. Zona 1: hueco sí; tubular hasta 2 pisos. Zona 4: consulte "
             "al ingeniero (la Tabla 2 no la nombra).", "E070-2006#5.3-Tabla2", "5.3 Y TABLA 2"),
            ("Ladrillo de arcilla: regarlo media hora, entre 10 y 15 horas antes de asentarlo (succión recomendada de 10 a 20 g/200 cm²-min). "
             "Concreto o sílico-calcáreo: brocha húmeda o rociado. Se asienta limpio y sin agua libre, presionando sin bambolear.",
             "E070-2006#10.4", "10.4"),
        ],
        "Cómo se levanta el muro": [
            ("A plomo y en línea. Primera hilada sobre concreto rugoso, limpio y humedecido. No más de 1,30 m de muro por jornada; "
             "juntas entre jornadas limpias y humedecidas. Aparejo de soga, cabeza o americano, traslapando las hiladas.",
             "E070-2006#10.5-10.8", "10.1 Y 10.5 A 10.8"),
            ("Arriostres: cimentación, columnas de confinamiento, losas rígidas (muros portantes), vigas soleras (cercos, tabiques "
             "y parapetos) y muros transversales; los diseña el ingeniero.", "E070-2006#29.8-29.10", "29.9 Y 29.10"),
            ("Sin arriostre arriba, la altura efectiva del muro es el doble de la real (borde libre).", "E070-2006#3.6-3.8", "3.6 Y 3.8"),
            ("Concreto de columnas y soleras de confinamiento: 17,15 MPa (175 kg/cm²) o más.", "E070-2006#9.1", "9.1"),
        ],
    }}


# Especificaciones generales del juego de planos: (texto, pasaje aprobado o None, numeral impreso). Cada fila resume su
# pasaje; lo que ningún pasaje aprobado fija va sin pasaje y dice quién lo define. La autoprueba exige pasajes aprobados.
EMPALMES = ("EMPALMES: CADA BARRA VA CONTINUA HASTA 6 m; SOLO LA QUE PASA DE 6 m SE PARTE CON TRASLAPO EN EL TERCIO MEDIO DE LA LUZ "
            "(LARGO DEL 3D, VER SU FICHA). LAS MALLAS SE CUENTAN SIN TRASLAPOS.")
EMPALMES_TXT = ("cada barra va continua hasta 6 m y solo la que pasa de 6 m se parte con traslapo en el tercio medio de la luz "
                "(largo del 3D, ver su ficha).")
ESPEC_GEN = {
    "CO": {
        "Materiales": [
            ("Concreto de columnas y vigas de amarre (confinamiento): f'c ≥ 17,5 MPa a 28 días.", "NSR10-TituloE#E.4.2.1", "E.4.2.1 (a)"),
            ("Acero de confinamiento: liso o corrugado, con fy no menor de 240 MPa.", "NSR10-TituloE#E.4.2.1", "E.4.2.1 (b)"),
            ("Losa de entrepiso en concreto reforzado: cumple el Título C; el entrepiso trabaja como diafragma y se construye "
             "monolítico.", "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.1, E.5.1.2"),
            ("Mortero de pega y unidades de mampostería: ver la hoja de detalles de mampostería.", None, "—"),
        ],
        "Recubrimientos, ganchos y empalmes": [
            ("Armaduras de la cimentación separadas del suelo natural: ≥ 50 mm en suelo seco y ≥ 75 mm en suelo húmedo.",
             "NSR10-TituloE#E.6.2", "E.6.2.3"),
            ("Columnas y vigas de amarre: 20 mm, renglón «losas, muros, viguetas» de C.7.7.1 (c) (decisión del proyecto: "
             "los 40 mm de «vigas, columnas» no caben en piezas de 100 a 120 mm).", "NSR10-TituloC#C.7.7.1", "C.7.7.1 (c)"),
            ("Remates del refuerzo longitudinal de columnas, vigas de amarre y cintas: gancho estándar a 90°, anclado en el "
             "elemento transversal.", "NSR10-TituloE#E.6.5", "E.6.5.2"),
            ("Columnas ancladas a la cimentación y rematadas en la viga de amarre; la norma permite un traslapo en la base y, "
             "con dos niveles, uno en cada nivel. Estos planos no los usan: " + EMPALMES_TXT, "NSR10-TituloE#E.4.3.1", "E.4.3.1"),
            ("Longitud de traslapo: la del modelo 3D con C.12.15 clase B (método sin casos aprobados); la confirma el ingeniero.",
             "NSR10-TituloC#C.12.15", "C.12.15"),
        ],
        "Proceso constructivo": [
            ("Adecuar el terreno: retirar escombros, material vegetal y suelo suelto; drenajes; suelo mejorado en capas de "
             "100 a 150 mm si hace falta.", "NSR10-TituloE#E.6.2", "E.6.2.1"),
            ("Zanjas: retirar el material suelto del fondo y colocar mortero pobre de limpieza de unos 40 mm.",
             "NSR10-TituloE#E.6.2", "E.6.2.2"),
            ("Las columnas se vacían después de levantar los muros, directamente contra ellos.", "NSR10-TituloE#E.4.3.1", "E.4.3.1"),
            ("Prefabricados del entrepiso, formaletas, cimbras y testeros: según los planos.", "NSR10-TituloE#E.6.4.1", "E.6.4.1"),
            ("Columnas hasta la altura de dinteles; luego vigas de amarre, soleras, cuchillas y anclajes de cubierta.",
             "NSR10-TituloE#E.6.5", "E.6.5.1"),
        ],
        "Curado y apuntalamiento": [
            ("El concreto del entrepiso se vacía, se compacta y se cura de forma adecuada; entre el vaciado de las columnas y el "
             "de la losa pasan al menos 24 horas.", "NSR10-TituloE#E.6.4.2", "E.6.4.2"),
            ("Duración del curado, apuntalamiento y momento de retirar los puntales: el Título E no los fija; los define el "
             "ingeniero.", None, "—"),
        ],
        "Control de calidad y responsables": [
            ("Ensayos, frecuencias y criterios de aceptación: no están en los pasajes aprobados; los define el ingeniero "
             "(el Título E se complementa con D.4 y D.10).", "NSR10-TituloE#E.6.6.1", "E.6.6.1"),
            ("Diseñador, constructor y supervisión: se identifican y firman en la entrega definitiva; este borrador no los tiene.",
             None, "—"),
        ],
    },
    "PE": {
        "Materiales": [
            ("Concreto de los elementos de confinamiento: f'c ≥ 17,15 MPa (175 kg/cm²), con los requisitos de la E.060.",
             "E070-2006#9.1", "E.070 9.1"),
            ("Mezcla fluida, revenimiento del orden de 12,7 cm; en columnas pequeñas, piedra chancada de 1,27 cm como máximo.",
             "E070-2006#11.6", "E.070 11.6"),
            ("Acero corrugado según NTP 341.031; barras lisas solo en estribos y en mallas electrosoldadas de refuerzo horizontal.",
             "E070-2006#8.1-8.2", "E.070 8.1, 8.2"),
            ("Mortero y unidades de albañilería: ver la hoja de detalles de mampostería.", None, "—"),
        ],
        "Recubrimientos, ganchos y empalmes": [
            ("Recubrimiento medido al estribo: 2 cm con muros tarrajeados y 3 cm caravista.", "E070-2006#11.10", "E.070 11.10"),
            ("Estribos de columnas cerrados a 135° (o con ¾ de vuelta adicional, o zunchos con gancho a 180°).",
             "E070-2006#11.4", "E.070 11.4"),
            ("Traslapos de 45 veces el mayor diámetro; no se traslapa el refuerzo vertical en el primer entrepiso ni en las zonas "
             "confinadas de los extremos.", "E070-2006#11.5", "E.070 11.5"),
            ("La parte recta del anclaje vertical entra en la solera o la cimentación; el doblez no se monta sobre la última hilada.",
             "E070-2006#11.9", "E.070 11.9"),
            ("Refuerzo horizontal, cuando se requiera: continuo, anclado 12,5 cm en las columnas con gancho vertical de 10 cm.",
             "E070-2006#11.3", "E.070 11.3"),
        ],
        "Proceso constructivo": [
            ("Mano de obra calificada y supervisada; muros a plomo y en línea, juntas completamente llenas de mortero.",
             "E070-2006#10.1-10.3", "E.070 10.1, 10.2"),
            ("Unidades limpias y sin agua libre; las de arcilla se riegan según el clima (art. 10.4).", "E070-2006#10.4", "E.070 10.4"),
            ("Primera hilada sobre concreto rugoso, limpio y humedecido; no más de 1,30 m de muro por jornada.",
             "E070-2006#10.5-10.8", "E.070 10.5, 10.6"),
            ("Columnas vaciadas después del muro, desde el borde superior del cimiento; juntas de construcción rugosas, "
             "humedecidas y limpias.", "E070-2006#11.7-11.8", "E.070 11.7, 11.8"),
            ("Concreto sin cangrejeras y sin vibrar las varillas; vigas peraltadas vaciadas con la losa de techo.",
             "E070-2006#10.9-10.10", "E.070 10.9, 10.10"),
        ],
        "Curado y apuntalamiento": [
            ("Curado, apuntalamiento y retiro de puntales: la E.070 aprobada no los fija; los define el ingeniero.", None, "—"),
        ],
        "Control de calidad y responsables": [
            ("Ensayos, frecuencias y criterios de aceptación: no están en los pasajes aprobados; los define el ingeniero.", None, "—"),
            ("Proyectista, constructor y supervisión: se identifican y firman en la entrega definitiva; este borrador no los tiene.",
             None, "—"),
        ],
    },
}


def _cuadro_espec_gen(pais):
    """Especificaciones generales más las cargas vivas usadas por la memoria (deben ir en los planos: E.020 6.1 b)."""
    import memoria as MEM
    c = MEM.CARGAS[pais]
    viva = [("Carga viva de piso usada en la memoria: " + _g(c["viva_piso"][0]) + " kPa (kN/m²).", c["viva_piso"][2]),
            ("Carga viva de cubierta liviana usada en la memoria: " + _g(c["viva_cubierta_liviana"][0]) + " kPa.", c["viva_cubierta_liviana"][2])]
    est = lambda k: "" if ESP.EST.get(k) == "aprobado" else " <b>(pasaje sin aprobar)</b>"
    filas_v = "".join(f"<tr><td>{i}</td><td>{escape(t)}{est(k)}</td><td>{escape(_r(k))}</td></tr>" for i, (t, k) in enumerate(viva, 1))
    bloques = "".join(f"<h3>{escape(tema)}</h3><table><tr><th>N.º</th><th>Especificación</th><th>Norma</th></tr>"
                      + "".join(f"<tr><td>{i}</td><td>{escape(t)}</td><td>{escape(r)}</td></tr>" for i, (t, _, r) in enumerate(filas, 1))
                      + "</table>" for tema, filas in ESPEC_GEN[pais].items())
    return (bloques + "<h3>Cargas de diseño</h3><table><tr><th>N.º</th><th>Carga</th><th>Norma</th></tr>" + filas_v + "</table>"
            "<p>Grupo de uso: vivienda (supuesto de la memoria). Resumen de pasajes aprobados; el texto literal está en la app. "
            "Lo que la norma no fija lo define el ingeniero.</p>")


def _cuadro_pendientes(p, num):
    """Pendientes y exclusiones del juego en un solo cuadro (revisión 26R10, punto 12): la unión muro-columna y la unidad
    de mampostería que usan los planos, lo que queda para el ingeniero y lo que el juego no incluye."""
    co, h = p["pais"] == "CO", lambda k: num.get(k, "—")
    t = _g(round(float(p["niveles"]["1"]["t"]) * 1000))
    filas = [("Unión muro-columna",
              (f"Estos planos y el 3D usan la unión a ras: la columna se vacía después de alzar el muro y directamente contra él {_r('NSR10-TituloE#E.4.3.1')}. "
               "Dentada y grafil en juntas: opciones no reguladas por el Título E.") if co else
              (f"Estos planos y el 3D usan la unión a ras, que lleva chicotes o mechas de anclaje {_r('E070-2006#11.2')} b); no están dibujados: "
               f"cantidad y separación las define el ingeniero. La dentada (saliente ≤ 5 cm) es la otra opción {_r('E070-2006#11.2')} a)."), h("uniones")),
             ("Unidad de mampostería",
              f"Muros de {t} mm en planos y 3D; las cantidades usan el Bloque N.º 5 Santafé de 115 mm (ficha del fabricante, no norma). "
              + BLOQUE5[p["pais"]][0] + f" {_r(BLOQUE5[p['pais']][1])}", h("cantidades")),
             ("Suelo y cimentación",
              "No hay estudio de suelos: la capacidad del suelo y el estrato portante los identifica ese estudio."
              + ("" if co else " Cimiento y sobrecimiento los define el ingeniero; la profundidad de 0,80 m tiene alcance por confirmar."), h("cimentar"))]
    if p.get("tipo_cubierta", "liviana") == "liviana":
        filas += [("Cubierta", "Conexión de las correas a la viga de cierre y fijación de la teja: no diseñadas, con las fuerzas por apoyo de la "
                   "memoria (ver detalle). Armado de la viga de cierre: supuesto, el de la viga de amarre del piso.", h("cubierta"))]
    tl = _tipo_efectivo(p)[0]
    if tl == "placafacil":
        filas += [("Losa", "PlacaFácil (datos del fabricante, no norma): su apoyo contra la viga de amarre lo define el ingeniero.", h("opciones_losa"))]
    elif not co:
        filas += [("Losa", "Armado del aligerado: lo define el ingeniero.", h("opciones_losa"))]
    filas += [("Contrapiso", "Valores de guía ACI, no norma." if co else "La E.070 no lo regula: lo define el ingeniero.", h("detalles_ld")),
              ("Proceso y control", "Curado, apuntalamiento, ensayos y control de calidad: los define el ingeniero (ver los cuadros de esta hoja).", h("espec_gen")),
              ("Alcance de la revisión",
               "La app revisa los requisitos del Título E; no hace el análisis estructural del Título D." if co else
               "La app hace un pre-chequeo de mínimos de la E.070 y la E.030; no es un diseño (no hay vía empírica, E.070 2.3).", "—"),
              ("Supuestos de la app", f"{len(p.get('supuestos') or [])} supuestos anotados en el proyecto; la lista completa está en la memoria de cálculo.", "—"),
              ("No incluye", "Instalaciones (agua, desagüe, electricidad, gas), escaleras (solo se marca su lugar), acabados, presupuesto "
               "(las cantidades son estimadas), licencia ni firmas.", "—")]
    return ("<h3>Pendientes y exclusiones</h3><table><tr><th>N.º</th><th>Tema</th><th>Qué falta o qué se supuso</th><th>Hoja</th></tr>"
            + "".join(f"<tr><td>{i}</td><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(c)}</td></tr>" for i, (a, b, c) in enumerate(filas, 1))
            + "</table>")


def _cuadro_mamposteria(pais):
    bloques = "".join(f"<h3>{escape(tema)}</h3><table><tr><th>N.º</th><th>Requisito</th><th>Norma</th></tr>"
                      + "".join(f"<tr><td>{i}</td><td>{escape(t)}</td><td>{escape(r)}</td></tr>" for i, (t, _, r) in enumerate(filas, 1))
                      + "</table>" for tema, filas in MAMPOSTERIA[pais].items())
    return bloques + ("<p>Resumen de los pasajes aprobados; el texto literal está en la app. Lo que la norma no fija lo define el "
                      "ingeniero.</p>")


def _elevacion_cuchilla(p, cub, x0, y0, aw, ah):
    """Elevación a escala de la cuchilla más ancha, con los elementos del 3D en su plano: muro y columnas del último piso
    (cortados abajo), viga de amarre, cuchilla de ladrillo, viga de cierre inclinada, correas en sección y teja."""
    pais, meta, els = p["pais"], cub["meta"], cub["elementos"]
    cuch = [e for e in els if e["grupo"] == "cuchilla"]
    if not cuch:
        return [T(x0, y0 + 20, "LA CUBIERTA NO TIENE CUCHILLAS (SIN MURO PERPENDICULAR A LA CUMBRERA)", 2.6, negrita=True)], y0 + 30, None
    ch = max(cuch, key=lambda e: max(s for s, _ in e["forma"]["poligono"]) - min(s for s, _ in e["forma"]["poligono"]))
    f = ch["forma"]
    cl, li = (f["desde"] + f["hasta"]) / 2, 1 if f["eje"] == "y" else 0
    mismo = lambda e: abs(e["forma"]["desde"] - f["desde"]) < 1e-6 and abs(e["forma"]["hasta"] - f["hasta"]) < 1e-6
    cruza = lambda e: e["forma"]["desde"] - 1e-6 <= cl <= e["forma"]["hasta"] + 1e-6
    cierre = [e for e in els if e["grupo"] == "viga_cierre" and mismo(e)]
    correas = [e for e in els if e["grupo"] == "correa" and cruza(e)]
    tejas = [e for e in els if e["grupo"] == "teja" and cruza(e)]
    zt, N = meta["z_alero"], p["pisos"]
    cajas = {g: [(e["forma"]["min"][1 - li], e["forma"]["max"][1 - li], e["forma"]["min"][2], e["forma"]["max"][2])
                 for e in els if e["grupo"] == g and e["piso"] == N and e["forma"]["tipo"] == "caja"
                 and e["forma"]["min"][li] - 1e-6 <= cl <= e["forma"]["max"][li] + 1e-6] for g in ("muro", "columna", "viga", "abertura", "dintel")}
    hv = max((z1 - z0 for *_, z0, z1 in cajas["viga"]), default=0.17)
    z_low = zt - hv - 0.6                                         # se muestran 0,60 m del muro de abajo
    pol_t = [q for e in tejas for q in e["forma"]["poligono"]]
    pc = f["poligono"]
    apice = max(pc, key=lambda q: q[1])[0]
    s0, s1 = min(s for s, _ in pol_t), apice + 0.3                 # media cuchilla: es simétrica; se corta pasado el ápice
    z1 = max(z for _, z in pol_t)
    den = next(d for d in (20, 25, 50, 75, 100, 125) if (s1 - s0) * 1000 / d <= aw and (z1 - z_low) * 1000 / d <= ah)
    k = 1000 / den
    X, Y = (lambda s: x0 + (s - s0) * k), (lambda z: y0 + (z1 - z) * k)
    pg = lambda q, fill, sw=0.35, extra="": (f'<polygon points="{_puntos([(X(s), Y(z)) for s, z in q])}" fill="{fill}" '
                                             f'stroke="#000" stroke-width="{sw}"{extra}/>')
    bx = lambda a, b, za, zb, fill, sw=0.35: R(X(a), Y(zb), (b - a) * k, (zb - za) * k, sw, fill)
    o = [f'<clipPath id="cl-elev"><rect x="{x0 - 12:.2f}" y="{y0 - 6:.2f}" width="{X(s1) - x0 + 12:.2f}" height="{Y(z_low) - y0 + 9:.2f}"/></clipPath>',
         '<g clip-path="url(#cl-elev)">']
    # muro y columnas del último piso, cortados abajo con línea de rotura
    for a, b, za, zb in cajas["muro"]:
        za = max(za, z_low)
        if zb > za:
            o += [bx(a, b, za, zb, "#fff", 0), bx(a, b, za, zb, "url(#ach)", 0), L(X(a), Y(za), X(a), Y(zb), 0.35), L(X(b), Y(za), X(b), Y(zb), 0.35)]
    for a, b, za, zb in cajas["columna"]:
        za = max(za, z_low)
        o += [bx(a, b, za, zb, "#fff", 0), bx(a, b, za, zb, "url(#concreto)", 0), L(X(a), Y(za), X(a), Y(zb), 0.45), L(X(b), Y(za), X(b), Y(zb), 0.45)]
    for a, b, za, zb in cajas["dintel"]:
        o += [bx(a, b, za, zb, "#fff", 0), bx(a, b, za, zb, "url(#concreto)", 0.35)]
    for a, b, za, zb in cajas["abertura"]:                       # puerta o ventana del muro de abajo
        za = max(za, z_low)
        if zb > za:
            o += [bx(a, b, za, zb, "#fff", 0.25), L(X(a), Y(za), X(b), Y(zb), 0.1), L(X(a), Y(zb), X(b), Y(za), 0.1)]
    xs = [v for a, b, *_ in cajas["muro"] + cajas["columna"] for v in (a, b)]
    if xs:
        o.append(_rotura(X(min(xs)), Y(z_low), X(max(xs)), Y(z_low), w=0.25))
    for a, b, za, zb in cajas["viga"]:
        o += [bx(a, b, za, zb, "#fff"), bx(a, b, za, zb, "url(#concreto)", 0.45)]
    # cuchilla de ladrillo: hiladas trabadas recortadas a su contorno
    lad = cub.get("ladrillo") or {"largo": 0.3, "alto": 0.1, "junta": 0.01}
    o += [f'<clipPath id="cl-cuch"><polygon points="{_puntos([(X(s), Y(z)) for s, z in pc])}"/></clipPath>', pg(pc, "#fff"),
          '<g clip-path="url(#cl-cuch)" stroke="#000" stroke-width="0.13">']
    ha, la = lad["alto"] + lad["junta"], lad["largo"] + lad["junta"]
    zc, fila = zt, 0
    ps0, ps1, pz1 = min(s for s, _ in pc), max(s for s, _ in pc), max(z for _, z in pc)
    while zc < pz1:
        o.append(L(X(ps0), Y(zc), X(ps1), Y(zc), 0.13))
        sc_ = ps0 - (la / 2 if fila % 2 else 0)
        while sc_ < ps1:
            o.append(L(X(sc_), Y(zc), X(sc_), Y(min(zc + ha, pz1)), 0.13))
            sc_ += la
        zc, fila = zc + ha, fila + 1
    o += ["</g>", pg(pc, "none", 0.45)]
    for e in cierre:
        o += [pg(e["forma"]["poligono"], "#fff", 0), pg(e["forma"]["poligono"], "url(#concreto)", 0.45)]
    for e in tejas:
        o.append(pg(e["forma"]["poligono"], "#bbb", 0.25))
    for e in correas:
        o.append(pg(e["forma"]["poligono"], "#fff", 0.3))
    o += ["</g>", _rotura(X(s1), Y(z1) - 1, X(s1), Y(z_low) + 1, w=0.25)]      # la otra mitad sigue (simétrica)
    # cotas: media base y alto de la cuchilla; pendiente
    o += [cota_h(X(ps0), X(apice), Y(z_low) + 7, f"{_g(round(apice - ps0, 2))} m (MEDIA BASE)"),
          L(X(ps0), Y(zt), X(ps0), Y(z_low) + 8, 0.13, OCULTA), L(X(apice), Y(pz1), X(apice), Y(z_low) + 8, 0.13, OCULTA),
          cota_v(X(s0) - 4, Y(pz1), Y(zt), f"{_g(round(pz1 - zt, 2))} m"), L(X(s0) - 5, Y(pz1), X(apice), Y(pz1), 0.13, OCULTA),
          L(X(s0) - 5, Y(zt), X(ps0), Y(zt), 0.13, OCULTA)]
    sm = apice
    cv = next((e for e in cierre if min(s for s, _ in e["forma"]["poligono"]) < sm - 0.3), cierre[0] if cierre else None)
    llam = []
    if cv:
        q = cv["forma"]["poligono"]
        sq = (min(s for s, _ in q) + sm) / 2 + 0.2
        zq = max(z for s, z in q if abs(s - max(s_ for s_, _ in q)) < 1e-6) - 0.05 - (sm - sq) * meta["pendiente"]
        llam.append(((X(sq), Y(zq)), ("VIGA DE CIERRE INCLINADA = CINTA DE AMARRE DEL REMATE DE CULATA: ≥ 100 mm DE ALTO, ANCHO = MURO, "
                                      "2 No. 3, ANCLADA EN LOS EXTREMOS CON GANCHO DE 90° (E.4.5, E.6.5.2). DIBUJADA CON LA SECCIÓN Y EL ARMADO DE LA VIGA DE AMARRE "
                                      "(4 No. 3 POR DECISIÓN DEL INGENIERO; CUBRE LAS 2 No. 3). DESPIECE EN SU CAJÓN (VI); COMO RECIBE LAS CORREAS, LO CONFIRMA EL INGENIERO")
                                     if pais == "CO" else
                                     "VIGA SOLERA INCLINADA COMO ARRIOSTRE SUPERIOR (E.070 3.7 Y 29.9); SIN ARRIOSTRE LA ALTURA EFECTIVA ES EL DOBLE "
                                     "(3.6). ARMADO SUPUESTO = EL DE LA SOLERA DEL PISO (DESPIECE VI); SECCIÓN Y ACERO LOS DEFINE EL INGENIERO (29.10)"))
    llam.append(((X(ps0 + (apice - ps0) * 0.55), Y(zt + 0.12)), "CUCHILLA (CULATA) DE LADRILLO SOBRE LA VIGA DE AMARRE; FORMA SEGÚN LA PENDIENTE" +
                 (" (E.6.5.1)" if pais == "CO" else "")))
    correas = [e for e in correas if e["s"] < s1 - 0.1]
    if correas:
        cq = max(correas, key=lambda e: e["s"])
        sq, zq = cq["s"], max(z for _, z in cq["forma"]["poligono"])
        llam.append(((X(sq), Y(zq) + 0.4), "CORREA EN SECCIÓN, ANCLADA A LA VIGA DE CIERRE" + (" (E.5.2.2)" if pais == "CO" else "")
                     + "; PERFIL Y SEPARACIÓN SUPUESTOS: LOS FIJA LA MEMORIA DE LA CUBIERTA"))
    if tejas:
        q = min(tejas, key=lambda e: min(s for s, _ in e["forma"]["poligono"]))["forma"]["poligono"]
        sq = apice - 0.5
        llam.append(((X(sq), Y(max(z for _, z in q) - 0.5 * meta["pendiente"]) + 0.15), "TEJA TERMOACÚSTICA CON ALERO (SUPUESTA)"))
    if cajas["viga"]:
        a, b, za, zb = cajas["viga"][0]
        llam.append(((X(min(b, s1) - 0.3), Y((za + zb) / 2)), "VIGA DE AMARRE DEL ÚLTIMO PISO (VER CUADRO DE COLUMNAS Y DETALLES)"))
    if cajas["columna"]:
        a, b, za, zb = max((c for c in cajas["columna"] if c[0] < s1 - 0.05), key=lambda c: c[1])
        llam.append(((X(b), Y(z_low + 0.3)), "COLUMNA: SUS BARRAS TERMINAN EN GANCHO DE 90° DENTRO DE LA VIGA (E.6.5.2)" if pais == "CO"
                     else "COLUMNA DE CONFINAMIENTO (VER CUADRO DE COLUMNAS)"))
    tr, yb = _llamadas(X(s1) + 10, y0, llam, ancho=30)
    return o + tr, max(yb, Y(z_low) + 12), f"ESCALA 1:{den} · MEDIA CUCHILLA (LA MÁS ANCHA) · PENDIENTE {meta['pendiente'] * 100:.0f} % (SUPUESTA)"


def _cinta_co(x, y, t_mm):
    """Secciones de la cinta de amarre (E.4.5.1) a escala 1:5: (a) de concreto y (b) con pieza en U."""
    sc, d3 = 0.2, float(ESP.DB["No. 3"])
    B, H = t_mm * sc, 100 * sc
    o = _titulo_detalle(x, y, 2, "CINTA DE AMARRE (REMATE DE CULATA)", "ESCALA 1:5 · MEDIDAS EN mm")
    ya = y + 12
    o += [R(x + 4, ya, B, H, 0, "#fff"), R(x + 4, ya, B, H, 0.5, "url(#concreto)")]
    o += [f'<circle cx="{x + 4 + B * f:.2f}" cy="{ya + H / 2:.2f}" r="{d3 / 2 * sc:.2f}" fill="#000"/>' for f in (0.3, 0.7)]
    o += [cota_h(x + 4, x + 4 + B, ya + H + 4, f"t = {_g(float(t_mm))}"), cota_v(x + 1, ya, ya + H, "≥ 100"),
          T(x + 4, ya - 2, "(a) DE CONCRETO", TMIN, negrita=True)]
    xb = x + 4 + B + 16
    pared, Hb = 25 * sc, 160 * sc                                   # pieza en U: medidas ilustrativas, sin cota
    o += [T(xb, ya - 2, "(b) PIEZA EN U", TMIN, negrita=True),
          R(xb, ya, B, Hb, 0, "#fff"), R(xb + pared, ya, B - 2 * pared, Hb - pared, 0, "url(#concreto)"),
          f'<path d="M{xb:.2f},{ya:.2f} L{xb:.2f},{ya + Hb:.2f} L{xb + B:.2f},{ya + Hb:.2f} L{xb + B:.2f},{ya:.2f} '
          f'L{xb + B - pared:.2f},{ya:.2f} L{xb + B - pared:.2f},{ya + Hb - pared:.2f} L{xb + pared:.2f},{ya + Hb - pared:.2f} '
          f'L{xb + pared:.2f},{ya:.2f} Z" fill="#e8e8e8" stroke="#000" stroke-width="0.4"/>']
    o += [f'<circle cx="{xb + B * f:.2f}" cy="{ya + Hb - pared - 3:.2f}" r="{d3 / 2 * sc:.2f}" fill="#000"/>' for f in (0.38, 0.62)]
    yt = ya + max(H, Hb) + 10
    o += [Tn(x + 4, yt, _envuelve("2 No. 3 COMO MÍNIMO; REFUERZO TRANSVERSAL: EL NECESARIO PARA MANTENER LAS BARRAS EN SU SITIO "
                                  "(E.4.5.1).", 30), TMIN),
          Tn(xb, yt, _envuelve("2 No. 3 O 1 No. 4 E INYECCIÓN DE MORTERO DE 7,5 MPa O MÁS (E.4.5.1). PAREDES DE LA PIEZA: ILUSTRATIVAS.", 30), TMIN),
          Tn(x + 4, yt + 16, _envuelve("ANCHO IGUAL AL ESPESOR DEL MURO QUE REMATA; TRABAJA MONOLÍTICA CON ÉL Y SUS BARRAS SE ANCLAN EN LOS "
                                       "EXTREMOS (E.4.5.2) CON GANCHO DE 90° (E.6.5.2).", 64), TMIN)]
    return o, yt + 26


def _junta(x, y, pais, num):
    """Aparejo trabado (ilustrativo) y junta ampliada: en Perú con las cifras de 10.2; en Colombia sin cifra (el Título E no la fija)."""
    o = _titulo_detalle(x, y, num, "APAREJO Y JUNTA DE PEGA", "APAREJO SIN ESCALA · JUNTA AMPLIADA")
    la, ha, j = 14.0, 4.6, 0.6                                      # ladrillo y junta del dibujo (ilustrativos)
    ya, ancho, hil = y + 8, 4 * (la + j), 6
    o.append(R(x, ya, ancho, hil * (ha + j), 0, "#cfcfcf"))
    for i in range(hil):
        yy, d = ya + i * (ha + j), (la + j) / 2 if i % 2 else 0
        xx = x - d
        while xx < x + ancho:
            a, b = max(xx, x), min(xx + la, x + ancho)
            if b - a > 0.5:
                o.append(R(a, yy + j / 2, b - a, ha, 0.25, "#fff"))
            xx += la + j
    o += [_rotura(x + ancho, ya, x + ancho, ya + hil * (ha + j), w=0.2), _rotura(x, ya + hil * (ha + j), x + ancho, ya + hil * (ha + j), w=0.2),
          Tn(x, ya + hil * (ha + j) + 6, _envuelve("HILADAS TRABADAS (JUNTAS VERTICALES ALTERNADAS)" +
             (": SOGA, CABEZA O AMERICANO (E.070 10.8)." if pais == "PE" else ": PATRÓN DE COLOCACIÓN (E.6.3.1)."), 56), TMIN)]
    # junta ampliada: dos hiladas y la junta horizontal entre ellas
    xj, yj, w, hj, hl = x + ancho + 14, ya + 2, 30.0, 4.0, 10.0
    o += [R(xj, yj, w, hl, 0.4, "#fff"), R(xj, yj + hl, w, hj, 0, "#cfcfcf"), R(xj, yj + hl, w, hj, 0, "url(#relleno)"),
          R(xj, yj + hl + hj, w, hl, 0.4, "#fff"), L(xj, yj + hl, xj + w, yj + hl, 0.4), L(xj, yj + hl + hj, xj + w, yj + hl + hj, 0.4),
          _rotura(xj, yj, xj, yj + 2 * hl + hj, w=0.2), _rotura(xj + w, yj, xj + w, yj + 2 * hl + hj, w=0.2),
          T(xj + 2, yj + 6, "UNIDAD", TMIN), T(xj + 2, yj + hl + hj + 6, "UNIDAD", TMIN),
          cota_v(xj + w + 5, yj + hl, yj + hl + hj, ""), T(xj + w + 8, yj + hl + hj / 2 + 0.8, "10 A 15 mm" if pais == "PE" else "e", TMIN),
          L(xj + w, yj + hl, xj + w + 6, yj + hl, 0.13), L(xj + w, yj + hl + hj, xj + w + 6, yj + hl + hj, 0.13)]
    txt = (["JUNTA LLENA DE MORTERO, 10 mm MÍNIMO Y 15 mm MÁXIMO", "(O 2 × TOLERANCIA + 4 mm, LO MAYOR) (E.070 10.2).",
            "CON REFUERZO HORIZONTAL: ≥ 6 mm + db (10.2)."] if pais == "PE" else
           ["e = ESPESOR DE JUNTA: EL TÍTULO E NO LO FIJA;", "LO INDICA EL INGENIERO.", "MORTERO DE 7,5 MPa O MÁS (E.3.3.1)."])
    o.append(Tn(xj, yj + 2 * hl + hj + 5, txt, TMIN))
    return o


def _mamposteria(p, cub):
    pais, t_mm = p["pais"], round(float(p["niveles"]["1"]["t"]) * 1000)
    o = _titulo_detalle(18, 22, 1, "ELEVACIÓN DE CUCHILLA (CULATA) Y APOYO DE LA CUBIERTA", "")
    if cub:
        tr, yb, sub = _elevacion_cuchilla(p, cub, 24, 32, 160, 70)
        o += tr + [T(26, 25.4, sub or "CUBIERTA DEL 3D (SUPUESTA)", 1.8)]
    else:
        o += [T(26, 34, "TECHO DE LOSA: NO HAY CUCHILLAS NI CORREAS.", 2.6, negrita=True)]
        yb = 45
    y2 = max(yb + 10, 150)
    if pais == "CO":
        tr, _ = _cinta_co(18, y2, t_mm)
        o += tr + _junta(130, y2, pais, 3)
    else:
        o += _junta(18, y2, pais, 2)
    return o + [_fo(262, 16, 144, 216, _cuadro_mamposteria(pais), 0.12)]


# ---------------------------------------------------------------- opciones de losa: maciza, aligerada, prefabricada
# Tablas de los pasajes aprobados, tal como están impresas. Colombia: (luz máxima de la fila m, espesor mm, ...).
MACIZA_CO = ((2.0, 80, "1 No. 4 a 300 mm", "1 No. 2 a 200 mm"), (2.5, 100, "1 No. 4 a 300 mm", "1 No. 2 a 150 mm"),
             (3.0, 120, "1 No. 4 a 250 mm", "1 No. 3 a 250 mm"), (3.5, 150, "1 No. 4 a 250 mm", "1 No. 3 a 200 mm"),
             (4.0, 180, "1 No. 4 a 200 mm", "1 No. 2 a 150 mm, arriba y abajo"))           # Tabla E.5.1-2
ALIG_CO = ((2.5, 150, "1 No. 4", "", "1 No. 4", "", "No. 2 a 80 mm"), (3.5, 200, "1 No. 4", "", "1 No. 4", "", "No. 2 a 80 mm"),
           (4.5, 280, "1 No. 4", "1 No. 3", "1 No. 4", "1 No. 3", "No. 2 a 120 mm"),
           (5.5, 350, "1 No. 4", "1 No. 3", "1 No. 4", "1 No. 3", "No. 2 a 150 mm"))       # Tabla E.5.1-3
ALIG_PE = ((170, Fraction(28, 10)), (200, Fraction(3)), (250, Fraction(35, 10)), (300, Fraction(42, 10)))   # E.020 Anexo 1, kPa
KN_CONCRETO_ARMADO = 24                    # E.020 Anexo 1: concreto simple de grava 23,0 + 1,0 por armado (kN/m³)


# PlacaFácil Santafé (Ladrillera Santafé, manual de febrero de 2026 y ficha FT-BLQLN de 2026): DATO DEL FABRICANTE, no norma;
# no está en el corpus ni aprobado por Sergio. Páginas del manual entre paréntesis.
PLACAFACIL = {"fuente": "MANUAL PLACAFÁCIL SANTAFÉ, FEB. 2026", "sep_mm": 890, "luz_max": 3.80, "luz_sin_puntal": 2.30,
              "apoyo_mm": (15, 25), "perfil": {"h": 90, "b": 85, "aleta": 25, "abertura": 20, "pestana": 15, "e": 1.5},
              "bloquelon": {"largo": 800, "ancho": 228, "alto": 77}, "torta_mm": (40, 60), "concreto_mpa": 21,
              "malla": {40: "4,0 mm a 150 mm", 45: "4,0 mm a 150 mm", 50: "4,5 mm a 150 mm", 55: "4,5 mm a 150 mm", 60: "5,0 mm a 150 mm"},
              "peso_kg_m2": 166, "muros_max_kg_m2": 300}
# Carga viva admisible (kgf/m²) con torta de 4 cm (p. 12). Columnas: acabado pesado (mortero 5,5 cm) con muros divisorios de
# 300 / 200 / 0 kgf/m²; acabado liviano (alistado 1,7 cm) con muros de 300 / 200 / 0. None = no aplica (N/A).
PF_CARGA = {2.0: (1021.1, 1096.1, 1246.1, 1081.1, 1156.1, 1306.1), 2.1: (888.4, 963.4, 1113.4, 948.4, 1023.4, 1173.4),
            2.2: (772.5, 847.5, 997.5, 832.5, 907.5, 1057.5), 2.3: (670.7, 745.7, 895.7, 730.7, 805.7, 955.7),
            2.4: (580.7, 655.7, 805.7, 640.7, 715.7, 865.7), 2.5: (501.0, 576.0, 726.0, 561.0, 636.0, 786.0),
            2.6: (429.8, 504.8, 654.8, 489.8, 564.8, 714.8),
            # 2,70 m: «466,2» tal cual en el manual; la serie daría unos 366 (probable errata del fabricante).
            2.7: (466.2, 441.2, 591.2, 426.2, 501.2, 651.2),
            2.8: (308.9, 383.9, 533.9, 368.9, 443.9, 593.9), 2.9: (257.3, 332.3, 482.3, 317.3, 392.3, 542.3),
            3.0: (210.6, 285.6, 435.6, 270.6, 345.6, 495.6), 3.1: (None, 243.2, 393.2, 228.2, 303.2, 453.2),
            3.2: (None, 204.5, 354.5, 189.5, 264.5, 414.5), 3.3: (None, None, 319.3, None, 229.3, 379.3),
            3.4: (None, None, 287.0, None, 197.0, 347.0), 3.5: (None, None, 257.3, None, None, 317.3),
            3.6: (None, None, 229.7, None, None, 289.7), 3.7: (None, None, 203.9, None, None, 263.9),
            3.8: (None, None, 180.0, None, None, 240.0), 3.9: (None, None, None, None, None, 218.0),
            4.0: (None, None, None, None, None, 197.6)}


def pf_carga(luz):
    """Fila de la tabla del fabricante para la luz (redondeada hacia arriba a 0,10 m). None si pasa de 4,00 m."""
    k = math.ceil(round(luz * 10, 6)) / 10
    return PF_CARGA.get(max(2.0, k))


def _opcion_placafacil(luz, t_mm):
    pf, fila = PLACAFACIL, pf_carga(luz)
    n = lambda v: "no aplica" if v is None else f"{v:.0f}"
    aplica = luz <= pf["luz_max"] + 1e-9 and t_mm >= 120
    filas = [
        (f"Luz entre apoyos de 3,80 m como máximo (la de la casa: {_g(luz)} m" +
         ("; MAYOR: divida el paño con una viga intermedia)." if luz > pf["luz_max"] + 1e-9 else ").") +
         " Apuntalar si pasa de 2,30 m.", None, "FABRICANTE P. 4, 6 Y 28"),
        (("Carga viva admisible para esta luz (kgf/m²), acabado pesado con muros divisorios de 300 / 200 / 0: "
          f"{n(fila[0])} / {n(fila[1])} / {n(fila[2])}; acabado liviano: {n(fila[3])} / {n(fila[4])} / {n(fila[5])}. "
          "La compara el ingeniero con la carga de diseño." +
          (" OJO: el 466,2 está tal cual en el manual; la serie da unos 366: probable errata del fabricante, confírmela con "
           "Ladrillera Santafé." if fila is PF_CARGA[2.7] else "")) if fila else "Luz fuera de la tabla de carga del fabricante.",
         None, "FABRICANTE P. 12"),
        ("Perfiles a 0,89 m entre ejes. Apoyo en el muro: el fabricante dice de 15 a 25 mm, pero la norma pide 20 mm o más: "
         "use de 20 a 25 mm.", "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.2 (c) Y FABRICANTE P. 6"),
        (f"Muro de 120 mm reales como mínimo (proyecto: {t_mm} mm" + ("" if t_mm >= 120 else "; NO CUMPLE") + ").",
         "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.2 (c)"),
        ("Torta de concreto de 4 a 6 cm, de 21 MPa (3000 psi), agregado de ½\" como máximo, con malla electrosoldada de 4 mm "
         "a 150 mm (para 4 cm); la norma pide 25 mm o más, 7,5 MPa o más y refuerzo transversal: la torta del fabricante lo cumple.",
         "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.2 (c) Y FABRICANTE P. 5, 7 Y 12"),
        ("Vigas de borde en todo el perímetro y en cada apoyo; la placa se une a las vigas que rodean la vivienda. El concreto "
         "debe llenar el perfil y bajo sus aletas.", "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.3.1 Y FABRICANTE P. 7 Y 17"),
        ("Puntales: el fabricante permite retirarlos un día después de fundir; la norma pide mantenerlos hasta que losa y muro "
         "trabajen juntos: lo decide el ingeniero.", "NSR10-TituloE#E.5.1.1-E.5.1.3", "E.5.1.2 (c) Y FABRICANTE P. 6"),
        ("Perfiles enteros: sin soldar, empalmar ni remachar; perforaciones solo en los tercios extremos, de ¾\" como máximo. "
         "Muros divisorios sobre la placa: hasta 300 kgf/m². Peso propio: 166 kgf/m² sin vigas.", None, "FABRICANTE P. 13, 18 Y 21"),
    ]
    return {"aplica": aplica, "h_mm": None, "filas": filas}


def _corte_placafacil(x, y, p, ol, num):
    """Corte transversal a los perfiles de la PlacaFácil (escala 1:10): perfil, bloquelón apoyado en las aletas, torta y malla."""
    pf, sc = PLACAFACIL, 0.1
    pr, bq = pf["perfil"], pf["bloquelon"]
    sep, tor, e = pf["sep_mm"], pf["torta_mm"][0], pf["perfil"]["e"]
    zt = e + bq["alto"]                                               # cara superior del bloquelón
    zs = zt + tor                                                     # cara superior de la torta
    u0, u1 = -260.0, sep + 260.0
    X, Y = (lambda u: x + 6 + (u - u0) * sc), (lambda z: y + 12 + (zs - z) * sc)
    o = _titulo_detalle(x, y, num, "PLACAFÁCIL: CORTE TRANSVERSAL A LOS PERFILES", "ESCALA 1:10 · MEDIDAS EN mm · DATOS DEL FABRICANTE"
                        + ("" if ol["opciones"]["placafacil"]["aplica"] else " · NO SIRVE TAL CUAL PARA ESTA LUZ"))
    o += [f'<clipPath id="cl-pf"><rect x="{X(u0):.2f}" y="{Y(zs) - 1:.2f}" width="{(u1 - u0) * sc:.2f}" height="{zs * sc + 3:.2f}"/></clipPath>',
          '<g clip-path="url(#cl-pf)">',
          R(X(u0), Y(zs), (u1 - u0) * sc, (zs - zt) * sc, 0, "#fff"), R(X(u0), Y(zs), (u1 - u0) * sc, (zs - zt) * sc, 0, "url(#concreto)")]
    ejes = [0.0, float(sep)]
    # bloquelón entre perfiles: 800 mm, centrado en el vano; se apoya ~22 mm en cada aleta
    for a in (-sep / 2 - bq["largo"] / 2 + 0.0, sep / 2 - bq["largo"] / 2, 1.5 * sep - bq["largo"] / 2):
        b = a + bq["largo"]
        o += [R(X(a), Y(zt), bq["largo"] * sc, bq["alto"] * sc, 0.3, "#c97850"),
              R(X(a) + 0.4, Y(zt) + 1.1, bq["largo"] * sc - 0.8, bq["alto"] * sc - 2.2, 0.15, "#fff")]   # celda hueca
    for c in ejes:                                                    # perfil: aletas abajo, almas, pestañas arriba
        h, bb, al, ab, g = pr["h"], pr["b"], pr["aleta"], pr["abertura"], pr["pestana"]
        pts = [(c - bb / 2 - al, 0), (c - bb / 2, 0), (c - bb / 2, h), (c - ab / 2, h), (c - ab / 2, h - g)]
        pts2 = [(c + ab / 2, h - g), (c + ab / 2, h), (c + bb / 2, h), (c + bb / 2, 0), (c + bb / 2 + al, 0)]
        o += [R(X(c - bb / 2), Y(h), bb * sc, h * sc, 0, "#fff"), R(X(c - bb / 2), Y(h), bb * sc, h * sc, 0, "url(#concreto)"),
              f'<polyline points="{_puntos([(X(u), Y(z)) for u, z in pts])}" fill="none" stroke="#000" stroke-width="0.4"/>',
              f'<polyline points="{_puntos([(X(u), Y(z)) for u, z in pts2])}" fill="none" stroke="#000" stroke-width="0.4"/>',
              L(X(c - bb / 2), Y(0), X(c + bb / 2), Y(0), 0.4)]                       # fondo cerrado del perfil
    zm = (max(pr["h"], zt) + zs) / 2                                  # malla a media altura de la torta sobre el perfil
    o += [L(X(u0), Y(zm), X(u1), Y(zm), 0.25, OCULTA)] + \
         [f'<circle cx="{X(u):.2f}" cy="{Y(zm) - 0.45:.2f}" r="0.3" fill="#000"/>' for u in range(int(u0) + 40, int(u1), 150)]
    o += ["</g>", L(X(u0), Y(zs), X(u1), Y(zs), 0.45), _rotura(X(u0), Y(zs), X(u0), Y(0)), _rotura(X(u1), Y(zs), X(u1), Y(0)),
          cota_v(X(u1) + 6, Y(zs), Y(zt), _g(float(tor))), L(X(u1) + 1, Y(zs), X(u1) + 7, Y(zs), 0.13), L(X(u1) + 1, Y(zt), X(u1) + 7, Y(zt), 0.13),
          cota_v(X(u1) + 6, Y(zt), Y(0), _g(float(bq["alto"]))), L(X(u1) + 1, Y(0), X(u1) + 7, Y(0), 0.13),
          cota_h(X(0), X(sep), Y(0) + 8, f"{sep} ENTRE EJES"), L(X(0), Y(0), X(0), Y(0) + 9, 0.13, EJE), L(X(sep), Y(0), X(sep), Y(0) + 9, 0.13, EJE)]
    llam = [((X(sep * 0.75), Y(zs - 8)), "TORTA DE CONCRETO 21 MPa, 40 A 60 mm (FABRICANTE); NORMA: ≥ 25 mm Y ≥ 7,5 MPa (E.5.1.2 c)"),
            ((X(sep * 0.3), Y(zm)), "MALLA ELECTROSOLDADA 4 mm A 150 mm × 150 mm (TORTA DE 4 cm), ENCIMA DE LAS INSTALACIONES"),
            ((X(sep), Y(pr["h"] * 0.5)), f"PERFIL ENTREPISO {pr['h']} mm, ACERO DE {pr['e']} mm; EL CONCRETO LO LLENA (SECCIÓN COMPUESTA)".replace(".", ",", 1)),
            ((X(sep / 2), Y(zt - 30)), "BLOQUELÓN 800 × 228 × 77 mm APOYADO EN LAS ALETAS DEL PERFIL (FORMALETA PERDIDA)")]
    tr, yb = _llamadas(X(u1) + 16, y + 6, llam, ancho=38)
    return o + tr, max(yb, Y(0) + 14)


def luz_losa(p):
    """Luz que gobierna: la mayor luz corta (a ejes) de los paños de losa de todos los niveles. (luz m, nivel, P-k) o None."""
    mejor = None
    for n in _niveles_losa(p):
        for k, q in enumerate(panos_losa(p, n), 1):
            x0, y0, x1, y1 = q["rect"]
            c = min(x1 - x0, y1 - y0)
            if not mejor or c > mejor[0] + 1e-9:
                mejor = (round(c, 3), n, k)
    return mejor


def _fila(tabla, luz):
    """Primera fila cuya luz máxima alcanza (entre filas se toma la siguiente: lado seguro)."""
    return next((f for f in tabla if luz <= f[0] + 1e-9), None)


def opciones_losa(p):
    """Mínimos de cada opción de losa para la luz de la casa, cada cifra con su pasaje aprobado. None si no hay losa."""
    lz = luz_losa(p)
    if not lz:
        return None
    luz, pais, t_mm = lz[0], p["pais"], round(float(p["niveles"]["1"]["t"]) * 1000)
    L_mm, la = luz * 1000, (p["losa_aligerada"] if isinstance(p.get("losa_aligerada"), dict) else {})
    up = lambda v, k=10: int(math.ceil(v / k - 1e-9) * k)
    op = {}
    if pais == "CO":
        f = _fila(MACIZA_CO, luz)
        h = max(f[1], up(L_mm / 20, 1)) if f else None
        op["maciza"] = {"aplica": bool(f), "h_mm": h, "filas": [
            (f"Espesor mínimo: {f[1]} mm por la Tabla E.5.1-2 y L/20 = {L_mm / 20:.0f} mm por la Tabla E.5.1-1 (apoyo simple): "
             f"rige {h} mm." if f else "Luz de más de 4,0 m: losa maciza no recomendable; se diseña por el Título C.",
             "NSR10-TituloE#E.5.1.4", "E.5.1.4 Y E.5.1.3"),
            *([(f"Refuerzo mínimo: principal {f[2]} en la luz corta; secundario {f[3]}.", "NSR10-TituloE#E.5.1.4", "TABLA E.5.1-2")] if f else []),
            ("Al menos dos muros de apoyo opuestos; con cuatro lados, la dirección principal es la corta. Solo grupo de uso I.",
             "NSR10-TituloE#E.5.1.4", "E.5.1.4"),
            ("Recubrimiento de las barras: 20 mm (losas no expuestas).", "NSR10-TituloC#C.7.7.1", "C.7.7.1 (c)")]}
        f = _fila(ALIG_CO, luz)
        h = max(f[1], up(L_mm / 16, 1)) if f else None
        bv, sv = la.get("vigueta_mm"), la.get("separacion_mm")
        op["aligerada"] = {"aplica": bool(f), "h_mm": h, "bv": max(80, bv or 80), "sv": min(600, sv or 600), "filas": [
            (f"Espesor total mínimo: {f[1]} mm por la Tabla E.5.1-3 y L/16 = {L_mm / 16:.0f} mm por la Tabla E.5.1-1: rige {h} mm."
             if f else "Luz de más de 5,5 m: fuera de la Tabla E.5.1-3; se diseña por el Título C.", "NSR10-TituloE#E.5.1.5", "E.5.1.5.2"),
            *([("Vigueta: inferior continuo " + f[2] + (f" + {f[3]} en el centro" if f[3] else "") + "; superior continuo " + f[4]
                + (f" + {f[5]} en apoyos internos" if f[5] else "") + f"; estribos {f[6]}.", "NSR10-TituloE#E.5.1.5", "TABLA E.5.1-3")] if f else []),
            ("Viguetas de 80 mm de ancho o más, a 600 mm entre ejes como máximo" +
             (f" (proyecto: {bv} mm a {sv} mm" + ("; NO CUMPLE" if (bv or 80) < 80 or (sv or 0) > 600 else "") + ")." if bv or sv else "."),
             "NSR10-TituloE#E.5.1.5", "E.5.1.5.1.4"),
            ("Placa superior de 50 mm, monolítica, con No. 2 a 300 mm en las dos direcciones (o malla equivalente).",
             "NSR10-TituloE#E.5.1.5", "E.5.1.5.1.3"),
            ("Torta inferior de mortero 1:3, de 20 a 30 mm, con alambrón a 300 mm en las dos direcciones o malla de gallinero de 25 mm.",
             "NSR10-TituloE#E.5.1.5", "E.5.1.5.1.1"),
            ("La tabla vale solo para muros y acabados de hasta 1 kN/m² y carga viva de 1,8 kN/m²; si no, Título C.",
             "NSR10-TituloE#E.5.1.5", "E.5.1.5.2.1")]}
        op["placafacil"] = _opcion_placafacil(luz, t_mm)
    else:
        import metodos as MET
        hm = float(MET.e060_espesor_minimo(round(L_mm), "maciza", "simple")["valor"])
        hn = float(MET.e060_espesor_minimo(round(L_mm), "nervada", "simple")["valor"])
        h = up(hm)
        op["maciza"] = {"aplica": True, "h_mm": h, "filas": [
            (f"Espesor mínimo sin calcular deflexiones: ℓ/20 = {hm:.0f} mm (apoyo simple, lado seguro); se dibuja con {h} mm.",
             "E060-2009#9.6.2.1-Tabla9.1", "E.060 TABLA 9.1"),
            (f"Peso propio: {h / 1000 * KN_CONCRETO_ARMADO:.2f} kPa (concreto armado de 24 kN/m³).".replace(".", ",", 1), "E020-2006#Anexo1", "E.020 ANEXO 1"),
            ("Acero: lo define el ingeniero. Recubrimiento de las barras: 20 mm (losas no expuestas).", "E060-2009#7.7.1", "E.060 7.7.1 (c)")]}
        f = next((q for q in ALIG_PE if q[0] >= hn - 1e-9), None)
        op["aligerada"] = {"aplica": bool(f), "h_mm": f[0] if f else None, "bv": 100, "sv": 400, "filas": [
            (f"Espesor mínimo: ℓ/16 = {hn:.0f} mm (losa nervada, apoyo simple)" + (f"; espesor comercial: {f[0]} mm." if f else
             "; más de 300 mm: lo diseña el ingeniero."), "E060-2009#9.6.2.1-Tabla9.1", "E.060 TABLA 9.1"),
            *([(f"Vigueta de 0,10 m a 0,40 m entre ejes y losa superior de 0,05 m: peso propio {str(float(f[1])).replace('.', ',')} kPa.",
                "E020-2006#Anexo1", "E.020 ANEXO 1")] if f else []),
            ("Acero de viguetas y de temperatura: lo define el ingeniero. Recubrimiento: 20 mm.", "E060-2009#7.7.1", "E.060 7.7.1 (c)")]}
        op["prefabricada"] = {"aplica": True, "h_mm": None, "filas": [
            ("Conexiones que formen de manera permanente un diafragma rígido y conectado a todos los muros.", "E070-2006#14.1-14.6",
             "E.070 14.5 Y 14.3"),
            ("Piezas, luces, acero y apuntalamiento: los da el fabricante; los revisa el ingeniero.", None, "—")]}
        comun = [("Se prefieren losas macizas o aligeradas armadas en dos direcciones; en una dirección solo si el esfuerzo axial "
                  "de los muros no pasa el límite de 19.1 b (lo verifica el ingeniero). Si la losa soporta tabiques que se pueden "
                  "dañar, el espesor lo calcula el ingeniero.", "E070-2006#14.1-14.6", "E.070 14.4 Y E.060 9.6.2.1")]
        hp = (p.get("losa") or {}).get("h_mm")
        for k in ("maciza", "aligerada"):
            if hp and op[k]["h_mm"] and float(hp) < op[k]["h_mm"]:
                op[k]["filas"].insert(1, (f"Su proyecto declara {hp} mm: MENOR que este mínimo; súbalo o que el ingeniero calcule "
                                          "las deflexiones.", "E060-2009#9.6.2.1-Tabla9.1", "E.060 9.6.2.1"))
            op[k]["filas"] += comun
    proyecto, sup = _tipo_efectivo(p)            # el mismo tipo en planta, detalles, 3D, cantidades y memoria
    if proyecto == "placafacil" and "placafacil" not in op:
        proyecto = "prefabricada"
    return {"luz": luz, "nivel": lz[1], "pano": lz[2], "opciones": op, "del_proyecto": proyecto, "supuesto": sup}


def _cuadro_losas(pais, ol):
    nom = {"maciza": "Losa maciza", "aligerada": "Losa aligerada", "prefabricada": "Losa con viguetas prefabricadas",
           "placafacil": "PlacaFácil (perfil metálico y bloquelón): la más usada"}
    out = []
    for k in ol["opciones"]:
        o = ol["opciones"][k]
        marca = ((" — SOLUCIÓN REPRESENTADA EN ESTE PROYECTO" + (" (supuesta: su proyecto no la declara)" if ol.get("supuesto") else ""))
                 if ol["del_proyecto"] == k else " — alternativa no seleccionada")
        estado = "" if o["aplica"] else " — no sirve para esta luz o muro"
        out.append(f"<h3>{nom[k]}{marca}{estado}</h3><table><tr><th>N.º</th><th>Requisito</th><th>Norma</th></tr>"
                   + "".join(f"<tr><td>{i}</td><td>{escape(t)}</td><td>{escape(r)}</td></tr>" for i, (t, _, r) in enumerate(o["filas"], 1))
                   + "</table>")
    return "".join(out) + ("<p>Resumen de los pasajes aprobados. Cifras para la luz que gobierna la casa; lo que la norma no fija "
                           "lo define el ingeniero." + (" Filas «FABRICANTE»: manual PlacaFácil Santafé (feb. 2026) y ficha "
                           "del bloquelón; son datos comerciales, no norma.</p>" if pais == "CO" else "</p>"))


def _barras_linea(x0, x1, y, d, w=0.3):
    return L(x0, y, x1, y, max(w, d))


def _corte_maciza(x, y, p, ol, e):
    """Corte de la losa maciza en su apoyo sobre el muro, a lo largo de la luz principal. 1:10."""
    pais, sc = p["pais"], 0.1
    o_ = ol["opciones"]["maciza"]
    h = float(o_["h_mm"] or 180)
    t = float(p["niveles"]["1"]["t"]) * 1000
    hv = max(h, float(_item(e, "viga_de_amarre", "altura mínima")["valor"]) if e and pais == "CO" else
             float(_item(e, "solera", "peralte mínimo")["valor"]) if e else h)
    largo, muro = 1000.0, 250.0
    X, Y = (lambda u: x + 6 + u * sc), (lambda z: y + 10 + (hv - z) * sc)     # z = 0 en el fondo de la viga
    o = _titulo_detalle(x, y, 1, "LOSA MACIZA: CORTE EN EL APOYO", "ESCALA 1:10 · MEDIDAS EN mm"
                        + ("" if o_["aplica"] else " · NO SIRVE PARA ESTA LUZ"))
    o += [R(X(0), Y(0), t * sc, muro * sc, 0, "#fff"), R(X(0), Y(0), t * sc, muro * sc, 0, "url(#ach)"),
          L(X(0), Y(0), X(0), Y(-muro), 0.45), L(X(t), Y(0), X(t), Y(-muro), 0.45), _rotura(X(0), Y(-muro), X(t), Y(-muro)),
          # viga de amarre y losa, monolíticas
          f'<polygon points="{_puntos([(X(0), Y(0)), (X(t), Y(0)), (X(t), Y(hv - h)), (X(largo), Y(hv - h)), (X(largo), Y(hv)), (X(0), Y(hv))])}" '
          'fill="#fff" stroke="none"/>',
          f'<polygon points="{_puntos([(X(0), Y(0)), (X(t), Y(0)), (X(t), Y(hv - h)), (X(largo), Y(hv - h)), (X(largo), Y(hv)), (X(0), Y(hv))])}" '
          'fill="url(#concreto)" stroke="none"/>',
          f'<polyline points="{_puntos([(X(largo), Y(hv - h)), (X(t), Y(hv - h)), (X(t), Y(0)), (X(0), Y(0)), (X(0), Y(hv)), (X(largo), Y(hv))])}" '
          'fill="none" stroke="#000" stroke-width="0.45"/>',
          _rotura(X(largo), Y(hv), X(largo), Y(hv - h))]
    # acero: principal abajo a lo largo de la luz, con gancho dentro de la viga; secundario en puntos
    rec = 20
    yb = hv - h + rec + 6
    o.append(f'<polyline points="{_puntos([(X(largo + 10), Y(yb)), (X(rec + 10), Y(yb)), (X(rec + 10), Y(yb + min(h, hv) * 0.6))])}" '
             'fill="none" stroke="#000" stroke-width="0.6"/>')
    sec = 200 if pais != "CO" else int(re.search(r"a (\d+)", (_fila(MACIZA_CO, ol["luz"]) or MACIZA_CO[-1])[3])[1])
    o += [f'<circle cx="{X(u):.2f}" cy="{Y(yb + 9):.2f}" r="0.5" fill="#000"/>' for u in range(int(t + 100), int(largo), sec)]
    if pais == "CO" and "arriba" in (_fila(MACIZA_CO, ol["luz"]) or ("", "", "", ""))[3]:
        o += [f'<circle cx="{X(u):.2f}" cy="{Y(hv - rec - 6):.2f}" r="0.5" fill="#000"/>' for u in range(int(t + 100), int(largo), sec)]
    o += [cota_v(X(largo) + 5, Y(hv), Y(hv - h), _g(h)), L(X(largo) + 1, Y(hv - h), X(largo) + 6, Y(hv - h), 0.13),
          L(X(largo) + 1, Y(hv), X(largo) + 6, Y(hv), 0.13), cota_h(X(0), X(t), Y(-muro) + 5, _g(t))]
    f = _fila(MACIZA_CO, ol["luz"]) if pais == "CO" else None
    llam = [((X(largo * 0.7), Y(yb)), ("PRINCIPAL " + f[2].upper() + " EN LA LUZ CORTA, ANCLADO EN LA VIGA" if f else
                                        "ACERO PRINCIPAL EN LA LUZ CORTA: LO DEFINE EL INGENIERO (ILUSTRATIVO)") + "; RECUBRIMIENTO 20 mm"),
            ((X(largo * 0.55), Y(yb + 9)), "SECUNDARIO " + f[3].upper() if f else "ACERO SECUNDARIO: LO DEFINE EL INGENIERO"),
            ((X(t / 2), Y(hv * 0.5)), "VIGA DE AMARRE MONOLÍTICA CON LA LOSA (VER DETALLES)" if pais == "CO" else "SOLERA MONOLÍTICA CON LA LOSA (VER DETALLES)"),
            ((X(t / 2), Y(-muro * 0.6)), "MURO DE CARGA")]
    tr, yb2 = _llamadas(X(largo) + 16, y + 6, llam, ancho=38)
    return o + tr, max(yb2, Y(-muro) + 10)


def _corte_aligerada(x, y, p, ol, num):
    """Corte transversal a las viguetas (dos módulos). CO: torta inferior, aligerante, viguetas y placa. PE: ladrillo de techo."""
    pais, sc = p["pais"], 0.1
    o_ = ol["opciones"]["aligerada"]
    h, bv, sv = float(o_["h_mm"] or 350), float(o_["bv"]), float(o_["sv"])
    placa, torta = 50.0, (25.0 if pais == "CO" else 0.0)
    W = 2 * sv
    X, Y = (lambda u: x + 6 + u * sc), (lambda z: y + 10 + (h - z) * sc)
    o = _titulo_detalle(x, y, num, "LOSA ALIGERADA: CORTE TRANSVERSAL A LAS VIGUETAS", "ESCALA 1:10 · MEDIDAS EN mm"
                        + ("" if o_["aplica"] else " · NO SIRVE PARA ESTA LUZ"))
    cv = [sv / 2, 3 * sv / 2]                                       # ejes de las viguetas
    # aligerante entre viguetas
    huecos = [(0, cv[0] - bv / 2), (cv[0] + bv / 2, cv[1] - bv / 2), (cv[1] + bv / 2, W)]
    for a, b in huecos:
        o += [R(X(a), Y(h - placa), (b - a) * sc, (h - placa - torta) * sc, 0.3, "#e6e6e6")]
        if pais == "PE":                                             # ladrillo de techo hueco: celdas
            for k in range(1, 3):
                o.append(R(X(a) + (b - a) * sc * (k - 1) / 2 + 1, Y(h - placa) + 1.2, (b - a) * sc / 2 - 2, (h - placa) * sc - 2.4, 0.15))
    o += [R(X(0), Y(h), W * sc, placa * sc, 0, "#fff"), R(X(0), Y(h), W * sc, placa * sc, 0, "url(#concreto)")]
    for c in cv:
        o += [R(X(c - bv / 2), Y(h - placa), bv * sc, (h - placa) * sc, 0, "#fff"),
              R(X(c - bv / 2), Y(h - placa), bv * sc, (h - placa) * sc, 0, "url(#concreto)")]
    if torta:
        o += [R(X(0), Y(torta), W * sc, torta * sc, 0, "#fff"), R(X(0), Y(torta), W * sc, torta * sc, 0, "url(#relleno)")]
    # contorno: arriba, abajo y viguetas; rotura en los dos extremos (la losa sigue)
    o += [L(X(0), Y(h), X(W), Y(h), 0.45), L(X(0), Y(0), X(W), Y(0), 0.45)]
    for c in cv:
        o += [L(X(c - bv / 2), Y(h - placa), X(c - bv / 2), Y(torta), 0.35), L(X(c + bv / 2), Y(h - placa), X(c + bv / 2), Y(torta), 0.35)]
    o += [L(X(0), Y(h - placa), X(cv[0] - bv / 2), Y(h - placa), 0.3), L(X(cv[0] + bv / 2), Y(h - placa), X(cv[1] - bv / 2), Y(h - placa), 0.3),
          L(X(cv[1] + bv / 2), Y(h - placa), X(W), Y(h - placa), 0.3), _rotura(X(0), Y(h), X(0), Y(0)), _rotura(X(W), Y(h), X(W), Y(0))]
    # acero de las viguetas y de la placa
    d4, rec = float(ESP.DB["No. 4"]) if pais == "CO" else 12.0, 20
    for c in cv:
        yi, ys = torta + rec + 6 + d4 / 2, h - rec - 6 - d4 / 2
        if pais == "CO":                                             # estribos: solo los exige la Tabla E.5.1-3
            o.append(f'<rect x="{X(c - bv / 2 + rec):.2f}" y="{Y(ys + d4 / 2 + 3):.2f}" width="{(bv - 2 * rec) * sc:.2f}" '
                     f'height="{(ys - yi + d4 + 6) * sc:.2f}" rx="0.4" fill="none" stroke="#000" stroke-width="0.35"/>')
        o += [f'<circle cx="{X(c):.2f}" cy="{Y(yi):.2f}" r="{d4 / 2 * sc:.2f}" fill="#000"/>',
              f'<circle cx="{X(c):.2f}" cy="{Y(ys):.2f}" r="{d4 / 2 * sc:.2f}" fill="#000"/>']
    if pais == "CO":
        o += [L(X(0), Y(h - placa / 2), X(W), Y(h - placa / 2), 0.3)] + \
             [f'<circle cx="{X(u):.2f}" cy="{Y(h - placa / 2 - 3.5):.2f}" r="0.32" fill="#000"/>' for u in range(150, int(W), 300)]
    o += [cota_v(X(W) + 6, Y(h), Y(0), _g(h)), L(X(W) + 1, Y(h), X(W) + 7, Y(h), 0.13), L(X(W) + 1, Y(0), X(W) + 7, Y(0), 0.13),
          cota_v(X(W) + 2.5, Y(h), Y(h - placa), _g(placa)),
          cota_h(X(cv[0] - bv / 2), X(cv[0] + bv / 2), Y(0) + 5, _g(bv)), cota_h(X(cv[0]), X(cv[1]), Y(0) + 10, _g(sv) + " ENTRE EJES"),
          L(X(cv[0]), Y(0), X(cv[0]), Y(0) + 11, 0.13, EJE), L(X(cv[1]), Y(0), X(cv[1]), Y(0) + 11, 0.13, EJE)]
    f = _fila(ALIG_CO, ol["luz"]) if pais == "CO" else None
    if pais == "CO":
        llam = [((X(W * 0.8), Y(h - placa / 2)), "PLACA SUPERIOR 50 mm CON No. 2 A 300 mm EN LAS DOS DIRECCIONES (E.5.1.5.1.3)"),
                ((X(cv[1]), Y(h - rec - 10)), "VIGUETA: SUPERIOR " + (f[4] + (f" + {f[5]} EN APOYOS INTERNOS" if f[5] else "") if f else "VER TABLA").upper()),
                ((X(cv[1]), Y(torta + rec + 10)), "INFERIOR " + (f[2] + (f" + {f[3]} EN EL CENTRO DE LA LUZ" if f[3] else "") + f"; ESTRIBOS {f[6]}" if f else "VER TABLA").upper()),
                ((X(W * 0.62), Y((h + torta - placa) / 2)), "ALIGERANTE: CAJÓN, CASETÓN DE GUADUA, LADRILLO O BLOQUE (E.5.1.5)"),
                ((X(W * 0.35), Y(torta / 2)), "TORTA INFERIOR DE MORTERO 1:3, 20 A 30 mm, CON ALAMBRÓN A 300 mm O MALLA DE GALLINERO (E.5.1.5.1.1)")]
    else:
        llam = [((X(W * 0.8), Y(h - placa / 2)), "LOSA SUPERIOR 50 mm (E.020 ANEXO 1); ACERO DE TEMPERATURA: LO DEFINE EL INGENIERO"),
                ((X(cv[1]), Y(h - rec - 10)), "VIGUETA 0,10 m A 0,40 m ENTRE EJES (CONFIGURACIÓN DEL ANEXO 1 DE LA E.020); ACERO: LO DEFINE EL INGENIERO (ILUSTRATIVO)"),
                ((X(W * 0.62), Y((h - placa) / 2)), "LADRILLO DE TECHO (ILUSTRATIVO)")]
    tr, yb = _llamadas(X(W) + 16, y + 6, llam, ancho=38)
    return o + tr, max(yb, Y(0) + 16)


def _corte_prefab(x, y, p, ol, num):
    """Apoyo de una vigueta prefabricada en el muro (ilustrativo, sin escala salvo las cifras de la norma)."""
    pais, sc = p["pais"], 0.1
    t = float(p["niveles"]["1"]["t"]) * 1000
    hp, top = 160.0, 50.0                                             # vigueta y bovedilla ilustrativas; capa de compresión
    X, Y = (lambda u: x + 6 + u * sc), (lambda z: y + 12 + (hp + top - z) * sc)
    largo = 900.0
    o = _titulo_detalle(x, y, num, "VIGUETAS PREFABRICADAS: APOYO EN EL MURO", "ILUSTRATIVO: SOLO LLEVAN CIFRA LOS MÍNIMOS DE LA NORMA")
    o += [R(X(0), Y(0), t * sc, 22, 0, "#fff"), R(X(0), Y(0), t * sc, 22, 0, "url(#ach)"),
          L(X(0), Y(0), X(0), Y(-220), 0.45), L(X(t), Y(0), X(t), Y(-220), 0.45), _rotura(X(0), Y(-220), X(t), Y(-220)),
          # bovedilla (detrás, gris) y vigueta en T invertida que apoya sobre el muro
          R(X(t + 40), Y(hp - 10), (largo - t - 40) * sc, (hp - 30) * sc, 0.25, "#e6e6e6"),
          f'<polygon points="{_puntos([(X(t - 40), Y(0)), (X(largo), Y(0)), (X(largo), Y(40)), (X(t - 40), Y(40))])}" fill="#fff" stroke="#000" stroke-width="0.4"/>',
          R(X(t - 40), Y(40), 1, 1, 0),
          # viga de amarre que abraza los extremos y capa de compresión
          f'<polygon points="{_puntos([(X(0), Y(0)), (X(t - 40), Y(0)), (X(t - 40), Y(40)), (X(t), Y(40)), (X(t), Y(hp)), (X(largo), Y(hp)), (X(largo), Y(hp + top)), (X(0), Y(hp + top))])}" '
          'fill="#fff" stroke="none"/>',
          f'<polygon points="{_puntos([(X(0), Y(0)), (X(t - 40), Y(0)), (X(t - 40), Y(40)), (X(t), Y(40)), (X(t), Y(hp)), (X(largo), Y(hp)), (X(largo), Y(hp + top)), (X(0), Y(hp + top))])}" '
          'fill="url(#concreto)" stroke="#000" stroke-width="0.4"/>',
          L(X(t), Y(hp), X(largo), Y(hp), 0.3), L(X(t + 10), Y(hp + top / 2), X(largo + 8), Y(hp + top / 2), 0.25, OCULTA),
          _rotura(X(largo), Y(hp + top), X(largo), Y(0)),
          # puntal provisional
          L(X(650), Y(0), X(650), Y(-220), 0.3, OCULTA), L(X(600), Y(-220), X(700), Y(-220), 0.3)]
    if pais == "CO":
        o += [cota_h(X(t - 40), X(t), Y(0) + 5, "≥ 20"), cota_h(X(0), X(t), Y(-220) + 6, "≥ 120"),
              cota_v(X(largo) + 5, Y(hp + top), Y(hp), "≥ 25")]
        llam = [((X(largo * 0.75), Y(hp + top / 2)), "CAPA DE COMPRESIÓN ≥ 25 mm, ≥ 7,5 MPa, REFORZADA AL MENOS EN LA DIRECCIÓN TRANSVERSAL (E.5.1.2 c)"),
                ((X(t - 20), Y(20)), "APOYO DE LA PLACA ≥ 20 mm SOBRE MURO DE 120 mm REALES O MÁS (E.5.1.2 c)"),
                ((X(t / 2), Y(hp * 0.7)), "PIEZAS UNIDAS ENTRE SÍ Y CONECTADAS A LAS VIGAS QUE RODEAN LA VIVIENDA (E.5.1.3.1)"),
                ((X(650), Y(-120)), "PUNTAL PROVISIONAL HASTA QUE LOSA Y MURO TRABAJEN JUNTOS (E.5.1.2 c)"),
                ((X(largo * 0.6), Y(20)), "VIGUETA Y BOVEDILLA: LAS DA EL FABRICANTE (ILUSTRATIVO)")]
    else:
        llam = [((X(largo * 0.75), Y(hp + top / 2)), "LOSA DE COMPRESIÓN Y CONEXIONES: FORMAN UN DIAFRAGMA RÍGIDO PERMANENTE (E.070 14.5)"),
                ((X(t / 2), Y(hp * 0.7)), "CONEXIÓN FIRME Y PERMANENTE CON TODOS LOS MUROS (E.070 14.3)"),
                ((X(650), Y(-120)), "APUNTALAMIENTO: LO INDICA EL FABRICANTE"),
                ((X(largo * 0.6), Y(20)), "VIGUETA, BOVEDILLA, APOYO Y ACERO: LOS DA EL FABRICANTE Y LOS REVISA EL INGENIERO")]
    tr, yb = _llamadas(X(largo) + 16, y + 6, llam, ancho=38)
    return o + tr, max(yb, Y(-220) + 10)


def _hoja_losas(p, e, ol):
    o, y = [], 22
    tr, y = _corte_maciza(16, y, p, ol, e)
    o += tr
    tr, y = _corte_aligerada(16, y + 4, p, ol, 2)
    o += tr
    tr, y = (_corte_placafacil if p["pais"] == "CO" else _corte_prefab)(16, y + 4, p, ol, 3)
    return o + tr + [_fo(262, 16, 144, 216, _cuadro_losas(p["pais"], ol), 0.12)]


# ---------------------------------------------------------------- losa en su apoyo, dintel y contrapiso
# Pasajes que citan estos detalles (la autoprueba exige que estén aprobados). El numeral impreso va en el texto.
PASAJES_LD = {"CO": ("NSR10-TituloE#E.4.4", "NSR10-TituloE#E.5.1.5", "NSR10-TituloE#E.5.1.1-E.5.1.3", "NSR10-TituloE#E.5.1.4",
                     "NSR10-TituloE#E.3.4.2-E.3.4.3", "NSR10-TituloE#E.2.2.5", "NSR10-TituloC#C.7.7.1"),
              "PE": ("E070-2006#14.1-14.6", "E070-2006#15.6-15.7", "E070-2006#20.3-20.5", "E070-2006#27.3-a.3",
                     "E060-2009#7.7.1", "E060-2009#9.6.2.1-Tabla9.1", "E020-2006#Anexo1")}
# motor/contrapiso.py (sesión de memoria): `contrapiso(pais)` -> {clave: {valor, texto, fuente, origen}}. Clave del módulo
# -> clave del dibujo. Valores ilustrativos (ACI 332-10, 302.1R-15, 360R-10), no norma; lo que falte sale «PENDIENTE».
H_LOSA_TIPICA = 100       # mm: espesor típico que Sergio indica para estas casas (3-dic) cuando el proyecto no lo declara
CONTRAPISO_CLAVES = {"espesor_mm": "espesor_mm", "base_granular_mm": "base_mm", "junta_aislamiento": "junta_aislamiento_mm",
                     "juntas_contraccion_m": "junta_sep_m", "profundidad_junta_mm": "junta_prof_mm", "relacion_pano_max": "relacion",
                     "refuerzo": "refuerzo", "barrera_vapor": "barrera"}


def _viga(e, pais):
    """Viga de amarre (CO) o solera (PE) de la especificación, con los nombres de Colombia."""
    if pais == "CO":
        return {k: _item(e, "viga_de_amarre", k) for k in ("ancho", "altura mínima", "acero longitudinal", "estribos", "recubrimiento")}
    s = {k: _item(e, "solera", k) for k in ("ancho", "peralte mínimo", "acero mínimo", "estribos 1.er piso", "recubrimiento al estribo")}
    return {"ancho": s["ancho"], "altura mínima": s["peralte mínimo"], "acero longitudinal": s["acero mínimo"],
            "estribos": s["estribos 1.er piso"], "recubrimiento": s["recubrimiento al estribo"]}


def _armado(x, y, sc, b, h, v):
    """Estribo y barras de esquina de la viga en sección, sin contorno ni cotas (la sección de _seccion sin sus cotas)."""
    n, db = _barras(v["acero longitudinal"]["valor"])
    tr, _ = _seccion(x, y, sc, b, h, float(v["recubrimiento"]["valor"]), _db(v["estribos"]["valor"]), n, db, gancho=False)
    return tr[1:-6]


def tipo_losa(p, ol):
    """(tipo, supuesto): el del proyecto o, si no lo declara, el más usado (CO PlacaFácil, PE aligerado)."""
    return _tipo_efectivo(p)


def _apoyo_losa(x, y, p, ol, e):
    """Corte a lo largo de la vigueta (o del perfil) en su apoyo sobre la viga de amarre o solera, escala 1:10."""
    pais, sc = p["pais"], 0.1
    tipo, sup = tipo_losa(p, ol)
    h_dec = (p.get("losa") or {}).get("h_mm")
    nota_h = None
    if pais == "CO" and tipo in ("maciza", "aligerada"):
        tab = ol["opciones"][tipo]["h_mm"]
        h_co = float(h_dec or H_LOSA_TIPICA)
        if not h_dec:                                               # decisión de Sergio (3-dic): no subir el espesor por la tabla
            nota_h = (f"ESPESOR TÍPICO SUPUESTO {H_LOSA_TIPICA} mm: EL PROYECTO NO LO DECLARA. PARA LA LUZ DE {_g(ol['luz'])} m LA "
                      f"TABLA E.5.1-{'2' if tipo == 'maciza' else '3'} Y E.5.1-1 PIDEN " + (f"{tab} mm" if tab else "DISEÑO POR EL TÍTULO C")
                      + ": LO REVISA EL INGENIERO.")
    if tipo == "maciza":
        ol2 = dict(ol, opciones=dict(ol["opciones"], maciza=dict(ol["opciones"]["maciza"], h_mm=h_co)))
        tr, yb = _corte_maciza(x, y, p, ol2, e)
        if nota_h:
            ln = _envuelve(nota_h, 92)
            tr.append(Tn(x + 8, yb + 1, ln, TMIN))
            yb += len(ln) * TMIN * 1.3 + 2
        return tr, yb
    t = float(p["niveles"]["1"]["t"]) * 1000
    v = _viga(e, pais)
    la = p["losa_aligerada"] if isinstance(p.get("losa_aligerada"), dict) else {}
    pf = PLACAFACIL
    if tipo == "placafacil":
        h, placa, torta = pf["perfil"]["e"] + pf["bloquelon"]["alto"] + pf["torta_mm"][0], float(pf["torta_mm"][0]), 0.0
    else:
        o_ = ol["opciones"]["aligerada"]
        h = float(h_dec or o_["h_mm"] or 350) if pais == "PE" else h_co
        placa, torta = float(la.get("placa_mm") or 50), (25.0 if pais == "CO" else 0.0)
    hmin = float(v["altura mínima"]["valor"])
    hv = max(h, hmin)                                              # viga embebida en la losa: cara superior a ras
    largo, muro, zl = 1000.0, 250.0, hv - h                         # zl: fondo de la losa
    X, Y = (lambda u: x + 6 + u * sc), (lambda z: y + 12 + (hv - z) * sc)
    nombre = {"aligerada": "LOSA ALIGERADA" if pais == "CO" else "LOSA ALIGERADA (ALIGERADO)", "placafacil": "PLACAFÁCIL"}[tipo]
    o = _titulo_detalle(x, y, 1, f"{nombre}: CORTE POR LA VIGUETA EN SU APOYO" if tipo != "placafacil" else
                        "PLACAFÁCIL: CORTE POR EL PERFIL EN SU APOYO",
                        "ESCALA 1:10 · MEDIDAS EN mm" + (" · TIPO SUPUESTO: EL PROYECTO NO LO DECLARA" if sup else " · TIPO DEL PROYECTO"))
    contorno = [(X(0), Y(0)), (X(t), Y(0)), (X(t), Y(zl)), (X(largo), Y(zl)), (X(largo), Y(hv)), (X(0), Y(hv))]
    o += [R(X(0), Y(0), t * sc, muro * sc, 0, "#fff"), R(X(0), Y(0), t * sc, muro * sc, 0, "url(#ach)"),
          L(X(0), Y(0), X(0), Y(-muro), 0.45), L(X(t), Y(0), X(t), Y(-muro), 0.45), _rotura(X(0), Y(-muro), X(t), Y(-muro)),
          f'<polygon points="{_puntos(contorno)}" fill="#fff" stroke="none"/>',
          f'<polygon points="{_puntos(contorno)}" fill="url(#concreto)" stroke="none"/>']
    if torta:                                                       # torta inferior de mortero bajo la vigueta
        o += [R(X(t), Y(zl + torta), (largo - t) * sc, torta * sc, 0, "#fff"), R(X(t), Y(zl + torta), (largo - t) * sc, torta * sc, 0, "url(#relleno)"),
              L(X(t), Y(zl + torta), X(largo), Y(zl + torta), 0.2)]
    o += [f'<polyline points="{_puntos(contorno[2:] + contorno[:1] + contorno[1:2])}" fill="none" stroke="#000" stroke-width="0.45"/>',
          L(X(0), Y(0), X(0), Y(hv), 0.45), _rotura(X(largo), Y(hv), X(largo), Y(zl))]
    # aligerante (o bloquelón) visto detrás de la vigueta: línea oculta
    za = zl + torta if tipo != "placafacil" else zl + pf["perfil"]["e"]
    o.append(R(X(t + 15), Y(hv - placa), (largo - t - 15) * sc, (hv - placa - za) * sc, 0.2, "none", OCULTA))
    o += _armado(X(0), Y(hv), sc, t, hv, v)                         # viga cortada en sección (corre perpendicular)
    rec = 20.0
    if tipo == "placafacil":
        ap = 22.0                                                   # apoyo dibujado: dentro de 20–25 mm
        pr = pf["perfil"]
        o += [L(X(t - ap), Y(zl), X(largo + 8), Y(zl), 0.7),                                    # fondo del perfil
              L(X(t - ap), Y(zl), X(t - ap), Y(zl + pr["h"]), 0.5), L(X(t - ap), Y(zl + pr["h"]), X(largo + 8), Y(zl + pr["h"]), 0.3, OCULTA),
              L(X(0) + 1, Y(hv - placa / 2), X(largo + 8), Y(hv - placa / 2), 0.3, OCULTA)]           # malla en la torta
        o += [cota_h(X(t - ap), X(t), Y(hv) - 4, "20 A 25", TMIN), L(X(t - ap), Y(zl), X(t - ap), Y(hv) - 5, 0.13, OCULTA), cota_v(X(largo) + 5, Y(hv), Y(zl), _g(round(h, 1)), TMIN),
              L(X(largo) + 1, Y(hv), X(largo) + 6, Y(hv), 0.13), L(X(largo) + 1, Y(zl), X(largo) + 6, Y(zl), 0.13)]
        llam = [((X(largo * 0.8), Y(hv - placa / 2)), "TORTA 40 A 60 mm DE 21 MPa CON MALLA ELECTROSOLDADA 4 mm A 150 mm (FABRICANTE P. 5, 7 Y 12); "
                 "NORMA: ≥ 25 mm, ≥ 7,5 MPa, REFORZADA EN LA DIRECCIÓN TRANSVERSAL (E.5.1.2 c)"),
                ((X(largo * 0.6), Y(zl + pr["h"] / 2)), f"PERFIL ENTREPISO {pr['h']} mm A 0,89 m, LLENO DE CONCRETO; BLOQUELÓN DETRÁS (LÍNEA OCULTA) (FABRICANTE)"),
                ((X(t - ap / 2), Y(zl)), "APOYO DEL PERFIL 20 A 25 mm SOBRE MURO DE 120 mm REALES O MÁS (E.5.1.2 c; EL FABRICANTE DICE 15 A 25)"),
                ((X(t * 0.3), Y(hv * 0.55)), f"VIGA DE BORDE = VIGA DE AMARRE {_g(t)} × {_g(hv)} mm, {v['acero longitudinal']['valor'].upper()}; "
                 "LA PLACA SE UNE A ELLA (E.5.1.3.1, E.4.4.4). RECIBE LOSA: SE DISEÑA POR EL TÍTULO C (E.4.4.4.1)"),
                ((X(t / 2), Y(-muro * 0.6)), "MURO DE CARGA")]
        if hv > h + 1:
            llam.append(((X(t), Y(zl * 0.5)), f"LA VIGA DE AMARRE ({_g(hv)} mm) ES MÁS ALTA QUE LA PLACA ({_g(round(h, 1))} mm): "
                         "CÓMO SE APOYA EL PERFIL EN EL MURO LO DEFINE EL INGENIERO"))
    else:
        d4 = float(ESP.DB["No. 4"]) if pais == "CO" else 12.0
        dt = float(ESP.DB["No. 2"]) if pais == "CO" else 6.0
        zm = hv - rec - dt / 2                                      # acero de temperatura de la placa
        zi, zs = zl + torta + rec + 6 + d4 / 2, zm - dt / 2 - d4 / 2 - 1
        # barras de la vigueta: corridas y ancladas dentro de la viga con gancho de 90° (largo ilustrativo)
        xa = rec + 12
        o += [f'<polyline points="{_puntos([(X(largo + 8), Y(zi)), (X(xa), Y(zi)), (X(xa), Y(zi + 100))])}" fill="none" stroke="#000" stroke-width="{d4 * sc:.2f}"/>',
              f'<polyline points="{_puntos([(X(largo + 8), Y(zs)), (X(xa), Y(zs)), (X(xa), Y(zs - 100))])}" fill="none" stroke="#000" stroke-width="{d4 * sc:.2f}"/>',
              L(X(0) + 1, Y(zm), X(largo + 8), Y(zm), dt * sc)]
        if pais == "CO":
            f = _fila(ALIG_CO, ol["luz"])
            s_e = int(re.search(r"a (\d+)", f[6])[1]) if f else 100
            o += [L(X(u), Y(zi - d4 / 2 - 3), X(u), Y(zs + d4 / 2 + 3), 0.25) for u in range(int(t + 50), int(largo), s_e)]
            o += [f'<circle cx="{X(u):.2f}" cy="{Y(zm - dt):.2f}" r="{dt / 2 * sc + 0.1:.2f}" fill="#000"/>' for u in range(int(t + 150), int(largo), 300)]
        o += [cota_v(X(largo) + 5, Y(hv), Y(zl), _g(h), TMIN), L(X(largo) + 1, Y(hv), X(largo) + 6, Y(hv), 0.13),
              L(X(largo) + 1, Y(zl), X(largo) + 6, Y(zl), 0.13), cota_v(X(largo) + 11, Y(hv), Y(hv - placa), _g(placa), TMIN),
              L(X(largo) + 1, Y(hv - placa), X(largo) + 12, Y(hv - placa), 0.13)]
        if pais == "CO":
            fs = (f[4] + (f" + {f[5]} EN APOYOS INTERNOS" if f[5] else "")).upper() if f else "VER TABLA E.5.1-3"
            fi = (f[2] + (f" + {f[3]} EN EL CENTRO" if f[3] else "") + f"; ESTRIBOS {f[6]}").upper() if f else "VER TABLA E.5.1-3"
            llam = [((X(largo * 0.85), Y(zm)), "PLACA 50 mm CON No. 2 A 300 mm EN LAS DOS DIRECCIONES (TEMPERATURA) (E.5.1.5.1.3)"),
                    ((X(largo * 0.7), Y(zs)), f"VIGUETA, SUPERIOR: {fs} (TABLA E.5.1-3)"),
                    ((X(largo * 0.55), Y(zi)), f"INFERIOR: {fi} (TABLA E.5.1-3); RECUBRIMIENTO 20 mm (C.7.7.1 c)"),
                    ((X(largo * 0.45), Y(zl + torta / 2)), "TORTA INFERIOR DE MORTERO 1:3, 20 A 30 mm, CON ALAMBRÓN A 300 mm (E.5.1.5.1.1)"),
                    ((X(xa), Y(zi + 60)), "BARRAS DE LA VIGUETA ANCLADAS EN LA VIGA CON GANCHO: LARGO DEL ANCLAJE LO DEFINE EL INGENIERO (ILUSTRATIVO)"),
                    ((X(t * 0.4), Y(hv * 0.5)), f"VIGA DE AMARRE EMBEBIDA EN LA LOSA (E.4.4.3 b): {_g(t)} × {_g(hv)} mm, "
                     f"{v['acero longitudinal']['valor'].upper()}; RECIBE LOSA: SE DISEÑA POR EL TÍTULO C (E.4.4.4.1)"),
                    ((X(t / 2), Y(-muro * 0.6)), "MURO DE CARGA")]
        else:
            llam = [((X(largo * 0.85), Y(zm)), "LOSA SUPERIOR 50 mm (E.020 ANEXO 1); ACERO DE TEMPERATURA: LO DEFINE EL INGENIERO (ILUSTRATIVO)"),
                    ((X(largo * 0.7), Y(zs)), "VIGUETA 0,10 m A 0,40 m ENTRE EJES: ACERO SUPERIOR E INFERIOR LO DEFINE EL INGENIERO (ILUSTRATIVO)"),
                    ((X(largo * 0.55), Y(zi)), "RECUBRIMIENTO DE LAS BARRAS 20 mm (E.060 7.7.1 c)"),
                    ((X(xa), Y(zi + 60)), "ANCLAJE DE LAS BARRAS EN LA SOLERA: LO DEFINE EL INGENIERO (ILUSTRATIVO)"),
                    ((X(t * 0.4), Y(hv * 0.5)), f"SOLERA {_g(t)} × {_g(hv)} mm, PERALTE = ESPESOR DE LA LOSA, {v['acero longitudinal']['valor'].upper()} "
                     "(E.070 20.4); LOSA CONECTADA A TODOS LOS MUROS (E.070 14.3)"),
                    ((X(t / 2), Y(-muro * 0.6)), "MURO PORTANTE")]
    tr, yb = _llamadas(X(largo) + 18, y + 6, llam, ancho=44)
    yb = max(yb, Y(-muro) + 6)
    if nota_h:
        ln = _envuelve(nota_h, 92)
        tr.append(Tn(x + 8, yb + 1, ln, TMIN))
        yb += len(ln) * TMIN * 1.3 + 2
    return o + tr, yb


def vano_dintel(p):
    """Vano más ancho del proyecto y lo que hay encima, con los mismos supuestos del 3D (alféizar 0,90 m; dintel de
    0,20 m si sobran más de 0,30 m hasta la viga de amarre; si no, la viga baja hasta el vano). None si no hay vanos."""
    import modelo3d as M3
    vs = p.get("vanos") or []
    if not vs:
        return None
    v = max(vs, key=lambda q: math.dist((q["x0"], q["y0"]), (q["x1"], q["y1"])))
    n = str(v["piso"])
    H = float(p["niveles"][n]["altura_libre"])
    puerta = v.get("tipo") == "puerta"
    alto = float(v.get("alto") or (2.1 if puerta else 1.2))
    alf = 0.0 if puerta else M3.ALFEIZAR
    top = min(H, alf + alto)
    gap = H - top
    hd = gap if gap <= 0.30 else M3.DINTEL
    jambas = []
    for q in ((v["x0"], v["y0"]), (v["x1"], v["y1"])):
        c = next((c for c in p.get("columnas") or [] if int(c["piso"]) == int(v["piso"])
                  and math.dist(q, (c["x"], c["y"])) <= max(float(c.get("bx") or 0.2), float(c.get("by") or 0.2)) / 2 + 0.06), None)
        horizontal = abs(v["y1"] - v["y0"]) < 1e-9
        jambas.append(float(c.get("bx" if horizontal else "by") or 0.2) if c else None)
    ancho = math.dist((v["x0"], v["y0"]), (v["x1"], v["y1"]))     # entre los extremos del vano = ejes de las jambas
    luz = ancho - sum((j or 0) / 2 for j in jambas)                   # la columna de jamba va centrada en el extremo
    return {"vano": v, "ancho": ancho, "luz_libre": luz, "H": H, "alf": alf, "top": top,
            "gap": gap, "hd": hd, "unido": gap <= 0.30, "jambas": jambas, "puerta": puerta}


def _dintel(x, y, p, e):
    """Elevación 1:50 del vano más ancho con su dintel, y sección 1:10 del dintel."""
    pais, d = p["pais"], vano_dintel(p)
    o = _titulo_detalle(x, y, 2, "DINTEL SOBRE EL VANO MÁS ANCHO", "ELEVACIÓN 1:50 Y SECCIÓN 1:10 · MEDIDAS EN mm")
    if not d:
        return o + [T(x + 8, y + 10, "EL PROYECTO NO TRAE PUERTAS NI VENTANAS.", 2.6)], y + 16
    v, t = _viga(e, pais), float(p["niveles"][str(d["vano"]["piso"])]["t"]) * 1000
    hv = float(v["altura mínima"]["valor"])
    W, H = d["ancho"] * 1000, d["H"] * 1000
    top, alf, hd = d["top"] * 1000, d["alf"] * 1000, d["hd"] * 1000
    cl, cr = ((c * 1000 if c else None) for c in d["jambas"])
    sc, lado = 0.02, 700.0                                          # muro que se dibuja a cada lado del vano
    u0, u1 = -lado, W + lado
    X, Y = (lambda u: x + 10 + (u - u0) * sc), (lambda z: y + 12 + (H + hv - z) * sc)
    rect = lambda a, z0, b, z1, sw=0.3, fill="none", extra="": R(X(a), Y(z1), (b - a) * sc, (z1 - z0) * sc, sw, fill, extra)
    con = lambda a, z0, b, z1: [rect(a, z0, b, z1, 0, "#fff"), rect(a, z0, b, z1, 0.3, "url(#concreto)")]
    o += [rect(u0, 0, u1, H, 0, "#fff"), rect(u0, 0, u1, H, 0, "url(#ach)")]
    o += con(u0, H, u1, H + hv)                                     # viga de amarre / solera corrida
    # 0 y W son los extremos del vano = ejes de las jambas (la columna va centrada ahí, como en la planta y el 3D).
    # Hueco libre entre caras: o0..o1. Dintel: entre las caras de las columnas o, sin columna, apoyado 200 mm en el muro.
    o0, o1 = (cl or 0) / 2, W - (cr or 0) / 2
    a, b = (o0 if cl else o0 - 200.0), (o1 if cr else o1 + 200.0)
    if d["unido"]:
        a, b = o0, o1                                               # la viga baja: el descuelgue va solo sobre el vano
    if hd > 1:
        o += con(a, top, b, top + hd)
    for c, (ca, cb) in ((cl, (-(cl or 0) / 2, o0)), (cr, (o1, W + (cr or 0) / 2))):
        if c:
            o += con(ca, 0, cb, H)                                  # columna de borde del vano
        elif not d["unido"] and hd > 1:                             # dintel simplemente apoyado sobre el bloque
            ua = o0 - 100.0 if ca < W / 2 else o1 + 100.0
            o.append(T(X(ua), Y(top) + 3, "APOYO SOBRE EL BLOQUE (ILUSTRATIVO)", TMIN, "middle"))
    o += [rect(o0, alf, o1, top, 0.4, "#fff")]
    if d["puerta"]:
        o.append(L(X(o0), Y(top), X(W / 2), Y(alf), 0.15) + L(X(W / 2), Y(alf), X(o1), Y(top), 0.15))
    else:
        o.append(L(X(o0), Y(alf), X(o1), Y(top), 0.15) + L(X(o0), Y(top), X(o1), Y(alf), 0.15))
    # barras del dintel (abajo y arriba), entrando en las columnas o en el muro (largo ilustrativo)
    r_ = float(v["recubrimiento"]["valor"]) + 10
    ext = 150.0
    for z in (top + r_, top + hd - r_) if hd > 2 * r_ + 10 else ():
        o.append(L(X(a - ext if not d["unido"] else o0 - ext), Y(z), X(b + ext if not d["unido"] else o1 + ext), Y(z), 0.35))
    o += [L(X(u0), Y(0), X(u1), Y(0), 0.5), _rotura(X(u0), Y(H + hv), X(u0), Y(0)), _rotura(X(u1), Y(H + hv), X(u1), Y(0)),
          cota_h(X(o0), X(o1), Y(0) + 5, "LUZ LIBRE " + _g(round(o1 - o0)), TMIN), L(X(o0), Y(alf), X(o0), Y(0) + 6, 0.13),
          L(X(o1), Y(alf), X(o1), Y(0) + 6, 0.13),
          cota_h(X(0), X(W), Y(0) + 11, "A EJES DE JAMBAS " + _g(round(W)), TMIN), L(X(0), Y(H), X(0), Y(0) + 12, 0.1, EJE),
          L(X(W), Y(H), X(W), Y(0) + 12, 0.1, EJE),
          cota_v(X(u1) + 5, Y(top), Y(alf), _g(round(top - alf)), TMIN), cota_v(X(u1) + 11, Y(H), Y(0), _g(round(H)), TMIN),
          L(X(u1) + 1, Y(H), X(u1) + 12, Y(H), 0.13), L(X(u1) + 1, Y(0), X(u1) + 12, Y(0), 0.13), L(X(W), Y(top), X(u1) + 6, Y(top), 0.13)]
    if hd > 1 and not d["unido"]:
        o += [cota_h(X(a), X(b), Y(top + hd) - 3, "LARGO DEL DINTEL " + _g(round(b - a)), TMIN)]
    if hd > 1:
        o += [cota_v(X(u0) - 4, Y(top + hd), Y(top), _g(round(hd)), TMIN), L(X(u0) - 5, Y(top + hd), X(a), Y(top + hd), 0.13, OCULTA),
              L(X(u0) - 5, Y(top), X(a), Y(top), 0.13, OCULTA)]
    if alf:
        o += [cota_v(X(u1) + 5, Y(alf), Y(0), _g(round(alf)), TMIN), L(X(W), Y(alf), X(u1) + 6, Y(alf), 0.13)]
    o.append(T(X(W / 2), Y((alf + top) / 2) + 0.8, f"{'PUERTA' if d['puerta'] else 'VENTANA'} {d['vano']['id']}".upper(), TMIN, "middle", negrita=True))
    # sección del dintel: si la viga baja hasta el vano, la pieza es una sola (viga + descuelgue)
    hs = hd + (hv if d["unido"] else 0)
    viguetal = _fila(ALIG_CO, d["luz_libre"]) if pais == "CO" and not d["unido"] else None
    xs, ys = X(u1) + 24, y + 12
    if hs > 1:
        o += [R(xs, ys, t * 0.1, hs * 0.1, 0, "#fff"), R(xs, ys, t * 0.1, hs * 0.1, 0, "url(#concreto)")]
        if viguetal:                                                # CO, dintel aparte: armado de vigueta (decisión de Sergio)
            tr, _ = _seccion(xs, ys, 0.1, t, hs, 20.0, float(ESP.DB["No. 2"]), 2, float(ESP.DB["No. 4"]), gancho=False)
        else:
            tr, _ = _seccion(xs, ys, 0.1, t, hs, float(v["recubrimiento"]["valor"]), _db(v["estribos"]["valor"]), *_barras(v["acero longitudinal"]["valor"]), gancho=False)
        o += tr
        o.append(T(xs + t * 0.05, ys - 1.6, "SECCIÓN 1:10", TMIN, "middle", negrita=True))
    ysec = ys + hs * 0.1 + 10
    # llamadas: debajo de la elevación, en texto (las guías cruzarían el dibujo)
    nom = "VIGA DE AMARRE" if pais == "CO" else "SOLERA"
    if pais == "CO":
        txt = ["Vano reforzado con vigas y columnas de concreto reforzado alrededor (E.3.4.3); no dejar aberturas corridas en la parte "
               "alta del muro junto a las columnas: columna corta (E.3.4.3.1)."]
        txt.append(f"Sobran {_g(round(d['gap'] * 1000))} mm hasta la viga de amarre: la viga baja hasta el vano y hace de dintel; como recibe "
                   "carga, se diseña por el Título C sumando el refuerzo de amarre (E.4.4.4.1)." if d["unido"] and d["gap"] > 0.005 else
                   "El vano llega a la viga de amarre: ella hace de dintel y se diseña por el Título C sumando el refuerzo de amarre (E.4.4.4.1)."
                   if d["unido"] else
                   f"Dintel separado de {_g(round(hd))} mm de alto (supuesto, el mismo del 3D) con mampostería encima. Armado mínimo: el de "
                   "una vigueta de losa aligerada para su luz, " + (f"inferior {viguetal[2]}" + (f" + {viguetal[3]}" if viguetal[3] else "")
                   + f", superior {viguetal[4]}, estribos {viguetal[6]} (Tabla E.5.1-3)" if viguetal else "luz fuera de la Tabla E.5.1-3: lo diseña el ingeniero")
                   + ", por decisión del ingeniero; el refuerzo por carga lo define el ingeniero (Título C).")
    else:
        txt = [f"Viga dintel preferentemente peraltada, hasta 60 cm (E.070 15.6). " +
               (f"La solera baja hasta el vano: peralte total {_g(round(hs))} mm" + ("." if hs <= 600 else ": MÁS DE 60 cm, lo revisa el ingeniero.")
                if d["unido"] else f"Dintel separado de {_g(round(hd))} mm (supuesto, el del 3D) con muro encima.")]
        txt.append("Armado y apoyo del dintel: los define el ingeniero (E.060); el dibujado es el mínimo de la solera (ilustrativo). "
                   "Estribos de la columna: zona confinada de 45 cm o 1,5 d bajo y sobre el dintel (E.070 27.3 a.3).")
        if not d["puerta"]:
            txt.append("Alféizar de la ventana aislado de la estructura principal (E.070 15.7).")
    if any(c is None for c in (cl, cr)):
        txt.append("SIN COLUMNA EN UNA JAMBA: el dintel va simplemente apoyado sobre el bloque (mampostería); longitud de apoyo "
                   "dibujada de 200 mm: ilustrativa, la define el ingeniero." + (" Esfuerzo de contacto ≤ 40 % de la resistencia de la unidad (E.5.1.2 b)." if pais == "CO" else ""))
    else:
        txt.append("Dintel anclado en las columnas de borde del vano (las del proyecto); largo del anclaje: lo define el ingeniero.")
    if not d["puerta"]:
        txt.append(f"Alféizar de {_g(d['alf'])} m: supuesto (el proyecto no lo trae), el mismo del 3D.")
    yy, o2 = Y(0) + 18, []
    for s in txt:
        ln = _envuelve(s.upper(), 92)
        o2.append(Tn(x + 8, yy, ln, TMIN))
        yy += len(ln) * TMIN * 1.3 + 1.2
    return o + o2, max(yy, ysec)


def contrapiso_datos(p):
    """{clave del dibujo: (valor, texto, fuente)} desde motor/contrapiso.py; None si el módulo no está o falla."""
    try:
        import contrapiso as CP
        c = CP.contrapiso(p["pais"])
    except (ImportError, AttributeError, ValueError, KeyError, TypeError):
        return None
    return {nuestra: (c[k]["valor"], c[k].get("texto", ""), c[k].get("fuente", "")) for k, nuestra in CONTRAPISO_CLAVES.items()
            if isinstance(c.get(k), dict) and "valor" in c[k]}


def _contrapiso(x, y, p, cp):
    """Corte del contrapiso junto al sobrecimiento (1:10) y planta de juntas del 1.er piso. Cifras solo de `cp`
    (contrapiso_datos); sin él, geometría ilustrativa y «pendiente»."""
    pais, sc = p["pais"], 0.1
    cp = cp or {}
    t = float(p["niveles"]["1"]["t"]) * 1000
    num = lambda k, ilus: float(cp[k][0]) if k in cp else ilus
    esp, base, ja = num("espesor_mm", 80), num("base_mm", 100), num("junta_aislamiento_mm", 10)
    prof = num("junta_prof_mm", esp / 4)
    fte = lambda k: f" ({cp[k][2]})".upper() if k in cp and cp[k][2] else ""
    falta = "LO DEFINE EL INGENIERO" if pais == "PE" else "PENDIENTE"
    fuente = ("LA E.070 NO LO REGULA; ESPESOR ILUSTRATIVO; LO DEFINE EL INGENIERO" if pais == "PE" else
              "VALORES ILUSTRATIVOS DE GUÍAS ACI (motor/contrapiso.py), NO NORMA" if cp else
              "ILUSTRATIVO: LAS CIFRAS LAS DA motor/contrapiso.py (PENDIENTE)")
    o = _titulo_detalle(x, y, 3, "LOSA DE CONTRAPISO: JUNTAS Y AISLAMIENTO DEL SOBRECIMIENTO", "ESCALA 1:10 · " + fuente)
    ext, sob = 1100.0, 350.0
    X, Y = (lambda u: x + 6 + (u + ext) * sc), (lambda z: y + 14 + (300 - z) * sc)
    zb = -esp - base
    o += [R(X(-ext), Y(zb), (ext - ja) * sc, (zb - zb + 150) * sc, 0, "#fff"),
          R(X(-ext), Y(zb), (ext - ja) * sc, 150 * sc, 0, "url(#tierra)"),
          R(X(-ext), Y(-esp), (ext - ja) * sc, base * sc, 0, "#fff"), R(X(-ext), Y(-esp), (ext - ja) * sc, base * sc, 0, "url(#relleno)"),
          R(X(-ext), Y(0), (ext - ja) * sc, esp * sc, 0, "#fff"), R(X(-ext), Y(0), (ext - ja) * sc, esp * sc, 0, "url(#concreto)"),
          L(X(-ext), Y(0), X(-ja), Y(0), 0.45), L(X(-ext), Y(-esp), X(-ja), Y(-esp), 0.45), L(X(-ja), Y(0), X(-ja), Y(-esp), 0.45),
          L(X(-ext), Y(zb), X(-ja), Y(zb), 0.2, OCULTA),
          R(X(-ja), Y(0), ja * sc, esp * sc, 0.2, "#ddd"),                                       # material de la junta
          # sobrecimiento y muro
          R(X(0), Y(0), t * sc, sob * sc, 0, "#fff"), R(X(0), Y(0), t * sc, sob * sc, 0.45, "url(#concreto)"),
          R(X(0), Y(300), t * sc, 300 * sc, 0, "#fff"), R(X(0), Y(300), t * sc, 300 * sc, 0, "url(#ach)"),
          L(X(0), Y(0), X(0), Y(300), 0.45), L(X(t), Y(0), X(t), Y(300), 0.45), L(X(0), Y(0), X(t), Y(0), 0.45),
          _rotura(X(0), Y(300), X(t), Y(300)), _rotura(X(0), Y(-sob), X(t), Y(-sob)),
          _rotura(X(-ext), Y(0), X(-ext), Y(zb - 150))]
    uj = -650.0                                                    # junta de contracción aserrada (posición ilustrativa)
    o += [L(X(uj), Y(0), X(uj), Y(-prof), 0.8)]
    malla = "refuerzo" in cp and float(cp["refuerzo"][0] or 0) > 0
    if malla:
        o.append(L(X(-ext) + 1, Y(-esp / 3), X(-ja) - 1, Y(-esp / 3), 0.3, OCULTA))
    o += [cota_v(X(-ext) - 4, Y(a), Y(b), _g(v), TMIN) for k, a, b, v in (("espesor_mm", 0, -esp, esp), ("base_mm", -esp, zb, base)) if k in cp]
    pen = lambda k, txt: txt + fte(k) if k in cp else falta
    llam = [((X(-ja / 2), Y(-esp * 0.3)), "JUNTA DE AISLAMIENTO EN TODO EL ESPESOR CONTRA SOBRECIMIENTO, MUROS Y COLUMNAS, RELLENO "
             "PREMOLDEADO COMPRESIBLE: " + pen("junta_aislamiento_mm", f"{_g(ja)} mm") + (" (E.2.2.5: LA LOSA DE CONTRAPISO SE AÍSLA DEL SOBRECIMIENTO Y NO "
                                                              "SE CONECTA A LA CIMENTACIÓN)" if pais == "CO" else
                                                              " (LA E.070 NO REGULA EL CONTRAPISO)")),
            ((X(uj), Y(-prof / 2)), "JUNTA DE CONTRACCIÓN CORTADA CON DISCO, PROFUNDIDAD " + pen("junta_prof_mm", f"{_g(prof)} mm")
             + "; SEPARACIÓN " + pen("junta_sep_m", f"≤ {_g(num('junta_sep_m', 0))} m")),
            ((X(-ext * 0.75), Y(-esp / 3 if malla else -esp / 2)), "LOSA DE CONTRAPISO, ESPESOR "
             + pen("espesor_mm", f"{_g(esp)} mm") + "; REFUERZO: " + (cp["refuerzo"][1] + fte("refuerzo") if "refuerzo" in cp else falta)),
            ((X(-ext * 0.55), Y(-esp - base / 2)), "BASE GRANULAR COMPACTADA, " + pen("base_mm", f"{_g(base)} mm")),
            ((X(-ext * 0.35), Y(zb - 70)), "RELLENO COMPACTADO O SUELO NATURAL (VER CORTE DE CIMENTACIÓN)"),
            ((X(t / 2), Y(-sob * 0.5)), "SOBRECIMIENTO (VER CORTE DE CIMENTACIÓN)")]
    tr, yb = _llamadas(X(t) + 14, y + 6, llam, ancho=33)
    o += tr
    yb = max(yb, Y(zb - 150) + 6)
    # planta de juntas del 1.er piso: cada cuarto (paño de losa del nivel 1) partido en tableros ≤ junta_sep_m
    if "barrera" in cp:
        llam_b = _envuelve((cp["barrera"][1] + fte("barrera")).upper(), 96)
        o.append(Tn(x + 8, yb + 2, llam_b, TMIN))
        yb += len(llam_b) * TMIN * 1.3 + 3
    if pais == "PE":
        return o + [Tn(x + 8, yb + 3, _envuelve("LA E.070 NO REGULA EL CONTRAPISO (FALSO PISO): ESPESOR, JUNTAS Y REFUERZO LOS DEFINE EL "
                                               "INGENIERO. EL DIBUJO SOLO MUESTRA LA DISPOSICIÓN (ILUSTRATIVA).", 96), TMIN)], yb + 10
    if "junta_sep_m" not in cp:
        return o + [Tn(x + 8, yb + 3, _envuelve("PLANTA DE JUNTAS: SE DIBUJA CUANDO motor/contrapiso.py DÉ LA SEPARACIÓN MÁXIMA ENTRE "
                                               "JUNTAS DE CONTRACCIÓN. MIENTRAS TANTO: JUNTA DE AISLAMIENTO CONTRA TODOS LOS MUROS Y "
                                               "COLUMNAS, Y JUNTA DE CONTRACCIÓN EN LAS ESQUINAS ENTRANTES Y EN LAS PUERTAS (ILUSTRATIVO).", 96), TMIN)], yb + 14
    sep, rel = float(cp["junta_sep_m"][0]), float(cp["relacion"][0]) if "relacion" in cp else 99
    cuartos = [q["rect"] for q in panos_losa(p, 1)]
    if not cuartos:
        return o, yb
    x0, y0 = min(r[0] for r in cuartos), min(r[1] for r in cuartos)
    x1, y1 = max(r[2] for r in cuartos), max(r[3] for r in cuartos)
    yp = yb + 8
    den = next((d for d in ESCALAS if (x1 - x0) * 1000 / d <= 160 and (y1 - y0) * 1000 / d <= 232 - yp - 14), ESCALAS[-1])
    s = 1000 / den
    PX, PY = (lambda u: x + 14 + (u - x0) * s), (lambda w: yp + (y1 - w) * s)
    o.append(T(x + 8, yp - 2.5, f"PLANTA DE JUNTAS DEL CONTRAPISO, PRIMER PISO · ESC. 1:{den} · TABLEROS ≤ {_g(sep)} m POR LADO"
               + (f", LARGO/ANCHO ≤ {_g(rel)}" if rel < 99 else ""), TMIN, negrita=True))
    xs, ys = set(), set()                                       # cortes a lo largo de los bordes, para las cadenas de cotas
    for a, b, c, d_ in cuartos:
        o.append(R(PX(a), PY(d_), (c - a) * s, (d_ - b) * s, 0.45))
        nx, ny = (max(1, math.ceil(v / sep - 1e-9)) for v in (c - a, d_ - b))
        while max((c - a) / nx, (d_ - b) / ny) > rel * min((c - a) / nx, (d_ - b) / ny) + 1e-9:
            if (c - a) / nx > (d_ - b) / ny:
                nx += 1
            else:
                ny += 1
        o += [L(PX(a + k * (c - a) / nx), PY(b), PX(a + k * (c - a) / nx), PY(d_), 0.2, OCULTA) for k in range(1, nx)]
        o += [L(PX(a), PY(b + k * (d_ - b) / ny), PX(c), PY(b + k * (d_ - b) / ny), 0.2, OCULTA) for k in range(1, ny)]
        if abs(b - y0) < 0.02:
            xs.update(round(a + k * (c - a) / nx, 3) for k in range(nx + 1))
        if abs(a - x0) < 0.02:
            ys.update(round(b + k * (d_ - b) / ny, 3) for k in range(ny + 1))
    xs, ys = sorted(xs), sorted(ys)
    o += [cota_h(PX(u), PX(v), PY(y0) + 4, _g(round((v - u) * 100, 1)), TMIN) for u, v in zip(xs, xs[1:])]
    o += [cota_v(PX(x0) - 4, PY(v), PY(u), _g(round((v - u) * 100, 1)), TMIN) for u, v in zip(ys, ys[1:])]
    refu = (cp["refuerzo"][1] + fte("refuerzo")).upper() if "refuerzo" in cp else "LO DEFINE EL INGENIERO"
    o.append(Tn(x + 8, PY(y0) + 9, _envuelve("COTAS EN cm A EJES DE MUROS. LÍNEA DISCONTINUA: JUNTA DE CONTRACCIÓN CORTADA CON DISCO. "
                                            "BORDE DE CADA CUARTO: JUNTA DE AISLAMIENTO CONTRA MUROS Y COLUMNAS. MALLA: " + refu, 96), TMIN))
    return o, PY(y0) + 16


def _hoja_ld(p, e, ol):
    o, y = [], 22
    if ol:
        tr, y = _apoyo_losa(16, y, p, ol, e)
    else:
        tr, y = [T(24, 28, "LA CASA NO TIENE LOSA DE CONCRETO (1 PISO CON TECHO LIVIANO): SIN DETALLE DE LOSA.", 2.6)], 34
    o += tr
    tr, _ = _dintel(16, y + 6, p, e)
    o += tr
    tr, _ = _contrapiso(214, 22, p, contrapiso_datos(p) if p["pais"] == "CO" else None)   # Perú: sin cifras ACI (Sergio, 3-dic)
    return o + tr


# ---------------------------------------------------------------- cortes de la edificación (geometría del modelo 3D)
SIN_CORTE = {"acero", "acero_opcional", "abertura", "propuesta", "hallazgo"}
ORDEN_CORTE = ("contrapiso", "cimiento", "sobrecimiento", "losa", "perfil", "viga", "viga_cierre", "dintel", "columna",
               "muro", "divisorio", "cuchilla", "correa", "teja")
CONCRETO_3D = {"cimiento", "sobrecimiento", "columna", "viga", "dintel", "losa", "viga_cierre", "contrapiso"}


def _cruces(anillos, k, c):
    """Intervalos de la otra coordenada donde la recta (coordenada k = c) corta los anillos (par-impar)."""
    v = []
    for pol in anillos:
        for p0, p1 in zip(pol, pol[1:] + pol[:1]):
            a0, a1 = p0[k], p1[k]
            if (a0 <= c < a1) or (a1 <= c < a0):
                v.append(p0[1 - k] + (c - a0) / (a1 - a0) * (p1[1 - k] - p0[1 - k]))
    v.sort()
    return [(a, b) for a, b in zip(v[::2], v[1::2]) if b - a > 1e-6]


def corte_elemento(forma, plano, c):
    """Sección de un elemento del 3D por el plano vertical `plano` = c ("x" o "y"). Polígonos en (h, z), con h = y si el
    plano es x = c y h = x si es y = c. Lista vacía si el plano no lo corta."""
    i, j = (0, 1) if plano == "x" else (1, 0)
    if forma["tipo"] == "caja":
        a, b = forma["min"], forma["max"]
        return [[(a[j], a[2]), (b[j], a[2]), (b[j], b[2]), (a[j], b[2])]] if a[i] < c < b[i] else []
    if forma["tipo"] != "prisma":
        return []
    eje, d0, d1 = forma["eje"], forma["desde"], forma["hasta"]
    anillos = [list(map(tuple, forma["poligono"]))] + [list(map(tuple, h)) for h in forma.get("huecos") or []]
    if eje == plano:                                               # se extruye a lo largo de la normal del plano
        return [anillos[0]] if d0 < c < d1 else []
    if eje == "z":                                                 # polígono en planta (x, y)
        return [[(h0, d0), (h1, d0), (h1, d1), (h0, d1)] for h0, h1 in _cruces(anillos, i, c)]
    return [[(d0, z0), (d1, z0), (d1, z1), (d0, z1)] for z0, z1 in _cruces(anillos, 0, c)]   # polígono en (fija, z)


def cortes_proyecto(p):
    """Un corte longitudinal y uno transversal, cada uno a medio camino entre los dos ejes centrales: [(letra, plano, c,
    texto de ubicación)]. Corte por y = c (se mira hacia +y) recorre los ejes numéricos; por x = c, los de letra."""
    xs, ys = _ejes(p["muros"])
    out = []
    for letra, plano, ax, nom in (("", "y", ys, _letra), ("", "x", xs, lambda i: str(i + 1))):
        if len(ax) < 2:
            continue
        k = (len(ax) - 1) // 2
        out.append((letra, plano, (ax[k] + ax[k + 1]) / 2, f"ENTRE LOS EJES {nom(k)} Y {nom(k + 1)}"))
    w, h = (lambda c: (c[2] - c[0], c[3] - c[1]))(_caja(p))
    out.sort(key=lambda q: (q[1] == "x") == (w >= h))              # primero el que recorre el lado largo
    return [("AB"[k], *q[1:]) for k, q in enumerate(out)]


def _marcas_corte(cortes, X, Y, izq, der, top, bot):
    """Línea de corte en la planta con su letra y la flecha hacia donde se mira. Los extremos quedan fuera de las cotas y
    burbujas: el horizontal a la izquierda de las burbujas y a la derecha del dibujo; el vertical, solo arriba (abajo va
    el título de la planta)."""
    o = []
    for letra, plano, c, _ in cortes:
        if plano == "y":                                           # se mira hacia +y (abajo en el papel)
            a, b, d = (izq - 27, Y(c)), (der + 9, Y(c)), (0, 1)
            marcas = [a, b]
        else:                                                      # se mira hacia −x (izquierda en el papel)
            a, b, d = (X(c), top - 30), (X(c), bot + 3), (-1, 0)
            marcas = [a]
        o.append(L(*a, *b, 0.35, ' stroke-dasharray="8 1.5 1.5 1.5"'))
        for px, py in marcas:
            qx, qy = px + d[0] * 4, py + d[1] * 4
            o += [L(px, py, qx, qy, 0.4),
                  f'<path d="M{qx + d[0] * 1.6:.2f},{qy + d[1] * 1.6:.2f} L{qx - d[1] * 1:.2f},{qy + d[0] * 1:.2f} '
                  f'L{qx + d[1] * 1:.2f},{qy - d[0] * 1:.2f} Z" fill="#000"/>',
                  T(px + 2.8, py + 1.1, letra, 3, "middle", negrita=True) if plano == "x" else T(px, py - 1.5, letra, 3, "middle", negrita=True)]
    return o


def _corte_edificio(mod, plano, c, ox, oy, s, rango, ejes_h, nombres):
    """Dibuja el corte: cada elemento del 3D que el plano corta, con su achurado; terreno, ejes y niveles."""
    h0, h1, z0, z1 = rango
    X, Y = (lambda h: ox + (h - h0) * s), (lambda z: oy + (z1 - z) * s)
    o = []
    els = sorted((e for e in mod["elementos"] if e["grupo"] not in SIN_CORTE),
                 key=lambda e: ORDEN_CORTE.index(e["grupo"]) if e["grupo"] in ORDEN_CORTE else 99)
    for e in els:
        for pol in corte_elemento(e["forma"], plano, c):
            pts = _puntos([(X(h), Y(z)) for h, z in pol])
            g = e["grupo"]
            relleno = "url(#concreto)" if g in CONCRETO_3D else "url(#ach)" if g in ("muro", "divisorio", "cuchilla") else \
                "#000" if g in ("correa", "perfil") else "#bbb"
            o += [f'<polygon points="{pts}" fill="#fff" stroke="none"/>',
                  f'<polygon points="{pts}" fill="{relleno}" stroke="#000" stroke-width="{0.15 if g == "teja" else 0.3}"/>']
    zt = mod["meta"].get("terreno_z", 0)
    o += [L(X(h0) - 4, Y(zt), X(h1) + 4, Y(zt), 0.5), _rotura(X(h0) - 4, Y(zt), X(h0) - 4, Y(z0)),
          R(X(h0) - 4, Y(zt), (h1 - h0) * s + 8, (zt - z0) * s, 0, "url(#tierra)", ' opacity="0.35"')]
    for k, h in enumerate(ejes_h):                                 # ejes con burbuja abajo
        o += [L(X(h), Y(z0) + 1, X(h), Y(z1) - 2, 0.13, EJE), burbuja(X(h), Y(z0) + 6, nombres[k])]
    # niveles: piso terminado de cada nivel, fondo de viga de amarre y punto más alto, a la derecha
    niv = mod["meta"]["niveles"]
    marcas = [(0.0, "N.P.T. +0,00")]
    for n in sorted(niv, key=int):
        q = niv[n]
        if int(n) > 1:
            marcas.append((q["z_base"], f"N.P.T. PISO {n} +{_g(round(q['z_base'], 2))}"))
        marcas.append((q["z_base"] + q["H"], f"FONDO DE VIGA +{_g(round(q['z_base'] + q['H'], 2))}"))
    marcas.append((z1, f"PUNTO MÁS ALTO +{_g(round(z1, 2))}"))
    xl, ult = X(h1) + 8, None
    for z, txt in sorted(marcas):
        if ult is not None and Y(z) > ult - 3.2:
            continue
        ult = Y(z)
        o += [L(X(h1) + 1, Y(z), xl + 1, Y(z), 0.13),
              f'<path d="M{xl:.2f},{Y(z):.2f} l-1.2,-1.6 h2.4 Z" fill="none" stroke="#000" stroke-width="0.2"/>',
              T(xl + 2.5, Y(z) + 0.7, txt, TMIN)]
    return o


def _hoja_cortes(p, mod, cortes):
    xs, ys = _ejes(p["muros"])
    env = mod["meta"]["envolvente"]
    z0, z1 = min(env[4], mod["meta"].get("terreno_z", 0)) - 0.15, env[5]
    o, n = [], len(cortes)
    aw = (ZONA[2] - ZONA[0]) / n - 48
    rangos = [(env[0], env[3]) if pl == "y" else (env[1], env[4]) for _, pl, _, _ in cortes]
    den = max(_escala(b - a, z1 - z0, aw, ZONA[3] - ZONA[1] - 40) for a, b in rangos)
    s = 1000 / den
    for k, ((letra, pl, c, donde), (a, b)) in enumerate(zip(cortes, rangos)):
        celda = (ZONA[2] - ZONA[0]) / n
        ox = ZONA[0] + k * celda + 12 + (celda - 48 - (b - a) * s) / 2
        oy = ZONA[1] + 22
        ejes_h, nombres = (xs, [str(i + 1) for i in range(len(xs))]) if pl == "y" else (ys, [_letra(i) for i in range(len(ys))])
        o += _corte_edificio(mod, pl, c, ox, oy, s, (a, b, z0, z1), ejes_h, nombres)
        cx, yb = ox + (b - a) * s / 2, oy + (z1 - z0) * s + 14
        o += [T(cx, yb, f"CORTE {letra}-{letra}", 3.2, "middle", negrita=True), L(cx - 20, yb + 1.2, cx + 20, yb + 1.2, 0.35),
              T(cx, yb + 5, f"{donde} · ESCALA 1:{den}", 2.2, "middle")]
    return o, den


# ---------------------------------------------------------------- despiece de refuerzo por eje (acero del 3D proyectado)
GRUPO_TXT = {"columna": "COLUMNETA", "viga": "VIGA DE AMARRE", "cimiento": "VIGA DE CIMENTACIÓN", "dintel": "DINTEL",
             "sobrecimiento": "SOBRECIMIENTO", "losa": "LOSA", "perfil": "PERFIL"}


def _proy(pt, plano):
    """(h, z, distancia al plano) de un punto 3D para el plano vertical `plano`."""
    return (pt[1], pt[2], pt[0]) if plano == "x" else (pt[0], pt[2], pt[1])


def _pts_estribo(f, inst):
    U, V, N = {"z": (0, 1, 2), "x": (1, 2, 0), "y": (0, 2, 1)}[f["normal"]]
    out = []
    for u, v, n in f["plantilla"]:
        q = list(inst[:3])
        q[U] += inst[3] * u
        q[V] += inst[4] * v
        q[N] += n
        out.append(q)
    return out


def acero_en_eje(mod, plano, c, tol=0.15):
    """Barras y estribos del 3D que quedan en el plano del eje (a menos de `tol` m): [(tipo, texto, [(h, z)...], db)]."""
    padres = {e["id"]: e for e in mod["elementos"]}
    out = []
    for e in mod["elementos"]:
        if e["grupo"] != "acero":
            continue
        f, pa = e["forma"], padres.get(e.get("padre"), {})
        if pa.get("grupo") in ("losa", "perfil"):                 # la losa va en su propia hoja de despiece
            continue
        nom = GRUPO_TXT.get(pa.get("grupo"), (pa.get("grupo") or "").upper())
        tit = e["ficha"]["titulo"].split(" · ")[0].upper()
        mc = e.get("marca")
        if f["tipo"] == "barra":
            q = [_proy(pt, plano) for pt in f["puntos"]]
            if all(abs(d - c) < tol for _, _, d in q) and max(h for h, _, _ in q) - min(h for h, _, _ in q) + \
                    max(z for _, z, _ in q) - min(z for _, z, _ in q) > 0.05:
                out.append(("barra", f"{tit} ({nom})", [(h, z) for h, z, _ in q], f["db"], e["ficha"]["titulo"], mc))
        elif f["tipo"] == "estribos":
            for inst in f["instancias"]:
                if abs(_proy(inst, plano)[2] - c) < tol:
                    out.append(("estribo", f"ESTRIBOS {nom}" + (": " + dict(e['ficha']['medidas'])['Separación'].upper() if dict(e['ficha']['medidas']).get('Separación') else ""),
                                [_proy(q, plano)[:2] for q in _pts_estribo(f, inst)], f["db"], e["ficha"]["titulo"], mc))
    return out


def _traslapo(barras):
    """Primer traslapo entre los tramos 1 y 2 de una misma barra vertical: (h, z0, z1) o None."""
    import re
    por = {}
    for tipo, _, pts, _, tit, _ in barras:
        m = re.search(r"\(tramo (\d) de \d\)", tit)
        if tipo == "barra" and m and "VERTICAL" in tit.upper():
            por.setdefault(tit[:m.start()], {})[m.group(1)] = pts
    for t in por.values():
        if "1" in t and "2" in t:
            z0, z1 = min(z for _, z in t["2"]), max(z for _, z in t["1"])
            if z1 > z0:
                return (sum(h for h, _ in t["1"]) / len(t["1"]), z0, z1)
    return None


def vistas_despiece(p, mod):
    """Una vista por cada eje con muro de carga (estructural): primero los ejes en letras (y = c), luego los numerados."""
    xs, ys = _ejes(p["muros"])
    env = mod["meta"]["envolvente"]
    est = [m for m in p["muros"] if m.get("estructural")]
    en = lambda k0, k1, c: any(abs(m[k0] - c) < 0.05 and abs(m[k1] - c) < 0.05 for m in est)
    nx, ny = [str(i + 1) for i in range(len(xs))], [_letra(i) for i in range(len(ys))]
    return ([("y", c, f"EJE {ny[i]}", (env[0], env[3]), xs, nx) for i, c in enumerate(ys) if en("y0", "y1", c)] +
            [("x", c, f"EJE {nx[i]}", (env[1], env[4]), ys, ny) for i, c in enumerate(xs) if en("x0", "x1", c)])


def _escala_despiece(mod, vistas):
    env = mod["meta"]["envolvente"]
    z0, z1 = min(env[2], mod["meta"].get("terreno_z", 0)) - 0.1, max(q["z_base"] + q["H"] + q["hv"] + q["hl"] for q in mod["meta"]["niveles"].values()) + 0.1
    celda = (ZONA[2] - ZONA[0]) / 2
    return max(_escala(b - a, z1 - z0, celda - 70, ZONA[3] - ZONA[1] - 36) for *_, (a, b), _, _ in vistas), z0, z1


def _cotas_alzado(mod, pl, c, X, Y, ox, z0, z1, ejes_h):
    """Cotas del alzado: entre ejes arriba, niveles a la izquierda (fondo de cimentación, pisos terminados, fondo y tope de
    la viga de amarre) y, en cada vano que el eje corta, su marca, ancho × alto y alféizar (datos del 3D)."""
    o, yc = [], Y(z1) - 3
    m2 = lambda v: f"{v:.2f}".replace(".", ",")
    for a, b in zip(ejes_h, ejes_h[1:]):
        o.append(cota_h(X(a), X(b), yc, m2(b - a)))
    if len(ejes_h) > 2:
        o.append(cota_h(X(ejes_h[0]), X(ejes_h[-1]), yc - 5, m2(ejes_h[-1] - ejes_h[0])))
    env = mod["meta"]["envolvente"]
    zs = {round(env[2], 3), 0.0}
    niv = mod["meta"]["niveles"]
    ult = max(niv, key=int)
    for n, q in niv.items():                                  # entre pisos: viga + losa en una sola cota
        zs |= {round(q["z_base"], 3), round(q["z_base"] + q["H"], 3)}
        if n == ult:
            zs.add(round(q["z_base"] + q["H"] + q["hv"], 3))
    zs = sorted(z for z in zs if z0 - 1e-6 <= z <= z1 + 1e-6)
    xv = ox - 3
    for a, b in zip(zs, zs[1:]):
        if b - a <= 0.02:
            continue
        if Y(a) - Y(b) >= 6:
            o.append(cota_v(xv, Y(b), Y(a), m2(b - a)))
        else:                                                 # tramo corto: texto horizontal a la izquierda
            o += [L(xv, Y(b) - 1, xv, Y(a) + 1, 0.13), _tick(xv, Y(a)), _tick(xv, Y(b)),
                  T(xv - 1.2, (Y(a) + Y(b)) / 2 + 0.9, m2(b - a), TMIN, "end")]
    o.append(T(xv - 1.2, Y(0) - 1.6, "N.P.T. ±0,00", TMIN, "end"))
    k, d = (0, 1) if pl == "y" else (1, 0)                       # eje horizontal del alzado y eje normal al plano
    for e in mod["elementos"]:
        f = e["forma"]
        if e["grupo"] != "abertura" or f.get("tipo") != "caja" or not (f["min"][d] - 0.1 <= c <= f["max"][d] + 0.1):
            continue
        m = dict(e["ficha"]["medidas"])
        xm, zb, zt = X((f["min"][k] + f["max"][k]) / 2), f["min"][2], f["max"][2]
        alf = zb - niv.get(e["piso"], niv.get(str(e["piso"]), {"z_base": 0}))["z_base"]
        lineas = [e.get("ref") or "", f"{m.get('Ancho', '')}×{m.get('Alto', '')}".replace(" m", "")]
        if alf > 0.05:
            lineas.append(f"alf. {m2(alf)}")
        for i, t in enumerate(lineas):
            o.append(T(xm, Y(zt) + 4 + i * 3.2, t, TMIN, "middle", negrita=i == 0, up=False))
    return o


def _hoja_despiece(p, mod, vistas, esc):
    """Elevación del refuerzo de hasta dos ejes por hoja, con el acero del modelo 3D. Devuelve (trazos, marcas dibujadas)."""
    den, z0, z1 = esc
    celda = (ZONA[2] - ZONA[0]) / 2
    s, o, dib = 1000 / den, [], set()
    for k, (pl, c, nombre, (h0, h1), ejes_h, noms) in enumerate(vistas):
        ox, oy = ZONA[0] + k * celda + 8, ZONA[1] + 14
        X, Y = (lambda h: ox + (h - h0) * s), (lambda z: oy + (z1 - z) * s)
        for e in mod["elementos"]:                                 # contorno del concreto y del muro, en gris
            if e["grupo"] in SIN_CORTE or e["grupo"] in ("teja", "correa", "cuchilla", "viga_cierre", "contrapiso"):
                continue
            for pol in corte_elemento(e["forma"], pl, c):
                if min(z for _, z in pol) > z1:
                    continue
                pts = _puntos([(X(h), Y(min(z, z1))) for h, z in pol])
                o.append(f'<polygon points="{pts}" fill="{"url(#ladrillo)" if e["grupo"] in ("muro", "divisorio") else "none"}" stroke="#888" stroke-width="0.15"/>')
        ac = acero_en_eje(mod, pl, c)
        dib.update(m.strip() for *_, mc in ac if mc for m in mc.split(","))
        rep, marcas = {}, {}
        for tipo, txt, pts, db, _, mc in ac:
            if mc:
                marcas.setdefault(txt, set()).update(m.strip() for m in mc.split(","))
            q = [(X(h), Y(z)) for h, z in pts if z <= z1 + 0.05]
            if len(q) < 2:
                continue
            o.append(f'<polyline points="{_puntos(q)}" fill="none" stroke="#000" stroke-width="{0.2 if tipo == "estribo" else max(0.35, db * s):.2f}"/>')
            d = max(q, key=lambda r: r[0])                          # guía desde el punto más cercano al texto
            if txt not in rep or d[0] > rep[txt][0]:
                rep[txt] = d
        tr = _traslapo(ac)
        if tr:
            o.append(cota_v(X(tr[0]) - 3, Y(tr[2]), Y(tr[1]), f"TRASLAPO {round((tr[2] - tr[1]) * 1000)} mm"))
        for i, h in enumerate(ejes_h):
            o += [L(X(h), Y(z0) + 1, X(h), Y(z1) - 1, 0.13, EJE), burbuja(X(h), Y(z0) + 6, noms[i])]
        o += _cotas_alzado(mod, pl, c, X, Y, ox, z0, z1, ejes_h)
        xr = ox + (h1 - h0) * s + 6
        def _con_marca(t):
            m = sorted(marcas.get(t, ()))
            return t + (f" [{', '.join(m[:4])}{' …' if len(m) > 4 else ''}]" if m else "")
        ll, _ = _rotulos(list((pt, _con_marca(t)) for t, pt in rep.items())[:14], xr, oy, ancho=30)
        o += ll
        cx, yb = ox + (h1 - h0) * s / 2, Y(z0) + 16
        o += [T(cx, yb, f"ELEVACIÓN DEL REFUERZO · {nombre}", 3.2, "middle", negrita=True), L(cx - 30, yb + 1.2, cx + 30, yb + 1.2, 0.35),
              T(cx, yb + 5, f"ESCALA 1:{den}" if ac else f"ESCALA 1:{den} · SIN ACERO EN ESTE EJE", 2.2, "middle")]
    return o, dib


def viguetas_tipo(mod, q=None):
    """Viguetas del 3D agrupadas por su tipo de app/cantidades.py (VT…; sin `q`, por (nivel, luz)):
    [{piso, luz, tipo, n, barras[(titulo, marca, puntos (h, z))], estribos, losa}]. Vigueta tipo = la primera del grupo
    (un solo tramo); n = piezas del tipo (o viguetas del grupo: una barra inferior principal por vigueta)."""
    tipo_de = {b["marca"]: (b.get("tipo"), b.get("piezas")) for b in q["acero"]["barras"]} if q else {}
    padres = {e["id"]: e for e in mod["elementos"]}
    de_losa = [e for e in mod["elementos"] if e["grupo"] == "acero" and padres.get(e.get("padre"), {}).get("grupo") == "losa"
               and e["ficha"]["titulo"].startswith(("Vigueta", "Estribos de vigueta"))]
    grupos = {}
    for e in de_losa:
        if e["forma"]["tipo"] == "barra":
            luz = dict(e["ficha"]["medidas"]).get("Luz del paño (a ejes)", "?")
            tp = tipo_de.get(e.get("marca"), (None, None))[0]
            grupos.setdefault((e["piso"], tp or luz), []).append(e)
    out = []
    for (piso, clave), barras in grupos.items():
        luz = dict(barras[0]["ficha"]["medidas"]).get("Luz del paño (a ejes)", "?")
        tp, piezas = tipo_de.get(barras[0].get("marca"), (None, None))
        a = barras[0]["forma"]["puntos"]
        k = 0 if abs(a[-1][0] - a[0][0]) > abs(a[-1][1] - a[0][1]) else 1      # eje de la luz
        t = 1 - k
        lo, hi = sorted((a[0][k], a[-1][k]))
        c = a[0][t]
        en = lambda q: abs(q[t] - c) < 0.05 and lo - 0.05 <= q[k] <= hi + 0.05     # la superior pasa db + 3 mm a la inferior
        rep = [(e["ficha"]["titulo"], e.get("marca"), [(q[k], q[2]) for q in e["forma"]["puntos"]])
               for e in barras if all(en(q) for q in e["forma"]["puntos"])]
        est = [(e.get("marca"), [(q[k], q[2]) for q in _pts_estribo(e["forma"], inst)])
               for e in de_losa if e["forma"]["tipo"] == "estribos" and e["piso"] == piso
               for inst in e["forma"]["instancias"] if en(inst)]
        out.append({"piso": piso, "luz": luz, "tipo": tp, "n": piezas or sum(e["ficha"]["titulo"] == barras[0]["ficha"]["titulo"] for e in barras),
                    "barras": rep, "estribos": est, "losa": padres[barras[0]["padre"]]["forma"]})
    return sorted(out, key=lambda v: (v["piso"], v["tipo"] or "", v["luz"]))


def geometria_marcas(mod):
    """{marca: (puntos 3D de una pieza, db)} desde el modelo 3D: app/cantidades.py escribe la marca en cada barra del 3D,
    así la figura sale de la geometría de fabricación y no del texto de la forma. Las mallas («rectas») no entran: son
    barras rectas y se dibujan con su largo."""
    out = {}
    for e in mod["elementos"]:
        if e["grupo"] != "acero" or not e.get("marca"):
            continue
        f = e["forma"]
        pts = f["puntos"] if f["tipo"] == "barra" else _pts_estribo(f, f["instancias"][0]) if f["tipo"] == "estribos" else None
        if pts:
            for m in e["marca"].split(","):
                out.setdefault(m.strip(), (pts, f["db"]))
    return out


def _cruce(p1, u1, p2, u2):
    """Punto medio de los puntos más cercanos de dos rectas 3D (dos lados consecutivos de una barra: se cortan)."""
    w = [a - b for a, b in zip(p1, p2)]
    b = sum(x * y for x, y in zip(u1, u2))
    d, e = sum(x * y for x, y in zip(u1, w)), sum(x * y for x, y in zip(u2, w))
    den = 1 - b * b
    if den < 1e-12:
        return list(p1)
    s, t = (b * e - d) / den, (e - b * d) / den
    return [(x + s * a + y + t * c) / 2 for x, a, y, c in zip(p1, u1, p2, u2)]


def figura_barra(pts, db, largo=None):
    """Lados rectos de la barra (los dobleces, segmentos cortos, se descartan, como en app/cantidades.py), en el plano de
    sus dos ejes con más recorrido: [(largo m, dirección 2D)] y los ángulos de doblez en grados. Cada largo va al eje
    de la barra entre los cruces de sus lados (sin descontar el doblez), como se acota en un despiece. Sin `pts`, una
    recta de `largo`."""
    if not pts:
        return [(largo or 0, (1.0, 0.0), largo or 0)], []
    lados = []                                                   # [largo, u, inicio, fin]
    for a, b in zip(pts, pts[1:]):
        lg = math.dist(a, b)
        if lg < 1e-9:
            continue
        u = tuple((y - x) / lg for x, y in zip(a, b))
        if lados and sum(x * y for x, y in zip(u, lados[-1][1])) > 0.9999:
            lados[-1][0] += lg
            lados[-1][3] = b
        else:
            lados.append([lg, u, a, b])
    lados = [x for x in lados if x[0] > 3 * db] or [[math.dist(pts[0], pts[-1]), (1.0, 0.0, 0.0), pts[0], pts[-1]]]
    vert = [lados[0][2]] + [_cruce(a[3], a[1], b[2], b[1]) for a, b in zip(lados, lados[1:])] + [lados[-1][3]]
    peso = [sum(abs(u[i]) * lg for lg, u, *_ in lados) for i in range(3)]
    i, j = sorted(range(3), key=lambda k: -peso[k])[:2]
    angulos = [round(math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a[1], b[1])))))) / 5) * 5
               for a, b in zip(lados, lados[1:])]
    out = []
    for k, (_, u, *_) in enumerate(lados):
        v = (u[i], u[j])
        n = math.hypot(*v) or 1.0
        out.append((math.dist(vert[k], vert[k + 1]), (v[0] / n, v[1] / n), lados[k][0]))
    return out, angulos


def _esquema(lados, w, h):
    """Puntos (en el papel) de la figura sin escala: cada lado al menos el 22 % del mayor para que las patas se vean;
    centrada en una caja w × h. Devuelve (puntos, escala usada)."""
    mx = max(lg for lg, *_ in lados) or 1.0
    q = [(0.0, 0.0)]
    for lg, (ux, uy), *_ in lados:
        d = max(lg, 0.22 * mx)
        q.append((q[-1][0] + ux * d, q[-1][1] - uy * d))          # z hacia arriba en el papel
    xs, ys = [x for x, _ in q], [y for _, y in q]
    ex, ey = max(xs) - min(xs), max(ys) - min(ys)
    k = min(w / ex if ex > 1e-9 else 1e9, h / ey if ey > 1e-9 else 1e9)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return [(w / 2 + (x - cx) * k, h / 2 + (y - cy) * k) for x, y in q], k


def croquis_svg(lados, w=150, h=30):
    """Croquis pequeño (sin cotas) para la columna «Figura» de la tabla de aceros: SVG en línea, en px del cuadro."""
    q, _ = _esquema(lados, w - 8, h - 8)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="-4 -4 {w} {h}" style="display:block;width:{w}px;height:{h}px;min-width:0">'
            f'<polyline points="{_puntos(q)}" fill="none" stroke="#000" stroke-width="3" stroke-linejoin="round"/></svg>')


def cuadre_despiece(q, dib):
    """Nota de cuadre: kg de las marcas que salen en el despiece contra el total de la tabla de aceros."""
    a = q["acero"]
    kg = sum(b["kg"] for b in a["barras"] if b["marca"] in dib)
    falta = [b["marca"] for b in a["barras"] if b["marca"] not in dib]
    txt = (f"CUADRE: LAS MARCAS DEL DESPIECE SUMAN {_g(round(kg, 1))} kg DE {_g(round(a['total_kg'], 1))} kg DE LA TABLA DE ACEROS"
           " (MISMO TOTAL, REDONDEADO A 0,1 kg SOLO AL MOSTRARLO)")
    return txt + (f"; SIN ELEVACIÓN (SOLO EN LA TABLA, NO ESTÁN SOBRE UN EJE CON MURO DE CARGA): {', '.join(falta[:12])}{' …' if len(falta) > 12 else ''}." if falta else ".")


# ---------------------------------------------------------------- despiece en cajón (vigas y columnetas), como un plano de taller
# Cada viga o columneta tipo va en un cajón: el acero «extraído» en carriles a escala (con sus ganchos), los estribos como una
# fila de marcas con «n e @ s», la sección A-A y la figura del estribo. Los rótulos van sobre la barra (sin guías que se crucen).
CAJ_IZQ, CAJ_DER = 30, 50              # mm: panel del nombre y zona de sección + estribo
CARTILLA_X = 286                       # mm: la cartilla de la hoja va a la derecha de los cajones
COL_ANCHO = 66                         # mm: ancho del cajón de una columneta
PREF = {"cimiento": "VC", "viga": "VA", "dintel": "D"}
NOM_PIEZA = {"cimiento": "VIGA DE CIMENTACIÓN", "viga": "VIGA DE AMARRE", "dintel": "DINTEL"}


def _cm(v):
    return _g(round(v * 100, 1))


def _marca1(a):
    return a["marca"].split(",")[0].strip()


def _hijos(mod):
    h = {}
    for e in mod["elementos"]:
        if e["grupo"] == "acero" and e.get("marca"):
            h.setdefault(e.get("padre"), []).append(e)
    return h


def _lado_largo(pts):
    """(a, b) del tramo recto más largo de una barra."""
    return max(zip(pts, pts[1:]), key=lambda ab: math.dist(*ab))


def zonas_estribos(pos):
    """Estribos agrupados por separación igual (cm redondeado): [(desde, hasta, n, s_cm)]. El estribo que separa dos zonas
    cuenta en la primera, así la suma de n es el total."""
    pos = sorted(pos)
    if len(pos) < 2:
        return [(pos[0], pos[0], len(pos), None)] if pos else []
    out = []
    for a, b in zip(pos, pos[1:]):
        s = round((b - a) * 100)
        if out and out[-1][3] == s:
            d, _, n, _ = out[-1]
            out[-1] = (d, b, n + 1, s)
        else:
            out.append((a, b, 1 if out else 2, s))
    return out


def nivel(x, y, txt):
    """Marca de nivel: triángulo con la punta en (x, y), mitad rellena, y el texto a la derecha."""
    return (f'<path d="M{x - 1.6:.2f},{y - 2.2:.2f} L{x + 1.6:.2f},{y - 2.2:.2f} L{x:.2f},{y:.2f} Z" fill="none" stroke="#000" stroke-width="0.18"/>'
            f'<path d="M{x - 1.6:.2f},{y - 2.2:.2f} L{x:.2f},{y - 2.2:.2f} L{x:.2f},{y:.2f} Z" fill="#000"/>' + T(x + 2, y - 0.5, txt, TMIN, up=False))


def _pieza_viga(e, kids):
    mn, mx = e["forma"]["min"], e["forma"]["max"]
    k = 0 if mx[0] - mn[0] >= mx[1] - mn[1] else 1
    barras, est, todas, copias = {}, None, [], {}
    zm = (mn[2] + mx[2]) / 2
    for a in kids:
        f, m = a["forma"], _marca1(a)
        if f["tipo"] == "barra":
            ll = _lado_largo(f["puntos"])
            capa = "SUP." if (ll[0][2] + ll[1][2]) / 2 > zm else "INF."      # la posición importa: cada capa va aparte
            barras.setdefault((m, capa), ([(q[k], q[2]) for q in f["puntos"]], f["db"], f["puntos"]))
            todas.append(f["puntos"])
            copias.setdefault(m, []).append(f["puntos"])
            copias.setdefault((m, capa), []).append(f["puntos"])
        elif f["tipo"] == "estribos":
            est = (m, [inst[k] for inst in f["instancias"]], f)
    return {"e": e, "k": k, "t": 1 - k, "h0": mn[k], "h1": mx[k], "zb": mn[2], "zt": mx[2], "b": mx[1 - k] - mn[1 - k],
            "barras": barras, "est": est, "todas": todas, "copias": copias}


def despiece_piezas(p, mod, q):
    """Vigas (cimentación, amarre y dinteles) agrupadas por despiece idéntico y columnetas agrupadas por pila de tipos
    (el tipo de app/cantidades.py en cada piso). Devuelve (vigas [[pieza, ...]], columnas [(tipos, [(xy, [elementos])])])."""
    fila = {b["marca"]: b for b in q["acero"]["barras"]}
    hijos = _hijos(mod)
    vigas = {}
    for e in mod["elementos"]:
        if e["grupo"] in PREF and hijos.get(e["id"]):
            v = _pieza_viga(e, hijos[e["id"]])
            ms = list(dict.fromkeys(m for m, _ in v["barras"])) + ([v["est"][0]] if v["est"] else [])
            v["filas"] = [fila[m] for m in ms if m in fila]
            if not v["filas"]:
                continue
            firma = (e["grupo"], e["piso"], round(v["b"], 3), round(v["zt"] - v["zb"], 3),
                     tuple(sorted((b["diam"], b["n"], b["largo_m"], b["forma"]) for b in v["filas"])),
                     len(v["est"][1]) if v["est"] else 0)
            vigas.setdefault(firma, []).append(v)
    pilas = {}
    for e in mod["elementos"]:
        if e["grupo"] == "columna":
            mn, mx = e["forma"]["min"], e["forma"]["max"]
            pilas.setdefault((round((mn[0] + mx[0]) / 2, 2), round((mn[1] + mx[1]) / 2, 2)), []).append(e)
    cols = {}
    for xy, es in pilas.items():
        es.sort(key=lambda e: e["forma"]["min"][2])
        tipos = []
        for e in es:
            est = [a for a in hijos.get(e["id"], []) if a["forma"]["tipo"] == "estribos"]
            tipos.append(fila.get(_marca1(est[0]), {}).get("tipo") if est else None)
        if any(tipos):
            cols.setdefault(tuple(tipos), []).append((xy, es))
    orden = {"cimiento": 0, "viga": 1, "dintel": 2}
    gv = sorted(vigas.values(), key=lambda g: (g[0]["e"]["piso"], orden[g[0]["e"]["grupo"]]))
    nd = {}
    for g in gv:                                                  # dinteles: un tipo por despiece igual (D1-T1, D1-T2…)
        if g[0]["e"]["grupo"] == "dintel":
            n = nd[g[0]["e"]["piso"]] = nd.get(g[0]["e"]["piso"], 0) + 1
            g[0]["nombre"] = f"D{g[0]['e']['piso']}-T{n}"
    return (gv,
            sorted(cols.items(), key=lambda kv: [t or "" for t in kv[0]]))


def marcas_planta(gv, gc):
    """Marcas de pieza para las plantas: {"cim": [...], n: [(x, y, horizontal, nombre)], "cols": {(x, y, piso): tipo CT}}.
    El nombre es el del cajón de despiece (VC, VA, D) y el tipo CT el de la columneta en ese piso."""
    out = {"cols": {}}
    for g in gv:
        nom = _nombre_viga(g[0])[0]
        for v in g:
            e = v["e"]
            mn, mx = e["forma"]["min"], e["forma"]["max"]
            h = mx[0] - mn[0] >= mx[1] - mn[1]
            cy, cx = (mn[1] + mx[1]) / 2, (mn[0] + mx[0]) / 2
            seg = (mn[0], cy, mx[0], cy) if h else (cx, mn[1], cx, mx[1])
            k = "cim" if e["grupo"] == "cimiento" else ("dint", e["piso"]) if e["grupo"] == "dintel" else e["piso"]
            out.setdefault(k, []).append((seg, h, nom))
    for tipos, lst in gc:
        for (x, y), es in lst:
            for e, t in zip(es, tipos):
                if t:
                    out["cols"][(round(x, 1), round(y, 1), e["piso"])] = t
    return out


def _nombre_viga(v):
    e, f = v["e"], v["filas"][0]
    if v.get("nombre"):
        return v["nombre"], str(f.get("ejes", "")).split("/")[0].strip()
    ej = str(f.get("ejes", ""))
    eje = ej.split("/")[-1].strip()
    pref = PREF[e["grupo"]] + ("" if e["grupo"] == "cimiento" else str(e["piso"]))
    return f"{pref}-{eje}", ej.split("/")[0].strip()


def _carriles(items, sep=2.0):
    """items [(x0, x1, clave)] en el papel → {clave: carril}: dos rótulos o barras no comparten carril si se tocan."""
    fin, out = [], {}
    for x0, x1, key in sorted(items):
        for i, f in enumerate(fin):
            if x0 > f + sep:
                fin[i], out[key] = x1, i
                break
        else:
            fin.append(x1)
            out[key] = len(fin) - 1
    return out


def _txt_barra(f, pts3, db, reparto=""):
    """Rótulo de la barra extraída y sus lados [(largo recto m, dir, recto)] (largos rectos, como la figura de la cartilla)."""
    lados, _ = figura_barra(pts3, db, f["largo_m"])
    lados = [(r, u, r) for _, u, r in lados]
    recto = max(lg for lg, *_ in lados)
    cant = f"{f['n_por_pieza']} {f['diam']} (×{f['piezas']} = {f['n']})" if f.get("tipo") else f"{f['n']} {f['diam']}"
    largo = _g(round(f["largo_m"] * 100)) if len(lados) == 1 else f"{_cm(recto)}/{_g(round(f['largo_m'] * 100))}"
    return f"{cant}{reparto} · {f['marca']} · L={largo}", lados


def _seg_lado(i, n_lados, n_pts):
    """Tramo de la polilínea que corresponde al lado i: la polilínea puede traer puntos del doblez, así que el primer lado
    es el primer tramo, el último lado el último tramo y los demás conservan su índice."""
    return 0 if i == 0 else n_pts - 2 if i == n_lados - 1 else min(i, n_pts - 2)


def _rotulos_lados(q, lados, arriba):
    """Largo (cm) de cada lado corto (gancho o pata) junto a él; el lado largo va en el rótulo L = recto/total."""
    o, mx = [], max(lg for lg, *_ in lados)
    for i, (lg, *_r) in enumerate(lados):
        if lg == mx or i + 1 >= len(q):
            continue
        j = _seg_lado(i, len(lados), len(q))
        (x1, y1), (x2, y2) = q[j], q[j + 1]
        lado = -1 if i == 0 else 1
        o.append(T((x1 + x2) / 2 + 1.3 * lado, (y1 + y2) / 2 + 0.9, _cm(lg), TMIN, "end" if lado < 0 else "start", up=False))
    return o


def _seccion_cajon(x, y, ancho, alto, b, h, barras_th, est, db_est):
    """Sección A-A dentro de ancho × alto mm: concreto, estribo (de los a, b del 3D), barras en su posición real y cotas en cm.
    Devuelve (trazos, alto usado)."""
    sc = min((ancho - 10) / b, (alto - 12) / h)
    B, H = b * sc, h * sc
    ox, oy = x + 7, y + 4
    o = [T(ox + B / 2, y + 1.5, "A-A", TMIN, "middle", negrita=True),
         R(ox, oy, B, H, 0.35, "url(#concreto)")]
    if est:
        a2, b2 = est["a"] * sc, est["b"] * sc
        o.append(f'<rect x="{ox + B / 2 - a2:.2f}" y="{oy + H / 2 - b2:.2f}" width="{2 * a2:.2f}" height="{2 * b2:.2f}" rx="{max(0.4, db_est * 2 * sc):.2f}" '
                 f'fill="none" stroke="#000" stroke-width="0.3"/>')
    for u, v, db in barras_th:
        o.append(f'<circle cx="{ox + B / 2 + u * sc:.2f}" cy="{oy + H / 2 - v * sc:.2f}" r="{max(0.45, db / 2 * sc):.2f}" fill="#000"/>')
    o += [cota_h(ox, ox + B, oy + H + 3, _cm(b)), cota_v(ox - 3, oy, oy + H, _cm(h))]
    return o, H + 9


def _estribo_cajon(x, y, est, db, fila, n):
    """Figura del estribo extraído (medida exterior en cm y gancho a 135°) y su cantidad."""
    wx, hz = 2 * est["a"] + db, 2 * est["b"] + db
    k = 12 / max(wx, hz)
    W, H = wx * k, hz * k
    o = [R(x, y, W, H, 0.35, extra=' rx="0.8"'), L(x + W - 0.6, y + 0.6, x + W - 3, y + 3, 0.35), L(x + W - 1.6, y + 0.3, x + W - 3.8, y + 2.5, 0.35),
         T(x + W / 2, y - 0.8, _cm(wx), TMIN, "middle"), T(x - 0.8, y + H / 2 + 0.9, _cm(hz), TMIN, "end"),
         T(x, y + H + 3.4, f"{fila['diam']} · {fila['marca']}", TMIN, up=False),
         T(x, y + H + 6.6, f"Lc={_g(round(fila['largo_m'] * 100))} · G=135°", TMIN, up=False),
         T(x, y + H + 10.2, f"CANTIDAD: {n}", TMIN, negrita=True)]
    return o


def _ejes_cruzan(p, v):
    xs, ys = _ejes(p["muros"])
    nombres = [(c, str(i + 1)) for i, c in enumerate(xs)] if v["k"] == 0 else [(c, _letra(i)) for i, c in enumerate(ys)]
    return [(c, n) for c, n in nombres if v["h0"] - 0.02 <= c <= v["h1"] + 0.02]


def _apoyos_viga(mod, v):
    """Columnetas que llegan a la viga (para marcar sus caras en el cajón): [(desde, hasta)] a lo largo de la viga."""
    k, t = v["k"], v["t"]
    mn, mx = v["e"]["forma"]["min"], v["e"]["forma"]["max"]
    out = []
    for e in mod["elementos"]:
        if e["grupo"] != "columna":
            continue
        a, b = e["forma"]["min"], e["forma"]["max"]
        if a[t] < mx[t] - 0.01 and b[t] > mn[t] + 0.01 and a[k] < v["h1"] and b[k] > v["h0"] and a[2] <= v["zt"] + 0.05 and b[2] >= v["zb"] - 0.05:
            out.append((a[k], b[k]))
    return sorted(set(out))


def cajon_viga(p, mod, x0, y0, W, grupo, s):
    """Cajón de una viga tipo (todas las del grupo tienen el mismo despiece). Devuelve (trazos, alto, marcas)."""
    v = grupo[0]
    hs = [h for pts, *_ in v["barras"].values() for h, _ in pts]
    h0, h1 = min([v["h0"]] + hs), max([v["h1"]] + hs)
    xa = x0 + CAJ_IZQ + 6
    X = lambda h: xa + (h - h0) * s
    fila = {f["marca"]: f for f in v["filas"]}
    zm = (v["zb"] + v["zt"]) / 2
    sup, inf, rot = [], [], {}
    for m, (pts, db, p3) in v["barras"].items():
        mc, capa = m
        a, b = _lado_largo(pts)
        n_capa = fila[mc]["n"] * len(v["copias"][m]) // len(v["copias"][mc])        # barras de esta marca en esta capa
        txt, lados = _txt_barra(dict(fila[mc], n=n_capa), p3, db, " " + capa)
        rot[m] = (txt, lados, max((X(pts[0][0]) + X(pts[-1][0])) / 2, xa + len(txt) * 0.71))
        lw = len(txt) * 1.42
        xm = max((X(pts[0][0]) + X(pts[-1][0])) / 2, xa + lw / 2)
        caja = (min(X(min(h for h, _ in pts)), xm - lw / 2) - 3, max(X(max(h for h, _ in pts)), xm + lw / 2) + 3, m)
        (sup if capa == "SUP." else inf).append(caja)
    cs, ci = _carriles(sup), _carriles(inf)
    ns, ni = max(cs.values(), default=-1) + 1, max(ci.values(), default=-1) + 1

    def traslapos(capa):                                          # [(desde, hasta)] donde dos barras de la capa se solapan
        iv = sorted((min(h for h, _ in pts), max(h for h, _ in pts)) for (_, c), (pts, *_r) in v["barras"].items() if c == capa)
        return [(b0, a1) for (a0, a1), (b0, b1) in zip(iv, iv[1:]) if a1 - b0 > 0.05]
    tl_s, tl_i = traslapos("SUP."), traslapos("INF.")
    zon = zonas_estribos(v["est"][1]) if v["est"] else []
    # rótulos de zonas de estribos, apilados si se tocan
    zr = _carriles([(X((d + h) / 2) - len(f"{n}e@{sp}") * 0.75, X((d + h) / 2) + len(f"{n}e@{sp}") * 0.75, i)
                    for i, (d, h, n, sp) in enumerate(zon)], 0.6)
    nz = max(zr.values(), default=-1) + 1
    o, y = [], y0 + 4
    y_sup = [y + 4 + i * 7 for i in range(ns)]
    y = y + ns * 7 + 2
    yl_s = y + 1.5
    y += 5 if tl_s else 0
    y_zon = y + nz * 3.0
    y = y_zon + 4.5
    y_inf = [y + 4 + i * 7 for i in range(ni)]
    y += ni * 7 + 1
    yl_i = y + 1.5
    y += (5 if tl_i else 0) + 2
    yd = y + 2                                                   # cotas entre ejes
    yb = yd + 7                                                  # burbujas
    alto_izq = yb + 5 - y0
    # sección y estribo a la derecha
    xs = x0 + W - CAJ_DER
    hc = (v["h0"] + v["h1"]) / 2
    th = []
    for pts in v["todas"]:
        a, b = _lado_largo(pts)
        if min(a[v["k"]], b[v["k"]]) - 1e-6 <= hc <= max(a[v["k"]], b[v["k"]]) + 1e-6:
            th.append(((a[v["t"]] + b[v["t"]]) / 2 - (v["e"]["forma"]["min"][v["t"]] + v["e"]["forma"]["max"][v["t"]]) / 2,
                       (a[2] + b[2]) / 2 - zm, list(v["barras"].values())[0][1]))
    est_f = v["est"][2] if v["est"] else None
    sec, hsec = _seccion_cajon(xs, y0 + 2, 26, 30, v["b"], v["zt"] - v["zb"], th, est_f, est_f["db"] if est_f else 0)
    o += sec
    if est_f:
        o += _estribo_cajon(xs + 31, y0 + 9, est_f, est_f["db"], fila[v["est"][0]], len(v["est"][1]))
    H = max(alto_izq, hsec + 24, 34)
    # caja y panel del nombre
    nom, entre = _nombre_viga(v)
    o += [f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{W:.2f}" height="{H:.2f}" rx="3" fill="none" stroke="#000" stroke-width="0.35"/>',
          f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{CAJ_IZQ:.2f}" height="{H:.2f}" rx="3" fill="none" stroke="#000" stroke-width="0.25"/>',
          T(x0 + CAJ_IZQ / 2, y0 + 9, nom, 4, "middle", negrita=True),
          T(x0 + CAJ_IZQ / 2, y0 + 14, NOM_PIEZA[v["e"]["grupo"]], TMIN, "middle"),
          T(x0 + CAJ_IZQ / 2, y0 + 18, f"B={_cm(v['b'])} H={_cm(v['zt'] - v['zb'])}", TMIN, "middle", up=False),
          T(x0 + CAJ_IZQ / 2, y0 + H - 3, "ES 1 VIGA" if len(grupo) == 1 else f"SON {len(grupo)} VIGAS", TMIN, "middle", color="#555")]
    o.append(T(x0 + CAJ_IZQ / 2, y0 + 22, f"ESC. 1:{round(1000 / s)}", TMIN, "middle"))
    for i, g in enumerate(grupo[:5]):
        f2 = g["filas"][0]
        o.append(T(x0 + CAJ_IZQ / 2, y0 + 26 + i * 3.2, str(f2.get("ejes", "")) if len(grupo) > 1 or g.get("nombre") else f"EJES {_nombre_viga(g)[1]}",
                   TMIN, "middle", up=False))
    ytop, ybot = y0 + 2, y - 1
    for a, b in _apoyos_viga(mod, v):                                  # caras de las columnetas que llegan a la viga
        for y1, y2 in ((ytop, y_zon - nz * 3.0 - 2.4), (y_zon + 0.4, ybot)):
            if y2 > y1:
                o.append(f'<rect x="{X(a):.2f}" y="{y1:.2f}" width="{(b - a) * s:.2f}" height="{y2 - y1:.2f}" fill="#eee" stroke="none"/>')
                o += [L(X(a), y1, X(a), y2, 0.13), L(X(b), y1, X(b), y2, 0.13)]
    ej = _ejes_cruzan(p, dict(v, h0=h0, h1=h1))
    for c, n in ej:
        o += [L(X(c), ytop, X(c), yb - 3, 0.13, EJE), burbuja(X(c), yb, n)]
    for (c1, _), (c2, _) in zip(ej, ej[1:]):
        o.append(cota_h(X(c1), X(c2), yd, _cm(c2 - c1)))
    o.append(T(X(v["h0"]) - 1, yd - 0.7, "cm", TMIN, "end", up=False))
    # barras extraídas, en su carril, a escala real con sus ganchos
    for lista, car, ys, arriba in ((sup, cs, y_sup, True), (inf, ci, y_inf, False)):
        for *_, m in lista:
            pts, db, p3 = v["barras"][m]
            a, b = _lado_largo(pts)
            zp = (a[1] + b[1]) / 2
            yl = ys[car[m]]
            q = [(X(h), yl - (z - zp) * s) for h, z in pts]
            o.append(f'<polyline points="{_puntos(q)}" fill="none" stroke="#1f3f9f" stroke-width="0.5" stroke-linejoin="round"/>')
            txt, lados, xt = rot[m]
            o.append(T(xt, yl - 1.2, txt, TMIN, "middle", up=False))
            o += _rotulos_lados(q, lados, arriba)
    for tl, yl in ((tl_s, yl_s), (tl_i, yl_i)):                  # cota de cada traslapo, bajo su capa
        for a, b in tl:
            o.append(cota_h(X(a), X(b), yl, f"TRASLAPO {_cm(b - a)}"))
    # estribos: una marca por estribo y «n e @ s» por zona
    if v["est"]:
        for h in v["est"][1]:
            o.append(L(X(h), y_zon + 0.6, X(h), y_zon + 2.6, 0.15))
        for i, (d, h, n, sp) in enumerate(zon):
            if i not in zr:
                continue
            o.append(T(X((d + h) / 2), y_zon - 0.6 - zr[i] * 3.0, f"{n}e@{sp}" if sp else f"{n}e", TMIN, "middle", up=False))
    # marca del corte A-A
    xc = X(hc)
    o += [L(xc, ytop - 1, xc, ytop + 1.5, 0.35), L(xc, ybot - 1.5, xc, ybot + 1, 0.35), T(xc + 1, ytop + 1, "A", TMIN), T(xc + 1, ybot + 0.5, "A", TMIN)]
    return o, H, {f2["marca"]: (f"{nom} ({f2.get('ejes', '')})" if len(grupo) > 1 else nom) for g in grupo for f2 in g["filas"]}


def _barras_columna(mod, es):
    """Barras verticales que pasan por la pila de columnetas (de cualquier padre): [(marca, puntos, db)]."""
    mn, mx = es[0]["forma"]["min"], es[0]["forma"]["max"]
    out = []
    for e in mod["elementos"]:
        if e["grupo"] != "acero" or e["forma"]["tipo"] != "barra" or not e.get("marca"):
            continue
        a, b = _lado_largo(e["forma"]["puntos"])
        if abs(b[2] - a[2]) > 0.5 and all(mn[i] - 0.02 <= a[i] <= mx[i] + 0.02 and mn[i] - 0.02 <= b[i] <= mx[i] + 0.02 for i in (0, 1)):
            out.append((_marca1(e), e["forma"]["puntos"], e["forma"]["db"]))
    return out


def cajon_columna(mod, q, x0, y0, tipos, pila, s, alto):
    """Cajón vertical de una pila de columnetas tipo: elevación con vigas que la cruzan y niveles, estribos por zona, las
    barras extraídas a la derecha (a escala, con ganchos) y la sección con su estribo. Devuelve (trazos, marcas)."""
    xy, es = pila[0]
    fila = {b["marca"]: b for b in q["acero"]["barras"]}
    hijos = _hijos(mod)
    mn, mx = es[0]["forma"]["min"], es[0]["forma"]["max"]
    k = 0 if mx[0] - mn[0] >= mx[1] - mn[1] else 1
    bm = mx[k] - mn[k]
    uc = (mn[k] + mx[k]) / 2
    barras = _barras_columna(mod, es)
    vigas = [e for e in mod["elementos"] if e["grupo"] in ("viga", "cimiento")
             and all(e["forma"]["min"][i] - 0.01 <= xy[i] <= e["forma"]["max"][i] + 0.01 for i in (0, 1))]
    zs = [qq[2] for _, pts, _ in barras for qq in pts] + [z for e in vigas for z in (e["forma"]["min"][2], e["forma"]["max"][2])] + \
         [z for e in es for z in (e["forma"]["min"][2], e["forma"]["max"][2])]
    zlo, zhi = min(zs), max(zs)
    ytop = y0 + 14
    Y = lambda z: ytop + (zhi - z) * s
    xc, Bw = x0 + 22, 5.0
    Xu = lambda u: xc + (u - uc) / bm * Bw
    nom = " / ".join(t for t in tipos if t)
    n = len(pila)
    o = [f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{COL_ANCHO - 2:.2f}" height="{alto:.2f}" rx="3" fill="none" stroke="#000" stroke-width="0.35"/>',
         T(x0 + 3, y0 + 6, nom, 3.4, negrita=True),
         T(x0 + 3, y0 + 10, ("ES 1 COLUMNETA" if n == 1 else f"SON {n} COLUMNETAS") + f" · {_cm(bm)}×{_cm(mx[1 - k] - mn[1 - k])} cm (COMO LA SECCIÓN)", TMIN, up=False)]
    for e in vigas:                                               # vigas que cruzan: banda con roturas
        z0, z1 = e["forma"]["min"][2], e["forma"]["max"][2]
        x1, x2 = xc - Bw / 2 - 6, xc + Bw / 2 + 6
        o += [f'<rect x="{x1:.2f}" y="{Y(z1):.2f}" width="{x2 - x1:.2f}" height="{(z1 - z0) * s:.2f}" fill="url(#concreto)" stroke="none"/>',
              L(x1, Y(z1), x2, Y(z1), 0.3), L(x1, Y(z0), x2, Y(z0), 0.3), _rotura(x1, Y(z1), x1, Y(z0), 1.0, 0.8), _rotura(x2, Y(z1), x2, Y(z0), 1.0, 0.8)]
    for e in es:
        z0, z1 = e["forma"]["min"][2], e["forma"]["max"][2]
        o.append(R(xc - Bw / 2, Y(z1), Bw, (z1 - z0) * s, 0.3))
    niveles = []
    for z in sorted({round(e["forma"]["min"][2], 2) for e in es} | {round(e["forma"]["max"][2], 2) for e in vigas}, reverse=True):
        if not niveles or (niveles[-1] - z) * s >= 3.4:               # dos niveles casi juntos: queda el de arriba
            niveles.append(z)
    for z in niveles:
        o += [L(x0 + 2, Y(z), xc - Bw / 2 - 1, Y(z), 0.1, OCULTA), nivel(x0 + 4, Y(z), f"NE{round(z * 100):+d}")]
    # estribos de cada piso, con sus zonas en texto vertical a la izquierda
    marcas, est_f = {}, None
    for e in es:
        for a in hijos.get(e["id"], []):
            if a["forma"]["tipo"] != "estribos":
                continue
            f = a["forma"]
            est_f = est_f or (f, _marca1(a), len(f["instancias"]))
            marcas[_marca1(a)] = nom
            for inst in f["instancias"]:
                o.append(f'<line x1="{xc - Bw / 2:.2f}" y1="{Y(inst[2]):.2f}" x2="{xc + Bw / 2:.2f}" y2="{Y(inst[2]):.2f}" stroke="#1f7fbf" stroke-width="0.2"/>')
            for d, h, nn, sp in zonas_estribos([inst[2] for inst in f["instancias"]]):
                corta = (h - d) * s <= 6                            # zona corta: su rótulo va en una segunda columna
                o.append(T(xc - Bw / 2 - (4.5 if corta else 1.5), (Y(d) + Y(h)) / 2, f"{nn}e@{sp}" if sp else f"{nn}e", TMIN, "middle", rot=-90, up=False))
    # barras: en la elevación y extraídas a la derecha, cada una en su carril
    vistas, xl = {}, xc + Bw / 2 + 9
    for m, pts, db in barras:
        q2 = [(Xu(qq[k]), Y(qq[2])) for qq in pts]
        o.append(f'<polyline points="{_puntos(q2)}" fill="none" stroke="#c08000" stroke-width="0.4"/>')
        if m in vistas or m not in fila:
            continue
        vistas[m] = xl
        a, b = _lado_largo(pts)
        u0 = (a[k] + b[k]) / 2
        q3 = [(xl + (qq[k] - u0) * s, Y(qq[2])) for qq in pts]
        o.append(f'<polyline points="{_puntos(q3)}" fill="none" stroke="#c08000" stroke-width="0.5" stroke-linejoin="round"/>')
        txt, lados = _txt_barra(fila[m], pts, db)
        ym = (Y(a[2]) + Y(b[2])) / 2
        o.append(T(xl + 2.6, ym, txt, TMIN, "middle", rot=-90, up=False))
        for i, (lg, *_r) in enumerate(lados):
            if lg != max(x for x, *_ in lados) and i + 1 < len(q3):
                j = _seg_lado(i, len(lados), len(q3))
                (x1, y1), (x2, y2) = q3[j], q3[j + 1]
                o.append(T((x1 + x2) / 2, (y1 + y2) / 2 - 0.9, _cm(lg), TMIN, "middle"))
        marcas[m] = marcas.get(m, nom)
        xl += 9
    yb = Y(zlo) + 4
    o.append(T(x0 + COL_ANCHO / 2 - 1, yb + 2, "cm · NIVELES EN cm", TMIN, "middle", up=False))
    if est_f:
        f, me, ne = est_f
        ab = {"a": f["a"], "b": f["b"]} if k == 0 else {"a": f["b"], "b": f["a"]}
        b2 = [(_lado_largo(pts)[0][k] - xy[k], _lado_largo(pts)[0][1 - k] - xy[1 - k], db) for _, pts, db in barras]
        sec, hs = _seccion_cajon(x0 + 2, yb + 4, 26, 24, bm, mx[1 - k] - mn[1 - k], b2, ab, f["db"])
        o += sec
        o += _estribo_cajon(x0 + 34, yb + 9, ab, f["db"], fila[me], ne)
    ubic = str(fila[est_f[1]].get("ejes", "")) if est_f and est_f[1] in fila else ""
    lineas = _envuelve("UBICACIÓN: " + ubic, 40)[:12]
    for i, ln in enumerate(lineas):
        o.append(T(x0 + 3, y0 + alto - 3 - (len(lineas) - 1 - i) * 3.1, ln, TMIN))
    return o, marcas


def alto_columna(mod, cols):
    """Rango de z (m) más alto entre las pilas a dibujar, para fijar una escala común."""
    r = 0.0
    for _, pila in cols:
        xy, es = pila[0]
        zs = [qq[2] for _, pts, _ in _barras_columna(mod, es) for qq in pts] + [z for e in es for z in (e["forma"]["min"][2], e["forma"]["max"][2])]
        r = max(r, max(zs) - min(zs))
    return r


def cartilla(filas, geo, ubic):
    """Cartilla de figurado de una hoja, por diámetro: marca, esquema (de la barra del 3D), cantidad, diámetro, largo,
    peso c/u y total, y ubicación «<n en pieza>»."""
    por = {}
    for b in filas:
        por.setdefault(b["diam"], []).append(b)
    h = ""
    for d, bs in sorted(por.items(), key=lambda kv: _db_orden(kv[0])):
        bs = sorted(bs, key=lambda b: b["marca"])
        kg = sum(b["kg"] for b in bs)
        tr = "".join(
            f"<tr><td>{escape(b['marca'])}</td><td>{croquis_svg(figura_barra(*geo.get(b['marca'], (None, 0)), b['largo_m'])[0], 110, 24)}"
            f"<div class='fig'>{escape(str(b.get('figura_cm', '')))}</div></td><td>{b['n']}</td><td>{escape(d)}</td><td>{_g(b['largo_m'])}</td>"
            f"<td>{_g(round(b['kg'] / b['n'], 3)) if b['n'] else ''}<br/>({_g(round(b['kg'], 2))})</td>"
            f"<td>&lt;{b['n']} en {escape(ubic.get(b['marca'], str(b.get('ejes', ''))))}&gt;</td></tr>" for b in bs)
        h += (f"<h3>{escape(d)} · Peso = {_g(round(kg, 2))} kg</h3><table><tr><th>Marca</th><th>Esquema (cm al eje)</th><th>Cant.</th><th>Ø</th>"
              f"<th>Long. (m)</th><th>Peso (kg) c/u (total)</th><th>Ubicación</th></tr>{tr}</table>")
    tot = sum(b["kg"] for b in filas)
    return h + f"<p><b>Peso de esta hoja: {_g(round(tot, 1))} kg</b> ({ESTIMADO.lower()}; incluido en la tabla de aceros).</p>"


def _db_orden(d):
    m = re.search(r"No\. (\d+)", d)
    return (0, int(m[1])) if m else (1, d)


def hojas_cajon_vigas(p, mod, q, geo, grupos, fn=None):
    """Cajones de vigas repartidos en hojas (de arriba abajo) con su cartilla. Devuelve [(trazos, marcas)]."""
    W = CARTILLA_X - 4 - ZONA[0]
    largo = lambda v: (max(v["h1"], max(h for pts, *_ in v["barras"].values() for h, _ in pts)) -
                       min(v["h0"], min(h for pts, *_ in v["barras"].values() for h, _ in pts)))
    esc = lambda g: next((d for d in (20, 25) + ESCALAS if largo(g[0]) * 1000 / d <= W - CAJ_IZQ - CAJ_DER - 12), ESCALAS[-1])
    den = max(esc(g) for g in grupos)
    fn = fn or cajon_viga
    cajas = []                                                # [alto usado, grupos...]: cada cajón en la primera hoja donde quepa
    for g in grupos:
        h = fn(p, mod, ZONA[0], ZONA[1] + 1, W, g, 1000 / esc(g))[1] + 3
        b = next((c for c in cajas if c[0] + h <= ZONA[3] - ZONA[1] + 2), None)
        if b is None:
            b = [0.0]
            cajas.append(b)
        b[0] += h
        b.append(g)
    hojas = []
    for b in cajas:
        o, y, ub, filas = [], ZONA[1] + 1, {}, []
        for g in b[1:]:
            tr, h, mk = fn(p, mod, ZONA[0], y, W, g, 1000 / esc(g))
            o += tr
            ub.update(mk)
            for f in (f for v in g for f in v["filas"]):         # vigas tipo: marcas compartidas, una fila por marca
                if f["marca"] not in {x["marca"] for x in filas}:
                    filas.append(f)
            y += h + 3
        hojas.append((o, ub, filas))
    return [(tr + [_fo(CARTILLA_X, ZONA[1], ZONA[2] - CARTILLA_X, ZONA[3] - ZONA[1], cartilla(fl, geo, ub), 0.1)], set(ub), den)
            for tr, ub, fl in hojas]


# ---------------------------------------------------------------- vigas de cierre inclinadas (cinta de amarre de la culata)
def despiece_cierres(p, mod, q):
    """Vigas de cierre por línea de muro (las dos aguas de una culata son una pieza), agrupadas por despiece idéntico.
    Cada pieza usa coordenadas (u a lo largo del muro, z), como el cajón de una viga: h0/h1 y barras (u, z)."""
    fila = {b["marca"]: b for b in q["acero"]["barras"]}
    hijos = _hijos(mod)
    lin = {}
    for e in mod["elementos"]:
        if e["grupo"] == "viga_cierre":
            f = e["forma"]
            lin.setdefault((f["eje"], round(f["desde"], 3), round(f["hasta"], 3)), []).append(e)
    xs, ys = _ejes(p["muros"])
    grupos = {}
    for (eje, w0, w1), es in sorted(lin.items()):
        kids = [a for e in es for a in hijos.get(e["id"], [])]
        if not kids:
            continue
        c, k = (w0 + w1) / 2, 1 if eje == "x" else 0
        lista = xs if eje == "x" else ys
        i = min(range(len(lista)), key=lambda i: abs(lista[i] - c)) if lista else None
        nom_eje = (str(i + 1) if eje == "x" else _letra(i)) if i is not None and abs(lista[i] - c) < 0.2 else _g(round(c, 2))
        barras, copias, todas, est = {}, {}, [], []
        for a in kids:
            f, m = a["forma"], _marca1(a)
            if f["tipo"] == "barra":
                capa = "SUP." if "superior" in a["ficha"]["titulo"] else "INF."
                barras.setdefault((m, capa), ([(q_[k], q_[2]) for q_ in f["puntos"]], f["db"], f["puntos"]))
                copias.setdefault(m, []).append(f["puntos"])
                copias.setdefault((m, capa), []).append(f["puntos"])
                todas.append(f["puntos"])
            elif f["tipo"] == "estribos":
                est.append((m, f))
        pols = [e["forma"]["poligono"] for e in es]
        us = [u for pol in pols for u, _ in pol]
        ms = list(dict.fromkeys(m for m, _ in barras)) + list(dict.fromkeys(m for m, _ in est))
        v = {"e": es[0], "es": es, "eje": eje, "c": c, "k": k, "t": 1 - k, "b": w1 - w0, "nom_eje": nom_eje,
             "h0": min(us), "h1": max(us), "zb": min(z for pol in pols for _, z in pol), "zt": max(z for pol in pols for _, z in pol),
             "pols": pols, "barras": barras, "copias": copias, "todas": todas,
             "est": (est[0][0], sorted(i_[k] for _, f in est for i_ in f["instancias"]), est[0][1]) if est else None,
             "filas": [fila[m] for m in ms if m in fila]}
        if not v["filas"]:
            continue
        firma = (es[0]["piso"], round(v["b"], 3), tuple(sorted((b["diam"], b["n"], b["largo_m"], b["forma"]) for b in v["filas"])))
        grupos.setdefault(firma, []).append(v)
    for g in grupos.values():
        g[0]["nombre"] = f"VI{g[0]['e']['piso']}-" + ",".join(v["nom_eje"] for v in g)
    return sorted(grupos.values(), key=lambda g: g[0]["nombre"])


def _z_en(pts, u):
    """Cota de la polilínea (u, z) en la abscisa u (None si no la cruza)."""
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        if min(u0, u1) - 1e-6 <= u <= max(u0, u1) + 1e-6 and abs(u1 - u0) > 1e-9:
            return z0 + (z1 - z0) * (u - u0) / (u1 - u0)
    return None


def cajon_cierre(p, mod, x0, y0, W, grupo, s):
    """Cajón de una viga de cierre tipo: alzado a escala con la viga de amarre debajo, barras en su sitio y estribos, barras
    extraídas en su forma real (una fila por marca y capa), sección vertical A-A y figura del estribo. (trazos, alto, marcas)."""
    v = grupo[0]
    k = v["k"]
    xa = x0 + CAJ_IZQ + 6
    h0, h1 = v["h0"], v["h1"]
    X = lambda u: xa + (u - h0) * s
    fila = {f["marca"]: f for f in v["filas"]}
    zmx = v["zt"]
    # vigas de amarre debajo (mismo muro, cara superior en la base de la viga de cierre)
    amarre = [e for e in mod["elementos"] if e["grupo"] == "viga" and abs(e["forma"]["max"][2] - v["zb"]) < 0.01
              and e["forma"]["min"][1 - k] - 0.01 <= v["c"] <= e["forma"]["max"][1 - k] + 0.01
              and e["forma"]["min"][k] < h1 and e["forma"]["max"][k] > h0]
    hv = max((e["forma"]["max"][2] - e["forma"]["min"][2] for e in amarre), default=0.2)
    zmn = v["zb"] - hv
    o, y = [], y0 + 6
    Y = lambda z, y=y: y + (zmx - z) * s
    for pol in v["pols"]:
        o.append(f'<polygon points="{_puntos([(X(u), Y(z)) for u, z in pol])}" fill="#f2f2f2" stroke="#000" stroke-width="0.35"/>')
    for e in amarre:
        a, b = max(h0, e["forma"]["min"][k]), min(h1, e["forma"]["max"][k])
        o.append(R(X(a), Y(v["zb"]), (b - a) * s, hv * s, 0.25, "#fff", ' stroke-dasharray="1.2 0.8"'))
    if amarre:
        o.append(T(X(h0) + 1, Y(zmn) - 0.8, "VIGA DE AMARRE (VER SU CAJÓN)", TMIN, up=False, color="#555"))
    for pts in v["todas"]:
        o.append(f'<polyline points="{_puntos([(X(q_[k]), Y(q_[2])) for q_ in pts])}" fill="none" stroke="#1f3f9f" stroke-width="0.35"/>')
    sup = [(u, max(z for pol in v["pols"] for z in [_arriba_pol(pol, u)] if z is not None)) for u in sorted({u for pol in v["pols"] for u, _ in pol})]
    cos_ = min(math.cos(math.atan2(abs(b_[1] - a_[1]), b_[0] - a_[0])) for a_, b_ in zip(sup, sup[1:]) if b_[0] - a_[0] > 1e-6)
    if v["est"]:
        for u in v["est"][1]:
            zt_, zb_ = _arriba_pol_all(v["pols"], u)
            o.append(f'<line x1="{X(u):.2f}" y1="{Y(zt_) + 0.5:.2f}" x2="{X(u):.2f}" y2="{Y(zb_) - 0.5:.2f}" stroke="#1f3f9f" stroke-width="0.12"/>')
    y_el = Y(zmn)
    # zonas de estribos medidas a lo largo de la pendiente (σ), dibujadas en su abscisa
    y_zon = y_el + 5
    if v["est"]:
        pos = v["est"][1]
        sg = lambda u: _sigma(sup, u)
        zon = zonas_estribos([sg(u) for u in pos])
        ub = lambda sv: _u_de_sigma(sup, sv)
        zr = _carriles([(X(ub((d + h) / 2)) - len(f"{n}e@{sp}") * 0.75, X(ub((d + h) / 2)) + len(f"{n}e@{sp}") * 0.75, i)
                        for i, (d, h, n, sp) in enumerate(zon)], 0.6)
        for i, (d, h, n, sp) in enumerate(zon):
            o.append(T((X(ub(d)) + X(ub(h))) / 2, y_zon - zr[i] * 3.0, f"{n}e@{sp}" if sp else f"{n}e", TMIN, "middle", up=False))
        for u in pos:
            o.append(L(X(u), y_zon + 1, X(u), y_zon + 3, 0.15))
    # ejes que cruzan y cotas
    xs, ys = _ejes(p["muros"])
    nombres = [(c, _letra(i)) for i, c in enumerate(ys)] if v["eje"] == "x" else [(c, str(i + 1)) for i, c in enumerate(xs)]
    ej = [(c, n) for c, n in nombres if h0 - 0.02 <= c <= h1 + 0.02]
    yd, yb = y_zon + 8, y_zon + 15
    for c, n in ej:
        o += [L(X(c), y0 + 2, X(c), yb - 3, 0.13, EJE), burbuja(X(c), yb, n)]
    for (c1, _), (c2, _) in zip(ej, ej[1:]):
        o.append(cota_h(X(c1), X(c2), yd, _cm(c2 - c1)))
    o.append(cota_v(X(h0) - 3, Y(zmx), Y(v["zb"]), _cm(zmx - v["zb"])))
    # barras extraídas, una fila por marca y capa, en su forma real a la escala del cajón
    y = yb + 6
    for (mc, capa), (pts, db, p3) in sorted(v["barras"].items(), key=lambda kv: (kv[0][1] != "SUP.", kv[0][0])):
        m = (mc, capa)
        n_capa = fila[mc]["n"] * len(v["copias"][m]) // len(v["copias"][mc])
        txt, lados = _txt_barra(dict(fila[mc], n=n_capa), p3, db, " " + capa)
        zt_b, zb_b = max(z for _, z in pts), min(z for _, z in pts)
        o.append(T(X(min(u for u, _ in pts)), y + 2.5, txt, TMIN, up=False))
        yy = y + 4.5
        q = [(X(u), yy + (zt_b - z) * s) for u, z in pts]
        o.append(f'<polyline points="{_puntos(q)}" fill="none" stroke="#1f3f9f" stroke-width="0.5" stroke-linejoin="round"/>')
        o += _rotulos_lados(q, lados, capa == "SUP.")
        y = yy + (zt_b - zb_b) * s + 3
    alto_izq = y - y0
    # sección vertical A-A y estribo a la derecha
    xs_ = x0 + W - CAJ_DER
    llenos = [u for u in v["est"][1]] if v["est"] else [(h0 + h1) / 2]
    uc = llenos[len(llenos) // 2] + 0.05
    zt_c, zb_c = _arriba_pol_all(v["pols"], uc)
    th = []
    for pts in v["todas"]:
        z = _z_en([(q_[k], q_[2]) for q_ in pts], uc)
        if z is not None:
            th.append((pts[0][1 - k] - v["c"], z - (zt_c + zb_c) / 2, v["barras"][next(iter(v["barras"]))][1]))
    est_f = v["est"][2] if v["est"] else None
    sec, hsec = _seccion_cajon(xs_, y0 + 2, 26, 30, v["b"], zt_c - zb_c, th, est_f, est_f["db"] if est_f else 0)
    o += sec
    if est_f:
        o += _estribo_cajon(xs_ + 31, y0 + 9, est_f, est_f["db"], fila[v["est"][0]], len(v["est"][1]))
    H = max(alto_izq, hsec + 24, 34)
    nom = v["nombre"]
    o += [f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{W:.2f}" height="{H:.2f}" rx="3" fill="none" stroke="#000" stroke-width="0.35"/>',
          f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{CAJ_IZQ:.2f}" height="{H:.2f}" rx="3" fill="none" stroke="#000" stroke-width="0.25"/>',
          T(x0 + CAJ_IZQ / 2, y0 + 9, nom, 4 if len(nom) < 10 else 3, "middle", negrita=True),
          T(x0 + CAJ_IZQ / 2, y0 + 14, "VIGA DE CIERRE", TMIN, "middle"),
          T(x0 + CAJ_IZQ / 2, y0 + 18, f"B={_cm(v['b'])} H={_cm(zt_c - zb_c)}", TMIN, "middle", up=False),
          T(x0 + CAJ_IZQ / 2, y0 + 22, f"ESC. 1:{round(1000 / s)}", TMIN, "middle"),
          T(x0 + CAJ_IZQ / 2, y0 + 26, "H VERTICAL; PENDIENTE", TMIN, "middle", up=False),
          T(x0 + CAJ_IZQ / 2, y0 + 29.2, f"{round(math.tan(math.acos(cos_)) * 100)} %", TMIN, "middle", up=False),
          T(x0 + CAJ_IZQ / 2, y0 + 33, "EJES " + ", ".join(g["nom_eje"] for g in grupo), TMIN, "middle", up=False),
          T(x0 + CAJ_IZQ / 2, y0 + H - 3, "ES 1 VIGA" if len(grupo) == 1 else f"SON {len(grupo)} VIGAS", TMIN, "middle", color="#555")]
    sups = sorted((min(u for u, _ in pts), max(u for u, _ in pts)) for (_, c_), (pts, *_r) in v["barras"].items() if c_ == "SUP.")
    for (a0, a1), (b0, b1) in zip(sups, sups[1:]):              # traslapo en la cumbrera, medido a lo largo de la barra
        if a1 - b0 > 0.05:
            o.append(cota_h(X(b0), X(a1), y0 + 3, "TRASLAPO " + _cm((a1 - b0) / cos_)))
    o += [L(X(uc), y0 + 2, X(uc), y0 + 4.5, 0.35), L(X(uc), y_el - 1, X(uc), y_el + 1.5, 0.35), T(X(uc) + 1, y0 + 4.5, "A", TMIN),
          T(X(uc) + 1, y_el + 1.5, "A", TMIN)]
    return o, H, {f2["marca"]: nom for g in grupo for f2 in g["filas"]}


def _arriba_pol(pol, u):
    vs = [z0 + (z1 - z0) * (u - u0) / (u1 - u0) for (u0, z0), (u1, z1) in zip(pol, pol[1:] + pol[:1])
          if abs(u1 - u0) > 1e-9 and min(u0, u1) - 1e-6 <= u <= max(u0, u1) + 1e-6]
    return max(vs) if vs else None


def _arriba_pol_all(pols, u):
    """(cota de arriba, cota de abajo) de la viga de cierre en la abscisa u."""
    vs = [z0 + (z1 - z0) * (u - u0) / (u1 - u0) for pol in pols for (u0, z0), (u1, z1) in zip(pol, pol[1:] + pol[:1])
          if abs(u1 - u0) > 1e-9 and min(u0, u1) - 1e-6 <= u <= max(u0, u1) + 1e-6]
    return max(vs), min(vs)


def _sigma(perfil, u):
    """Largo a lo largo del perfil (u, z) desde su inicio hasta la abscisa u."""
    out = 0.0
    for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]):
        if u <= u0:
            break
        t = min(1.0, (u - u0) / (u1 - u0))
        out += t * math.hypot(u1 - u0, z1 - z0)
    return out


def _u_de_sigma(perfil, sv):
    for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]):
        lg = math.hypot(u1 - u0, z1 - z0)
        if sv <= lg + 1e-9:
            return u0 + (u1 - u0) * sv / lg
        sv -= lg
    return perfil[-1][0]


def _capa_cierres(cub, gci, p):
    """Planta de vigas de cierre: mancha de la cubierta (línea oculta), cuchillas, vigas de cierre con el nombre de su cajón
    y la cumbrera."""
    nombres = [(v["eje"], v["c"], v["h0"], v["h1"], f"VI{v['e']['piso']}-{v['nom_eje']}") for g in gci for v in g]

    def capa(n, X, Y, s):
        cols = [(float(c["x"]), float(c["y"])) for c in p.get("columnas") or [] if int(c.get("piso", n)) == n]
        rc, o = cub["rects"], []
        box = lambda r, sw, fill="none", extra="": R(X(r[0]), Y(r[1]), (r[2] - r[0]) * s, (r[3] - r[1]) * s, sw, fill, extra)
        o += [box(r, 0.25, "none", ' stroke-dasharray="2 1"') for r in rc.get("teja", [])]
        o += [box(r, 0.3, "url(#ach)") for r in rc.get("cuchilla", [])]
        o += [box(r, 0.5, "#9fb4d8") for r in rc.get("viga_cierre", [])]
        tj = rc.get("teja", [])
        if tj:
            o += _cumbrera_y_aguas(cub, tj, X, Y)
        for eje, c, u0, u1, nom in nombres:
            k = 1 if eje == "x" else 0
            en = [q[k] for q in cols if abs(q[1 - k] - c) < 0.15]
            um = max((u0 + (u1 - u0) * i / 20 for i in range(3, 18)), key=lambda u: min((abs(u - w) for w in en), default=9))
            t = (T(X(c) + 2.6, Y(um), nom, 2.6, "middle", rot=-90, negrita=True, color="#1f3f9f") if eje == "x" else
                 T(X(um), Y(c) - 2.2, nom, 2.6, "middle", negrita=True, color="#1f3f9f"))
            o.append(t.replace("<text ", '<text stroke="#fff" stroke-width="1.4" paint-order="stroke" '))
        return o
    return capa


def hojas_cajon_columnas(mod, q, geo, cols):
    n = int((CARTILLA_X - 4 - ZONA[0]) // COL_ANCHO)
    alto = ZONA[3] - ZONA[1] - 2
    den = next((d for d in ESCALAS if alto_columna(mod, cols) * 1000 / d <= alto - 56), ESCALAS[-1])
    s = 1000 / den
    out = []
    for i in range(0, len(cols), n):
        o, ub = [], {}
        for j, (tipos, pila) in enumerate(cols[i:i + n]):
            tr, mk = cajon_columna(mod, q, ZONA[0] + j * COL_ANCHO, ZONA[1] + 1, tipos, pila, s, alto)
            o += tr
            ub.update(mk)
        fl = [b for b in q["acero"]["barras"] if b["marca"] in ub]
        ubt = {b["marca"]: (f"{b['tipo']} ({b['piezas']} pz)" if b.get("tipo") else ub[b["marca"]]) for b in fl}
        out.append((o + [_fo(CARTILLA_X, ZONA[1], ZONA[2] - CARTILLA_X, ZONA[3] - ZONA[1], cartilla(fl, geo, ubt), 0.1)], set(ub), den))
    return out


def _rotulos(pares, xt, yt, ancho=30):
    """Rótulos numerados sin guías: un número en un círculo junto al punto y la lista a la derecha (nada se cruza)."""
    o, puestos, yy = [], [], yt
    for i, ((px, py), txt) in enumerate(sorted(pares, key=lambda q: (q[0][1], q[0][0])), 1):
        cx, cy = px + 2.2, py - 2.2
        while any(math.hypot(cx - a, cy - b) < 3.6 for a, b in puestos):
            cy -= 3.6
        puestos.append((cx, cy))
        o += [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.6" fill="#fff" stroke="#000" stroke-width="0.18"/>', T(cx, cy + 0.9, str(i), TMIN, "middle")]
        lineas = _envuelve(txt, ancho)
        o += [f'<circle cx="{xt + 1.6:.2f}" cy="{yy - 0.9:.2f}" r="1.6" fill="#fff" stroke="#000" stroke-width="0.18"/>', T(xt + 1.6, yy, str(i), TMIN, "middle"),
              Tn(xt + 4.2, yy, lineas, TMIN)]
        yy += len(lineas) * TMIN * 1.3 + 1.6
    return o, yy


def _planta_malla(mod, qc, x, y, w, h):
    """Distribución de las mallas de losa en planta: las barras del 3D (rectas) con su marca y separación por paño."""
    largo = {b["marca"]: b["largo_m"] for b in qc["acero"]["barras"]}
    mallas = [e for e in mod["elementos"] if e["grupo"] == "acero" and e["forma"]["tipo"] == "rectas" and str(e.get("padre", "")).startswith("losa")]
    losas = [e for e in mod["elementos"] if e["grupo"] == "losa"]
    if not mallas or not losas:
        return []
    pts = [q for e in losas for q in e["forma"]["poligono"]]
    x0, y0, x1, y1 = min(a for a, _ in pts), min(b for _, b in pts), max(a for a, _ in pts), max(b for _, b in pts)
    pisos = sorted({e["piso"] for e in losas})
    cw = w / len(pisos)
    den = next((d for d in ESCALAS if (x1 - x0) * 1000 / d <= cw - 20 and (y1 - y0) * 1000 / d <= h - 30), ESCALAS[-1])
    s, o = 1000 / den, []
    for i, n in enumerate(pisos):
        ox, oy = x + i * cw + 10, y + 8
        X, Y = (lambda v: ox + (v - x0) * s), (lambda v: oy + (v - y0) * s)
        for e in (e for e in losas if e["piso"] == n):
            pol = e["forma"]["poligono"]
            o.append(f'<polygon points="{_puntos([(X(a), Y(b)) for a, b in pol])}" fill="#f2f2f2" stroke="#000" stroke-width="0.35"/>')
        for e in (e for e in mallas if e["piso"] == n):
            segs = e["forma"]["segs"]
            ms = [m.strip() for m in str(e.get("marca") or "").split(",") if m.strip()]
            for k, dirx in ((0, True), (1, False)):
                sg = [q for q in segs if (abs(q[4] - q[1]) < 1e-6) == dirx]
                if not sg:
                    continue
                o += [L(X(q[0]), Y(q[1]), X(q[3]), Y(q[4]), 0.13, ' stroke="#1f7fbf"') for q in sg]
                ln = math.dist(sg[0][:2], sg[0][3:5])
                mc = min(ms, key=lambda m: abs(largo.get(m, 0) - ln)) if ms else ""
                c = sorted(q[1] if dirx else q[0] for q in sg)
                sep = round((c[-1] - c[0]) / max(1, len(c) - 1) * 100) if len(c) > 1 else 0
                ax, bx = min(min(q[0], q[3]) for q in sg), max(max(q[0], q[3]) for q in sg)
                ay, by = min(min(q[1], q[4]) for q in sg), max(max(q[1], q[4]) for q in sg)
                txt = f"{len(sg)} {mc} @ {sep} cm"
                t = (T(X((ax + bx) / 2), Y(ay + (by - ay) * 0.3), txt, 2.2, "middle", negrita=True, color="#1f7fbf") if dirx else
                     T(X(ax + (bx - ax) * 0.7), Y((ay + by) / 2), txt, 2.2, "middle", rot=-90, negrita=True, color="#1f7fbf"))
                o.append(t.replace("<text ", '<text stroke="#fff" stroke-width="1.4" paint-order="stroke" '))
        o += [cota_h(X(x0), X(x1), Y(y1) + 6, _m(x1 - x0)), cota_v(X(x0) - 6, Y(y0), Y(y1), _m(y1 - y0)),
              T(X((x0 + x1) / 2), Y(y1) + 15, f"DISTRIBUCIÓN DE MALLA, LOSA NIVEL {n}", 3, "middle", negrita=True),
              T(X((x0 + x1) / 2), Y(y1) + 19.5, f"ESCALA 1:{den} · BARRAS DEL 3D CON SU MARCA (TABLA DE ACEROS)", 2.2, "middle")]
    return o


def _hoja_despiece_losa(p, mod, qc, tipo):
    """Despiece de la losa: una vigueta tipo por grupo de luces iguales (si hay viguetas de concreto) y el cuadro de las
    mallas, con las marcas de app/cantidades.py. Devuelve (trazos, marcas dibujadas o listadas)."""
    o, dib = [], set()
    vt = viguetas_tipo(mod, qc)
    if vt:
        o += _titulo_detalle(18, 22, 1, "VIGUETAS TIPO (VT) DE LA TABLA DE ACEROS", "ELEVACIÓN A LO LARGO DE LA LUZ; GANCHOS DENTRO DE LA VIGA DE APOYO · ESCALA EN CADA VIGUETA")
        y = 34
        for v in vt[:6]:
            pts = [q for _, _, ps in v["barras"] for q in ps]
            h0, h1 = min(h for h, _ in pts), max(h for h, _ in pts)
            zb, zt = v["losa"]["desde"], v["losa"]["hasta"]
            ox, den = 24, next((d for d in (25,) + ESCALAS if (h1 - h0 + 0.2) * 1000 / d <= 190), ESCALAS[-1])
            s = 1000 / den
            X, Y = (lambda h: ox + (h - h0 + 0.1) * s), (lambda z: y + (zt - z) * s)
            o += [R(X(h0 - 0.1), Y(zt), X(h1 + 0.1) - X(h0 - 0.1), (zt - zb) * s, 0.15, "#eee")]
            ll = []
            for tit, mc, ps in v["barras"]:
                q = [(X(h), Y(z)) for h, z in ps]
                o.append(f'<polyline points="{_puntos(q)}" fill="none" stroke="#000" stroke-width="0.45"/>')
                ll.append(((q[-1][0] - 4, q[-1][1]), f"{tit.split(' · ')[-1].upper()} [{mc}]"))
                if mc:
                    dib.add(mc)
            for mc, ps in v["estribos"]:
                o.append(f'<polyline points="{_puntos([(X(h), Y(z)) for h, z in ps])}" fill="none" stroke="#000" stroke-width="0.2"/>')
                if mc:
                    dib.add(mc)
            if v["estribos"]:
                h, z = v["estribos"][0][1][0]
                ll.append(((X(h), Y(z)), f"ESTRIBOS DE VIGUETA [{v['estribos'][0][0]}]: {len(v['estribos'])} POR VIGUETA"))
            uniq, vis = [], set()
            for pt, txt in ll:
                if txt not in vis:
                    vis.add(txt)
                    uniq.append((pt, txt))
            tr, yy = _rotulos(uniq, X(h1 + 0.1) + 6, y - 2, ancho=34)
            o += tr + [T(ox, y - 3, (f"{v['tipo']} · " if v["tipo"] else "") + f"NIVEL {v['piso']} · LUZ {v['luz'].upper()} · {v['n']} VIGUETA(S) IGUAL(ES) · ESCALA 1:{den}", 2.4, negrita=True)]
            y = max(yy, Y(zb) + 8) + 6
        if len(vt) > 6:
            o.append(T(24, y, f"{len(vt) - 6} TIPO(S) MÁS: VER TABLA DE ACEROS.", 2.2))
    elif tipo == "placafacil":
        o += [T(24, 24, "PLACAFÁCIL: NO HAY VIGUETAS DE CONCRETO.", 3, negrita=True),
              T(24, 30, "LOS PERFILES SON DEL FABRICANTE (PLACAFÁCIL SANTAFÉ, NO NORMA); SE DESPIECA SOLO LA MALLA DE LA TORTA.", 2.2)]
    else:
        o += [T(24, 24, "LOSA SIN VIGUETAS: SE DESPIECA LA MALLA.", 3, negrita=True)]
    if not vt and qc:
        o += _planta_malla(mod, qc, 24, 40, 230, 186)
    if qc:
        malla = [b for b in qc["acero"]["barras"] if str(b["marca"]).startswith("L") and b["elemento"] != "vigueta" and "estribo" not in b["forma"]]
        vig = [b for b in qc["acero"]["barras"] if str(b["marca"]).startswith("L") and b not in malla]
        filas = lambda bs: "".join(f"<tr><td>{escape(str(b['marca']))}</td><td>{escape(str(b['elemento']))}</td><td>{b['piso']}</td><td>{escape(str(b['diam']))}</td>"
                                   f"<td>{b['n']}</td><td>{escape(str(b['forma']))}</td><td>{_g(b['largo_m'])}</td><td>{_g(round(b['kg'], 1))}</td></tr>" for b in bs)
        cab = "<tr><th>Marca</th><th>Elemento</th><th>Piso</th><th>Diám.</th><th>Cant.</th><th>Forma</th><th>Largo (m, c/u)</th><th>Peso (kg)</th></tr>"
        html_ = ((f"<h3>Viguetas</h3><table>{cab}{filas(vig)}</table>" if vig else "") +
                 (f"<h3>Mallas de la losa</h3><table>{cab}{filas(malla)}</table>" if malla else "") +
                 f"<p>Peso del acero de la losa: {_g(round(sum(b['kg'] for b in vig + malla), 1))} kg (incluido en la tabla de aceros).</p>")
        o.append(_fo(262, 16, 142, 216, html_, 0.1))
        dib.update(b["marca"] for b in malla + vig)
    return o, dib

# ---------------------------------------------------------------- tabla de aceros y cantidades (cifras de app/cantidades.py)
ESTIMADO = "ESTIMADO, NO ES PRESUPUESTO"
BLOQUE5 = {   # advertencias del Bloque N.º 5 (ficha del fabricante, no norma): (texto, pasaje aprobado)
    "PE": ("El Bloque N.º 5 es de perforación horizontal (tubular): la E.070 Tabla 2 no lo admite en muros portantes en zonas "
           "2 y 3 (en zona 1, solo hasta 2 pisos), salvo informe y memoria de un ingeniero civil.", "E070-2006#5.3-Tabla2"),
    "CO": ("E.3.2.1 admite unidades de perforación horizontal, pero la ficha del Bloque N.º 5 indica «aplicación: muros "
           "divisorios»: su uso en muros de carga lo confirma el ingeniero con el fabricante.", "NSR10-TituloE#E.3.2.1")}


def _cantidades(p, cumbrera, mod=None):
    """Resultado de app/cantidades.py o None si aún no existe (las hojas dicen PENDIENTE). Con `mod`, cantidades escribe
    la marca de cada barra en el modelo, y el despiece la usa."""
    try:
        import cantidades as Q
    except ImportError:
        return None
    return Q.cantidades(p, {"cumbrera": cumbrera}, mod=mod)


FILAS_ACEROS = 60                      # líneas por columna; dos columnas por hoja


def _lineas(b):
    """Líneas que ocupa una fila de la tabla de aceros (la forma larga se parte en dos)."""
    return 1 + (len(str(b.get("forma", ""))) > 48)


def _tipos_acero(q):
    """{tipo: (elemento, piezas, ubicaciones)} de las columnetas y viguetas tipo de app/cantidades.py."""
    t = {}
    for b in q["acero"]["barras"]:
        if b.get("tipo"):
            t.setdefault(b["tipo"], (b["elemento"], b.get("piezas"), b["ejes"]))
    return t


def paginas_aceros(q):
    """Filas de la tabla de aceros repartidas en hojas: [[columna, columna], ...], cada columna con ≤ FILAS_ACEROS
    líneas; la última columna deja sitio al resumen por diámetro y a la ubicación de los tipos."""
    cols, col, n = [], [], 0
    for b in q["acero"]["barras"]:
        if col and n + _lineas(b) > FILAS_ACEROS:
            cols.append(col)
            col, n = [], 0
        col.append(b)
        n += _lineas(b)
    cols.append(col)
    reserva = 10 + sum(2 + len(u) // 90 for *_, u in _tipos_acero(q).values())
    if n > FILAS_ACEROS - reserva:
        cols.append([])
    return [cols[i:i + 2] for i in range(0, len(cols), 2)]


def _resumen_acero(a):
    res = "".join(f"<tr><td>{escape(str(d))}</td><td>{_g(round(v['m'], 1))}</td><td>{_g(round(v['kg'], 1))}</td></tr>" for d, v in a["por_diametro"].items())
    extra = (f"<tr><td>Con desperdicio supuesto de {a['desperdicio_pct']} %</td><td></td><td>{_g(round(a['total_kg_con_desperdicio'], 1))}</td></tr>"
             if "total_kg_con_desperdicio" in a else "")
    return (f"<table><tr><th>Diámetro</th><th>Largo total (m)</th><th>Peso (kg)</th></tr>{res}"
            f"<tr><th>Total</th><th></th><th>{_g(round(a['total_kg'], 1))}</th></tr>{extra}</table>")


def _kg_m(b):
    return b["kg"] / (b["n"] * b["largo_m"]) if b["n"] and b["largo_m"] else 0


def _cuadro_aceros(q, filas, ultima=True, geo=None):
    """Una columna de la tabla de aceros; en la última va el resumen por diámetro. Con `geo` (geometria_marcas) cada fila
    lleva el croquis de la barra sacado del 3D."""
    a, geo = q["acero"], geo or {}
    fig = lambda b: croquis_svg(figura_barra(*geo.get(b["marca"], (None, 0)), b["largo_m"])[0])
    cant = lambda b: f"{b['n_por_pieza']} × {b['piezas']} = {b['n']}" if b.get("tipo") else str(b["n"])
    tr = "".join(f"<tr><td>{escape(str(b['marca']))}</td><td>{escape(str(b['elemento']))}</td><td>{escape(str(b.get('piso', '')))}</td>"
                 f"<td>{escape(str(_donde(b)))}</td><td>{escape(str(b['diam']))}</td><td>{cant(b)}</td><td>{fig(b)}</td><td>{escape(str(b.get('forma', '')))}</td>"
                 f"<td>{_g(b['largo_m'])}</td><td>{_g(round(_kg_m(b), 3))}</td><td>{_g(round(b['kg'], 1))}</td></tr>" for b in filas)
    tabla = (f"<table><tr><th>Marca</th><th>Elemento</th><th>Piso</th><th>Ejes o tipo</th><th>Diám.</th><th>Cant. (por pieza × piezas)</th>"
             f"<th>Figura</th><th>Forma (cm al eje)</th><th>Largo de corte (m, c/u)</th><th>kg/m</th><th>Peso (kg)</th></tr>{tr}</table>") if filas else ""
    tipos = "".join(f"<tr><td>{escape(k)}</td><td>{escape(str(el))}</td><td>{pz}</td><td>{escape(str(u))}</td></tr>" for k, (el, pz, u) in _tipos_acero(q).items())
    return tabla + (f"<h3>Resumen por diámetro · {ESTIMADO.lower()}</h3>" + _resumen_acero(a) +
                    (f"<h3>Ubicación de los tipos</h3><table><tr><th>Tipo</th><th>Elemento</th><th>Piezas</th><th>Ubicación (eje / eje)</th></tr>{tipos}</table>"
                     if tipos else "") if ultima else "")


def _donde(b):
    """Columna «Ejes»: el tipo y sus piezas (la ubicación va en su cuadro) o los ejes de la pieza."""
    return f"{b['tipo']} · {b.get('piezas')} pieza(s)" if b.get("tipo") else b.get("ejes", "")


def _cuadro_cantidades(p, q):
    a, lad = q["acero"], q["ladrillo"]
    con = "".join(f"<tr><td>{escape(str(c['elemento']))}</td><td>{escape(str(c.get('piso', '')))}</td><td>{_g(round(c['m3'], 2))}</td></tr>" for c in q["concreto"])
    lad_f = "".join(f"<tr><td>{escape(str(k).replace('_', ' '))}</td><td>{escape(str(_g(v) if isinstance(v, (int, float)) else v))}</td></tr>"
                    for k, v in lad.items() if k not in ("tipo", "fuente"))
    sup = "".join(f"<li>{escape(str(s))}</li>" for s in q.get("supuestos", []))
    txt, pid = BLOQUE5[p["pais"]]
    return (f"<h3>Cantidades estimadas · {ESTIMADO.lower()}</h3>"
            f"<table><tr><th>Concreto: elemento</th><th>Piso</th><th>m³</th></tr>{con}"
            f"<tr><th colspan='2'>Total concreto</th><th>{_g(round(q['concreto_total_m3'], 2))}</th></tr>"
            + (f"<tr><td colspan='2'>Con desperdicio supuesto de {q['concreto_desperdicio_pct']} %</td><td>{_g(round(q['concreto_total_con_desperdicio_m3'], 2))}</td></tr>"
               if "concreto_total_con_desperdicio_m3" in q else "") + "</table>"
            f"<h3>Acero</h3>{_resumen_acero(a)}"
            f"<table><tr><th colspan='2'>Ladrillo Bloque N.º 5 Santafé (ficha del fabricante, no norma)</th></tr>{lad_f}</table>"
            f"<table><tr><th>Mortero de pega</th><th>{_g(round(q['mortero_m3'], 2))} m³</th></tr>"
            + (f"<tr><td>Con desperdicio supuesto de {q['mortero_desperdicio_pct']} %</td>"
               f"<td>{_g(round(q['mortero_m3_con_desperdicio'], 2))} m³</td></tr>"
               if "mortero_m3_con_desperdicio" in q else "")
            + (f"<tr><td colspan='2'>{escape(q['mortero_nota'])}</td></tr>" if q.get("mortero_nota") else "") + "</table>"
            f"<p><b>Advertencia:</b> {escape(txt)} {escape(_r(pid))}</p>"
            "<h3>Qué no incluye</h3><ul><li>Correas, teja, perfiles y bloquelón de la losa "
            "PlacaFácil: los da el fabricante.</li></ul>"
            f"<h3>Supuestos</h3><ul>{sup}</ul>")


# ---------------------------------------------------------------- E-05: opciones de unión muro-columna (dentada, grafil)
LADRILLO, JUNTA = 240, 10                  # mm, ilustrativos: estos detalles no los fijan y no se rotulan con cifra
PASAJES_UNION = {"PE": ("E070-2006#11.2", "E070-2006#27.1"),
                 "CO": ("NSR10-TituloE#E.4.1.1", "NSR10-TituloE#E.4.2.1", "NSR10-TituloE#E.4.3.1", "NSR10-TituloE#E.6.3.1-E.6.3.2")}


def _r(pid):
    return _ref({"pasaje": pid})


def _planta_union(x, y, sc, col, retiro=0, barra=None):
    """Planta (corte horizontal) de una hilada en la unión: columna mínima a la izquierda y muro a la derecha.
    retiro: mm que el ladrillo del extremo queda detrás de la cara de la columna (el concreto llena ese hueco; la columna
    conserva su sección y su jaula). barra: mm que entra en la columna la barra de la junta (None: sin barra).
    Devuelve (trazos, cara de la columna, punto del diente o del gancho, punto del ladrillo, punto de la barra)."""
    b, h, rec = (float(col[k]["valor"]) for k in ("espesor", "peralte mínimo", "recubrimiento"))
    n, db = _barras(col["acero longitudinal"]["valor"])
    o, _ = _seccion(x, y, sc, h, b, rec, _db(col["estribos"]["valor"]), n, db, gancho=False)
    xc, t = x + h * sc, b * sc
    xb, pd = xc + retiro * sc, None
    if retiro:                                      # diente de concreto: la cara nominal queda en línea oculta
        o += [f'<polyline points="{xc:.2f},{y:.2f} {xb:.2f},{y:.2f} {xb:.2f},{y + t:.2f} {xc:.2f},{y + t:.2f}" fill="none" stroke="#000" stroke-width="0.5"/>',
              f'<line x1="{xc:.2f}" y1="{y + 0.3:.2f}" x2="{xc:.2f}" y2="{y + t - 0.3:.2f}" stroke="#fff" stroke-width="0.7"/>',
              L(xc, y, xc, y + t, 0.18, OCULTA)]
        pd = (xc + retiro * sc / 2, y + t)        # puntos de llamada en el borde inferior: las guías no cruzan el muro
    for k in range(2):
        o.append(R(xb + k * (LADRILLO + JUNTA) * sc, y, LADRILLO * sc, t, 0.35, "url(#ach)"))
    xe = xb + (2 * LADRILLO + JUNTA) * sc + 2       # línea de rotura: el muro sigue
    o.append(f'<polyline points="{xe:.2f},{y - 1:.2f} {xe:.2f},{y + t * 0.35:.2f} {xe - 1.2:.2f},{y + t * 0.45:.2f} {xe + 1.2:.2f},{y + t * 0.55:.2f} '
             f'{xe:.2f},{y + t * 0.65:.2f} {xe:.2f},{y + t + 1:.2f}" fill="none" stroke="#000" stroke-width="0.18"/>')
    pb = None
    if barra is not None:
        xg, ym = xc - barra * sc, y + t / 2
        o += [L(xg, ym, xe - 1, ym, 0.7), f'<circle cx="{xg:.2f}" cy="{ym:.2f}" r="0.9" fill="#000"/>']
        pd, pb = (xg, ym), (xe - 1, ym)
    return o, xc, pd, (xb + LADRILLO * 0.5 * sc, y + t), pb


def _uniones(p, e):
    """Hoja E-05: dos opciones de unión muro-columna en planta, para el país del proyecto. Opciones, no obligaciones."""
    pais, sc, o = p["pais"], 0.2, []                                            # 1:5
    col = _col(e, pais)
    co = pais == "CO"
    no_reg = " · OPCIÓN NO REGULADA POR EL TÍTULO E, MEDIDAS ILUSTRATIVAS"
    esc = "ESCALA 1:5 · CORTE HORIZONTAL · MEDIDAS EN mm"
    lad = "Ladrillo y junta: ilustrativos"
    # Detalle 4: dentada
    o += _titulo_detalle(18, 22, 4, "OPCIÓN DENTADA: UNIÓN MURO-COLUMNA EN PLANTA", esc + (no_reg if co else f" · OPCIÓN PERMITIDA {_r('E070-2006#11.2')}"))
    for k, (yy, retiro, rot) in enumerate(((38, 0, "HILADA A: LADRILLO A RAS DE LA CARA DE LA COLUMNA"),
                                           (86, 50, "HILADA B (ALTERNA): LADRILLO RETIRADO; EL CONCRETO DE LA COLUMNA LLENA EL HUECO"))):
        trazos, xc, pd, pl, _ = _planta_union(30, yy, sc, col, retiro=retiro)
        o += trazos + [T(30, yy - 7.5, rot, TMIN, negrita=True)]
        pares = [(pl, lad)]
        if retiro:
            o += [L(xc, yy - 1, xc, yy - 4.5, 0.13), L(xc + retiro * sc, yy - 1, xc + retiro * sc, yy - 4.5, 0.13),
                  cota_h(xc, xc + retiro * sc, yy - 3.5, "ILUSTR." if co else "≤ 50")]
            pares.append((pd, "Diente: medida ilustrativa, sin cifra" if co else
                           f"La unidad que sobresale no excede 5 cm {_r('E070-2006#11.2')}; limpiar el mortero antes de vaciar"))
        o += _llamadas(185, yy + 1, pares, ancho=30)[0]
    if co:
        txt4 = ["Opción no regulada por el Título E, medidas ilustrativas: el diente no lleva cifra.",
                f"La unión del Título E es a ras: la columna se vacía después de alzar el muro y directamente contra él {_r('NSR10-TituloE#E.4.3.1')}; "
                f"el concreto toca la superficie terminal del muro, libre de rebabas {_r('NSR10-TituloE#E.6.3.1-E.6.3.2')}.",
                f"Cualquier variación respecto al Título E lleva la totalidad del diseño al Título D {_r('NSR10-TituloE#E.4.1.1')}: consulte al ingeniero."]
    else:
        txt4 = [f"Opción, no obligación: la conexión columna-albañilería podrá ser dentada o a ras {_r('E070-2006#11.2')}.",
                f"Dentada: la unidad que sobresale no excede 5 cm; se limpia de mortero y partículas sueltas antes de vaciar la columna {_r('E070-2006#11.2')} a).",
                f"A ras: lleva chicotes o mechas de anclaje, salvo que exista refuerzo horizontal continuo {_r('E070-2006#11.2')} b).",
                "La columna conserva su sección y su jaula completas; el diente es concreto adicional hacia el muro."]
    o += _notas(240, 34, txt4, "DETALLE 4: QUÉ DICE LA NORMA", n=118)
    # Detalle 5: grafil en las juntas
    anc = None if co else 125                                                    # 27.1 c): penetra por lo menos 12,5 cm
    h = float(col["peralte mínimo"]["valor"])
    o += _titulo_detalle(18, 132, 5, "OPCIÓN CON GRAFIL EN LAS JUNTAS: UNIÓN EN PLANTA", esc + (no_reg if co else " · OPCIÓN, NO OBLIGACIÓN"))
    yy = 150
    trazos, xc, pg, pl, pb = _planta_union(30, yy, sc, col, barra=anc or h * 0.6)
    o += trazos + [T(30, yy - 7.5, "HILADA CON GRAFIL EN LA JUNTA DE MORTERO (CADA CUÁNTAS HILADAS: ILUSTRATIVO)", TMIN, negrita=True)]
    if anc:
        o += [L(xc - anc * sc, yy - 1, xc - anc * sc, yy - 4.5, 0.13), L(xc, yy - 1, xc, yy - 4.5, 0.13), cota_h(xc - anc * sc, xc, yy - 3.5, "≥ 125")]
    yt = yy + float(col["espesor"]["valor"]) * sc + 11                   # bajo la cota de la columna
    o += [L(pg[0], pg[1], pg[0], yt - 1.6, 0.13), f'<circle cx="{pg[0]:.2f}" cy="{pg[1]:.2f}" r="0.35" fill="#000"/>',
          Tn(pg[0] + 1, yt, _envuelve("Gancho y anclaje en la columna: ilustrativos, sin cifra" if co else
                                      f"Penetra al menos 12,5 cm en la columna y termina en gancho vertical a 90° de 10 cm "
                                      f"{_r('E070-2006#27.1')} c)", 60), TMIN)]
    o += _llamadas(185, yy + 1, [
        (pb, "Grafil o varilla en la junta: diámetro ilustrativo" if co else "Varilla o grafil en la junta: diámetro según cuantía, lo define el ingeniero"),
        (pl, lad)], ancho=30)[0]
    if co:
        txt5 = ["Opción no regulada por el Título E, medidas ilustrativas: el Título E no exige refuerzo horizontal en las juntas.",
                f"Cualquier variación lleva la totalidad del diseño al Título D {_r('NSR10-TituloE#E.4.1.1')}: consulte al ingeniero.",
                f"El grafil no reemplaza las barras de columnas ni de vigas: los diámetros mínimos no son intercambiables "
                f"(Acta 137, en {_r('NSR10-TituloE#E.4.2.1')[1:-1]}).",
                "Separación entre juntas con grafil, diámetro y anclaje en la columna: ilustrativos, sin cifra."]
    else:
        txt5 = ["Opción, no obligación en esta vivienda: el refuerzo horizontal continuo anclado a las columnas solo es obligatorio si el "
                f"cortante del sismo severo iguala o supera la resistencia del muro, si el esfuerzo axial llega a 0,05 f'm {_r('E070-2006#27.1')} a), "
                "o en edificios de más de tres pisos (27.1 b).",
                f"Si se coloca: cuantía ≥ 0,001; penetra al menos 12,5 cm en la columna y termina en gancho vertical a 90° de 10 cm {_r('E070-2006#27.1')} c).",
                f"Con refuerzo horizontal continuo la conexión a ras no necesita chicotes {_r('E070-2006#11.2')} b).",
                "Cada cuántas hiladas, diámetro y si es varilla o grafil: ilustrativos; los define el ingeniero con la cuantía."]
    o += _notas(240, 144, txt5, "DETALLE 5: QUÉ DICE LA NORMA", n=118)
    banda = _notas(14, 241, ["LOS DETALLES 4 Y 5 SON OPCIONES CONSTRUCTIVAS, NO OBLIGACIONES; SE PUEDEN USAR POR SEPARADO O JUNTAS.",
                             "COLUMNA: SECCIÓN MÍNIMA DE LA ESPECIFICACIÓN (DETALLE 1 DEL CUADRO DE COLUMNAS Y DETALLES). LADRILLO, JUNTAS Y LÍNEAS DE ROTURA: ILUSTRATIVOS.",
                             "MURO ACHURADO; CARA NOMINAL DE LA COLUMNA EN LÍNEA DE TRAZOS DONDE EL DIENTE LA SOBREPASA."], n=190)
    return o, banda


DOC_CORTO = {"E070-2006": "E.070 ", "E050-2018": "E.050 ", "E060-2009": "E.060 ", "E030-2026": "E.030 ", "E020-2006": "E.020 "}


def _ref(i):
    """Referencia corta del pasaje: en Perú con el nombre de la norma (el numeral solo no dice de cuál es); en Colombia
    el numeral ya la nombra (E.x Título E, C.x Título C)."""
    doc, num = i["pasaje"].split("#", 1)
    return f"({DOC_CORTO.get(doc, '')}{num})"


# ---------------------------------------------------------------- cuadros (HTML dentro del SVG, a escala ×10 para no
# depender del tamaño mínimo de letra del navegador)
def _fo(x, y, w, h, html, k=0.1):
    return (f'<g transform="translate({x} {y}) scale({k})"><foreignObject width="{w / k:.0f}" height="{h / k:.0f}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="cuadro">{html}</div></foreignObject></g>')


def _cuadro_columnas(p, e, tipos):
    cols = p.get("columnas") or []
    pisos = range(1, p["pisos"] + 1)
    if e:
        ref = _item(e, "columna", "acero longitudinal") or _item(e, "columna", "acero vertical mínimo")
        est = _item(e, "columna", "estribos") or _item(e, "columna", "estribos 1.er piso")
        est2 = _item(e, "columna", "estribos 2.º piso")
        acero = f'{escape(ref["valor"])} <small>{escape(_ref(ref))}</small>'
        estribos = escape(est["valor"]) + (f'<br>2.º piso: {escape(est2["valor"])}' if est2 else "") + f' <small>{escape(_ref(est))}</small>'
    else:
        acero = estribos = "sin especificación"
    filas = "".join(
        f"<tr><td><b>{t}</b></td><td>{a} × {b}</td>" + "".join(f"<td>{sum(1 for c in cols if _clave(c) == (a, b) and c.get('piso') == k)}</td>" for k in pisos)
        + f"<td>{acero}</td><td>{estribos}</td></tr>" for (a, b), t in tipos.items())
    cab = "".join(f"<th>Cant. piso {k}</th>" for k in pisos)
    return (f'<h3>Cuadro de columnas</h3><table><tr><th>Tipo</th><th>Sección (cm)</th>{cab}<th>Refuerzo longitudinal</th>'
            f'<th>Estribos</th></tr>{filas or "<tr><td colspan=9>El proyecto no trae columnas.</td></tr>"}</table>'
            '<p>Secciones: las del proyecto. Refuerzo y estribos: mínimos de la especificación; con secciones mayores '
            'o cálculo, los define el ingeniero.</p>')


def _cuadro_especificacion(e):
    filas = []
    for pieza, items in e["piezas"].items():
        filas.append(f'<tr><th colspan="4" class="pz">{escape(pieza.replace("_", " ").capitalize())}</th></tr>')
        ancho = next((i["valor"] for i in items if i["campo"] in ("espesor", "ancho")), None)
        for i in items:
            val = "<b>LO DEFINE EL INGENIERO</b>" if i.get("derivar") else f'{escape(_g(i["valor"]))} {escape(i.get("unidad") or "")}'
            if i["campo"] == "peralte mínimo" and ancho is not None and float(i["valor"]) < float(ancho):
                val += "<br><b>según especificación (revisar con el ingeniero)</b>"   # menor que el espesor: no se corrige aquí
            filas.append(f'<tr><td>{escape(i["campo"])}</td><td>{val}</td><td><code>{escape(i["pasaje"])}</code></td>'
                         f'<td>{escape(i.get("nota") or "")}</td></tr>')
    return ('<h3>Cuadro de especificación por pieza</h3><table class="esp"><tr><th>Dato</th><th>Valor</th><th>Pasaje</th><th>Nota</th></tr>'
            + "".join(filas) + "</table>")


# ---------------------------------------------------------------- portada: isométrico e índice
ISO_COLOR = {"cimiento": "#9e9e9e", "sobrecimiento": "#b0b0b0", "contrapiso": "#e4e4e4", "muro": "#d8a27a", "columna": "#bdbdbd",
             "viga": "#bdbdbd", "dintel": "#bdbdbd", "losa": "#d0d0d0", "cuchilla": "#d8a27a", "viga_cierre": "#bdbdbd",
             "correa": "#6d6d6d", "teja": "#b3261e"}
ISO_TONO = {"z": 1.0, "x": 0.82, "y": 0.66}               # luz: cara superior, cara +x, cara +y


def _tono(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (round(r * k), round(g * k), round(b * k))


def _caras_iso(e, paso=0.5):
    """Caras visibles de un elemento para un isométrico visto desde (+x, +y, +z): [(profundidad, eje, [(x, y, z)...])].
    Las cajas largas se parten en trozos de `paso` m para que el orden del pintor no falle con muros largos."""
    f, out = e["forma"], []
    if f["tipo"] == "caja":
        mn, mx = f["min"], f["max"]
        k = max(range(2), key=lambda i: mx[i] - mn[i])
        n = max(1, math.ceil((mx[k] - mn[k]) / paso))
        for j in range(n):
            a, b = list(mn), list(mx)
            a[k], b[k] = mn[k] + (mx[k] - mn[k]) * j / n, mn[k] + (mx[k] - mn[k]) * (j + 1) / n
            (x0, y0, z0), (x1, y1, z1) = a, b
            out += [("z", [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
                    ("x", [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
                    ("y", [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)])]
    elif f["tipo"] == "prisma":
        ax, pol, d, h = f["eje"], f["poligono"], f["desde"], f["hasta"]
        P3 = {"x": lambda u, v, w: (w, u, v), "y": lambda u, v, w: (u, w, v), "z": lambda u, v, w: (u, v, w)}[ax]
        out.append((ax, [P3(u, v, h) for u, v in pol]))                       # tapa del lado + del eje (la visible)
        area = sum(pol[i][0] * pol[i - 1][1] - pol[i - 1][0] * pol[i][1] for i in range(len(pol)))   # < 0 si antihorario
        for i in range(len(pol)):
            (u0, v0), (u1, v1) = pol[i - 1], pol[i]
            nu, nv = (v1 - v0, u0 - u1) if area < 0 else (v0 - v1, u1 - u0)    # normal exterior del lado
            nrm = P3(nu, nv, 0)
            if sum(nrm) > 1e-9:
                cara = max(("x", "y", "z"), key=lambda c: abs(nrm["xyz".index(c)]))
                out.append((cara, [P3(u0, v0, d), P3(u1, v1, d), P3(u1, v1, h), P3(u0, v0, h)]))
    return [(sum(sum(q) for q in pts) / len(pts), c, pts) for c, pts in out]


def isometrico(mod, x, y, w, h):
    """Isométrico del mismo modelo del 3D (concreto, muros y cubierta; sin acero), encajado en el rectángulo (x, y, w, h)."""
    caras = []
    for e in mod["elementos"]:
        col = ISO_COLOR.get(e["grupo"])
        if col and e["forma"]["tipo"] in ("caja", "prisma"):
            caras += [(dp, c, pts, e["grupo"], col) for dp, c, pts in _caras_iso(e)]
    pr = lambda q: ((q[0] - q[1]) * math.cos(math.pi / 6), (q[0] + q[1]) * 0.5 - q[2])
    uv = [pr(q) for _, _, pts, _, _ in caras for q in pts]
    u0, v0 = min(a for a, _ in uv), min(b for _, b in uv)
    s = min(w / (max(a for a, _ in uv) - u0), h / (max(b for _, b in uv) - v0))
    ox, oy = x + (w - s * (max(a for a, _ in uv) - u0)) / 2, y + (h - s * (max(b for _, b in uv) - v0)) / 2
    o = []
    for _, c, pts, g, col in sorted(caras, key=lambda t: t[0]):
        d = " ".join(f"{ox + (a - u0) * s:.2f},{oy + (b - v0) * s:.2f}" for a, b in map(pr, pts))
        op = ' fill-opacity="0.35"' if g == "teja" else ""
        fill = _tono(col, ISO_TONO[c])
        st = fill if g in ("muro", "cuchilla") else "#000"          # muros en trozos: sin costuras entre trozos
        o.append(f'<polygon points="{d}" fill="{fill}"{op} stroke="{st}" stroke-width="0.12" stroke-linejoin="round"/>')
    return o


def _portada(mod, indice):
    """E-01: isométrico general e índice de hojas. `indice`: [(hoja, contenido)]."""
    o = [T(20, 22, "ISOMÉTRICO GENERAL (SIN ESCALA)", 3.2, negrita=True),
         T(20, 27, "MISMO MODELO DEL 3D: CIMENTACIÓN, MUROS, COLUMNETAS, VIGAS, LOSA Y CUBIERTA (TEJA TRANSPARENTE); SIN ACERO.", TMIN)]
    o += isometrico(mod, 20, 32, 240, 198)
    filas = "".join(f"<tr><td><b>{escape(h)}</b></td><td>{escape(t)}</td></tr>" for h, t in indice)
    o.append(_fo(272, 16, 134, 216, f'<h3>Índice de hojas</h3><table><tr><th>Hoja</th><th>Contenido</th></tr>{filas}</table>', 0.13))
    return o


# ---------------------------------------------------------------- documento
_NAV = {"portada": "Isométrico e índice","espec_gen": "Notas y especificaciones", "det": "Columnas y detalles", "espec": "Especificación por pieza", "plantas": "Plantas con columnas",
        "cimentacion": "Planta de cimentación", "cimentar": "Corte de cimentación", "dc": "Despiece vigas de cimentación", "dcol": "Despiece columnetas",
        "detalles_ld": "Losa en el apoyo, dintel y contrapiso", "losas": "Planta de losas", "opciones_losa": "Opciones de losa",
        "despiece_losa": "Despiece de la losa", "dv": "Despiece vigas de amarre, nivel", "uniones": "Unión dentada o con grafil", "cortes": "Cortes",
        "despiece": "Alzados por eje", "mamposteria": "Mampostería y cuchillas", "cubierta": "Cubierta", "pcierre": "Planta de vigas de cierre", "dci": "Despiece vigas de cierre", "aceros": "Tabla de aceros",
        "cantidades": "Cantidades"}

def _nav(k):
    b = re.sub(r"_\d+$", "", k)
    return f"Despiece vigas, nivel {b[2:]}" if b.startswith("dv") else _NAV.get(b.rstrip("0123456789"), b)


CSS = """@page{size:A3 landscape;margin:0}
*{box-sizing:border-box}
body{margin:0;background:#d9dbd6;color:#000;font-family:'Arial Narrow',Arial,sans-serif}
.np{max-width:1600px;margin:0 auto;padding:12px 16px 0;font:14px system-ui,sans-serif}
.np h1{font-size:18px;margin:0 0 4px}.np .sello{border:2px solid #b3261e;color:#b3261e;padding:6px 10px;font-weight:700;margin:8px 0}
.np nav a{margin-right:14px}.np ul{margin:4px 0 0;padding-left:20px}
.hoja{background:#fff;margin:16px auto;max-width:1600px;box-shadow:0 1px 8px rgba(0,0,0,.3);overflow-x:auto}
.hoja svg{display:block;width:100%;height:auto}
.np .angosto{display:none}
@media (max-width:900px){.hoja svg{min-width:1600px}.np .angosto{display:block;background:#fff3cd;padding:6px 8px}}
.cuadro{font:23px/1.25 'Arial Narrow',Arial,sans-serif;color:#000}
.cuadro h3{font-size:28px;margin:0 0 6px;text-transform:uppercase;letter-spacing:.5px;border-bottom:3px solid #000;display:inline-block}
.cuadro table{border-collapse:collapse;width:100%;margin-bottom:10px}
.cuadro th,.cuadro td{border:1.5px solid #000;padding:3px 6px;vertical-align:top;text-align:left}
.cuadro th{font-variant:small-caps;font-size:23px;background:#fff}.cuadro th.pz{background:#e8e8e8;text-transform:uppercase}
.cuadro .esp td{font-size:22px}.cuadro .fig{font-size:23px;white-space:nowrap}.cuadro code{font-size:22px}.cuadro small{font-size:21px}.cuadro p{margin:0 0 8px;font-size:22px}
@media print{body{background:#fff}.np{display:none}.hoja{margin:0;box-shadow:none;max-width:none;width:420mm;height:297mm;
break-after:page;page-break-after:always;overflow:hidden}.hoja svg{width:420mm;height:297mm;min-width:0}}
"""


def html(p, version_motor, esquemas=(), cumbrera="auto"):
    """HTML completo con las hojas A3. `esquemas`: pares (clave, título) de los detalles 3D del servidor.
    `cumbrera`: "x", "y" o "auto", la dirección de la cubierta liviana elegida en la app.
    Orden del juego (como un juego estructural de casa del Título E): notas y especificaciones, detalles de anclaje,
    plantas, cimentación con su despiece (vigas y columnetas), losa de entrepiso con su despiece, muros, vigas de
    remate, alzados por eje, cuchillas y cubierta, y al final la tabla de aceros y las cantidades."""
    pais, N = p["pais"], p["pisos"]
    e = _especificacion(p)
    losas = _niveles_losa(p)
    ol = opciones_losa(p)
    cub = None if p.get("tipo_cubierta") == "losa_concreto" else cubierta_planta(p, cumbrera)
    import modelo3d as M3
    mod = M3.modelo3d(p, cubierta={"cumbrera": cumbrera})
    cortes = cortes_proyecto(p)
    qc = _cantidades(p, cumbrera, mod)
    pag_ac = paginas_aceros(qc) if qc else [None]
    geo = geometria_marcas(mod) if qc else {}
    vd = vistas_despiece(p, mod)
    pag_d = [vd[i:i + 2] for i in range(0, len(vd), 2)]
    hay_losa = any(e["grupo"] == "losa" for e in mod["elementos"])
    gv, gc = despiece_piezas(p, mod, qc) if qc else ([], [])
    caj = {}                                                  # hojas de cajones: clave -> [(trazos, marcas, escala)]
    cim_g = [g for g in gv if g[0]["e"]["grupo"] == "cimiento"]
    if cim_g:
        caj["dc"] = hojas_cajon_vigas(p, mod, qc, geo, cim_g)
    if gc:
        caj["dcol"] = hojas_cajon_columnas(mod, qc, geo, gc)
    for n in range(1, N + 1):
        g_n = [g for g in gv if g[0]["e"]["grupo"] != "cimiento" and g[0]["e"]["piso"] == n]
        if g_n:
            caj[f"dv{n}"] = hojas_cajon_vigas(p, mod, qc, geo, g_n)
    gci = despiece_cierres(p, mod, qc) if qc and cub else []
    if gci:
        caj["dci"] = hojas_cajon_vigas(p, mod, qc, geo, gci, fn=cajon_cierre)
    pg = lambda k, n: [f"{k}{i or ''}" for i in range(n)]
    pc = lambda k: [k + (f"_{i}" if i else "") for i in range(len(caj.get(k, [])))]
    orden = (["portada", "espec_gen", "det"] + (["espec"] if e else []) + ["plantas", "cimentacion"] + (["cimentar"] if e else [])
             + pc("dc") + pc("dcol")
             + (["detalles_ld"] if e else []) + (["losas"] if losas else []) + (["opciones_losa"] if ol else [])
             + (["despiece_losa"] if hay_losa else []) + [k for n in range(1, N) for k in pc(f"dv{n}")]
             + (["uniones"] if e else []) + pc(f"dv{N}") + (["cortes"] if cortes else [])
             + pg("despiece", len(pag_d)) + ["mamposteria"] + (["cubierta"] if cub else [])
             + (["pcierre"] if gci else []) + pc("dci") + pg("aceros", len(pag_ac)) + ["cantidades"])
    num = {k: f"E-{i + 1:02d}" for i, k in enumerate(orden)}
    ctx = {"pais": pais, "N": N, "huella": P.huella(p), "motor": version_motor, "ultima": f"E-{len(orden):02d}",
           "fecha": str((p.get("confirmado") or {}).get("fecha") or ""),
           "ubicacion": " / ".join(str(v) for v in (p.get("ubicacion") or {}).values()).upper()}
    ejes = _ejes(p["muros"])
    tipos = _tipos(p.get("columnas") or [])
    pisos = list(range(1, N + 1))
    notas_base = ["COTAS EN METROS ENTRE EJES DE MURO; EJES EN LAS COORDENADAS DE LOS MUROS CONFIRMADOS.",
                  "LA ORIENTACIÓN DEL NORTE NO ESTÁ EN LOS DATOS: LA FLECHA ES DE REFERENCIA.",
                  "IMPRIMIR EN A3 HORIZONTAL AL 100 % PARA QUE LA ESCALA SEA VÁLIDA."]
    hojas, indice = [], {}

    def H(ctx, hid, contenido, *resto):
        indice[hid] = contenido
        return _hoja(ctx, hid, contenido, *resto)
    # E-01
    mk = marcas_planta(gv, gc)
    cuerpo, den, s = _plantas(p, pisos, ejes, tipos, cortes=cortes, marcas=mk)
    banda = _leyenda_planta(14, 241, False) + _notas(110, 241, notas_base + [f"MUROS DE {_g(round(float(p['niveles']['1']['t']) * 1000))} mm, UNIÓN A RAS: UNIDAD Y UNIÓN CON PENDIENTES (HOJA {num['espec_gen']})."] + ([f"CORTES {', '.join(c[0] + '-' + c[0] for c in cortes)}: HOJA {num['cortes']}."] if cortes else [])) + _norte_y_escala(178, 268, s)
    hojas.append(H(ctx, num["plantas"], "PLANTAS ESTRUCTURALES POR PISO", f"1:{den}", cuerpo, banda))
    # E-02
    cim = p.get("vigas_cimentacion") or []
    c = p.get("cimentacion") or {}
    if cim:
        cuerpo, den, s = _plantas(p, [1], ejes, tipos, cimentacion=True, marcas=mk)
        bs = sorted({_g(float(v["b"])) for v in cim})
        extra = [f"VIGAS DE CIMENTACIÓN: ANCHO b = {', '.join(bs)} m (DATO DEL PROYECTO)."]
        if c.get("b_mm") and c.get("h_mm"):
            extra.append(f"SECCIÓN DECLARADA b × h = {c['b_mm']} × {c['h_mm']} mm: DATO DECLARADO, NO REVISADO AQUÍ (MÍNIMOS EN " + num["det"] + ").")
        extra.append(f"FONDO DE CIMENTACIÓN: {c['fondo_mm']} mm BAJO EL TERRENO: DATO DECLARADO, NO REVISADO AQUÍ." if c.get("fondo_mm")
                     else "PROFUNDIDAD DE CIMENTACIÓN: LA DEFINE EL INGENIERO.")
        banda = _leyenda_planta(14, 241, True) + _notas(110, 241, extra + notas_base[:1]) + _norte_y_escala(178, 268, s)
        esc = f"1:{den}"
    elif pais == "PE":                    # en Perú no existe la pregunta de la viga bajo cada muro: cimiento corrido
        dim = _item(e, "cimiento", "dimensiones") if e else None
        cuerpo = [T(210, 120, "CIMIENTO CORRIDO: LO DEFINE EL INGENIERO" + (f" {_ref(dim)}" if dim else ""), 4, "middle", negrita=True),
                  T(210, 128, dim["nota"] if dim else "SIN ESPECIFICACIÓN: FALTA EL ESPESOR DE LA LOSA (DATO «LOSA»).", 2.6, "middle")]
        banda, esc = _notas(14, 241, notas_base[1:]), "—"
    else:
        cuerpo = [T(210, 120, "EL PROYECTO NO TRAE LA MALLA DE VIGAS DE CIMENTACIÓN", 4, "middle", negrita=True),
                  T(210, 128, "RESPONDA «SÍ» A LA VIGA BAJO CADA MURO PARA DIBUJAR ESTA HOJA.", 2.6, "middle")]
        banda, esc = _notas(14, 241, notas_base[1:]), "—"
    hojas.append(H(ctx, num["cimentacion"], "PLANTA DE CIMENTACIÓN", esc, cuerpo, banda))
    # E-03
    if e:
        estado = [f"ESTADO DEL GENERADOR: {e['estado']}. {e['limite']}".upper(),
                  "TODA CIFRA LLEVA SU PASAJE; LO QUE LA NORMA NO FIJA DICE «LO DEFINE EL INGENIERO»."]
        cuerpo = _detalles(p, e) + [_fo(272, 16, 134, 216, _cuadro_columnas(p, e, tipos))]
        notas3 = estado + [f"RADIOS DE DOBLEZ Y LARGO DE GANCHOS SIN CIFRA: ILUSTRATIVOS (VER {'C.7.2' if pais == 'CO' else 'E.060 7.2'} "
                           "CON EL INGENIERO).", "CUADRO DE ESPECIFICACIÓN POR PIEZA: HOJA " + num["espec"] + ".",
                           "DETALLES EN 3D: VER LOS ENLACES EN LA CABECERA DE ESTA PÁGINA (PANTALLA)."]
        hojas.append(H(ctx, num["det"], "CUADRO DE COLUMNAS Y DETALLES", "INDICADA", cuerpo, _notas(14, 241, notas3, n=190)))
        hojas.append(H(ctx, num["espec"], "CUADRO DE ESPECIFICACIÓN POR PIEZA", "—", [_fo(15, 16, 390, 216, _cuadro_especificacion(e), 0.13)],
                           _notas(14, 241, estado, n=190)))
        hojas.append(H(ctx, num["uniones"], "OPCIONES DE UNIÓN MURO-COLUMNA", "1:5", *_uniones(p, e)))
    else:
        cuerpo = [T(120, 110, "SIN ESPECIFICACIÓN: EN PERÚ HACE FALTA EL ESPESOR DE LA LOSA (DATO «LOSA»)", 3, "middle", negrita=True),
                  _fo(272, 16, 134, 216, _cuadro_columnas(p, None, tipos))]
        notas3 = ["LOS DETALLES Y EL CUADRO DE ESPECIFICACIÓN SE DIBUJAN CUANDO EXISTA LA ESPECIFICACIÓN."]
        hojas.append(H(ctx, num["det"], "CUADRO DE COLUMNAS Y DETALLES", "INDICADA", cuerpo, _notas(14, 241, notas3)))
    hojas.append(H(ctx, num["espec_gen"], "ESPECIFICACIONES GENERALES", "—",
                       [_fo(15, 16, 390, 216, '<div style="column-count:2;column-gap:60px">' + _cuadro_espec_gen(pais) + _cuadro_pendientes(p, num) + "</div>", 0.17)],
                       _notas(14, 241, ["CADA FILA RESUME UN PASAJE APROBADO (NUMERAL A LA DERECHA); SIN PASAJE: LO DEFINE EL INGENIERO.",
                                        f"CIFRAS POR PIEZA (SECCIONES, ACERO, ESTRIBOS): HOJAS {num['det']} Y {num['espec']}." if e else "CIFRAS POR PIEZA: FALTA LA ESPECIFICACIÓN.",
                                        "LAS CARGAS VIVAS SON LAS DE LA MEMORIA DE CÁLCULO; DEBEN FIGURAR EN LOS PLANOS."], n=150)))
    if cortes:
        tr, den_c = _hoja_cortes(p, mod, cortes)
        notas_k = ["GEOMETRÍA DEL MISMO MODELO DEL 3D: SE DIBUJA LO QUE EL PLANO DE CORTE ATRAVIESA (SIN LO QUE SE VE DETRÁS).",
                   "ALFÉIZAR, ESPESORES DE LOSA SIN DECLARAR, CIMIENTO DE PERÚ, CONTRAPISO Y CUBIERTA: SUPUESTOS DEL 3D (VER SUS FICHAS).",
                   "NIVELES EN METROS DESDE EL PISO TERMINADO DEL PRIMER PISO."]
        hojas.append(H(ctx, num["cortes"], "CORTES DE LA EDIFICACIÓN", f"1:{den_c}", tr, _notas(14, 241, notas_k, n=150)))
    esc_d, dib = _escala_despiece(mod, vd), set()
    hd = []
    for i, vv in enumerate(pag_d):
        tr, d = _hoja_despiece(p, mod, vv, esc_d)
        dib |= d
        hd.append((num[f"despiece{i or ''}"], f"ALZADO DE REFUERZO POR EJE ({i + 1} DE {len(pag_d)}): " + ", ".join(v[2] for v in vv), tr))
    if hay_losa:
        tipo_l = "placafacil" if any(e["grupo"] == "perfil" for e in mod["elementos"]) else ""
        tr_l, d = _hoja_despiece_losa(p, mod, qc, tipo_l)
        dib |= d
    for paginas in caj.values():
        for _, mk, _ in paginas:
            dib |= mk
    cuadre = cuadre_despiece(qc, dib) if qc else None
    for k, (h, t, tr) in enumerate(hd):
        notas_d = ["ACERO DEL MISMO MODELO DEL 3D, PROYECTADO SOBRE EL PLANO DEL EJE; CONCRETO Y MUROS EN GRIS. UNA ELEVACIÓN POR EJE CON MURO DE CARGA.",
                   "LARGOS DE ANCLAJE, GANCHOS Y TRASLAPOS: LOS DEL 3D (VER SUS FICHAS); LOS QUE LA NORMA NO FIJA SON SUPUESTOS.",
                   "RÓTULOS NUMERADOS (SIN GUÍAS) CON LA LISTA A LA DERECHA; CADA PIEZA ESTÁ FIGURADA EN SU CAJÓN DE DESPIECE Y EN LA TABLA DE ACEROS (HOJA " + num["aceros"] + ")."]
        if cuadre and k == len(hd) - 1:
            notas_d.append(cuadre)
        hojas.append(H(ctx, h, t.split(":")[0], f"1:{esc_d[0]}", tr, _notas(14, 241, notas_d, n=150)))
    if hay_losa:
        tl = _tipo_efectivo(p)[0]
        if tl == "aligerada":
            notas_l = ["VIGUETAS Y MALLAS DEL MISMO MODELO DEL 3D, CON LAS MARCAS DE LA TABLA DE ACEROS.",
                       "BARRAS DE VIGUETA CON GANCHO DE 90° EN LOS APOYOS, COMO LAS DIBUJA EL 3D; ℓdh, ESPACIO DISPONIBLE Y LARGO DE CORTE EN LA FICHA DE CADA BARRA DEL 3D.",
                       "SI ℓdh NO CABE EN LA VIGA, LO RESUELVE EL INGENIERO."]
        else:
            notas_l = [("LOSA PLACAFÁCIL: PERFILES Y BLOQUELÓN LOS DA EL FABRICANTE; AQUÍ SOLO SE DESPIEZA LA MALLA DE LA TORTA."
                        if tl == "placafacil" else "LOSA MACIZA: MALLAS DEL MISMO MODELO DEL 3D, CON LAS MARCAS DE LA TABLA DE ACEROS."),
                       "MARCAS Y LARGOS DE CORTE: TABLA DE ACEROS."]
        if pais == "PE" and tl == "aligerada":
            notas_l.append("PERÚ: ARMADO DE LA VIGUETA ILUSTRATIVO; LO DEFINE EL INGENIERO.")
        hojas.append(H(ctx, num["despiece_losa"], "DESPIECE DE LA LOSA", "INDICADA", tr_l, _notas(14, 241, notas_l, n=150)))
    tit_caj = {"dc": "DESPIECE DE VIGAS DE CIMENTACIÓN", "dcol": "DESPIECE DE COLUMNETAS", "dci": "DESPIECE DE VIGAS DE CIERRE"}
    for k, paginas in caj.items():
        n = int(k[2:]) if k.startswith("dv") else 0
        t = tit_caj.get(k) or (f"DESPIECE VIGAS AMARRE Y DINTELES N{n}" if n < N or p.get("tipo_cubierta") == "losa_concreto"
                               else f"DESPIECE VIGAS DE REMATE Y DINTELES N{n}")
        for i, (tr, _, den) in enumerate(paginas):
            notas_c = ["CADA CAJÓN ES UNA PIEZA TIPO: ACERO DEL MISMO MODELO DEL 3D, EXTRAÍDO EN CARRILES A LA ESCALA DEL CAJÓN, CON SUS GANCHOS.",
                       "RÓTULO DE CADA BARRA: CANTIDAD Y DIÁMETRO, MARCA Y L = LARGO RECTO / LARGO DE CORTE EN cm; GANCHOS Y PATAS EN cm JUNTO A ELLOS.",
                       "ESTRIBOS: UNA MARCA POR ESTRIBO Y «n e @ s» (s EN cm) POR ZONA; LA SUMA DE LAS ZONAS ES «CANTIDAD» (EL ESTRIBO ENTRE DOS ZONAS CUENTA EN LA PRIMERA). "
                       "FIGURA DEL ESTRIBO CON MEDIDA EXTERIOR. SECCIÓN A-A SIN ESCALA.",
                       "LA CARTILLA DE LA DERECHA FIGURA SOLO LAS MARCAS DE ESTA HOJA; EL TOTAL DEL PROYECTO ESTÁ EN LA TABLA DE ACEROS (HOJA " + num["aceros"] + ").",
                       EMPALMES] + (["VIGA DE CIERRE: ALZADO A ESCALA CON LA VIGA DE AMARRE DEBAJO (LÍNEA DISCONTINUA); ESTRIBOS VERTICALES SOLO DONDE "
                                     "LA VIGA TIENE SU ALTO COMPLETO, «n e @ s» MEDIDO A LO LARGO DE LA PENDIENTE; BARRAS EXTRAÍDAS EN SU FORMA REAL. "
                                     "ARMADO SUPUESTO (EL DE LA VIGA DE AMARRE DEL PISO)."] if k == "dci" else [])
            hojas.append(H(ctx, num[k + (f"_{i}" if i else "")], t + (f" ({i + 1} DE {len(paginas)})" if len(paginas) > 1 else ""),
                               "INDICADA", tr, _notas(14, 241, notas_c, n=150)))
    for i, pg in enumerate(pag_ac):
        if pg is None:
            cuerpo = _pendiente("LA TABLA DE ACEROS SALE DE ESE MÓDULO; AÚN NO EXISTE.")
        else:
            ult = i == len(pag_ac) - 1
            cuerpo = [_fo(16 + k * 196, 16, 192, 216, _cuadro_aceros(qc, col, ult and k == len(pg) - 1, geo), 0.1) for k, col in enumerate(pg)]
        hojas.append(H(ctx, num[f"aceros{i or ''}"], f"TABLA DE ACEROS ({i + 1} DE {len(pag_ac)})", "SIN ESCALA", cuerpo,
                           _notas(14, 241, [ESTIMADO + ": CIFRAS DE app/cantidades.py, DEL MISMO MODELO DEL 3D.",
                                            "LARGO DE CORTE CON GANCHOS Y TRASLAPOS DEL 3D; MASA = 7850 kg/m³ × ÁREA NOMINAL (SUPUESTO).", EMPALMES,
                                            "LA MARCA SALE TAMBIÉN EN LA FICHA DE CADA BARRA DEL 3D Y EN EL DESPIECE."], n=150)))
    txt5, pid5 = BLOQUE5[pais]
    hojas.append(H(ctx, num["cantidades"], "CANTIDADES ESTIMADAS", "SIN ESCALA",
                       [_fo(16, 16, 388, 216, _cuadro_cantidades(p, qc), 0.11)] if qc else _pendiente("ACERO, CONCRETO, LADRILLO Y MORTERO SALEN DE ESE MÓDULO; AÚN NO EXISTE."),
                       _notas(14, 241, [ESTIMADO + ": DESPERDICIO SUPUESTO (VER TABLA); SIN PRECIOS.",
                                        "LADRILLO: BLOQUE N.º 5 SANTAFÉ, 12,25 UN/m² CON JUNTA DE 1 cm (FICHA DEL FABRICANTE, NO NORMA).",
                                        ("ADVERTENCIA: " + txt5 + " " + _r(pid5)).upper()], n=150)))
    if e:
        notas_c = ["EL CORTE MUESTRA UN MURO DE CARGA DE FACHADA: CONTRAPISO A LA IZQUIERDA (INTERIOR) Y TERRENO A LA DERECHA (EXTERIOR).",
                   "ESPESORES DE LA CAPA QUE SE RETIRA, DEL RELLENO Y DEL CONTRAPISO: ILUSTRATIVOS.",
                   "LA CAPACIDAD DEL SUELO Y LA PROFUNDIDAD REAL LAS FIJA EL ESTUDIO DE SUELOS; ESTE CORTE NO LAS REEMPLAZA."]
        cuerpo = _corte_cimentar(p, e) + [_fo(262, 16, 144, 216, _cuadro_cimentar(pais), 0.13)]
        hojas.append(H(ctx, num["cimentar"], "CORTE DE CIMENTACIÓN Y RECOMENDACIONES PARA CIMENTAR", "1:10" if pais == "CO" else "INDICADA",
                           cuerpo, _notas(14, 241, notas_c, n=150)))
    notas_m = ["DIBUJO DE LADRILLOS Y JUNTAS ILUSTRATIVO: LA APP NO CONOCE LA UNIDAD; SUS MEDIDAS LAS DA EL FABRICANTE.",
               "CUBIERTA (PENDIENTE, CORREAS, TEJA Y ALEROS): SUPUESTA, LA MISMA DEL 3D; LA VERIFICA LA MEMORIA DE CÁLCULO."]
    hojas.append(H(ctx, num["mamposteria"], "DETALLES DE MAMPOSTERÍA: CUCHILLA, PEGA Y MORTERO", "INDICADA",
                       _mamposteria(p, cub), _notas(14, 241, notas_m, n=150)))
    if losas:
        info = {}
        cuerpo, den, s = _plantas(p, losas, ejes, tipos, capa=_capa_losa(p, info),
                                  titulo=lambda n: f"LOSA {'DE CUBIERTA' if n == N else 'DE ENTREPISO'} NIVEL {n}: VIGAS Y " + ("PERFILES" if _tipo_efectivo(p)[0] == "placafacil" else "VIGUETAS"))
        banda = _notas(14, 241, _bloque_losa(p, e, info), n=150) + _norte_y_escala(196, 268, s)
        hojas.append(H(ctx, num["losas"], "PLANTA DE LOSAS: VIGAS DE AMARRE Y " + ("PERFILES" if _tipo_efectivo(p)[0] == "placafacil" else "VIGUETAS"), f"1:{den}", cuerpo, banda))
    if ol:
        notas_o = [f"LUZ QUE GOBIERNA: {_g(ol['luz'])} m, LA MAYOR LUZ CORTA A EJES DE LOS PAÑOS (NIVEL {ol['nivel']}, P-{ol['pano']}, "
                   "HOJA DE LOSAS); ENTRE FILAS DE UNA TABLA SE TOMA LA SIGUIENTE (LADO SEGURO).",
                   "APOYO SIMPLE SUPUESTO PARA EL ESPESOR MÍNIMO (LADO SEGURO); CON CONTINUIDAD EL INGENIERO PUEDE REDUCIRLO.",
                   "GANCHOS, LARGOS DE ANCLAJE Y PIEZAS PREFABRICADAS SIN CIFRA: ILUSTRATIVOS."]
        hojas.append(H(ctx, num["opciones_losa"], "OPCIONES DE LOSA: MACIZA, ALIGERADA Y " + ("PLACAFÁCIL" if p["pais"] == "CO" else "PREFABRICADA"), "1:10",
                           _hoja_losas(p, e, ol), _notas(14, 241, notas_o, n=150)))
    if e:
        notas_ld = ["LOSA: TIPO DEL PROYECTO O, SI NO LO DECLARA, EL MÁS USADO (SUPUESTO). DINTEL: EL VANO MÁS ANCHO, CON LOS SUPUESTOS DEL 3D.",
                    "GANCHOS, LARGOS DE ANCLAJE Y POSICIÓN DE LAS JUNTAS DEL CONTRAPISO SIN CIFRA: ILUSTRATIVOS.",
                    ("CONTRAPISO: VALORES DE GUÍA (ACI), NO NORMA; E.2.2.5 EXIGE AISLARLO DEL SOBRECIMIENTO." if pais == "CO" else
                                                                     "CONTRAPISO: LA E.070 NO LO REGULA; ESPESOR ILUSTRATIVO; LO DEFINE EL INGENIERO.")]
        hojas.append(H(ctx, num["detalles_ld"], "DETALLES DE LOSA EN EL APOYO, DINTEL Y CONTRAPISO", "INDICADA",
                           _hoja_ld(p, e, ol), _notas(14, 241, notas_ld, n=150)))
    if cub:
        cuerpo, den, s = _plantas(p, [N], ejes, tipos, capa=_capa_cubierta(cub), titulo=lambda n: "PLANTA DE CUBIERTA",
                                  caja=_caja_cubierta(p, cub))
        cuerpo += _conexion_correa(cub, 18, 22, p, cumbrera)
        banda = _notas(14, 241, _notas_cubierta(cub), n=150) + _norte_y_escala(196, 268, s)
        hojas.append(H(ctx, num["cubierta"], "PLANTA DE CUBIERTA: CORREAS Y CUCHILLAS", f"1:{den}", cuerpo, banda))
    if gci:
        cuerpo, den, s = _plantas(p, [N], ejes, tipos, capa=_capa_cierres(cub, gci, p), titulo=lambda n: "PLANTA DE VIGAS DE CIERRE",
                                  caja=_caja_cubierta(p, cub))
        notas_ci = [("VIGA DE CIERRE = CINTA DE AMARRE DEL REMATE DE CULATA (E.4.5): ≥ 100 mm, ANCHO = MURO, ≥ 2 No. 3, ANCLADA EN LOS EXTREMOS. "
                     "SE ARMA COMO LA VIGA DE AMARRE DEL PISO: 4 No. 3 (DECISIÓN DEL INGENIERO)." if pais == "CO" else
                     "VIGA SOLERA INCLINADA COMO ARRIOSTRE SUPERIOR DE LA CUCHILLA (E.070 3.7 Y 29.9); ARMADO SUPUESTO = EL DE LA SOLERA DEL PISO; "
                     "LO DEFINE EL INGENIERO (29.10)."),
                    "EN AZUL: VIGAS DE CIERRE SOBRE LAS CUCHILLAS (ACHURADO), CON EL NOMBRE DE SU CAJÓN DE DESPIECE (HOJA "
                    + num["dci"] + "). LÍNEA DISCONTINUA: MANCHA DE LA CUBIERTA.",
                    "RECIBE LAS CORREAS: CONEXIÓN EN LA HOJA " + num["cubierta"] + "."]
        hojas.append(H(ctx, num["pcierre"], "PLANTA DE VIGAS DE CIERRE", f"1:{den}", cuerpo,
                       _notas(14, 241, notas_ci, n=150) + _norte_y_escala(196, 268, s)))
    indice[num["portada"]] = "ISOMÉTRICO GENERAL E ÍNDICE DE HOJAS"
    hojas.append(_hoja(ctx, num["portada"], indice[num["portada"]], "SIN ESCALA", _portada(mod, sorted(indice.items())),
                       _notas(14, 241, ["ORDEN DEL JUEGO: GENERALES, CIMENTACIÓN, COLUMNETAS, LOSAS, VIGAS POR NIVEL, MUROS, CORTES Y ALZADOS, "
                                        "CUBIERTA, ACEROS Y CANTIDADES.", "CADA PIEZA DE LAS PLANTAS LLEVA SU MARCA (VC, VA, D, CT); SU DESPIECE ESTÁ EN EL CAJÓN DE ESE NOMBRE."], n=150)))
    hojas.sort(key=lambda h: re.search(r'id="(E-\d+)"', h)[1])
    base = f"/detalles?pais={pais}&pisos={N}"
    enlaces = "".join(f'<li><a href="{base}&esc={k}" target="_blank" rel="noopener">{escape(t)}</a></li>' for k, t in esquemas)
    estado = f"Estado del generador: <b>{escape(e['estado'])}</b>." if e else "Sin especificación."
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lámina del proyecto</title><style>{CSS}</style></head><body>
<div class="np"><h1>Lámina del proyecto · {escape(pais)} · {N} piso(s)</h1>
<p>{escape(ctx['ubicacion'])} · datos {ctx['huella'][:12]} · motor {escape(version_motor[:12])} · {estado}</p>
<p class="sello">{escape(PIE)}</p>
<nav>{"".join(f'<a href="#{v}">{v} {_nav(k)}</a>' for k, v in num.items())}
<button onclick="print()">Imprimir o guardar en PDF (A3 horizontal)</button></nav>
<p class="angosto">En pantallas angostas cada hoja se desplaza hacia los lados para que el texto se pueda leer.
Para verla completa a tamaño real: <a href="#" onclick="print();return false">abrir para imprimir o guardar en PDF</a>.</p>
{f'<p>Detalles tipo en 3D, para {escape(pais)} y {N} piso(s):</p><ul>{enlaces}</ul>' if enlaces else ''}</div>
{"".join(hojas)}
</body></html>"""


def _autoprueba():
    import xml.dom.minidom
    p = P.ejemplo()
    s = html(p, "abc123")
    for svg in re.findall(r'<section class="hoja"[^>]*>(<svg.*?</svg>)</section>', s, re.S):
        xml.dom.minidom.parseString(svg)                         # cada hoja es SVG bien formado
    cruz = _contorno([((0, -0.15), (4, -0.15), (4, 0.15), (0, 0.15)), ((1.85, -2), (2.15, -2), (2.15, 2), (1.85, 2))])
    assert len(cruz) == 12 and abs(sum(math.dist(a, b) for a, b in cruz) - 16) < 1e-9   # sin líneas ocultas dentro del cruce
    e = _especificacion(p)
    col = {"espesor": _item(e, "columna", "espesor"), "recubrimiento": _item(e, "columna", "recubrimiento"),
           "estribos": _item(e, "columna", "estribos")}
    ci = {k: float(_item(e, "cimiento", k)["valor"]) for k in ("ancho", "recubrimiento al suelo")}
    lado = (ci["recubrimiento al suelo"] + _db(_item(e, "cimiento", "estribos")["valor"])) * 0.1
    patas = [float(v) for v in re.findall(r'A[^"]* L([\d.]+),[\d.]+" fill="none"', "".join(_corte(p, e, col, 6.35, 9.525)))]
    assert len(patas) == 2 and all(172 + lado <= v <= 172 + ci["ancho"] * 0.1 - lado for v in patas), patas   # fuera del recubrimiento
    # cortes, despiece y cantidades
    assert corte_elemento({"tipo": "caja", "min": [0, 0, 0], "max": [1, 2, 3]}, "y", 1) == [[(0, 0), (1, 0), (1, 3), (0, 3)]]
    assert corte_elemento({"tipo": "caja", "min": [0, 0, 0], "max": [1, 2, 3]}, "y", 5) == []
    assert "CORTE A-A" in s and "ELEVACIÓN DEL REFUERZO · EJE A" in s and "ELEVACIÓN DEL REFUERZO · EJE 1" in s
    assert all(ESP.EST.get(k) == "aprobado" for _, k in BLOQUE5.values())
    assert ("TABLA DE ACEROS" in s) and (ESTIMADO in s)
    if _cantidades(p, "auto") is None:
        assert s.upper().count("PENDIENTE (APP/CANTIDADES.PY)") == 2
    qf = {"acero": {"barras": [{"marca": "C1", "elemento": "columneta", "piso": 1, "ejes": "A-1", "diam": "No. 3", "n": 4,
                                "largo_m": 5.1, "forma": "L 0,11 + 5,0", "kg": 11.4}], "por_diametro": {"No. 3": {"m": 20.4, "kg": 11.4}}, "total_kg": 11.4},
          "concreto": [{"elemento": "columneta", "piso": 1, "m3": 0.21}], "concreto_total_m3": 0.21,
          "ladrillo": {"unidades": 1200, "rendimiento_un_m2": 12.25}, "mortero_m3": 0.8, "supuestos": ["prueba"]}
    assert "C1" in _cuadro_aceros(qf, qf["acero"]["barras"]) and "20,4" in _cuadro_aceros(qf, [])
    corta, larga = {"forma": "recta"}, {"forma": "x" * 60}
    assert [len(c) for pg in paginas_aceros({"acero": {"barras": [corta] * 150}}) for c in pg] == [60, 60, 30]
    assert [len(c) for pg in paginas_aceros({"acero": {"barras": [corta] * 115}}) for c in pg] == [60, 55, 0]
    assert [len(c) for pg in paginas_aceros({"acero": {"barras": [larga] * 40}}) for c in pg] == [30, 10]
    assert "0,21" in _cuadro_cantidades(p, qf) and "E.3.2.1" in _cuadro_cantidades(p, qf) and "Tabla2" in _cuadro_cantidades(dict(p, pais="PE"), qf)
    # despiece de la losa: cada vigueta tipo cuadra con las filas de la tabla (n viguetas × barras de esa marca por vigueta)
    import modelo3d as M3
    import json                                                  # casa de 2 pisos guardada por la prueba de punta a punta
    ruta = Path(__file__).resolve().parent / "evidencia" / "1300_proyecto_guardado.json"
    qal = None
    if ruta.exists():
        pal = dict(json.loads(ruta.read_text(encoding="utf-8"))["proyecto"], losa_aligerada={"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 600})
        mal = M3.modelo3d(pal, cubierta={"cumbrera": "auto"})
        qal = _cantidades(pal, "auto", mal)
    if qal:
        filas = {b["marca"]: b["n"] for b in qal["acero"]["barras"]}
        for v in viguetas_tipo(mal, qal):
            for mc in {mc for _, mc, _ in v["barras"]}:
                assert filas[mc] == v["n"] * sum(m == mc for _, m, _ in v["barras"]), (mc, v["n"])
        assert "SUMAN" in cuadre_despiece(qal, {b["marca"] for b in qal["acero"]["barras"]}) and "SIN ELEVACIÓN" not in cuadre_despiece(qal, {b["marca"] for b in qal["acero"]["barras"]})
        assert "SIN ELEVACIÓN" in cuadre_despiece(qal, set())
    # cubierta en L: cumbrera solo sobre la teja (no cruza la muesca); un agua sin cumbrera y con su nota
    pL = dict(M3.ejemplo("CO"), cubierta_contorno=[[-0.06, -0.06], [6.06, -0.06], [6.06, 5.0], [4.0, 5.0], [4.0, 8.06], [-0.06, 8.06]])
    for ag in (1, 2):
        cL = cubierta_planta(dict(pL, cubierta_aguas=ag), "x")
        tj = cL["rects"]["teja"]
        trazos = "".join(_cumbrera_y_aguas(cL, tj, lambda x: x * 10, lambda y: -y * 10))
        assert ("CUMBRERA" in trazos) == (ag == 2) and ("UN AGUA" in _notas_cubierta(cL)[0]) == (ag == 1)
        for x0, y0, x1, y1 in (tuple(float(v) / 10 for v in q) for q in re.findall(r'x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"[^>]*stroke-width="0.6"', trazos)):
            assert any(r[0] - 0.01 <= min(x0, x1) and max(x0, x1) <= r[2] + 0.01 and r[1] - 0.01 <= -y0 <= r[3] + 0.01 for r in tj)
    f = {"normal": "z", "plantilla": [[0.1, 0.2, 0]]}
    assert _pts_estribo(f, [1, 2, 3, -1, 1]) == [[0.9, 2.2, 3]]
    nh = s.count('class="hoja"')
    assert "REGLA DE CONTROL" in s and s.count("DEBE MEDIR 100 mm") == s.count('class="hoja"') >= 13
    assert f'id="E-{nh:02d}"' in s and "CUMBRERA" in s and "BORRADOR – NO ES UN PLANO PARA CONSTRUIR" in s and "No es un plano para construir" in s
    assert "LO DEFINE EL INGENIERO" in s or p["pais"] == "CO"
    assert all(ESP.EST.get(k) == "aprobado" for v in PASAJES_UNION.values() for k in v)   # E-05 solo cita pasajes aprobados
    assert "OPCIÓN NO REGULADA POR EL TÍTULO E" in s and "(E.4.1.1)" in s
    pe = dict(p, pais="PE", ubicacion={"departamento": "Junín", "provincia": "Huancayo", "distrito": "Huancayo"}, losa={"h_mm": 200})
    s_pe = html(pe, "abc123")
    assert s_pe.count('class="hoja"') >= 13 and "(E.070 11.2)" in s_pe and "(E.070 27.1)" in s_pe and "≤ 50" in s_pe
    # paños: cuadrado de 6 × 6 con muro de carga interior en x = 3 solo de y = 0 a 3: falta 3 m de viga para cerrar los anillos
    mu = lambda i, a, b, c, d: {"id": f"Q{i}", "piso": 1, "x0": a, "y0": b, "x1": c, "y1": d, "estructural": True}
    q6 = {"muros": [mu(1, 0, 0, 6, 0), mu(2, 6, 0, 6, 6), mu(3, 6, 6, 0, 6), mu(4, 0, 6, 0, 0), mu(5, 3, 0, 3, 3)], "vanos": []}
    pn = panos_losa(q6, 1)
    libres = {g for r in pn for g in r["libres"]}
    assert abs(sum((r["rect"][2] - r["rect"][0]) * (r["rect"][3] - r["rect"][1]) for r in pn) - 36) < 1e-9
    assert abs(sum(b - a for _, _, a, b in libres) - 3) < 1e-9, libres
    q6["muros"][4]["y1"] = 6                                       # muro completo: dos paños cerrados, sin viga faltante
    assert len(panos_losa(q6, 1)) == 2 and not any(r["libres"] for r in panos_losa(q6, 1))
    q6["vanos"] = [{"id": "V1", "piso": 1, "tipo": "puerta", "x0": 3, "y0": 2, "x1": 3, "y1": 3}]
    q6["muros"][4:] = [mu(5, 3, 0, 3, 2), mu(6, 3, 3, 3, 6)]       # puerta en el muro de carga: la viga sigue encima
    assert len(panos_losa(q6, 1)) == 2 and not any(r["libres"] for r in panos_losa(q6, 1))
    # 6-dic: los bordes de dos ventanas dejan una columna de celdas de 0,10 m (x 3,4–3,5) y una fila que corta en y = 1,8;
    # una línea sin muro ni viga no separa paños aunque el tramo mida ≤ TOL_LOSA (antes salía un paño de 0,20 m)
    q7 = {"muros": [mu(1, 0, 0, 2.5, 0), mu(2, 3.5, 0, 6, 0), mu(3, 6, 0, 6, 4), mu(4, 6, 4, 0, 4), mu(5, 0, 4, 0, 1.8),
                    mu(6, 0, 0.4, 0, 0), mu(7, 3.4, 0, 3.4, 4)],
          "vanos": [{"id": "V1", "piso": 1, "tipo": "ventana", "x0": 2.5, "y0": 0, "x1": 3.5, "y1": 0},
                    {"id": "V2", "piso": 1, "tipo": "ventana", "x0": 0, "y0": 0.4, "x1": 0, "y1": 1.8}]}
    assert sorted(r["rect"] for r in panos_losa(q7, 1)) == [(0, 0, 3.4, 4), (3.4, 0, 6, 4)] and not any(r["libres"] for r in panos_losa(q7, 1)), panos_losa(q7, 1)
    assert all(ESP.EST.get(k) == "aprobado" for v in CIMENTAR.values() for _, k, _ in v if k)   # recomendaciones solo de pasajes aprobados
    assert "Recomendaciones para cimentar" in s and "SUELO NATURAL FIRME" in s and "(E.050 24)" in s_pe and "≥ 800" in s_pe
    # mampostería: solo pasajes aprobados; cuchilla dibujada desde el 3D; en Perú la junta lleva las cifras de 10.2
    assert all(ESP.EST.get(k) == "aprobado" for v in MAMPOSTERIA.values() for filas in v.values() for _, k, _ in filas if k)
    assert all(ESP.EST.get(k) == "aprobado" for v in ESPEC_GEN.values() for filas in v.values() for _, k, _ in filas if k)
    assert "Mortero de pega" in s and "CINTA DE AMARRE" in s and "MEDIA CUCHILLA" in s and 'id="cl-cuch"' in s
    assert "10 A 15 mm" in s_pe and "Tabla 4" in s_pe and "CINTA DE AMARRE" not in s_pe
    assert "TECHO DE LOSA: NO HAY CUCHILLAS" in html(dict(p, tipo_cubierta="losa_concreto"), "x")
    # opciones de losa: tablas de Colombia por luz (entre filas, la siguiente) y E.060 9.1 en Perú
    assert _fila(MACIZA_CO, 2.03)[1] == 100 and _fila(MACIZA_CO, 4.01) is None and _fila(ALIG_CO, 3.6)[1] == 280
    assert all(ESP.EST.get(k) == "aprobado" for q in (p, pe) for o in opciones_losa(dict(q, pisos=2) if q["pisos"] < 2 else q)["opciones"].values()
               for _, k, _ in o["filas"] if k)
    assert ("OPCIONES DE LOSA" in s) == bool(opciones_losa(p))
    # PlacaFácil (Colombia): tabla del fabricante tal cual, luz redondeada hacia arriba; aviso si pasa de 3,80 m
    assert "probable errata" in _opcion_placafacil(2.65, 120)["filas"][1][0] and "errata" not in _opcion_placafacil(3.0, 120)["filas"][1][0]
    assert pf_carga(2.95)[0] == 210.6 and pf_carga(1.5)[0] == 1021.1 and pf_carga(3.81)[5] == 218.0 and pf_carga(4.01) is None
    assert _opcion_placafacil(3.0, 120)["aplica"] and not _opcion_placafacil(4.0, 120)["aplica"] and not _opcion_placafacil(3.0, 100)["aplica"]
    s_l, s_lpe = (html(dict(q, tipo_cubierta="losa_concreto"), "x") for q in (p, pe))
    assert "PLACAFÁCIL: CORTE TRANSVERSAL" in s_l and "PLACAFÁCIL" not in s_lpe and "OPCIONES DE LOSA" in s_lpe
    # cuadro de pendientes y exclusiones (E-02): unión adoptada y unidad de mampostería por país
    assert "Pendientes y exclusiones" in s_l and "unión a ras" in s_l and "muros divisorios" in s_l
    assert "chicotes o mechas" in s_lpe and "Tabla 2" in s_lpe and "Cubierta</td>" not in s_lpe
    # losa en el apoyo, dintel y contrapiso: solo pasajes aprobados; tipo supuesto si el proyecto no lo declara
    assert all(ESP.EST.get(k) == "aprobado" for v in PASAJES_LD.values() for k in v)
    assert "SIN DETALLE DE LOSA" in s and "DINTEL SOBRE EL VANO MÁS ANCHO" in s and "PUERTA P1" in s
    assert "PLACAFÁCIL: CORTE POR EL PERFIL EN SU APOYO" in s_l and "TIPO SUPUESTO" in s_l and "(E.070 15.6)" in s_lpe
    assert "LOSA ALIGERADA (ALIGERADO): CORTE POR LA VIGUETA" in s_lpe
    s_al = html(dict(p, tipo_cubierta="losa_concreto", losa_aligerada={"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 600}), "x")
    assert "LOSA ALIGERADA: CORTE POR LA VIGUETA EN SU APOYO" in s_al and "TIPO DEL PROYECTO" in s_al and "(E.4.4.4.1)" in s_al
    d = vano_dintel(p)                                             # puerta de 2,10 m en muro de 2,40 m: la viga baja 0,30 m
    assert d["unido"] and abs(d["hd"] - 0.3) < 1e-9 and d["puerta"]
    d = vano_dintel(dict(p, vanos=[dict(p["vanos"][0], tipo="ventana", alto=1.0)]))   # alféizar 0,90 + 1,0: dintel aparte
    assert not d["unido"] and abs(d["top"] - 1.9) < 1e-9 and abs(d["hd"] - 0.2) < 1e-9
    assert vano_dintel(dict(p, vanos=[])) is None
    cp = {"espesor_mm": (100, "", "ACI"), "base_mm": (150, "", ""), "junta_aislamiento_mm": (12, "", ""), "junta_sep_m": (3.0, "", ""),
          "junta_prof_mm": (25, "", ""), "relacion": (1.5, "", ""), "refuerzo": (0.0, "Sin refuerzo.", "")}
    o = "".join(_contrapiso(214, 22, p, cp)[0])
    assert "PLANTA DE JUNTAS DEL CONTRAPISO" in o and "PENDIENTE" not in o and "≤ 3 m" in o and "(ACI)" in o
    assert "MALLA: SIN REFUERZO." in o and "ESC. 1:" in o and o.count("<line") > 20   # dice si lleva malla y va acotada
    if contrapiso_datos(p):                                        # el módulo de la sesión de memoria, si ya está
        assert {"espesor_mm", "junta_sep_m", "junta_aislamiento_mm"} <= set(contrapiso_datos(p))
    assert "PENDIENTE" in "".join(_contrapiso(214, 22, p, None)[0])
    p["muros"][0]["id"] = '<script>"&'
    assert "<script>" not in html(p, "x")
    print("autoprueba de lámina: OK")


if __name__ == "__main__":
    _autoprueba()
