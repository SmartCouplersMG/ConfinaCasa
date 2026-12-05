"""Dibuja el plano de prueba (2 plantas acotadas) desde muros.csv y aberturas.csv.
Uso: python -I dibujar_plano.py   (desde esta carpeta o con la ruta)  →  plano_prueba.png / .pdf
"""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc
import yaml

AQUI = Path(__file__).parent
MUROS = list(csv.DictReader(open(AQUI / "muros.csv", encoding="utf-8")))
ABERT = list(csv.DictReader(open(AQUI / "aberturas.csv", encoding="utf-8")))
ESC = yaml.safe_load(open(AQUI / "datos_generales.yaml", encoding="utf-8"))["escalera"]
B, H = 6.0, 10.0
COL = 0.25                     # lado de columna de confinamiento dibujada (m)


def f(r, k):
    return float(r[k])


def muro(ax, m):
    x0, y0, x1, y1, t = f(m, "x0"), f(m, "y0"), f(m, "x1"), f(m, "y1"), f(m, "t")
    portante = m["portante"] == "true"
    if x0 == x1:   # vertical
        r = Rectangle((x0 - t / 2, y0), t, y1 - y0)
    else:
        r = Rectangle((x0, y0 - t / 2), x1 - x0, t)
    r.set(facecolor="#555" if portante else "none", edgecolor="black", lw=0.6,
          hatch=None if portante else "////", linestyle="-" if portante else "--")
    ax.add_patch(r)


def columnas(ax, piso):
    pts = set()
    for m in MUROS:
        if m["piso"] != piso or m["confinado"] != "true":
            continue
        x0, y0, x1, y1 = f(m, "x0"), f(m, "y0"), f(m, "x1"), f(m, "y1")
        pts |= {(x0, y0), (x1, y1)}
        if x0 == x1:   # columnas intermedias en medianeras (separación ≤ 3,40 m)
            pts |= {(x0, 3.4), (x0, 6.8)}
    for x, y in pts:
        ax.add_patch(Rectangle((x - COL / 2, y - COL / 2), COL, COL, facecolor="black"))


def aberturas(ax, piso):
    for a in ABERT:
        if a["piso"] != piso:
            continue
        x0, x1, y = f(a, "x0"), f(a, "x1"), f(a, "y0")
        if x0 == x1:   # puerta en tabique vertical: abre hacia +X (el estar)
            y1 = f(a, "y1"); w = y1 - y0 if (y0 := f(a, "y0")) else 0
            ax.add_patch(Arc((x0, y0), 2 * w, 2 * w, theta1=0, theta2=90, lw=0.7))
            ax.plot([x0, x0 + w], [y0, y0], color="black", lw=0.7)
            continue
        if a["tipo"] == "ventana":
            for d in (-0.05, 0.05):
                ax.plot([x0, x1], [y + d, y + d], color="black", lw=0.8)
        elif a["tipo"] == "puerta":
            w = x1 - x0
            sentido = 1 if y < H / 2 + 0.1 and y > 0.1 else (1 if y == 0 else -1)
            ax.add_patch(Arc((x0, y), 2 * w, 2 * w, theta1=0 if sentido > 0 else 270, theta2=90 if sentido > 0 else 360, lw=0.7))
            ax.plot([x0, x0], [y, y + sentido * w], color="black", lw=0.7)
        else:   # portón / vano
            ax.plot([x0, x1], [y, y], color="black", lw=0.6, linestyle=(0, (4, 3)))
        nombre = {"porton": "portón", "vano_patio": "vano al patio"}.get(a["tipo"], a["tipo"])
        ax.text((x0 + x1) / 2, y + (0.35 if y == 0 else -0.45), f"{nombre} {float(a['ancho']):.2f}".replace(".", ","),
                ha="center", fontsize=6.5, style="italic")


