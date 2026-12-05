"""DXF → lectura del editor (nudos, muros, vanos), sin IA: todo sale de la geometría del archivo.

    leer(datos, capas=None, piso=1) -> {"lectura": {...}, "avisos": [...], "datos": {...}}

`lectura` tiene el formato de /api/leer (lo valida servidor.validar_lectura). Método:
1. líneas y polilíneas (también dentro de bloques) de las capas de muro, a metros;
2. dos caras paralelas separadas T_MIN..T_MAX que se traslapan = un tramo de muro (eje al medio, espesor = separación);
   si el dibujo no tiene caras dobles, cada línea se toma como eje;
3. tramos colineales con hueco ≤ UNE se unen (cruce con otro muro); un hueco hasta VANO_MAX con algo dibujado dentro
   es un vano (con arco = puerta; sin arco = ventana); un hueco vacío separa dos muros;
4. cada extremo se estira hasta el eje del muro perpendicular que lo recibe (esquinas y encuentros en T).
Solo muros a escuadra: los inclinados se omiten y se avisa. Es una transcripción: el usuario la confirma en el editor.

Autoprueba:  python -X utf8 app/lector_dxf.py
"""
import io
import re
from collections import Counter

UNIDADES = {1: ("pulgadas", 0.0254), 2: ("pies", 0.3048), 4: ("mm", 0.001), 5: ("cm", 0.01), 6: ("m", 1.0)}
MURO = re.compile(r"mur|wall|pared|mamp|ladr", re.I)
NO_MURO = re.compile(r"cot|dim|text|eje|axis|mueb|furn|hatch|achur|sanit|elec|defpoints|rotul|titul|puert|door|vent|win|escal", re.I)
T_MIN, T_MAX = 0.07, 0.40        # separación entre las dos caras de un muro, m
UNE, VANO_MAX = 0.45, 3.5        # hueco que se une / hueco máximo que puede ser un vano, m
MAX_ENTIDADES, MAX_MUROS = 200_000, 400


def _entidades(ents, capa="0", nivel=0):
    """(entidad, capa) de LINE y ARC, abriendo polilíneas y bloques; la capa 0 de un bloque hereda la del bloque."""
    for e in ents:
        k, c = e.dxftype(), e.dxf.get("layer", "0")
        c = capa if c == "0" else c
        if k in ("LINE", "ARC"):
            yield e, c
        elif k in ("LWPOLYLINE", "POLYLINE") or (k == "INSERT" and nivel < 3):
            try:
                yield from _entidades(e.virtual_entities(), c, nivel + 1)
            except Exception:                                   # bloque dañado: se salta
                continue


def _ejes(caras):
    """Caras (c, a, b) de una dirección → tramos de eje (c, a, b, t)."""
    caras, out = sorted(caras), []
    for i, (c1, a1, b1) in enumerate(caras):
        for c2, a2, b2 in caras[i + 1:]:
            t = c2 - c1
            if t > T_MAX:
                break
            a, b = max(a1, a2), min(b1, b2)
            if t >= T_MIN and b - a > t:                        # un traslapo más corto que el espesor son tapas, no muro
                out.append((round((c1 + c2) / 2, 2), a, b, t))
    return out


def _corridos(ejes):
    """Une tramos colineales: [[c, a, b, t, huecos]] con huecos = [(g0, g1)] de más de UNE."""
    out = []
    for c, a, b, t in sorted(ejes):
        u = out[-1] if out else None
        if u and c == u[0] and a - u[2] <= VANO_MAX:
            if a - u[2] > UNE:
                u[4].append((u[2], a))
            u[2], u[3] = max(u[2], b), max(u[3], t)
        else:
            out.append([c, a, b, t, []])
    return out


