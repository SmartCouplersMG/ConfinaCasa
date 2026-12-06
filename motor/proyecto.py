"""Formato `proyecto` (versión 1): lo que el lector (LLM o script) entrega y el usuario confirma. Es la ÚNICA entrada
de la app al motor. Medidas en m salvo las que dicen _mm. Ejes X/Y ortogonales.

  {"version": 1, "pais": "CO"|"PE", "ubicacion": {...}, "pisos": 1|2, "uso": "vivienda",
   "tipologia": "mamposteria_confinada",
   "niveles": {"1": {"altura_libre": 2.4, "t": 0.12}, ...},            # t = espesor efectivo, sin pañete
   "muros":    [{"id", "piso", "x0", "y0", "x1", "y1", "estructural": bool, "origen"}],   # un vano parte el muro
   "vanos":    [{"id", "piso", "tipo": "puerta"|"ventana", "x0", "y0", "x1", "y1", "alto", "origen"}],
   "vanos_revisados": bool,        # true = la lista de vanos está completa (aunque esté vacía)
   "columnas": [{"piso", "x", "y", "bx", "by", "origen"}],
   "cubierta_contorno": [[x, y], ...],   # opcional: mancha de la cubierta liviana en planta, polígono ortogonal sin aleros
   "cubierta_aguas": 1|2,               # opcional: aguas de la cubierta liviana (sin la clave, dos)
   opcionales: diafragmas, tipo_cubierta, panos, vigas, vigas_cimentacion, cimentacion, losa_aligerada, losa, cargas,
               perfil_suelo, declaraciones, usos_otros, viviendas_programa, area_construida_conjunto_m2, supuestos
   "confirmado": {"por", "fecha", "sha256"}}                            # lo escribe confirmar(), nunca el lector

origen: "cota" (leída del plano), "vector" (geometría de un PDF vectorial), "usuario" (escrita o corregida por él) o
"sin_cota". Un dato sin cota o una medida vacía impide confirmar. El lector no calcula, no completa ni cita normas.
Todo lo derivado (dirección, longitud, confinado, continuidad) sale de aquí por script.

Uso: python -I -X utf8 motor/proyecto.py                       # autoprueba
     python -I -X utf8 motor/proyecto.py validar proyecto.json
     python -I -X utf8 motor/proyecto.py confirmar proyecto.json --por NOMBRE --fecha AAAA-MM-DD
"""
import copy
import hashlib
import json
import math
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chequeos_co as CH
import flujo
import geometria
import metodos as M
import requisitos_co

ORIGENES = ("cota", "vector", "usuario", "sin_cota")
OBLIGATORIAS = ("version", "pais", "ubicacion", "pisos", "uso", "tipologia", "niveles", "muros", "vanos",
                "vanos_revisados", "columnas")
OPCIONALES = ("diafragmas", "tipo_cubierta", "panos", "vigas", "vigas_cimentacion", "cimentacion", "losa_aligerada",
              "losa", "cargas", "perfil_suelo", "declaraciones", "usos_otros", "viviendas_programa",
              "area_construida_conjunto_m2", "supuestos", "confirmado", "muros_inclinados", "escaleras",
              "cubierta_contorno", "cubierta_aguas")
CAMPOS = {"muros": ("id", "piso", "x0", "y0", "x1", "y1", "estructural", "origen"),
          "vanos": ("id", "piso", "tipo", "x0", "y0", "x1", "y1", "alto", "origen"),
          "columnas": ("piso", "x", "y", "bx", "by", "origen")}
SOLAPE = F(2, 100)
ALINEACION = F(5, 100)          # desfase máximo entre centros de la columna de arriba y la de abajo
ID = re.compile(r"[A-Za-z0-9ÁÉÍÓÚÑáéíóúñ_.-]{1,30}")
UBICACION = {"CO": ("departamento", "municipio"), "PE": ("departamento", "provincia", "distrito")}
CAJA_ALINEADA = F(15, 100)      # ejes paralelos a menos de esto y a más de 5 cm: cota por confirmar
CIMENTACION = {"b_mm": (100, 2000), "h_mm": (100, 2000), "fondo_mm": (0, 3000), "sobresale_mm": (0, 1000)}
CICLOPEO = {"ancho_mm": (100, 2000), "alto_mm": (50, 3000), "piedra_mm": (1, 1000), "piedra_pct": (0, 100),
            "fc_matriz_MPa": (1, 100), "fc_viga_MPa": (1, 100)}
ALIGERADA = {"placa_mm": (20, 200), "vigueta_mm": (50, 400), "separacion_mm": (200, 1500)}


def _num(v, nombre, errores, a=-100, b=100):
    """Fraction si v es un número válido en [a, b]; si no, anota el error y devuelve None."""
    if v is None or v == "" or isinstance(v, bool):
        errores.append(f"{nombre}: falta la medida")
        return None
    try:
        x = F(str(v))
    except (ValueError, ZeroDivisionError):
        errores.append(f"{nombre}: '{v}' no es un número")
        return None
    if not a <= x <= b:
        errores.append(f"{nombre}: {v} fuera de [{a}, {b}] (revise la unidad)")
        return None
    return x


def _texto(v, largo=200):
    return isinstance(v, str) and 0 < len(v) <= largo and v.isprintable()


def _objeto(v, nombre, rangos, errores, opcionales=()):
    """v es un objeto con exactamente las claves de rangos (más las opcionales), cada número en su rango."""
    if not isinstance(v, dict):
        errores.append(f"{nombre}: debe ser un objeto"); return False
    errores += [f"{nombre}: campo desconocido {k}" for k in v if k not in rangos and k not in opcionales]
    for k, (a, b) in rangos.items():
        _num(v.get(k), f"{nombre} {k}", errores, F(str(a)), F(str(b)))
    return True


def _niveles(v, nombre, pisos, errores):
    """{piso: valor} con claves exactamente de 1..N y sin alias ('01', ' 1', 1 y '1' a la vez)."""
    if not isinstance(v, dict):
        errores.append(f"{nombre}: debe ser un objeto por piso"); return {}
    validas = {str(n): n for n in pisos}
    out = {}
    for k, x in v.items():
        n = validas.get(str(k))
        if n is None or n in out:
            errores.append(f"{nombre}: clave de piso no válida o repetida: {k!r}")
        else:
            out[n] = x
    return out


def _dentro(x, y, poligono, tol=0.10):
    """Punto dentro del polígono o a menos de tol de su borde."""
    pts = [(float(a), float(b)) for a, b in poligono]
    x, y, dentro = float(x), float(y), False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        u = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / l2)) if l2 else 0.0
        if (x - x0 - u * dx) ** 2 + (y - y0 - u * dy) ** 2 <= tol ** 2:
            return True
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * dx / dy:
            dentro = not dentro
    return dentro


