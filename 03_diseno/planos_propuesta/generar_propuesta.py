"""Propuesta visual (PNG A3 horizontal, 150 dpi) de los planos que entregaría la app: planta tipo CAD con marcas de
alzado, alzado por muro y despiece por muro con su tabla. Dos composiciones de hoja para que Sergio elija:
  A: una hoja por muro (alzado + despiece + tabla);  B: alzados juntos en una hoja y despiece agrupado en otra.

Proyecto: el ejemplo de Colombia del front (casa 6 × 8 m, 2 pisos, h = 2,40 m, t = 0,12 m, Villavicencio) en formato
proyecto v1, con las aberturas del 2.º piso alineadas sobre las del 1.º (como propone propuesta_muros.continuidad) y
las columnas que propone el motor (plano.propuestas_de, en rondas hasta que no propone más).
Cifras: solo motor/especificacion.py (con su pasaje) y el proyecto. Lo que la norma no fija va rotulado SUPUESTO,
ILUSTRATIVO o LO DEFINE EL INGENIERO. Es una propuesta de presentación, no un plano para construir.
Uso: python -X utf8 03_diseno/planos_propuesta/generar_propuesta.py
"""
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon, Rectangle  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "motor")]
import especificacion as ESP  # noqa: E402
import plano  # noqa: E402
import proyecto as P  # noqa: E402

plt.rcParams.update({"font.family": "Arial", "lines.scale_dashes": False, "hatch.linewidth": 0.35})
PT = 72 / 25.4                  # puntos por mm de papel
TMIN = 2.0                      # alto mínimo de letra (mm, como app/lamina.py)
EJE = (0, (6 * PT, 1.2 * PT, 1 * PT, 1.2 * PT))
OCULTA = (0, (2 * PT, 1 * PT))
GRIS = "#d9d9d9"

# ------------------------------------------------------------------ supuestos de dibujo (no son cifras de la norma)
PEND = 0.30          # pendiente de la cubierta a dos aguas: SUPUESTO (la define el diseño de cubierta)
TERRENO = -0.10      # nivel del terreno bajo NPT: SUPUESTO (E.2.2.4 pide que el sobrecimiento sobresalga ≥ 80 mm)
SOBRE_H = 0.20       # alto del sobrecimiento de concreto: SUPUESTO
ANTEPECHO = 0.90     # antepecho de ventanas: dato del ejemplo del front (campo alf); proyecto v1 no lo guarda
HILADA, LADRILLO = 0.10, 0.30   # dibujo de hiladas: ILUSTRATIVO
EST_1 = 0.05         # primer estribo a 50 mm de la cara: SUPUESTO
BARRA_COMERCIAL = 6.0  # solo para avisar en la tabla: SUPUESTO


# ================================================================== proyecto
def proyecto():
    mu, va = [], []

    def m(i, piso, x0, y0, x1, y1, vs=()):
        dx, dy = x1 - x0, y1 - y0
        lg = math.hypot(dx, dy)
        ux, uy = dx / lg, dy / lg
        cortes = [0] + [c for (_, d, w, _) in vs for c in (d, d + w)] + [lg]
        for j in range(0, len(cortes), 2):
            a, b = cortes[j], cortes[j + 1]
            mu.append(dict(id=f"{i}s{j // 2}", piso=piso, x0=round(x0 + ux * a, 3), y0=round(y0 + uy * a, 3),
                           x1=round(x0 + ux * b, 3), y1=round(y0 + uy * b, 3), estructural=True, origen="cota"))
        for k, (tipo, d, w, alto) in enumerate(vs):
            va.append(dict(id=f"{i}V{k}", piso=piso, tipo=tipo, x0=round(x0 + ux * d, 3), y0=round(y0 + uy * d, 3),
                           x1=round(x0 + ux * (d + w), 3), y1=round(y0 + uy * (d + w), 3), alto=alto, origen="cota"))
    # 1.er piso: igual al ejemplo del front
    m("A1", 1, 0, 0, 6, 0, [("puerta", 2.5, 1.0, 2.1), ("ventana", 4.3, 1.2, 1.2)])
    m("E1a", 1, 6, 0, 6, 4); m("E1b", 1, 6, 4, 6, 8)
    m("C1a", 1, 0, 8, 3, 8, [("ventana", 0.9, 1.2, 1.2)]); m("C1b", 1, 3, 8, 6, 8)
    m("W1a", 1, 0, 0, 0, 4); m("W1b", 1, 0, 4, 0, 8)
    m("B1a", 1, 0, 4, 3, 4); m("B1b", 1, 3, 4, 6, 4, [("puerta", 0.4, 0.9, 2.1)]); m("I1", 1, 3, 4, 3, 8)
    # 2.º piso: aberturas alineadas sobre las del 1.º (en el front: ventana 2,4–3,6 en A, sin ventana en C, puerta 1,0–1,9 en B)
    m("A2", 2, 0, 0, 6, 0, [("ventana", 2.5, 1.0, 1.2)])
    m("E2a", 2, 6, 0, 6, 4); m("E2b", 2, 6, 4, 6, 8)
    m("C2", 2, 0, 8, 6, 8, [("ventana", 0.9, 1.2, 1.2)])
    m("W2a", 2, 0, 0, 0, 4); m("W2b", 2, 0, 4, 0, 8)
    m("B2", 2, 0, 4, 6, 4, [("puerta", 3.4, 0.9, 2.1)])
    p = dict(version=1, pais="CO", ubicacion=dict(departamento="Meta", municipio="Villavicencio"), pisos=2, uso="vivienda",
             tipologia="mamposteria_confinada", tipo_cubierta="liviana",
             niveles={"1": dict(altura_libre=2.4, t=0.12), "2": dict(altura_libre=2.4, t=0.12)},
             muros=mu, vanos=va, vanos_revisados=True, columnas=[])
    for _ in range(6):                                   # el 2.º piso solo cuenta cuando el 1.º ya está confinado
        nuevas = plano.propuestas_de(p)
        if not nuevas:
            break
        p["columnas"] += [dict(piso=c["piso"], x=float(c["x"]), y=float(c["y"]), bx=float(c["bx"]), by=float(c["by"]),
                               origen="usuario") for c in nuevas]
    err, _ = P.validar(p)
    assert not err, err
    return p