def leer(datos, capas=None, piso=1):
    from ezdxf import recover
    try:
        doc, _ = recover.read(io.BytesIO(datos))
        msp = doc.modelspace()
    except Exception:
        raise ValueError("el archivo no es un DXF que se pueda leer")
    lineas, arcos = [], []                                       # (capa, x1, y1, x2, y2) · (cx, cy)
    for n, (e, c) in enumerate(_entidades(msp)):
        if n > MAX_ENTIDADES:
            raise ValueError("el DXF tiene demasiadas entidades; envíe solo la planta")
        if e.dxftype() == "LINE":
            lineas.append((c, e.dxf.start.x, e.dxf.start.y, e.dxf.end.x, e.dxf.end.y))
        else:
            arcos.append((e.dxf.center.x, e.dxf.center.y))
    if not lineas:
        raise ValueError("el DXF no tiene líneas en el espacio modelo")
    avisos = []
    todas = sorted({l[0] for l in lineas})
    usa = [c for c in todas if c in capas] if capas else [c for c in todas if MURO.search(c)]
    if not usa:
        usa = [c for c in todas if not NO_MURO.search(c)] or todas
        avisos.append("El archivo no tiene una capa con nombre de muro: se tomaron como muros las líneas de las capas "
                      + ", ".join(usa[:8]) + ". Revise que no haya muebles o ejes dibujados como muros.")
    xs = [v for l in lineas if l[0] in usa for v in (l[1], l[3])]
    ys = [v for l in lineas if l[0] in usa for v in (l[2], l[4])]
    nombre, k = UNIDADES.get(doc.header.get("$INSUNITS", 0), (None, None))
    if k is None:                                                # sin unidades declaradas: por el tamaño del dibujo
        mayor = max(max(xs) - min(xs), max(ys) - min(ys))
        nombre, k = ("mm", 0.001) if mayor > 4000 else ("cm", 0.01) if mayor > 40 else ("m", 1.0)
        avisos.append(f"El archivo no dice sus unidades; por el tamaño del dibujo se tomaron como {nombre}. Verifique una medida.")
    x0, y0 = min(xs), min(ys)
    seg = {"h": [], "v": []}                                     # todas las capas, en metros: (c, a, b, capa)
    inclinados = 0
    for c, x1, y1, x2, y2 in lineas:
        x1, y1, x2, y2 = ((x1 - x0) * k, (y1 - y0) * k, (x2 - x0) * k, (y2 - y0) * k)
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        if dy <= 0.01 * dx and dx > 0:
            seg["h"].append(((y1 + y2) / 2, min(x1, x2), max(x1, x2), c))
        elif dx <= 0.01 * dy and dy > 0:
            seg["v"].append(((x1 + x2) / 2, min(y1, y2), max(y1, y2), c))
        elif c in usa and dx + dy > 0.3:
            inclinados += 1
    arcos = [((cx - x0) * k, (cy - y0) * k) for cx, cy in arcos]
    caras = {o: [s[:3] for s in seg[o] if s[3] in usa] for o in "hv"}
    ejes = {o: _ejes(caras[o]) for o in "hv"}
    if not ejes["h"] and not ejes["v"]:                          # dibujo de una sola línea por muro
        ejes = {o: [(round(c, 2), a, b, 0.0) for c, a, b in caras[o] if b - a >= 0.3] for o in "hv"}
        avisos.append("Los muros están dibujados con una sola línea: se tomó cada línea como el eje del muro y el grosor no se pudo medir.")

    def dibujado(o, c, t, g0, g1):
        """Qué hay dentro del hueco g0..g1 del muro: "puerta" (arco), "ventana" (alguna línea) o None."""
        m = t / 2 + 0.2
        if any(g0 - 0.2 <= (ax if o == "h" else ay) <= g1 + 0.2 and abs((ay if o == "h" else ax) - c) <= m for ax, ay in arcos):
            return "puerta"
        otro = "v" if o == "h" else "h"
        if any(abs(sc - c) <= t / 2 + 0.02 and a < g1 - 0.02 and b > g0 + 0.02 for sc, a, b, _ in seg[o]) or \
                any(g0 + 0.02 < sc < g1 - 0.02 and a < c + t / 2 and b > c - t / 2 for sc, a, b, _ in seg[otro]):
            return "ventana"
        return None

    muros = []                                                   # {o, c, a, b, t, vanos: [(g0, g1, tipo)]}
    for o in "hv":
        for c, a, b, t, huecos in _corridos(ejes[o]):
            m = {"o": o, "c": c, "a": a, "t": t, "vanos": []}
            for g0, g1 in huecos:
                tipo = dibujado(o, c, t, g0, g1)
                if tipo:
                    m["vanos"].append((g0, g1, tipo))
                else:                                            # hueco vacío: son dos muros
                    muros.append({**m, "b": g0})
                    m = {"o": o, "c": c, "a": g1, "t": t, "vanos": []}
            muros.append({**m, "b": b})
    if not muros:
        raise ValueError("no se encontraron muros a escuadra en el DXF")
    if len(muros) > MAX_MUROS:
        raise ValueError("el DXF tiene demasiados muros; envíe solo la planta de un piso o elija las capas de muro")
    for m in muros:                                              # extremos hasta el eje del muro perpendicular
        for e in "ab":
            for q in muros:
                tol = (m["t"] + q["t"]) / 2 + 0.05
                if q["o"] != m["o"] and abs(q["c"] - m[e]) <= tol and q["a"] - tol <= m["c"] <= q["b"] + tol:
                    m[e] = q["c"]
                    break
    mx = min(m["a"] if m["o"] == "h" else m["c"] for m in muros)
    my = min(m["a"] if m["o"] == "v" else m["c"] for m in muros)
    nudos, L = {}, {"nudos": [], "muros": [], "vanos": []}

    def nudo(x, y):
        p = (round(x - mx, 2), round(y - my, 2))
        if p not in nudos:
            nudos[p] = f"N{len(nudos) + 1}"
            L["nudos"].append({"id": nudos[p], "piso": piso, "x": p[0], "y": p[1]})
        return nudos[p]

    for i, m in enumerate(muros, 1):
        pa, pb = ((m["a"], m["c"]), (m["b"], m["c"])) if m["o"] == "h" else ((m["c"], m["a"]), (m["c"], m["b"]))
        L["muros"].append({"id": f"M{i}", "piso": piso, "a": nudo(*pa), "b": nudo(*pb), "origen": "cota"})
        for g0, g1, tipo in m["vanos"]:
            L["vanos"].append({"id": f"V{len(L['vanos']) + 1}", "muro": f"M{i}", "tipo": tipo, "d": round(g0 - m["a"], 2),
                               "w": round(g1 - g0, 2), "alto": None, "origen": "cota"})
    if len(nudos) > 999 or max(max(p) for p in nudos) > 100:
        raise ValueError("el dibujo mide más de 100 m o tiene demasiados puntos: revise las unidades o envíe solo la planta")
    if inclinados:
        avisos.append(f"Se omitieron {inclinados} línea(s) inclinada(s): este lector solo toma muros a escuadra. Dibújelos a mano si son muros.")
    if L["vanos"]:
        avisos.append("Puertas y ventanas: un hueco con arco se tomó como puerta y uno con líneas como ventana; el alto no está en la planta.")
    espesores = Counter(round(m["t"], 2) for m in muros if m["t"])
    return {"lectura": L, "avisos": avisos,
            "datos": {"unidades": nombre, "capas": usa, "espesores_m": dict(espesores), "inclinados_omitidos": inclinados}}


