"""Áreas y rectángulo envolvente a partir de los contornos de losa o cubierta que el usuario confirma.

diafragmas = {nivel: [{"contorno": [[x, y], ...], "vacios": [[[x, y], ...], ...]}, ...]}   (m)
Nivel n = diafragma que cierra el piso n por arriba (entrepiso, cubierta o losa de la parte de un solo piso).

- Ap usa el área BRUTA, sin descontar vacíos (exige más muro); el área neta se informa. E.3.6.4 y E.070 19.2b no
  lo aclaran en los pasajes del proyecto: decisión de Sergio, 30-nov-2026.
- Rectángulo de E.3.6-2 = el menor que contiene los diafragmas del nivel 1, también para el 2.º piso (E.3.6.6 y
  Acta 154, decisión de Sergio).

Uso: python -I -X utf8 motor/geometria.py          # autoprueba
"""
from fractions import Fraction as F
from shapely.geometry import Polygon
from shapely.ops import unary_union


def area(pts):
    """Fórmula del polígono (shoelace). Polígono simple, en cualquier sentido de giro."""
    p = [(F(str(x)), F(str(y))) for x, y in pts]
    if len(p) < 3:
        raise ValueError("un contorno necesita al menos 3 puntos")
    a = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))) / 2
    if a == 0:
        raise ValueError("contorno con área nula (puntos alineados o cruzados)")
    if not Polygon([(float(x), float(y)) for x, y in p]).is_valid:
        raise ValueError("contorno que se cruza a sí mismo: no es un polígono simple")
    return a


def _poligono(pts):
    return Polygon([(float(x), float(y)) for x, y in pts])


def areas(diafragmas):
    """{nivel: {"bruta": m², "neta": m²}}."""
    out = {}
    for n, partes in diafragmas.items():
        bruta = sum(area(q["contorno"]) for q in partes)
        polis = [_poligono(q["contorno"]) for q in partes]
        if abs(unary_union(polis).area - sum(x.area for x in polis)) > 1e-6:
            raise ValueError(f"nivel {n}: las partes del contorno se solapan")
        for q, poli in zip(partes, polis):
            huecos = [_poligono(v) for v in q.get("vacios", []) if area(v)]
            if any(not poli.buffer(1e-9).contains(h) for h in huecos) or \
                    abs(unary_union(huecos).area - sum(h.area for h in huecos)) > 1e-6 if huecos else False:
                raise ValueError(f"nivel {n}: un vacío sale del contorno o se solapa con otro")
        vacios = sum((area(v) for q in partes for v in q.get("vacios", [])), F(0))
        if vacios >= bruta:
            raise ValueError(f"nivel {n}: los vacíos no caben en el contorno")
        out[int(n)] = {"bruta": bruta, "neta": bruta - vacios}
    return out


def rectangulo(partes):
    """(xmin, ymin, xmax, ymax). ponytail: alineado con los ejes X/Y; una planta girada necesitaría girarla antes."""
    xs, ys = zip(*[(F(str(x)), F(str(y))) for q in partes for x, y in q["contorno"]])
    return min(xs), min(ys), max(xs), max(ys)


def completar(e):
    """Copia de la entrada con rect y áreas derivadas de e['diafragmas']; devuelve (entrada, resumen).
    Un dato que ya venga en la entrada y no coincida con el derivado es un error: no se elige en silencio."""
    d = {int(k): v for k, v in e["diafragmas"].items()}
    N = e["N"]
    if sorted(d) != list(range(1, N + 1)):
        raise ValueError(f"faltan diafragmas: hay niveles {sorted(d)} y la vivienda tiene {N}")
    a = areas(d)
    if e["pais"] == "CO":
        nuevo = {"rect": rectangulo(d[1]), "area_cubierta": a[N]["bruta"]}
        if N == 2:                      # E.3.6.4 (c): el nivel 1 suma entrepiso (con la losa de la parte de un piso)
            nuevo["area_entrepiso"] = a[1]["bruta"]
    else:
        nuevo = {"Ap_p": {n: a[n]["bruta"] for n in a}}
    repetidos = [k for k in nuevo if e.get(k) not in (None, "", {})]
    if repetidos:
        raise ValueError(f"la entrada trae a mano {repetidos} y además diafragmas: deje solo una fuente")
    return {**e, **nuevo}, {"areas_m2": a, "rect_m": rectangulo(d[1])}


def _autoprueba():
    rect = lambda x0, y0, x1, y1: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    assert area(rect(0, 0, 6, 10)) == 60 and area(rect(0, 0, 6, 10)[::-1]) == 60
    ele = [[0, 0], [6, 0], [6, 10], [3, 10], [3, 7], [0, 7]]                      # L: 60 − 9 = 51
    assert area(ele) == 51
    d = {1: [{"contorno": ele, "vacios": [rect(0, 0, 1, 3)]}], 2: [{"contorno": rect(0, "-0.5", 6, 7)}]}
    assert areas(d)[1] == {"bruta": 51, "neta": 48} and areas(d)[2]["bruta"] == 45
    assert rectangulo(d[1]) == (0, 0, 6, 10)
    co, res = completar({"pais": "CO", "N": 2, "diafragmas": d})
    assert (co["area_cubierta"], co["area_entrepiso"], co["rect"]) == (45, 51, (0, 0, 6, 10))
    assert completar({"pais": "PE", "N": 2, "diafragmas": d})[0]["Ap_p"] == {1: 51, 2: 45}
    for mala in ({"pais": "CO", "N": 2, "diafragmas": d, "area_cubierta": 40}, {"pais": "CO", "N": 2, "diafragmas": {1: d[1]}}):
        try:
            completar(mala); raise AssertionError("debió fallar")
        except ValueError:
            pass
    for malo in ([[0, 0], [1, 1]], [[0, 0], [1, 1], [2, 2]]):
        try:
            area(malo); raise AssertionError("debió fallar")
        except ValueError:
            pass
    for malo in ({1: [{"contorno": [[0, 0], [4, 0], [0, 3], [4, 3]]}]},                         # se cruza
                 {1: [{"contorno": [[0, 0], [12, 0], [12, 12], [0, 12], [0, 6], [1, 6], [1, 7], [0, 7]]}]},   # vuelve sobre sí
                 {1: [{"contorno": [[0, 0], [3, 0], [3, 3], [0, 3]]}] * 2},                         # partes repetidas
                 {1: [{"contorno": [[0, 0], [3, 0], [3, 3], [0, 3]], "vacios": [[[2, 2], [4, 2], [4, 4], [2, 4]]]}]}):
        try:
            areas(malo); raise AssertionError(f"debió fallar: {malo}")
        except ValueError:
            pass
    print("autoprueba de geometría: OK")


if __name__ == "__main__":
    _autoprueba()