# ================================================================== hoja
class Hoja:
    def __init__(self, codigo, contenido, escala, ctx):
        self.codigo, self.contenido, self.escala, self.ctx = codigo, contenido, escala, ctx
        self.fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4), dpi=150)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, 420); self.ax.set_ylim(297, 0); self.ax.axis("off")
        self.segs = {}

    def L(self, x1, y1, x2, y2, w=0.18, ls="-", c="k", z=4):
        self.ax.plot([x1, x2], [y1, y2], lw=w * PT, ls=ls, color=c, solid_capstyle="butt", zorder=z)

    def PL(self, pts, w=0.18, ls="-", c="k", z=4, cerrar=False):
        pts = list(pts) + ([pts[0]] if cerrar else [])
        self.ax.plot([q[0] for q in pts], [q[1] for q in pts], lw=w * PT, ls=ls, color=c, zorder=z, solid_joinstyle="miter")

    def lineas(self, segs, w=0.13, c="#555", z=2):
        if segs:
            self.ax.add_collection(LineCollection(segs, linewidths=w * PT, colors=c, zorder=z))

    def T(self, x, y, s, h=2.2, ha="left", va="baseline", rot=0, b=False, c="k", z=8, fondo=False):
        assert h >= TMIN, (s, h)
        kw = {"bbox": dict(fc="white", ec="none", pad=0.6)} if fondo else {}
        self.ax.text(x, y, s, fontsize=h * PT, ha=ha, va=va, rotation=rot, fontweight="bold" if b else "normal",
                     color=c, zorder=z, rotation_mode="anchor", **kw)

    def R(self, x, y, w, h, lw=0.25, fc="none", ec="k", hatch=None, ls="-", z=3):
        self.ax.add_patch(Rectangle((x, y), w, h, lw=lw * PT, fc=fc, ec=ec, hatch=hatch, ls=ls, zorder=z))

    def POL(self, pts, lw=0.25, fc="none", ec="k", hatch=None, ls="-", z=3):
        self.ax.add_patch(Polygon(pts, closed=True, lw=lw * PT, fc=fc, ec=ec, hatch=hatch, ls=ls, zorder=z))

    # ---- cotas y símbolos
    def _tick(self, x, y):
        self.L(x - 0.8, y + 0.8, x + 0.8, y - 0.8, 0.35, z=5)

    def cota_h(self, x1, x2, y, txt, h=2.0, arriba=True):
        self.L(min(x1, x2) - 1, y, max(x1, x2) + 1, y, 0.13); self._tick(x1, y); self._tick(x2, y)
        ancho = 0.55 * h * len(txt)
        if abs(x2 - x1) >= ancho + 1:
            self.T((x1 + x2) / 2, y - 0.6 if arriba else y + 0.6 + h * 0.75, txt, h, "center")
        else:                                            # tramo corto: el texto va al lado, sin tapar la cota vecina
            self.T(max(x1, x2) + 1.2, y - 0.6, txt, h)

    def cota_v(self, x, y1, y2, txt, h=2.0, lado_corto=-1):
        self.L(x, min(y1, y2) - 1, x, max(y1, y2) + 1, 0.13); self._tick(x, y1); self._tick(x, y2)
        ancho = 0.55 * h * len(txt)
        if abs(y2 - y1) >= ancho + 1:
            self.T(x - 0.6, (y1 + y2) / 2, txt, h, "center", rot=90)
        else:
            self.T(x + lado_corto * 1.2, (y1 + y2) / 2 + h * 0.35, txt, h, "right" if lado_corto < 0 else "left")

    def burbuja(self, x, y, s, r=3.0):
        self.ax.add_patch(Circle((x, y), r, fc="white", ec="k", lw=0.25 * PT, zorder=6))
        self.T(x, y, s, 2.6, "center", "center_baseline", b=True)

    def nivel(self, x, y, txt, h=2.0, izq=False):
        """Marca de nivel: triángulo apoyado en la línea y el texto a su lado."""
        self.POL([(x, y), (x - 1.2, y - 1.6), (x + 1.2, y - 1.6)], 0.2, "k", z=6)
        self.L(x - 2, y, x + 2, y, 0.2)
        self.T(x - 2.5 if izq else x + 2.5, y - 0.4, txt, h, "right" if izq else "left")

    def titulo_dibujo(self, x, y, num, txt, esc):
        self.ax.add_patch(Circle((x + 3.5, y), 3.5, fc="white", ec="k", lw=0.35 * PT, zorder=6))
        self.T(x + 3.5, y, num, 2.6, "center", "center_baseline", b=True)
        self.T(x + 9, y + 0.3, txt, 3.2, b=True)
        self.L(x + 9, y + 1.5, x + 9 + 0.62 * 3.2 * len(txt), y + 1.5, 0.35)
        self.T(x + 9, y + 4.8, esc, 2.2)

    # ---- marco, cajetín y regla (mismo esquema que app/lamina.py)
    def _celda(self, x, y, w, h, rot, val="", t=2.2, b=False):
        self.R(x, y, w, h, 0.25, z=6)
        self.T(x + 1, y + 2.6, rot.upper(), 2.0, c="#444")
        if val:
            self.T(x + 1, y + h - 1.4, val, t, b=b)

    def cerrar(self, banda):
        c = self.ctx
        self.R(5, 5, 410, 287, 0.25); self.R(10, 10, 400, 277, 0.7); self.L(10, 236, 250, 236, 0.5)
        x, y = 250, 236
        self.R(x, y, 160, 51, 0.7, z=6)
        self.T(x + 80, y + 5, "PROPUESTA DE PRESENTACIÓN – NO ES UN PLANO PARA CONSTRUIR", 2.6, "center", b=True, c="#b3261e")
        self._celda(x, y + 7, 80, 8, "Proyecto", "VIVIENDA 2 PISOS · MAMPOSTERÍA CONFINADA", 2.0)
        self._celda(x + 80, y + 7, 80, 8, "Ubicación", c["ubic"], 2.0)
        self._celda(x, y + 15, 80, 8, "País y norma", "COLOMBIA · NSR-10 TÍTULO E", 2.0)
        self._celda(x + 80, y + 15, 80, 8, "Contenido", self.contenido, 2.0)
        self._celda(x, y + 23, 40, 8, "Escala", self.escala)
        self._celda(x + 40, y + 23, 40, 8, "Fecha de confirmación", "SIN CONFIRMAR", 2.0)
        self._celda(x + 80, y + 23, 30, 8, "Hoja", self.codigo, 2.6, True)
        self._celda(x + 110, y + 23, 50, 8, "Huella de datos", c["huella"][:16], 2.0)
        self._celda(x, y + 31, 40, 20, "Elaboró", "APP CONSTRUTHON", 2.0)
        self._celda(x + 40, y + 31, 40, 20, "Revisó")
        self._celda(x + 80, y + 31, 80, 20, "Firma del profesional responsable")
        rx, ry = 14, 283                                   # regla de control de 100 mm
        self.L(rx, ry, rx + 100, ry, 0.35)
        for k in range(0, 101, 10):
            self.L(rx + k, ry, rx + k, ry - (1.6 if k % 50 == 0 else 0.9), 0.2)
        self.T(rx, ry - 2.2, "REGLA DE CONTROL: DEBE MEDIR 100 mm IMPRESA; SI NO, LAS ESCALAS NO VALEN", 2.0)
        self.T(rx + 102, ry + 0.7, "100 mm", 2.0)
        yb = 241
        self.T(14, yb + 1, banda[0], 2.4, b=True)
        for i, s in enumerate(banda[1:]):
            self.T(14, yb + 4.6 + i * 2.9, s, 2.0)
        assert yb + 4.6 + (len(banda) - 2) * 2.9 < ry - 5, "notas de la banda chocan con la regla"

    def guardar(self, nombre):
        ruta = AQUI / nombre
        self.fig.savefig(ruta, dpi=150, facecolor="white")
        plt.close(self.fig)
        return ruta


