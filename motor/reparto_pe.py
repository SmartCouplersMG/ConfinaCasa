"""Reparto del cortante de piso entre muros por rigidez (Perú, opción 1 de 03_diseno/diagonales_fem/PROPUESTA.md).
BORRADOR (4-dic-2026): la puerta no lo carga y flujo.evaluar no lo corre. Casos: 04_reglas/pruebas/TC-REPARTO-plantilla.yaml
(cálculo ciego, pendientes de Sergio).

Método de E.070 24.5 (pasaje E070-2006#24.5): rigidez de cada muro "suponiéndolo en voladizo", distribución en planta
con las torsiones existentes y reglamentarias; diafragma rígido con 3 grados de libertad por piso; excentricidad
accidental ±0,05·B (E.030 art. 37, pasaje E030-2026#37). Los muros inclinados entran con su matriz de rotación.
Supuestos S1–S4 APROBADOS por Sergio (4-dic-2026):
  S1  k = 1 / (h³/(3·Em·I) + f·h/(Gm·A)), f = 1,2, Gm = 0,4·Em (E.070 24.7); solo importa la rigidez relativa.
  S2  cada tramo macizo entre aberturas es un muro de altura igual a la altura libre del piso, sin alas (24.6); cada
      piso se reparte por separado.
  S3  centro de masas = centro del rectángulo que envuelve los muros del piso.
  S4  excentricidad accidental ±0,05·B, B = lado del rectángulo perpendicular a la dirección de análisis.
Salida por piso y dirección: fracción del cortante del piso que toma cada tramo (máximo de e = 0, +e y −e), cociente
Δmax/Δprom de los bordes (E.030 Tabla N° 12; el filtro de 50 % del desplazamiento permisible queda fuera porque pide V
y Em absolutos), tramos con ≥ 10 % (E.070 19.2 a) y la parte del cortante que toman los inclinados (Tabla N° 12,
sistemas no paralelos, umbral de 10 %).

muros = [{"id", "piso", "x0", "y0", "x1", "y1", "t", "vanos": [[desde, hasta], ...]}]   (desde y hasta medidos desde
(x0, y0) a lo largo del muro, en m); h = {piso: altura libre}.
Uso: python -I -X utf8 motor/reparto_pe.py
"""
import math
from fractions import Fraction
from pathlib import Path
import numpy as np
import yaml

F_CORTE, G_SOBRE_E = 1.2, 0.4
TOL = 0.05


def rigidez(L, t, h):
    return 1 / (h ** 3 / (3 * t * L ** 3 / 12) + F_CORTE * h / (G_SOBRE_E * t * L))


def tramos(m, h):
    x0, y0, x1, y1, t = (float(m[k]) for k in ("x0", "y0", "x1", "y1", "t"))
    L = math.hypot(x1 - x0, y1 - y0)
    c, s = (x1 - x0) / L, (y1 - y0) / L
    cortes, a = [], 0.0
    for d, f in sorted((float(p), float(q)) for p, q in m.get("vanos") or []):
        cortes.append((a, d)); a = max(a, f)
    cortes.append((a, L))
    return [{"id": f"{m['id']}#{i}", "muro": m["id"], "x": x0 + c * (p + q) / 2, "y": y0 + s * (p + q) / 2, "c": c, "s": s,
             "L": q - p, "k": rigidez(q - p, t, h)} for i, (p, q) in enumerate((p, q) for p, q in cortes if q - p > 0.05)]


def reparto(muros, h):
    out = {}
    for piso in sorted({m["piso"] for m in muros}):
        mp = [m for m in muros if m["piso"] == piso]
        xs = [float(m[k]) for m in mp for k in ("x0", "x1")]
        ys = [float(m[k]) for m in mp for k in ("y0", "y1")]
        xc, yc = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ts = [t for m in mp for t in tramos(m, float(h[piso]))]
        T = np.array([[t["c"], t["s"], t["s"] * (t["x"] - xc) - t["c"] * (t["y"] - yc)] for t in ts])
        k = np.array([t["k"] for t in ts])
        K = T.T @ (k[:, None] * T)
        for d, B in (("X", max(ys) - min(ys)), ("Y", max(xs) - min(xs))):
            frac, ratio = np.zeros(len(ts)), 0.0
            for e in (0.0, 0.05 * B, -0.05 * B):
                u = np.linalg.solve(K, np.array([1.0 if d == "X" else 0.0, 1.0 if d == "Y" else 0.0, e]))
                frac = np.maximum(frac, np.abs(k * (T @ u)))
                base = u[0] if d == "X" else u[1]
                d1, d2 = base + u[2] * B / 2, base - u[2] * B / 2
                ratio = max(ratio, max(abs(d1), abs(d2)) / ((abs(d1) + abs(d2)) / 2))
            comp = [abs(t["c"] if d == "X" else t["s"]) for t in ts]
            incl = sum(f * cp for f, cp, t in zip(frac, comp, ts) if abs(t["c"]) > 1e-9 and abs(t["s"]) > 1e-9)
            out[f"{piso}{d}"] = {"fracciones": {t["id"]: float(f) for t, f in zip(ts, frac)}, "delta_max_prom": ratio,
                                 "diez_por_ciento": sorted(t["id"] for t, f in zip(ts, frac) if f >= 0.10),
                                 "inclinados": float(incl)}
    return out


def _f(v):
    """Número de la entrada de flujo: proyecto.a_entrada escribe las cifras como fracción en texto ('3/2')."""
    return float(Fraction(str(v)))


def motivo(m):
    """Por qué un muro de la entrada de flujo no cuenta (None si cuenta)."""
    if m.get("confinado"):
        return None
    if m.get("sin_apoyo"):
        return "sin apoyo"
    return "sin confinar" if m.get("estructural") else "divisorio"