def escalera(ax, piso):
    x0, x1, ya, yl = ESC["x0"], ESC["x1"], ESC["y_arranque"], ESC["y_llegada"]
    paso = (yl - ya) / ESC["pasos"]
    ax.add_patch(Rectangle((x0, ya), x1 - x0, yl - ya, facecolor="none", edgecolor="black", lw=0.8))
    for i in range(1, ESC["pasos"]):
        ax.plot([x0, x1], [ya + i * paso] * 2, color="black", lw=0.4)
    xm = (x0 + x1) / 2
    if piso == "1":
        ax.annotate("", (xm, yl - 0.1), (xm, ya + 0.1), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(xm - 0.12, ya - 0.3, "SUBE", fontsize=6.5, ha="center")
        ax.text(x0 - 0.1, (ya + yl) / 2, f"ESCALERA\n{ESC['contrapasos']} cp × 0,173\n{ESC['pasos']} p × 0,25",
                fontsize=6, ha="right", va="center")
    else:   # 2.º piso: hueco con baranda y llegada
        ax.plot([x0 - 0.04] * 2, [ya, yl], color="black", lw=1.6)          # baranda
        ax.plot([x0, x1], [ya, yl], color="gray", lw=0.5, linestyle=":")   # vacío
        ax.annotate("", (xm, yl + 0.35), (xm, ya + 0.1), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(x0 - 0.1, (ya + yl) / 2, "HUECO DE\nESCALERA\n(baranda)", fontsize=6, ha="right", va="center")
        ax.text(xm, yl + 0.45, "LLEGA", fontsize=6.5, ha="center")


def cota(ax, p0, p1, off, texto=None):
    (x0, y0), (x1, y1) = p0, p1
    if y0 == y1:
        yy = y0 + off
        ax.annotate("", (x0, yy), (x1, yy), arrowprops=dict(arrowstyle="<->", lw=0.6))
        for x in (x0, x1):
            ax.plot([x, x], [y0, yy + (0.1 if off > 0 else -0.1)], color="gray", lw=0.4)
        ax.text((x0 + x1) / 2, yy + (0.08 if off > 0 else -0.28), texto or f"{abs(x1 - x0):.2f}".replace(".", ","), ha="center", fontsize=6.5)
    else:
        xx = x0 + off
        ax.annotate("", (xx, y0), (xx, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
        for y in (y0, y1):
            ax.plot([x0, xx + (0.1 if off > 0 else -0.1)], [y, y], color="gray", lw=0.4)
        ax.text(xx + (0.1 if off > 0 else -0.12), (y0 + y1) / 2, texto or f"{abs(y1 - y0):.2f}".replace(".", ","),
                va="center", ha="left" if off > 0 else "right", rotation=90, fontsize=6.5)


def cadena(ax, xs, y, off):
    for a, b in zip(xs, xs[1:]):
        cota(ax, (a, y), (b, y), off)


def planta(ax, piso, titulo, ambientes):
    for m in MUROS:
        if m["piso"] == piso:
            muro(ax, m)
    columnas(ax, piso)
    aberturas(ax, piso)
    escalera(ax, piso)
    for txt, x, y in ambientes:
        ax.text(x, y, txt, ha="center", va="center", fontsize=8)
    # cotas: totales y cadenas de fachada y fondo
    cota(ax, (0, -0.0), (B, 0), -1.35, "6,00")
    cota(ax, (B, 0), (B, H), 1.1, "10,00")
    xs_f = sorted({0.0, B} | {f(a, k) for a in ABERT if a["piso"] == piso and f(a, "y0") == 0 for k in ("x0", "x1")})
    xs_b = sorted({0.0, B} | {f(a, k) for a in ABERT if a["piso"] == piso and f(a, "y0") == H for k in ("x0", "x1")})
    cadena(ax, xs_f, 0.0, -0.8)
    cadena(ax, xs_b, H, 0.7)
    for m in MUROS:   # cota de posición de muros interiores en X
        if m["piso"] == piso and m["direccion"] == "X" and 0 < f(m, "y0") < H:
            cota(ax, (0, 0), (0, f(m, "y0")), -0.9)
            break
    ax.set_title(titulo, fontsize=10, weight="bold")
    ax.set_xlim(-1.8, B + 1.8); ax.set_ylim(-2.0, H + 1.6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.annotate("", (-1.5, H + 1.2), (-1.5, H + 0.2), arrowprops=dict(arrowstyle="->"))
    ax.text(-1.5, H + 1.3, "Y", ha="center", fontsize=7)
    ax.annotate("", (-0.5, H + 0.2), (-1.5, H + 0.2), arrowprops=dict(arrowstyle="->"))
    ax.text(-0.35, H + 0.15, "X", fontsize=7)
    ax.text(B / 2, -1.85, "CALLE (fachada)", ha="center", fontsize=7)


def main():
    fig, axs = plt.subplots(1, 2, figsize=(11.7, 8.3))
    planta(axs[0], "1", "PLANTA 1.er PISO",
           [("COCHERA", 1.9, 2.0), ("SALA-COMEDOR", 2.6, 4.6), ("COCINA", 1.2, 7.8)])
    planta(axs[1], "2", "PLANTA 2.º PISO",
           [("DORMITORIO 1", 3.0, 2.5), ("DORMITORIO 2", 1.0, 6.3), ("BAÑO", 1.0, 8.8), ("ESTAR", 3.3, 8.6)])
    fig.suptitle("VIVIENDA DE PRUEBA — 2 pisos, mampostería/albañilería confinada (datos ficticios, ConstruThon 2026)",
                 fontsize=10, weight="bold")
    fig.text(0.5, 0.035,
             "Cotas en metros, a ejes. Muros portantes de ladrillo macizo en soga, t = 0,13 m (sin tarrajeo). "
             "Columnas de confinamiento en negro. Rayado = tabique no portante.\n"
             "Entrepiso: losa aligerada. Cubierta: liviana. Altura de entrepiso 2,60 m. Lote medianero: muros laterales ciegos.",
             ha="center", fontsize=7.5)
    for ext in ("png", "pdf"):
        fig.savefig(AQUI / f"plano_prueba.{ext}", dpi=170, bbox_inches="tight")
    print("ok")


if __name__ == "__main__":
    main()
