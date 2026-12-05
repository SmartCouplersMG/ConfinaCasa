"""Plano redibujado en SVG desde un `proyecto` (motor/proyecto.py). Es lo que el usuario revisa antes de confirmar:
se dibuja solo lo que está en los datos. Mismos datos, mismo archivo (sin fechas ni azar).

dibujar(p, propuestas=()) → texto SVG; propuestas = columnas de chequeos_co.proponer_columnas (en rojo, huecas).
Uso: python -I -X utf8 motor/plano.py proyecto.json plano.svg [--proponer]
     python -I -X utf8 motor/plano.py                    # autoprueba
"""
import json
import math
import sys
from fractions import Fraction as F
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chequeos_co as CH
import proyecto as P

E, MARGEN, SEP = 60, 70, 90                       # px por metro, margen y separación entre plantas


def _n(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _puntos(p):
    for k in ("muros", "vanos"):
        for x in p.get(k, []):
            for a, b in (("x0", "y0"), ("x1", "y1")):
                if _n(x.get(a)) is not None and _n(x.get(b)) is not None:
                    yield _n(x[a]), _n(x[b])
    for c in p.get("columnas", []):
        if _n(c.get("x")) is not None and _n(c.get("y")) is not None:
            yield _n(c["x"]), _n(c["y"])
    for partes in (p.get("diafragmas") or {}).values():
        for q in partes:
            for x, y in q.get("contorno", []):
                yield float(x), float(y)


def dibujar(p, propuestas=()):
    """La y de los datos crece hacia abajo en el dibujo, como en la tabla del usuario."""
    pts = list(_puntos(p))
    if not pts:
        raise ValueError("no hay nada que dibujar")
    x0, y0 = min(x for x, _ in pts), min(y for _, y in pts)
    w, h = max(x for x, _ in pts) - x0, max(y for _, y in pts) - y0
    pisos = range(1, (p.get("pisos") or 1) + 1)
    ancho = MARGEN * 2 + len(pisos) * w * E + (len(pisos) - 1) * SEP
    alto = MARGEN * 2 + h * E + 60
    ancho = max(ancho, 620)
    confirmado = (p.get("confirmado") or {}).get("sha256") == P.huella(p)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho:.0f}" height="{alto:.0f}" viewBox="0 0 {ancho:.0f} {alto:.0f}" '
         'font-family="sans-serif" font-size="10"><rect width="100%" height="100%" fill="#fff"/>',
         f'<text x="{MARGEN}" y="18" font-size="13" font-weight="bold">{"CONFIRMADO" if confirmado else "SIN CONFIRMAR"} · '
         f'{escape(str(p.get("pais")))} · datos {P.huella(p)[:12]}</text>']
    for i, piso in enumerate(pisos):
        ox = MARGEN + i * (w * E + SEP)
        X = lambda x: ox + (_n(x) - x0) * E
        Y = lambda y: MARGEN + (_n(y) - y0) * E
        o.append(f'<text x="{ox:.1f}" y="{MARGEN - 28}" font-size="12" font-weight="bold">Piso {piso}</text>')
        for q in (p.get("diafragmas") or {}).get(str(piso), []):
            pol = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in q["contorno"])
            o.append(f'<polygon points="{pol}" fill="none" stroke="#999" stroke-dasharray="6 4"/>')
        for tipo in ("muros", "vanos"):
            for m in p.get(tipo, []):
                if m.get("piso") != piso or None in [_n(m.get(k)) for k in ("x0", "y0", "x1", "y1")]:
                    continue
                duda = m.get("origen") == "sin_cota" or (tipo == "vanos" and _n(m.get("alto")) is None)
                color = "#d00" if duda else ("#e8a15c" if m.get("estructural") else "#cfcfcf") if tipo == "muros" else "#2a7fd4"
                grosor = 8 if tipo == "muros" else 4
                guion = ' stroke-dasharray="5 3"' if tipo == "vanos" else ""
                o.append(f'<line x1="{X(m["x0"]):.1f}" y1="{Y(m["y0"]):.1f}" x2="{X(m["x1"]):.1f}" y2="{Y(m["y1"]):.1f}" '
                         f'stroke="{color}" stroke-width="{grosor}"{guion}/>')
                mx, my = (X(m["x0"]) + X(m["x1"])) / 2, (Y(m["y0"]) + Y(m["y1"])) / 2
                L = ((_n(m["x1"]) - _n(m["x0"])) ** 2 + (_n(m["y1"]) - _n(m["y0"])) ** 2) ** 0.5
                giro = f' transform="rotate(-90 {mx:.1f} {my:.1f})"' if _n(m["x0"]) == _n(m["x1"]) else ""
                rotulo = f'{escape(str(m.get("id")))} {L:.2f}' + (" ?" if duda else "")
                o.append(f'<text x="{mx:.1f}" y="{my - 7:.1f}" text-anchor="middle" fill="{"#d00" if duda else "#222"}"{giro}>{rotulo}</text>')
        for lista, relleno, borde in (([c for c in p.get("columnas", [])], "#134f8c", "#134f8c"),
                                      (list(propuestas), "none", "#d00")):
            for c in lista:
                if c.get("piso") != piso or _n(c.get("x")) is None or _n(c.get("y")) is None:
                    continue
                bx, by = _n(c.get("bx")) or 0.20, _n(c.get("by")) or 0.20
                o.append(f'<rect x="{X(c["x"]) - bx * E / 2:.1f}" y="{Y(c["y"]) - by * E / 2:.1f}" width="{bx * E:.1f}" '
                         f'height="{by * E:.1f}" fill="{relleno}" stroke="{borde}" stroke-width="2"/>')
        o.append(f'<text x="{ox:.1f}" y="{MARGEN + h * E + 24:.1f}">Envolvente {w:.2f} × {h:.2f} m</text>')
    o.append(f'<text x="{MARGEN}" y="{alto - 14:.0f}">Naranja: muro estructural · gris: divisorio · azul discontinuo: puerta o '
             'ventana · cuadro azul: columna · cuadro rojo: columna PROPUESTA · rojo con ?: dato sin cota. Medidas en m.</text></svg>')
    return "\n".join(o)