def desde_entrada(e, todos=False):
    """Muros confinados de la entrada de flujo (con coordenadas) y sus vanos, más los inclinados que cuentan.
    todos=True: además los que no cuentan (sin confinar, sin apoyo o divisorios), con "motivo"; sirve para la rigidez
    (decisión de Sergio, 4-dic-2026: todos los muros de ladrillo dan rigidez, solo los que cuentan dan resistencia)."""
    import flujo
    muros = []
    for m in e.get("muros") or []:
        if not m.get("confinado") and not todos:
            continue
        x0, y0, x1, y1 = (_f(m[k]) for k in ("x0", "y0", "x1", "y1"))
        d = m["direccion"]
        eje, a0 = (y0, x0) if d == "X" else (x0, y0)
        sentido = 1 if (x1 - x0 if d == "X" else y1 - y0) >= 0 else -1
        vanos = []
        for v in e.get("vanos") or []:
            if v["piso"] == m["piso"] and v["direccion"] == d and abs(_f(v["eje"]) - eje) <= TOL:
                p, q = sorted(((_f(v["desde"]) - a0) * sentido, (_f(v["hasta"]) - a0) * sentido))
                L = math.hypot(x1 - x0, y1 - y0)
                if q > 0 and p < L:
                    vanos.append([max(p, 0.0), min(q, L)])
        muros.append({"id": m["id"], "piso": m["piso"], "x0": x0, "y0": y0, "x1": x1, "y1": y1,
                      "t": _f(m.get("t") or _f((e.get("t_n") or {}).get(m["piso"], 0)) / 1000), "vanos": vanos,
                      "motivo": motivo(m)})
    for a, m in zip(flujo._aportes(e), e.get("muros_inclinados") or []):
        if a["cuenta"] or todos:
            muros.append({**{k: _f(m[k]) for k in ("x0", "y0", "x1", "y1")}, "id": m["id"], "piso": m["piso"],
                          "t": _f(m["t"]), "vanos": [], "motivo": None if a["cuenta"] else "inclinado sin columnas o sin apoyo"})
    return muros


def casos():
    ruta = Path(__file__).resolve().parent.parent / "04_reglas" / "pruebas" / "TC-REPARTO-plantilla.yaml"
    return yaml.safe_load(open(ruta, encoding="utf-8"))["pruebas"]


def compara(c):
    """Fallas de un caso contra su esperado (tolerancia relativa 0,5 % o absoluta 0,001)."""
    r = reparto([dict(zip(("id", "piso", "x0", "y0", "x1", "y1", "t", "vanos"), m)) for m in c["entradas"]["muros"]],
                c["entradas"]["h"])
    fallas = []
    for clave, esp in (c.get("esperado") or {}).items():
        obt = r.get(clave)
        if obt is None:
            fallas.append(f"{c['id']} {clave}: no existe"); continue
        pares = [(f"fracción {i}", v, obt["fracciones"].get(i)) for i, v in esp.get("fracciones", {}).items()]
        pares += [(k, esp[k], obt[k]) for k in ("delta_max_prom", "inclinados") if k in esp]
        for n, a, b in pares:
            if b is None or abs(a - b) > max(0.001, 0.005 * abs(a)):
                fallas.append(f"{c['id']} {clave} {n}: esperado {a}, método {b}")
        if "diez_por_ciento" in esp and sorted(esp["diez_por_ciento"]) != obt["diez_por_ciento"]:
            fallas.append(f"{c['id']} {clave} ≥ 10 %: esperado {esp['diez_por_ciento']}, método {obt['diez_por_ciento']}")
    return fallas


def _autoprueba():
    # a mano: 4 muros iguales; Vy con e = 0,05·6 = 0,3; Kθ = k(9 + 9 + 16 + 16) = 50k → Y en x = 6: 0,5 + 3·0,3/50 = 0,518;
    # X: 4·0,3/50 = 0,024; Δmax/Δprom = 0,518/0,5
    caja = [{"id": i, "piso": 1, "x0": a, "y0": b, "x1": c, "y1": d, "t": 0.12, "vanos": []}
            for i, (a, b, c, d) in enumerate([(0, 0, 4, 0), (0, 8, 4, 8), (0, 2, 0, 6), (6, 2, 6, 6)])]
    r = reparto(caja, {1: 2.4})["1Y"]
    assert np.allclose(list(r["fracciones"].values()), [0.024, 0.024, 0.518, 0.518]) and abs(r["delta_max_prom"] - 1.036) < 1e-9
    assert abs(rigidez(1, 0.12, 2.4) - 1 / 520.8) < 1e-12                 # 460,8 + 60 = 520,8
    puerta = dict(caja[0], vanos=[[1.5, 2.5]])                             # tramos de 1,5 y 1,5 m
    assert [round(t["L"], 3) for t in tramos(puerta, 2.4)] == [1.5, 1.5]
    assert _f("3/2") == 1.5 and _f(1.5) == 1.5  # proyecto.a_entrada escribe fracciones en texto
    assert [motivo(m) for m in ({"confinado": True}, {"sin_apoyo": True, "estructural": False}, {"estructural": True},
                                {"estructural": False})] == [None, "sin apoyo", "sin confinar", "divisorio"]
    print("autoprueba del reparto: OK")
    todos = casos()
    fallas = [f for c in todos if c.get("esperado") for f in compara(c)]
    for f in fallas:
        print("   ✗", f)
    print(f"casos: {sum(1 for c in todos if c.get('esperado'))} con esperado, {len(fallas)} fallas; "
          f"aprobados por Sergio: {sum(c.get('revision') == 'aprobada' for c in todos)}/{len(todos)}")
    assert not fallas


if __name__ == "__main__":
    _autoprueba()
