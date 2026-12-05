"""PROTOTIPO (4-dic-2026), sin conectar a la app ni a motor/puerta.py. Decide Sergio.

Reparto del cortante de piso entre muros por rigidez, con diafragma rígido (3 grados de libertad por piso) y torsión
accidental. Es el método que describen E.070 24.5 ("la rigidez de cada muro podrá determinarse suponiéndolo en
voladizo"; pasaje E070-2006#24.5, aprobado) y NSR-10 D.1.4.2 ("muros en voladizo empotrados en la base y arriostrados
lateralmente por los diafragmas"; Título D leído de la transcripción .md del Drive, NO está en el inventario).
Los muros inclinados entran solos: su rigidez se proyecta con la matriz de rotación (k·cos²θ en X, k·sin²θ en Y).

Supuestos de método (no los fija ninguna norma del corpus):
  S1  rigidez del voladizo k = 1 / (h³/(3·Em·I) + f·h/(Gm·A)), f = 1,2 (sección rectangular), Gm = 0,4·Em (E.070 24.7).
      Solo importa la rigidez relativa: Em se cancela y el reparto no depende de f'm.
  S2  cada tramo macizo entre aberturas es un muro de altura igual a la altura libre del piso (no se acortan los
      machones junto a ventanas; sin alas de 24.6). Cada piso se reparte por separado.
  S3  centro de masas = centro del rectángulo que envuelve la planta del piso.
  S4  excentricidad accidental ±0,05·B perpendicular (E.030 art. 37, pasaje aprobado; NSR-10 A.3.6.7.1 dice lo mismo).
Uso:  python -I -X utf8 03_diseno/diagonales_fem/reparto_rigidez.py
"""
import math
import numpy as np

F_CORTE, G_SOBRE_E = 1.2, 0.4


def rigidez(L, t, h):
    """Rigidez relativa (Em = 1) del voladizo de longitud L, espesor t y altura h (m)."""
    return 1 / (h ** 3 / (3 * t * L ** 3 / 12) + F_CORTE * h / (G_SOBRE_E * t * L))


def machones(muro, t, h):
    """Tramos macizos de un muro (x0, y0, x1, y1, [(d, w), ...]): d se mide desde (x0, y0)."""
    x0, y0, x1, y1, vanos = muro
    L = math.hypot(x1 - x0, y1 - y0)
    c, s = (x1 - x0) / L, (y1 - y0) / L
    cortes, a = [], 0.0
    for d, w in sorted(vanos):
        cortes.append((a, d)); a = d + w
    cortes.append((a, L))
    return [{"x": x0 + c * (p + q) / 2, "y": y0 + s * (p + q) / 2, "c": c, "s": s, "L": q - p,
             "k": rigidez(q - p, t, h)} for p, q in cortes if q - p > 0.05]


def repartir(ms, direccion, B, xc, yc):
    """Fracción del cortante de piso que toma cada machón (máximo de e = 0, +0,05·B y −0,05·B) y el cociente
    Δmax/Δprom de los extremos (Tabla N° 12 de la E.030). ms: lista de machones; B: lado perpendicular."""
    T = np.array([[m["c"], m["s"], m["s"] * (m["x"] - xc) - m["c"] * (m["y"] - yc)] for m in ms])
    k = np.array([m["k"] for m in ms])
    K = T.T @ (k[:, None] * T)
    fx, fy = (1.0, 0.0) if direccion == "X" else (0.0, 1.0)
    frac, ratio = np.zeros(len(ms)), 0.0
    for e in (0.0, 0.05 * B, -0.05 * B):
        u = np.linalg.solve(K, np.array([fx, fy, e]))           # momento torsor = V·e, con V = 1
        frac = np.maximum(frac, np.abs(k * (T @ u)))
        # desplazamientos de los dos bordes perpendiculares a la dirección de análisis
        d1, d2 = ((u[0] + u[2] * (B / 2), u[0] - u[2] * (B / 2)) if direccion == "X"
                  else (u[1] + u[2] * (B / 2), u[1] - u[2] * (B / 2)))
        ratio = max(ratio, max(abs(d1), abs(d2)) / ((abs(d1) + abs(d2)) / 2))
    return frac, ratio


def proyeccion(L, c, s):
    """Longitud que aporta un muro inclinado a X y a Y si se cuenta por rigidez (cos²) y por proyección (|cos|)."""
    return {"cos2": (L * c * c, L * s * s), "abs": (L * abs(c), L * abs(s))}


# Ejemplo «dos» de app/web/index.html (casa 6 × 8 m, 2 pisos), con el muro inclinado del ejemplo «diag»
# (piso 1, de (1,5; 0) a (3; 4)). Copiado a mano el 4-dic: si el ejemplo cambia, esto no se entera.
PUE, VEN = (lambda d, w=0.9: (d, w)), (lambda d, w: (d, w))
DOS = {1: [(0, 0, 6, 0, [PUE(2.5, 1), VEN(4.3, 1.2)]), (6, 0, 6, 4, []), (6, 4, 6, 8, []), (0, 8, 3, 8, [VEN(.9, 1.2)]),
           (3, 8, 6, 8, []), (0, 0, 0, 4, []), (0, 4, 0, 8, []), (0, 4, 3, 4, []), (3, 4, 6, 4, [PUE(.4)]), (3, 4, 3, 8, [])],
       2: [(0, 0, 6, 0, [VEN(2.4, 1.2)]), (6, 0, 6, 4, []), (6, 4, 6, 8, []), (0, 8, 6, 8, []), (0, 0, 0, 4, []),
           (0, 4, 0, 8, []), (0, 4, 6, 4, [PUE(1)])]}