def propuestas_de(p, metodo_co=False):
    """Columnas que propone el script para el proyecto (sin modificarlo). En Perú solo con metodo_co=True: se aplica la
    ubicación y separación de columnas de la NSR-10 (E.4.3), porque la regla peruana (E.070 20.1) está en borrador
    (decisión de Sergio, 1-dic-2026: proponer igual y advertirlo)."""
    if p.get("pais") != "CO" and not metodo_co:
        raise ValueError("propuesta de columnas no disponible para Perú: la regla de ubicación (E.070 20.1) está en borrador")
    e = P.a_entrada(p)
    muros = [dict(m, t=str(p["niveles"][str(m["piso"])]["t"])) for m in e["muros"]]
    # todas las columnas dibujadas, también las que no bajan: así no se vuelven a proponer (se avisan en la conversión)
    cols = [dict(c) for c in p["columnas"]]
    nuevas = CH.proponer_columnas(muros, e["vanos"], {int(n): v["altura_libre"] for n, v in p["niveles"].items()}, cols)
    return nuevas + _en_inclinados(p, cols + nuevas, e)


def _cruce(m, o):
    """Posición s a lo largo del muro inclinado m donde lo corta el segmento o (otro muro), si queda dentro de m y de o."""
    x0, y0, x1, y1 = (float(m[k]) for k in ("x0", "y0", "x1", "y1"))
    a0, b0, a1, b1 = (float(o[k]) for k in ("x0", "y0", "x1", "y1"))
    dx, dy, ex, ey = x1 - x0, y1 - y0, a1 - a0, b1 - b0
    den = dx * ey - dy * ex
    if abs(den) < 1e-9:
        return None
    t = ((a0 - x0) * ey - (b0 - y0) * ex) / den            # fracción a lo largo de m
    u = ((a0 - x0) * dy - (b0 - y0) * dx) / den            # fracción a lo largo de o
    L, Lo, tol = math.hypot(dx, dy), math.hypot(ex, ey), 0.05
    if -tol / L <= t <= 1 + tol / L and -tol / Lo <= u <= 1 + tol / Lo:
        return min(max(t, 0.0), 1.0) * L
    return None


