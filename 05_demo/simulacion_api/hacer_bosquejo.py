"""Bosquejo a mano alzada (estilo xkcd) de la vivienda de prueba 6 × 10 m (05_demo/plano_prueba), como lo dibujaría un
propietario: sin columnas, sin espesores, cotas escritas a mano. Sirve de entrada a la simulación del lector."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PISO1 = {  # tramos de muro (x0, y0, x1, y1) y aberturas (x0, y0, x1, y1, texto)
    "muros": [(0, 0, 1, 0), (3.6, 0, 5.1, 0), (0, 0, 0, 10), (6, 0, 6, 10), (0, 10, 1.5, 10), (4.5, 10, 6, 10)],
    "vanos": [(1, 0, 3.6, 0, "porton 2.60"), (5.1, 0, 6, 0, "puerta 0.90"), (1.5, 10, 4.5, 10, "abierto al patio 3.00")],
    "cotas": [((0.5, -0.7), "1.00"), ((4.35, -0.7), "1.50"), ((0.75, 10.6), "1.50"), ((5.25, 10.6), "1.50")],
    "cuartos": [((1.6, 8), "cocina"), ((2.2, 4.5), "sala-comedor"), ((1.6, 1.7), "cochera"), ((5.0, 7.3), "escalera")],
}
PISO2 = {
    "muros": [(0, 0, 2.4, 0), (3.9, 0, 6, 0), (0, 0, 0, 10), (6, 0, 6, 10), (0, 10, 1.5, 10), (4.5, 10, 6, 10),
              (0, 5, 2.85, 5), (3.75, 5, 6, 5)],
    "vanos": [(2.4, 0, 3.9, 0, "ventana 1.50"), (1.5, 10, 4.5, 10, "ventana 3.00"), (2.85, 5, 3.75, 5, "puerta 0.90")],
    "cotas": [((1.2, -0.7), "2.40"), ((4.95, -0.7), "2.10"), ((0.75, 10.6), "1.50"), ((5.25, 10.6), "1.50")],
    "cuartos": [((1.1, 8.6), "bano"), ((3.6, 8.6), "estar"), ((1.0, 6.3), "dorm. 2"), ((2.2, 2.5), "dormitorio 1")],
}

plt.xkcd(scale=1.2, length=90, randomness=3)
fig, ejes = plt.subplots(1, 2, figsize=(11, 9))
for ax, piso, titulo in zip(ejes, (PISO1, PISO2), ("1er piso", "2do piso")):
    for x0, y0, x1, y1 in piso["muros"]:
        ax.plot([x0, x1], [y0, y1], color="k", lw=2.5)
    for x0, y0, x1, y1, t in piso["vanos"]:
        ax.plot([x0, x1], [y0, y1], color="k", lw=0.8, ls=":")
        ax.text((x0 + x1) / 2, y0 + (0.35 if y0 == 0 else -0.55), t, ha="center", fontsize=9)
    for (x, y), t in piso["cotas"]:
        ax.text(x, y, t, ha="center", fontsize=10, color="#1a3a8a")
    for (x, y), t in piso["cuartos"]:
        ax.text(x, y, t, ha="center", fontsize=10, color="#555")
    ax.annotate("", (6, -1.5), (0, -1.5), arrowprops=dict(arrowstyle="<->", color="#1a3a8a"))
    ax.text(3, -2.1, "6 m", ha="center", fontsize=11, color="#1a3a8a")
    ax.annotate("", (7, 10), (7, 0), arrowprops=dict(arrowstyle="<->", color="#1a3a8a"))
    ax.text(7.3, 5, "10 m", rotation=90, va="center", fontsize=11, color="#1a3a8a")
    ax.text(3, -3, "CALLE", ha="center", fontsize=11)
    ax.set_title(titulo, fontsize=14)
    ax.set_xlim(-1.5, 8); ax.set_ylim(-3.5, 11.5); ax.set_aspect("equal"); ax.axis("off")
ejes[1].text(-1.2, 5.25, "5.00", fontsize=10, color="#1a3a8a")
fig.suptitle("mi casa - 2 pisos, ladrillo, altura de piso 2.60", fontsize=13)
fig.savefig("bosquejo_mano_alzada.png", dpi=110, bbox_inches="tight")