def _vigas(lista, nombre, errores, con_ancho):
    if not isinstance(lista, list):
        errores.append(f"{nombre}: debe ser una lista"); return
    for i, v in enumerate(lista):
        campos = {k: (-100, 100) for k in ("x0", "y0", "x1", "y1")}
        if con_ancho:
            campos["b"] = ("0.15", "1.0")
        antes = len(errores)
        if _objeto(v, f"{nombre}[{i}]", campos, errores, opcionales=("id",)) and len(errores) == antes:
            try:
                CH._seg(v)
            except ValueError:
                errores.append(f"{nombre}[{i}]: inclinada o de longitud nula")


def _escaleras(lista, errores):
    """Rectángulos donde va la escalera (pedido de Sergio, 2-dic-2026). El motor no los evalúa ni salen en los planos;
    solo sirven para que la propuesta de muros no la atraviese."""
    if not isinstance(lista, list):
        errores.append("escaleras: debe ser una lista"); return
    for i, r in enumerate(lista):
        nombre = f"escaleras[{i}]"
        if not _objeto(r, nombre, {k: (-100, 100) for k in ("x0", "y0", "x1", "y1")}, errores, opcionales=("id",)):
            continue
        try:
            ax, ay = abs(F(str(r["x1"])) - F(str(r["x0"]))), abs(F(str(r["y1"])) - F(str(r["y0"])))
        except (ValueError, TypeError, ZeroDivisionError):
            continue
        if ax < F(1, 2) or ay < F(1, 2):
            errores.append(f"{nombre}: cada lado debe medir al menos 0,50 m")


def _cubierta_contorno(pol, errores):
    """Mancha de la cubierta liviana (pedido de Sergio, 3-dic-2026): polígono ortogonal en planta, sin aleros (el 3D les suma
    el alero), de 4 o más vértices, sin lados nulos ni cruces. Sin la clave, la cubierta cubre el rectángulo de los muros."""
    nombre = "cubierta_contorno"
    if not isinstance(pol, list) or len(pol) < 4:
        errores.append(f"{nombre}: lista de al menos 4 vértices [x, y]"); return
    pts = []
    for i, q in enumerate(pol):
        if not isinstance(q, list) or len(q) != 2:
            errores.append(f"{nombre}[{i}]: debe ser [x, y]"); return
        x, y = _num(q[0], f"{nombre}[{i}].x", errores), _num(q[1], f"{nombre}[{i}].y", errores)
        if x is None or y is None:
            return
        pts.append((x, y))
    lados = list(zip(pts, pts[1:] + pts[:1]))
    for i, (a, b) in enumerate(lados):
        if a == b or (a[0] != b[0] and a[1] != b[1]):
            errores.append(f"{nombre}: el lado {i + 1} es nulo o no va en X ni en Y (el contorno debe ser ortogonal)"); return

    def cruza(p, q, r, s):                                # dos lados ortogonales se tocan
        return (max(min(p[0], q[0]), min(r[0], s[0])) <= min(max(p[0], q[0]), max(r[0], s[0])) and
                max(min(p[1], q[1]), min(r[1], s[1])) <= min(max(p[1], q[1]), max(r[1], s[1])))
    n = len(lados)
    for i in range(n):
        for j in range(i + 1, n):
            if j in (i + 1, (i - 1) % n) or (i == 0 and j == n - 1):
                continue
            if cruza(*lados[i], *lados[j]):
                errores.append(f"{nombre}: los lados {i + 1} y {j + 1} se cruzan o se tocan"); return
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in lados)) / 2
    if area < 1:
        errores.append(f"{nombre}: el área es menor de 1 m²")


def piezas_inclinado(m):
    """Muro inclinado partido por sus vanos (4-dic-2026): cada tramo macizo es un muro inclinado propio (id~n), como los
    tramos del 2.º piso. Sin vanos sale igual que entra (sin la clave vanos)."""
    vs = sorted(m.get("vanos") or [], key=lambda v: F(str(v["desde"])))
    base = {k: v for k, v in m.items() if k != "vanos"}
    if not vs:
        return [base]
    x0, y0, x1, y1 = (F(str(m[k])) for k in ("x0", "y0", "x1", "y1"))
    L = F(math.hypot(float(x1 - x0), float(y1 - y0))).limit_denominator(10 ** 6)
    tramos, c = [], F(0)
    for v in vs:
        a = F(str(v["desde"]))
        if a - c > F(5, 100):
            tramos.append((c, a))
        c = max(c, F(str(v["hasta"])))
    if L - c > F(5, 100):
        tramos.append((c, L))
    en = lambda s: (x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L)
    out = []
    for n, (a, b) in enumerate(tramos, 1):
        (ax, ay), (bx, by) = en(a), en(b)
        mm = lambda v: round(float(v), 3)                       # al milímetro, como número (flujo usa float)
        out.append({**base, "id": f"{m['id']}~{n}", "x0": mm(ax), "y0": mm(ay), "x1": mm(bx), "y1": mm(by)})
    return out


def _inclinados(lista, pisos, errores):
    """Muros que no van en X ni en Y (decisión de Sergio, 2-dic-2026): se revisan sus columnas y su apoyo. Desde el 4-dic
    aportan L·cos²θ / L·sin²θ a la longitud y la densidad, pero solo si la puerta libera `pieza_inclinados_suma`;
    mientras no, el flujo solo avisa cuánto sumarían."""
    if not isinstance(lista, list):
        errores.append("muros_inclinados: debe ser una lista"); return
    ids = set()
    for i, m in enumerate(lista):
        nombre = f"muros_inclinados[{i}]"
        if not _objeto(m, nombre, {k: (-100, 100) for k in ("x0", "y0", "x1", "y1")}, errores,
                       opcionales=("id", "piso", "estructural", "origen", "vanos")):
            continue
        if not isinstance(m.get("id"), str) or not ID.fullmatch(m["id"]) or m["id"] in ids:
            errores.append(f"{nombre}: id vacío, repetido o con caracteres no admitidos")
        ids.add(m.get("id"))
        if type(m.get("piso")) is not int or m["piso"] not in pisos:
            errores.append(f"{nombre}: piso fuera de rango")
        if not isinstance(m.get("estructural"), bool) or m.get("origen") not in ORIGENES or m.get("origen") == "sin_cota":
            errores.append(f"{nombre}: estructural (true/false) y origen con cota")
        try:
            dx, dy = (F(str(m["x1"])) - F(str(m["x0"]))), (F(str(m["y1"])) - F(str(m["y0"])))
        except (ValueError, TypeError, ZeroDivisionError):
            continue
        if dx == 0 or dy == 0:
            errores.append(f"{nombre}: va en X o en Y; debe ir con los muros")
        elif dx * dx + dy * dy < F(1, 100):
            errores.append(f"{nombre}: longitud menor de 0,10 m")
        if "vanos" in m:                  # puertas y ventanas del muro inclinado (4-dic): a lo largo del muro desde (x0, y0)
            L, fin = math.hypot(float(dx), float(dy)), F(0)
            vs = m["vanos"] if isinstance(m["vanos"], list) else None
            if vs is None:
                errores.append(f"{nombre}: vanos debe ser una lista"); continue
            for j, v in enumerate(vs):
                nv = f"{nombre}.vanos[{j}]"
                if not _objeto(v, nv, {"desde": (0, 100), "hasta": (0, 100), "alto": (F(1, 10), 5)}, errores,
                               opcionales=("id", "tipo", "origen")):
                    continue
                if not isinstance(v.get("id"), str) or not ID.fullmatch(v["id"]) or v.get("tipo") not in ("puerta", "ventana")                         or v.get("origen") not in ORIGENES:
                    errores.append(f"{nv}: id, tipo (puerta o ventana) y origen"); continue
                try:
                    a, b = F(str(v["desde"])), F(str(v["hasta"]))
                except (ValueError, TypeError, ZeroDivisionError):
                    continue
                if not (fin <= a and b - a >= F(3, 10) and float(b) <= L + 1e-9):
                    errores.append(f"{nv}: debe quedar dentro del muro, medir 0,30 m o más y no pisar otro vano")
                fin = max(fin, b)