DIAG = (1.5, 0, 3, 4, [])
T_M, H_M = 0.12, 2.4          # espesor y altura libre del ejemplo (datos.espesor = 12, datos.altura = 2.4)


def _autoprueba():
    # 1) Cálculo a mano: 4 muros iguales (k igual), X en y = 0 y y = 8, Y en x = 0 y x = 6; centro (3; 4).
    #    Vy = 1 con e = 0,05·6 = 0,3 → M = 0,3. Kθ = k(3² + 3² + 4² + 4²) = 50k → θ = 0,3/(50k).
    #    Muro Y en x = 6: 0,5 + 3·0,3/50 = 0,518; muro X: 4·0,3/50 = 0,024. Δmax/Δprom = 0,518/0,5 = 1,036.
    caja = [(0, 0, 4, 0, []), (0, 8, 4, 8, []), (0, 2, 0, 6, []), (6, 2, 6, 6, [])]
    ms = [m for w in caja for m in machones(w, T_M, H_M)]
    f, r = repartir(ms, "Y", 6, 3, 4)
    assert np.allclose(f, [0.024, 0.024, 0.518, 0.518]), f
    assert abs(r - 0.518 / 0.5) < 1e-9
    # 2) Rigidez a mano: L = 1, t = 0,12, h = 2,4 → h³/(3I) = 13,824/0,03 = 460,8; 1,2·2,4/(0,4·0,12) = 60 → k = 1/520,8
    assert abs(rigidez(1, 0.12, 2.4) - 1 / 520.8) < 1e-12
    # 3) Un muro a 60° aporta k·cos²θ = k/4 a la rigidez en X (matriz de rotación).
    m = machones((0, 0, 1, math.sqrt(3), []), T_M, H_M)[0]
    T = np.array([m["c"], m["s"], 0.0])
    assert abs((m["k"] * np.outer(T, T))[0, 0] - m["k"] / 4) < 1e-12
    # 4) Aberturas: el muro del frente del piso 1 (puerta 2,5–3,5 y ventana 4,3–5,5) da tramos de 2,5, 0,8 y 0,5 m.
    assert [round(m["L"], 3) for m in machones(DOS[1][0], T_M, H_M)] == [2.5, 0.8, 0.5]
    # 5) En una dirección sin torsión, las componentes de los machones suman el cortante del piso.
    ms = [m for w in DOS[2] for m in machones(w, T_M, H_M)]
    T = np.array([[m["c"], m["s"], m["s"] * (m["x"] - 3) - m["c"] * (m["y"] - 4)] for m in ms])
    k = np.array([m["k"] for m in ms])
    u = np.linalg.solve(T.T @ (k[:, None] * T), [1.0, 0, 0])
    assert abs(sum(k * (T @ u) * T[:, 0]) - 1) < 1e-9
    print("autoprueba: OK")


def informe():
    for nombre, pisos in (("«dos» sin muro inclinado", DOS), ("«diag» (con el muro inclinado en el piso 1)",
                                                                {1: DOS[1] + [DIAG], 2: DOS[2]})):
        print(f"\n== Ejemplo {nombre}")
        for p, muros in pisos.items():
            ms = [dict(m, muro=i) for i, w in enumerate(muros) for m in machones(w, T_M, H_M)]
            for d, B in (("X", 8), ("Y", 6)):
                f, r = repartir(ms, d, B, 3, 4)
                # E.030 Tabla 12 compara la parte del cortante del piso: componente del inclinado en la dirección
                incl = sum(fi * abs(m["c"] if d == "X" else m["s"]) for fi, m in zip(f, ms)
                           if abs(m["c"]) > 1e-6 and abs(m["s"]) > 1e-6)
                diez = [f"{muros[m['muro']][:4]}:{fi:.0%}" for fi, m in zip(f, ms) if fi >= 0.10]
                print(f"piso {p} {d}: Δmax/Δprom = {r:.3f}; machones con ≥ 10 %: {len(diez)} de {len(ms)}"
                      + (f"; el inclinado toma {incl:.1%}" if incl else ""))
    x0, y0, x1, y1, _ = DIAG
    L = math.hypot(x1 - x0, y1 - y0)
    p = proyeccion(L, (x1 - x0) / L, (y1 - y0) / L)
    print(f"\nmuro inclinado L = {L:.3f} m, {math.degrees(math.atan2(x1 - x0, y1 - y0)):.1f}° respecto del eje Y")
    print(f"  cuenta por cos²: X {p['cos2'][0]:.3f} m, Y {p['cos2'][1]:.3f} m (suma {sum(p['cos2']):.3f} = L)")
    print(f"  cuenta por |cos|: X {p['abs'][0]:.3f} m, Y {p['abs'][1]:.3f} m (suma {sum(p['abs']):.3f} > L)")


if __name__ == "__main__":
    _autoprueba()
    informe()
