"""Propuesta de muros para cubrir un faltante de longitud de muros en una dirección (formato `proyecto` v1).

Es un buscador geométrico, NO un chequeo: elige cambios posibles y nada más. Si el plano cambiado mejora o no lo dice
el motor al evaluarlo (app/servidor.py lo hace siempre antes de mostrar la propuesta). Sin pasaje normativo propio.

Acciones que propone, en este orden de preferencia:
  convertir  un muro divisorio (estructural: false) de esa dirección pasa a ser muro de carga
  nuevo      un tramo nuevo entre dos muros que lo cruzan o lo rematan, sin tapar puertas ni ventanas; en el 2.º piso
             solo encima de un muro de carga del 1.º. Primero sobre una línea donde ya hay extremos de muros
             (linea: existente); después a media distancia entre dos líneas separadas 2,40 m o más (linea: intermedia)
  cerrar_ventana   una ventana de un muro de carga de esa dirección se vuelve muro (último recurso)

Además, continuidad entre pisos (continuidad()): un tramo del 2.º piso que queda encima de una puerta o ventana del 1.º
no tiene muro debajo, y una columna al borde de una abertura de arriba que no cae sobre una de abajo no llega al motor.
  alinear_vano   la abertura del 2.º piso que pisa parte de una del 1.º sin cubrirla entera se ensancha hasta cubrirla
                 (decisión de Sergio, 2-dic-2026: si la de arriba ya cubre la de abajo, el muro de arriba se apoya en
                 muro; las otras salidas, achicar la de abajo o una viga, no se proponen). Desde el 5-dic, si la de
                 arriba sobresale menos de 0,50 m, se achica al ancho de la de abajo para que sus columnas bajen
Y (5-dic) aberturas() corrige E.3.4 en un mismo muro y divisorios() vuelve de carga los divisorios que pueden contar.
  abrir_arriba   si encima de una abertura del 1.º hay muro corrido, se abre arriba una ventana del mismo ancho

Cuidado con los espacios (decisión de Sergio, 1-dic-2026), sobre una malla de 10 cm de la planta:
  - un muro nuevo no puede partir en dos un espacio que hoy está comunicado: si lo haría, se propone más corto, dejando
    un paso de 1,00 m en uno de sus extremos; si ni así, no se propone
  - no se cierra la única ventana de un espacio
  - entre dos tramos nuevos del mismo tipo se prefiere el que NO parte el espacio de la entrada (el que tiene la puerta
    a la calle): suele ser la sala

BORRADOR sin casos independientes: la puerta no lo carga. ponytail: solo muros a escuadra (X o Y) y líneas que ya
existen en el dibujo; no mueve muros, no cierra ventanas, no sabe para qué se usa cada espacio (eso lo decide la persona).

Uso: python -I -X utf8 motor/propuesta_muros.py          # autoprueba
"""
import copy
import math

TOL = 0.05
MIN_NUEVO = 1.0          # m: tramos más cortos no se proponen
CAJA_ALINEADA = 0.15     # m: ejes paralelos a menos de esto (y a más de TOL) son un error de proyecto.validar
MIN_ENTRE = 4.8          # m: separación mínima entre dos líneas para proponer una intermedia (deja un cuarto de 2,40 m a cada lado)
ACHICA_MAX = 0.5        # m: si la abertura de arriba sobresale menos que esto de la de abajo, se achica (5-dic)
ORDEN = {("convertir", None): 0, ("nuevo", "existente"): 1, ("nuevo", "intermedia"): 2, ("cerrar_ventana", None): 3}


def _dir(m):
    return "X" if abs(m["y0"] - m["y1"]) <= TOL < abs(m["x0"] - m["x1"]) else \
        "Y" if abs(m["x0"] - m["x1"]) <= TOL < abs(m["y0"] - m["y1"]) else None


def _eje(m, d):
    return (m["y0"] + m["y1"]) / 2 if d == "X" else (m["x0"] + m["x1"]) / 2


def _iv(m, d):
    return tuple(sorted((m["x0"], m["x1"]) if d == "X" else (m["y0"], m["y1"])))


def _seg(d, eje, a, b):
    return {"x0": a, "y0": eje, "x1": b, "y1": eje} if d == "X" else {"x0": eje, "y0": a, "x1": eje, "y1": b}


def _cubierto(ivs, a, b):
    """Longitud de [a, b] cubierta por la unión de intervalos."""
    total, fin = 0.0, a
    for x, y in sorted(ivs):
        x, y = max(x, fin), min(y, b)
        if y > x:
            total, fin = total + y - x, y
    return total


def candidatos(p, piso, d):
    """Acciones posibles en ese piso y dirección, sin ordenar."""
    otro = "Y" if d == "X" else "X"
    ms = [m for m in p["muros"] if m["piso"] == piso and _dir(m)]
    par, perp = [m for m in ms if _dir(m) == d], [m for m in ms if _dir(m) == otro]
    vanos = [v for v in p.get("vanos", []) if v["piso"] == piso and _dir(v) == d]
    abajo = [m for m in p["muros"] if m["piso"] == piso - 1 and _dir(m) == d and m.get("estructural")]
    out = [{"tipo": "convertir", "id": m["id"], "piso": piso, "direccion": d, "L": round(_iv(m, d)[1] - _iv(m, d)[0], 3),
            **{k: m[k] for k in ("x0", "y0", "x1", "y1")}} for m in par if not m.get("estructural")]
    ejes = sorted({round(c, 2) for m in ms for c in ((m["y0"], m["y1"]) if d == "X" else (m["x0"], m["x1"]))})
    ejes = sorted(set(ejes) | {round(_eje(m, d), 2) for m in abajo})          # arriba también valen las líneas de los muros de abajo
    medias = [round((a + b) / 2, 2) for a, b in zip(ejes, ejes[1:]) if b - a >= MIN_ENTRE - 1e-9]
    # una línea a más de TOL y a menos del grueso (o de CAJA_ALINEADA) de un muro o vano paralelo del piso no sirve: un tramo
    # ahí se solapa con él o queda «casi alineado», y el plano deja de ser válido (proyecto.validar). Pasaba en Neiva: el
    # extremo de un muro en y = −0,08 creaba la línea −0,08 junto al muro de fachada en y = 0 (corregido 4-dic-2026).
    zona = max(_grosor(p, piso), CAJA_ALINEADA)
    lineas = [_eje(x, d) for x in par + vanos]
    vale = lambda e: not any(TOL < abs(e - c) < zona for c in lineas)
    ejes, medias = [e for e in ejes if vale(e)], [e for e in medias if vale(e)]
    out += [{"tipo": "cerrar_ventana", "id": v["id"], "piso": piso, "direccion": d, "L": round(_iv(v, d)[1] - _iv(v, d)[0], 3),
             **{k: v[k] for k in ("x0", "y0", "x1", "y1")}} for v in vanos if v.get("tipo") == "ventana"
            and any(m.get("estructural") and abs(_eje(m, d) - _eje(v, d)) <= TOL for m in par)]
    for eje in ejes + medias:
        en_linea = [x for x in par + vanos if abs(_eje(x, d) - eje) <= TOL]
        ocupado = [_iv(x, d) for x in en_linea]
        cortes = {round(c, 3) for x in en_linea if x in par for c in _iv(x, d)}
        cortes |= {round(_eje(m, otro), 3) for m in perp if _iv(m, otro)[0] - TOL <= eje <= _iv(m, otro)[1] + TOL}
        apoyo = [_iv(m, d) for m in abajo if abs(_eje(m, d) - eje) <= TOL]
        cortes = sorted(cortes | {round(c, 3) for iv in apoyo for c in iv})      # arriba, un tramo puede acabar donde acaba su apoyo
        for a, b in zip(cortes, cortes[1:]):
            if b - a < MIN_NUEVO or _cubierto(ocupado, a, b) > TOL:
                continue
            if piso > 1 and _cubierto(apoyo, a, b) < 0.95 * (b - a):
                continue                                    # un muro nuevo arriba sin muro de carga debajo no contaría
            out.append({"tipo": "nuevo", "linea": "existente" if eje in ejes else "intermedia", "piso": piso, "direccion": d,
                        "L": round(b - a, 3), **_seg(d, eje, a, b)})
    return out


def _grosor(p, piso):
    """Espesor del muro del piso (m) si el proyecto lo trae; si no, 0."""
    try:
        return float((p.get("niveles") or {})[str(piso)]["t"])
    except (KeyError, TypeError, ValueError):
        return 0.0


def _desbalance(p, piso, d, extra):
    """Qué tan lejos queda el «centro» de los muros de carga de esa dirección del centro de la planta (0 = centrado)."""
    otro = "Y" if d == "X" else "X"
    todos = [m for m in p["muros"] if m["piso"] == piso and _dir(m)]
    cs = [c for m in todos for c in ((m["y0"], m["y1"]) if d == "X" else (m["x0"], m["x1"]))]
    lado = max(cs) - min(cs)
    ms = [m for m in todos if _dir(m) == d and m.get("estructural")] + extra
    largo = sum(_iv(m, d)[1] - _iv(m, d)[0] for m in ms)
    if not largo or not lado:
        return 0.0
    centro = sum((_iv(m, d)[1] - _iv(m, d)[0]) * _eje(m, d) for m in ms) / largo
    return abs(centro - (max(cs) + min(cs)) / 2) / lado