def _opcionales(p, pisos, segs, errores):
    """Cada dato opcional con su forma y su rango: lo que no se valida podría dar un resultado favorable."""
    pais = p.get("pais")
    for k, validos in (("tipo_cubierta", ("losa_concreto", "liviana")), ("perfil_suelo", ("S0", "S1", "S2", "S3", "S4", "S5"))):
        if k in p and p[k] not in validos:
            errores.append(f"{k}: debe ser uno de {validos}")
    ub = p.get("ubicacion")
    if pais in UBICACION:
        if not isinstance(ub, dict) or any(not _texto(ub.get(k)) for k in UBICACION[pais]) \
                or any(k not in UBICACION[pais] + ("divipola",) or not _texto(v) for k, v in ub.items()):
            errores.append(f"ubicacion: se piden {UBICACION[pais]} como texto")
    for k in ("uso", "tipologia"):
        if not _texto(p.get(k)):
            errores.append(f"{k}: debe ser un texto")
    if isinstance(p.get("declaraciones"), dict) and p["declaraciones"].get("T3") == "si" and p.get("tipo_cubierta") == "liviana":
        errores.append("contradicción: tipo_cubierta liviana (reduce la longitud exigida) y respuesta T3 = si (cubierta de concreto)")
    if "supuestos" in p and not (isinstance(p["supuestos"], list) and all(_texto(s, 300) for s in p["supuestos"])):
        errores.append("supuestos: lista de textos de una línea")
    if "declaraciones" in p:
        datos = {r["id"] for r in requisitos_co.catalogo() if r["categoria"] == "dato"}
        d = p["declaraciones"]
        if not isinstance(d, dict) or any(k not in datos or v not in requisitos_co.RESPUESTAS for k, v in d.items()):
            errores.append("declaraciones: solo preguntas del catálogo con si, no o no_se")
    if "viviendas_programa" in p and not (type(p["viviendas_programa"]) is int and p["viviendas_programa"] >= 1):
        errores.append("viviendas_programa: entero de 1 o más")
    if "area_construida_conjunto_m2" in p:
        _num(p["area_construida_conjunto_m2"], "area_construida_conjunto_m2", errores, F(0), F(10 ** 6))
    if "usos_otros" in p:
        if not isinstance(p["usos_otros"], list):
            errores.append("usos_otros: debe ser una lista")
        else:
            for i, u in enumerate(p["usos_otros"]):
                if _objeto(u, f"usos_otros[{i}]", {"area_m2": ("0.1", 10 ** 5)}, errores, opcionales=("categoria", "uso")) \
                        and u.get("categoria") not in ("A", "B", "C", "D"):
                    errores.append(f"usos_otros[{i}]: categoria A, B, C o D")
    if "cimentacion" in p and _objeto(p["cimentacion"], "cimentacion", CIMENTACION, errores, opcionales=("ciclopeo",)) \
            and p["cimentacion"].get("ciclopeo", "no_aplica") != "no_aplica":
        _objeto(p["cimentacion"]["ciclopeo"], "ciclopeo", CICLOPEO, errores)
    if "losa_aligerada" in p and p["losa_aligerada"] != "no_aplica":
        _objeto(p["losa_aligerada"], "losa_aligerada", ALIGERADA, errores)
    if "losa" in p and _objeto(p["losa"], "losa", {"luz_mm": (500, 12000), "h_mm": (50, 600)}, errores, opcionales=("tipo", "apoyo")):
        if p["losa"].get("tipo") not in ("maciza", "nervada") or p["losa"].get("apoyo") not in ("simple", "un_extremo", "ambos", "voladizo"):
            errores.append("losa: tipo o apoyo no válido")
    if "muros_inclinados" in p:
        _inclinados(p["muros_inclinados"], pisos, errores)
    if "escaleras" in p:
        _escaleras(p["escaleras"], errores)
    if "cubierta_contorno" in p:
        _cubierta_contorno(p["cubierta_contorno"], errores)
    if "cubierta_aguas" in p and (type(p["cubierta_aguas"]) is not int or p["cubierta_aguas"] not in (1, 2)):
        errores.append("cubierta_aguas: 1 o 2")
    if "vigas_cimentacion" in p:
        _vigas(p["vigas_cimentacion"], "vigas_cimentacion", errores, True)
    if "vigas" in p:
        for n, v in _niveles(p["vigas"], "vigas", pisos, errores).items():
            _vigas(v, f"vigas piso {n}", errores, False)

    diaf = _niveles(p.get("diafragmas", {}), "diafragmas", pisos, errores)
    brutas = {}
    for n, partes in diaf.items():
        try:
            brutas[n] = geometria.areas({n: partes})[n]["bruta"]
        except (ValueError, KeyError, TypeError, ZeroDivisionError, AttributeError) as ex:
            errores.append(f"diafragma {n}: {ex}")
    # los muros estructurales del último piso quedan bajo su cubierta, y los del 2.º piso sobre el entrepiso
    for n in brutas:
        encima = [n] + ([2] if n == 1 and len(pisos) == 2 else [])
        if n == 1 and len(pisos) == 2:
            encima = [2]                                             # el nivel 1 puede dejar patios fuera
        for piso, d, c, a, b, m in segs["muros"]:
            if piso in encima and m.get("estructural") is True:
                puntos = [(s, c) if d == "X" else (c, s) for s in (a, b)]
                if not all(any(_dentro(x, y, q["contorno"]) for q in diaf[n]) for x, y in puntos):
                    errores.append(f"diafragma {n}: el muro {m['id']} queda fuera del contorno (revise las cotas de la losa)")
    if "panos" in p:
        for n, lista in _niveles(p["panos"], "panos", pisos, errores).items():
            antes, total = len(errores), F(0)
            if not isinstance(lista, list) or not lista:
                errores.append(f"panos piso {n}: lista de [x0, y0, x1, y1]"); continue
            for q in lista:
                if not isinstance(q, (list, tuple)) or len(q) != 4:
                    errores.append(f"panos piso {n}: cada paño es [x0, y0, x1, y1]"); continue
                v = [_num(z, f"panos piso {n}", errores) for z in q]
                if None not in v:
                    if (v[2] - v[0] < F(3, 10) or v[3] - v[1] < F(3, 10)) and not any(MUROS_JUNTOS in e for e in errores):
                        c = lambda z: f"{float(z):.2f}".replace(".", ",")
                        eje, z0, z1 = ("x", v[0], v[2]) if v[2] - v[0] < F(3, 10) else ("y", v[1], v[3])
                        errores.append(f"panos piso {n}: paño de {c(z1 - z0)} m entre {eje} = {c(z0)} y {eje} = {c(z1)}: dos muros "
                                       "de carga o vigas paralelos a menos de 0,30 m; únalos o sepárelos")
                    total += max(F(0), v[2] - v[0]) * max(F(0), v[3] - v[1])
            if len(errores) == antes:
                from shapely.geometry import box
                from shapely.ops import unary_union
                cajas = [box(*map(float, q)) for q in lista]
                if abs(unary_union(cajas).area - sum(c.area for c in cajas)) > 1e-6:
                    errores.append(f"panos piso {n}: los paños se solapan"); continue
            if len(errores) == antes and (n not in brutas or total < F(85, 100) * brutas[n]):
                errores.append(f"panos piso {n}: no cubren la planta (hace falta el diafragma del nivel y al menos el 85 % de su área)")
    if "cargas" in p:
        c = p["cargas"]
        if _objeto(c, "cargas", {"tarrajeo_m": (0, "0.05")}, errores,
                   opcionales=("unidad", "mortero", "niveles", "alturas", "columnas_m2")):
            if c.get("unidad") not in M.TABLA9 or c.get("mortero") not in ("1:4", "1:1/2:4"):
                errores.append("cargas: unidad o mortero fuera de la Tabla 9")
            nv = _niveles(c.get("niveles", {}), "cargas.niveles", pisos, errores)
            al = _niveles(c.get("alturas", {}), "cargas.alturas", pisos, errores)
            co = _niveles(c.get("columnas_m2", {}), "cargas.columnas_m2", pisos, errores)
            if any(set(x) != set(pisos) for x in (nv, al, co)):
                errores.append("cargas: niveles, alturas y columnas_m2 para cada piso")
            for n, x in al.items():
                _objeto(x, f"cargas.alturas {n}", {"entrepiso": (2, 5), "libre": (2, 4)}, errores)
            for n, x in co.items():
                _num(x, f"cargas.columnas_m2 {n}", errores, F(0), F(20))
            for n, x in nv.items():
                if not _objeto(x, f"cargas.niveles {n}", {"acabado_kPa": (0, 10)}, errores, opcionales=("losa", "techo", "otros_kN")):
                    continue
                _num(x.get("otros_kN", 0), f"cargas.niveles {n} otros_kN", errores, F(0), F(5000))
                if not isinstance(x.get("techo"), bool):
                    errores.append(f"cargas.niveles {n}: techo true o false")
                losa = x.get("losa")
                if isinstance(losa, dict) and set(losa) == {"maciza_m"}:
                    _num(losa["maciza_m"], f"cargas.niveles {n} maciza_m", errores, F(5, 100), F(4, 10))
                elif isinstance(losa, dict) and set(losa) == {"liviana_kPa"}:
                    _num(losa["liviana_kPa"], f"cargas.niveles {n} liviana_kPa", errores, F(5, 100), F(5))
                elif not (isinstance(losa, str) and losa in M.E020_ALIGERADO):
                    errores.append(f"cargas.niveles {n}: losa no válida")