def demo():
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4                                  # mm
    m = doc.modelspace()
    lin = lambda a, b, capa="MUROS": m.add_line(a, b, dxfattribs={"layer": capa})
    # casa de 6 × 4 m, muros de 120 mm a doble línea, un muro interior, puerta abajo (con arco) y ventana arriba
    for a, b in [((0, 0), (1000, 0)), ((1900, 0), (6000, 0)), ((120, 120), (1000, 120)), ((1900, 120), (3000, 120)),
                 ((3120, 120), (5880, 120)), ((1000, 0), (1000, 120)), ((1900, 0), (1900, 120)),               # abajo y tapas de la puerta
                 ((0, 4000), (3500, 4000)), ((5000, 4000), (6000, 4000)), ((120, 3880), (3000, 3880)),
                 ((3120, 3880), (3500, 3880)), ((5000, 3880), (5880, 3880)), ((3500, 3880), (3500, 4000)), ((5000, 3880), (5000, 4000)),
                 ((0, 0), (0, 4000)), ((120, 120), (120, 3880)), ((6000, 0), (6000, 4000)), ((5880, 120), (5880, 3880)),
                 ((3000, 120), (3000, 3880)), ((3120, 120), (3120, 3880))]:
        lin(a, b)
    m.add_arc((1000, 120), 900, 0, 90, dxfattribs={"layer": "PUERTAS"})
    lin((3500, 3920), (5000, 3920), "VENTANAS")
    lin((0, -800), (6000, -800), "COTAS")
    s = io.StringIO()
    doc.write(s)
    r = leer(s.getvalue().encode())
    L, v = r["lectura"], {x["tipo"]: x for x in r["lectura"]["vanos"]}
    assert len(L["muros"]) == 5 and len(L["nudos"]) == 6, L
    assert max(n["x"] for n in L["nudos"]) == 5.88 and max(n["y"] for n in L["nudos"]) == 3.88
    assert (v["puerta"]["d"], v["puerta"]["w"]) == (0.94, 0.9) and (v["ventana"]["d"], v["ventana"]["w"]) == (3.44, 1.5), v
    assert r["datos"] == {"unidades": "mm", "capas": ["MUROS"], "espesores_m": {0.12: 5}, "inclinados_omitidos": 0}, r["datos"]
    # una sola línea por muro, sin unidades y con un inclinado
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 0                                  # ezdxf pone metros por defecto
    m = doc.modelspace()
    for a, b in [((0, 0), (600, 0)), ((600, 0), (600, 400)), ((600, 400), (0, 400)), ((0, 400), (0, 0)), ((0, 0), (600, 400))]:
        m.add_line(a, b)
    s = io.StringIO()
    doc.write(s)
    r = leer(s.getvalue().encode())
    assert len(r["lectura"]["muros"]) == 4 and len(r["lectura"]["nudos"]) == 4 and r["datos"]["unidades"] == "cm"
    assert r["datos"]["inclinados_omitidos"] == 1 and len(r["avisos"]) == 4
    try:
        leer(b"no es un dxf")
        raise AssertionError("un archivo que no es DXF debe fallar")
    except ValueError:
        pass
    print("lector_dxf: autoprueba OK")


if __name__ == "__main__":
    demo()