def _pon(x, d, a, b):
    k = ("x0", "x1") if d == "X" else ("y0", "y1")
    x[k[0]], x[k[1]] = a, b


def continuidad(p):
    """Aberturas del 2.º piso que conviene alinear con las del 1.º. No calcula nada: el motor dirá qué cambia."""
    out = []
    for d in ("X", "Y"):
        vs = [v for v in p.get("vanos", []) if _dir(v) == d]
        arriba = [m for m in p["muros"] if m["piso"] == 2 and _dir(m) == d and m.get("estructural")]
        usados = set()
        for b in sorted((v for v in vs if v["piso"] == 1), key=lambda v: (_eje(v, d), _iv(v, d))):
            eje, (b0, b1) = _eje(b, d), _iv(b, d)
            linea = [m for m in arriba if abs(_eje(m, d) - eje) <= TOL]
            pisa = lambda a: min(_iv(a, d)[1], b1) - max(_iv(a, d)[0], b0)
            altos = [a for a in vs if a["piso"] == 2 and a["id"] not in usados and abs(_eje(a, d) - eje) <= TOL and pisa(a) > TOL]
            base = {"sobre": b["id"], "vano": b.get("tipo", "ventana"), "piso": 2, "direccion": d, "L": round(b1 - b0, 3), **_seg(d, eje, b0, b1)}
            if altos:
                a = max(altos, key=pisa)
                usados.add(a["id"])
                a0, a1 = _iv(a, d)
                if _cubierto([_iv(x, d) for x in altos], b0, b1) >= b1 - b0 - TOL:
                    # arriba cubre toda la abertura de abajo: el muro se apoya en muro. Pero si sobresale poco por un lado,
                    # las columnas de sus bordes caen junto a las de abajo sin coincidir (más de 5 cm) y no llegan al motor:
                    # esos muros del 2.º piso no cuentan. Se achica la de arriba al ancho de la de abajo (pedido de Sergio,
                    # 5-dic-2026: «hacer un vano más corto para que las columnas continúen abajo»).
                    if len(altos) == 1 and (TOL < b0 - a0 < ACHICA_MAX or TOL < a1 - b1 < ACHICA_MAX) \
                            and b0 - a0 < ACHICA_MAX + TOL and a1 - b1 < ACHICA_MAX + TOL and b1 - b0 >= 0.5:
                        out.append({"tipo": "alinear_vano", "id": a["id"], "antes": [a0, a1], **base, **_seg(d, eje, b0, b1),
                                    "texto": f"Achicar la {'puerta' if a.get('tipo') == 'puerta' else 'ventana'} {a['id']} del piso 2 "
                                             f"de {a1 - a0:.2f} a {b1 - b0:.2f} m, justo encima de la abertura del piso 1: así las "
                                             "columnas de sus bordes continúan hasta la cimentación y los muros de arriba cuentan".replace(".", ",", 2)})
                    continue
                n0, n1 = min(a0, b0), max(a1, b1)              # se ensancha hasta cubrir la de abajo
                izq = next((m for m in linea if abs(_iv(m, d)[1] - a0) <= TOL), None)
                der = next((m for m in linea if abs(_iv(m, d)[0] - a1) <= TOL), None)
                if (izq and n0 - _iv(izq, d)[0] < 0.1) or (der and _iv(der, d)[1] - n1 < 0.1):
                    continue                                   # no cabe sin comerse un tramo entero
                out.append({"tipo": "alinear_vano", "id": a["id"], "antes": [a0, a1], **base, "L": round(n1 - n0, 3), **_seg(d, eje, n0, n1)})
            elif any(_iv(m, d)[0] <= b0 - 0.1 + 1e-9 and _iv(m, d)[1] >= b1 + 0.1 - 1e-9 for m in linea):
                out.append({"tipo": "abrir_arriba", **base})
    return out


# ---------------------------------------------------------------- aberturas E.3.4 y divisorios (pedido de Sergio, 5-dic-2026)
# Hallazgos que «Mejorar» dejaba sueltos porque el programa solo buscaba muros. Ajustes mínimos, en este orden:
#   - dos aberturas del mismo muro demasiado juntas: se corre una (si hay sitio); si no, se achica la ventana
#   - aberturas que suman la mitad o más del muro: se achican las ventanas, centradas, hasta un 5 % por debajo
#   - abertura pegada a la esquina: se corre hacia dentro para dejar 0,30 m de muro (si no cabe, se achica)
# No toca aberturas que tienen otra encima o debajo (romperían la continuidad entre pisos). Cifras de la regla:
# NSR-10 E.3.4.1-E.3.4.3 (las mismas de chequeos_co.co_aberturas); los márgenes (0,55 m, 5 %, 0,30 m) son de la app.
SEP_OBJ, MARGEN_MITAD, ESQUINA, VENTANA_MIN = 0.55, 0.05, 0.30, 0.60


def _cadenas_vanos(p, piso, d):
    """[{eje, a, b, vanos}] por línea continua de muros y vanos del piso en la dirección d."""
    vanos = [v for v in p.get("vanos", []) if v["piso"] == piso and _dir(v) == d]
    ids = {v["id"] for v in vanos}
    piezas = [m for m in p["muros"] if m["piso"] == piso and _dir(m) == d] + vanos
    out = []
    for x in sorted(piezas, key=lambda x: (round(_eje(x, d), 2), _iv(x, d))):
        e, (a, b) = _eje(x, d), _iv(x, d)
        es_vano = x["id"] in ids and x in vanos
        g = out[-1] if out else None
        if g and abs(g["eje"] - e) <= TOL and a <= g["b"] + TOL:
            g["b"] = max(g["b"], b)
            g["vanos"] += [x] * es_vano
        else:
            out.append({"eje": e, "a": a, "b": b, "vanos": [x] * es_vano})
    return out


def aberturas(p):
    """Ajustes de puertas y ventanas para E.3.4 (ver arriba). Devuelve acciones alinear_vano (sobre: None)."""
    out = []
    for piso in sorted({m["piso"] for m in p["muros"]}):
        for d in ("X", "Y"):
            otros = [v for v in p.get("vanos", []) if v["piso"] != piso and _dir(v) == d]
            for g in _cadenas_vanos(p, piso, d):
                vs = sorted(g["vanos"], key=lambda v: _iv(v, d))
                if not vs:
                    continue
                iv = {v["id"]: list(_iv(v, d)) for v in vs}
                fijo = {v["id"] for v in vs if any(abs(_eje(o, d) - g["eje"]) <= TOL
                                                    and min(_iv(o, d)[1], iv[v["id"]][1]) - max(_iv(o, d)[0], iv[v["id"]][0]) > TOL for o in otros)}
                libre = lambda v: v["id"] not in fijo
                ventana = lambda v: v.get("tipo") != "puerta" and libre(v)
                # esquina: el borde del vano en el extremo de la línea
                for i, v in enumerate(vs):
                    a, b = iv[v["id"]]
                    if not libre(v):
                        continue
                    if a - g["a"] <= TOL:
                        tope = (iv[vs[i + 1]["id"]][0] - SEP_OBJ) if i + 1 < len(vs) else g["b"] - ESQUINA
                        corre = g["a"] + ESQUINA - a
                        if b + corre <= tope + 1e-9:
                            iv[v["id"]] = [a + corre, b + corre]
                        elif ventana(v) and b - (g["a"] + ESQUINA) >= VENTANA_MIN:
                            iv[v["id"]] = [g["a"] + ESQUINA, b]
                    a, b = iv[v["id"]]
                    if g["b"] - b <= TOL:
                        tope = (iv[vs[i - 1]["id"]][1] + SEP_OBJ) if i else g["a"] + ESQUINA
                        corre = b - (g["b"] - ESQUINA)
                        if a - corre >= tope - 1e-9:
                            iv[v["id"]] = [a - corre, b - corre]
                        elif ventana(v) and (g["b"] - ESQUINA) - a >= VENTANA_MIN:
                            iv[v["id"]] = [a, g["b"] - ESQUINA]
                # separación entre vecinos: > 0,50 y ≥ la mitad de la menor dimensión del mayor de los dos
                for i in range(len(vs) - 1):
                    v0, v1 = vs[i], vs[i + 1]
                    (a0, b0), (a1, b1) = iv[v0["id"]], iv[v1["id"]]
                    menor = max(min(b0 - a0, float(v0.get("alto") or 2.1)), min(b1 - a1, float(v1.get("alto") or 2.1)))
                    falta = max(SEP_OBJ, menor / 2 + 0.01) - (a1 - b0)
                    if falta <= 0:
                        continue
                    sig = iv[vs[i + 2]["id"]][0] - SEP_OBJ if i + 2 < len(vs) else g["b"] - ESQUINA
                    ant = iv[vs[i - 1]["id"]][1] + SEP_OBJ if i else g["a"] + ESQUINA
                    if libre(v1) and b1 + falta <= sig + 1e-9:
                        iv[v1["id"]] = [a1 + falta, b1 + falta]
                    elif libre(v0) and a0 - falta >= ant - 1e-9:
                        iv[v0["id"]] = [a0 - falta, b0 - falta]
                    else:
                        w = max((x for x in (v0, v1) if ventana(x)), key=lambda x: iv[x["id"]][1] - iv[x["id"]][0], default=None)
                        if w is not None and iv[w["id"]][1] - iv[w["id"]][0] - falta >= VENTANA_MIN:
                            iv[w["id"]] = [iv[w["id"]][0] + (falta if w is v1 else 0), iv[w["id"]][1] - (falta if w is v0 else 0)]
                # mitad: Σ anchos < L / 2
                L = g["b"] - g["a"]
                sobra = sum(b - a for a, b in iv.values()) - L / 2 * (1 - MARGEN_MITAD)
                vent = [v for v in vs if ventana(v)]
                holgura = sum(max(0, iv[v["id"]][1] - iv[v["id"]][0] - VENTANA_MIN) for v in vent)
                if sobra > 0 and holgura >= sobra:
                    for v in vent:
                        a, b = iv[v["id"]]
                        quita = sobra * max(0, b - a - VENTANA_MIN) / holgura
                        iv[v["id"]] = [a + quita / 2, b - quita / 2]
                for v in vs:
                    a, b = (round(x, 2) for x in iv[v["id"]])
                    a0, b0 = _iv(v, d)
                    if abs(a - a0) > 0.005 or abs(b - b0) > 0.005:
                        tipo = "puerta" if v.get("tipo") == "puerta" else "ventana"
                        que = "Correr" if abs((b - a) - (b0 - a0)) <= 0.005 else "Achicar"
                        out.append({"tipo": "alinear_vano", "id": v["id"], "antes": [a0, b0], "sobre": None, "vano": tipo,
                                    "piso": piso, "direccion": d, "L": round(b - a, 3), **_seg(d, g["eje"], a, b),
                                    "texto": f"{que} la {tipo} {v['id']} del piso {piso}" + (f" a {b - a:.2f} m".replace(".", ",") if que == "Achicar" else "")
                                             + ": así las aberturas de ese muro quedan separadas, lejos de la esquina y por debajo de la mitad de su largo (E.3.4)"})
    return out