def fm(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


def niv(v):
    return "±0,00" if abs(v) < 1e-9 else ("+" if v > 0 else "−") + fm(abs(v))


# ================================================================== datos derivados
def especificacion(p):
    e = ESP.especificacion_co(p["pisos"], int(round(p["niveles"]["1"]["t"] * 1000)))
    g = lambda pieza, campo: next(i for i in e["piezas"][pieza] if i["campo"] == campo)
    barra = lambda s: [(int(n), f"No. {k}") for n, k in re.findall(r"(\d+) No\. (\d)", s)][0]
    ref = lambda i: i["pasaje"].split("#")[1]
    S = {"e": e, "g": g, "ref": ref}
    S["cim_b"], S["cim_h"] = float(g("cimiento", "ancho")["valor"]) / 1000, float(g("cimiento", "altura")["valor"]) / 1000
    S["cim_long"] = barra(g("cimiento", "acero longitudinal")["valor"])
    S["cim_rec"] = float(g("cimiento", "recubrimiento al suelo")["valor"]) / 1000
    S["col_long"] = barra(g("columna", "acero longitudinal")["valor"])          # 1.ª opción: 4 No. 3 (DECISIÓN de Sergio)
    S["col_rec"] = float(g("columna", "recubrimiento")["valor"]) / 1000
    S["viga_h"] = float(g("viga_de_amarre", "altura mínima")["valor"]) / 1000
    S["viga_long"] = barra(g("viga_de_amarre", "acero longitudinal")["valor"])
    S["viga_rec"] = float(g("viga_de_amarre", "recubrimiento")["valor"]) / 1000
    assert "No. 2" in g("columna", "estribos")["valor"] and "200" in g("columna", "estribos")["valor"]
    assert "No. 2 a 200" in g("cimiento", "estribos")["valor"]
    assert "a 100 mm en los primeros 500 mm" in g("viga_de_amarre", "estribos")["valor"]
    assert "12 db" in g("columna", "remate del vertical")["valor"] and "12 db" in g("viga_de_amarre", "anclaje en extremos")["valor"]
    assert "135° + 6 db" in g("columna", "gancho del estribo")["valor"]
    S["db"] = {k: float(v) / 1000 for k, v in ESP.DB.items()}
    return S


def kg_m(barra, S):
    d = S["db"][barra]
    return math.pi * d * d / 4 * 7850                     # masa nominal: π db²/4 × 7 850 kg/m³


class Casa:
    """Geometría de alzado de la casa: niveles (m) y elementos por eje."""
    def __init__(self, p, S):
        self.p, self.S = p, S
        self.t = p["niveles"]["1"]["t"]
        h = p["niveles"]["1"]["altura_libre"]
        vh = S["viga_h"]
        self.z = {"fondo": -(S["cim_h"] + SOBRE_H), "cim_sup": -SOBRE_H, "npt1": 0.0, "v1": h, "npt2": h + vh,
                  "v2": 2 * h + vh, "enrase": 2 * h + 2 * vh}
        assert self.z["fondo"] <= -0.50 + 1e-9        # E.2.2.4: fondo a ≥ 500 mm bajo el acabado del 1.er piso
        self.cols = p["columnas"]
        k = {}
        for c in sorted(self.cols, key=lambda c: (-c["y"], c["x"])):
            k.setdefault((c["x"], c["y"]), f"C{len(k) + 1}")
        self.nombre = k                                   # mismo número arriba y abajo si coincide la posición

    def eje(self, d, c, piso):
        """Tramos de muro, vanos y columnas de un eje: (tramos [(a, b)], vanos [(a, b, tipo, alto, id)], cols [(s, ancho, nombre)])."""
        i, j = ("x", "y") if d == "X" else ("y", "x")
        tr = sorted((min(m[i + "0"], m[i + "1"]), max(m[i + "0"], m[i + "1"])) for m in self.p["muros"]
                    if m["piso"] == piso and abs(m[j + "0"] - c) < 1e-6 and abs(m[j + "1"] - c) < 1e-6)
        va = sorted((min(v[i + "0"], v[i + "1"]), max(v[i + "0"], v[i + "1"]), v["tipo"], v["alto"], v["id"]) for v in self.p["vanos"]
                    if v["piso"] == piso and abs(v[j + "0"] - c) < 1e-6)
        co = sorted((k[i], k["bx"] if d == "X" else k["by"], self.nombre[(k["x"], k["y"])]) for k in self.cols
                    if k["piso"] == piso and abs(k[j] - c) < 1e-6)
        return tr, va, co


# ================================================================== planta tipo CAD
MUROS_ID = [("M-1", "X", 0.0, "A"), ("M-2", "X", 4.0, "B"), ("M-3", "X", 8.0, "C"),
            ("M-4", "Y", 0.0, "1"), ("M-5", "Y", 3.0, "2"), ("M-6", "Y", 6.0, "3")]


def planta(H, casa, piso, ox, oy, s, hojas_alz):
    p, t = casa.p, casa.t
    xs, ys = [0.0, 3.0, 6.0], [0.0, 4.0, 8.0]
    X = lambda x: ox + x * s
    Y = lambda y: oy + (8.0 - y) * s
    # muros con espesor y achurado
    for m in p["muros"]:
        if m["piso"] != piso:
            continue
        x0, x1 = sorted((m["x0"], m["x1"])); y0, y1 = sorted((m["y0"], m["y1"]))
        if abs(y0 - y1) < 1e-6:
            x0e = x0 - t / 2 if any(abs(x0 - q) < 1e-6 for q in xs) else x0
            x1e = x1 + t / 2 if any(abs(x1 - q) < 1e-6 for q in xs) else x1
            H.R(X(x0e), Y(y0 + t / 2), (x1e - x0e) * s, t * s, 0.35, "white", hatch="//////", z=3)
        else:
            H.R(X(x0 - t / 2), Y(y1), t * s, (y1 - y0) * s, 0.35, "white", hatch="//////", z=3)
    # vanos: puerta con hoja y abatimiento, ventana con tres líneas
    for v in p["vanos"]:
        if v["piso"] != piso:
            continue
        hz = abs(v["y0"] - v["y1"]) < 1e-6
        a, b = sorted((v["x0"], v["x1"]) if hz else (v["y0"], v["y1"]))
        w = b - a
        if hz:
            yy = v["y0"]
            H.R(X(a), Y(yy + t / 2), w * s, t * s, 0, "white", "none", z=3.5)
            H.L(X(a), Y(yy + t / 2), X(a), Y(yy - t / 2), 0.35); H.L(X(b), Y(yy + t / 2), X(b), Y(yy - t / 2), 0.35)
            if v["tipo"] == "ventana":
                for d in (-t / 2, 0, t / 2):
                    H.L(X(a), Y(yy + d), X(b), Y(yy + d), 0.18)
            else:
                lado = 1 if yy < 7.9 else -1          # abre hacia dentro de la casa
                y_hoja = yy + lado * t / 2
                H.L(X(a), Y(y_hoja), X(a), Y(y_hoja + lado * w), 0.3)
                ang = (0, 90) if lado > 0 else (270, 360)
                H.ax.add_patch(Arc((X(a), Y(y_hoja)), 2 * w * s, 2 * w * s, theta1=-ang[1], theta2=-ang[0],
                                   lw=0.13 * PT, color="k", zorder=4))
        else:
            xx = v["x0"]
            H.R(X(xx - t / 2), Y(b), t * s, w * s, 0, "white", "none", z=3.5)
            for d in (-t / 2, 0, t / 2):
                H.L(X(xx + d), Y(a), X(xx + d), Y(b), 0.18)
    # columnas numeradas
    for c in casa.cols:
        if c["piso"] != piso:
            continue
        H.R(X(c["x"] - c["bx"] / 2), Y(c["y"] + c["by"] / 2), c["bx"] * s, c["by"] * s, 0.3, "#222", z=5)
        dx = 1.6 if c["x"] < 5.9 else -1.6
        dy = -1.4 if c["y"] < 7.9 else 3.6
        vecino = any(k["piso"] == piso and k is not c and ((abs(k["y"] - c["y"]) < 1e-6 and 0 < c["x"] - k["x"] < 0.8)
                     or (abs(k["x"] - c["x"]) < 1e-6 and 0 < c["y"] - k["y"] < 0.8)) for k in casa.cols)
        if vecino:                                    # columna muy cerca de otra: el rótulo baja un renglón
            dy = dy - 2.7 if dy < 0 else dy + 2.7
        H.T(X(c["x"]) + dx, Y(c["y"]) + dy, casa.nombre[(c["x"], c["y"])], 2.0, "left" if dx > 0 else "right", c="#333")
    # ejes, burbujas y marcas de alzado
    x_izq, y_sup = X(0) - 14, Y(8) - 15
    x_der, y_inf = X(6) + 30, Y(0) + 24
    for k, x in enumerate(xs):
        H.L(X(x), y_sup + 3, X(x), y_inf - 4, 0.13, EJE, "#666", z=1)
        H.burbuja(X(x), y_sup, str(k + 1))
    for k, y in enumerate(ys):
        H.L(x_izq + 3, Y(y), x_der - 4, Y(y), 0.13, EJE, "#666", z=1)
        H.burbuja(x_izq, Y(y), "ABC"[k])
    for mid, d, c, _ in MUROS_ID:                    # marca de alzado: círculo partido, triángulo hacia la cara vista
        cx, cy = (x_der, Y(c)) if d == "X" else (X(c), y_inf)
        vista = {"M-1": (0, -1), "M-2": (0, -1), "M-3": (0, 1), "M-4": (1, 0), "M-5": (1, 0), "M-6": (-1, 0)}[mid]
        if d == "X":
            tri = [(cx - 3.6, cy), (cx + 3.6, cy), (cx, cy + vista[1] * 5.6)]
        else:
            tri = [(cx, cy - 3.6), (cx, cy + 3.6), (cx + vista[0] * 5.6, cy)]
        H.POL(tri, 0.2, "k", z=5)
        H.ax.add_patch(Circle((cx, cy), 3.6, fc="white", ec="k", lw=0.3 * PT, zorder=6))
        H.T(cx, cy + 0.7, mid, 2.0, "center", b=True, z=8)
        izq = d == "Y" and vista[0] > 0                  # el triángulo ocupa la derecha: la hoja va a la izquierda
        H.T(cx - 4.6 if izq else cx + 4.6, cy + 3.4 if d == "X" else cy + 0.7, hojas_alz.get(mid, "NO DIBUJADO"), 2.0,
            "right" if izq else "left", c="#333")
    # cotas: abajo vanos del eje A, ejes y total; derecha ejes y total; arriba vanos del eje C
    def cadena_vanos(c, y_papel, arriba):
        _, va, _ = casa.eje("X", c, piso)
        pts = sorted({0.0, 6.0} | {q for a, b, *_ in va for q in (a, b)})
        for a, b in zip(pts, pts[1:]):
            H.cota_h(X(a), X(b), y_papel, fm(b - a), arriba=arriba)
    cadena_vanos(0.0, Y(0) + 6, True)
    for a, b in zip(xs, xs[1:]):
        H.cota_h(X(a), X(b), Y(0) + 11.5, fm(b - a))
    H.cota_h(X(0) - t / 2 * s, X(6) + t / 2 * s, Y(0) + 17, fm(6 + t) + " EXTERIOR")
    cadena_vanos(8.0, Y(8) - 6.5, True)
    for a, b in zip(ys, ys[1:]):
        H.cota_v(X(6) + 8, Y(a), Y(b), fm(b - a), lado_corto=1)
    H.cota_v(X(6) + 14, Y(0) + t / 2 * s, Y(8) - t / 2 * s, fm(8 + t) + " EXTERIOR")
    # cotas interiores de los vanos del eje B (no caben afuera)
    _, vb, _ = casa.eje("X", 4.0, piso)
    for a, b, *_ in vb:
        H.cota_h(X(a), X(b), Y(4) + 5, fm(b - a), arriba=False)


def hoja_plantas(casa, ctx, hojas_alz, nombre="P-01_plantas.png"):
    H = Hoja("P-01", "PLANTAS ESTRUCTURALES CON MARCAS DE ALZADO", "1:50", ctx)
    s = 20.0
    for k, piso in enumerate((1, 2)):
        ox, oy = 37 + k * 195, 47
        planta(H, casa, piso, ox, oy, s, hojas_alz)
        H.titulo_dibujo(ox - 20, 20, str(piso), f"PLANTA ESTRUCTURAL {'PRIMER' if piso == 1 else 'SEGUNDO'} PISO", "ESCALA 1:50")
    banda = ["NOTAS DE LA PLANTA",
             "MUROS ACHURADOS: MAMPOSTERÍA ESTRUCTURAL (t = 0,12 m). EN NEGRO: COLUMNAS DE AMARRE PROPUESTAS POR EL MOTOR (C1…; MISMO NÚMERO EN AMBOS PISOS).",
             "COTAS EN METROS ENTRE EJES DE MURO; «EXTERIOR» = A CARAS EXTERIORES. VANOS: DATO DEL PROYECTO.",
             "MARCA DE ALZADO: EN EL CÍRCULO EL MURO (M-1…M-6); AL LADO LA HOJA DONDE SE DIBUJA (VARIANTE A / VARIANTE B).",
             "EL TRIÁNGULO SEÑALA DESDE DÓNDE SE MIRA EL MURO. LA ORIENTACIÓN DEL NORTE NO ESTÁ EN LOS DATOS.",
             "2.º PISO: ABERTURAS ALINEADAS SOBRE LAS DEL 1.º (EJEMPLO DEL FRONT AJUSTADO COMO PROPONE LA APP)."]
    H.cerrar(banda)
    return H.guardar(nombre)


# ================================================================== alzado de un muro
ALZ = {"M-1": dict(d="X", c=0.0, eje="A", espejo=False, hastial=True, de="SUR (EXTERIOR)"),
       "M-3": dict(d="X", c=8.0, eje="C", espejo=True, hastial=True, de="NORTE (EXTERIOR)"),
       "M-6": dict(d="Y", c=6.0, eje="3", espejo=False, hastial=False, de="ORIENTE (EXTERIOR)")}


def _clip_h(poly, z):
    xs = []
    for (u0, z0), (u1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 - z) * (z1 - z) < 0 or (z0 == z != z1) or (z1 == z != z0):
            xs.append(u0 + (u1 - u0) * (z - z0) / (z1 - z0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def _clip_v(poly, u):
    zs = []
    for (u0, z0), (u1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (u0 - u) * (u1 - u) < 0 or (u0 == u != u1) or (u1 == u != u0):
            zs.append(z0 + (z1 - z0) * (u - u0) / (u1 - u0))
    return (min(zs), max(zs)) if len(zs) >= 2 else None


def alzado(H, casa, mid, ox, oy, s, cotas_izq=True, niveles="nombre"):
    """Dibuja el alzado del muro mid. (ox, oy): papel del punto u = inicio del muro, z = 0. Devuelve la caja usada."""
    A = ALZ[mid]
    d, c, z, t, S = A["d"], A["c"], casa.z, casa.t, casa.S
    lg = 6.0 if d == "X" else 8.0
    U = (lambda u: ox + (lg - u) * s) if A["espejo"] else (lambda u: ox + u * s)
    Z = lambda zz: oy - zz * s
    u0, u1 = -t / 2, lg + t / 2
    # terreno
    H.L(U(u0) - 0.4 * s * (-1 if A["espejo"] else 1), Z(TERRENO), U(u1) + 0.4 * s * (-1 if A["espejo"] else 1), Z(TERRENO), 0.5)
    xa, xb = sorted((U(u0) - 0.4 * s, U(u1) + 0.4 * s)) if not A["espejo"] else sorted((U(u1) - 0.4 * s, U(u0) + 0.4 * s))
    H.lineas([((x, Z(TERRENO)), (x - 1.6, Z(TERRENO) + 1.6)) for x in [xa + 2 + 3 * k for k in range(int((xb - xa - 2) / 3))]
              if not min(U(u0), U(u1)) - 1 < x < max(U(u0), U(u1)) + 2.6],
             0.15, "k", 4)
    # viga de cimentación (oculta bajo el terreno) y sobrecimiento
    bc = S["cim_b"]
    ua, ub = sorted((U(-bc / 2), U(lg + bc / 2)))
    H.R(ua, Z(z["cim_sup"]), ub - ua, S["cim_h"] * s, 0.35, "#eeeeee", ls=OCULTA, z=3)
    ua, ub = sorted((U(u0), U(u1)))
    H.R(ua, Z(0), ub - ua, SOBRE_H * s, 0.35, GRIS, z=3)
    # mampostería: paños por piso y culata, con hiladas ilustrativas
    panos = [[(u0, 0), (u1, 0), (u1, z["v1"]), (u0, z["v1"])], [(u0, z["npt2"]), (u1, z["npt2"]), (u1, z["v2"]), (u0, z["v2"])]]
    cumbre = z["enrase"] + PEND * (lg / 2 + t / 2)
    if A["hastial"]:
        panos.append([(u0, z["enrase"]), (u1, z["enrase"]), (lg / 2, cumbre)])
    segs = []
    for pol in panos:
        zmin, zmax = min(q[1] for q in pol), max(q[1] for q in pol)
        k = 0
        zz = zmin + HILADA
        while zz < zmax - 1e-6:
            r = _clip_h(pol, zz)
            if r:
                segs.append(((U(r[0]), Z(zz)), (U(r[1]), Z(zz))))
            k += 1
            zz += HILADA
        for fila in range(int((zmax - zmin) / HILADA) + 1):
            zb, zt = zmin + fila * HILADA, zmin + (fila + 1) * HILADA
            uu = u0 + (LADRILLO / 2 if fila % 2 else 0) + LADRILLO
            while uu < u1:
                rv = _clip_v(pol, uu)
                if rv:
                    a, b = max(zb, rv[0]), min(zt, rv[1])
                    if b > a:
                        segs.append(((U(uu), Z(a)), (U(uu), Z(b))))
                uu += LADRILLO
        H.POL([(U(a), Z(b)) for a, b in pol], 0.5, "white", z=1.5)
    H.lineas(segs, 0.1, "#9a9a9a", 2)
    # vanos y dinteles
    for piso, zp in ((1, 0.0), (2, z["npt2"])):
        _, va, co = casa.eje(d, c, piso)
        for a, b, tipo, alto, vid in va:
            z0 = zp + (ANTEPECHO if tipo == "ventana" else 0.0)
            ua, ub = sorted((U(a), U(b)))
            H.R(ua, Z(z0 + alto), ub - ua, alto * s, 0.4, "white", z=3.2)
            if tipo == "ventana":
                H.L(ua, Z(z0), (ua + ub) / 2, Z(z0 + alto), 0.13, OCULTA, z=3.3); H.L(ub, Z(z0), (ua + ub) / 2, Z(z0 + alto), 0.13, OCULTA, z=3.3)
                txt = ["VENTANA", f"{fm(b - a)} × {fm(alto)}", f"ANT. {fm(ANTEPECHO)} (*)"]
            else:
                H.L(ua, Z(z0), ub, Z(z0 + alto), 0.13, z=3.3)
                txt = ["PUERTA", f"{fm(b - a)} × {fm(alto)}"]
            if s < 15:
                txt = txt[1:2]
            for i, q in enumerate(txt):
                H.T((ua + ub) / 2, Z(z0 + alto) + 4 + i * 2.7, q, 2.0, "center", fondo=True)
            # dintel ilustrativo: lo define el ingeniero
            dh = 0.12
            H.R(ua - 0.15 * s, Z(z0 + alto + dh), (ub - ua) + 0.3 * s, dh * s, 0.25, "#f4f4f4", ls=OCULTA, z=3.4)
        # columnas del piso
        zc0, zc1 = (0.0, z["v1"]) if piso == 1 else (z["npt2"], z["v2"])
        for sx, ancho, nom in co:
            ua, ub = sorted((U(sx - ancho / 2), U(sx + ancho / 2)))
            H.R(ua, Z(zc1), ub - ua, (zc1 - zc0) * s, 0.35, GRIS, z=3.6)
            H.T((ua + ub) / 2, Z(zc0) - 2.0, nom, 2.0, "center", rot=90, va="center", c="#333", z=8)
    # vigas de amarre y culata
    for zb in (z["v1"], z["v2"]):
        ua, ub = sorted((U(u0), U(u1)))
        H.R(ua, Z(zb + S["viga_h"]), ub - ua, S["viga_h"] * s, 0.35, GRIS, z=3.7)
    if A["hastial"]:
        n = math.sqrt(1 + PEND ** 2)
        e = S["viga_h"] * n                               # alto vertical de la viga inclinada
        izq = [(U(u0), Z(z["enrase"])), (U(lg / 2), Z(cumbre)), (U(lg / 2), Z(cumbre + e)), (U(u0), Z(z["enrase"] + e))]
        der = [(U(u1), Z(z["enrase"])), (U(lg / 2), Z(cumbre)), (U(lg / 2), Z(cumbre + e)), (U(u1), Z(z["enrase"] + e))]
        H.POL(izq, 0.35, GRIS, z=3.7); H.POL(der, 0.35, GRIS, z=3.7)
        # teja (línea) y correas ILUSTRATIVAS sobre la viga de cierre
        al = 0.35
        for lado in (-1, 1):
            ue = (u0 - al) if lado < 0 else (u1 + al)
            ze = z["enrase"] + e + 0.10 - PEND * al
            H.L(U(ue), Z(ze), U(lg / 2), Z(cumbre + e + 0.10), 0.45, (0, (4 * PT, 1 * PT)))
            for k in range(4):
                uc = (u0 + 0.25 + k * (lg / 2 - 0.5) / 3) if lado < 0 else (u1 - 0.25 - k * (lg / 2 - 0.5) / 3)
                zc = z["enrase"] + e + PEND * min(abs(uc - u0), abs(u1 - uc))
                H.R(U(uc) - 1, Z(zc + 0.10), 2, 0.10 * s, 0.25, "white", z=4)
    else:
        e = 0
        ua, ub = sorted((U(u0 - 0.35), U(u1 + 0.35)))
        H.L(ua, Z(z["enrase"] + 0.12), ub, Z(z["enrase"] + 0.12), 0.45, (0, (4 * PT, 1 * PT)))
    ztop = (cumbre + e + 0.1) if A["hastial"] else z["enrase"] + 0.12
    # ejes y cotas horizontales (abajo): vanos del 1.er piso, columnas y ejes, total
    yb = Z(z["fondo"]) + 5
    tr, va, co = casa.eje(d, c, 1)
    pts = sorted({0.0, lg} | {q for a, b, *_ in va for q in (a, b)})
    for a, b in zip(pts, pts[1:]):
        H.cota_h(U(a), U(b), yb, fm(b - a))
    ejes = [0.0, 3.0, 6.0] if d == "X" else [0.0, 4.0, 8.0]
    for a, b in zip(ejes, ejes[1:]):
        H.cota_h(U(a), U(b), yb + 5.5, fm(b - a))
    H.cota_h(U(u0), U(u1), yb + 11, fm(lg + t) + " EXTERIOR")
    nom = "123" if d == "X" else "ABC"
    for k, q in enumerate(ejes):
        H.L(U(q), Z(ztop) - 2, U(q), yb + 14, 0.13, EJE, "#666", z=1)
        H.burbuja(U(q), yb + 17.5, nom[k])
    # cotas de piso 2 (arriba de la cumbrera)
    _, va2, _ = casa.eje(d, c, 2)
    if va2:
        pts = sorted({0.0, lg} | {q for a, b, *_ in va2 for q in (a, b)})
        for a, b in zip(pts, pts[1:]):
            H.cota_h(U(a), U(b), Z(ztop) - 4, fm(b - a))
    # cotas verticales (izquierda) y niveles (derecha)
    xl = min(U(u0), U(u1)) - 0.4 * s - 6
    zs = [z["fondo"], z["cim_sup"], 0.0, z["v1"], z["npt2"], z["v2"], z["enrase"]] + ([cumbre] if A["hastial"] else [])
    if cotas_izq:
        for a, b in zip(zs, zs[1:]):
            H.cota_v(xl, Z(a), Z(b), fm(b - a, 2))
        H.cota_v(xl - 9, Z(zs[0]), Z(zs[-1]), fm(zs[-1] - zs[0]) + " TOTAL")
    xr = max(U(u0), U(u1)) + 0.4 * s - 4
    rot = [(z["fondo"], "FONDO CIMENTACIÓN"), (TERRENO, "TERRENO (SUPUESTO)"), (0.0, "NPT 1.er PISO"),
           (z["v1"], "BAJO VIGA ENTREPISO"), (z["npt2"], "NPT 2.º PISO"), (z["v2"], "BAJO VIGA CUBIERTA"),
           (z["enrase"], "ENRASE")] + ([(cumbre, "CUMBRERA")] if A["hastial"] else [])
    ys, ult = [], 1e9                                 # niveles sin solaparse: se empujan hacia arriba con guía
    for zz, txt in rot:
        yp = min(Z(zz), ult - 3.2)
        ys.append((zz, yp, txt)); ult = yp
    for zz, yp, txt in (ys if niveles != "no" else []):
        H.L(xr - 4, Z(zz), xr, Z(zz), 0.13)
        H.L(xr, Z(zz), xr + 2, yp, 0.13)
        H.nivel(xr + 4, yp, f"{niv(zz)}  {txt}" if niveles == "nombre" else niv(zz), 2.0)
    return xl - 12, Z(ztop) - 8, xr + 60, yb + 21


# ================================================================== despiece
def _estribos_col(L):
    """Columna: 6 primeros a 100 mm junto a cada elemento horizontal y el resto a ≤ 200 mm (E.4.3.2-E.4.3.4)."""
    a, b = EST_1 + 0.5, L - EST_1 - 0.5
    return 12 + max(0, math.ceil((b - a) / 0.2 - 1e-9) - 1) if b > a else math.floor((L - 2 * EST_1) / 0.1 + 1e-9) + 1


def _estribos_viga(L):
    """Viga de amarre: a 100 mm en los primeros 500 mm de cada extremo de la luz y a ≤ 200 mm en el resto (E.4.4)."""
    if L <= 1.0 + 1e-9:
        return math.floor((L - 2 * EST_1) / 0.1 + 1e-9) + 1
    a, b = EST_1 + 0.4, L - EST_1 - 0.4                # 5 estribos por extremo: 0,05 … 0,45
    return 10 + max(0, math.ceil((b - a) / 0.2 - 1e-9) - 1)


def _estribo(B, Hh, rec, db):
    a, b = B - 2 * rec - db, Hh - 2 * rec - db
    return a, b, 2 * (a + b) + 2 * 6 * db           # 2 ganchos de 135° + 6 db (C.7.1.3); sin descontar dobleces


def despiece(casa, mid):
    """Lista de barras del muro mid: dicts con marca, elemento, barra, forma, dims, n, L, nota."""
    A = ALZ[mid]
    d, c, z, t, S = A["d"], A["c"], casa.z, casa.t, casa.S
    lg = 6.0 if d == "X" else 8.0
    db = S["db"]
    out = []

    def add(elem, barra, forma, dims, n, L, nota=""):
        out.append(dict(elem=elem, barra=barra, forma=forma, dims=dims, n=n, L=L, nota=nota))
    # viga de cimentación
    nb, br = S["cim_long"]
    rec = S["cim_rec"]
    recto = lg + S["cim_b"] - 2 * rec
    g = 12 * db[br]
    add("VIGA DE CIMENTACIÓN", br, "G90-G90", (recto, g), nb, recto + 2 * g, "ANCLAJE 90°+12db: SUPUESTO (E.2.2.1 NO LO FIJA)")
    ea, eb, el = _estribo(S["cim_b"], S["cim_h"], rec, db["No. 2"])
    add("VIGA DE CIMENTACIÓN", "No. 2", "E135", (ea, eb, 6 * db["No. 2"]), math.floor((lg + S["cim_b"] - 2 * EST_1) / 0.2 + 1e-9) + 1, el,
        "No. 2 @ 200 EN TODA LA LONGITUD")
    # columnas: barras continuas desde la cimentación hasta la viga del último piso que alcanzan
    nb, br = S["col_long"]
    g = 12 * db[br]
    _, _, c1 = casa.eje(d, c, 1)
    _, _, c2 = casa.eje(d, c, 2)
    arriba = {q[0] for q in c2}
    z_inf = z["fondo"] + S["cim_rec"]
    tipos = {}
    for sx, ancho, nom in c1:
        dos = sx in arriba
        z_sup = (z["enrase"] if dos else z["npt2"]) - 0.05     # remate a ≤ 50 mm de la cara superior de la viga (E.6.3)
        tipos.setdefault(dos, []).append(nom)
    for dos, noms in sorted(tipos.items(), reverse=True):
        z_sup = (z["enrase"] if dos else z["npt2"]) - 0.05
        recto = z_sup - z_inf
        add(f"COLUMNAS {', '.join(noms)} ({'1.º Y 2.º PISO' if dos else '1.er PISO'})", br, "G90-G90", (recto, g), nb * len(noms),
            recto + 2 * g, "SIN TRASLAPO (SUPUESTO); ANCLAJE INFERIOR 90°+12db: SUPUESTO")
    col = next(k for k in casa.cols)
    B, Hh = max(col["bx"], col["by"]), min(col["bx"], col["by"])
    ea, eb, el = _estribo(B, Hh, S["col_rec"], db["No. 2"])
    n1 = _estribos_col(z["v1"] - z["cim_sup"]) * len(c1)
    n2 = _estribos_col(z["v2"] - z["npt2"]) * len(c2)
    add("COLUMNAS (ESTRIBOS 1.er PISO)", "No. 2", "E135", (ea, eb, 6 * db["No. 2"]), n1, el, "6 A 100 EN CADA EXTREMO, RESTO ≤ 200")
    add("COLUMNAS (ESTRIBOS 2.º PISO)", "No. 2", "E135", (ea, eb, 6 * db["No. 2"]), n2, el, "6 A 100 EN CADA EXTREMO, RESTO ≤ 200")
    # vigas de amarre (entrepiso y cubierta)
    nb, br = S["viga_long"]
    g = 12 * db[br]
    recto = lg + t - 2 * S["viga_rec"]
    ea, eb, el = _estribo(t, S["viga_h"], S["viga_rec"], db["No. 2"])
    for piso, nombre in ((1, "VIGA DE AMARRE ENTREPISO"), (2, "VIGA DE AMARRE CUBIERTA")):
        _, _, co = casa.eje(d, c, piso)
        add(nombre, br, "G90-G90", (recto, g), nb, recto + 2 * g, "ANCLAJE 90°+12db (E.4.4)")
        n = sum(_estribos_viga((b[0] - b[1] / 2) - (a[0] + a[1] / 2)) for a, b in zip(co, co[1:]))
        add(nombre + " (ESTRIBOS)", "No. 2", "E135", (ea, eb, 6 * db["No. 2"]), n, el, "100 EN 500 DE CADA EXTREMO DE LUZ, RESTO ≤ 200")
    if A["hastial"]:
        n = math.sqrt(1 + PEND ** 2)
        recto = (lg / 2 + t / 2) * n - S["viga_rec"]
        add("VIGA DE CIERRE INCLINADA (POR AGUA)", br, "G90", (recto, g), 2 * nb, recto + g,
            "E.4.4.3 c; EMPALME EN CUMBRERA: LO DEFINE EL INGENIERO")
        add("VIGA DE CIERRE (ESTRIBOS)", "No. 2", "E135", (ea, eb, 6 * db["No. 2"]), _estribos_viga((lg + t) * n), el,
            "LUZ = TODA LA CULATA (SIN COLUMNA EN CUMBRERA)")
    unidas = {}                                        # misma barra, forma y medidas = una sola marca
    for r in out:
        k = (r["barra"], r["forma"], tuple(round(v, 4) for v in r["dims"]))
        if k in unidas:
            u = unidas[k]
            u["n"] += r["n"]
            u["elem"] = _une(u["elem"], r["elem"])
            if r["nota"] not in u["nota"]:
                u["nota"] += "; " + r["nota"]
        else:
            unidas[k] = dict(r)
    out = list(unidas.values())
    for k, r in enumerate(out):
        r["marca"] = str(k + 1)
        r["Lt"] = r["n"] * r["L"]
        r["kg"] = r["Lt"] * kg_m(r["barra"], S)
    return out


def _une(a, b):
    """Nombre de una marca que sirve a dos elementos: 'VIGA DE AMARRE ENTREPISO' + 'VIGA DE AMARRE CUBIERTA' → 'VIGAS…'."""
    a0, b0 = a.split(" (")[0], b.split(" (")[0]
    estribos = "ESTRIBOS" in a or "ESTRIBOS" in b
    base = {frozenset({"VIGA DE AMARRE ENTREPISO", "VIGA DE AMARRE CUBIERTA"}): "VIGAS DE AMARRE"}.get(frozenset({a0, b0}))
    if base is None:
        base = a0 if a0 == b0 else (a0 + " + " + b0.replace("VIGA DE ", ""))
    return base + (" (ESTRIBOS)" if estribos else "")


def concreto(casa, mid):
    A = ALZ[mid]
    d, c, z, t, S = A["d"], A["c"], casa.z, casa.t, casa.S
    lg = 6.0 if d == "X" else 8.0
    _, _, c1 = casa.eje(d, c, 1)
    _, _, c2 = casa.eje(d, c, 2)
    col = next(k for k in casa.cols)
    ac = col["bx"] * col["by"]
    v = {"VIGA DE CIMENTACIÓN": S["cim_b"] * S["cim_h"] * (lg + S["cim_b"]),
         "SOBRECIMIENTO (ALTO SUPUESTO)": t * SOBRE_H * (lg + t),
         "COLUMNAS": ac * ((z["v1"] - z["cim_sup"]) * len(c1) + (z["v2"] - z["npt2"]) * len(c2)),
         "VIGAS DE AMARRE": 2 * t * S["viga_h"] * (lg + t)}
    if A["hastial"]:
        v["VIGA DE CIERRE"] = t * S["viga_h"] * (lg + t) * math.sqrt(1 + PEND ** 2)
    bruta = 2 * lg * casa.p["niveles"]["1"]["altura_libre"] + (lg * lg / 4 * PEND if A["hastial"] else 0)
    vanos = sum((b - a) * al for piso in (1, 2) for a, b, _, al, _ in casa.eje(d, c, piso)[1])
    cols = sum(w for _, w, _ in c1) * casa.p["niveles"]["1"]["altura_libre"] + sum(w for _, w, _ in c2) * casa.p["niveles"]["2"]["altura_libre"]
    return v, bruta - vanos - cols


def dibuja_forma(H, r, x, y, w, h):
    """Figura de la barra (sin escala) con sus medidas en m. (x, y): esquina superior izquierda de la celda."""
    H.R(x, y, w, h, 0.2, z=2)
    H.ax.add_patch(Circle((x + 4, y + 4), 2.8, fc="white", ec="k", lw=0.3 * PT, zorder=6))
    H.T(x + 4, y + 4, r["marca"], 2.2, "center", "center_baseline", b=True)
    H.T(x + 8, y + 4.8, f"{r['n']} {r['barra']}  L = {fm(r['L'])} m", 2.2, b=True)
    cx, cy = x + w / 2, y + h / 2 + 3
    if r["forma"].startswith("G90"):
        recto, g = r["dims"]
        a, b = x + 8, x + w - 8
        H.L(a, cy, b, cy, 0.6, c="#1f4e9a")
        H.L(a, cy, a, cy - 6, 0.6, c="#1f4e9a")
        H.T((a + b) / 2, cy + 3.4, fm(recto), 2.2, "center")
        H.T(a - 1, cy - 3, fm(g), 2.0, "right")
        if r["forma"] == "G90-G90":
            H.L(b, cy, b, cy - 6, 0.6, c="#1f4e9a")
            H.T(b + 1, cy - 3, fm(g), 2.0)
        H.T(cx, y + h - 1.5, "GANCHO 90° + 12 db", 2.0, "center", c="#444")
    else:
        ea, eb, gg = r["dims"]
        k = min((w - 24) / ea, (h - 13) / eb) * 0.8
        ww, hh = ea * k, eb * k
        x0, y0 = cx - ww / 2, cy - hh / 2
        H.R(x0, y0, ww, hh, 0.6, ec="#1f4e9a", z=4)
        H.L(x0 + 1.2, y0, x0 + 4.0, y0 + 2.8, 0.6, c="#1f4e9a"); H.L(x0, y0 + 1.2, x0 + 2.8, y0 + 4.0, 0.6, c="#1f4e9a")
        H.T(cx, y0 - 0.8, fm(ea, 3), 2.0, "center")
        H.T(x0 + ww + 1.2, cy + 0.7, fm(eb, 3), 2.0)
        H.T(cx, y + h - 1.5, f"GANCHOS 135° + 6 db = {fm(gg, 3)}", 2.0, "center", c="#444")


COLS_TABLA = [("MARCA", 10), ("ELEMENTO Y NOTA", 0), ("φ", 12), ("FORMA", 15), ("CANT.", 10), ("L UNIT. m", 15), ("L TOTAL m", 16),
              ("kg/m", 11), ("PESO kg", 13)]


def tabla(H, x, y, w, filas, extra_marca=None):
    """Tabla de despiece. filas: dicts de despiece(). Devuelve la y final."""
    anchos = [a for _, a in COLS_TABLA]
    anchos[1] = w - sum(anchos)
    hf = 4.6
    H.R(x, y, w, hf, 0.35, "#e8e8e8", z=2)
    xx = x
    for (nom, _), a in zip(COLS_TABLA, anchos):
        H.T(xx + 1, y + 3.3, nom, 2.0, b=True)
        xx += a
    yy = y + hf
    for r in filas:
        lineas = _parte(r["nota"], int((anchos[1] - 2) / 1.15))
        alto = 1.6 + 2.7 * (1 + len(lineas))
        vals = [r["marca"], r["elem"], r["barra"], r["forma"], str(r["n"]), fm(r["L"]), fm(r["Lt"]), fm(kg_m(r["barra"], CASA.S), 3),
                fm(r["kg"], 1)]
        xx = x
        for v, a in zip(vals, anchos):
            H.T(xx + 1, yy + 3.3, v, 2.0)
            xx += a
        for i, q in enumerate(lineas):
            H.T(x + anchos[0] + 1, yy + 6.0 + i * 2.7, q, 2.0, c="#555")
        H.L(x, yy + alto, x + w, yy + alto, 0.13)
        yy += alto
    xx = x
    for a in anchos[:-1]:
        xx += a
        H.L(xx, y, xx, yy, 0.13)
    H.R(x, y, w, yy - y, 0.35, z=5)
    assert abs(sum(anchos) - w) < 1e-9
    return yy


def _parte(s, n):
    out, cur = [], ""
    for p in s.split(" "):
        if len(cur) + len(p) + 1 > n and cur:
            out.append(cur); cur = p
        else:
            cur = (cur + " " + p).strip()
    return out + [cur]


def resumen(H, x, y, filas, vol, mamp):
    por = {}
    for r in filas:
        por[r["barra"]] = por.get(r["barra"], 0) + r["kg"]
    H.T(x, y, "RESUMEN DEL MURO", 2.4, b=True)
    yy = y + 3.6
    for b in sorted(por):
        H.T(x, yy, f"ACERO {b}: {fm(por[b], 1)} kg", 2.0); yy += 2.8
    H.T(x, yy, f"ACERO TOTAL: {fm(sum(por.values()), 1)} kg (SIN TRASLAPOS NI DESPERDICIO)", 2.0, b=True); yy += 3.6
    for k, v in vol.items():
        H.T(x, yy, f"CONCRETO {k}: {fm(v, 3)} m³", 2.0); yy += 2.8
    H.T(x, yy, f"CONCRETO TOTAL: {fm(sum(vol.values()), 3)} m³ (DINTELES: LOS DEFINE EL INGENIERO)", 2.0, b=True); yy += 3.6
    H.T(x, yy, f"MAMPOSTERÍA NETA: {fm(mamp)} m² (SIN VANOS NI COLUMNAS)", 2.0, b=True)
    return yy


# ================================================================== hojas
def notas_alzado():
    S = CASA.S
    g = S["g"]
    return [
        f"CIFRAS DE motor/especificacion.py ({S['e']['estado']}): CIMIENTO {fm(S['cim_b'])} × {fm(S['cim_h'])} m, 4 No. 4, No. 2 @ 200 "
        f"({S['ref'](g('cimiento', 'ancho'))}); COLUMNA 0,12 × 0,17 m, 4 No. 3, No. 2 @ 200 / 6 @ 100 ({S['ref'](g('columna', 'estribos'))}); "
        f"VIGA DE AMARRE 0,12 × {fm(S['viga_h'])} m, 4 No. 3 ({S['ref'](g('viga_de_amarre', 'acero longitudinal'))}).",
        f"RECUBRIMIENTOS: CIMIENTO {fm(S['cim_rec'] * 1000, 0)} mm ({S['ref'](g('cimiento', 'recubrimiento al suelo'))}); COLUMNAS Y VIGAS "
        f"{fm(S['col_rec'] * 1000, 0)} mm ({S['ref'](g('columna', 'recubrimiento'))}, DECISIÓN DE SERGIO). GANCHOS: C.7.1 (TÍTULO C).",
        "SUPUESTOS DE DIBUJO: TERRENO −0,10; SOBRECIMIENTO 0,20 m; ENTREPISO DEL ALTO DE LA VIGA; PENDIENTE 30 %; (*) ANTEPECHO 0,90 DEL EJEMPLO.",
        "ILUSTRATIVO: HILADAS, DINTELES (LOS DEFINE EL INGENIERO, E.4.4.4.1), TEJA Y CORREAS METALTUB (VER MEMORIA DE CUBIERTA). TRASLAPOS: INGENIERO.",
    ]


def hoja_muro(mid, codigo, nombre):
    A = ALZ[mid]
    H = Hoja(codigo, f"ALZADO Y DESPIECE {mid} · EJE {A['eje']}", "ALZADO 1:50 · FIGURAS SIN ESCALA", CTX)
    s = 20.0
    lg = 6.0 if A["d"] == "X" else 8.0
    x_ini = 38 if lg > 7 else 52
    oy = 26 + (CASA.z["enrase"] + PEND * 3.06 + 0.4) * s + 8
    H.titulo_dibujo(15, 18, mid, f"ALZADO {mid} · EJE {A['eje']} · VISTO DESDE EL {A['de']}", "ESCALA 1:50")
    alzado(H, CASA, mid, x_ini, oy, s)
    filas = despiece(CASA, mid)
    # figuras del despiece
    x0, y0, w, h = 243, 18, 38.9, 21
    H.T(x0, y0 - 1.5, "DESPIECE (FIGURAS SIN ESCALA, MEDIDAS EN m)", 2.4, b=True)
    for k, r in enumerate(filas):
        dibuja_forma(H, r, x0 + (k % 4) * (w + 2.1), y0 + 1 + (k // 4) * (h + 2), w, h)
    yt = y0 + 1 + math.ceil(len(filas) / 4) * (h + 2) + 2
    H.T(243, yt + 2.5, f"TABLA DE DESPIECE {mid}", 2.4, b=True)
    yf = tabla(H, 243, yt + 4, 162.4, filas)
    vol, mamp = concreto(CASA, mid)
    if yf > 232: print(f"AVISO {mid}: la tabla no cabe ({yf:.1f} mm)")
    yr = resumen(H, 243, yf + 5, filas, vol, mamp)
    if yr > 233: print(f"AVISO {mid}: el resumen no cabe ({yr:.1f} mm)")
    H.cerrar([f"NOTAS DEL MURO {mid}"] + notas_alzado())
    return H.guardar(nombre)


def hoja_alzados(nombre):
    H = Hoja("B-01", "ALZADOS M-1, M-3 Y M-6 CON RESUMEN", "1:75", CTX)
    s = 1000 / 75
    oy = 30 + (CASA.z["enrase"] + PEND * 3.06 + 0.4) * s + 8
    xs = {"M-1": 42, "M-3": 152, "M-6": 247}
    for mid, x in xs.items():
        A = ALZ[mid]
        H.titulo_dibujo(x - 20 if mid == "M-1" else x - 8, 18, mid, f"ALZADO {mid} · EJE {A['eje']}", f"1:75 · DESDE EL {A['de']}")
        alzado(H, CASA, mid, x, oy, s, cotas_izq=mid == "M-1", niveles={"M-1": "valor", "M-3": "no", "M-6": "nombre"}[mid])
    # cuadro resumen por muro
    y = 178
    H.T(15, y - 2, "RESUMEN POR MURO (DESPIECE COMPLETO EN B-02)", 2.4, b=True)
    cab = ["MURO", "ACERO No. 2 kg", "ACERO No. 3 kg", "ACERO No. 4 kg", "ACERO TOTAL kg", "CONCRETO m³", "MAMPOSTERÍA m²", "COLUMNAS"]
    an = [22, 30, 30, 30, 30, 26, 30, 192]
    H.R(15, y, sum(an), 4.6, 0.35, "#e8e8e8", z=2)
    xx = 15
    for c, a in zip(cab, an):
        H.T(xx + 1, y + 3.3, c, 2.0, b=True); xx += a
    yy = y + 4.6
    for mid in xs:
        f = despiece(CASA, mid)
        vol, mamp = concreto(CASA, mid)
        kg = {b: sum(r["kg"] for r in f if r["barra"] == b) for b in ("No. 2", "No. 3", "No. 4")}
        cols = sorted({n for piso in (1, 2) for *_, n in CASA.eje(ALZ[mid]["d"], ALZ[mid]["c"], piso)[2]}, key=lambda q: int(q[1:]))
        vals = [mid, fm(kg["No. 2"], 1), fm(kg["No. 3"], 1), fm(kg["No. 4"], 1), fm(sum(kg.values()), 1), fm(sum(vol.values()), 3),
                fm(mamp), ", ".join(cols)]
        xx = 15
        for v, a in zip(vals, an):
            H.T(xx + 1, yy + 3.3, v, 2.0); xx += a
        yy += 4.6
        H.L(15, yy, 15 + sum(an), yy, 0.13)
    xx = 15
    for a in an[:-1]:
        xx += a; H.L(xx, y, xx, yy, 0.13)
    H.R(15, y, sum(an), yy - y, 0.35, z=5)
    H.T(15, yy + 4, "LAS COLUMNAS DE ESQUINA Y LAS VIGAS EN LOS CRUCES APARECEN EN LOS DOS MUROS QUE LAS COMPARTEN: EL TOTAL DE LA CASA NO ES LA SUMA DE ESTAS FILAS.", 2.0)
    H.cerrar(["NOTAS DE LOS ALZADOS"] + notas_alzado())
    return H.guardar(nombre)


def hoja_despiece_agrupado(nombre):
    H = Hoja("B-02", "DESPIECE AGRUPADO DE M-1, M-3 Y M-6", "FIGURAS SIN ESCALA", CTX)
    grupos = {}
    for mid in ALZ:
        for r in despiece(CASA, mid):
            k = (r["barra"], r["forma"], tuple(round(v, 3) for v in r["dims"]))
            g = grupos.setdefault(k, dict(r, n=0, muros=[], elems=set()))
            g["n"] += r["n"]; g["muros"].append(mid); g["elems"].add(re.sub(r" C\d+(, C\d+)*", "", r["elem"]).split(" (")[0])
    filas = []
    for k, g in enumerate(sorted(grupos.values(), key=lambda g: (g["forma"] != "G90-G90", g["barra"], -g["L"]))):
        g["marca"] = f"{k + 1:02d}"
        g["Lt"] = g["n"] * g["L"]; g["kg"] = g["Lt"] * kg_m(g["barra"], CASA.S)
        g["elem"] = " / ".join(sorted(g["elems"]))
        g["nota"] = "MUROS " + ", ".join(sorted(set(g["muros"])))
        filas.append(g)
    x0, y0, w, h = 15, 18, 63, 26
    H.T(x0, y0 - 2, "FIGURAS DE DOBLADO (UNA POR MARCA)", 2.4, b=True)
    por_fila = 6
    for k, r in enumerate(filas):
        dibuja_forma(H, r, x0 + (k % por_fila) * (w + 2.4), y0 + (k // por_fila) * (h + 2), w, h)
    yt = y0 + math.ceil(len(filas) / por_fila) * (h + 2) + 4
    H.T(15, yt, "CARTILLA DE DESPIECE (SUMA DE LOS TRES MUROS)", 2.4, b=True)
    yf = tabla(H, 15, yt + 2, 390, filas)
    tot = sum(r["kg"] for r in filas)
    yy = yf + 10
    for b in ("No. 2", "No. 3", "No. 4"):
        H.T(15, yy, f"ACERO {b}: {fm(sum(r['kg'] for r in filas if r['barra'] == b), 1)} kg · "
                    f"{fm(sum(r['Lt'] for r in filas if r['barra'] == b), 1)} m", 2.2); yy += 3
    H.T(15, yf + 4.5, f"ACERO TOTAL DE LOS TRES MUROS: {fm(tot, 1)} kg (SIN TRASLAPOS NI DESPERDICIO; ELEMENTOS COMPARTIDOS CONTADOS EN CADA MURO)", 2.2, b=True)
    if yf + 6 > 233: print(f"AVISO B-02: la tabla no cabe ({yf:.1f} mm)")
    H.cerrar(["NOTAS DEL DESPIECE"] + notas_alzado())
    return H.guardar(nombre)


# ================================================================== autoprueba y salida
def _autoprueba():
    assert _estribos_col(2.60) == 19 and _estribos_col(2.40) == 18           # 6 + 6 + 7 y 6 + 6 + 6
    assert _estribos_viga(0.5) == 5 and _estribos_viga(2.0) == 10 + 5         # 0,05…0,45; centro 0,45→1,55: 5 a ≤ 0,20
    a, b, L = _estribo(0.17, 0.12, 0.02, 0.00635)
    assert abs(a - 0.12365) < 1e-9 and abs(b - 0.07365) < 1e-9 and abs(L - (2 * (a + b) + 0.0762)) < 1e-9
    assert abs(kg_m("No. 3", CASA.S) - 0.5594) < 1e-3 and abs(kg_m("No. 4", CASA.S) - 0.9944) < 1e-3
    f = despiece(CASA, "M-1")
    col2 = next(r for r in f if r["elem"].startswith("COLUMNAS") and "2.º PISO)" in r["elem"] and r["forma"] == "G90-G90")
    assert abs(col2["dims"][0] - (CASA.z["enrase"] - 0.05 - (CASA.z["fondo"] + 0.05))) < 1e-9
    assert CASA.z["enrase"] == 2 * 2.4 + 2 * 0.17
    print("autoprueba de la propuesta de planos: OK")


P_ = proyecto()
CASA = Casa(P_, especificacion(P_))
CTX = {"ubic": "META / VILLAVICENCIO", "huella": P.huella(P_)}

if __name__ == "__main__":
    _autoprueba()
    hojas_a = {"M-1": "A-01", "M-3": "A-02", "M-6": "A-03"}
    marcas = {k: f"{v} / B-01" for k, v in hojas_a.items()}
    out = [hoja_plantas(CASA, CTX, marcas)]
    for mid, cod in hojas_a.items():
        out.append(hoja_muro(mid, cod, f"{cod}_alzado_despiece_{mid}.png"))
    out.append(hoja_alzados("B-01_alzados.png"))
    out.append(hoja_despiece_agrupado("B-02_despiece_agrupado.png"))
    for o in out:
        print(o.name)