SEP_MIN_MUROS = F(3, 10)     # m entre ejes: con menos, el paño de losa entre dos muros de carga paralelos no tiene ancho
MUROS_JUNTOS = ": muros de carga paralelos a "


def validar(p):
    """(errores, avisos). Con errores no se puede confirmar ni evaluar. Cualquier forma no prevista es un error."""
    try:
        return _validar(p)
    except Exception as ex:                                  # falla cerrada: la entrada es de un tercero no confiable
        return [f"estructura no válida ({type(ex).__name__}: {ex})"], []


def _validar(p):
    errores, avisos = [], []
    if not isinstance(p, dict):
        return ["el proyecto no es un objeto"], []
    errores += [f"clave desconocida: {k}" for k in p if k not in OBLIGATORIAS + OPCIONALES]
    errores += [f"falta la clave: {k}" for k in OBLIGATORIAS if k not in p]
    if errores:
        return errores, avisos
    if p["version"] != 1:
        errores.append("version distinta de 1")
    if p["pais"] not in ("CO", "PE"):
        errores.append("pais debe ser CO o PE")
    if type(p["pisos"]) is not int or p["pisos"] not in (1, 2):
        return errores + ["pisos debe ser 1 o 2"], avisos
    pisos = range(1, p["pisos"] + 1)
    niveles = _niveles(p["niveles"], "niveles", pisos, errores)
    alturas = {}
    for n in pisos:
        nv = niveles.get(n)
        if not isinstance(nv, dict):
            errores.append(f"niveles: falta el piso {n}")
            continue
        alturas[n] = _num(nv.get("altura_libre"), f"piso {n} altura_libre", errores, F(2), F(4))
        _num(nv.get("t"), f"piso {n} t", errores, F(8, 100), F(30, 100))
    if len({a for a in alturas.values() if a is not None}) > 1:
        errores.append("alturas libres distintas entre pisos: todavía no se admiten")

    segs = {"muros": [], "vanos": []}
    ids = set()
    for lista in CAMPOS:
        if not isinstance(p[lista], list):
            errores.append(f"{lista} debe ser una lista")
            continue
        for i, x in enumerate(p[lista]):
            nombre = f"{lista}[{i}]" + (f" {x.get('id')}" if isinstance(x, dict) and x.get("id") else "")
            if not isinstance(x, dict):
                errores.append(f"{nombre}: no es un objeto"); continue
            errores += [f"{nombre}: campo desconocido {k}" for k in x if k not in CAMPOS[lista]]
            falta = [k for k in CAMPOS[lista] if k not in x]
            if falta:
                errores.append(f"{nombre}: faltan {falta}"); continue
            if x["origen"] not in ORIGENES:
                errores.append(f"{nombre}: origen no válido")
            elif x["origen"] == "sin_cota":
                errores.append(f"{nombre}: dato sin cota; el usuario debe confirmarlo o corregirlo")
            if type(x["piso"]) is not int or x["piso"] not in pisos:
                errores.append(f"{nombre}: piso fuera de 1..{p['pisos']}"); continue
            if lista == "columnas":
                v = [_num(x[k], f"{nombre} {k}", errores) for k in ("x", "y")]
                v += [_num(x[k], f"{nombre} {k}", errores, F(8, 100), F(60, 100)) for k in ("bx", "by")]
                continue
            if not isinstance(x["id"], str) or not ID.fullmatch(x["id"]) or x["id"] in ids:
                errores.append(f"{nombre}: id vacío, repetido o con caracteres no admitidos")
            ids.add(x["id"])
            v = [_num(x[k], f"{nombre} {k}", errores) for k in ("x0", "y0", "x1", "y1")]
            if None in v:
                continue
            try:
                d, c, a, b = CH._seg(x)
            except ValueError:
                errores.append(f"{nombre}: inclinado o de longitud nula"); continue
            if b - a < F(10, 100):
                errores.append(f"{nombre}: longitud menor de 0,10 m")
            segs[lista].append((x["piso"], d, c, a, b, x))
            if lista == "muros" and not isinstance(x["estructural"], bool):
                errores.append(f"{nombre}: estructural debe ser true o false")
            if lista == "vanos":
                if x["tipo"] not in ("puerta", "ventana"):
                    errores.append(f"{nombre}: tipo debe ser puerta o ventana")
                alto = _num(x["alto"], f"{nombre} alto", errores, F(2, 10), F(4))
                if alto and alturas.get(x["piso"]) and alto > alturas[x["piso"]]:
                    errores.append(f"{nombre}: más alto que la altura libre")
    if not segs["muros"]:
        errores.append("no hay muros")

    grueso = {}
    for n in pisos:
        try:
            grueso[n] = F(str(niveles[n]["t"]))
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            grueso[n] = CAJA_ALINEADA
    todos = [(l, *s) for l in segs for s in segs[l]]
    for i, (l1, p1, d1, c1, a1, b1, x1) in enumerate(todos):
        for l2, p2, d2, c2, a2, b2, x2 in todos[i + 1:]:
            if p1 != p2 or d1 != d2:
                continue
            separados, comun = abs(c1 - c2), min(b1, b2) - max(a1, a2)
            if comun > SOLAPE and (separados <= CH.TOL_EJE or separados < grueso.get(p1, CAJA_ALINEADA)):
                errores.append(f"{x1['id']} y {x2['id']} se solapan (ocupan el mismo sitio)")
            elif (comun > SOLAPE and l1 == l2 == "muros" and x1["estructural"] is True and x2["estructural"] is True
                  and separados < SEP_MIN_MUROS):        # 6-dic (Sergio): la losa entre ellos no forma paño; se avisa claro
                errores.append(f"{x1['id']} y {x2['id']} (piso {p1}){MUROS_JUNTOS}{f'{float(separados):.2f}'.replace('.', ',')} m entre ejes"
                               + "; únalos en una sola línea o sepárelos al menos 0,30 m")
            elif comun <= SOLAPE and CH.TOL_EJE < separados < CAJA_ALINEADA:
                errores.append(f"{x1['id']} y {x2['id']}: ejes casi alineados ({float(separados):.2f} m); confirme la cota")
    for piso, d, c, a, b, x in segs["vanos"]:
        toca = [m for pm, dm, cm, am, bm, m in segs["muros"] if pm == piso and dm == d and abs(cm - c) <= CH.TOL_EJE
                and (abs(bm - a) <= SOLAPE or abs(am - b) <= SOLAPE)]
        if not toca:
            errores.append(f"{x['id']}: el vano no toca ningún muro de su eje (cotas que no cierran)")
    for piso in pisos:
        ms = [s for s in segs["muros"] if s[0] == piso]
        if not ms:
            errores.append(f"el piso {piso} no tiene muros")
    cols = [c for c in p["columnas"] if isinstance(c, dict)] if isinstance(p["columnas"], list) else []
    vistos = set()
    for c in cols:
        if any(c.get(k) in (None, "") for k in ("piso", "x", "y", "bx", "by")):
            continue
        try:
            clave = (c["piso"], F(str(c["x"])), F(str(c["y"])))
        except ValueError:
            continue
        if clave in vistos:
            errores.append(f"columna repetida en piso {c['piso']} ({c['x']}; {c['y']})")
        vistos.add(clave)
        cerca = any(pm == c["piso"] and (lambda s, q: a - F(3, 10) <= s <= b + F(3, 10) and abs(q - cm) <= F(3, 10))(
            *((clave[1], clave[2]) if dm == "X" else (clave[2], clave[1]))) for pm, dm, cm, a, b, _ in segs["muros"])
        if not cerca:
            avisos.append(f"columna ({c['x']}; {c['y']}) del piso {c['piso']} no está junto a ningún muro")
    if not isinstance(p["vanos_revisados"], bool):
        errores.append("vanos_revisados debe ser true o false")
    elif not p["vanos_revisados"]:
        errores.append("vanos sin revisar: confirme que la lista de puertas y ventanas está completa")
    _opcionales(p, pisos, segs, errores)
    return errores, avisos