def divisorios(p):
    """Muros divisorios que pueden volverse de carga para que cuenten (pedido de Sergio, 5-dic-2026: «que todos los muros
    sean partícipes si es posible»): en el 1.er piso todos; en el 2.º solo si van enteros sobre un muro de carga del 1.º."""
    out = []
    for m in p["muros"]:
        d = _dir(m)
        if m.get("estructural") or not d:
            continue
        if m["piso"] == 2:
            abajo = [_iv(o, d) for o in p["muros"] if o["piso"] == 1 and o.get("estructural") and _dir(o) == d and abs(_eje(o, d) - _eje(m, d)) <= TOL]
            a, b = _iv(m, d)
            if _cubierto(abajo, a, b) < b - a - TOL:
                continue
        a, b = _iv(m, d)
        out.append({"tipo": "convertir", "id": m["id"], "piso": m["piso"], "direccion": d, "L": round(b - a, 3), **_seg(d, _eje(m, d), a, b)})
    return out


PASO = 1.0               # m: paso libre que se deja cuando el muro nuevo cerraría un espacio
MALLA = 0.1              # m


def _zonas(p, piso, caja, puertas_cerradas=False, excluir=frozenset()):
    """Etiqueta de zona de cada celda de la malla: dos celdas tienen la misma si se puede ir de una a otra sin cruzar un
    muro ni una ventana (ni una puerta, si puertas_cerradas), sin pisar las celdas de `excluir`. Devuelve (etiquetas {(i, j): n}, función celda(x, y)).
    ponytail: muros sin grosor y a escuadra; el origen va corrido 13,7 mm para que ningún muro caiga sobre un centro."""
    x0, y0, nx, ny = caja
    barrera = [m for m in p["muros"] if m["piso"] == piso and _dir(m)]
    barrera += [v for v in p.get("vanos", []) if v["piso"] == piso and _dir(v) and (puertas_cerradas or v.get("tipo") != "puerta")]
    corta = {"X": set(), "Y": set()}          # corta["X"]: (i, j) = no se pasa de la celda (i, j) a la (i, j + 1)
    for b in barrera:
        d = _dir(b)
        o0, e0 = (x0, y0) if d == "X" else (y0, x0)
        a, c = _iv(b, d)
        k = math.floor((_eje(b, d) - e0) / MALLA - 0.5)             # entre los centros k y k + 1
        for i in range(math.ceil((a - o0) / MALLA - 0.5), math.floor((c - o0) / MALLA - 0.5) + 1):
            corta[d].add((i, k))
    n, zona = (nx, ny), {}
    for semilla in ((i, j) for i in range(nx) for j in range(ny)):
        if semilla in zona or semilla in excluir:
            continue
        zona[semilla], pila = len(zona), [semilla]
        while pila:
            i, j = pila.pop()
            for i2, j2, libre in ((i + 1, j, (j, i) not in corta["Y"]), (i - 1, j, (j, i - 1) not in corta["Y"]),
                                  (i, j + 1, (i, j) not in corta["X"]), (i, j - 1, (i, j - 1) not in corta["X"])):
                if libre and 0 <= i2 < n[0] and 0 <= j2 < n[1] and (i2, j2) not in zona and (i2, j2) not in excluir:
                    zona[i2, j2] = zona[i, j]
                    pila.append((i2, j2))
    return zona, lambda x, y: (int((x - x0) / MALLA), int((y - y0) / MALLA))


def _caja(p, piso):
    cs = [(m["x0"], m["y0"], m["x1"], m["y1"]) for m in p["muros"] if m["piso"] == piso]
    xa, ya = min(min(c[0], c[2]) for c in cs) - 0.5137, min(min(c[1], c[3]) for c in cs) - 0.5137
    return xa, ya, int((max(max(c[0], c[2]) for c in cs) + 0.5 - xa) / MALLA) + 1, int((max(max(c[1], c[3]) for c in cs) + 0.5 - ya) / MALLA) + 1


def parte_espacio(p, q, piso):
    """¿El plano q (p con un cambio) deja incomunicadas dos partes que en p estaban comunicadas en ese piso?"""
    caja = _caja(p, piso)
    antes, despues = _zonas(p, piso, caja)[0], _zonas(q, piso, caja)[0]
    visto = {}
    return any(visto.setdefault(antes[k], despues[k]) != despues[k] for k in antes)


def _unica_ventana(p, v):
    """¿Esa ventana es la única de alguno de los espacios (cuartos, con las puertas cerradas) que dan a ella?"""
    piso, d = v["piso"], _dir(v)
    caja = _caja(p, piso)
    zona, celda = _zonas(p, piso, caja, puertas_cerradas=True)
    lados = lambda w: {zona.get(celda(*((sum(_iv(w, _dir(w))) / 2, _eje(w, _dir(w)) + s) if _dir(w) == "X" else
                                         (_eje(w, _dir(w)) + s, sum(_iv(w, _dir(w))) / 2)))) for s in (-0.15, 0.15)} - {None}
    afuera = zona[0, 0]
    otras = [lados(w) for w in p.get("vanos", []) if w["piso"] == piso and w.get("tipo") == "ventana" and _dir(w) and w is not v]
    return any(z != afuera and not any(z in o for o in otras) for z in lados(v))


def _en_entrada(p, c):
    """¿El tramo nuevo cae dentro de un espacio que tiene puerta al exterior?"""
    piso, lado = c["piso"], lambda w, s: ((sum(_iv(w, _dir(w))) / 2, _eje(w, _dir(w)) + s) if _dir(w) == "X" else (_eje(w, _dir(w)) + s, sum(_iv(w, _dir(w))) / 2))
    zona, celda = _zonas(p, piso, _caja(p, piso), puertas_cerradas=True)
    afuera, entrada = zona[0, 0], set()
    for w in p.get("vanos", []):
        if w["piso"] == piso and w.get("tipo") == "puerta" and _dir(w):
            z = {zona.get(celda(*lado(w, s))) for s in (-0.15, 0.15)}
            if afuera in z:
                entrada |= z - {afuera, None}
    return bool({zona.get(celda(*lado(c, s))) for s in (-0.15, 0.15)} & entrada)