def _en_inclinados(p, cols, e=None):
    """Muro inclinado estructural (decisiones de Sergio, 2-dic y 4-dic-2026): columna en cada extremo de cada tramo
    (los vanos parten el muro: sus bordes son extremos), en cada cruce con otro muro (E.4.3: intersecciones) y, entre
    esas, las que hagan falta, repartidas por igual, para no pasar de min(35 t; 1,5 h; 4 m) (E.4.3.3, el mismo criterio
    en los dos países). Sección cuadrada de 0,20 m (o t si es mayor): cubre el muro en cualquier ángulo; la ajusta quien diseña."""
    e = e or P.a_entrada(p)
    inc, out = e.get("muros_inclinados") or [], []
    cerca = lambda piso, x, y: any(c["piso"] == piso and abs(float(F(str(c["x"]))) - x) <= 0.05
                                   and abs(float(F(str(c["y"]))) - y) <= 0.05 for c in cols + out)
    for m in inc:
        if not m["estructural"]:
            continue
        nv = p["niveles"][str(m["piso"])]
        t, h = F(str(nv["t"])), F(str(nv["altura_libre"]))
        smax = float(min(35 * t, F(3, 2) * h, F(4)))
        x0, y0, x1, y1 = (float(m[k]) for k in ("x0", "y0", "x1", "y1"))
        L = math.hypot(x1 - x0, y1 - y0)
        b = max(t, F(20, 100))
        en = lambda s: (round(x0 + (x1 - x0) * s / L, 3), round(y0 + (y1 - y0) * s / L, 3))
        fijos = {0.0: "extremo de muro inclinado", L: "extremo de muro inclinado"}
        for o in e["muros"] + [o for o in inc if o is not m]:
            if o["piso"] == m["piso"] and o.get("estructural", True) and (s := _cruce(m, o)) is not None                     and min(s, L - s) > 0.05 and not any(abs(s - q) <= 0.05 for q in fijos):
                fijos[s] = "cruce con otro muro (muro inclinado)"
        for c in cols:                                       # columnas que ya están sobre el muro cuentan para la separación
            if c["piso"] == m["piso"]:
                xc, yc = float(F(str(c["x"]))), float(F(str(c["y"])))
                q = ((xc - x0) * (x1 - x0) + (yc - y0) * (y1 - y0)) / L
                d = abs((xc - x0) * (y1 - y0) - (yc - y0) * (x1 - x0)) / L
                if d <= 0.05 and 0.05 < q < L - 0.05 and not any(abs(q - r) <= 0.05 for r in fijos):
                    fijos[q] = None                          # ya existe: no se propone, pero parte la separación
        pts = sorted(fijos)
        for a, z in zip(pts, pts[1:]):                       # separación entre columnas fijas
            n = math.ceil(round((z - a) / smax, 9))
            for i in range(1, n):
                fijos[a + (z - a) * i / n] = "separación en muro inclinado"
        for s_, motivo in sorted(fijos.items()):
            x, y = en(s_)
            if motivo is None or cerca(m["piso"], x, y):
                continue
            out.append({"piso": m["piso"], "x": F(str(x)), "y": F(str(y)), "bx": b, "by": b, "motivo": motivo})
    return out


def _autoprueba():
    import xml.dom.minidom
    p = P.ejemplo()
    s = dibujar(p)
    xml.dom.minidom.parseString(s)                                   # SVG bien formado
    assert s == dibujar(p) and "SIN CONFIRMAR" in s and "S1 1.00" in s and "P1 1.00" in s
    assert "CONFIRMADO ·" in dibujar(P.confirmar(p, "x", "2026-11-30")).replace("SIN CONFIRMAR", "")
    p["muros"][0]["origen"] = "sin_cota"
    assert "S1 1.00 ?" in dibujar(p)
    p = P.ejemplo(); p["muros"][0]["id"] = '<script>"&'
    s = dibujar(p); xml.dom.minidom.parseString(s); assert "<script>" not in s
    p = P.ejemplo(); p["columnas"] = p["columnas"][1:]
    n = propuestas_de(p)
    assert len(n) == 1 and "#d00" in dibujar(p, n) and n[0]["bx"] and n[0]["by"]
    try:
        propuestas_de(dict(p, pais="PE")); raise AssertionError("debió fallar")      # en Perú solo con metodo_co=True
    except ValueError:
        pass
    p = P.ejemplo()             # muro inclinado de 5 m que cruza el muro N (y = 3) en x = 2,25 (s = 3,75 m): extremos, cruce y
    p["muros_inclinados"] = [{"id": "I1", "piso": 1, "x0": 0, "y0": 0, "x1": 3, "y1": 4, "estructural": True, "origen": "cota"}]
    q = _en_inclinados(p, [])   # una intermedia (3,75 > 1,5 h = 3,6 m)
    xy = lambda q: [(float(c["x"]), float(c["y"])) for c in q]
    assert xy(q) == [(0, 0), (1.125, 1.5), (2.25, 3), (3, 4)], q
    assert "cruce" in q[2]["motivo"] and len(_en_inclinados(p, [{"piso": 1, "x": 0, "y": 0}])) == 3
    # sin el muro N (no cruza nada) y con una puerta de s = 1 a 2 m: extremos de los tramos = bordes del vano
    p["muros"] = [m for m in p["muros"] if m["id"] != "N"]
    p["muros_inclinados"][0]["vanos"] = [{"id": "PI", "tipo": "puerta", "desde": 1, "hasta": 2, "alto": 2.1, "origen": "cota"}]
    assert not P.validar(p)[0], P.validar(p)[0]
    assert xy(_en_inclinados(p, [])) == [(0, 0), (0.6, 0.8), (1.2, 1.6), (3, 4)], xy(_en_inclinados(p, []))
    malo = {**p, "muros_inclinados": [{**p["muros_inclinados"][0], "vanos": [{"id": "PI", "tipo": "puerta", "desde": 4.9, "hasta": 5.5, "alto": 2.1, "origen": "cota"}]}]}
    assert any("dentro del muro" in x for x in P.validar(malo)[0])
    print("autoprueba de plano: OK")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        _autoprueba()
    else:
        p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        Path(sys.argv[2]).write_text(dibujar(p, propuestas_de(p) if "--proponer" in sys.argv else ()), encoding="utf-8")
        print("escrito", sys.argv[2])