def huella(p):
    """sha256 del proyecto sin la confirmación, con las claves ordenadas."""
    limpio = {k: v for k, v in p.items() if k != "confirmado"}
    return hashlib.sha256(json.dumps(limpio, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def confirmar(p, por, fecha):
    errores, _ = validar(p)
    if errores:
        raise ValueError("no se puede confirmar:\n  " + "\n  ".join(errores))
    if not por or not fecha:
        raise ValueError("la confirmación necesita quién y cuándo")
    return {**{k: v for k, v in p.items() if k != "confirmado"}, "confirmado": {"por": por, "fecha": fecha, "sha256": huella(p)}}


def exigir_confirmado(p):
    errores, _ = validar(p)
    if errores:
        raise ValueError("proyecto no válido:\n  " + "\n  ".join(errores))
    c = p.get("confirmado") if isinstance(p.get("confirmado"), dict) else {}
    if not c.get("por") or c.get("sha256") != huella(p):
        raise ValueError("proyecto sin confirmar, o modificado después de confirmarlo")


def _apoyos(m, otros):
    """Intervalos del eje del muro m (unidos) que tienen debajo o encima muros de `otros`."""
    d, c, a, b = CH._seg(m)
    out = []
    for q0, q1 in sorted((max(a, q0), min(b, q1)) for dd, cc, q0, q1 in (CH._seg(o) for o in otros)
                         if dd == d and abs(cc - c) <= CH.TOL_EJE):
        if q1 <= q0:
            continue
        if out and q0 - out[-1][1] <= SOLAPE:
            out[-1][1] = max(out[-1][1], q1)
        else:
            out.append([q0, q1])
    return out


def _tramos(m, debajo):
    """[(desde, hasta, apoyado)] de un muro estructural del 2.º piso. Diferencias de hasta 2 cm no parten el muro.
    Un resto menor de 0,10 m se descarta (no cuenta en ningún sentido)."""
    _, _, a, b = CH._seg(m)
    ap = [i for i in _apoyos(m, debajo) if i[1] - i[0] > SOLAPE]
    total = sum((q - p for p, q in ap), F(0))
    if not ap:
        return [(a, b, False)]
    if (b - a) - total <= SOLAPE:
        return [(a, b, True)]
    out, s = [], a
    for p, q in ap:
        out += [(s, p, False), (p, q, True)]
        s = q
    out.append((s, b, False))
    return [t for t in out if t[1] - t[0] >= F(10, 100)]


def _confina(m, desde, hasta, cols):
    """Dos columnas DISTINTAS de `cols`, una en cada extremo del tramo, con albañilería entre ellas."""
    d, c, _, _ = CH._seg(m)
    en = [[j for j, k in enumerate(cols) if k["piso"] == m["piso"] and CH._cubre(k, *((s, c) if d == "X" else (c, s)))]
          for s in (desde, hasta)]
    ancho = "bx" if d == "X" else "by"
    return any(i != j and hasta - desde > (F(str(cols[i][ancho])) + F(str(cols[j][ancho]))) / 2 for i in en[0] for j in en[1])


def a_entrada(p):
    """Proyecto (ya validado) → entrada de flujo.evaluar. No mira la confirmación: usar evaluar().

    Piso 2 (decisiones D6 y siguiente, 30-nov-2026): solo confina una columna que tiene columna debajo; un muro
    estructural apoyado en parte se PARTE en tramos con sus propias coordenadas (id~1, id~2…). El tramo sin muro
    confinado debajo no es estructural y queda marcado `sin_apoyo` (el flujo lo reporta en continuidad); el tramo
    apoyado solo es confinado si tiene columnas apoyadas en sus dos extremos."""
    pais, N = p["pais"], p["pisos"]
    niv = {int(k): v for k, v in p["niveles"].items()}
    cols = p["columnas"]
    base = [k for k in cols if k["piso"] == 1]
    # cada columna del 2.º piso se empareja con UNA columna de abajo alineada (la más cercana, sin repetir)
    pares, usadas, apoyadas, sin_apoyo = [], set(), list(base), []
    for i, k in enumerate(cols):
        if k["piso"] != 2:
            continue
        for j, q in enumerate(base):
            dx, dy = abs(F(str(k["x"])) - F(str(q["x"]))), abs(F(str(k["y"])) - F(str(q["y"])))
            if dx <= ALINEACION and dy <= ALINEACION:
                pares.append((dx * dx + dy * dy, i, j))
    emparejadas = set()
    for _, i, j in sorted(pares):
        if i not in emparejadas and j not in usadas:
            emparejadas.add(i); usadas.add(j)
    for i, k in enumerate(cols):
        if k["piso"] == 2:
            (apoyadas if i in emparejadas else sin_apoyo).append(k)

    def pieza(m, ident, desde, hasta, estructural, confinado, abajo):
        d, c, a, b = CH._seg(m)
        if (desde, hasta) == (a, b):
            xy = {k: str(m[k]) for k in ("x0", "y0", "x1", "y1")}
        else:
            z = [desde, c, hasta, c] if d == "X" else [c, desde, c, hasta]
            xy = {k: str(v) for k, v in zip(("x0", "y0", "x1", "y1"), z)}
        return {"id": ident, "piso": m["piso"], "direccion": d, "L": str(hasta - desde), **xy, "origen": "usuario_confirmado",
                "portante": estructural, "estructural": estructural, "confinado": confinado, "tiene_abertura": False,
                "_abajo": abajo}

    piso1 = [pieza(m, m["id"], *CH._seg(m)[2:], m["estructural"],
                   m["estructural"] and _confina(m, *CH._seg(m)[2:], cols), True)
             for m in p["muros"] if m["piso"] == 1]
    debajo = [x for x in piso1 if x["confinado"]]
    # vanos entre pisos (decisión de Sergio, 2-dic-2026): lo que del 2.º piso cae sobre una puerta o ventana del 1.º
    huecos = [(v["id"], *CH._seg(v)) for v in p["vanos"] if v["piso"] == 1]

    def hueco(d, c, s0, s1):
        """Vano del 1.er piso bajo el tramo [s0, s1] del eje (d, c), o None."""
        return next((i for i, dv, cv, a, b in huecos if dv == d and abs(cv - c) <= CH.TOL_EJE
                     and min(b, s1) - max(a, s0) > SOLAPE), None)
    piso2 = []
    for m in (m for m in p["muros"] if m["piso"] == 2):
        _, _, a, b = CH._seg(m)
        if not m["estructural"]:
            piso2.append(pieza(m, m["id"], a, b, False, False, bool(_tramos(m, debajo)[0][2])))
            continue
        tramos = _tramos(m, debajo)
        for n, (desde, hasta, apoyado) in enumerate(tramos, 1):
            x = pieza(m, m["id"] if len(tramos) == 1 else f"{m['id']}~{n}", desde, hasta, apoyado,
                      apoyado and _confina(m, desde, hasta, apoyadas), apoyado)
            if not apoyado:
                x["sin_apoyo"] = True
                if (h := hueco(*CH._seg(m)[:2], desde, hasta)):
                    x["sobre_vano"] = h
            piso2.append(x)
    arriba_de = [x for x in piso2 if x["confinado"]]
    muros = []
    for x in piso1 + piso2:
        abajo = x.pop("_abajo")
        # ponytail: "llega a la cubierta" = al menos 95 % con muro confinado encima; E.1.3.4.1.1 se revisa además con
        # co_continuidad_E13411 en el 2.º piso
        _, _, a, b = CH._seg(x)
        arriba = x["piso"] == N or sum((q - s for s, q in _apoyos(x, arriba_de)), F(0)) / (b - a) >= F(95, 100)
        if pais == "PE":
            x.update(t=str(niv[x["piso"]]["t"]), continuo_a_cimentacion=abajo)
        else:
            x.update(continuo_desde_cimentacion=abajo, continuo_hasta_cubierta=arriba)
        muros.append(x)
    vanos = []
    for v in p["vanos"]:
        d, c, a, b = CH._seg(v)
        vanos.append({"id": v["id"], "piso": v["piso"], "direccion": d, "eje": str(c), "desde": str(a), "hasta": str(b),
                      "alto": str(v["alto"])})
    e = {"pais": pais, "N": N, "uso": p["uso"], "tipologia": p["tipologia"], "ubicacion": p["ubicacion"], "muros": muros,
         "vanos": vanos, "altura_libre": str(niv[1]["altura_libre"]),
         # al motor solo van las columnas que bajan: una sin apoyo no puede satisfacer ningún chequeo
         "columnas": [[str(k["x"]), str(k["y"]), k["piso"], str(k["bx"]), str(k["by"])] for k in apoyadas],
         "avisos_conversion": [f"columna ({k['x']}; {k['y']}) del piso 2 sin columna alineada debajo: no se cuenta en ningún "
                               "chequeo (E.4.3.1)" for k in sin_apoyo]}
    # columna del 2.º piso que cae dentro del ancho de una abertura del 1.º: se apoya en el dintel (no hay muro debajo)
    sobre = []
    for k in sin_apoyo:
        x, y = F(str(k["x"])), F(str(k["y"]))
        h = next((i for i, d, c, a, b in huecos if abs((y if d == "X" else x) - c) <= CH.TOL_EJE
                  and a + SOLAPE < (x if d == "X" else y) < b - SOLAPE), None)
        if h:
            sobre.append({"x": str(k["x"]), "y": str(k["y"]), "piso": 2, "vano": h})
    if sobre:
        e["columnas_sobre_hueco"] = sobre
    if pais == "CO":
        e["t_n"] = {n: int(F(str(niv[n]["t"])) * 1000) for n in niv}
    for k in OPCIONALES:
        if k in p and k not in ("confirmado", "supuestos"):
            e[k] = copy.deepcopy(p[k])
    if "muros_inclinados" in e:
        e["muros_inclinados"] = [x for m in e["muros_inclinados"] for x in piezas_inclinado(m)]
    for m in e.get("muros_inclinados", []):
        m["t"] = str(niv[m["piso"]]["t"])
    for k in ("panos", "vigas"):                                   # las claves de nivel llegan como texto en JSON
        if k in e:
            e[k] = {int(n): v for n, v in e[k].items()}
    if "cargas" in e:
        for k in ("niveles", "alturas", "columnas_m2"):
            e["cargas"][k] = {int(n): v for n, v in e["cargas"][k].items()}
    return e


def evaluar(p, fila_sin_verificar=False):
    """Única puerta de la app al motor: exige proyecto confirmado e íntegro. fila_sin_verificar=True (lo pide la app,
    decisión de Sergio 1-dic-2026): una ubicación sin fila aprobada se evalúa con el dato de la tabla y una advertencia."""
    exigir_confirmado(p)
    try:
        return flujo.evaluar({**a_entrada(p), "permitir_fila_sin_verificar": True} if fila_sin_verificar else a_entrada(p))
    except ZeroDivisionError:
        raise ValueError("no evaluable: la planta no tiene ancho en una dirección (todos los muros en una recta)")
    except (KeyError, TypeError, AttributeError) as ex:
        raise ValueError(f"no evaluable: datos incompletos ({type(ex).__name__}: {ex})")


def ejemplo():
    """Vivienda mínima válida de un piso (recinto 3 × 3 con puerta), para las autopruebas."""
    mu = lambda i, x0, y0, x1, y1: {"id": i, "piso": 1, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "estructural": True, "origen": "cota"}
    col = lambda x, y: {"piso": 1, "x": x, "y": y, "bx": 0.15, "by": 0.15, "origen": "cota"}
    return {"version": 1, "pais": "CO", "ubicacion": {"departamento": "Huila", "municipio": "Neiva"}, "pisos": 1,
            "uso": "vivienda", "tipologia": "mamposteria_confinada", "tipo_cubierta": "liviana",
            "niveles": {"1": {"altura_libre": 2.4, "t": 0.12}},
            "muros": [mu("S1", 0, 0, 1, 0), mu("S2", 2, 0, 3, 0), mu("N", 0, 3, 3, 3), mu("O", 0, 0, 0, 3), mu("E", 3, 0, 3, 3)],
            "vanos": [{"id": "P1", "piso": 1, "tipo": "puerta", "x0": 1, "y0": 0, "x1": 2, "y1": 0, "alto": 2.1, "origen": "cota"}],
            "vanos_revisados": True,
            "columnas": [col(x, y) for x, y in ((0, 0), (1, 0), (2, 0), (3, 0), (0, 3), (3, 3))],
            "diafragmas": {"1": [{"contorno": [[0, 0], [3, 0], [3, 3], [0, 3]]}]}}


def _autoprueba():
    p = ejemplo()
    assert validar(p) == ([], []), validar(p)

    def falla(cambio, texto):
        q = copy.deepcopy(p); cambio(q)
        assert any(texto in x for x in validar(q)[0]), (texto, validar(q)[0])

    falla(lambda q: q["muros"][0].update(x1=None), "falta la medida")
    falla(lambda q: q["muros"][0].update(origen="sin_cota"), "sin cota")
    falla(lambda q: q["niveles"]["1"].update(t=120), "revise la unidad")
    falla(lambda q: q["muros"][0].update(y1=0.5), "inclinado")
    falla(lambda q: q["muros"][1].update(x0=0.5), "se solapan")
    falla(lambda q: q["vanos"][0].update(x0=1.2, x1=1.8), "no toca")
    falla(lambda q: q.update(vanos_revisados=False), "vanos sin revisar")
    falla(lambda q: q["muros"][0].update(largo=3), "campo desconocido")
    falla(lambda q: q.update(resultado="cumple"), "clave desconocida")
    falla(lambda q: q["muros"][0].update(x0=True), "falta la medida")
    falla(lambda q: q["muros"][0].update(x0="nan"), "no es un número")
    falla(lambda q: q["muros"][0].update(id="S2"), "repetido")
    # mancha de la cubierta (3-dic): L ortogonal válida; inclinada, en ocho o con aguas 3 no
    L_ = [[0, 0], [8, 0], [8, 3], [5, 3], [5, 6], [0, 6]]
    assert validar(dict(copy.deepcopy(p), cubierta_contorno=L_, cubierta_aguas=1))[0] == []
    falla(lambda q: q.update(cubierta_contorno=[[0, 0], [8, 0], [7, 3], [0, 3]]), "ortogonal")
    falla(lambda q: q.update(cubierta_contorno=[[0, 0], [4, 0], [4, 4], [2, 4], [2, -1], [0, -1]]), "se cruzan")
    falla(lambda q: q.update(cubierta_contorno=[[0, 0], [8, 0], [8, 3]]), "al menos 4")
    falla(lambda q: q.update(cubierta_aguas=3), "cubierta_aguas")
    # ataques de la revisión adversarial (30-nov): ninguno puede pasar
    otro = lambda m, i, **k: dict(m, id=i, **k)
    falla(lambda q: q["muros"].append(otro(q["muros"][2], "N2", y0=2.94, y1=2.94)), "se solapan")          # muro duplicado
    falla(lambda q: q["muros"].append(otro(q["muros"][2], "N3", x0=3.0, x1=4.0, y0=3.06, y1=3.06)), "casi alineados")
    falla(lambda q: q["niveles"].update({"01": {"altura_libre": 3.9, "t": 0.3}}), "no válida o repetida")
    falla(lambda q: q["diafragmas"].update({"1": [{"contorno": [[0, 0], [1, 0], [1, 1], [0, 1]]}]}), "fuera del contorno")
    falla(lambda q: q.update(vigas_cimentacion=[{"x0": 0, "y0": 0, "x1": 0.1, "y1": 0, "b": 100}]), "revise la unidad")
    falla(lambda q: q.update(panos={"1": [[0, 0, 0, 0]]}), "paño de 0,00 m entre x = 0,00 y x = 0,00")
    falla(lambda q: q["muros"].append(otro(q["muros"][2], "N4", y0=3.2, y1=3.2, estructural=True)), "N4 (piso 1): muros de carga paralelos a 0,20 m")   # 6-dic
    falla(lambda q: q.update(panos={"1": [[0, 0, 1, 1]]}), "no cubren la planta")
    falla(lambda q: q.update(losa_aligerada={"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": -600}), "revise la unidad")
    falla(lambda q: q.update(cimentacion={"b_mm": 1e9, "h_mm": 300, "fondo_mm": 500, "sobresale_mm": 80}), "revise la unidad")
    falla(lambda q: q.update(losa={"luz_mm": -6000, "h_mm": 0, "tipo": "maciza", "apoyo": "ambos"}), "revise la unidad")
    falla(lambda q: q.update(usos_otros=[{"categoria": "a"}]), "usos_otros")
    falla(lambda q: q.update(viviendas_programa=4.9), "viviendas_programa")
    falla(lambda q: q.update(supuestos=["una\nlínea falsa"]), "supuestos")
    falla(lambda q: q["ubicacion"].update(municipio=5), "ubicacion")
    falla(lambda q: q.update(declaraciones=["A8"]), "declaraciones")
    falla(lambda q: q.update(declaraciones={"T3": "si"}), "contradicción")
    falla(lambda q: q.update(cargas={"tarrajeo_m": 0.01, "unidad": "kk_industrial", "mortero": "1:4",
                                     "niveles": {"1": {"acabado_kPa": -100, "techo": True, "losa": "0.20"}},
                                     "alturas": {"1": {"entrepiso": 2.6, "libre": 2.4}}, "columnas_m2": {"1": 0}}), "revise la unidad")
    for roto in (lambda q: q["muros"][0].update(id=[]), lambda q: q.update(niveles=[1]), lambda q: q.update(diafragmas=[1]),
                 lambda q: q["columnas"][0].update(x="1/0"), lambda q: q["columnas"][0].update(piso=[1]),
                 lambda q: q.update(cimentacion="ok"), lambda q: q.update(cargas="x"), lambda q: q.update(panos=[1])):
        q = copy.deepcopy(p); roto(q)
        assert validar(q)[0], "debió dar error sin reventar"
    gorda = copy.deepcopy(p)                                          # una sola columna enorme no confina un murito
    gorda["muros"] = [dict(gorda["muros"][0], x0=0, x1=0.5)]
    gorda["columnas"] = [{"piso": 1, "x": 0.25, "y": 0, "bx": 0.6, "by": 0.15, "origen": "cota"}]
    assert not a_entrada(gorda)["muros"][0]["confinado"]
    assert validar({**p, "confirmado": "si"})[0] == []                 # forma rara de la confirmación: no revienta
    try:
        exigir_confirmado({**p, "confirmado": "si"}); raise AssertionError("debió fallar")
    except ValueError:
        pass
    dos = copy.deepcopy(p)
    dos.update(pisos=2, tipo_cubierta="liviana", vanos=[], niveles={"1": p["niveles"]["1"], "2": p["niveles"]["1"]},
               diafragmas={n: [{"contorno": [[0, -1], [5, -1], [5, 1], [0, 1]]}] for n in ("1", "2")})
    mu = lambda i, piso, x0, x1: {"id": i, "piso": piso, "x0": x0, "y0": 0, "x1": x1, "y1": 0, "estructural": True, "origen": "cota"}
    col = lambda piso, x: {"piso": piso, "x": x, "y": 0, "bx": 0.15, "by": 0.15, "origen": "cota"}
    dos["muros"] = [mu("abajo", 1, 0, 3), mu("arriba", 2, 0, 5)]
    dos["columnas"] = [col(1, 0), col(1, 3), col(2, 0), col(2, 3), col(2, 5)]
    x = {m["id"]: m for m in a_entrada(dos)["muros"]}
    assert (x["arriba~1"]["L"], x["arriba~1"]["confinado"], x["arriba~2"]["confinado"]) == ("3", True, False)
    assert x["arriba~2"]["sin_apoyo"] and not x["arriba~2"]["estructural"] and x["arriba~2"]["x0"] == "3"
    sin_corte = dict(dos, columnas=[col(1, 0), col(1, 3), col(2, 0), col(2, 5)])
    assert not any(m["confinado"] for m in a_entrada(sin_corte)["muros"] if m["piso"] == 2)
    volada = dict(dos, muros=[mu("abajo", 1, 0, 3), mu("arriba", 2, 0, 3)], columnas=[col(1, 0), col(2, 0), col(2, 3)])
    assert not any(m["confinado"] for m in a_entrada(volada)["muros"])       # sin columna abajo en x = 3
    e = a_entrada(volada)
    assert len(e["avisos_conversion"]) == 1 and ["3", "0", 2, "0.15", "0.15"] not in e["columnas"]
    corrida = dict(dos, columnas=[col(1, 0), col(1, 3), col(2, 0), col(2, 3.07)])       # 7 cm de desfase: no baja
    assert len(a_entrada(corrida)["avisos_conversion"]) == 1
    doble = dict(dos, columnas=[col(1, 0), col(2, 0), col(2, 0.04)])                    # dos arriba sobre una abajo
    assert len(a_entrada(doble)["avisos_conversion"]) == 1
    r = flujo.evaluar(a_entrada(dos))
    assert any(k["metodo"] == "co_continuidad_E13411" and k["ambito"] == "arriba~2" and k["estado"] == "hallazgo" for k in r["chequeos"])
    for largo, esperado in (("1.2", "hallazgo"), ("1.6", "cumple_requisito")):
        red = dict(dos, muros=[mu("abajo", 1, 0, 3), mu("arriba", 2, 0, float(largo))],
                   columnas=[col(1, 0), col(1, 3), col(2, 0), col(2, float(largo))])
        red["columnas"].append(col(1, float(largo)))
        red["muros"] = [mu("abajo", 1, 0, float(largo)), mu("abajo2", 1, float(largo), 3), red["muros"][1]]
        k = next(k for k in flujo.evaluar(a_entrada(red))["chequeos"] if k["metodo"] == "co_continuidad_E13411")
        assert k["estado"] == esperado, (largo, k["estado"], k["valor"], k["limite"])
    c = confirmar(p, "prueba", "2026-11-30")
    r = evaluar(c)
    assert r["pais"] == "CO" and r == evaluar(c)                    # mismos datos, mismo resultado
    e = a_entrada(c)
    assert all(m["confinado"] for m in e["muros"]) and e["t_n"] == {1: 120}
    sin = copy.deepcopy(p); sin["columnas"] = sin["columnas"][1:]
    assert not next(m for m in a_entrada(sin)["muros"] if m["id"] == "S1")["confinado"]
    for mala in (p, {**c, "muros": c["muros"][:-1]}):               # sin confirmar, o tocado después
        try:
            evaluar(mala); raise AssertionError("debió fallar")
        except ValueError:
            pass
    print("autoprueba de proyecto: OK")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        _autoprueba()
    else:
        ruta = Path(sys.argv[2])
        p = json.loads(ruta.read_text(encoding="utf-8"))
        errores, avisos = validar(p)
        for x in errores:
            print("✗", x)
        for x in avisos:
            print("aviso:", x)
        if sys.argv[1] == "confirmar" and not errores:
            arg = lambda k: sys.argv[sys.argv.index(k) + 1]
            ruta.write_text(json.dumps(confirmar(p, arg("--por"), arg("--fecha")), ensure_ascii=False, indent=1), encoding="utf-8")
            print("confirmado:", huella(p)[:12])
        print(f"{len(errores)} errores, {len(avisos)} avisos")
        sys.exit(1 if errores else 0)