def _cuidando(p, c):
    """El candidato tal cual, una variante que respeta los espacios, o None si no hay forma."""
    if c["tipo"] == "nuevo" and c.get("linea") == "intermedia" and "entrada" not in c:
        c = {**c, "entrada": _en_entrada(p, c)}
    if c["tipo"] == "cerrar_ventana":
        return None if _unica_ventana(p, next(v for v in p["vanos"] if v["id"] == c["id"])) else c
    if c["tipo"] != "nuevo" or not arquitectura(p, aplicar(p, [c])):
        return c
    d, eje, (a, b) = c["direccion"], _eje(c, c["direccion"]), _iv(c, c["direccion"])
    for a2, b2 in ((a, b - PASO), (a + PASO, b)):                   # deja el paso en un extremo
        if b2 - a2 >= MIN_NUEVO - 1e-9:
            v = {**c, **_seg(d, eje, a2, b2), "L": round(b2 - a2, 3), "paso": PASO}
            if not arquitectura(p, aplicar(p, [v])):
                return v
    return None


# ---------------------------------------------------------------- reglas básicas de arquitectura
# Supuestos de la app (Claude, 2-dic-2026, pedido de Sergio: «debe existir acceso a todos los espacios»), no son norma.
PASO_MIN = 0.80          # m: paso libre más angosto que puede dejar un muro nuevo entre su extremo y otro muro
FRENTE_PUERTA = 0.90     # m libres delante de una puerta
PORTON, FONDO_PORTON = 2.2, 5.0     # una puerta de 2,20 m o más es un portón (cochera): 5 m libres de fondo delante
ANCHO_MIN = 0.90         # m: franja más angosta que puede quedar entre un muro nuevo y otro paralelo
PASILLO, CUARTO = 1.20, 2.40   # m: entre un muro nuevo y otro paralelo queda un pasillo (0,90–1,20) o un cuarto (2,40 o más)


def _lados(w, zona, celda):
    d = _dir(w)
    pto = lambda s: (sum(_iv(w, d)) / 2, _eje(w, d) + s) if d == "X" else (_eje(w, d) + s, sum(_iv(w, d)) / 2)
    return {zona.get(celda(*pto(s))) for s in (-0.15, 0.15)} - {None}


def _sin_luz(p, piso, caja):
    """Cuartos (puertas cerradas) sin ventana ni puerta al exterior."""
    zona, celda = _zonas(p, piso, caja, puertas_cerradas=True)
    fuera = zona[0, 0]
    luz = set()
    for w in p.get("vanos", []):
        if w["piso"] == piso and _dir(w):
            z = _lados(w, zona, celda)
            if w.get("tipo") == "ventana" or fuera in z:
                luz |= z
    return len(set(zona.values()) - luz - {fuera})


def _hueco(q, c, piso):
    """Pasos que deja el muro c en sus extremos libres: distancia hasta el primer muro en su misma línea (o None)."""
    d, eje, (a, b) = c["direccion"] if "direccion" in c else _dir(c), _eje(c, _dir(c)), _iv(c, _dir(c))
    out = []
    for t, s in ((a, -1), (b, 1)):
        cerca = []
        for m in q["muros"]:
            dm = _dir(m)
            if m is c or m["piso"] != piso or not dm:
                continue
            if dm != d and _iv(m, dm)[0] - TOL <= eje <= _iv(m, dm)[1] + TOL:
                cerca.append((_eje(m, dm) - t) * s)
            elif dm == d and abs(_eje(m, d) - eje) <= TOL:
                m0, m1 = _iv(m, d)
                cerca.append((m0 - t) if s > 0 else (t - m1))
        cerca = [g for g in cerca if g > -TOL]
        out.append(min(cerca) if cerca else None)
    return out


def _portones(q):
    """Puertas de 2,20 m o más del piso 1 en el frente. La app no sabe dónde está la calle: supone que el frente es la
    fachada (lado del rectángulo de los muros del piso 1) con más puertas. Una abertura ancha a un patio no es portón."""
    m1 = [m for m in q["muros"] if m["piso"] == 1]
    if not m1:
        return set()
    xs, ys = [c for m in m1 for c in (m["x0"], m["x1"])], [c for m in m1 for c in (m["y0"], m["y1"])]
    lados = [("X", min(ys)), ("X", max(ys)), ("Y", min(xs)), ("Y", max(xs))]
    pu = [v for v in q.get("vanos", []) if v["piso"] == 1 and v.get("tipo") == "puerta" and _dir(v)]
    en = {l: [v for v in pu if _dir(v) == l[0] and abs(_eje(v, l[0]) - l[1]) <= TOL] for l in lados}
    n = max(len(vs) for vs in en.values())
    frente = [vs for vs in en.values() if len(vs) == n] if n else []
    return {v["id"] for vs in (frente if len(frente) == 1 else []) for v in vs if _iv(v, _dir(v))[1] - _iv(v, _dir(v))[0] >= PORTON - 1e-9}


def _rect(r, d):
    """(rango perpendicular, rango a lo largo) del rectángulo r para un muro en dirección d."""
    xs, ys = sorted((r["x0"], r["x1"])), sorted((r["y0"], r["y1"]))
    return (ys, xs) if d == "X" else (xs, ys)


def arquitectura(p, q):
    """Reglas básicas de arquitectura que el plano q (p con cambios) no debe romper. Devuelve los problemas en palabras:
      acceso      ningún espacio queda sin paso desde el resto de la casa por dentro (ir por fuera no cuenta)
      luz         no aparece un cuarto sin ventana ni puerta al exterior
      paso        un muro nuevo no deja un paso de menos de 0,80 m en su extremo
      puertas     un muro nuevo no queda a menos de 0,90 m delante de una puerta o ventana ni a menos de 5 m delante de un
                  portón (puerta de 2,20 m o más en el frente: la fachada con más puertas), ni llega al medio de una puerta o ventana
      franja      un muro nuevo que corre 2,40 m o más junto a otro paralelo deja con él un pasillo (0,90–1,20 m) o un
                  cuarto (2,40 m o más), nada en medio (si corren juntos menos, queda un nicho o un baño, y vale);
                  no cuenta si entre ambos está la escalera
      escalera    un muro nuevo no atraviesa el rectángulo de una escalera (q["escaleras"], en los dos pisos); en su borde sí puede ir
    Solo cuenta lo que empeora respecto de p."""
    out = []
    for piso in sorted({m["piso"] for m in p["muros"]}):
        caja = _caja(p, piso)
        cerr = _zonas(p, piso, caja, puertas_cerradas=True)[0]
        fuera = frozenset(k for k, z in cerr.items() if z == cerr[0, 0])
        # se cuentan las partes de la casa sin comunicación por dentro: al correr un muro, celdas cambian de cuarto sin
        # que se aísle nada (5-dic), así que no se sigue celda por celda
        antes, despues = _zonas(p, piso, caja, excluir=fuera)[0], _zonas(q, piso, caja, excluir=fuera)[0]
        if len(set(despues.values())) > len(set(antes.values())):
            out.append(f"piso {piso}: deja un espacio al que solo se llega por fuera de la casa")
        if _sin_luz(q, piso, caja) > _sin_luz(p, piso, caja):
            out.append(f"piso {piso}: deja un cuarto sin ventana ni puerta al exterior")
    ejes0, portones = {m["id"]: (_dir(m), _dir(m) and round(_eje(m, _dir(m)), 3)) for m in p["muros"]}, _portones(q)
    # un muro nuevo, o uno que cambió de eje (mover_muro), se revisa entero; los que solo se estiran, no
    for c in (m for m in q["muros"] if _dir(m) and ejes0.get(m["id"]) != (_dir(m), round(_eje(m, _dir(m)), 3))):
        d, piso, eje, (a, b) = _dir(c), c["piso"], _eje(c, _dir(c)), _iv(c, _dir(c))
        escaleras = [_rect(r, d) for r in q.get("escaleras", [])]
        if any(e0 + TOL < eje < e1 - TOL and min(b, l1) - max(a, l0) > TOL for (e0, e1), (l0, l1) in escaleras):
            out.append(f"piso {piso}: un muro nuevo atraviesa la escalera")
        if any(g is not None and TOL < g < PASO_MIN - 1e-9 for g in _hueco(q, c, piso)):
            out.append(f"piso {piso}: un muro nuevo deja un paso de menos de {PASO_MIN:.2f} m".replace(".", ","))
        for v in q.get("vanos", []):
            dv = _dir(v)
            if v["piso"] != piso or not dv:
                continue
            v0, v1 = _iv(v, dv)
            nombre = "la puerta" if v.get("tipo") == "puerta" else "la ventana"
            if dv == d and min(b, v1) - max(a, v0) > TOL:
                lim, que = (FONDO_PORTON, "un portón") if v["id"] in portones else                     (FRENTE_PUERTA, "una puerta" if v.get("tipo") == "puerta" else "una ventana")
                if TOL < abs(eje - _eje(v, d)) < lim - 1e-9:
                    out.append(f"piso {piso}: un muro nuevo queda delante de {que} ({v['id']})")
            elif dv != d and any(abs(t - _eje(v, dv)) <= TOL for t in (a, b)) and v0 + TOL < eje < v1 - TOL:
                out.append(f"piso {piso}: un muro nuevo llega al medio de {nombre} {v['id']}")
        for m in q["muros"]:
            if m is not c and m["piso"] == piso and _dir(m) == d and min(b, _iv(m, d)[1]) - max(a, _iv(m, d)[0]) >= CUARTO - 1e-9 \
                    and (TOL < abs(eje - _eje(m, d)) < ANCHO_MIN - 1e-9 or PASILLO + 1e-9 < abs(eje - _eje(m, d)) < CUARTO - 1e-9) \
                    and not any(min(e1, max(eje, _eje(m, d))) - max(e0, min(eje, _eje(m, d))) > 0.3 and min(b, l1) - max(a, l0) > 0.3
                                for (e0, e1), (l0, l1) in escaleras):
                out.append(f"piso {piso}: un muro nuevo deja con el muro {m['id']} un espacio de {abs(eje - _eje(m, d)):.2f}".replace(".", ",")
                           + " m de ancho, que no sirve de pasillo ni de cuarto")
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- redistribuir (5-dic-2026, pedido de Sergio)
MOVER_MAX = 1.5          # m: lo más que se corre un muro (supuesto de la app)
PIERDE_MAX = 0.25        # fracción de área que puede perder un espacio al redistribuir (supuesto de la app)


def exteriores(p, piso):
    """Ids de los muros de la fachada (en el borde de la planta de ese piso): no se mueven."""
    ms = [m for m in p["muros"] if m["piso"] == piso and _dir(m)]
    xs, ys = [v for m in ms for v in (m["x0"], m["x1"])], [v for m in ms for v in (m["y0"], m["y1"])]
    borde = {"X": (min(ys), max(ys)), "Y": (min(xs), max(xs))}
    return {m["id"] for m in ms if any(abs(_eje(m, _dir(m)) - e) <= TOL for e in borde[_dir(m)])}


def linea_de(p, m):
    """Muros de la misma línea que m (mismo piso y eje, unidos por sus extremos): se mueven juntos, como en el editor."""
    d, e = _dir(m), _eje(m, _dir(m))
    pts = lambda r: {(round(r["x0"], 3), round(r["y0"], 3)), (round(r["x1"], 3), round(r["y1"], 3))}
    # las puertas y ventanas de la línea la unen: en el proyecto un muro con un vano va en dos tramos
    items = [("m", o) for o in p["muros"]] + [("v", o) for o in p.get("vanos", [])]
    fila, cola = {("m", m["id"]): m}, [m]
    while cola:
        r = cola.pop()
        for t, o in items:
            if (t, o["id"]) not in fila and o["piso"] == m["piso"] and _dir(o) == d and abs(_eje(o, d) - e) <= 0.011 and pts(o) & pts(r):
                fila[t, o["id"]] = o
                cola.append(o)
    return [o for (t, _), o in fila.items() if t == "m"]


def _mover(q, a):
    """Corre la línea del muro a["id"] a su eje nuevo a["eje"] (perpendicular a sí misma). Los muros que llegan a sus
    extremos se estiran o acortan; sus puertas, ventanas y columnas van con ella; también las vigas y paños del
    proyecto que estaban sobre esa línea (cimentación en el piso 1, losa sobre ese piso)."""
    m = next(r for r in q["muros"] if r["id"] == a["id"])
    d, piso = _dir(m), m["piso"]
    e0, de = _eje(m, d), a["eje"] - _eje(m, d)
    fila = linea_de(q, m)
    l0, l1 = min(_iv(r, d)[0] for r in fila), max(_iv(r, d)[1] for r in fila)
    pts = {(round(r[f"x{i}"], 3), round(r[f"y{i}"], 3)) for r in fila for i in (0, 1)}
    k = "y" if d == "X" else "x"
    en_linea = lambda o, dd: dd == d and abs(_eje(o, d) - e0) <= 0.011 and _iv(o, d)[0] >= l0 - TOL and _iv(o, d)[1] <= l1 + TOL

    def extremos(o):                                   # los extremos que estaban en la línea se corren con ella
        for i in (0, 1):
            if (round(o[f"x{i}"], 3), round(o[f"y{i}"], 3)) in pts or en_linea(o, _dir(o)):
                o[f"{k}{i}"] = round(o[f"{k}{i}"] + de, 3)
    for o in q["muros"]:
        if o["piso"] == piso:
            extremos(o)
    for v in q.get("vanos", []):
        if v["piso"] == piso and en_linea(v, _dir(v)):
            for i in (0, 1):
                v[f"{k}{i}"] = round(v[f"{k}{i}"] + de, 3)
    for c in q.get("columnas", []):
        if c["piso"] == piso and ((round(c["x"], 3), round(c["y"], 3)) in pts or
                                  (abs((c["y"] if d == "X" else c["x"]) - e0) <= 0.011 and l0 - TOL <= (c["x"] if d == "X" else c["y"]) <= l1 + TOL)):
            c[k] = round(c[k] + de, 3)
    vigas = (q.get("vigas_cimentacion") or []) if piso == 1 else []
    vigas = vigas + list((q.get("vigas") or {}).get(str(piso), []))
    for v in vigas:
        extremos(v)
    for r in (q.get("panos") or {}).get(str(piso), []):        # paños [x0, y0, x1, y1]
        lo, hi = (r[0], r[2]) if d == "X" else (r[1], r[3])
        if min(hi, l1) - max(lo, l0) > TOL:
            for i in ((1, 3) if d == "X" else (0, 2)):
                if abs(r[i] - e0) <= 0.011:
                    r[i] = round(r[i] + de, 3)


def espacios(p, piso):
    """Espacios del piso (puertas cerradas, sin lo de fuera), a ejes y sobre la malla de 10 cm: id, área, medidas de su
    caja, centro, puertas, ventanas, vecinos por puerta, si tiene puerta a la calle y si contiene una escalera."""
    if not any(m["piso"] == piso for m in p["muros"]):
        return []
    caja = _caja(p, piso)
    zona, celda = _zonas(p, piso, caja, puertas_cerradas=True)
    fuera, x0, y0 = zona[0, 0], caja[0], caja[1]
    grupos = {}
    for (i, j), z in zona.items():
        if z != fuera:
            grupos.setdefault(z, []).append((i, j))
    info = {}
    for z, cs in grupos.items():
        if len(cs) * MALLA ** 2 < 0.5:                 # restos de la malla, no espacios
            continue
        xs, ys = [i for i, _ in cs], [j for _, j in cs]
        bx = (x0 + min(xs) * MALLA, y0 + min(ys) * MALLA, x0 + (max(xs) + 1) * MALLA, y0 + (max(ys) + 1) * MALLA)
        info[z] = {"area": round(len(cs) * MALLA ** 2, 2), "caja": [round(v, 2) for v in bx],
                   "centro": [round((bx[0] + bx[2]) / 2, 2), round((bx[1] + bx[3]) / 2, 2)],
                   "puertas": [], "ventanas": [], "vecinos": set(), "a_la_calle": False, "escalera": False, "_celdas": set(cs)}
    for v in p.get("vanos", []):
        if v["piso"] != piso or not _dir(v):
            continue
        lados = _lados(v, zona, celda)
        for z in lados & set(info):
            info[z]["puertas" if v.get("tipo") == "puerta" else "ventanas"].append(v["id"])
            if v.get("tipo") == "puerta":
                info[z]["vecinos"] |= lados - {z, fuera}
                info[z]["a_la_calle"] |= fuera in lados
    for r in p.get("escaleras", []):
        z = zona.get(celda((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2))
        if z in info:
            info[z]["escalera"] = True
    orden = sorted(info, key=lambda z: (info[z]["centro"][1], info[z]["centro"][0]))
    ids = {z: f"E{piso}-{n}" for n, z in enumerate(orden, 1)}
    out = []
    for z in orden:
        e = info[z]
        x_, y_ = e["caja"][2] - e["caja"][0], e["caja"][3] - e["caja"][1]
        out.append({"id": ids[z], "piso": piso, "area": e["area"], "largo": round(max(x_, y_), 2), "ancho": round(min(x_, y_), 2),
                    "centro": e["centro"], "puertas": e["puertas"], "ventanas": e["ventanas"],
                    "vecinos": sorted(ids[w] for w in e["vecinos"] if w in ids), "a_la_calle": e["a_la_calle"],
                    "escalera": e["escalera"], "_celdas": e["_celdas"]})
    return out


def cambio_espacios(p, q):
    """Cómo cambian los espacios de p en q (misma malla de p): por espacio de p, el de q con el que más se solapa.
    Devuelve [{id, piso, antes, despues}] de los que cambian 5 % o más, y los espacios nuevos."""
    out = []
    for piso in sorted({m["piso"] for m in p["muros"]}):
        A, B = espacios(p, piso), espacios(q, piso)
        # pareja uno a uno, primero la que conserva la mayor fracción del espacio de antes (un muro corrido lejos no
        # confunde el cuarto que crece con el que se achica)
        pares = sorted(((len(e["_celdas"] & f["_celdas"]) / len(e["_celdas"]), i, j) for i, e in enumerate(A) for j, f in enumerate(B)), reverse=True)
        par, usados = {}, set()
        for fr, i, j in pares:
            if fr > 0 and i not in par and j not in usados:
                par[i] = j
                usados.add(j)
        for i, e in enumerate(A):
            despues = B[par[i]]["area"] if i in par else 0.0
            if abs(despues - e["area"]) >= 0.05 * e["area"]:
                out.append({"id": e["id"], "piso": piso, "antes": e["area"], "despues": despues})
        usados = {B[j]["id"] for j in usados}
        out += [{"id": None, "piso": piso, "antes": 0.0, "despues": f["area"]} for f in B if f["id"] not in usados]
    return out


def achica_mucho(cambios):
    """Espacios que pierden más de PIERDE_MAX de su área (supuesto): la redistribución no se ofrece."""
    return [c for c in cambios if c["id"] and c["antes"] > 0 and c["despues"] < (1 - PIERDE_MAX) * c["antes"]]


def elegir(p, faltantes):
    """faltantes: [(piso, direccion, metros que faltan)]. Devuelve las acciones elegidas (puede no alcanzar).
    Va de abajo hacia arriba: lo que se propone en el 1.er piso sirve de apoyo a lo que se proponga en el 2.º."""
    q, elegidas = copy.deepcopy(p), []
    for piso, d, falta in sorted(faltantes):
        while falta > 1e-6:
            cs = [c for c in (_cuidando(q, c) for c in candidatos(q, piso, d)) if c]
            if not cs:
                break
            hechos = [a for a in elegidas if a["piso"] == piso and a["direccion"] == d]
            # por tipo (ORDEN); dentro del tipo, el más corto que alcance (si ninguno alcanza, el más largo); a igualdad,
            # el que deja los muros más centrados
            c = min(cs, key=lambda c: (ORDEN[c["tipo"], c.get("linea")], bool(c.get("entrada")), c["L"] < falta - 1e-6, c["L"] if c["L"] >= falta - 1e-6 else -c["L"],
                                       round(_desbalance(q, piso, d, hechos + [c]), 3), c["x0"], c["y0"]))
            q, falta = aplicar(q, [c]), falta - c["L"]
            elegidas.append(c)
    return elegidas


def aplicar(p, acciones):
    """Copia del proyecto con las acciones hechas. Los muros nuevos llevan id PM1, PM2…"""
    q = copy.deepcopy(p)
    ids = {m["id"] for m in q["muros"]}
    for a in acciones:
        if a["tipo"] == "convertir":
            next(m for m in q["muros"] if m["id"] == a["id"])["estructural"] = True
            continue
        if a["tipo"] in ("alinear_vano", "abrir_arriba"):
            d, (b0, b1) = a["direccion"], _iv(a, a["direccion"])
            if a["tipo"] == "alinear_vano":            # si antes se corrió su muro (mover_muro), el vano va en su eje de ahora (5-dic)
                ahora = next(v for v in q["vanos"] if v["id"] == a["id"])
                a = {**a, **_seg(d, _eje(ahora, d), b0, b1)}
            linea = [m for m in q["muros"] if m["piso"] == a["piso"] and _dir(m) == d and abs(_eje(m, d) - _eje(a, d)) <= TOL]
            if a["tipo"] == "alinear_vano":
                a0, a1 = a["antes"]
                izq = der = None
                for m in linea:                              # los tramos vecinos se estiran o encogen hasta los bordes nuevos
                    m0, m1 = _iv(m, d)
                    if abs(m1 - a0) <= TOL:
                        _pon(m, d, m0, b0); izq = m
                    elif abs(m0 - a1) <= TOL:
                        _pon(m, d, b1, m1); der = m
                # el vano estaba en el extremo de la línea y se corre hacia dentro: el hueco que deja se vuelve muro (5-dic)
                for falta, (c0, c1), modelo in ((izq is None and b0 > a0 + TOL, (a0, b0), der), (der is None and b1 < a1 - TOL, (b1, a1), izq)):
                    if falta and (modelo or linea):
                        n = copy.deepcopy(modelo or linea[0])
                        n["id"] = f"{a['id']}m{len(q['muros'])}"
                        _pon(n, d, c0, c1)
                        q["muros"].append(n)
                _pon(next(v for v in q["vanos"] if v["id"] == a["id"]), d, b0, b1)
                for c in q.get("columnas", []):                # las columnas del borde viejo van al borde nuevo
                    k, e = ("x", "y") if d == "X" else ("y", "x")
                    if c["piso"] == a["piso"] and abs(c[e] - _eje(a, d)) <= TOL:
                        c[k] = b0 if abs(c[k] - a0) <= TOL else b1 if abs(c[k] - a1) <= TOL else c[k]
                vistas, unicas = set(), []                   # si en el borde nuevo ya había una columna, queda una sola (3-dic)
                for c in q.get("columnas", []):
                    clave = (c["piso"], round(c["x"], 2), round(c["y"], 2))
                    if clave not in vistas:
                        vistas.add(clave); unicas.append(c)
                if "columnas" in q:
                    q["columnas"] = unicas
            else:
                m = next(m for m in linea if _iv(m, d)[0] <= b0 - 0.1 + 1e-9 and _iv(m, d)[1] >= b1 + 0.1 - 1e-9)
                m0, m1 = _iv(m, d)
                n = next(i for i in range(1, 10000) if f"PM{i}" not in ids)
                ids.add(f"PM{n}")
                otro = {**m, "id": f"PM{n}"}
                _pon(m, d, m0, b0)
                _pon(otro, d, b1, m1)
                q["muros"].append(otro)
                q.setdefault("vanos", []).append({"id": f"PV{n}", "piso": a["piso"], "tipo": a["vano"], **{k: a[k] for k in ("x0", "y0", "x1", "y1")},
                                                  "alto": 2.1 if a["vano"] == "puerta" else 1.2, "origen": "usuario"})
            continue
        if a["tipo"] == "mover_muro":
            _mover(q, a)
            continue
        if a["tipo"] == "cerrar_ventana":
            q["vanos"] = [v for v in q["vanos"] if v["id"] != a["id"]]
        if True:
            n = next(i for i in range(1, 10000) if f"PM{i}" not in ids)
            ids.add(f"PM{n}")
            q["muros"].append({"id": f"PM{n}", "piso": a["piso"], **{k: a[k] for k in ("x0", "y0", "x1", "y1")},
                               "estructural": True, "origen": "usuario"})
    return q


def _autoprueba():
    mu = lambda i, piso, x0, y0, x1, y1, est=True: {"id": i, "piso": piso, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "estructural": est}
    # caja de 12 × 16 con un divisorio en X a media altura (y = 8, de x = 0 a 6) y nada entre x = 6 y 12
    # (medidas dobles de las del dibujo: un muro intermedio debe dejar un cuarto de 2,40 m a cada lado)
    m2 = lambda i, piso, x0, y0, x1, y1, est=True: mu(i, piso, 2 * x0, 2 * y0, 2 * x1, 2 * y1, est)
    p = {"muros": [m2("S", 1, 0, 0, 6, 0), m2("N", 1, 0, 8, 6, 8), m2("O1", 1, 0, 0, 0, 4), m2("O2", 1, 0, 4, 0, 8),
                   m2("E1", 1, 6, 0, 6, 4), m2("E2", 1, 6, 4, 6, 8), m2("D", 1, 0, 4, 3, 4, False), m2("C", 1, 3, 4, 3, 8)],
         "vanos": []}
    cs = candidatos(p, 1, "X")
    assert {(c["tipo"], c.get("linea"), c["x0"], c["x1"], c["y0"]) for c in cs} == {
        ("convertir", None, 0, 6, 8), ("nuevo", "existente", 6, 12, 8), ("nuevo", "intermedia", 0, 12, 4), ("nuevo", "intermedia", 0, 6, 12),
        ("nuevo", "intermedia", 6, 12, 12)}, cs
    e = elegir(p, [(1, "X", 8)])
    assert [(a["tipo"], a["L"], a.get("paso")) for a in e] == [("convertir", 6, None), ("nuevo", 5.0, 1.0)], e   # sin puertas, cerrar 3–6 partiría la casa: deja paso
    q = aplicar(p, e)
    assert next(m for m in q["muros"] if m["id"] == "D")["estructural"] and q["muros"][-1]["id"] == "PM1" and len(p["muros"]) == 8
    assert all(c.get("linea") == "intermedia" for c in (_cuidando(q, c) for c in candidatos(q, 1, "X")) if c)  # en las líneas del dibujo ya no queda dónde
    # una línea a 8 cm de un muro paralelo (extremos de dos muros perpendiculares en y = −0,08) no da candidatos (Neiva, 4-dic)
    f = {**p, "muros": p["muros"] + [mu("Q", 1, 7, -0.08, 7, 3, True), mu("R", 1, 10, -0.08, 10, 3, True)]}
    cf = candidatos(f, 1, "X")
    assert cf and all(abs(c["y0"] + 0.08) > 1e-9 for c in cf), [c for c in cf if abs(c["y0"] + 0.08) < 1e-9]
    # una ventana en la línea impide el tramo nuevo; sin faltante no se elige nada
    v = {**p, "vanos": [{"id": "V1", "tipo": "ventana", "piso": 1, "x0": 8, "y0": 8, "x1": 10, "y1": 8},
                        {"id": "V2", "tipo": "ventana", "piso": 1, "x0": 2, "y0": 0, "x1": 4.4, "y1": 0},
                        {"id": "P1", "tipo": "puerta", "piso": 1, "x0": 8, "y0": 0, "x1": 10, "y1": 0}]}
    cv = [c for c in candidatos(v, 1, "X") if c.get("linea") != "intermedia"]
    # V1 está sobre un divisorio (no se propone cerrarla) y la puerta nunca; V2 está en un muro de carga
    assert [(c["tipo"], c.get("id")) for c in cv] == [("convertir", "D"), ("cerrar_ventana", "V2")] and elegir(p, [(1, "X", 0)]) == []
    w = aplicar(v, [cv[1]])
    assert [x["id"] for x in w["vanos"]] == ["V1", "P1"] and (w["muros"][-1]["x0"], w["muros"][-1]["x1"]) == (2, 4.4)
    # 2.º piso: un tramo nuevo solo encima de un muro de carga del 1.º
    p2 = {"muros": p["muros"] + [m2("S2", 2, 0, 0, 6, 0), m2("N2", 2, 0, 8, 6, 8), m2("O", 2, 0, 0, 0, 8), m2("E", 2, 6, 0, 6, 8)], "vanos": []}
    assert candidatos(p2, 2, "X") == []                                       # y = 4 abajo es divisorio: no sirve de apoyo
    arriba = elegir(p2, [(2, "X", 4), (1, "X", 10)])
    assert [(a["piso"], a["tipo"], a["L"]) for a in arriba] == [(1, "convertir", 6), (1, "nuevo", 5.0), (2, "nuevo", 5.0)], arriba   # arriba basta un tramo sobre uno de los dos apoyos
    # continuidad: arriba una ventana (2,4–3,6) pisa la puerta de abajo (2,5–3,5) y hay muro corrido sobre la ventana de abajo (4,3–5,5)
    va = lambda i, piso, x0, x1, tipo="ventana": {"id": i, "piso": piso, "tipo": tipo, "x0": x0, "y0": 0, "x1": x1, "y1": 0, "alto": 1.2}
    c = {"muros": [mu("A1", 1, 0, 0, 2.5, 0), mu("A2", 1, 3.5, 0, 4.3, 0), mu("A3", 1, 5.5, 0, 6, 0), mu("B1", 2, 0, 0, 2.7, 0), mu("B2", 2, 3.3, 0, 6, 0)],
         "vanos": [va("P", 1, 2.5, 3.5, "puerta"), va("V", 1, 4.3, 5.5), va("W", 2, 2.7, 3.3)]}
    ac = continuidad(c)
    assert [(a["tipo"], a.get("id"), a["sobre"], a["x0"], a["x1"]) for a in ac] == [("alinear_vano", "W", "P", 2.5, 3.5), ("abrir_arriba", None, "V", 4.3, 5.5)], ac
    r = aplicar(c, ac)
    assert sorted((m["x0"], m["x1"]) for m in r["muros"] if m["piso"] == 2) == [(0, 2.5), (3.5, 4.3), (5.5, 6)]
    assert sorted((v["x0"], v["x1"]) for v in r["vanos"] if v["piso"] == 2) == [(2.5, 3.5), (4.3, 5.5)] and continuidad(r) == []
    assert continuidad(p) == [] and c["muros"][3]["x1"] == 2.7                # sin aberturas no propone nada; el original no cambia
    # arriba más ancha que abajo (2,4–3,6 sobre 2,5–3,5): las columnas de los bordes de arriba no caen sobre las de abajo
    # (10 cm, más de 5 cm) y no llegan al motor; desde el 5-dic se achica la de arriba al ancho de la de abajo
    ancha = {**c, "muros": c["muros"][:3] + [mu("B1", 2, 0, 0, 2.4, 0), mu("B2", 2, 3.6, 0, 6, 0)], "vanos": [va("P", 1, 2.5, 3.5, "puerta"), va("W", 2, 2.4, 3.6)]}
    ac = continuidad(ancha)
    assert [(a["tipo"], a["id"], a["x0"], a["x1"]) for a in ac] == [("alinear_vano", "W", 2.5, 3.5)], ac
    r = aplicar(ancha, ac)
    assert sorted((m["x0"], m["x1"]) for m in r["muros"] if m["piso"] == 2) == [(0, 2.5), (3.5, 6)] and continuidad(r) == []
    mucho = {**ancha, "vanos": [va("P", 1, 2.5, 3.5, "puerta"), va("W", 2, 1.5, 3.6)]}        # sobresale 1 m: no se achica
    assert continuidad(mucho) == []
    # corrida (2,9–3,9 sobre 2,5–3,5): se ensancha a 2,5–3,9
    corr = {**c, "muros": c["muros"][:3] + [mu("B1", 2, 0, 0, 2.9, 0), mu("B2", 2, 3.9, 0, 6, 0)], "vanos": [va("P", 1, 2.5, 3.5, "puerta"), va("W", 2, 2.9, 3.9)]}
    assert [(a["tipo"], a["x0"], a["x1"]) for a in continuidad(corr)] == [("alinear_vano", 2.5, 3.9)]
    # espacios: caja de 6 × 4 con una puerta en la fachada. Un muro en x = 3 de lado a lado dejaría media casa sin entrada:
    # se propone con un paso de 1 m. Con una puerta a cada lado ya no parte nada y va completo.
    pu = lambda i, x0, x1: {"id": i, "piso": 1, "tipo": "puerta", "x0": x0, "y0": 0, "x1": x1, "y1": 0}
    caja = lambda vs, sur: {"muros": sur + [mu("N", 1, 0, 4, 6, 4), mu("O", 1, 0, 0, 0, 4), mu("E", 1, 6, 0, 6, 4)], "vanos": vs}
    una = caja([pu("P", 1, 2)], [mu("S1", 1, 0, 0, 1, 0), mu("S2", 1, 2, 0, 6, 0)])
    lleno = {"tipo": "nuevo", "linea": "intermedia", "piso": 1, "direccion": "Y", "L": 4.0, "x0": 3, "y0": 0, "x1": 3, "y1": 4}
    assert parte_espacio(una, aplicar(una, [lleno]), 1)
    r = _cuidando(una, lleno)
    assert r["paso"] == 1.0 and r["L"] == 3.0 and (r["y0"], r["y1"]) == (0, 3.0) and not parte_espacio(una, aplicar(una, [r]), 1)
    dos = caja([pu("P", 1, 2), pu("Q", 4, 5)], [mu("S1", 1, 0, 0, 1, 0), mu("S2", 1, 2, 0, 4, 0), mu("S3", 1, 5, 0, 6, 0)])
    r2 = _cuidando(dos, lleno)                                               # con dos puertas solo se pasaría por fuera: lleva paso
    assert r2["paso"] == 1.0 and r2["entrada"] and arquitectura(dos, aplicar(dos, [lleno])) == ["piso 1: deja un espacio al que solo se llega por fuera de la casa"]
    # reglas de arquitectura sobre muros nuevos
    nuevo = lambda x0, y0, x1, y1: aplicar(una, [{"tipo": "nuevo", "piso": 1, "x0": x0, "y0": y0, "x1": x1, "y1": y1}])
    assert any("paso de menos" in t for t in arquitectura(una, nuevo(3, 0, 3, 3.5)))           # deja 0,50 m contra el muro norte
    assert not any("paso de menos" in t for t in arquitectura(una, nuevo(3, 0, 3, 3.0)))
    assert any("delante de una puerta" in t for t in arquitectura(una, nuevo(0, 0.5, 2.5, 0.5)))
    assert any("medio de la puerta" in t for t in arquitectura(una, nuevo(1.5, 0, 1.5, 2)))
    conv = {**una, "vanos": una["vanos"] + [{"id": "W", "piso": 1, "tipo": "ventana", "x0": 3, "y0": 4, "x1": 4, "y1": 4}]}
    assert any("medio de la ventana" in t for t in arquitectura(conv, aplicar(conv, [{"tipo": "nuevo", "piso": 1, "x0": 3.5, "y0": 2, "x1": 3.5, "y1": 4}])))
    franja = lambda x, y0=0.5, y1=3.5: any("no sirve de pasillo" in t for t in arquitectura(una, nuevo(x, y0, x, y1)))
    assert franja(0.5) and franja(4.2) and not franja(5.0) and not franja(3.0)     # 0,50 y 1,80 m no; pasillo de 1,00 o cuarto de 3,00, sí
    assert not franja(4.2, 1, 3)                       # corre solo 2 m junto al muro: queda un nicho, vale
    # escalera dibujada (x 4,2–6): el muro en su borde vale aunque deje 1,80 m; el que la cruza, no
    esc = {**una, "escaleras": [{"x0": 4.2, "y0": 0.5, "x1": 6, "y1": 3.5}]}
    con_esc = lambda x: arquitectura(esc, aplicar(esc, [{"tipo": "nuevo", "piso": 1, "x0": x, "y0": 1, "x1": x, "y1": 3}]))
    assert con_esc(4.2) == [] and any("atraviesa la escalera" in t for t in con_esc(5.0))
    por = caja([pu("G", 0.5, 3.0)], [mu("S1", 1, 0, 0, 0.5, 0), mu("S2", 1, 3, 0, 6, 0)])
    assert any("portón" in t for t in arquitectura(por, aplicar(por, [{"tipo": "nuevo", "piso": 1, "x0": 0, "y0": 3, "x1": 4, "y1": 3}])))
    # con otra puerta en el lado opuesto (dos frentes empatados) ninguna se toma por portón
    emp = {**por, "vanos": por["vanos"] + [{"id": "B", "piso": 1, "tipo": "puerta", "x0": 4, "y0": 4, "x1": 5, "y1": 4}]}
    assert _portones(por) == {"G"} and _portones(emp) == set()
    # ventanas: la única de un cuarto no se cierra; si el cuarto tiene dos, sí
    ve = lambda i, x0, x1, y: {"id": i, "piso": 1, "tipo": "ventana", "x0": x0, "y0": y, "x1": x1, "y1": y}
    w1 = caja([pu("P", 1, 2), ve("V", 3, 4, 4)], [mu("S1", 1, 0, 0, 1, 0), mu("S2", 1, 2, 0, 6, 0)])
    w1["muros"] = [x for x in w1["muros"] if x["id"] != "N"] + [mu("N1", 1, 0, 4, 3, 4), mu("N2", 1, 4, 4, 6, 4)]
    cierra = lambda q: _cuidando(q, {"tipo": "cerrar_ventana", "id": "V", "piso": 1, "direccion": "X", "L": 1, "x0": 3, "y0": 4, "x1": 4, "y1": 4})
    assert cierra(w1) is None
    w2 = {**w1, "muros": [x for x in w1["muros"] if x["id"] != "S2"] + [mu("S2", 1, 2, 0, 4, 0), mu("S3", 1, 5, 0, 6, 0)], "vanos": w1["vanos"] + [ve("V2", 4, 5, 0)]}
    assert cierra(w2) is not None
    # redistribuir (5-dic): mover un muro interior; sus vanos y columnas van con él y los muros que llegan a él se estiran
    r = {"muros": [mu("S1", 1, 0, 0, 3, 0), mu("S2", 1, 3, 0, 8, 0), mu("N1", 1, 0, 4, 3, 4), mu("N2", 1, 3, 4, 8, 4),
                   mu("O", 1, 0, 0, 0, 4), mu("E", 1, 8, 0, 8, 4), mu("C", 1, 3, 0, 3, 1, False), mu("C2", 1, 3, 2, 3, 4, False)],
         "vanos": [{"id": "PC", "piso": 1, "tipo": "puerta", "x0": 3, "y0": 1, "x1": 3, "y1": 2},
                   {"id": "PS", "piso": 1, "tipo": "puerta", "x0": 5, "y0": 0, "x1": 6, "y1": 0},
                   {"id": "VO", "piso": 1, "tipo": "ventana", "x0": 0, "y0": 1, "x1": 0, "y1": 2}],
         "columnas": [{"piso": 1, "x": 3, "y": 0}, {"piso": 1, "x": 3, "y": 4}], "panos": {"1": [[0, 0, 3, 4], [3, 0, 8, 4]]}}
    es = espacios(r, 1)
    assert [(e["area"], e["a_la_calle"], e["vecinos"]) for e in es] in ([(12.0, False, ["E1-2"]), (20.0, True, ["E1-1"])],
                                                                         [(20.0, True, ["E1-2"]), (12.0, False, ["E1-1"])]), es
    assert exteriores(r, 1) == {"S1", "S2", "N1", "N2", "O", "E"}
    q = aplicar(r, [{"tipo": "mover_muro", "id": "C", "eje": 4}])
    m = {x["id"]: (x["x0"], x["x1"]) for x in q["muros"]}
    assert m["C"] == (4, 4) == m["C2"] and m["S1"] == (0, 4) and m["S2"] == (4, 8) and m["N1"] == (0, 4), m
    assert q["vanos"][0]["x0"] == 4 and q["vanos"][1]["x0"] == 5 and [c["x"] for c in q["columnas"]] == [4, 4]
    assert q["panos"]["1"] == [[0, 0, 4, 4], [4, 0, 8, 4]], q["panos"]
    ce = cambio_espacios(r, q)
    assert sorted((c["antes"], c["despues"]) for c in ce) == [(12.0, 16.0), (20.0, 16.0)] and not achica_mucho(ce), ce
    assert achica_mucho(cambio_espacios(r, aplicar(r, [{"tipo": "mover_muro", "id": "C", "eje": 6.5}])))
    # correr el muro y después su puerta: la puerta va sobre el muro ya corrido (antes quedaba en el eje viejo)
    q2 = aplicar(r, [{"tipo": "mover_muro", "id": "C", "eje": 4},
                     {"tipo": "alinear_vano", "id": "PC", "piso": 1, "antes": [1, 2], "direccion": "Y", "x0": 3, "y0": 2, "x1": 3, "y1": 3}])
    pc = next(v for v in q2["vanos"] if v["id"] == "PC")
    assert (pc["x0"], pc["y0"], pc["y1"]) == (4, 2, 3) and not achica_mucho(cambio_espacios(r, q2)), (pc, cambio_espacios(r, q2))
    assert not arquitectura(r, q) and arquitectura(r, aplicar(r, [{"tipo": "mover_muro", "id": "C", "eje": 7.5}]))   # 0,50 m: franja que no sirve
    # aberturas E.3.4 (5-dic): dos ventanas a 0,40 m en un muro de 6 m (0–6): se corre la segunda; la puerta no se toca
    e34 = {**c, "muros": [mu("A1", 1, 0, 0, 1, 0), mu("A2", 1, 2, 0, 2.4, 0), mu("A3", 1, 3.4, 0, 6, 0)],
           "vanos": [va("V1", 1, 1, 2), va("V2", 1, 2.4, 3.4)]}
    ab = aberturas(e34)
    assert [(a["id"], a["x0"], a["x1"]) for a in ab] == [("V2", 2.55, 3.55)], ab
    r = aplicar(e34, ab)
    assert sorted((m["x0"], m["x1"]) for m in r["muros"]) == [(0, 1), (2, 2.55), (3.55, 6)] and aberturas(r) == [], r["muros"]
    # mitad: ventanas de 2 + 1,5 m en 6 m (3,5 ≥ 3): se achican, centradas, hasta 2,85 m en total
    mitad = {**c, "muros": [mu("B1", 1, 0, 0, 0.5, 0), mu("B2", 1, 2.5, 0, 3.5, 0), mu("B3", 1, 5, 0, 6, 0)],
             "vanos": [va("V1", 1, 0.5, 2.5), va("V2", 1, 3.5, 5)]}
    r = aplicar(mitad, aberturas(mitad))
    assert sum(v["x1"] - v["x0"] for v in r["vanos"]) < 3 - 1e-6 and aberturas(r) == []
    # esquina: ventana pegada al extremo 0: se corre 0,30 m y el hueco se vuelve muro
    esq = {**c, "muros": [mu("C1", 1, 1.2, 0, 6, 0), mu("Y", 1, 0, 0, 0, 4)], "vanos": [va("V1", 1, 0, 1.2)]}
    ab = aberturas(esq)
    assert [(a["id"], a["x0"], a["x1"]) for a in ab] == [("V1", 0.3, 1.5)], ab
    r = aplicar(esq, ab)
    assert sorted((m["x0"], m["x1"]) for m in r["muros"] if m["y0"] == m["y1"]) == [(0, 0.3), (1.5, 6)], r["muros"]
    # divisorios: en el 1.er piso se vuelven de carga; en el 2.º solo si van enteros sobre un muro de carga
    dv = {**c, "muros": [mu("D1", 1, 0, 0, 6, 0), {**mu("D2", 1, 0, 3, 6, 3), "estructural": False},
                         {**mu("D3", 2, 0, 0, 6, 0), "estructural": False}, {**mu("D4", 2, 0, 5, 6, 5), "estructural": False}]}
    assert [a["id"] for a in divisorios(dv)] == ["D2", "D3"]
    print("autoprueba de propuesta de muros: OK")


if __name__ == "__main__":
    _autoprueba()
