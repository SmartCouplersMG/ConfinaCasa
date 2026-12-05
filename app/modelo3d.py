"""Modelo 3D de la casa para el visor (`app/web/visor3d.html`). Determinista: no llama a ningún modelo de IA.

CONTRATO
  modelo3d(proyecto, resultado=None, propuestas=None, cubierta=None) -> dict

  Entrada
    proyecto    formato `proyecto` v1 de motor/proyecto.py (fijado o no; no se valida aquí, se dibuja tal cual).
    resultado   opcional: la respuesta de /api/evaluar (usa `explicaciones[].ubicacion` y `hallazgos`). Los elementos
                que tocan un hallazgo salen con `hallazgos: [títulos]` y el visor los pinta en rojo.
    propuestas  opcional: {"columnas": [{piso, x, y, bx, by, motivo?}], "muros": [{piso, x0, y0, x1, y1}]} o la
                respuesta de /api/proponer ({"columnas": [...]}). Se dibujan en el grupo «propuesta», en rojo translúcido.
    cubierta    opcional, parámetros de la cubierta liviana (todos supuestos y rotulados así):
                {"cumbrera": "auto"|"x"|"y", "pendiente": 0.25, "correa": {"h_mm": 100, "b_mm": 50, "e_mm": 2, "nombre": "..."},
                 "separacion_m": 1.0, "alero_m": 0.40, "alero_frontal_m": 0.30}. La sesión de la memoria de correas
                pasará aquí la sección y la separación calculadas.
                cumbrera: "auto" (o ausente) = paralela al lado largo; "x"/"y" la fija. Las cuchillas, vigas de cierre y
                correas cambian de muros con la dirección; la usada queda en meta.cubierta.cumbrera (la memoria de correas
                debe leer de ahí la luz). Si un extremo queda sin muro de carga debajo de la cuchilla, va en meta.avisos.

  Salida (JSON serializable; coordenadas en m; x, y en planta como el proyecto, z hacia arriba, z = 0 en la base de
  los muros del 1.er piso)
    {"version": 1, "pais", "pisos",
     "meta": {"grupos": [{id, nombre, color}], "niveles": {n: {z_base, H, t, hv, hl}}, "cubierta": {...},
              "ladrillo": {largo, alto, junta}, "terreno_z", "envolvente": [x0, y0, x1, y1, z0, z1],
              "supuestos": [...], "avisos": [...], "hallazgos_sin_ubicacion": [...]},
     "elementos": [
        {"id", "grupo", "piso", "ref" (id del muro, vano o columna del proyecto, si hay),
         "forma": {"tipo": "caja", "min": [x, y, z], "max": [x, y, z]}
               | {"tipo": "prisma", "eje": "x"|"y"|"z", "poligono": [[u, v], ...], "desde", "hasta", "huecos"?}
                 (eje x: (u, v) = (y, z); eje y: (x, z); eje z: (x, y); el polígono se extruye de `desde` a `hasta`),
         "mamposteria": {"eje": "x"|"y"}  (solo ladrillo: dirección del largo; el visor dibuja las hiladas),
         acero (grupos "acero" y "acero_opcional", con "padre" = id de la pieza de concreto o del muro):
               | {"tipo": "barra", "db", "puntos": [[x, y, z], ...]}          una barra, ganchos y pies ya doblados
               | {"tipo": "estribos", "db", "normal": "x"|"y"|"z", "a", "b", "R", "rec", "plantilla": [[u, v, n], ...],
                  "instancias": [[x, y, z, fu, fv], ...]}                     una familia de estribos (InstancedMesh);
                  punto = centro + fu·u·U + fv·v·V + n·N, con (U, V, N) = (x, y, z) si normal z; (y, z, x) si x; (x, z, y) si y
               | {"tipo": "rectas", "db", "segs": [[x0, y0, z0, x1, y1, z1], ...]}   grafiles / refuerzo en juntas (opción)
         "hallazgos": [títulos] (si hay),
         "ficha": {"titulo", "medidas": [[etiqueta, valor]], "origen": "dibujo"|"especificación"|"supuesto",
                   "pasaje_id" (o null), "notas": [...], "detalle": {pais, esc, pisos, vano} o null}}]}

  El visor recibe este dict por postMessage({tipo: "modelo3d", datos}) o por ?archivo=ruta.json. Con «Girar cubierta» manda al
  padre postMessage({tipo: "visor3d_cubierta", cumbrera: "x"|"y"}); el padre vuelve a llamar a modelo3d(..., cubierta=
  {"cumbrera": ...}) y reenvía {tipo: "modelo3d"}. Pruebas: ?archivo_x=…&archivo_y=… (ver evidencia/visor3d/prueba_iframe.html).

ACERO (motor/especificacion.py; cada barra o familia de estribos trae su ficha con φ, separación y pasaje)
  Columnas, vigas de amarre/soleras, vigas de cimentación (CO) y dinteles (armado supuesto, el de la viga de amarre). Ganchos
  de estribo a 135° + 6 db; recubrimiento al estribo de la especificación (CO 20 mm, cimentación 50 mm; PE 20 mm). Traslapos,
  pies de arranque, ganchos en Perú y armado de dinteles son supuestos rotulados. Barras longitudinales rectas en su
  posición nominal, sin quiebres: los cruces entre barras de elementos distintos se resuelven en obra (decisión de Sergio).
  Lo que no cabe dentro del concreto no se dibuja y se cuenta en meta.avisos. revisar_acero(mod) comprueba: barras dentro
  del concreto, recubrimiento medido = especificación, sin cruces dentro de una misma pieza; los cruces entre piezas son
  un conteo informativo (cruces_entre_piezas).

ORIGEN DE LAS CIFRAS
  dibujo: del proyecto (muros, vanos, columnas, contornos, cimentación que trae el archivo).
  especificación: de motor/especificacion.py (cada cifra con su pasaje aprobado).
  supuesto: lo que la norma no fija o el proyecto no trae (alféizar, espesor de losa, ladrillo, cubierta, dinteles,
            cimiento y sobrecimiento de Perú). Se dice en la ficha y en meta.supuestos. Nunca es una cifra normativa.

Uso: python -X utf8 app/modelo3d.py                          # autoprueba (Neiva + ejemplos CO y PE del front)
     python -X utf8 app/modelo3d.py proyecto.json [salida.json]
"""
import json
import copy
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "motor"))
import especificacion as ESP  # noqa: E402

TOL = 0.05                       # mismo eje / se tocan (tolerancia del motor, chequeos_co.TOL_EJE)
LADRILLO = {"largo": 0.30, "alto": 0.10, "junta": 0.01}        # módulo con junta: supuesto, solo para dibujar
ALFEIZAR = 0.90                  # supuesto: el formato `proyecto` no trae el alféizar (el editor usa 0,90 m)
DINTEL = 0.20                    # supuesto: alto del dintel cuando sobra más de 0,30 m sobre el vano
APOYO_DINTEL = 0.20              # supuesto: largo de apoyo del dintel sobre la mampostería donde el vano no tiene columna
LOSA = 0.20                      # supuesto: espesor de losa si el proyecto no lo trae
PF_H = 0.1185                    # PlacaFácil (fabricante): lámina del perfil 1,5 + bloquelón 77 + torta 40 mm (lamina.PLACAFACIL)
CUBIERTA = {"pendiente": 0.25, "correa": {"h_mm": 100, "b_mm": 50, "e_mm": 2, "nombre": "perfil tubular rectangular (tipo Metaltub)"},
            "separacion_m": 1.0, "alero_m": 0.40, "alero_frontal_m": 0.30, "teja_m": 0.02, "correa_cumbrera_m": 0.15}
PE_CIM = {"ancho": 0.40, "alto": 0.60, "sobrecimiento": 0.30}  # Perú: la E.070 no fija medidas: ilustrativas

NOMBRES = {
    "cimiento": ("Viga de cimentación", "Cimiento corrido"), "sobrecimiento": ("Sobrecimiento", "Sobrecimiento"),
    "perfil": ("Perfiles PlacaFácil (fabricante)", "Perfiles de losa"),
    "contrapiso": ("Losa de contrapiso", "Losa de contrapiso"),
    "muro": ("Muros de carga", "Muros portantes"), "divisorio": ("Muros divisorios", "Tabiques"),
    "columna": ("Columnetas", "Columnas de confinamiento"), "viga": ("Vigas de amarre", "Soleras"),
    "dintel": ("Dinteles", "Dinteles"), "abertura": ("Puertas y ventanas", "Puertas y ventanas"),
    "losa": ("Losa de entrepiso", "Losa de entrepiso"), "cuchilla": ("Cuchillas (culatas)", "Hastiales (culatas)"),
    "viga_cierre": ("Vigas de cierre", "Vigas de cierre"), "correa": ("Correas", "Correas"),
    "teja": ("Teja termoacústica", "Teja termoacústica"), "propuesta": ("Propuesta de la app", "Propuesta de la app"),
    "hallazgo": ("Puntos con hallazgo", "Puntos con hallazgo"),
    "acero": ("Acero de refuerzo", "Acero de refuerzo"),
    "acero_opcional": ("Grafiles en juntas (opción, no regulado)", "Refuerzo horizontal en juntas (opción)")}
COLORES = {"cimiento": "#6f5f4e", "sobrecimiento": "#e3d08a", "contrapiso": "#d9d4c7", "perfil": "#5b6b78", "muro": "#c4643e", "divisorio": "#b9a89a",
           "columna": "#6d7f90", "viga": "#8f9caa", "dintel": "#4f8f86", "abertura": "#6aaed6", "losa": "#bcc3ca",
           "cuchilla": "#c97850", "viga_cierre": "#8f9caa", "correa": "#2f6690", "teja": "#d6d0c4",
           "propuesta": "#d00000", "hallazgo": "#d00000", "acero": "#1f5fa8", "acero_opcional": "#7b4fb0"}
SIN_SOLAPE = {"propuesta", "hallazgo", "perfil"}   # capas superpuestas a propósito (el perfil va dentro de la losa)
ACERO = {"acero", "acero_opcional"}           # formas "barra", "estribos", "rectas": no entran en la revisión de solapes


def _f(v):
    return float(Fraction(str(v)))


def _m(x):
    return f"{x:.2f}".replace(".", ",") + " m"


def _mm(x):
    return f"{x * 1000:.0f} mm"


def _seg(o):
    x0, y0, x1, y1 = (_f(o[k]) for k in ("x0", "y0", "x1", "y1"))
    if abs(y1 - y0) <= abs(x1 - x0):
        return "X", (y0 + y1) / 2, min(x0, x1), max(x0, x1)
    return "Y", (x0 + x1) / 2, min(y0, y1), max(y0, y1)


def _restar(ivs, a, b):
    out = []
    for p, q in ivs:
        if b <= p + 1e-9 or a >= q - 1e-9:
            out.append((p, q))
            continue
        if a > p + 1e-9:
            out.append((p, a))
        if b < q - 1e-9:
            out.append((b, q))
    return out


def _union(ivs, hueco=0.0):
    out = []
    for a, b in sorted(ivs):
        if out and a <= out[-1][1] + hueco:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _caja(d, c, a, b, w, z0, z1):
    """Caja de un tramo en dirección d sobre el eje c, de a a b, ancho w, de z0 a z1."""
    if d == "X":
        return {"tipo": "caja", "min": [a, c - w / 2, z0], "max": [b, c + w / 2, z1]}
    return {"tipo": "caja", "min": [c - w / 2, a, z0], "max": [c + w / 2, b, z1]}


def _uniones(items):
    """Resuelve los encuentros de piezas lineales de un mismo nivel para que no se solapen ni dejen huecos:
    esquina (L): la de dirección X se prolonga hasta la cara exterior de la Y y la Y se recorta; T: la que sigue de
    largo queda entera y la que llega se recorta en su cara. Escribe item["ivs"]."""
    xs = [i for i in items if i["dir"] == "X"]
    ys = [i for i in items if i["dir"] == "Y"]
    for i in xs:
        a, b = i["a"], i["b"]
        for lado, e in ((0, i["a"]), (1, i["b"])):
            toca = [j for j in ys if abs(j["c"] - e) <= j["w"] / 2 + TOL and j["a"] - TOL <= i["c"] <= j["b"] + TOL]
            if not toca:
                continue
            pasa = [j for j in toca if j["a"] < i["c"] - TOL and j["b"] > i["c"] + TOL]
            if pasa:
                j = pasa[0]
                if lado == 0:
                    a = max(a, j["c"] + j["w"] / 2)
                else:
                    b = min(b, j["c"] - j["w"] / 2)
            else:
                j = max(toca, key=lambda j: j["w"])
                if lado == 0:
                    a = min(a, j["c"] - j["w"] / 2)
                else:
                    b = max(b, j["c"] + j["w"] / 2)
        i["ivs"] = [(a, b)] if b - a > 1e-6 else []
    for j in ys:
        ivs = [(j["a"], j["b"])]
        for i in xs:
            for p, q in i["ivs"]:
                if min(q, j["c"] + j["w"] / 2) - max(p, j["c"] - j["w"] / 2) > 1e-3:
                    ivs = _restar(ivs, i["c"] - i["w"] / 2, i["c"] + i["w"] / 2)
        j["ivs"] = ivs


def _huella_col(c, d):
    """(s0, s1, p0, p1) de la columna en coordenadas del tramo: s a lo largo, p a lo ancho."""
    x, y, bx, by = _f(c["x"]), _f(c["y"]), _f(c.get("bx") or 0.15), _f(c.get("by") or 0.15)
    if d == "X":
        return x - bx / 2, x + bx / 2, y - by / 2, y + by / 2
    return y - by / 2, y + by / 2, x - bx / 2, x + bx / 2


def _sin_columnas(ivs, d, c, w, cols):
    for k in cols:
        s0, s1, p0, p1 = _huella_col(k, d)
        if min(p1, c + w / 2) - max(p0, c - w / 2) > 1e-3:
            ivs = _restar(ivs, s0, s1)
    return ivs


def _lineas(muros, vanos, cols, w):
    """Líneas continuas (viga de amarre o cimiento) sobre los muros dados: un mismo eje, juntando los tramos que separa
    un vano, una columna o menos de 2 cm. Devuelve items {dir, c, a, b, w, refs}."""
    out = []
    for d in ("X", "Y"):
        segs = sorted((_seg(m) + (m["id"],) for m in muros if _seg(m)[0] == d), key=lambda s: s[1])
        grupos = []
        for s in segs:
            g = next((g for g in grupos if abs(g[0][1] - s[1]) <= TOL), None)
            (g.append(s) if g else grupos.append([s]))
        for g in grupos:
            c = max(g, key=lambda s: s[3] - s[2])[1]
            ivs = [(s[2], s[3]) for s in g]
            ivs += [(a, b) for dd, cc, a, b in map(_seg, vanos) if dd == d and abs(cc - c) <= TOL]
            for k in cols:
                s0, s1, p0, p1 = _huella_col(k, d)
                if min(p1, c + w / 2) - max(p0, c - w / 2) > 1e-3:
                    ivs.append((s0, s1))
            for a, b in _union(ivs, 0.02):
                refs = [s[4] for s in g if s[2] < b - 1e-6 and s[3] > a + 1e-6]
                if refs:
                    out.append({"dir": d, "c": c, "a": a, "b": b, "w": w, "refs": refs})
    return out


def _poligono_area(pts):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2


# ---------------------------------------------------------------- modelo
def modelo3d(proyecto, resultado=None, propuestas=None, cubierta=None):
    p = proyecto
    pais, N = p["pais"], int(p["pisos"])
    pe = pais == "PE"
    ip = 1 if pe else 0
    cub = {**CUBIERTA, **(cubierta or {})}
    cub["correa"] = {**CUBIERTA["correa"], **((cubierta or {}).get("correa") or {})}
    if not (cubierta or {}).get("correa") and p.get("tipo_cubierta", "liviana") == "liviana":
        def _elige(eje, geo):                  # el perfil que elige la memoria de cálculo, con esta misma geometría
            try:
                import memoria
                return memoria.correa_elegida(p, {"cumbrera": eje, "geo": geo})
            except Exception:                  # sin cálculo: queda el perfil supuesto
                return None
        cub["_elige"] = _elige
    els, sup, avisos = [], [], []
    cont = {}

    def nuevo(grupo, piso, forma, titulo, medidas, origen, pasaje=None, notas=(), esc=None, vano=None, ref=None, **kw):
        cont[grupo] = cont.get(grupo, 0) + 1
        e = {"id": f"{grupo}:{cont[grupo]}", "grupo": grupo, "piso": piso, "ref": ref, "forma": forma,
             "ficha": {"titulo": titulo, "medidas": medidas, "origen": origen, "pasaje_id": pasaje, "notas": list(notas),
                       "detalle": {"pais": pais, "esc": esc, "pisos": N, "vano": vano} if esc else None}, **kw}
        els.append(e)
        return e

    def recortar(q, n):
        """Quita la caja q de las piezas de ladrillo del piso n que toca (apoyo del dintel en la mampostería)."""
        for e in [e for e in els if e["grupo"] in ("muro", "divisorio") and e["piso"] == n and e["forma"]["tipo"] == "caja"
                  and all(e["forma"]["min"][i] < q["max"][i] - 1e-6 and q["min"][i] < e["forma"]["max"][i] - 1e-6 for i in range(3))]:
            k = els.index(e)
            nuevas = []
            for j, f in enumerate(_menos3(e["forma"], q)):
                if j == 0:
                    e2 = {**e, "forma": f}
                else:
                    cont[e["grupo"]] += 1
                    e2 = {**copy.deepcopy(e), "id": f"{e['grupo']}:{cont[e['grupo']]}", "forma": f}
                e2["ficha"] = copy.deepcopy(e["ficha"])
                e2["ficha"]["notas"].append("Pieza recortada por el apoyo de un dintel en la mampostería.")
                nuevas.append(e2)
            els[k:k + 1] = nuevas

    niv = {}
    muros = [m for m in p["muros"] if int(m["piso"]) <= N]
    vanos = [v for v in p.get("vanos", []) if int(v["piso"]) <= N]
    cols = [c for c in p.get("columnas", []) if int(c["piso"]) <= N]
    losa_h = _f(p["losa"]["h_mm"]) / 1000 if isinstance(p.get("losa"), dict) and p["losa"].get("h_mm") else None
    z = 0.0
    tipo_l, tipo_sup = _tipo_losa(p)
    for n in range(1, N + 1):
        nv = p["niveles"][str(n)]
        H, t = _f(nv["altura_libre"]), _f(nv["t"])
        if pe:
            esp = ESP.especificacion_pe(N, str(t), str(losa_h or LOSA))
            hv = losa_h or LOSA
            hv_txt = ("peralte = espesor de la losa del proyecto (E.070 20.4)" if losa_h
                      else f"peralte = espesor de losa supuesto {_m(LOSA)} (E.070 20.4 lo iguala a la losa de techo)")
            pas_v = "E070-2006#20.3-20.5"
        else:
            esp = ESP.especificacion_co(N, round(t * 1000))
            hv = float(next(i for i in esp["piezas"]["viga_de_amarre"] if i["campo"] == "altura mínima")["valor"]) / 1000
            hv_txt = "altura mínima de la especificación (20 000 mm² / espesor, ≥ 150 mm)"
            pas_v = "NSR10-TituloE#E.4.4"
        con_losa = n < N or p.get("tipo_cubierta") == "losa_concreto"
        hl = (losa_h or (PF_H if tipo_l == "placafacil" else LOSA)) if con_losa else 0.0
        niv[n] = {"z_base": z, "H": H, "t": t, "hv": hv, "hl": hl, "esp": esp, "hv_txt": hv_txt, "pas_v": pas_v}
        z += H + hv + hl
    if any(L["hl"] for L in niv.values()):
        if tipo_l == "placafacil" and not losa_h:
            sup.append(f"Losa PlacaFácil de {PF_H * 1000:.1f} mm (perfil 90 mm, bloquelón 77 mm y torta 40 mm, dato del fabricante): "
                       "el tipo más usado; el proyecto no declara su losa".replace(".", ",", 1))
        elif not losa_h:
            sup.append(f"Espesor de losa {_m(LOSA)}: el proyecto no lo trae (solo para dibujar)")
        if tipo_sup and tipo_l == "aligerada":
            sup.append("Losa aligerada: el proyecto no declara su losa (el tipo más usado en Perú)")
    sup.append(f"Ladrillo dibujado de {LADRILLO['largo'] * 100 - 1:.0f} × {LADRILLO['alto'] * 100 - 1:.0f} cm con junta de 1 cm: la app no conoce el ladrillo")

    # ---------------- muros (ladrillo), antepechos, dinteles y aberturas
    for n in range(1, N + 1):
        L = niv[n]
        mp = [m for m in muros if int(m["piso"]) == n]
        cp = [c for c in cols if int(c["piso"]) == n]
        its = [{"dir": d, "c": c, "a": a, "b": b, "w": L["t"], "m": m} for m in mp for d, c, a, b in [_seg(m)]]
        _uniones(its)
        for it in its:
            m, ivs = it["m"], _sin_columnas(it["ivs"], it["dir"], it["c"], it["w"], cp)
            est = bool(m.get("estructural"))
            largo = it["b"] - it["a"]
            for a, b in ivs:
                if b - a < 0.01:
                    continue
                nuevo("muro" if est else "divisorio", n, _caja(it["dir"], it["c"], a, b, L["t"], L["z_base"], L["z_base"] + L["H"]),
                      f"Muro {m['id']} ({'de carga' if est else 'divisorio'}, piso {n})",
                      [["Largo de esta pieza", _m(b - a)], ["Largo del muro en el plano", _m(largo)], ["Alto libre", _m(L["H"])],
                       ["Espesor", _m(L["t"])]], "dibujo",
                      notas=["Las columnetas y los encuentros se descuentan del ladrillo." if b - a < largo - 1e-3 else "",
                             "Ladrillo con medidas supuestas: solo para ver las hiladas."],
                      esc="muro" if est else None, ref=m["id"], mamposteria={"eje": it["dir"].lower()})
        for v in [v for v in vanos if int(v["piso"]) == n]:
            d, c, a, b = _seg(v)
            puerta = v.get("tipo") == "puerta"
            alto = _f(v.get("alto") or (2.1 if puerta else 1.2))
            alf = 0.0 if puerta else ALFEIZAR
            top = min(L["H"], alf + alto)
            ivs = _sin_columnas([(a, b)], d, c, L["t"], cp)
            nota_alf = [] if puerta else [f"Alféizar supuesto de {_m(ALFEIZAR)}: el proyecto no lo trae."]
            for s0, s1 in ivs:
                if s1 - s0 < 0.01:
                    continue
                if alf > 0:
                    nuevo("muro", n, _caja(d, c, s0, s1, L["t"], L["z_base"], L["z_base"] + alf),
                          f"Antepecho bajo la ventana {v['id']}", [["Largo", _m(s1 - s0)], ["Alto", _m(alf)], ["Espesor", _m(L["t"])]],
                          "supuesto", notas=nota_alf, esc="aberturas", vano="ventana", ref=v["id"], mamposteria={"eje": d.lower()})
                hd = L["H"] - top if L["H"] - top <= 0.30 else DINTEL
                junto = L["H"] - top <= 0.30                  # el dintel llega hasta la viga de amarre / solera
                va = "solera" if pe else "viga de amarre"
                bordes = ["muro" if any(abs(k_ - s_) <= 0.01 for k_ in (s0, s1)) else "columna" for s_ in (a, b)]
                ext, aps = [s0, s1], []
                if hd > 0.005:                                # apoyo en el bloque donde el borde no tiene columna (decisión de Sergio)
                    j_ = 0 if d == "X" else 1
                    z0d, z1d = L["z_base"] + top, L["z_base"] + top + hd
                    for k_, lado in ((0, -1), (1, 1)):
                        if bordes[k_] != "muro":
                            continue
                        cand = [e for e in els if e["grupo"] in ("muro", "divisorio") and e["piso"] == n and e["forma"]["tipo"] == "caja"
                                and e["forma"]["min"][1 - j_] - 1e-6 <= c <= e["forma"]["max"][1 - j_] + 1e-6
                                and e["forma"]["min"][2] < z1d - 1e-6 and e["forma"]["max"][2] > z0d + 1e-6
                                and abs((e["forma"]["max"][j_] if lado < 0 else e["forma"]["min"][j_]) - ext[k_]) < 0.011]
                        if not cand:
                            continue
                        ap = min(APOYO_DINTEL, min(e["forma"]["max"][j_] - e["forma"]["min"][j_] for e in cand) / 2)
                        q = _caja(d, c, min(ext[k_], ext[k_] + lado * ap), max(ext[k_], ext[k_] + lado * ap), L["t"], z0d, z1d)
                        recortar(q, n)
                        ext[k_] += lado * ap
                        aps.append(ap)
                if hd > 0.005:
                    e = nuevo("dintel", n, _caja(d, c, ext[0], ext[1], L["t"], L["z_base"] + top, L["z_base"] + top + hd),
                          f"Dintel sobre {'la puerta' if puerta else 'la ventana'} {v['id']}",
                          [["Luz del vano", _m(b - a)], ["Largo dibujado", _m(ext[1] - ext[0])], ["Alto (ilustrativo)", _m(hd)], ["Ancho", _m(L["t"]) + " (el del muro)"],
                           ["Apoyos", " y ".join(dict.fromkeys("columna" if x_ == "columna" else "mampostería" for x_ in bordes))]] +
                          ([["Apoyo en la mampostería", " y ".join(_m(x_) for x_ in aps) + " (ilustrativo; lo define el ingeniero)"]] if aps else []),
                          "supuesto",
                          pasaje=None if pe else "NSR10-TituloE#E.4.4",
                          notas=[(f"Llega hasta la {va}: dintel y {va} se funden en un solo elemento; " if junto else
                                  f"Dintel de {_m(DINTEL)} con muro encima hasta la {va}; ") +
                                 ("como hace de dintel, se diseña con el Título C sumando el acero de amarre (NSR-10 E.4.4.4.1)." if not pe else
                                  "su sección y acero los define el ingeniero (la E.070 no los fija)."),
                                 "Sección y acero ilustrativos: lo define el ingeniero." if pe else
                                 "Sección ilustrativa (el Título E no fija el dintel): lo define el ingeniero.",
                                 "" if not aps else f"Donde el vano no tiene columna, el dintel va simplemente apoyado sobre el bloque "
                                 f"(decisión de Sergio); apoyo dibujado de hasta {_m(APOYO_DINTEL)}, ilustrativo: lo define el ingeniero.",
                                 "" if pe else "Armado mínimo = el de una vigueta de la Tabla E.5.1-3 para la luz del vano (decisión de Sergio); "
                                 "el Título E no fija el dintel."],
                          esc="aberturas", vano=v.get("tipo"), ref=v["id"])
                    e["_linea"] = (d, c, ext[0], ext[1])
                    e["_luz"] = b - a
                txt_d = (f"dintel de {_m(hd)} {'hasta la ' + va if junto else 'y muro encima'}" if hd > 0.005 else
                         f"la {va} pasa justo encima y hace de dintel" + ("" if pe else " (E.4.4.4.1: se diseña con el Título C)"))
                if L["H"] - top - hd > 0.01:
                    nuevo("muro", n, _caja(d, c, s0, s1, L["t"], L["z_base"] + top + hd, L["z_base"] + L["H"]),
                          f"Muro sobre el dintel de {v['id']}", [["Largo", _m(s1 - s0)], ["Alto", _m(L["H"] - top - hd)]],
                          "supuesto", esc="aberturas", vano=v.get("tipo"), ref=v["id"], mamposteria={"eje": d.lower()})
                nuevo("abertura", n, _caja(d, c, s0, s1, 0.04, L["z_base"] + alf, L["z_base"] + top),
                      f"{'Puerta' if puerta else 'Ventana'} {v['id']}",
                      [["Ancho", _m(b - a)], ["Alto", _m(alto)]] + ([["Alféizar (supuesto)", _m(alf)]] if not puerta else []) +
                      [["Encima", txt_d]],
                      "dibujo", notas=nota_alf, esc="aberturas", vano=v.get("tipo"), ref=v["id"])

        # ---------------- columnas
        if pe:
            pc = {i["campo"]: i for i in L["esp"]["piezas"]["columna"]}
            minimo = f"ancho = espesor del muro; peralte ≥ {pc['peralte mínimo']['valor']} mm"
            pas_c = "E070-2006#20.3-20.5"
        else:
            pc = {i["campo"]: i for i in L["esp"]["piezas"]["columna"]}
            minimo = f"espesor = el del muro; área ≥ 20 000 mm² (peralte ≥ {pc['peralte mínimo']['valor']} mm con este muro)"
            pas_c = "NSR10-TituloE#E.4.3.2-E.4.3.4"
        for k, c in enumerate(cp, 1):
            x, y, bx, by = _f(c["x"]), _f(c["y"]), _f(c.get("bx") or 0.15), _f(c.get("by") or 0.15)
            nuevo("columna", n, {"tipo": "caja", "min": [x - bx / 2, y - by / 2, L["z_base"]], "max": [x + bx / 2, y + by / 2, L["z_base"] + L["H"]]},
                  f"{('Columneta', 'Columna de confinamiento')[ip]} en ({x:.2f}; {y:.2f}), piso {n}".replace(".", ","),
                  [["Sección", f"{bx * 100:.0f} × {by * 100:.0f} cm"], ["Alto", _m(L["H"])], ["Mínimo de norma", minimo]],
                  "dibujo" if c.get("bx") and c.get("by") else "supuesto", pasaje=pas_c,
                  notas=["Sección del plano. El acero y los estribos están en el detalle constructivo."],
                  esc="muro", ref=f"col:{n}:{x:.3f}:{y:.3f}")

        # ---------------- vigas de amarre / soleras
        est = [m for m in mp if m.get("estructural")]
        lv = _lineas(est, [v for v in vanos if int(v["piso"]) == n], cp, L["t"])
        _uniones(lv)
        L["vigas"] = []
        zv = L["z_base"] + L["H"]
        for it in lv:
            for a, b in it["ivs"]:
                if b - a < 0.01:
                    continue
                e = nuevo("viga", n, _caja(it["dir"], it["c"], a, b, L["t"], zv, zv + L["hv"]),
                          f"{('Viga de amarre', 'Solera')[ip]} sobre {', '.join(it['refs'][:3])}{'…' if len(it['refs']) > 3 else ''} (piso {n})",
                          [["Largo", _m(b - a)], ["Ancho", _m(L["t"])], ["Alto", _m(L["hv"])]], "especificación",
                          pasaje=L["pas_v"], notas=[L["hv_txt"], "Ancho igual al espesor del muro."], esc="muro", ref=it["refs"][0])
                e["_linea"] = (it["dir"], it["c"], a, b)
                L["vigas"].append(e)

    # ---------------- cimentación
    L1 = niv[1]
    est1 = [m for m in muros if int(m["piso"]) == 1 and m.get("estructural")]
    van1 = [v for v in vanos if int(v["piso"]) == 1]
    cim = p.get("cimentacion") if isinstance(p.get("cimentacion"), dict) else None
    if pe:
        b_c, h_c, hs = PE_CIM["ancho"], PE_CIM["alto"], PE_CIM["sobrecimiento"]
        sup.append(f"Cimiento corrido {_m(b_c)} × {_m(h_c)} y sobrecimiento de {_m(hs)}: ilustrativos (la E.070 no los fija; los dimensiona el ingeniero)")
        lin = _lineas(est1, van1, [], L1["t"])
        _uniones(lin)
        for it in lin:
            for a, b in it["ivs"]:
                nuevo("sobrecimiento", 1, _caja(it["dir"], it["c"], a, b, L1["t"], -hs, 0.0), "Sobrecimiento",
                      [["Largo", _m(b - a)], ["Ancho", _m(L1["t"])], ["Alto (ilustrativo)", _m(hs)]], "supuesto",
                      notas=["La E.070 no fija sus medidas: lo dimensiona el ingeniero. Estribos de columna @ 10 cm dentro (27.3 a.3)."],
                      pasaje="E070-2006#27.3-a.3", esc="muro", ref=it["refs"][0])
        lin = _lineas(est1, van1, [], b_c)
        _uniones(lin)
        for it in lin:
            for a, b in it["ivs"]:
                nuevo("cimiento", 1, _caja(it["dir"], it["c"], a, b, b_c, -hs - h_c, -hs), "Cimiento corrido",
                      [["Largo", _m(b - a)], ["Ancho (ilustrativo)", _m(b_c)], ["Alto (ilustrativo)", _m(h_c)]], "supuesto",
                      notas=["La E.070 no fija dimensiones de cimiento: lo dimensiona el ingeniero (E.050: estudio de suelos)."],
                      esc="muro", ref=it["refs"][0])
        terreno = -0.10
        sup.append("Nivel del terreno 0,10 m bajo el piso terminado: solo para dibujar")
    else:
        ce = {i["campo"]: i for i in ESP.especificacion_co(N, round(L1["t"] * 1000))["piezas"]["cimiento"]}
        if cim and cim.get("b_mm") and cim.get("h_mm"):
            b_c, h_c, ori = _f(cim["b_mm"]) / 1000, _f(cim["h_mm"]) / 1000, "dibujo"
        else:
            b_c, h_c, ori = float(ce["ancho"]["valor"]) / 1000, float(ce["altura"]["valor"]) / 1000, "especificación"
        if p.get("vigas_cimentacion"):
            lin = []
            for k, v in enumerate(p["vigas_cimentacion"]):
                d, c, a, b = _seg(v)
                lin.append({"dir": d, "c": c, "a": a, "b": b, "w": _f(v.get("b") or b_c), "refs": [f"viga de cimentación {k + 1}"]})
            ori_l = "las del proyecto"
        else:
            lin = _lineas(est1, van1, [], b_c)
            ori_l = "una bajo cada muro de carga del 1.er piso (supuesto)"
            sup.append("Vigas de cimentación: una bajo cada muro de carga del 1.er piso, corrida bajo las puertas (supuesto)")
        _uniones(lin)
        # E.2.2.4: fondo de la viga ≥ 500 mm bajo el piso terminado y, encima, un sobrecimiento que sobresale ≥ 80 mm
        F = _f(cim["fondo_mm"]) / 1000 if cim and cim.get("fondo_mm") else 0.50
        if not (cim and cim.get("fondo_mm")):
            sup.append("Fondo de la viga de cimentación a 500 mm bajo el piso terminado (mínimo de E.2.2.4): el proyecto no lo trae")
        hs = F - h_c if F - h_c >= 0.02 else 0.0
        if not hs:
            avisos.append(f"Con el fondo de {_mm(F)} y la viga de {_mm(h_c)} no queda alto para el sobrecimiento de E.2.2.4: "
                          "la viga se dibuja hasta el piso.")
        z_c = -max(F, h_c)
        for it in lin:
            for a, b in it["ivs"]:
                if b - a < 0.01:
                    continue
                e = nuevo("cimiento", 1, _caja(it["dir"], it["c"], a, b, it["w"], z_c, z_c + h_c), "Viga de cimentación",
                      [["Largo", _m(b - a)], ["Ancho", _m(it["w"])], ["Alto", _m(h_c)],
                       ["Acero mínimo", ce["acero longitudinal"]["valor"]], ["Estribos", ce["estribos"]["valor"]],
                       ["Fondo bajo el piso terminado", _mm(F) + ("" if cim and cim.get("fondo_mm") else " (mínimo de E.2.2.4)")]],
                      ori, pasaje="NSR10-TituloE#E.2.2.1",
                      notas=[f"Trazado: {ori_l}.", f"Medidas {'del proyecto' if ori == 'dibujo' else 'mínimas de la Tabla E.2.2-1'}.",
                             "Encima va el sobrecimiento (E.2.2.4), que es la pieza clara entre la viga y el muro."], esc="muro", ref=it["refs"][0])
                e["_linea"] = (it["dir"], it["c"], a, b)
        if hs:
            lso = _lineas(est1, van1, [], L1["t"])
            _uniones(lso)
            for it in lso:
                for a, b in it["ivs"]:
                    if b - a < 0.01:
                        continue
                    nuevo("sobrecimiento", 1, _caja(it["dir"], it["c"], a, b, L1["t"], -hs, 0.0), "Sobrecimiento de concreto simple",
                          [["Largo", _m(b - a)], ["Ancho", _m(L1["t"]) + " (el del muro, supuesto)"], ["Alto", _mm(hs)],
                           ["Fondo de la viga bajo el piso terminado", f"{_mm(F)} (mínimo 500 mm, E.2.2.4)"],
                           ["Sobresale del terreno", "≥ 80 mm (E.2.2.4)"],
                           ["Material", "concreto simple, sin acero propio (decisión del ingeniero; E.2.2.4 también admite mampostería "
                                        "confinada o reforzada)"]],
                          "especificación", pasaje="NSR10-TituloE#E.2.2.4",
                          notas=["Va entre la viga de cimentación y el muro de primer piso, y sobresale del terreno al menos 80 mm (E.2.2.4).",
                                 "Alto = fondo de la viga bajo el piso terminado menos el alto de la viga.",
                                 "E.2.2.4 dice: «El sobrecimiento debe anclarse debidamente a la cimentación mediante barras de "
                                 "refuerzo.» La norma pide anclaje con barras; la app lo dibuja en concreto simple por decisión del "
                                 "ingeniero (Sergio, 3-dic): solo lo atraviesan las barras de las columnetas. Lo confirma el ingeniero "
                                 "de la obra.",
                                 "La losa de contrapiso se aísla del sobrecimiento y no se conecta a la cimentación (E.2.2.5)."],
                          esc="muro", ref=it["refs"][0])
        sob = _f(cim["sobresale_mm"]) / 1000 if cim and cim.get("sobresale_mm") is not None else 0.08
        if not (cim and cim.get("sobresale_mm") is not None):
            sup.append("Terreno 80 mm bajo el piso terminado: el sobrecimiento sobresale el mínimo de E.2.2.4 (solo para dibujar)")
        terreno = -sob

    # ---------------- muros inclinados (4-dic, pedido de Sergio): mismas piezas que un muro a escuadra, como prismas en
    # planta: ladrillo entre columnas y vanos, antepecho, dintel y muro encima de cada vano, viga de amarre / solera y, en el
    # 1.er piso, cimentación debajo. Sin hiladas dibujadas ni acero en la viga: el acero de vigas inclinadas no se arma aquí.
    for m in [m for m in p.get("muros_inclinados") or [] if int(m["piso"]) <= N]:
        n, L_ = int(m["piso"]), niv[int(m["piso"])]
        x0, y0, x1, y1 = (_f(m[k]) for k in ("x0", "y0", "x1", "y1"))
        Lm = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / Lm, (y1 - y0) / Lm
        est = bool(m.get("estructural"))

        def franja(a, b, w, z0, z1):
            px_, py_ = -uy * w / 2, ux * w / 2
            pa, pb = (x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)
            pol = [[pa[0] + px_, pa[1] + py_], [pb[0] + px_, pb[1] + py_], [pb[0] - px_, pb[1] - py_], [pa[0] - px_, pa[1] - py_]]
            # ponytail: min/max = caja envolvente, para el código que busca piezas por caja (pie y nudo de columnas); en un
            # muro inclinado la envolvente es más grande que la pieza. Si eso molesta, buscar con el polígono.
            return {"tipo": "prisma", "eje": "z", "desde": z0, "hasta": z1, "poligono": pol,
                    "min": [min(q[0] for q in pol), min(q[1] for q in pol), z0], "max": [max(q[0] for q in pol), max(q[1] for q in pol), z1]}
        tapa = []                                            # columnas sobre el muro: se descuentan del ladrillo
        for c in cols:
            if int(c["piso"]) != n:
                continue
            xc, yc = _f(c["x"]), _f(c["y"])
            q, d = (xc - x0) * ux + (yc - y0) * uy, abs(-(xc - x0) * uy + (yc - y0) * ux)
            if d <= L_["t"] / 2 + 0.05 and -0.05 <= q <= Lm + 0.05:
                h_ = (abs(_f(c.get("bx") or 0.15) * ux) + abs(_f(c.get("by") or 0.15) * uy)) / 2
                tapa.append((max(q - h_, 0.0), min(q + h_, Lm)))
        vs = sorted(((_f(v["desde"]), _f(v["hasta"]), v) for v in m.get("vanos") or []), key=lambda t_: t_[0])

        def resta(ivs, quita):
            for qa, qb in sorted(quita):
                ivs = [r for a, b in ivs for r in ((a, min(b, qa)), (max(a, qb), b)) if r[1] - r[0] > 0.01]
            return ivs
        zb, H = L_["z_base"], L_["H"]
        nota = "Muro inclinado: se dibuja como un prisma, sin hiladas de ladrillo."
        for a, b in resta([(0.0, Lm)], tapa + [(va, vb) for va, vb, _ in vs]):
            nuevo("muro" if est else "divisorio", n, franja(a, b, L_["t"], zb, zb + H),
                  f"Muro inclinado {m['id']} ({'de carga' if est else 'divisorio'}, piso {n})",
                  [["Largo de esta pieza", _m(b - a)], ["Largo del muro", _m(Lm)], ["Alto libre", _m(H)], ["Espesor", _m(L_["t"])]],
                  "dibujo", notas=[nota, "Las columnetas se descuentan del ladrillo."], esc="muro" if est else None, ref=m["id"],
                  inclinado={"largo": b - a})
        va_ = "solera" if pe else "viga de amarre"
        for va, vb, v in vs:
            puerta = v.get("tipo") == "puerta"
            alto = _f(v.get("alto") or (2.1 if puerta else 1.2))
            alf = 0.0 if puerta else ALFEIZAR
            top = min(H, alf + alto)
            hd = H - top if H - top <= 0.30 else DINTEL
            for s0, s1 in resta([(va, vb)], tapa):
                if alf > 0:
                    nuevo("muro", n, franja(s0, s1, L_["t"], zb, zb + alf), f"Antepecho bajo la ventana {v['id']}",
                          [["Largo", _m(s1 - s0)], ["Alto", _m(alf)]], "supuesto", notas=[f"Alféizar supuesto de {_m(ALFEIZAR)}.", nota],
                          esc="aberturas", vano="ventana", ref=v["id"], inclinado={"largo": s1 - s0})
                if H - top - hd > 0.01:
                    nuevo("muro", n, franja(s0, s1, L_["t"], zb + top + hd, zb + H), f"Muro sobre el dintel de {v['id']}",
                          [["Largo", _m(s1 - s0)], ["Alto", _m(H - top - hd)]], "supuesto", notas=[nota],
                          esc="aberturas", vano=v.get("tipo"), ref=v["id"], inclinado={"largo": s1 - s0})
                nuevo("abertura", n, franja(s0, s1, 0.04, zb + alf, zb + top), f"{'Puerta' if puerta else 'Ventana'} {v['id']} (muro inclinado)",
                      [["Ancho", _m(vb - va)], ["Alto", _m(alto)]], "dibujo", esc="aberturas", vano=v.get("tipo"), ref=v["id"])
            if hd > 0.005:
                nuevo("dintel", n, franja(va, vb, L_["t"], zb + top, zb + top + hd), f"Dintel sobre {'la puerta' if puerta else 'la ventana'} {v['id']}",
                      [["Luz del vano", _m(vb - va)], ["Alto (ilustrativo)", _m(hd)]], "supuesto",
                      notas=["Sección y acero ilustrativos: lo define el ingeniero.",
                             f"{'Llega hasta la ' + va_ if H - top <= 0.30 else 'Muro encima hasta la ' + va_}."],
                      esc="aberturas", vano=v.get("tipo"), ref=v["id"])
        if est:
            for a, b in resta([(0.0, Lm)], tapa):
                nuevo("viga", n, franja(a, b, L_["t"], zb + H, zb + H + L_["hv"]),
                      f"{('Viga de amarre', 'Solera')[ip]} sobre el muro inclinado {m['id']} (piso {n})",
                      [["Largo", _m(b - a)], ["Ancho", _m(L_["t"])], ["Alto", _m(L_["hv"])]], "especificación", pasaje=L_["pas_v"],
                      notas=[L_["hv_txt"], "Acero no dibujado en vigas de muros inclinados: lo define el ingeniero."], esc="muro", ref=m["id"])
        if est and n == 1:
            if pe:
                nuevo("sobrecimiento", 1, franja(0.0, Lm, L_["t"], -hs, 0.0), f"Sobrecimiento bajo el muro inclinado {m['id']}",
                      [["Largo", _m(Lm)], ["Alto (ilustrativo)", _m(hs)]], "supuesto", notas=["La E.070 no fija sus medidas: lo dimensiona el ingeniero."],
                      esc="muro", ref=m["id"])
                nuevo("cimiento", 1, franja(0.0, Lm, b_c, -hs - h_c, -hs), f"Cimiento corrido bajo el muro inclinado {m['id']}",
                      [["Largo", _m(Lm)], ["Ancho (ilustrativo)", _m(b_c)], ["Alto (ilustrativo)", _m(h_c)]], "supuesto",
                      notas=["La E.070 no fija dimensiones de cimiento: lo dimensiona el ingeniero."], esc="muro", ref=m["id"])
            else:
                nuevo("cimiento", 1, franja(0.0, Lm, b_c, z_c, z_c + h_c), f"Viga de cimentación bajo el muro inclinado {m['id']}",
                      [["Largo", _m(Lm)], ["Ancho", _m(b_c)], ["Alto", _m(h_c)]], "supuesto", pasaje="NSR10-TituloE#E.2.2.1",
                      notas=["Supuesto: una viga bajo el muro inclinado de carga, con las medidas de las demás. Acero no dibujado."],
                      esc="muro", ref=m["id"])
                if hs:
                    nuevo("sobrecimiento", 1, franja(0.0, Lm, L_["t"], -hs, 0.0), f"Sobrecimiento bajo el muro inclinado {m['id']}",
                          [["Largo", _m(Lm)], ["Alto", _mm(hs)]], "especificación", pasaje="NSR10-TituloE#E.2.2.4", esc="muro", ref=m["id"])
    if p.get("muros_inclinados"):
        sup.append("Muros inclinados dibujados como prismas, sin hiladas de ladrillo; sin acero en su viga de amarre ni en su cimentación")

    # ---------------- losas de entrepiso (y de cubierta si es de concreto)
    def contornos(n):
        dg = (p.get("diafragmas") or {}).get(str(n))
        if dg:
            return [([[_f(a), _f(b)] for a, b in d["contorno"]], [[[_f(a), _f(b)] for a, b in h] for h in d.get("vacios", [])]) for d in dg], "dibujo"
        mn = [m for m in muros if int(m["piso"]) == n] or muros
        t = niv[n]["t"]
        xs = [_f(m[k]) for m in mn for k in ("x0", "x1")]
        ys = [_f(m[k]) for m in mn for k in ("y0", "y1")]
        x0, y0, x1, y1 = min(xs) - t / 2, min(ys) - t / 2, max(xs) + t / 2, max(ys) + t / 2
        return [([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], [])], "supuesto"

    for n in range(1, N + 1):
        L = niv[n]
        if L["hl"] <= 0:
            continue
        zl = L["z_base"] + L["H"] + L["hv"]
        cs, ori = contornos(n)
        tipo, tsup = _tipo_losa(p)
        med_t, pas_l, notas_t, ori_l = [], None, [], "dibujo" if losa_h else "supuesto"
        lz = _luz_losa(p, n)
        if pe:
            if lz:
                import metodos as MET
                hm = float(MET.e060_espesor_minimo(round(lz * 1000), "nervada" if tipo == "aligerada" else "maciza", "simple")["valor"])
                med_t = [["Luz corta mayor (a ejes)", _m(lz)], ["Espesor mínimo E.060 Tabla 9.1", f"{hm:.0f} mm (apoyo simple, lado seguro)"]]
                pas_l = "E060-2009#9.6.2.1-Tabla9.1"
                if L["hl"] * 1000 < hm - 0.5:
                    notas_t.append(f"AVISO: el espesor dibujado ({_mm(L['hl'])}) es menor que el mínimo de la Tabla 9.1 para esta luz; "
                                   "se dibuja tal cual: lo revisa el ingeniero.")
        elif tipo == "placafacil":
            import lamina as LA
            pf = LA.PLACAFACIL
            med_t = [["Perfil", f"PHR C {pf['perfil']['h']} × {pf['perfil']['b']} mm a {pf['sep_mm']} mm entre ejes (fabricante)"],
                     ["Bloquelón", "{largo} × {ancho} × {alto} mm sobre las aletas (fabricante)".format(**pf["bloquelon"])],
                     ["Torta", f"{pf['torta_mm'][0]} mm de concreto de {pf['concreto_mpa']} MPa con malla {pf['malla'][pf['torta_mm'][0]]} (fabricante)"],
                     ["Luz máxima", f"{_m(pf['luz_max'])}; puntales si pasa de {_m(pf['luz_sin_puntal'])} (fabricante)"]]
            if lz:
                med_t.insert(0, ["Luz corta mayor (a ejes)", _m(lz)])
                if lz > pf["luz_max"] + 1e-9:
                    notas_t.append(f"AVISO: la luz de {_m(lz)} pasa de {_m(pf['luz_max'])}: la PlacaFácil no sirve tal cual (viga intermedia "
                                   "o el ingeniero la diseña).")
            pas_l = "NSR10-TituloE#E.5.1.1-E.5.1.3"
            notas_t += ["DATO DEL FABRICANTE (Manual PlacaFácil Santafé, feb. 2026), no norma: se trata como placa prefabricada de "
                        "E.5.1.2 (c), con torta ≥ 25 mm y apoyo ≥ 20 mm en el muro.",
                        "Con «Acero» se ven los perfiles (sección simplificada a un rectángulo) y la malla de la torta; el bloquelón no se dibuja."]
        elif lz:
            hm = _minimo_co(tipo, lz)
            if hm:
                med_t = [["Luz corta mayor (a ejes)", _m(lz)], ["Espesor mínimo", f"{hm} mm (" + ("Tabla E.5.1-2 y L/20" if tipo == "maciza" else "Tabla E.5.1-3 y L/16") + ")"]]
                pas_l = "NSR10-TituloE#E.5.1.4" if tipo == "maciza" else "NSR10-TituloE#E.5.1.5"
                if L["hl"] * 1000 < hm - 0.5:
                    notas_t.append(f"AVISO: el espesor dibujado ({_mm(L['hl'])}) es menor que el mínimo de la norma ({hm} mm) para esta luz; "
                                   "se dibuja tal cual: súbalo o que el ingeniero lo justifique.")
        nombre_t = {"placafacil": "PlacaFácil (perfil metálico y bloquelón)", "aligerada": "aligerada, viguetas en una dirección",
                    "maciza": "maciza"}[tipo] + (" (el tipo más usado; el proyecto no la declara)" if tsup else "")
        for k, (pol, huecos) in enumerate(cs, 1):
            area = _poligono_area(pol) - sum(_poligono_area(h) for h in huecos)
            nuevo("losa", n, {"tipo": "prisma", "eje": "z", "poligono": pol, "huecos": huecos, "desde": zl, "hasta": zl + L["hl"]},
                  f"Losa {'de cubierta' if n == N else 'de entrepiso'} (nivel {n})",
                  [["Tipo", nombre_t], ["Área neta", f"{area:.1f} m²".replace(".", ",")],
                   ["Espesor", _m(L["hl"]) + (" (fabricante)" if tipo == "placafacil" and not losa_h else "" if losa_h else " (supuesto)")]] + med_t,
                  ori_l, pasaje=pas_l,
                  notas=[("Contorno del proyecto." if ori == "dibujo" else "Contorno supuesto: rectángulo exterior de los muros.")] + notas_t +
                        ([] if tipo == "placafacil" else
                         ["Se dibuja como un bloque de concreto; con «Acero» se ven las viguetas, la malla de la placa" +
                          (" y la torta inferior." if not pe else ".")]) +
                        ["Si la losa recibe la viga de amarre como dintel o apoyo, se diseña aparte (E.4.4.4.1)." if not pe else
                         "Espesor mínimo por luz: E.060 Tabla 9.1 (lo revisa el motor si el proyecto trae la losa)."],
                  esc="entrepiso", ref=f"diafragma {n}")

    # ---------------- cubierta liviana a dos aguas
    LN = niv[N]
    zt = LN["z_base"] + LN["H"] + LN["hv"]
    meta_cub = {"tipo": "losa" if p.get("tipo_cubierta") == "losa_concreto" else "dos_aguas"}
    if meta_cub["tipo"] == "dos_aguas" and LN["vigas"]:
        if p.get("cubierta_contorno"):
            cub = dict(cub, contorno=p["cubierta_contorno"])
        if p.get("cubierta_aguas") in (1, 2):
            cub = dict(cub, aguas=p["cubierta_aguas"])
        _cubierta(nuevo, LN, N, zt, cub, pais, ip, sup, avisos, meta_cub)
    _nudos(els, niv, N, nuevo)
    _acero(els, niv, pais, N, nuevo, sup, avisos, p)
    _contrapiso(p, niv, nuevo, sup, els, pais)

    # ---------------- propuestas y hallazgos
    if propuestas:
        for c in propuestas.get("columnas", []) if isinstance(propuestas, dict) else propuestas:
            n = int(c["piso"])
            if n > N:
                continue
            x, y, bx, by = _f(c["x"]), _f(c["y"]), _f(c.get("bx") or 0.15), _f(c.get("by") or 0.15)
            L = niv[n]
            nuevo("propuesta", n, {"tipo": "caja", "min": [x - bx / 2, y - by / 2, L["z_base"]], "max": [x + bx / 2, y + by / 2, L["z_base"] + L["H"]]},
                  "Columneta propuesta por la app", [["Sección", f"{bx * 100:.0f} × {by * 100:.0f} cm"], ["Piso", str(n)]],
                  "supuesto", notas=[c.get("motivo") or "Propuesta: no es parte del plano hasta que la acepte."], esc="muro")
        for m in propuestas.get("muros", []) if isinstance(propuestas, dict) else []:
            n = int(m["piso"])
            if n > N:
                continue
            d, c, a, b = _seg(m)
            L = niv[n]
            nuevo("propuesta", n, _caja(d, c, a, b, L["t"], L["z_base"], L["z_base"] + L["H"]), "Muro propuesto por la app",
                  [["Largo", _m(b - a)]], "supuesto", notas=[m.get("motivo") or "Propuesta: no es parte del plano hasta que la acepte."],
                  esc="muro")
    sin_ubic = _hallazgos(resultado, els, niv, nuevo) if resultado else []

    out = {"version": 1, "pais": pais, "pisos": N,
           "meta": {"grupos": [{"id": g, "nombre": NOMBRES[g][ip], "color": COLORES[g]} for g in NOMBRES],
                    "niveles": {n: {k: round(v, 4) for k, v in L.items() if k in ("z_base", "H", "t", "hv", "hl")} for n, L in niv.items()},
                    "cubierta": meta_cub, "ladrillo": LADRILLO, "terreno_z": round(terreno, 4),
                    "supuestos": sup, "avisos": avisos, "hallazgos_sin_ubicacion": sin_ubic}}
    for e in els:
        e.pop("_linea", None)
        e["ficha"]["notas"] = [x for x in e["ficha"]["notas"] if x]
        e["forma"] = _redondea(e["forma"])
    xs = [v for e in els if e["forma"]["tipo"] in ("caja", "prisma") for v in _vertices(e["forma"])]
    out["meta"]["envolvente"] = [round(min(v[i] for v in xs), 3) for i in range(3)] + [round(max(v[i] for v in xs), 3) for i in range(3)]
    out["elementos"] = els
    import cantidades                                     # marca de despiece en cada barra (la misma de app/cantidades.py)
    cantidades.marcar(out, p)
    return out


def _tipo_losa(p):
    """(tipo, supuesto) de la losa, con el criterio de la lámina (lamina.tipo_losa): el que declara el proyecto (CO: E5 = sí
    es maciza; losa_aligerada; PE: losa.tipo) o, si no declara, el más usado (decisión de Sergio, 3-dic): PlacaFácil en
    Colombia y aligerado en Perú."""
    lo = p.get("losa") if isinstance(p.get("losa"), dict) else {}
    if lo.get("tipo") in ("maciza", "aligerada"):
        return lo["tipo"], False
    if p["pais"] == "CO" and (p.get("declaraciones") or {}).get("E5") == "si":
        return "maciza", False
    if isinstance(p.get("losa_aligerada"), dict):
        return "aligerada", False
    return ("placafacil" if p["pais"] == "CO" else "aligerada"), True


def _panos(p, n):
    import lamina as LA                                   # mismos paños que la planta de losas de la lámina
    q = {**p, "muros": [{**m, "piso": int(m["piso"])} for m in p["muros"]],
         "vanos": [{**v, "piso": int(v["piso"])} for v in p.get("vanos") or []]}
    return LA.panos_losa(q, n)


def _luz_losa(p, n):
    """Mayor luz corta (a ejes) de los paños del nivel n, o None."""
    ps = _panos(p, n)
    return max(min(r[2] - r[0], r[3] - r[1]) for r in (q["rect"] for q in ps)) if ps else None


def _minimo_co(tipo, luz):
    """Colombia: espesor mínimo (mm) de la losa maciza (Tabla E.5.1-2 y L/20) o aligerada (Tabla E.5.1-3 y L/16) para la luz,
    con las tablas de la lámina; None fuera de tabla."""
    import lamina as LA
    tabla, div = (LA.MACIZA_CO, 20) if tipo == "maciza" else (LA.ALIG_CO, 16)
    f = LA._fila(tabla, luz)
    return max(f[1], math.ceil(luz * 1000 / div - 1e-9)) if f else None


def _placafacil(nuevo, padre, n, rect, por_x, luz, largo, t, zb, pf):
    """PlacaFácil (dato del fabricante, no norma): perfiles a lo largo de la luz corta del paño, a la separación del fabricante,
    apoyados 20 mm en la viga de amarre (E.5.1.2 c pide ≥ 20 mm), con su sección simplificada a un rectángulo, y la malla de la
    torta a media altura entre la cara superior del perfil y la de la losa. Grupo «perfil»: va dentro de la losa a propósito."""
    x0, y0, x1, y1 = rect
    pr, tor = pf["perfil"], pf["torta_mm"][0]
    h, b, sep = pr["h"] / 1000, pr["b"] / 1000, pf["sep_mm"] / 1000
    nv = max(1, round(largo / sep))
    s0, s1 = (x0, x1) if por_x else (y0, y1)
    s0, s1 = s0 + t / 2 - 0.020, s1 - t / 2 + 0.020
    for i in range(nv):
        c = (y0 if por_x else x0) + (i + 0.5) * largo / nv
        q0, q1 = ((s0, c), (s1, c)) if por_x else ((c, s0), (c, s1))
        if len(_en_losa(padre["forma"], (*q0, zb), (*q1, zb), m=0.0, minimo=0.0)) != 1:
            continue                                      # cae sobre un vacío de la losa
        mn = [s0, c - b / 2, zb] if por_x else [c - b / 2, s0, zb]
        mx = [s1, c + b / 2, zb + h] if por_x else [c + b / 2, s1, zb + h]
        e = nuevo("perfil", n, {"tipo": "caja", "min": mn, "max": mx}, f"Perfil PlacaFácil {pr['h']} mm (paño de {_m(luz)} de luz)",
                  [["Perfil", f"PHR C {pr['h']} × {pr['b']} mm, lámina de {pr['e']} mm".replace(".", ",") + " (fabricante)"],
                   ["Separación", f"{pf['sep_mm']} mm entre ejes (fabricante)"], ["Luz del paño (a ejes)", _m(luz)],
                   ["Apoyo en la viga de amarre", "20 mm (E.5.1.2 c: ≥ 20 mm; fabricante: 15 a 25 mm)"]],
                  "supuesto", pasaje="NSR10-TituloE#E.5.1.1-E.5.1.3",
                  notas=["DATO DEL FABRICANTE (Manual PlacaFácil Santafé, feb. 2026), no norma.",
                         "Sección simplificada a un rectángulo de 85 × 90 mm: el perfil real es una C con aletas donde apoya el bloquelón.",
                         f"Luz máxima del fabricante {_m(pf['luz_max'])}; puntales si pasa de {_m(pf['luz_sin_puntal'])} "
                         "(el fabricante permite retirarlos al día siguiente; E.5.1.2 c pide mantenerlos: lo decide el ingeniero)."],
                  esc="entrepiso")
        e["padre"] = padre["id"]
    zm = zb + (h + PF_H) / 2
    segs = []
    for d in ("X", "Y"):
        a0, a1, b0, b1 = (x0, x1, y0, y1) if d == "X" else (y0, y1, x0, x1)
        k = max(1, math.ceil((b1 - b0 - 0.06) / 0.15))
        for i in range(k + 1):
            c = b0 + 0.03 + (b1 - b0 - 0.06) * i / k
            P0, P1 = ((a0 + 0.03, c, zm), (a1 - 0.03, c, zm)) if d == "X" else ((c, a0 + 0.03, zm), (c, a1 - 0.03, zm))
            segs += [[round(v, 4) for v in Q0 + Q1] for Q0, Q1 in _en_losa(padre["forma"], P0, P1)]
    x = nuevo("acero", n, {"tipo": "rectas", "db": 0.004, "segs": segs}, f"Malla de la torta PlacaFácil · {pf['malla'][tor]}",
              [["Malla", f"{pf['malla'][tor]} en las dos direcciones (fabricante, torta de {tor} mm)"],
               ["Altura", "a media altura entre la cara superior del perfil y la de la torta"]], "supuesto",
              pasaje="NSR10-TituloE#E.5.1.1-E.5.1.3",
              notas=["DATO DEL FABRICANTE (Manual PlacaFácil Santafé, feb. 2026), no norma.",
                     "Se dibuja como malla electrosoldada continua (sin traslapos)."], esc="entrepiso")
    x["padre"] = padre["id"]


def _contrapiso(p, niv, nuevo, sup, els, pais):
    """Losa de contrapiso del 1.er piso, un paño por recinto de la planta del 1.er piso (los paños de la lámina), retirado de
    los ejes de los muros y recortado alrededor de toda pieza que cruce su espesor (muros, sobrecimientos, columnas): así
    vale con muros dibujados a la cara (Neiva). Cada paño es una pieza.
    Colombia: aislada del sobrecimiento (NSR-10 E.2.2.5, pasaje aprobado) y valores ILUSTRATIVOS de motor/contrapiso.py
    (ACI 332-10 y guías ACI): espesor, juntas de contracción y malla (sin malla si las juntas cumplen la Tabla 10.1).
    Perú (decisión de Sergio, 3-dic): la E.070 no regula el contrapiso; se dibuja sin cifras del ACI, con espesor ilustrativo
    y un solo paño por recinto."""
    co = pais == "CO"
    if co:
        try:
            import contrapiso as CP
        except ImportError:
            sup.append("Losa de contrapiso: no se dibuja (falta motor/contrapiso.py)")
            return False
        c = CP.contrapiso(pais)
        co = all(k in c for k in ("espesor_mm", "juntas_contraccion_m", "junta_aislamiento", "profundidad_junta_mm",
                                  "concreto_fc_MPa", "base_granular_mm", "refuerzo", "aislada_del_sobrecimiento", "barrera_vapor"))
    if co:                                                # guarda: sin cifras del módulo, se dibuja ilustrativa (rama de abajo)
        h, s = c["espesor_mm"]["valor"] / 1000, c["juntas_contraccion_m"]["valor"]
        ja, cj = c["junta_aislamiento"]["valor"] / 1000, 0.006    # junta de aislamiento; ancho dibujado del corte de disco
        pas = "NSR10-TituloE#E.2.2.5"
        med = [["Espesor", _mm(h)], ["Juntas de contracción", f"a {_m(s)} como máximo, profundidad ≥ {c['profundidad_junta_mm']['valor']} mm"],
               ["Junta de aislamiento", f"{c['junta_aislamiento']['valor']} mm contra muros, sobrecimientos y columnas"],
               ["Concreto", f"f'c ≥ {c['concreto_fc_MPa']['valor']:g} MPa".replace(".", ",")],
               ["Base granular", f"{c['base_granular_mm']['valor']} mm (no se dibuja)"],
               ["Refuerzo", "sin malla (juntas dentro de la Tabla 10.1)" if not c["refuerzo"]["valor"] else c["refuerzo"]["texto"]]]
        notas = [c["aislada_del_sobrecimiento"]["texto"] + " (pasaje aprobado)",
                 "Espesor, juntas, concreto, base y refuerzo son ILUSTRATIVOS: ninguna norma del corpus los fija para la vivienda "
                 "(guía: " + "; ".join(sorted({c[k]["fuente"] for k in ("espesor_mm", "juntas_contraccion_m", "refuerzo")})) + ").",
                 c["barrera_vapor"]["texto"], "Las juntas se dibujan como ranuras de 6 mm; cada paño entre juntas es una pieza."]
        titulo = "Losa de contrapiso (paño entre juntas)"
    else:
        h, s, ja, cj, pas = 0.10, None, 0.0, 0.0, None
        med = [["Espesor", _mm(h) + " (ilustrativo)"]]
        notas = ["La E.070 no regula el contrapiso: espesor ilustrativo; lo define el ingeniero." if pais == "PE" else
                 "motor/contrapiso.py no trae sus cifras: espesor ilustrativo; lo define el ingeniero.",
                 "La E.060 (8.12.1) solo dice que el falso piso no cuenta como sección resistente salvo que se vacíe monolítico "
                 "(sin pasaje aprobado en el corpus).", "Juntas y refuerzo: no se dibujan (lo define el ingeniero)."]
        titulo = "Losa de contrapiso (ilustrativa)"
    t = niv[1]["t"]
    obst = [(e["forma"]["min"][0] - ja, e["forma"]["min"][1] - ja, e["forma"]["max"][0] + ja, e["forma"]["max"][1] + ja)
            for e in els if e["grupo"] in ("columna", "sobrecimiento", "muro", "divisorio", "cimiento") and e["piso"] == 1
            and e["forma"]["tipo"] == "caja" and e["forma"]["min"][2] < 0.0 + 1e-6 and e["forma"]["max"][2] > -h - 1e-6]
    k = 0
    for q in _panos(p, 1):
        x0, y0, x1, y1 = q["rect"]
        x0, y0, x1, y1 = x0 + t / 2 + ja, y0 + t / 2 + ja, x1 - t / 2 - ja, y1 - t / 2 - ja
        if x1 - x0 < 0.3 or y1 - y0 < 0.3:
            continue
        nx, ny = (math.ceil((x1 - x0) / s - 1e-9), math.ceil((y1 - y0) / s - 1e-9)) if s else (1, 1)
        while s and max((x1 - x0) / nx, (y1 - y0) / ny) / min((x1 - x0) / nx, (y1 - y0) / ny) > 1.5 + 1e-9:   # §10.5.2 (c)
            if (x1 - x0) / nx > (y1 - y0) / ny:
                nx += 1
            else:
                ny += 1
        dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                r = [(x0 + i * dx + (cj / 2 if i else 0), y0 + j * dy + (cj / 2 if j else 0),
                      x0 + (i + 1) * dx - (cj / 2 if i < nx - 1 else 0), y0 + (j + 1) * dy - (cj / 2 if j < ny - 1 else 0))]
                for cc in obst:
                    r = [o for a in r for o in _menos(a, cc)]
                for a in r:
                    if a[2] - a[0] < 0.05 or a[3] - a[1] < 0.05:
                        continue
                    k += 1
                    nuevo("contrapiso", 1, {"tipo": "caja", "min": [a[0], a[1], -h], "max": [a[2], a[3], 0.0]}, titulo,
                          med + ([["Paño", f"{_m(dx)} × {_m(dy)}"]] if co else []), "supuesto", pasaje=pas, notas=notas)
    sup.append(f"Losa de contrapiso: {_mm(h)}, juntas a {_m(s)} como máximo, aislada de muros y columnas "
               f"({c['junta_aislamiento']['valor']} mm); valores ilustrativos de motor/contrapiso.py (guías ACI), no norma" if co else
               f"Losa de contrapiso de {_mm(h)}, ilustrativa: " + ("la E.070 no la regula" if pais == "PE" else
                                                         "motor/contrapiso.py no trae sus cifras") + "; lo define el ingeniero")
    return k


def _menos3(f, q):
    """Caja f menos la caja q (formas {"min", "max"}): hasta 6 cajas que no se solapan."""
    lo, hi, out = list(f["min"]), list(f["max"]), []
    for i in range(3):
        if q["min"][i] > lo[i] + 1e-6:
            a, b = list(lo), list(hi); b[i] = q["min"][i]; out.append({"tipo": "caja", "min": a, "max": b}); lo[i] = q["min"][i]
        if q["max"][i] < hi[i] - 1e-6:
            a, b = list(lo), list(hi); a[i] = q["max"][i]; out.append({"tipo": "caja", "min": a, "max": b}); hi[i] = q["max"][i]
    return [o for o in out if all(o["max"][k] - o["min"][k] > 1e-4 for k in range(3))]


def _menos(r, q):
    """Rectángulo r = (x0, y0, x1, y1) menos q: hasta 4 rectángulos."""
    x0, y0, x1, y1 = r
    a0, b0, a1, b1 = max(x0, q[0]), max(y0, q[1]), min(x1, q[2]), min(y1, q[3])
    if a1 - a0 <= 1e-6 or b1 - b0 <= 1e-6:
        return [r]
    out = [(x0, y0, a0, y1), (a1, y0, x1, y1), (a0, y0, a1, b0), (a0, b1, a1, y1)]
    return [o for o in out if o[2] - o[0] > 1e-3 and o[3] - o[1] > 1e-3]


def _nudos(els, niv, N, nuevo):
    """La columna sube hasta la cara superior de la viga (y de la losa): el concreto del nudo que no cubren las vigas de
    amarre ni la losa (columna más ancha que el muro) se agrega como parte de la columna, sin solaparse con nada."""
    for e in [e for e in els if e["grupo"] == "columna"]:
        n, f = e["piso"], e["forma"]
        L = niv[n]
        zv0, zv1 = L["z_base"] + L["H"], L["z_base"] + L["H"] + L["hv"]
        vig = [g["forma"] for g in els if g["grupo"] == "viga" and g["piso"] == n]
        bandas = [(zv0, zv1, [(v["min"][0], v["min"][1], v["max"][0], v["max"][1]) for v in vig])]
        los = [g["forma"] for g in els if g["grupo"] == "losa" and g["piso"] == n]
        if los:
            cajas = [(min(x for x, _ in l["poligono"]), min(y for _, y in l["poligono"]), max(x for x, _ in l["poligono"]),
                      max(y for _, y in l["poligono"])) for l in los]
            bandas.append((los[0]["desde"], los[0]["hasta"], cajas))
        cx, cy = (f["min"][0] + f["max"][0]) / 2, (f["min"][1] + f["max"][1]) / 2
        sob = [g["forma"] for g in els if g["grupo"] == "sobrecimiento"] if n == 1 else []
        if any(q["min"][0] - 1e-6 <= cx <= q["max"][0] + 1e-6 and q["min"][1] - 1e-6 <= cy <= q["max"][1] + 1e-6 for q in sob):
            # la columna nace en la cimentación: en el alto del sobrecimiento, lo que no cubre el sobrecimiento es columna
            bandas.append((min(q["min"][2] for q in sob), 0.0, [(q["min"][0], q["min"][1], q["max"][0], q["max"][1]) for q in sob]))
        for z0, z1, tapas in bandas:
            rs = [(f["min"][0], f["min"][1], f["max"][0], f["max"][1])]
            for q in tapas:
                rs = [o for r in rs for o in _menos(r, q)]
            for r in rs:
                x = nuevo("columna", n, {"tipo": "caja", "min": [r[0], r[1], z0], "max": [r[2], r[3], z1]},
                          e["ficha"]["titulo"] + (" · parte en el sobrecimiento" if z1 <= 1e-9 else " · parte en el nudo"),
                          [["Medidas", f"{(r[2] - r[0]) * 100:.1f} × {(r[3] - r[1]) * 100:.1f} cm".replace(".", ",")]], e["ficha"]["origen"],
                          pasaje=e["ficha"]["pasaje_id"], notas=["La columna sube hasta la cara superior de la viga y de la losa; "
                                                                 "esta es la parte que no queda dentro de ellas."], esc="muro", ref=e["ref"])
                x["nudo_de"] = e["id"]


def _cortes(pol, k, v):
    """Tramos [(a, b)] de la recta «coordenada k = v» dentro del polígono ortogonal `pol` [(c0, c1)], a lo largo de la otra
    coordenada (regla par-impar con los lados perpendiculares a la recta)."""
    o = 1 - k
    xs = sorted(p[o] for p, q in zip(pol, pol[1:] + pol[:1])
                if abs(p[o] - q[o]) < 1e-9 and min(p[k], q[k]) < v < max(p[k], q[k]))
    return [(a, b) for a, b in zip(xs[::2], xs[1::2]) if b - a > 1e-6]


def _cubierta(nuevo, LN, N, zt, cub, pais, ip, sup, avisos, meta):
    """Cubierta liviana de una o dos aguas sobre el último piso. Se arma sobre el rectángulo envolvente de la mancha
    (`contorno`, o el de las vigas de amarre si no hay) con la cumbrera paralela a su lado largo (o la pedida), y se recorta
    a la mancha más los aleros: teja, cuchillas, vigas de cierre y correas (cada correa en los tramos que caen dentro).
    Cuchillas de ladrillo y viga de cierre inclinada en cada línea de muro perpendicular a la cumbrera bajo la mancha;
    correas apoyadas en las vigas de cierre, con una correa en cada borde recortado paralelo a ellas (también en los
    quiebres); teja encima. Coordenadas locales: l a lo largo de la cumbrera, s a lo ancho."""
    vs = [e["forma"] for e in LN["vigas"]]
    contorno = cub.get("contorno")
    if contorno:
        X0, Y0 = min(q[0] for q in contorno), min(q[1] for q in contorno)
        X1, Y1 = max(q[0] for q in contorno), max(q[1] for q in contorno)
    else:
        X0, Y0 = min(f["min"][0] for f in vs), min(f["min"][1] for f in vs)
        X1, Y1 = max(f["max"][0] for f in vs), max(f["max"][1] for f in vs)
        contorno = [[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1]]
    aguas = 1 if cub.get("aguas") == 1 else 2
    pedida = cub.get("cumbrera") or "auto"
    largo_x = (X1 - X0 >= Y1 - Y0) if pedida not in ("x", "y") else pedida == "x"
    eje = "x" if largo_x else "y"                      # cumbrera (o borde alto, con un agua) paralela a este eje
    L0, L1, S0, S1 = (X0, X1, Y0, Y1) if largo_x else (Y0, Y1, X0, X1)
    M = [(float(q[0]), float(q[1])) if largo_x else (float(q[1]), float(q[0])) for q in contorno]   # mancha en (l, s)
    pend, t, hc = cub["pendiente"], LN["t"], LN["hv"]
    cos, sin = 1 / math.hypot(1, pend), pend / math.hypot(1, pend)
    if aguas == 2:
        mid, W2 = (S0 + S1) / 2, (S1 - S0) / 2
        r = lambda s: zt + pend * (W2 - abs(s - mid))
        lados = (-1, 1)
    else:                                              # un agua: alto en S1 (como la mitad «izquierda» de unas dos aguas)
        mid, W2 = S1, S1 - S0
        r = lambda s: zt + pend * (s - S0)
        lados = (-1,)
    if cub.get("_elige"):
        cub["correa"] = {**cub["correa"], **(cub["_elige"](eje, (zt, r(mid))) or {})}
    cr = cub["correa"]
    h, b = cr["h_mm"] / 1000, cr["b_mm"] / 1000
    meta.update({"cumbrera": eje, "cumbrera_pedida": pedida, "pendiente": pend, "z_alero": round(zt, 4), "z_cumbrera": round(r(mid), 4),
                 "correa": cr, "separacion_m": cub["separacion_m"], "origen": "supuesto", "aguas": aguas,
                 "contorno": [[round(float(q[0]), 4), round(float(q[1]), 4)] for q in contorno], "contorno_propio": bool(cub.get("contorno"))})
    sup.append(f"Cubierta a {'dos aguas' if aguas == 2 else 'un agua (alto en el lado ' + ('y' if largo_x else 'x') + ' mayor)'} con "
               f"pendiente de {pend * 100:.0f} %, {'cumbrera' if aguas == 2 else 'borde alto'} paralelo al eje {eje}"
               f"{' (lado largo)' if pedida not in ('x', 'y') else ' (pedida)'}"
               f"{'; mancha del proyecto (cubierta_contorno)' if cub.get('contorno') else ''}; correas "
               f"{cr['h_mm']:.0f} × {cr['b_mm']:.0f} × {cr['e_mm']:g} mm a {cub['separacion_m']:.2f} m; aleros de "
               f"{cub['alero_m']:.2f} m y {cub['alero_frontal_m']:.2f} m; teja termoacústica: todo supuesto, lo diseña la memoria de la cubierta".replace(".", ","))
    dentro_s = lambda c: _union([q for d in (-0.45 * t, 0.0, 0.45 * t) for q in _cortes(M, 0, c + d)])   # tramos en s bajo la mancha
    # líneas perpendiculares a la cumbrera (dirección del muro = la del ancho s)
    d_perp = "Y" if largo_x else "X"
    lineas = {}
    for e in LN["vigas"]:
        d, c, a, bb = e["_linea"]
        if d == d_perp:
            k = next((k for k in lineas if abs(k - c) <= TOL), c)
            lineas.setdefault(k, []).append((a, bb, e))
    apoyos = []                                          # (l, s0, s1) de cada viga de cierre
    e0, e1 = mid - (W2 - hc / pend), mid + (W2 - hc / pend)
    for c, tramos in sorted(lineas.items()):
        p_, q_ = min(a for a, _, _ in tramos), max(bb for _, bb, _ in tramos)
        # cada extremo llega hasta la cara lejana de la viga perpendicular en la que termina (esquina o T)
        for g in LN["vigas"]:
            d, cg, ga, gb = g["_linea"]
            if d != d_perp and ga - TOL <= c <= gb + TOL:
                if p_ - t - TOL <= cg <= p_ + TOL:
                    p_ = min(p_, cg - t / 2)
                if q_ - TOL <= cg <= q_ + t + TOL:
                    q_ = max(q_, cg + t / 2)
        ref = tramos[0][2]["ref"]
        lmin, lmax = c - t / 2, c + t / 2
        for ma, mb in dentro_s(c):                       # solo bajo la mancha
            pa, qa = max(S0, p_, ma), min(S1, q_, mb)
            if qa - pa < 0.6:
                continue
            a, bb = max(pa, e0), min(qa, e1)
            if bb - a > 0.05:
                pol = [[a, zt], [bb, zt], [bb, r(bb) - hc]] + ([[mid, r(mid) - hc]] if a < mid < bb else []) + [[a, r(a) - hc]]
                nuevo("cuchilla", N, {"tipo": "prisma", "eje": eje, "poligono": pol, "desde": lmin, "hasta": lmax},
                      f"Cuchilla sobre {ref}", [["Base", f"{bb - a:.2f} m".replace(".", ",")], ["Alto máximo", _m(max(y for _, y in pol) - zt)],
                                              ["Espesor", _m(t)]], "supuesto",
                      notas=["Ladrillo sobre la viga de amarre del muro, hasta la viga de cierre. Forma según la pendiente supuesta.",
                             "Con muro de carga debajo: si no lo hay, no se dibuja cuchilla."], esc="parapeto",
                      mamposteria={"eje": "y" if eje == "x" else "x"}, apoyo_z=zt)
            for u0, u1 in ((pa, min(qa, mid)), (max(pa, mid), qa)):
                if u1 - u0 < 0.02:
                    continue
                bot = lambda s: max(zt, r(s) - hc)
                pts = [[u0, bot(u0)]]
                for e_ in (e0, e1):
                    if u0 + 1e-6 < e_ < u1 - 1e-6:
                        pts.append([e_, bot(e_)])
                pts += [[u1, bot(u1)], [u1, r(u1)], [u0, r(u0)]]
                pol = [q for i, q in enumerate(pts) if i == 0 or abs(q[0] - pts[i - 1][0]) + abs(q[1] - pts[i - 1][1]) > 1e-6]
                if abs(pol[-1][0] - pol[0][0]) + abs(pol[-1][1] - pol[0][1]) < 1e-6:
                    pol.pop()
                nuevo("viga_cierre", N, {"tipo": "prisma", "eje": eje, "poligono": pol, "desde": lmin, "hasta": lmax},
                      f"Viga de cierre inclinada sobre {ref}", [["Largo en planta", _m(u1 - u0)], ["Ancho", _m(t)], ["Alto", _m(hc)]],
                      "supuesto", notas=["Sección igual a la viga de amarre del piso (supuesto): amarra la cuchilla y recibe las correas."],
                      esc="parapeto")
                apoyos.append((c, u0, u1))
    if len({c for c, _, _ in apoyos}) < 2:
        avisos.append("La cubierta tiene menos de dos muros perpendiculares a la cumbrera donde apoyar las correas.")
    # bordes de la mancha perpendiculares a las correas: la teja y las correas apoyan en una cuchilla o viga de cierre
    for (pa, pb) in zip(M, M[1:] + M[:1]):
        if abs(pa[0] - pb[0]) > 1e-9:
            continue                                     # borde paralelo a las correas: lleva correa de borde
        lb_, sa, sb = pa[0], min(pa[1], pb[1]), max(pa[1], pb[1])
        cub_ = _union([(max(u0, sa), min(u1, sb)) for c, u0, u1 in apoyos if abs(c - lb_) <= t + TOL and min(u1, sb) > max(u0, sa)])
        falta = (sb - sa) - sum(y - x for x, y in cub_)
        if falta > 0.3:
            otro = "y" if eje == "x" else "x"
            f2 = lambda v: f"{v:.2f}".replace(".", ",")
            avisos.append(f"Borde sin apoyo: con la cumbrera paralela al eje {eje}, el borde {eje} = {f2(lb_)} m de la cubierta "
                          f"({otro} de {f2(sa)} a {f2(sb)} m) no tiene muro de carga perpendicular debajo en {f2(falta)} m: no hay "
                          "cuchilla ni viga de cierre ahí y las correas quedan en voladizo.")
    # correas: a lo largo de la cumbrera, sobre la línea de la pendiente; una en cada borde recortado paralelo a ellas
    sep_h = cub["separacion_m"] * cos
    off = b / 2 * cos + 0.01
    bordes = []                                          # s de las correas de borde (lado de adentro del borde)
    for (pa, pb) in zip(M, M[1:] + M[:1]):
        if abs(pa[1] - pb[1]) > 1e-9 or abs(pa[1] - S0) < 1e-6 or abs(pa[1] - S1) < 1e-6:
            continue
        sl, lm = pa[1], (pa[0] + pb[0]) / 2
        adentro = 1 if _en_pol(M, (lm, sl + 0.01)) else -1
        bordes.append(sl + adentro * off)
    sin_apoyo, voladizo = 0, 0
    for lado in lados:
        s_ini = mid + lado * cub["correa_cumbrera_m"]
        s_fin = (S0 if lado < 0 else S1) - lado * off
        lo_, hi_ = sorted((s_ini, s_fin))
        fijas = sorted({round(v, 4) for v in [s_ini, s_fin] + [v for v in bordes if lo_ < v < hi_]})
        pos, fij = [], set()
        for x, y in zip(fijas, fijas[1:]):
            n = max(1, math.ceil((y - x) / sep_h - 1e-9))
            pos += [x + (y - x) * k / n for k in range(n)]
        pos.append(fijas[-1])
        fij = {v for v in fijas if v not in (round(s_ini, 4), round(s_fin, 4))}
        pos = sorted(pos, key=lambda v: -lado * v)       # desde la cumbrera hacia el alero
        for k, sc in enumerate(pos):
            u = (-lado * cos, sin)                       # hacia la cumbrera
            nn = (-u[1], u[0]) if lado < 0 else (u[1], -u[0])
            if nn[1] < 0:
                nn = (-nn[0], -nn[1])
            P = (sc, r(sc))
            pol = [[P[0] - u[0] * b / 2, P[1] - u[1] * b / 2], [P[0] + u[0] * b / 2, P[1] + u[1] * b / 2],
                   [P[0] + u[0] * b / 2 + nn[0] * h, P[1] + u[1] * b / 2 + nn[1] * h],
                   [P[0] - u[0] * b / 2 + nn[0] * h, P[1] - u[1] * b / 2 + nn[1] * h]]
            tramos = _union([q for d in (-off, 0.0, off) for q in _cortes(M, 1, sc + d)])
            borde = any(abs(sc - v) < 1e-3 for v in fij)
            for j, (ta, tb) in enumerate(tramos):
                la, lb = ta - cub["alero_frontal_m"], tb + cub["alero_frontal_m"]
                sop = sorted(c for c, u0, u1 in apoyos if u0 - 1e-6 <= sc - b / 2 * cos and sc + b / 2 * cos <= u1 + 1e-6
                             and la - 1e-6 <= c <= lb + 1e-6)
                luces = [y - x for x, y in zip(sop, sop[1:])]
                vol = max(sop[0] - la, lb - sop[-1]) if sop else lb - la
                if len(sop) < 2:
                    sin_apoyo += 1
                elif vol > cub["alero_frontal_m"] + t + 0.05:
                    voladizo += 1
                nombre = f"Correa {'izquierda' if lado < 0 else 'derecha'} {k + 1}" if aguas == 2 else f"Correa {k + 1}"
                nuevo("correa", N, {"tipo": "prisma", "eje": eje, "poligono": pol, "desde": la, "hasta": lb},
                      nombre + (f", tramo {j + 1}" if len(tramos) > 1 else "") + (" (de borde)" if borde else ""),
                      [["Perfil (elegido en la memoria)" if cr.get("de_memoria") else "Perfil (supuesto)", f"{cr['nombre']} {cr['h_mm']:.0f} × {cr['b_mm']:.0f} × {cr['e_mm']:g} mm"],
                       ["Largo", _m(lb - la)], ["Apoyos", str(len(sop))],
                       ["Luz mayor entre apoyos", _m(max(luces)) if luces else "—"],
                       ["Voladizo mayor", _m(vol) if sop else "—"],
                       ["Separación entre correas (supuesta)", _m(cub["separacion_m"])]],
                      "supuesto", notas=["Perfil y separación supuestos: los fija la memoria de cálculo de la cubierta."] +
                      (["Correa de borde: va en el borde recortado de la cubierta (o en su quiebre) para apoyar la teja."] if borde else []) +
                      ([] if len(sop) >= 2 else ["Menos de dos apoyos: falta un muro o una viga donde apoyar esta correa."]),
                      apoyos=[round(x, 4) for x in sop], s=round(sc, 4), luz=round(max(luces), 4) if luces else None, borde=borde)
    if sin_apoyo:
        avisos.append(f"{sin_apoyo} correa(s) con menos de dos apoyos: el plano no tiene muros de carga perpendiculares a la cumbrera bajo toda la cubierta.")
    if voladizo:
        avisos.append(f"{voladizo} correa(s) con un voladizo mayor que el alero: falta una cuchilla o viga de cierre en un borde de la cubierta.")
    # teja: la mancha en celdas, cada celda con alero en sus lados de borde, sin solaparse; luego partida en la cumbrera
    e = cub["teja_m"]
    ls_, ss_ = sorted({q[0] for q in M}), sorted({q[1] for q in M})
    celdas = [(l0, s0, l1, s1) for l0, l1 in zip(ls_, ls_[1:]) for s0, s1 in zip(ss_, ss_[1:])
              if _en_pol(M, ((l0 + l1) / 2, (s0 + s1) / 2))]
    adentro = lambda l, s_: _en_pol(M, (l, s_))
    piezas = []
    for i, (l0, s0, l1, s1) in enumerate(celdas):
        lc, sc_ = (l0 + l1) / 2, (s0 + s1) / 2
        caja = (l0 - (cub["alero_frontal_m"] if not adentro(l0 - 0.01, sc_) else 0), s0 - (cub["alero_m"] if not adentro(lc, s0 - 0.01) else 0),
                l1 + (cub["alero_frontal_m"] if not adentro(l1 + 0.01, sc_) else 0), s1 + (cub["alero_m"] if not adentro(lc, s1 + 0.01) else 0))
        partes = [caja]
        for q in piezas + [c_ for j, c_ in enumerate(celdas) if j != i]:
            partes = [o for p_ in partes for o in _menos(p_, q)]
        piezas += partes
    rb = lambda s: r(s) + h / cos
    nt = 0
    for (la, sa, lb, sb) in piezas:
        for a, bb in (((sa, min(sb, mid)), (max(sa, mid), sb)) if aguas == 2 else ((sa, sb),)):
            if bb - a < 1e-3:
                continue
            nt += 1
            lado = -1 if aguas == 1 or bb <= mid + 1e-9 else 1
            pol = [[a, rb(a) + e / cos], [bb, rb(bb) + e / cos], [bb, rb(bb)], [a, rb(a)]]
            nuevo("teja", N, {"tipo": "prisma", "eje": eje, "poligono": pol, "desde": la, "hasta": lb},
                  f"Teja termoacústica, agua {'izquierda' if lado < 0 else 'derecha'}" if aguas == 2 else "Teja termoacústica, un agua",
                  [["Pendiente (supuesta)", f"{pend * 100:.0f} %"], ["Largo del agua en planta", _m(bb - a)],
                   ["Largo a lo largo de la cumbrera", _m(lb - la)]], "supuesto",
                  notas=["Teja dibujada semitransparente y con espesor representativo.", "Aleros supuestos."])
    meta["tejas"] = nt


# ---------------------------------------------------------------- acero de refuerzo
# Reglas de armado (deterministas):
#  · barras longitudinales rectas, en su posición nominal (recubrimiento + estribo + db/2), sin quiebres: los cruces entre
#    barras de elementos distintos (columna-viga, viga-viga) se resuelven en obra (decisión de Sergio, 2-dic-2026).
#  · solo se doblan lo que pide la norma: estribos con gancho de 135° + 6 db y ganchos/anclajes de extremo (rotulados como
#    supuesto donde la norma no los fija). Dentro de una misma pieza sí se evita que sus barras se crucen.
#  · recubrimiento medido al estribo = el de la especificación; la barra se apoya en el doblez del estribo
#    (mismas cuentas que 03_diseno/esquemas_3d/detalles_3d.html: radio de doblez del estribo 2,5 db).
#  · los estribos no van dentro de columnas ni de nudos; un ancla, gancho o estribo que no cabe se rotula en la ficha.
SQ = math.sqrt(0.5)
CRUCES = "Los cruces entre barras de elementos distintos se resuelven en obra."
CONCRETO = {"columna", "viga", "dintel", "cimiento", "sobrecimiento", "losa"}


def _add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _nrm(a):
    return math.sqrt(_dot(a, a))


def _dseg(p1, q1, p2, q2):
    """Distancia mínima entre dos segmentos 3D (Ericson, Real-Time Collision Detection §5.1.9)."""
    d1, d2, r = _sub(q1, p1), _sub(q2, p2), _sub(p1, p2)
    a, e, f = _dot(d1, d1), _dot(d2, d2), _dot(d2, r)
    cl = lambda x: min(1.0, max(0.0, x))
    if a <= 1e-14 and e <= 1e-14:
        return _nrm(r)
    if a <= 1e-14:
        s, t = 0.0, cl(f / e)
    else:
        c = _dot(d1, r)
        if e <= 1e-14:
            t, s = 0.0, cl(-c / a)
        else:
            b = _dot(d1, d2)
            den = a * e - b * b
            s = cl((b * f - c * e) / den) if den > 1e-14 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, cl(-c / a)
            elif t > 1:
                t, s = 1.0, cl((b - c) / a)
    return _nrm(_sub(_add(p1, d1, s), _add(p2, d2, t)))


def _doblar(pts, rb):
    """Polilínea con cada quiebre doblado en arco de radio rb al eje (como bar() de detalles_3d.html)."""
    V = [p for i, p in enumerate(pts) if i == 0 or _nrm(_sub(p, pts[i - 1])) > 1e-6]
    out = [V[0]]
    for i in range(1, len(V) - 1):
        B = V[i]
        u, v = _sub(V[i - 1], B), _sub(V[i + 1], B)
        lu, lv = _nrm(u), _nrm(v)
        u, v = tuple(x / lu for x in u), tuple(x / lv for x in v)
        th = math.acos(max(-1.0, min(1.0, _dot(u, v))))
        if th > math.pi - 0.01:
            out.append(B)
            continue
        t = min(rb / math.tan(th / 2), 0.45 * lu, 0.45 * lv)
        r = t * math.tan(th / 2)
        phi = math.pi - th
        w = _add(u, v)
        w = tuple(x / _nrm(w) for x in w)
        O = _add(B, w, r / math.sin(th / 2))
        A, Bv = _sub(_add(B, u, t), O), _sub(_add(B, v, t), O)
        n = max(3, math.ceil(phi / (math.pi / 8)))
        for k in range(n + 1):
            s = k / n
            out.append(_add(O, _add(tuple(x * math.sin((1 - s) * phi) for x in A), tuple(x * math.sin(s * phi) for x in Bv)), 1 / math.sin(phi)))
    out.append(V[-1])
    return out


def _estribo_pts(a, b, db, R):
    """Estribo cerrado con gancho de 135° + 6 db en (u, v, n), esquinas en arco de radio R (port de stirrup() de detalles_3d.html).
    Los dos ganchos quedan en la esquina (-a, -b) y apuntan al núcleo; la rama de cierre se aparta n = db del plano."""
    C = [(-a + R, -b + R), (a - R, -b + R), (a - R, b - R), (-a + R, b - R)]
    pts, sep, q = [], db + 0.0005, math.pi / 4

    def arc(c, f0, f1, n0, n1):
        m = max(3, math.ceil(abs(f1 - f0) / (math.pi / 16)))
        for k in range(m + 1):
            f = f0 + (f1 - f0) * k / m
            pts.append((c[0] + R * math.cos(f), c[1] + R * math.sin(f), n0 + (n1 - n0) * k / m))

    def cola(f, n):
        s = (C[0][0] + R * math.cos(f), C[0][1] + R * math.sin(f))
        L = max(0.008, min(6 * db, (a - db - 0.0005 - s[0]) / SQ, (b - db - 0.0005 - s[1]) / SQ))
        return (s[0] + SQ * L, s[1] + SQ * L, n)

    pts.append(cola(3 * q, 0))
    arc(C[0], 3 * q, 6 * q, 0, 0)
    arc(C[1], -2 * q, 0, 0, 0)
    arc(C[2], 0, 2 * q, 0, 0)
    arc(C[3], 2 * q, 4 * q, 0, sep)
    arc(C[0], 4 * q, 7 * q, sep, sep)
    pts.append(cola(7 * q, sep))
    return [tuple(round(x, 5) for x in p) for p in pts]


def _a_mundo(normal, o, fu, fv):
    """(u, v, n) del estribo → (x, y, z). normal z: columna; x: pieza en dirección X; y: pieza en dirección Y."""
    if normal == "z":
        return lambda u, v, n: (o[0] + fu * u, o[1] + fv * v, o[2] + n)
    if normal == "x":
        return lambda u, v, n: (o[0] + n, o[1] + fu * u, o[2] + fv * v)
    return lambda u, v, n: (o[0] + fu * u, o[1] + n, o[2] + fv * v)


def _a_local(normal, o, fu, fv):
    if normal == "z":
        return lambda p: (fu * (p[0] - o[0]), fv * (p[1] - o[1]), p[2] - o[2])
    if normal == "x":
        return lambda p: (fu * (p[1] - o[1]), fv * (p[2] - o[2]), p[0] - o[0])
    return lambda p: (fu * (p[0] - o[0]), fv * (p[2] - o[2]), p[1] - o[1])


def _espaciado(s0, s1, first, dense, n_dense, normal, dense_len=None):
    """Posiciones de estribos desde los dos extremos (port de spacing() de detalles_3d.html)."""
    one, p = [first], first
    if dense_len:
        while p + dense <= dense_len + 1e-6:
            p += dense
            one.append(p)
    else:
        for _ in range(n_dense):
            p += dense
            one.append(p)
    half = (s1 - s0) / 2
    while p + normal < half - 0.03:
        p += normal
        one.append(p)
    k = [v for v in one if v < half]
    out = sorted([s0 + v for v in k] + [s1 - v for v in k])
    i = 0
    while i < len(out) - 1:
        g = out[i + 1] - out[i]
        if g > normal + 1e-6:
            n = math.ceil(g / normal)
            out[i + 1:i + 1] = [out[i] + g * j / n for j in range(1, n)]
            i += n - 1
        i += 1
    out = [v for j, v in enumerate(out) if j == 0 or v - out[j - 1] > 0.02]
    if not out and s1 - s0 > 0.04:
        out = [(s0 + s1) / 2]
    return out


class _Rejilla:
    """Índice espacial de segmentos de barra (celdas de 0,1 m) para buscar choques."""
    def __init__(self, h=0.1):
        self.h, self.c, self.segs = h, {}, []

    def _celdas(self, p, q, m):
        lo = [math.floor((min(p[i], q[i]) - m) / self.h) for i in range(3)]
        hi = [math.floor((max(p[i], q[i]) + m) / self.h) for i in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    yield (x, y, z)

    def add(self, pts, r, tag):
        for p, q in zip(pts, pts[1:]):
            i = len(self.segs)
            self.segs.append((p, q, r, tag))
            for k in self._celdas(p, q, 0):
                self.c.setdefault(k, []).append(i)

    def cerca(self, p, q, m):
        vis = set()
        for k in self._celdas(p, q, m):
            for i in self.c.get(k, ()):
                if i not in vis:
                    vis.add(i)
                    yield self.segs[i]

    def choca(self, pts, r, ignora=(), tol=0.0005, solo=None):
        """Primer tag que queda a menos de r + R - tol; con `solo`, solo cuentan los tags que empiezan así (misma pieza)."""
        for p, q in zip(pts, pts[1:]):
            for P, Q, R, tag in self.cerca(p, q, r + 0.02):
                if tag not in ignora and (solo is None or tag.startswith(solo)) and _dseg(p, q, P, Q) < r + R - tol:
                    return tag
        return None


class _Concreto:
    """¿Un punto está dentro del concreto? Unión de cajas (columnas, vigas, cimientos, dinteles) y losas (prismas en z)."""
    def __init__(self, els, h=0.5):
        self.h, self.g, self.losas = h, {}, []
        for e in els:
            if e["grupo"] not in CONCRETO:
                continue
            f = e["forma"]
            if f["tipo"] == "caja":
                for x in range(math.floor(f["min"][0] / h), math.floor(f["max"][0] / h) + 1):
                    for y in range(math.floor(f["min"][1] / h), math.floor(f["max"][1] / h) + 1):
                        self.g.setdefault((x, y), []).append((f["min"], f["max"], e["id"]))
            elif f["tipo"] == "prisma" and f["eje"] == "z":
                self.losas.append((f, e["id"]))
        self.lados = [(e["forma"], e["id"]) for e in els if e["grupo"] == "viga_cierre"]   # prismas inclinados (eje x / y)

    def donde(self, p, m=0.0):
        for mn, mx, i in self.g.get((math.floor(p[0] / self.h), math.floor(p[1] / self.h)), ()):
            if all(mn[k] + m <= p[k] <= mx[k] - m for k in range(3)):
                return i
        for f, i in self.losas:
            if f["desde"] + m <= p[2] <= f["hasta"] - m and _en_pol(f["poligono"], p) and not any(_en_pol(hh, p) for hh in f.get("huecos") or []):
                return i
        for f, i in self.lados:
            w = 0 if f["eje"] == "x" else 1
            if f["desde"] + m <= p[w] <= f["hasta"] - m and _en_pol(f["poligono"], (p[1 - w], p[2])):
                return i
        return None

    def libre(self, p, m):
        """El punto y sus 6 vecinos a distancia m están en concreto (de la misma pieza o de piezas que se tocan)."""
        if self.donde(p) is None:
            return False
        return all(self.donde(_add(p, d, m)) is not None for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))

    def tramo_libre(self, p, q, m, n=8):
        return all(self.libre(_add(p, _sub(q, p), t / n), m) for t in range(n + 1))


def _en_pol(pol, p):
    x, y, dentro = p[0], p[1], False
    for (x0, y0), (x1, y1) in zip(pol, pol[1:] + pol[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            dentro = not dentro
    return dentro


def _en_losa(f, P0, P1, m=0.03, minimo=0.30):
    """Tramos de la recta horizontal P0→P1 dentro de la losa (contorno menos vacíos), recortados `m` en el borde de un vacío
    o del contorno; se descartan los de menos de `minimo`."""
    L = _nrm(_sub(P1, P0))
    ts = {0.0, 1.0}
    for r in [f["poligono"]] + list(f.get("huecos") or []):
        for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
            dx, dy, ex, ey = P1[0] - P0[0], P1[1] - P0[1], x1 - x0, y1 - y0
            den = dx * ey - dy * ex
            if abs(den) < 1e-12:
                continue
            t = ((x0 - P0[0]) * ey - (y0 - P0[1]) * ex) / den
            u = ((x0 - P0[0]) * dy - (y0 - P0[1]) * dx) / den
            if 0 < t < 1 and -1e-9 <= u <= 1 + 1e-9:
                ts.add(t)
    ts = sorted(ts)
    dentro = lambda q: _en_pol(f["poligono"], q) and not any(_en_pol(h, q) for h in f.get("huecos") or [])
    out = []
    for a, b in zip(ts, ts[1:]):
        if dentro(_add(P0, _sub(P1, P0), (a + b) / 2)):
            if out and abs(out[-1][1] - a) < 1e-9:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
    res = []
    for a, b in out:
        a2, b2 = a + (m / L if a > 0 else 0), b - (m / L if b < 1 else 0)
        if (b2 - a2) * L >= minimo:
            res.append((_add(P0, _sub(P1, P0), a2), _add(P0, _sub(P1, P0), b2)))
    return res


def _d_estribo(u, v, n, a, b, R, colas, sep=0.0):
    """Distancia del punto local (u, v, n) al eje del estribo: anillo de esquinas redondeadas + las dos colas."""
    qx, qy = abs(u) - (a - R), abs(v) - (b - R)
    sd = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - R
    d = min(math.hypot(sd, n), math.hypot(sd, n - sep))        # la rama de cierre va apartada `sep` del plano (lado conservador)
    for p, q in colas:
        d = min(d, _dseg((u, v, n), (u, v, n), p, q))
    return d


def _barra_txt(txt):
    """'4 No. 3 (ó 10M) o 3 No. 4' → (4, 0.0095, 'No. 3'); '4 φ 8 mm' → (4, 0.008, 'φ 8 mm')."""
    import re
    m = re.search(r"(\d+)\s*(?:No\.\s*(\d+)|φ\s*(\d+)\s*mm)", txt)
    if not m:
        raise ValueError(f"especificación de barras no reconocida: {txt!r}")
    if m.group(2):
        no = int(m.group(2))
        return int(m.group(1)), {2: 0.0064, 3: 0.0095, 4: 0.0127, 5: 0.0159}[no], f"No. {no}"
    return int(m.group(1)), int(m.group(3)) / 1000, f"φ {m.group(3)} mm"


def _estribo_txt(txt):
    import re
    if "¼" in txt:
        return 0.00635, "φ ¼\""
    m = re.search(r"No\.\s*(\d+)", txt)
    if m:
        return {2: 0.0064, 3: 0.0095}[int(m.group(1))], f"No. {m.group(1)}"
    m = re.search(r"(\d+)\s*mm", txt)
    if m:
        return int(m.group(1)) / 1000, f"φ {m.group(1)} mm"
    raise ValueError(f"estribo no reconocido: {txt!r}")


def _exige(txt, *partes):
    for p in partes:
        if p not in txt:
            raise ValueError(f"la especificación cambió ({p!r} no está en {txt!r}): revisar el armado del 3D")


def _offs(cover, dS, dL):
    """(s, b, R): eje del estribo y de la barra medidos desde la cara, y radio del doblez del estribo al eje."""
    R = max(2.5 * dS, dS / 2 + dL / 2)
    g = R - (R - dS / 2 - dL / 2) * SQ
    return cover + dS / 2, cover + dS / 2 + g, R


def _ls_co(db, fc, fy=420.0):
    """Traslapo clase B en Colombia (m) y ℓd (mm), con los pasajes aprobados NSR10-TituloC#C.12.2 y #C.12.15:
    ℓd de la tabla de C.12.2.2, renglón «otros casos», barras No. 6 o menores: fy ψt ψe / (1,4 λ √f'c) · db, con
    ψt = ψe = λ = 1 y √f'c ≤ 8,3 (C.12.1.2), sin el mínimo de 300 mm (C.12.15.1); ls = máx(1,3 ℓd ; 300 mm).
    Se toma «otros casos» porque los estribos del Título E no se han comparado con el mínimo del Título C.
    Método calculado por la app, sin casos aprobados por el ingeniero."""
    ld = fy / (1.4 * min(math.sqrt(fc), 8.3)) * db * 1000
    return max(1.3 * ld, 300.0) / 1000, ld


def _plen(pts):
    return sum(_nrm(_sub(q, p)) for p, q in zip(pts, pts[1:]))


def _partir(pre, p0, p1, post, tercios, ls, maxL, evita=()):
    """Parte la barra recta p0→p1 (con `pre` antes de p0 y `post` después de p1: pie o ganchos) en tramos de ≤ maxL con
    traslapos de largo ls. Cada traslapo [x, x + ls] (x medido desde p0) va dentro de un tercio medio (m0, m1) si se puede;
    si no, lo más lejos posible y marcado `fuera`. `evita`: ventanas [a, b] (medidas desde p0) de los traslapos de la otra
    capa de la misma pieza: el traslapo se escalona fuera de ellas (regla de Sergio, 4-dic), dentro del tercio medio si
    cabe y si no pegado a la ventana de la otra capa (marcado `fuera`). Devuelve [(puntos, empalme o None)]."""
    L = _nrm(_sub(p1, p0))
    u = tuple(v / L for v in _sub(p1, p0))
    en = lambda s: _add(p0, u, s)
    lpre, lpost = _plen(pre + [p0]), _plen([p1] + post)
    if lpre + L + lpost <= maxL + 1e-9:
        return [(pre + [p0, p1] + post, None)]
    out, ini, extra, emp = [], 0.0, lpre, None
    while True:
        if extra + (L - ini) + lpost <= maxL + 1e-9:
            out.append(((pre if not out else []) + [en(ini), p1] + post, emp))
            return out
        r = ini + maxL - extra                            # hasta donde llega este tramo
        cands = [(min(m1, r) - ls, (m0, m1)) for m0, m1 in tercios if min(m1, r) - ls >= max(m0, ini + ls)]
        centr = [(m0 + m1 - ls) / 2 for m0, m1 in tercios if ini + ls <= (m0 + m1 - ls) / 2 and (m0 + m1 + ls) / 2 <= r]
        # si el traslapo no cabe en ningún tercio medio (luz corta), se centra en la luz más lejana que alcance
        (x, ter), fuera = (max(cands), False) if cands else (((max(centr), None), True) if centr else ((r - ls, None), True))
        if evita:
            choca = lambda x: any(x < b + 0.05 - 1e-6 and x + ls > a - 0.05 + 1e-6 for a, b in evita)
            if choca(x):
                pos = ([m0 for m0, _ in tercios] + [m1 - ls for _, m1 in tercios] + [a - 0.05 - ls for a, _ in evita]
                       + [b + 0.05 for _, b in evita] + [r - ls])
                pos = [v for v in pos if ini + ls - 1e-9 <= v and v + ls <= r + 1e-9 and not choca(v)]
                ter_de = lambda v: next(((m0, m1) for m0, m1 in tercios if m0 - 1e-9 <= v and v + ls <= m1 + 1e-9), None)
                if pos:                                   # primero dentro de un tercio medio; luego el más lejano
                    x = max(pos, key=lambda v: (ter_de(v) is not None, v))
                    ter, fuera = ter_de(x), ter_de(x) is None
        out.append(((pre if not out else []) + [en(ini), en(x + ls)], emp))
        emp = {"desde": x, "fuera": fuera, "tercio": ter}
        ini, extra = x, 0.0


def _reglas_acero(pais, N, niv):
    """Diámetros, recubrimientos y patrones de estribos por pieza y piso, leídos de motor/especificacion.py."""
    out = {}
    for n in range(1, N + 1):
        P = {k: {i["campo"]: i for i in v} for k, v in niv[n]["esp"]["piezas"].items()}
        if pais == "CO":
            c, v, ci = P["columna"], P["viga_de_amarre"], P["cimiento"]
            nC, dC, tC = _barra_txt(c["acero longitudinal"]["valor"])
            dSC, tSC = _estribo_txt(c["estribos"]["valor"])
            _exige(c["estribos"]["valor"], "a 200 mm", "6 primeros a 100 mm")
            nV, dV, tV = _barra_txt(v["acero longitudinal"]["valor"])
            dSV, tSV = _estribo_txt(v["estribos"]["valor"])
            _exige(v["estribos"]["valor"], "a 100 mm en los primeros 500 mm", "a 200 mm en el resto")
            nK, dK, tK = _barra_txt(ci["acero longitudinal"]["valor"])
            dSK, tSK = _estribo_txt(ci["estribos"]["valor"])
            _exige(ci["estribos"]["valor"], "a 200 mm")
            out[n] = {
                "columna": {"db": dC, "txt": f"{nC} {tC}", "tb": tC, "dS": dSC, "tS": tSC, "rec": float(c["recubrimiento"]["valor"]) / 1000,
                            "esp": (0.05, 0.10, 5, 0.20, None), "sep_txt": c["estribos"]["valor"],
                            "pas": c["acero longitudinal"]["pasaje"], "pas_S": c["estribos"]["pasaje"],
                            "gancho": 12, "gancho_txt": c["remate del vertical"]["valor"],
                            "gancho_S": c["gancho del estribo"]["valor"], "pas_gS": c["gancho del estribo"]["pasaje"]},
                "viga": {"db": dV, "txt": f"{nV} {tV}", "tb": tV, "dS": dSV, "tS": tSV, "rec": float(v["recubrimiento"]["valor"]) / 1000,
                         "esp": (0.05, 0.10, 0, 0.20, 0.45), "sep_txt": v["estribos"]["valor"], "pas": v["acero longitudinal"]["pasaje"],
                         "pas_S": v["estribos"]["pasaje"], "gancho": 12, "gancho_txt": v["anclaje en extremos"]["valor"]},
                "cimiento": {"db": dK, "txt": f"{nK} {tK}", "tb": tK, "dS": dSK, "tS": tSK, "rec": float(ci["recubrimiento al suelo"]["valor"]) / 1000,
                             "esp": (0.05, 0.20, 0, 0.20, None), "sep_txt": ci["estribos"]["valor"], "pas": ci["acero longitudinal"]["pasaje"],
                             "pas_S": ci["estribos"]["pasaje"]},
                "pie": {"largo_db": 12, "txt": "pie de 12 db en la viga de cimentación (supuesto: la Tabla E.2.2-1 no fija la longitud)"},
                "sobrecimiento": {"esp": 0.10}}
        else:
            c, s = P["columna"], P["solera"]
            nC, dC, tC = _barra_txt(c["acero vertical mínimo"]["valor"])
            k_est = "estribos 2.º piso" if n == 2 and "estribos 2.º piso" in c else "estribos 1.er piso"
            dSC, tSC = _estribo_txt(c[k_est]["valor"])
            _exige(c[k_est]["valor"], "1 @ 5, 4 @ 10, r @ 25 cm")
            nV, dV, tV = _barra_txt(s["acero mínimo"]["valor"])
            k_sol = "estribos 2.º piso" if n == 2 and "estribos 2.º piso" in s else "estribos 1.er piso"
            dSV, tSV = _estribo_txt(s[k_sol]["valor"])
            _exige(s[k_sol]["valor"], "1 @ 5, 4 @ 10, r @ 25 cm")
            out[n] = {
                "columna": {"db": dC, "txt": f"{nC} {tC}", "tb": tC, "dS": dSC, "tS": tSC, "rec": float(c["recubrimiento al estribo"]["valor"]) / 1000,
                            "esp": (0.05, 0.10, 4, 0.25, None), "sep_txt": c[k_est]["valor"], "pas": c["acero vertical mínimo"]["pasaje"],
                            "pas_S": c[k_est]["pasaje"], "gancho": 12,
                            "gancho_txt": "doblez a 90° de 12 db dentro de la solera (supuesto: la E.070 11.9 no da su medida)",
                            "gancho_S": c["tipo de estribo"]["valor"], "pas_gS": c["tipo de estribo"]["pasaje"]},
                "viga": {"db": dV, "txt": f"{nV} {tV}", "tb": tV, "dS": dSV, "tS": tSV, "rec": float(s["recubrimiento al estribo"]["valor"]) / 1000,
                         "esp": (0.05, 0.10, 4, 0.25, None), "sep_txt": s[k_sol]["valor"], "pas": s["acero mínimo"]["pasaje"],
                         "pas_S": s[k_sol]["pasaje"], "gancho": 12, "gancho_txt": "gancho a 90° de 12 db (supuesto: la E.070 no da su medida)"},
                "sobrecimiento": {"esp": 0.10, "txt": P["cimiento"]["estribos de columna en el sobrecimiento"]["valor"],
                                  "pas": P["cimiento"]["estribos de columna en el sobrecimiento"]["pasaje"]},
                "pie": {"largo": 0.15, "txt": "pie doblado de 15 cm en el cimiento corrido (supuesto, ilustrativo)"}}
    return out


def _acero(els, niv, pais, N, nuevo, sup, avisos, proy=None):
    """Barras y estribos dentro de columnas, vigas de amarre/soleras, vigas de cimentación (CO) y dinteles, y los
    grafiles / refuerzo horizontal en juntas como opción rotulada. Agrega elementos de los grupos «acero» y «acero_opcional»."""
    co = pais == "CO"
    RG = _reglas_acero(pais, N, niv)
    conc = _Concreto(els)
    rej = _Rejilla()
    desc = {"estribos": 0, "ganchos": 0}
    cols = []
    for e in els:
        if e["grupo"] == "columna" and not e.get("nudo_de"):
            f = e["forma"]
            cols.append({"e": e, "piso": e["piso"], "x": (f["min"][0] + f["max"][0]) / 2, "y": (f["min"][1] + f["max"][1]) / 2,
                         "bx": f["max"][0] - f["min"][0], "by": f["max"][1] - f["min"][1], "z0": f["min"][2], "z1": f["max"][2]})

    def pieza(e):
        d, c, a, b = e["_linea"]
        f = e["forma"]
        j = 1 if d == "X" else 0
        return {"e": e, "d": d, "c": c, "a": a, "b": b, "w": f["max"][j] - f["min"][j], "z0": f["min"][2], "z1": f["max"][2]}

    piezas = {g: [pieza(e) for e in els if e.get("_linea") and e["grupo"] == g] for g in ("viga", "cimiento", "dintel")}
    k_of = lambda db: db + 0.003            # dos radios + 3 mm: separación entre barras que se cruzan (holgura para los dobleces)

    def P(pz, s, lat, z):
        return (s, pz["c"] + lat, z) if pz["d"] == "X" else (pz["c"] + lat, s, z)

    def det(padre):
        return padre["ficha"]["detalle"] or {}

    rej_f = _Rejilla()                                    # barras tal como se dibujan: contra ellas se ponen los estribos

    def nuevo_barra(padre, pts, db, titulo, medidas, origen, pasaje, notas):
        rej_f.add(pts, db / 2, f"{padre['id']}|{len(rej_f.segs)}")
        e = nuevo("acero", padre["piso"], {"tipo": "barra", "db": db, "puntos": [[round(x, 4) for x in p] for p in pts]},
                  titulo, medidas, origen, pasaje=pasaje, notas=list(notas) + [CRUCES], esc=det(padre).get("esc"), vano=det(padre).get("vano"))
        e["padre"] = padre["id"]
        return e

    # ---------- 1. columnas: tramo recto de las barras verticales, continuas entre pisos si la de arriba coincide
    pilas, usadas = [], set()
    for c in sorted(cols, key=lambda c: c["piso"]):
        if id(c) in usadas:
            continue
        pila = [c]
        usadas.add(id(c))
        while True:
            u = pila[-1]
            sig = next((d for d in cols if d["piso"] == u["piso"] + 1 and id(d) not in usadas and abs(d["x"] - u["x"]) < 0.002
                        and abs(d["y"] - u["y"]) < 0.002 and abs(d["bx"] - u["bx"]) < 0.005 and abs(d["by"] - u["by"]) < 0.005), None)
            if not sig:
                break
            pila.append(sig)
            usadas.add(id(sig))
        pilas.append(pila)
    def _fondo(c0, db):
        """(z del pie, largo del pie) de una columna del 1.er piso, o (0, None) si no hay cimiento debajo."""
        cim = [e for e in els if e["grupo"] == "cimiento" and e["forma"]["min"][0] <= c0["x"] <= e["forma"]["max"][0]
               and e["forma"]["min"][1] <= c0["y"] <= e["forma"]["max"][1]]
        if not cim:
            return 0.0, None
        fz = min(e["forma"]["min"][2] for e in cim)
        if co:
            RK = RG[1]["cimiento"]
            return fz + _offs(RK["rec"], RK["dS"], RK["db"])[1] + (RK["db"] + db) / 2 + 0.001, RG[1]["pie"]["largo_db"] * db
        return fz + 0.10, RG[1]["pie"]["largo"]

    # Barras rectas en su posición nominal (recubrimiento + estribo + db/2), sin quiebres: los cruces entre barras de
    # piezas distintas se resuelven en obra. Solo se evita que se crucen barras de la misma pieza (tag «id|…»).
    bcol = []
    for pila in pilas:
        c0, cN = pila[0], pila[-1]
        R0 = RG[c0["piso"]]["columna"]
        db = R0["db"]
        _, b_, _ = _offs(R0["rec"], max(RG[c["piso"]]["columna"]["dS"] for c in pila), db)
        LN = niv[cN["piso"]]
        z_top = LN["z_base"] + LN["H"] + LN["hv"]
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = c0["x"] + sx * (c0["bx"] / 2 - b_), c0["y"] + sy * (c0["by"] / 2 - b_)
                zb = None
                if c0["piso"] > 1:                        # columna sin columna debajo: arranca en la viga de abajo (supuesto)
                    Lb = niv[c0["piso"] - 1]
                    zb = next((z for z in (Lb["z_base"] + Lb["H"] + b_, Lb["z_base"] + Lb["H"] + Lb["hv"] + 0.01, c0["z0"])
                               if conc.libre((x, y, z), db / 2)), c0["z0"])
                bcol.append({"pila": pila, "x": x, "y": y, "sx": sx, "sy": sy, "db": db, "b": b_, "tag": f"{c0['e']['id']}|{sx}{sy}",
                             "z_bot": zb, "z_top": z_top, "cab": None, "pie": None, "nota": []})

    # ---------- 2. vigas de amarre / soleras y vigas de cimentación (CO): rectas hasta la cara lejana del nudo
    def extremos(pz, lista):
        out = []
        for lado, s in ((-1, pz["a"]), (1, pz["b"])):
            cara = s
            for q in lista:
                if q is pz or q["d"] == pz["d"] or q["e"]["piso"] != pz["e"]["piso"]:
                    continue
                if abs(q["c"] - s) <= q["w"] / 2 + TOL and q["a"] - TOL <= pz["c"] <= q["b"] + TOL:
                    lejos = q["c"] + lado * q["w"] / 2
                    cara = max(cara, lejos) if lado > 0 else min(cara, lejos)
            out.append((lado, cara))
        return out

    def zonas(pz, grupo):
        """Tramos de la pieza dentro de columnas o nudos: ahí no van estribos de la pieza."""
        n, out = pz["e"]["piso"], []
        for c in cols:
            if (grupo == "cimiento" and c["piso"] != 1) or c["z1"] < pz["z0"] - 0.3 or c["z0"] > pz["z1"] + 0.3:
                continue
            s0, s1, p0, p1 = _huella_col({"x": c["x"], "y": c["y"], "bx": c["bx"], "by": c["by"]}, pz["d"])
            if min(p1, pz["c"] + pz["w"] / 2) - max(p0, pz["c"] - pz["w"] / 2) > 1e-3:
                out.append((s0, s1))
        for q in ([] if grupo == "dintel" else piezas[grupo]):
            if q["d"] != pz["d"] and q["e"]["piso"] == n and q["a"] - pz["w"] / 2 - TOL <= pz["c"] <= q["b"] + pz["w"] / 2 + TOL and \
                    pz["a"] - q["w"] - TOL <= q["c"] <= pz["b"] + q["w"] + TOL:
                out.append((q["c"] - q["w"] / 2, q["c"] + q["w"] / 2))
        return _union(out, 0.0)

    blin = []
    for grupo in ("viga", "cimiento"):
        if grupo == "cimiento" and not co:
            continue
        for pz in piezas[grupo]:
            n = pz["e"]["piso"]
            R = RG[n][grupo]
            db = R["db"]
            _, b_, _ = _offs(R["rec"], R["dS"], db)
            k = k_of(db)
            lat = pz["w"] / 2 - b_
            ex = extremos(pz, piezas[grupo])
            for nivel, z in (("inferior", pz["z0"] + b_), ("superior", pz["z1"] - b_)):
                for sl in (-1, 1):
                    # la inferior termina k antes que la superior: el gancho de la superior no la atraviesa
                    ends = [cara - lado * (b_ + (k if grupo == "viga" and nivel == "inferior" else 0)) for lado, cara in ex]
                    tz = [P(pz, ends[0], sl * lat, z), P(pz, ends[1], sl * lat, z)]
                    tag = f"{pz['e']['id']}|{nivel}{sl}"
                    rej.add(tz, db / 2, tag)
                    blin.append({"pz": pz, "grupo": grupo, "nivel": nivel, "trazo": tz, "db": db,
                                 "tag": tag, "R": R, "ganchos": [None, None], "nota": []})

    # ganchos de 90° + 12 db en los extremos de vigas de amarre (CO: E.4.4; PE: supuesto): la superior hacia abajo, la
    # inferior hacia abajo si hay concreto (columna) y si no hacia arriba
    for br in blin:
        if br["grupo"] != "viga":
            continue
        db = br["db"]
        L = br["R"]["gancho"] * db + 3 * db
        propio = br["pz"]["e"]["id"] + "|"
        for i, (p, atras) in enumerate(((br["trazo"][0], br["trazo"][1]), (br["trazo"][-1], br["trazo"][-2]))):
            for sz in ([-1, 1] if br["nivel"] == "inferior" else [-1]):
                for frac in (1.0, 0.75, 0.5):
                    q = (p[0], p[1], p[2] + sz * L * frac)
                    poli = _doblar([atras, p, q], 3 * db)
                    if conc.tramo_libre(p, q, db / 2 + 0.005) and not rej.choca(poli, db / 2, ignora={br["tag"], br["tag"] + "g"}, solo=propio):
                        br["ganchos"][i] = q
                        rej.add(poli, db / 2, br["tag"] + "g")
                        if frac < 1:
                            br["nota"].append(f"Un gancho se dibuja al {frac * 100:.0f} %: el de 12 db no cabe dentro del concreto.")
                        break
                if br["ganchos"][i]:
                    break
            if not br["ganchos"][i]:
                desc["ganchos"] += 1
                br["nota"].append("Un gancho de extremo no se dibuja: no cabe dentro del concreto (se resuelve en el despiece).")

    # ---------- 3. columnas: pie en la cimentación (las 4 barras hacia el mismo lado, las de adelante k más arriba)
    grupos = {}
    for bc in bcol:
        if bc["z_bot"] is None:
            grupos.setdefault(id(bc["pila"]), []).append(bc)
    for g in grupos.values():
        c0, db = g[0]["pila"][0], g[0]["db"]
        k = k_of(db)
        zf, Lp = _fondo(c0, db)
        if Lp is None:
            for bc in g:
                bc["z_bot"] = 0.0
                bc["nota"].append("No hay cimiento dibujado bajo esta columna: la barra arranca en el piso.")
            continue
        hecho = None
        for eje in ((0, 1) if c0["bx"] >= c0["by"] else (1, 0)):
            for sgn in (1, -1):
                d = [0, 0, 0]
                d[eje] = sgn
                polis = []
                for bc in g:
                    z_pie = zf + (k if (bc["sx"] if eje == 0 else bc["sy"]) == sgn else 0)
                    p_, q_ = (bc["x"], bc["y"], z_pie), _add((bc["x"], bc["y"], z_pie), tuple(d), Lp + 3 * db)
                    if not conc.tramo_libre(p_, q_, db / 2 + 0.005):
                        break
                    polis.append((bc, z_pie, q_))
                else:
                    hecho = polis
                if hecho:
                    break
            if hecho:
                break
        for bc in g:
            fila = next((x for x in hecho or [] if x[0] is bc), None)
            if fila:
                bc["z_bot"], bc["pie"] = fila[1], fila[2]
            else:
                bc["z_bot"] = zf + k
                bc["nota"].append("Pie de arranque no dibujado: no cabe dentro del cimiento; la barra baja recta.")
    for bc in bcol:
        rej.add(([bc["pie"]] if bc["pie"] else []) + [(bc["x"], bc["y"], bc["z_bot"]), (bc["x"], bc["y"], bc["z_top"] - bc["b"] - k_of(bc["db"]))],
                bc["db"] / 2, bc["tag"])

    # ---------- 3b. columnas: gancho superior a ≤ 50 mm de la cara superior; las de atrás pasan k por encima de las de adelante
    for bc in bcol:
        pila, c0, cN = bc["pila"], bc["pila"][0], bc["pila"][-1]
        R0 = RG[c0["piso"]]["columna"]
        db, b_ = bc["db"], bc["b"]
        k = k_of(db)
        zt = bc["z_top"]
        Lg = R0["gancho"] * db + 3 * db
        propio = c0["e"]["id"] + "|"
        ejes = (0, 1) if cN["bx"] >= cN["by"] else (1, 0)
        cand = [(eje, sgn, fr) for fr in (1.0, 0.85, 0.7) for eje in ejes
                for sgn in sorted((1, -1), key=lambda s, eje=eje: -s * (bc["sx"] if eje == 0 else bc["sy"]))]
        for eje, sgn, fr in cand:
            atras = (bc["sx"] if eje == 0 else bc["sy"]) == -sgn
            zz = zt - b_ - (0 if atras else k)
            d = [0, 0, 0]
            d[eje] = sgn
            p = (bc["x"], bc["y"], zz)
            q = _add(p, tuple(d), Lg * fr)
            poli = _doblar([(bc["x"], bc["y"], zz - 0.3), p, q], 3 * db)[1:]
            if conc.tramo_libre(p, q, db / 2 + 0.005) and not rej.choca(poli, db / 2, ignora={bc["tag"]}, solo=propio):
                bc["cab"] = (p, q)
                rej.add(poli, db / 2, bc["tag"] + "c")
                if fr < 1:
                    bc["nota"].append(f"Gancho superior al {fr * 100:.0f} % de 12 db: el completo no cabe dentro del concreto.")
                break
        if not bc["cab"]:
            desc["ganchos"] += 1
            bc["nota"].append("Gancho superior no dibujado: no cabe dentro del concreto (se resuelve en el despiece).")

    # ---------- 4. dinteles (armado supuesto: el de la viga de amarre del piso); rectos, entran en la columna del borde del vano
    bdin = []
    import lamina as LA
    for pz in piezas["dintel"]:
        n = pz["e"]["piso"]
        R = RG[n]["viga"]
        fila = LA._fila(LA.ALIG_CO, pz["e"].get("_luz") or pz["b"] - pz["a"]) if co else None
        if fila:                                          # CO: armado mínimo de una vigueta de la Tabla E.5.1-3 (decisión de Sergio)
            ni, di, ti = _barra_txt(fila[2])
            ns, ds, ts = _barra_txt(fila[4])
            s_est = int(__import__("re").search(r"a (\d+) mm", fila[6]).group(1)) / 1000
            R = {**R, "db": max(di, ds), "dS": 0.0064, "tS": "No. 2", "esp": (0.05, s_est, 0, s_est), "sep_txt": fila[6],
                 "niveles": (("inferior", di, ti), ("superior", ds, ts)), "fila": fila}
        pz["R"] = R
        db = R["db"]
        _, b_, _ = _offs(R["rec"], R["dS"], db)
        if pz["z1"] - pz["z0"] < 2 * b_ + 2 * db:
            pz["e"]["ficha"]["notas"].append("Sin acero dibujado: el dintel supuesto es muy bajo para dos capas de barras.")
            continue
        niveles = R.get("niveles") or (("inferior", db, R["tb"]), ("superior", db, R["tb"]))
        for nivel, db, tb in niveles:
            _, b_, _ = _offs(R["rec"], R["dS"], db)
            lat = pz["w"] / 2 - b_
            z = pz["z0"] + b_ if nivel == "inferior" else pz["z1"] - b_
            for sl in ((-1,) if fila else (-1, 1)):
                ends = []
                for lado, s in ((-1, pz["a"]), (1, pz["b"])):
                    ends.append(next((s + lado * x for x in (0.10, 0.08, 0.06, 0.04, 0.02) if conc.libre(P(pz, s + lado * x, sl * lat, z), db / 2 + 0.005)),
                                     s - lado * R["rec"]))
                pts = [P(pz, ends[0], sl * lat, z), P(pz, ends[1], sl * lat, z)]
                rej.add(pts, db / 2, f"{pz['e']['id']}|{nivel}{sl}")
                bdin.append({"pz": pz, "pts": pts, "db": db, "nivel": nivel, "R": R, "tb": tb})

    # ---------- escribir las barras (las de más de 6 m se parten con empalmes por traslapo)
    LARGO_MAX = 5.995                                     # longitud comercial de 6 m (regla de Sergio), con 5 mm de holgura del doblado
    fuera_tm = []

    def traslapo(grupo, n, db):
        """(ls en m, texto, pasaje) del empalme por traslapo de la barra."""
        if co:
            P_ = {k: {i["campo"]: i for i in v} for k, v in niv[n]["esp"]["piezas"].items()}
            fc = _f(P_["cimiento" if grupo == "cimiento" else "columna"]["concreto"]["valor"])
            ls, ld = _ls_co(db, fc)
            return ls, (f"{ls * 1000:.0f} mm, clase B (ℓd = {ld:.0f} mm con f'c {fc:g} MPa y fy 420 MPa, renglón «otros casos» de C.12.2.2). "
                        "Calculado por la app con C.12.2.2 y C.12.15; método sin casos aprobados por el ingeniero.").replace(".", ",", 1), \
                "NSR10-TituloC#C.12.2 · NSR10-TituloC#C.12.15"
        if grupo == "columna":
            return 45 * db, f"{45 * db * 1000:.0f} mm = 45 db (E.070 11.5); no se traslapa en el 1.er entrepiso ni en las zonas confinadas.", "E070-2006#11.5"
        import metodos as MET
        fc = _f(next(i for i in niv[n]["esp"]["piezas"]["columna"] if i["campo"] == "concreto")["valor"])
        ld = MET.e060_ld(420, fc, db * 1000, tabla=True)["valor"]
        ls = MET.e060_traslape(ld)["valor"] / 1000
        return ls, (f"{ls * 1000:.0f} mm, clase B (e060_traslape con ℓd = {ld:.0f} mm de e060_ld, f'c {fc:g} MPa, fy 420 MPa; "
                    "supone las condiciones de la Tabla 12.1)."), "E060-2009#12.14.2-12.15.2-Tabla12.3"

    def escribir(padre, pre, p0, p1, post, db, ls_txt, tercios, corr, titulo, medidas, origen, pasaje, notas, evita=()):
        """Escribe la barra; si pasa de 6 m la parte en tramos con traslapo dentro del tercio medio (tercios: [(m0, m1)] en
        la coordenada a lo largo de p0→p1). El tramo que empalma va pegado al anterior (corrido `corr`), recto."""
        ls, txt, pas_ls = ls_txt
        tramos = _partir(pre, p0, p1, post, tercios, ls, LARGO_MAX, evita)
        escrito = []
        u = tuple(x / _nrm(_sub(p1, p0)) for x in _sub(p1, p0))
        ant = None
        for i, (pts, emp) in enumerate(tramos):
            if i % 2:
                pts = [_add(p, corr) for p in pts]
            pts = _doblar(pts, 3 * db)
            largo = sum(_nrm(_sub(q, p)) for p, q in zip(pts, pts[1:]))
            med = list(medidas) + [["Largo de este tramo", _m(largo)]]
            nts = list(notas)
            if len(tramos) > 1:
                med.append(["Empalme por traslapo", txt])
                nts.append(f"Tramo {i + 1} de {len(tramos)}: las barras de más de 6 m se parten con traslapo en el tercio medio de la luz; "
                           "las dos barras del traslapo van lado a lado." + (" Escalonado respecto al traslapo de la otra capa." if evita else ""))
            e = nuevo_barra(padre(pts) if callable(padre) else padre, pts, db, titulo + (f" (tramo {i + 1} de {len(tramos)})" if len(tramos) > 1 else ""), med, origen,
                            pasaje if not emp else f"{pasaje} · {pas_ls}", nts)
            if emp:
                e["empalme"] = {"con": ant, "ls": round(ls, 4), "desde": [round(v, 4) for v in _add(p0, u, emp["desde"])],
                                "hasta": [round(v, 4) for v in _add(p0, u, emp["desde"] + ls)], "eje": [round(v, 4) for v in u],
                                "en_tercio_medio": not emp["fuera"], "pasaje": pas_ls,
                                "tercio_medio": [round(v, 4) for v in _add(p0, u, emp["tercio"][0])] + [round(v, 4) for v in _add(p0, u, emp["tercio"][1])]
                                if emp["tercio"] else None}
                escrito.append((emp["desde"], emp["desde"] + ls))
                if emp["fuera"]:
                    fuera_tm.append(e["id"])
                    e["ficha"]["notas"].append(f"Este traslapo de {ls * 1000:.0f} mm no cabe en el tercio medio de la luz (luz corta entre "
                                               "columnas o tramo de 6 m sin tercio al alcance): se centra en la luz.")
            ant = e["id"]
        return escrito

    for bc in bcol:
        pila, c0 = bc["pila"], bc["pila"][0]
        R0 = RG[c0["piso"]]["columna"]
        db = bc["db"]
        p0 = (bc["x"], bc["y"], bc["z_bot"])
        p1 = bc["cab"][0] if bc["cab"] else (bc["x"], bc["y"], bc["z_top"] - bc["b"] - k_of(db))   # sin gancho: no pasa sobre los vecinos
        tercios = []
        for c in pila:                                    # mitad central de cada piso (PE: nunca en el 1.er entrepiso ni en zonas confinadas)
            if not co and c["piso"] == 1:
                continue
            H = c["z1"] - c["z0"]
            a, b = c["z0"] + max(H / 4, 0 if co else 0.45), c["z1"] - max(H / 4, 0 if co else 0.45)
            tercios.append((a - p0[2], b - p0[2]))
        d_ = (db + 0.0002) * SQ                            # en la diagonal de la esquina, hacia el núcleo
        corr = [-bc["sx"] * d_, -bc["sy"] * d_, 0.0]
        dueno = lambda pts, pila=pila: max(pila, key=lambda c: max(0.0, min(c["z1"], max(q[2] for q in pts)) - max(c["z0"], min(q[2] for q in pts))))["e"]
        escribir(dueno, [bc["pie"]] if bc["pie"] else [], p0, p1, [bc["cab"][1]] if bc["cab"] else [], db,
                 traslapo("columna", c0["piso"], db), tercios, tuple(corr),
                 f"Barra vertical {R0['tb']} · {c0['e']['ficha']['titulo']}",
                 [["Diámetro", f"{R0['tb']} (" + f"{db * 1000:.1f}".replace(".", ",") + " mm)"], ["Barras en la columna", R0["txt"]],
                  ["Pisos que recorre", "1 y 2" if len(pila) > 1 else str(c0["piso"])],
                  ["Remate superior", R0["gancho_txt"] if bc["cab"] else "sin gancho dibujado"],
                  ["Arranque", (RG[1]["pie"]["txt"] if bc["pie"] else "recto") if c0["piso"] == 1 else "en la viga del piso de abajo (supuesto)"],
                  ["Recubrimiento", f"{R0['rec'] * 1000:.0f} mm al estribo"]],
                 "especificación", R0["pas"], ["La barra va en la esquina del estribo."] + bc["nota"])
    ventanas = {}                                         # pieza -> traslapos (coordenada absoluta) de su capa superior
    for br in sorted(blin, key=lambda b: b["nivel"] != "superior"):
        pz, R, db = br["pz"], br["R"], br["db"]
        i_ = 0 if pz["d"] == "X" else 1
        p0, p1 = br["trazo"][0], br["trazo"][-1]
        apoyos = sorted({(c["x"], c["y"])[i_] for c in cols if (c["piso"] == (1 if br["grupo"] == "cimiento" else pz["e"]["piso"]))
                         and min(_huella_col(c, pz["d"])[3], pz["c"] + pz["w"] / 2) - max(_huella_col(c, pz["d"])[2], pz["c"] - pz["w"] / 2) > 1e-3
                         and p0[i_] - 0.2 <= (c["x"], c["y"])[i_] <= p1[i_] + 0.2})
        luces = list(zip(apoyos, apoyos[1:])) if len(apoyos) > 1 else [(p0[i_], p1[i_])]
        tercios = [(a + (b - a) / 3 - p0[i_], b - (b - a) / 3 - p0[i_]) for a, b in luces]
        es_v = br["grupo"] == "viga"
        nombre = ("viga de amarre" if co else "solera") if es_v else "viga de cimentación"
        # el tramo que empalma va pegado al anterior, corrido en la diagonal de la esquina hacia el núcleo: así queda a R de
        # las colas de 135° del estribo (sobre una rama quedaría a R − db/√2 y chocaría con barras No. 4)
        j_ = 1 - i_
        d_ = (db + 0.0002) * SQ
        corr = tuple(-(1 if p0[j_] > pz["c"] else -1) * d_ if k == j_ else (1 if br["nivel"] == "inferior" else -1) * d_ if k == 2 else 0.0
                     for k in range(3))
        med = [["Diámetro", f"{R['tb']} (" + f"{db * 1000:.1f}".replace(".", ",") + " mm)"], ["Barras en la pieza", R["txt"]], ["Capa", br["nivel"]],
               ["Recubrimiento", f"{R['rec'] * 1000:.0f} mm al estribo"]]
        if es_v:
            med.append(["Anclaje en los extremos", R["gancho_txt"] if any(br["ganchos"]) else "recto (no cupo el gancho)"])
        sg = 1 if p1[i_] >= p0[i_] else -1
        evita = [] if br["nivel"] == "superior" else sorted((sg * (a - p0[i_]), sg * (b - p0[i_])) for a, b in ventanas.get(pz["e"]["id"], []))
        evita = [(min(a, b), max(a, b)) for a, b in evita]
        w = escribir(pz["e"], [br["ganchos"][0]] if br["ganchos"][0] else [], p0, p1, [br["ganchos"][1]] if br["ganchos"][1] else [], db,
                     traslapo(br["grupo"], pz["e"]["piso"], db), tercios, corr, f"Barra {br['nivel']} {R['tb']} · {nombre}", med,
                     "especificación", R["pas"],
                     ["Recta en su posición nominal; entra en el nudo hasta la cara lejana de la pieza que la recibe."] +
                     ([] if es_v else ["Anclaje en los extremos: la Tabla E.2.2-1 no lo fija (barra recta, supuesto)."]) + br["nota"], evita)
        if br["nivel"] == "superior":
            ventanas.setdefault(pz["e"]["id"], []).extend((p0[i_] + sg * a, p0[i_] + sg * b) for a, b in w)
    for bd in bdin:
        R = bd["R"]
        largo_b = _m(sum(_nrm(_sub(q, p)) for p, q in zip(bd["pts"], bd["pts"][1:])))
        if R.get("fila"):
            f_ = R["fila"]
            nuevo_barra(bd["pz"]["e"], bd["pts"], bd["db"], f"Barra {bd['nivel']} del dintel · {bd['tb']}",
                        [["Barra", f"1 {bd['tb']} {bd['nivel']}"], ["Armado (vigueta, Tabla E.5.1-3)",
                                                                   f"inferior {f_[2]}; superior {f_[4]}; estribos {f_[6]}"],
                         ["Luz del vano", _m(bd["pz"]["e"].get("_luz") or 0)], ["Largo dibujado", largo_b]],
                        "supuesto", "NSR10-TituloE#E.5.1.5",
                        [f"Armado mínimo = el de una vigueta de la Tabla E.5.1-3 (fila de luz hasta {f_[0]:.1f} m)".replace(".", ",") +
                         " por decisión de Sergio: el Título E no fija el dintel; lo confirma el ingeniero.",
                         "Entra en la columna del borde del vano si la hay; donde apoya en el bloque, termina a 20 mm del extremo."])
            continue
        nuevo_barra(bd["pz"]["e"], bd["pts"], bd["db"], f"Barra {bd['nivel']} del dintel (supuesta)",
                    [["Diámetro (supuesto)", R["tb"]], ["Barras (supuestas)", R["txt"] + ", como la viga de amarre"],
                     ["Largo dibujado", largo_b]], "supuesto", None,
                    ["El dintel lo dimensiona el diseño: se dibuja con el armado de la viga de amarre del piso, solo para ver (lo "
                     "define el ingeniero).", "Entra en la columna del borde del vano si la hay."])

    # ---------- 4b. losas: viguetas, malla de la placa y torta inferior (CO: E.5.1.5 aprobado; PE: ilustrativo)
    est_losa = []

    def anclar_vigueta(padre, E, lat, s0, s1, z, db, inferior, t, n, zz):
        """Barra de vigueta con gancho estándar de 90° + 12 db hacia abajo en cada apoyo (CO C.7.1 / C.7.2: doblez 6 db;
        PE E.060 7.1 / 7.2), metida hasta la cara lejana de la viga con recubrimiento en un apoyo de borde, o hasta 15 mm
        pasado el eje en un apoyo interior (la vigueta del otro paño ocupa la otra mitad). La inferior termina k antes que la
        superior para que el gancho de la superior no la atraviese. Devuelve (puntos, medidas, notas, pasajes)."""
        rec_v = 0.020                                     # recubrimiento de la viga de amarre (C.7.7.1 c / E.070 11.10)
        rb = 3.5 * db                                     # radio al eje: diámetro interior de doblado 6 db
        k = (db + 0.003) if inferior else 0.0
        if co:
            fc = _f(next(i for i in niv[n]["esp"]["piezas"]["columna"] if i["campo"] == "concreto")["valor"])
            ldh = max(0.24 * 420 / min(math.sqrt(fc), 8.3) * db * 1000, 8 * db * 1000, 150.0) / 1000
            pas = "NSR10-TituloC#C.7.1 · NSR10-TituloC#C.7.2-TablaC.7.2 · NSR10-TituloC#C.12.5"
            txt_l = f"ℓdh = 0,24 fy / √f'c · db = {ldh * 1000:.0f} mm (C.12.5, f'c {fc:g} MPa, fy 420 MPa, sin factores de C.12.5.3)"
        else:
            import metodos as MET
            fc = _f(next(i for i in niv[n]["esp"]["piezas"]["columna"] if i["campo"] == "concreto")["valor"])
            ldh = MET.e060_ldg(420, fc, db * 1000)["valor"] / 1000
            pas = None                                    # Perú: la vigueta entera es ilustrativa
            txt_l = f"ℓdg = {ldh * 1000:.0f} mm (e060_ldg, E.060 12.5, f'c {fc:g} MPa, fy 420 MPa; ilustrativo)"
        pts, falta, cortos, info = [], [], [], []
        poli = padre["forma"]["poligono"]
        for lado, s_eje in ((-1, s0), (1, s1)):           # lado: hacia dónde queda el apoyo, visto desde el paño
            cara = s_eje - lado * t / 2
            borde = not _en_pol(poli, E(s_eje + lado * (t / 2 + 0.05), lat, z)[:2])
            s_fin = (s_eje + lado * (t / 2 - rec_v - db / 2)) if borde else (s_eje - lado * 0.015)
            m_ = db / 2 + rec_v * 0.75                    # mismo corrimiento para las dos barras: la inferior sigue k adentro
            for i in range(41):                           # losa o viga más corta (muros dibujados a la cara): se recorta
                sh = lado * 0.005 * i
                if all(conc.tramo_libre(E(s_fin - sh - lado * kk, lat, zz[1]), E(s_fin - sh - lado * kk, lat, zz[0] - 0.05), m_)
                       for kk in (0.0, db + 0.003)):
                    break
            else:
                sh = 0.0
            s_fin -= sh + lado * k
            for _ in range(60):                           # sin concreto para el gancho: al menos la barra queda dentro
                if conc.libre(E(s_fin, lat, z), db / 2 + 0.002):
                    break
                s_fin -= lado * 0.005
            disp = abs(s_fin - cara) + db / 2             # desde la cara hasta el borde exterior del gancho
            p = E(s_fin, lat, z)
            q = None
            for frac in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
                cand = (p[0], p[1], z - (rb + 12 * db) * frac)
                if conc.tramo_libre(p, cand, db / 2 + rec_v * 0.75):
                    q = cand
                    if frac < 1:
                        cortos.append(frac)
                    break
            info.append((borde, disp, q is not None))
            if disp < ldh:
                falta.append(disp)
            pts.append((q, p))
        (qa, pa), (qb, pb) = pts
        cuerpo = ([qa] if qa else []) + [pa, pb] + ([qb] if qb else [])
        out = _doblar(cuerpo, rb)
        largo = _plen(out)
        nb = sum(1 for x in info if x[2])
        med = [["Anclaje en los apoyos", (f"gancho estándar de 90° + 12 db = {12 * db * 1000:.0f} mm hacia abajo, doblado a 6 db "
                                          f"({6 * db * 1000:.0f} mm interior)" if nb else "recto (el gancho no cabe en el concreto)")
                + ("" if nb == 2 else " en un solo apoyo" if nb else "")],
               ["Longitud de desarrollo del gancho", txt_l],
               ["Disponible desde la cara de la viga", " / ".join(f"{d * 1000:.0f} mm ({'borde' if b else 'apoyo interior'})" for b, d, _ in info)],
               ["Largo de corte", _m(largo)]]
        nts = []
        if falta:
            nts.append(("ℓdh" if co else "ℓdg") + " no cabe en la viga: lo resuelve el ingeniero (se dibuja el gancho al fondo de la viga, "
                       "con recubrimiento).")
        if cortos:
            nts.append(f"La extensión de 12 db no cabe en la altura: el gancho se dibuja al {min(cortos) * 100:.0f} % (lo resuelve el ingeniero).")
        if nb < 2:
            desc["ganchos"] += 2 - nb
            nts.append("Un gancho no se dibuja: no hay concreto debajo del apoyo (borde sin viga).")
        if not co:
            nts.append("Ganchos y anclaje ilustrativos con E.060 7.1, 7.2 y 12.5: el acero de la vigueta lo define el ingeniero.")
        return out, med, nts, pas
    for n in sorted({e["piso"] for e in els if e["grupo"] == "losa"}) if proy is not None else []:
        losas = [e for e in els if e["grupo"] == "losa" and e["piso"] == n]
        L = niv[n]
        t, zb, zt = L["t"], losas[0]["forma"]["desde"], losas[0]["forma"]["hasta"]
        tipo_l = _tipo_losa(proy)[0]
        maciza = tipo_l == "maciza"
        import lamina as LA
        sep, sep_ori = LA._sep_viguetas(proy)
        la = proy.get("losa_aligerada") if isinstance(proy.get("losa_aligerada"), dict) else {}
        bv = _f(la["vigueta_mm"]) / 1000 if la.get("vigueta_mm") else 0.10
        rec = 0.020
        pas_rec = "NSR10-TituloC#C.7.7.1" if co else "E060-2009#7.7.1"
        if co:
            dm, sm, dS = 0.0064, 0.30, 0.0064             # placa: No. 2 a 300 mm en las dos direcciones (E.5.1.5.1.3)
        else:
            dm, sm, dS = (0.0095, 0.20, None) if maciza else (0.00635, 0.25, None)
        zmX = zt - rec - dm / 2
        zmY = zmX - dm - 0.0005
        for q in _panos(proy, n):
            x0, y0, x1, y1 = q["rect"]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            padre = next((e for e in losas if _en_pol(e["forma"]["poligono"], (cx, cy))), None)
            if not padre:
                continue
            lx, ly = x1 - x0, y1 - y0
            por_x = lx <= ly                              # viguetas a lo largo de la luz corta (como la planta de losas)
            luz, largo = (lx, ly) if por_x else (ly, lx)
            if tipo_l == "placafacil":
                _placafacil(nuevo, padre, n, (x0, y0, x1, y1), por_x, luz, largo, t, zb, LA.PLACAFACIL)
                continue
            # malla: barras en X arriba, en Y debajo; en Perú aligerado solo la de temperatura, perpendicular a las viguetas
            capas = [("X", zmX), ("Y", zmY)] if (co or maciza) else [("Y" if por_x else "X", zmX)]
            for d, zz in capas:
                a0, a1, b0, b1 = (x0, x1, y0, y1) if d == "X" else (y0, y1, x0, x1)
                k = max(1, math.ceil((b1 - b0 - 0.06) / sm))
                for i in range(k + 1):
                    c = b0 + 0.03 + (b1 - b0 - 0.06) * i / k
                    P0, P1 = ((a0 + 0.03, c, zz), (a1 - 0.03, c, zz)) if d == "X" else ((c, a0 + 0.03, zz), (c, a1 - 0.03, zz))
                    Lb = a1 - a0 - 0.06
                    corr = (0.0, dm + 0.0002, 0.0) if d == "X" else (dm + 0.0002, 0.0, 0.0)
                    if co:
                        tit, med, ori, pas, nts = (f"Malla de la placa · No. 2 a 300 mm, en {d}", [["Barra", "No. 2 (6,4 mm)"], ["Separación", "300 mm en las dos direcciones"],
                                                   ["Recubrimiento", "20 mm (C.7.7.1 c)"]], "especificación", "NSR10-TituloE#E.5.1.5",
                                                   ["Placa superior de 50 mm, monolítica, con No. 2 a 300 mm en las dos direcciones o malla "
                                                    "electrosoldada equivalente (E.5.1.5.1.3).", f"Recubrimiento de losas: {pas_rec}."])
                    else:
                        tit = f"{'Malla inferior' if maciza else 'Acero de temperatura'} (ilustrativo), en {d}"
                        med = [["Barra (ilustrativa)", "φ 3/8\"" if maciza else "φ ¼\""], ["Separación (ilustrativa)", f"{sm * 100:.0f} cm"],
                               ["Recubrimiento", "20 mm (E.060 7.7.1)"]]
                        ori, pas, nts = "supuesto", None, ["Ilustrativo: la E.060 y la E.070 aprobadas no fijan este acero; lo define el ingeniero."]
                    if maciza and not co:
                        P0, P1 = (P0[0], P0[1], zb + rec + dm / 2 + (dm + 0.0005 if d == "Y" else 0)), (P1[0], P1[1], zb + rec + dm / 2 + (dm + 0.0005 if d == "Y" else 0))
                    for Q0, Q1 in _en_losa(padre["forma"], P0, P1):
                        Lb = _nrm(_sub(Q1, Q0))
                        escribir(padre, [], Q0, Q1, [], dm, traslapo("losa", n, dm), [(Lb / 3, 2 * Lb / 3)], corr, tit, med, ori, pas, nts)
            if maciza:
                continue
            # viguetas
            nv = max(1, round(largo / sep))
            if co:
                f = LA._fila(LA.ALIG_CO, luz)
                if not f:
                    padre["ficha"]["notas"].append(f"Paño de {_m(luz)} de luz: fuera de la Tabla E.5.1-3 (máx. 5,5 m); sus viguetas las diseña "
                                                   "el ingeniero con el Título C (no se dibujan).")
                    continue
                ni, di, ti = _barra_txt(f[2])
                ns, ds, ts = _barra_txt(f[4])
                dc = _barra_txt(f[3])[1] if f[3] else None
                dS = 0.0064
                s_est = int(__import__("re").search(r"a (\d+) mm", f[6]).group(1)) / 1000
                R_ = _offs(rec, dS, di)[2]
                a_ = bv / 2 - rec - dS / 2
                zsT = zmY - dm / 2 - dS / 2 - 0.0005
                zsB = zb + rec + dS / 2
                lat = -(a_ - R_) + 0.003
                z_i, z_s = zsB + dS / 2 + di / 2 + 0.0005, zsT - dS / 2 - ds / 2 - 0.0005
                txt_r = (f"inferior {f[2]}" + (f" + {f[3]} en el centro" if f[3] else "") + f"; superior {f[4]}; estribos {f[6]}")
                ori_v, pas_v, nts_v = "especificación", "NSR10-TituloE#E.5.1.5", [
                    f"Tabla E.5.1-3, fila de luz hasta {f[0]:.1f} m".replace(".", ",") + ": vale solo para muros y acabados de hasta 1 kN/m² y "
                    "carga viva de 1,8 kN/m² (E.5.1.5.2.1); si no, Título C.",
                    f"Vigueta de {bv * 1000:.0f} mm" + (" (supuesto)" if not la.get("vigueta_mm") else "") + f" a {sep * 1000:.0f} mm entre ejes ({sep_ori}); "
                    "mínimo 80 mm y máximo 600 mm (E.5.1.5.1.4).",
                    "Anclaje en las vigas de amarre: el Título E no lo fija; se dibuja con gancho estándar de 90° (C.7.1, C.7.2) y "
                    "se compara con ℓdh de C.12.5, medido desde la cara de la viga.",
                    "El superior complementario en apoyos internos de la tabla no se dibuja: cada paño se toma simplemente apoyado."]
            else:
                di = ds = 0.0095
                ti = ts = "φ 3/8\""
                dc, dS = None, None
                z_i, z_s = zb + rec + di / 2, zmX - dm / 2 - ds / 2 - 0.0005
                lat = 0.0
                txt_r = "1 φ 3/8\" inferior y 1 φ 3/8\" superior (ilustrativo)"
                ori_v, pas_v, nts_v = "supuesto", None, [
                    "Ilustrativo: la E.060 y la E.070 aprobadas no fijan el acero de las viguetas; lo define el ingeniero.",
                    f"Vigueta de {bv * 100:.0f} cm a {sep * 100:.0f} cm entre ejes ({sep_ori}); recubrimiento 20 mm (E.060 7.7.1)."]
            for i in range(nv):
                u = (i + 0.5) * largo / nv
                if por_x:
                    cl = y0 + u
                    E = lambda s, w, z, cl=cl: (s, cl + w, z)
                    s0, s1 = x0, x1
                else:
                    cl = x0 + u
                    E = lambda s, w, z, cl=cl: (cl + w, s, z)
                    s0, s1 = y0, y1
                med = [["Luz del paño (a ejes)", _m(luz)], ["Refuerzo de la vigueta", txt_r], ["Recubrimiento", f"20 mm ({pas_rec})"]]
                tramos = _en_losa(padre["forma"], E(s0 + 0.015, lat, z_i), E(s1 - 0.015, lat, z_i), m=0.015)
                if len(tramos) != 1 or _nrm(_sub(tramos[0][1], tramos[0][0])) < luz - 0.05:
                    continue                                  # la vigueta cae sobre un vacío de la losa: no se dibuja
                for z_, d_, tt in ((z_i, di, f"Vigueta · barra inferior {ti}"), (z_s, ds, f"Vigueta · barra superior {ts}")):
                    pts_, med_, nts_, pas_ = anclar_vigueta(padre, E, lat, s0, s1, z_, d_, z_ == z_i, t, n, (z_i, z_s))
                    nuevo_barra(padre, pts_, d_, tt, med + med_, ori_v, " · ".join(x for x in (pas_v, pas_) if x) or None, nts_v + nts_)
                if dc:
                    zc_ = z_i + (di + dc) / 2 + 0.0005
                    nuevo_barra(padre, [E(s0 + luz / 4, lat, zc_), E(s1 - luz / 4, lat, zc_)], dc, f"Vigueta · inferior complementario {f[3]}",
                                med + [["Largo", _m(luz / 2) + " (ilustrativo: mitad central de la luz)"]], ori_v, pas_v,
                                nts_v + ["Largo del complementario: la tabla no lo fija (ilustrativo)."])
                if dS:
                    est_losa.append((padre, "x" if por_x else "y", E, (s0 + t / 2, s1 - t / 2), a_, (zsT - zsB) / 2, (zsT + zsB) / 2, dS, R_, s_est, f[6]))
            if co:                                            # torta inferior: alambrón a 300 mm (E.5.1.5.1.1), solo para ver
                segs, zz = [], zb + 0.010
                for d in ("X", "Y"):
                    a0, a1, b0, b1 = (x0, x1, y0, y1) if d == "X" else (y0, y1, x0, x1)
                    k = max(1, math.ceil((b1 - b0 - 0.06) / 0.30))
                    for i in range(k + 1):
                        c = b0 + 0.03 + (b1 - b0 - 0.06) * i / k
                        P0, P1 = ((a0 + 0.03, c, zz), (a1 - 0.03, c, zz)) if d == "X" else ((c, a0 + 0.03, zz), (c, a1 - 0.03, zz))
                        segs += [[round(v, 4) for v in Q0 + Q1] for Q0, Q1 in _en_losa(padre["forma"], P0, P1)]
                x = nuevo("acero", n, {"tipo": "rectas", "db": 0.004, "segs": segs}, "Torta inferior · alambrón a 300 mm en las dos direcciones",
                          [["Torta", "mortero 1:3 de 20 a 30 mm"], ["Refuerzo", "alambrón cada 300 mm o malla de gallinero de ojo 25 mm"],
                           ["Diámetro dibujado", "4 mm (ilustrativo)"]], "especificación", pasaje="NSR10-TituloE#E.5.1.5",
                          notas=["E.5.1.5.1.1: la torta inferior se refuerza con alambrón cada 300 mm o malla de gallinero.",
                                 "Diámetro ilustrativo: la norma no lo fija."], esc="entrepiso")
                x["padre"] = padre["id"]
    if any(e["grupo"] == "losa" for e in els) and tipo_l != "placafacil":
        sup.append("Losa: viguetas a lo largo de la luz corta de cada paño, como la planta de losas; " +
                   ("refuerzo de la Tabla E.5.1-3 y placa de E.5.1.5" if co else "acero de la losa ilustrativo (la E.060 y la E.070 aprobadas no lo fijan)"))

    if fuera_tm:
        avisos.append(f"Acero: {len(fuera_tm)} empalme(s) por traslapo no caben en el tercio medio de su luz (luces cortas entre columnas: "
                      "el traslapo es más largo que el tercio); se centran en la luz o, en la capa inferior, se escalonan junto al de la capa "
                      "superior para no empalmar las dos capas en el mismo sitio. Ver la ficha de cada tramo.")

    # ---------- 5. estribos (todas las barras ya están en la rejilla)
    def choca_estribo(o, normal, fu, fv, a, b_, R_, colas, dS, solo):
        loc = _a_local(normal, o, fu, fv)
        ext = max(a, b_) + 0.02
        p0, p1 = _a_mundo(normal, o, 1, 1)(-ext, -ext, -0.02), _a_mundo(normal, o, 1, 1)(ext, ext, 0.02)
        for P_, Q_, r, tag in rej_f.cerca(tuple(map(min, p0, p1)), tuple(map(max, p0, p1)), 0):
            if not tag.startswith(solo):                    # solo las barras de la misma pieza: entre piezas, se resuelve en obra
                continue
            lim = r + dS / 2 - 0.0005
            p, q = loc(P_), loc(Q_)
            if (p[2] > lim + dS and q[2] > lim + dS) or (p[2] < -lim and q[2] < -lim):
                continue
            mu = []
            if abs(q[2] - p[2]) > 1e-12:
                t = -p[2] / (q[2] - p[2])
                if 0 <= t <= 1:
                    mu.append(tuple(p[i] + (q[i] - p[i]) * t for i in range(3)))
            dn = q[2] - p[2]                                # tramo del segmento dentro de la franja, muestreado cada 1,5 mm
            if abs(dn) < 1e-12:
                t0, t1 = 0.0, 1.0
            else:
                ta, tb = (-lim - p[2]) / dn, (lim + dS + 0.0005 - p[2]) / dn
                t0, t1 = max(0.0, min(ta, tb)), min(1.0, max(ta, tb))
            if t1 >= t0:
                ns = max(1, math.ceil(_nrm(_sub(q, p)) * (t1 - t0) / 0.0015))
                mu += [tuple(p[i] + (q[i] - p[i]) * (t0 + (t1 - t0) * k / ns) for i in range(3)) for k in range(ns + 1)]
            if any(_d_estribo(m[0], m[1], m[2], a, b_, R_, colas, dS + 0.0005) < lim for m in mu):
                return True
        return False

    def estribos(padre, normal, centro, posiciones, a, b_, dS, R_, rec, titulo, medidas, origen, pasaje, notas, solo=None):
        solo = solo or (padre["id"] + "|",)
        tpl = _estribo_pts(a, b_, dS, R_)
        colas = [(tpl[0], tpl[1]), (tpl[-2], tpl[-1])]
        inst = []
        for pos in posiciones:
            ok = None
            for dz in (0, 0.002, -0.002, 0.004, -0.004, 0.006, -0.006, 0.008, -0.008, 0.012, -0.012, 0.016, -0.016):
                o = centro(pos + dz)
                ok = next(([fu, fv] for fu, fv in ((1, 1), (-1, 1), (1, -1), (-1, -1))
                           if not choca_estribo(o, normal, fu, fv, a, b_, R_, colas, dS, solo)), None)
                if ok:
                    inst.append([round(o[0], 4), round(o[1], 4), round(o[2], 4)] + ok)
                    break
            if not ok:
                desc["estribos"] += 1
                desc.setdefault("por", {})[padre["grupo"]] = desc.get("por", {}).get(padre["grupo"], 0) + 1
                desc.setdefault("donde", []).append((padre["id"], round(pos, 3)))
        if not inst:
            return
        e = nuevo("acero", padre["piso"], {"tipo": "estribos", "db": dS, "normal": normal, "a": round(a, 5), "b": round(b_, 5), "R": round(R_, 5), "rec": rec,
                                           "plantilla": [list(p) for p in tpl], "instancias": inst},
                  titulo, medidas + [["Estribos dibujados", str(len(inst))]], origen, pasaje=pasaje, notas=notas + [CRUCES],
                  esc=det(padre).get("esc"), vano=det(padre).get("vano"))
        e["padre"] = padre["id"]
        return e

    for c in cols:
        R = RG[c["piso"]]["columna"]
        s_, _, R_ = _offs(R["rec"], R["dS"], R["db"])
        zs = _espaciado(c["z0"], c["z1"], *R["esp"])
        notas = ["Separación medida desde la cara de cada elemento horizontal (cimiento, viga, losa)."]
        # nudo (viga de amarre y losa encima): estribos continuos con la separación de la zona junto a la viga
        Lc = niv[c["piso"]]
        z_nudo = c["z1"] + Lc["hv"] + Lc["hl"]
        dens = R["esp"][1]
        zs += [c["z1"] + R["esp"][0] + dens * i for i in range(int((z_nudo - c["z1"] - R["esp"][0] - 0.02) / dens + 1e-9) + 1)]
        notas.append(f"En el nudo (viga de amarre{' y losa' if Lc['hl'] else ''}) siguen los estribos a {dens * 1000:.0f} mm, la separación "
                     "junto a la viga: supuesto, " + ("el Título E no fija estribos dentro del nudo." if co else
                                                     "la E.070 27.3 a.3 pide al menos 2 estribos en la unión solera-columna."))
        if True:
            sob = [e for e in els if e["grupo"] == "sobrecimiento" and c["piso"] == 1 and e["forma"]["min"][0] - 0.01 <= c["x"] <= e["forma"]["max"][0] + 0.01
                   and e["forma"]["min"][1] - 0.01 <= c["y"] <= e["forma"]["max"][1] + 0.01]
            if sob:
                zz = min(e["forma"]["min"][2] for e in sob) + 0.05
                while zz < -0.02:
                    zs.append(zz)
                    zz += RG[1]["sobrecimiento"]["esp"]
                notas.append(f"En el sobrecimiento: estribos {RG[1]['sobrecimiento']['txt']} ({RG[1]['sobrecimiento']['pas']})." if not co else
                             "En el sobrecimiento: estribos a 100 mm (supuesto: el Título E no los fija dentro del sobrecimiento).")
        pila_de = next((pl[0]["e"]["id"] for pl in pilas if any(x is c for x in pl)), c["e"]["id"])
        ee = estribos(c["e"], "z", lambda z, c=c: (c["x"], c["y"], z), sorted(zs), c["bx"] / 2 - s_, c["by"] / 2 - s_, R["dS"], R_, R["rec"],
                 f"Estribos · {c['e']['ficha']['titulo']}",
                 [["Diámetro", R["tS"]], ["Separación", R["sep_txt"]], ["Gancho", R["gancho_S"]], ["Recubrimiento", f"{R['rec'] * 1000:.0f} mm al estribo"]],
                 "especificación", R["pas_S"], notas + [f"Gancho ({R['pas_gS']}): se dibuja 135° + 6 db."], solo=(c["e"]["id"] + "|", pila_de + "|"))
        if ee:                                             # para la autoprueba: tramo que deben cubrir sin franjas libres
            ee["forma"]["tramo"] = [round(c["z0"], 4), round(z_nudo, 4)]
            ee["forma"]["sep"] = {"primero": R["esp"][0], "junto": dens, "normal": R["esp"][3]}
    for grupo in ("viga", "cimiento", "dintel"):
        if grupo == "cimiento" and not co:
            continue
        for pz in piezas[grupo]:
            if grupo == "dintel" and not any(bd["pz"] is pz for bd in bdin):
                continue
            n = pz["e"]["piso"]
            R = pz["R"] if grupo == "dintel" else RG[n][grupo]
            s_, _, R_ = _offs(R["rec"], R["dS"], R["db"])
            libres = [(pz["a"], pz["b"])]
            marg = 0.02 + R["dS"] / 2 + RG[n]["columna"]["db"] / 2 + 0.004      # transición de las barras + diámetros
            for a_, b2 in zonas(pz, grupo):
                libres = _restar(libres, a_ - marg, b2 + marg)
            pos = [s for s0, s1 in libres if s1 - s0 > 0.03 for s in _espaciado(s0, s1, *R["esp"])]
            zc = (pz["z0"] + pz["z1"]) / 2
            nombre = {"viga": ("viga de amarre" if co else "solera"), "cimiento": "viga de cimentación", "dintel": "dintel"}[grupo]
            sp = " (supuesto)" if grupo == "dintel" else ""
            estribos(pz["e"], "x" if pz["d"] == "X" else "y", lambda s, pz=pz, zc=zc: P(pz, s, 0, zc), pos,
                     pz["w"] / 2 - s_, (pz["z1"] - pz["z0"]) / 2 - s_, R["dS"], R_, R["rec"], f"Estribos · {nombre} ({pz['e']['ficha']['titulo']})",
                     [["Diámetro" + sp, R["tS"]], ["Separación" + sp, R["sep_txt"]],
                      ["Recubrimiento", f"{R['rec'] * 1000:.0f} mm al estribo" + (" (al suelo, E.6.2.3)" if grupo == "cimiento" else "")]],
                     "supuesto" if grupo == "dintel" else "especificación", None if grupo == "dintel" else R["pas_S"],
                     ["No van dentro de columnas ni de nudos: ahí confinan los estribos de la columna."] +
                     (["Dintel: estribos de vigueta de la Tabla E.5.1-3 (decisión de Sergio)." if R.get("fila") else
                       "Dintel: armado supuesto, igual al de la viga de amarre."] if grupo == "dintel" else []))

    for padre, normal, E, (s0, s1), a_, b_, zc, dS, R_, s_est, txt in est_losa:
        estribos(padre, normal, lambda s, E=E, zc=zc: E(s, 0.0, zc), _espaciado(s0, s1, 0.05, s_est, 0, s_est), a_, b_, dS, R_, 0.020,
                 "Estribos de vigueta · No. 2", [["Diámetro", "No. 2 (6,4 mm)"], ["Separación", txt], ["Recubrimiento", "20 mm (C.7.7.1 c)"]],
                 "especificación", "NSR10-TituloE#E.5.1.5", ["Tabla E.5.1-3: estribos de las viguetas según la luz.",
                                                            "Se dibujan entre las caras de los apoyos."])

    # ---------- 6. opción rotulada: grafiles en juntas (CO) / refuerzo horizontal en juntas (PE)
    for e in els:
        if e["grupo"] != "muro" or e["forma"]["tipo"] != "caja" or not e.get("mamposteria"):
            continue
        f = e["forma"]
        i = 0 if e["mamposteria"]["eje"] == "x" else 1
        j = 1 - i
        if f["max"][i] - f["min"][i] < 0.3:
            continue
        cada, db, laterales = (3, 0.004, (-0.25, 0.25)) if co else (2, 0.00635, (0.0,))
        w, segs = f["max"][j] - f["min"][j], []
        z = f["min"][2] + cada * LADRILLO["alto"] - LADRILLO["junta"] / 2
        while z < f["max"][2] - 0.05:
            for fl in laterales:
                p0, p1 = [0.0, 0.0, z], [0.0, 0.0, z]
                p0[i], p1[i] = f["min"][i] + 0.02, f["max"][i] - 0.02
                p0[j] = p1[j] = (f["min"][j] + f["max"][j]) / 2 + fl * w
                segs.append([round(v, 4) for v in p0 + p1])
            z += cada * LADRILLO["alto"]
        if not segs:
            continue
        x = nuevo("acero_opcional", e["piso"], {"tipo": "rectas", "db": db, "segs": segs},
                  ("Grafiles en juntas (opción)" if co else "Refuerzo horizontal en juntas (opción)") + f" · {e['ficha']['titulo']}",
                  [["Barra (ilustrativa)", "grafil de 4 mm" if co else "φ ¼\""], ["Cada", f"{cada} hiladas (ilustrativo)"],
                   ["Barras por junta", str(len(laterales))]], "supuesto", pasaje="NSR10-TituloE#E.4.1.1" if co else "E070-2006#27.1",
                  notas=(["Opción, no requisito: el Título E no regula el grafil en juntas (E.4.1.1: una variación va al Título D).",
                          "Acta 137 de la Comisión Asesora: el grafil no reemplaza las barras de la columneta ni de la viga."] if co else
                         ["Opción: en 1–2 pisos el refuerzo horizontal solo es obligatorio si el cálculo de 27.1 lo exige.",
                          "Separación y barra ilustrativas; si se exige, va continuo y anclado en las columnas."]), esc="muro")
        x["padre"] = e["id"]

    # ---------- 7. vigas de cierre inclinadas = cinta de amarre de la culata (CO E.4.5; PE viga solera inclinada, 3.7 y 29.9).
    # Armado supuesto: el de la viga de amarre / solera del piso (4 barras y sus estribos), que cubre el mínimo de E.4.5.1 (a)
    # (2 No. 3). Barras siguiendo la pendiente, continuas por la cumbrera; en el alero bajan con gancho a 90° dentro de la viga
    # de amarre (anclaje en los extremos, E.4.5.2). Estribos verticales solo donde la viga tiene su alto completo.
    def _abajo(pol, u):
        vs = []
        for (u0, v0), (u1, v1) in zip(pol, pol[1:] + pol[:1]):
            if min(u0, u1) - 1e-4 <= u <= max(u0, u1) + 1e-4:
                vs.append(min(v0, v1) if abs(u1 - u0) < 1e-9 else v0 + (v1 - v0) * (u - u0) / (u1 - u0))
        return min(vs) if vs else None

    def _offset(perfil, d):
        """Polilínea (u, z) desplazada d en perpendicular hacia abajo (d > 0) o hacia arriba (d < 0)."""
        lin = []
        for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]):
            L = math.hypot(u1 - u0, z1 - z0)
            nu, nz = (z1 - z0) / L, -(u1 - u0) / L          # normal hacia abajo
            lin.append(((u0 + nu * d, z0 + nz * d), (u1 - u0, z1 - z0)))
        out = [lin[0][0]]
        for (p, dp), (q, dq) in zip(lin, lin[1:]):
            den = dp[0] * dq[1] - dp[1] * dq[0]
            t_ = ((q[0] - p[0]) * dq[1] - (q[1] - p[1]) * dq[0]) / den
            out.append((p[0] + dp[0] * t_, p[1] + dp[1] * t_))
        (p, dp) = lin[-1]
        out.append((p[0] + dp[0], p[1] + dp[1]))
        return out

    def _en_z(perfil, z):
        """Primer punto del perfil (desde el inicio) donde la cota llega a z."""
        for (u0, z0), (u1, z1) in zip(perfil, perfil[1:]):
            if (z0 - z) * (z1 - z) <= 0 and abs(z1 - z0) > 1e-9:
                k = (z - z0) / (z1 - z0)
                return (u0 + (u1 - u0) * k, z)
        return None

    lin_c = {}
    for e in els:
        if e["grupo"] == "viga_cierre":
            f = e["forma"]
            lin_c.setdefault((f["eje"], round(f["desde"], 4), round(f["hasta"], 4)), []).append(e)
    for (eje_c, w0, w1), grupo_c in lin_c.items():
        grupo_c.sort(key=lambda e: min(u for u, _ in e["forma"]["poligono"]))
        cadenas = []
        for e in grupo_c:
            us = [u for u, _ in e["forma"]["poligono"]]
            if cadenas and abs(min(us) - cadenas[-1][-1][2]) < 1e-4:
                cadenas[-1].append((e, min(us), max(us)))
            else:
                cadenas.append([(e, min(us), max(us))])
        cc = (w0 + w1) / 2
        t_c = w1 - w0
        normal = "y" if eje_c == "x" else "x"
        A3 = (lambda u, lat, z: (cc + lat, u, z)) if eje_c == "x" else (lambda u, lat, z: (u, cc + lat, z))
        for cad in cadenas:
            n = cad[0][0]["piso"]
            R = RG[n]["viga"]
            db, dS = R["db"], R["dS"]
            s_, b_, R_ = _offs(R["rec"], R["dS"], db)
            lat = t_c / 2 - b_
            de = lambda u: next(e for e, a, b in cad if a - 1e-6 <= u <= b + 1e-6)
            arr = lambda u: max(v for e, a, b in cad if a - 1e-6 <= u <= b + 1e-6 for v in [_arriba(e["forma"]["poligono"], u)] if v is not None)
            aba = lambda u: min(v for e, a, b in cad if a - 1e-6 <= u <= b + 1e-6 for v in [_abajo(e["forma"]["poligono"], u)] if v is not None)
            us = sorted({round(u, 6) for e, _, _ in cad for u, _ in e["forma"]["poligono"]})
            planos = [v0 for e, _, _ in cad for (u0, v0), (u1, v1) in zip(e["forma"]["poligono"], e["forma"]["poligono"][1:] + e["forma"]["poligono"][:1])
                      if abs(v1 - v0) < 1e-6 and abs(u1 - u0) > 1e-6 and abs(aba((u0 + u1) / 2) - v0) < 1e-6]
            zt_c = min(planos) if planos else -1e9          # cara superior de la viga de amarre (borde horizontal de abajo, en el alero)
            hc = max(arr(u) - aba(u) for u in us)
            sup_p = [(u, arr(u)) for u in us]
            idx = [i for i, u in enumerate(us) if aba(u) > zt_c + 1e-4]
            inf_p = [(u, aba(u)) for u in us[max(0, min(idx) - 1):max(idx) + 2]] if idx else []
            sup_p = [q for i, q in enumerate(sup_p) if i in (0, len(sup_p) - 1) or abs(
                (q[1] - sup_p[i - 1][1]) * (sup_p[i + 1][0] - q[0]) - (sup_p[i + 1][1] - q[1]) * (q[0] - sup_p[i - 1][0])) > 1e-9]
            inf_p = [q for i, q in enumerate(inf_p) if i in (0, len(inf_p) - 1) or abs(
                (q[1] - inf_p[i - 1][1]) * (inf_p[i + 1][0] - q[0]) - (inf_p[i + 1][1] - q[1]) * (q[0] - inf_p[i - 1][0])) > 1e-9]
            gk = R["gancho"] * db
            k_ = k_of(db)

            def gancho(u, z, sentido):
                """Punto final del gancho vertical que cabe en el concreto (12 db, o menos)."""
                for fr in (1.0, 0.85, 0.7, 0.55):
                    q = (u, z + sentido * gk * fr)
                    if all(conc.tramo_libre(A3(u, sl * lat, z), A3(*q[:1], sl * lat, q[1]), db / 2 + 0.002) for sl in (-1, 1)):
                        return q, fr
                return None, 0

            capas = []
            for capa, perfil, d in (("superior", sup_p, b_), ("inferior", inf_p, -b_)):
                if len(perfil) < 2:
                    continue
                off = _offset(perfil, d)
                pts, notas_g = list(off), []
                for extremo in (0, -1):
                    u_e = perfil[extremo][0]
                    hacia = 1 if extremo == 0 else -1               # hacia adentro de la cadena
                    alero = arr(u_e) - aba(u_e) < 0.02
                    if capa == "superior" and alero:              # el borde superior baja hasta la viga de amarre
                        tramo = pts if extremo == 0 else pts[::-1]
                        q = _en_z(tramo, zt_c + db / 2 + 0.002)
                        if q is None:
                            continue
                        k0 = next(i for i in range(1, len(tramo)) if (tramo[i - 1][1] - q[1]) * (tramo[i][1] - q[1]) <= 0)
                        tramo = [q] + tramo[k0:]
                        pts = tramo if extremo == 0 else tramo[::-1]
                        z_g = -1
                    elif capa == "inferior" and inf_p[extremo][1] <= zt_c + 1e-4:
                        z_g = -1                                  # nace sobre la viga de amarre: gancho hacia abajo
                    else:                                         # cara de corte (mancha): el borde se recorta al recubrimiento
                        u_f = u_e + hacia * (b_ + (k_ if capa == "inferior" else 0))
                        tramo = pts if extremo == 0 else pts[::-1]
                        while len(tramo) > 2 and (tramo[1][0] - u_f) * hacia <= 0:
                            tramo = tramo[1:]
                        (u0, z0), (u1, z1) = tramo[0], tramo[1]
                        tramo = [(u_f, z0 + (z1 - z0) * (u_f - u0) / (u1 - u0))] + tramo[1:]
                        pts = tramo if extremo == 0 else tramo[::-1]
                        z_g = -1 if capa == "superior" else 0
                    if z_g:
                        p_e = pts[extremo]
                        q, fr = gancho(p_e[0], p_e[1], z_g)
                        if q is None:
                            desc["ganchos"] += 1
                            notas_g.append("Un gancho del extremo no se dibuja: no cabe dentro del concreto (se resuelve en el despiece).")
                        else:
                            pts = [q] + pts if extremo == 0 else pts + [q]
                            if fr < 1:
                                notas_g.append(f"Gancho del extremo al {fr * 100:.0f} % de 12 db: el completo no cabe dentro del concreto.")
                capas.append((capa, pts, notas_g))
            # barras de más de 6 m: se parten en la cumbrera con traslapo (las dos barras lado a lado, la segunda hacia adentro)
            ls, ls_txt, pas_ls = traslapo("viga", n, db)
            for capa, pts, notas_g in capas:
                largo = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))
                partes = [(pts, 0.0)]
                if largo > LARGO_MAX:
                    i_c = max(range(1, len(pts) - 1), key=lambda i: pts[i][1]) if len(pts) > 2 else None
                    def a_dist(p, q, L):
                        k = L / math.hypot(q[0] - p[0], q[1] - p[1])
                        return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
                    if i_c is not None and min(math.hypot(pts[i_c + 1][0] - pts[i_c][0], pts[i_c + 1][1] - pts[i_c][1]),
                                               math.hypot(pts[i_c - 1][0] - pts[i_c][0], pts[i_c - 1][1] - pts[i_c][1])) > ls / 2 + 0.05:
                        cA = a_dist(pts[i_c], pts[i_c + 1], ls / 2)
                        cB = a_dist(pts[i_c], pts[i_c - 1], ls / 2)
                        partes = [(pts[:i_c + 1] + [cA], 0.0), ([cB] + pts[i_c:], db + 0.0002)]
                    else:
                        avisos.append("Una barra de viga de cierre pasa de 6 m sin cumbrera donde traslaparla: se resuelve en el despiece.")
                for k, (pp, adentro) in enumerate(partes):
                    for sl in (-1, 1):
                        p3 = [A3(u, sl * (lat - adentro), z) for u, z in pp]
                        lz = [q[2] for q in p3]
                        u_mid = sorted(pp, key=lambda q: q[1])[len(pp) // 2][0]
                        padre = de(max(min(u_mid, cad[-1][2]), cad[0][1]))
                        nts = [f"Capa {capa}: sigue la pendiente a {R['rec'] * 1000:.0f} mm de recubrimiento al estribo y pasa la cumbrera doblada.",
                               "Armado: el de la viga de amarre del piso (decisión del ingeniero, 4-dic); cubre el mínimo de la cinta de amarre de E.4.5.1 (a) "
                               "(2 No. 3)." if co else "Armado supuesto: el de la solera del piso (viga solera inclinada, 3.7 y 29.9).",
                               "Extremos anclados con gancho a 90° dentro de la viga de amarre (E.4.5.2)." if co else
                               "Extremos con gancho a 90° dentro de la solera (supuesto)."] + notas_g
                        med = [["Diámetro", R["tb"]], ["Capa", capa], ["Recubrimiento", f"{R['rec'] * 1000:.0f} mm al estribo"]]
                        if len(partes) > 1:
                            med.append(["Empalme por traslapo", ls_txt])
                            nts.append(f"Tramo {k + 1} de 2: traslapo de {ls * 1000:.0f} mm centrado en la cumbrera; las dos barras van lado a lado.")
                        nuevo_barra(padre, _doblar(p3, 3 * db), db, f"Barra {capa} · viga de cierre ({cad[0][0]['ficha']['titulo']})"
                                    + (f" (tramo {k + 1} de 2)" if len(partes) > 1 else ""), med, "supuesto",
                                    ("NSR10-TituloE#E.4.5" if co else R["pas"]) + (f" · {pas_ls}" if len(partes) > 1 else ""), nts)
            # estribos verticales donde la viga tiene su alto completo
            llenos = [u for u in us if arr(u) - aba(u) >= hc - 1e-4]
            if not llenos:
                continue
            m0, m1 = min(llenos), max(llenos)
            cos_ = min(math.cos(math.atan2(abs(q[1] - p[1]), q[0] - p[0])) for p, q in zip(sup_p, sup_p[1:]))
            esp = tuple((v * cos_ if isinstance(v, float) else v) for v in R["esp"])
            pos = [u for u in _espaciado(m0, m1, *esp) if m0 + 0.02 <= u <= m1 - 0.02]
            b_v = (hc - 2 * s_ / cos_) / 2
            for e, a, b in cad:
                pe = [u for u in pos if a - 1e-6 <= u < b - 1e-6 or (b == cad[-1][2] and abs(u - b) < 1e-6)]
                if not pe:
                    continue
                estribos(e, normal, lambda u: A3(u, 0.0, (arr(u) + aba(u)) / 2), pe, t_c / 2 - s_, b_v, dS, R_, R["rec"],
                         f"Estribos · viga de cierre ({e['ficha']['titulo']})",
                         [["Diámetro (supuesto)", R["tS"]], ["Separación (supuesto)", R["sep_txt"] + ", medida a lo largo de la pendiente"],
                          ["Recubrimiento", f"{R['rec'] * 1000:.0f} mm al estribo"]], "supuesto",
                         "NSR10-TituloE#E.4.5" if co else R["pas_S"],
                         ["Estribos verticales, solo donde la viga tiene su alto completo (en el alero la viga se adelgaza hasta cero)."] +
                         (["E.4.5.1 (a): el refuerzo transversal es «el necesario para mantener en posición» las barras; se usa el de la viga de "
                           "amarre (supuesto)."] if co else []))
    if lin_c:
        sup.append("Vigas de cierre: armado supuesto igual al de la viga de amarre / solera del piso, barras siguiendo la pendiente con "
                   "gancho a 90° dentro de la viga de amarre en el alero")

    if desc["estribos"] or desc["ganchos"]:
        avisos.append(f"Acero: {desc['estribos']} estribo(s) y {desc['ganchos']} gancho(s) o barra(s) no se dibujan porque no caben dentro "
                      "del concreto; se resuelven en el despiece. Los cruces entre barras de elementos distintos se resuelven en obra.")
    sup.append("Acero: diámetros, separaciones y recubrimientos de la especificación; traslapos, pies de arranque, ganchos en Perú y "
               "armado de dinteles son supuestos rotulados en cada ficha")


def _hallazgos(res, els, niv, nuevo):
    """Marca con `hallazgos` los elementos que toca cada hallazgo del motor (por ubicación de la explicación)."""
    def marca(e, titulo):
        lista = e.setdefault("hallazgos", [])
        if titulo not in lista:
            lista.append(titulo)
    sin = []
    expl = res.get("explicaciones") or []
    for g in expl:
        u = g.get("ubicacion")
        titulo = g.get("titulo") or "Hallazgo"
        if not u:
            sin.append(titulo)
            for e in els:
                if any(x in (g.get("elementos") or []) for x in {"cimentacion": ["cimentacion"], "losa": ["losa"]}.get(e["grupo"], [])):
                    marca(e, titulo)
            continue
        for s in u.get("segs") or []:
            n = int(s[4]) if len(s) > 4 else int(u.get("piso") or 1)
            d, c, a, b = _seg({"x0": s[0], "y0": s[1], "x1": s[2], "y1": s[3]})
            for e in els:
                if e["piso"] != n or e["grupo"] not in ("muro", "divisorio", "columna") or e["forma"]["tipo"] != "caja":
                    continue
                mn, mx = e["forma"]["min"], e["forma"]["max"]
                i, j = (0, 1) if d == "X" else (1, 0)
                if e["grupo"] != "columna" and mx[i] - mn[i] < mx[j] - mn[j]:
                    continue                              # muro perpendicular al tramo: solo lo toca en un extremo
                if mn[j] - TOL <= c <= mx[j] + TOL and min(b, mx[i]) - max(a, mn[i]) > 0.01:   # traslapo real (un vecino que solo toca el extremo no cuenta)
                    marca(e, titulo)
        for q in u.get("pts") or []:
            n = int(q[2]) if len(q) > 2 else int(u.get("piso") or 1)
            x, y = _f(q[0]), _f(q[1])
            col = [e for e in els if e["grupo"] == "columna" and e["piso"] == n and
                   e["forma"]["min"][0] - 0.05 <= x <= e["forma"]["max"][0] + 0.05 and e["forma"]["min"][1] - 0.05 <= y <= e["forma"]["max"][1] + 0.05]
            for e in col:
                marca(e, titulo)
            if not col:
                L = niv[n]
                e = nuevo("hallazgo", n, {"tipo": "caja", "min": [x - 0.1, y - 0.1, L["z_base"]], "max": [x + 0.1, y + 0.1, L["z_base"] + L["H"]]},
                          titulo, [["Punto", f"({x:.2f}; {y:.2f})".replace(".", ",")], ["Piso", str(n)]], "dibujo",
                          notas=g.get("detalles") or [], esc="muro")
                marca(e, titulo)
    if not expl:
        for h in res.get("hallazgos") or []:
            amb = h.get("ambito")
            hit = [e for e in els if e.get("ref") == amb]
            for e in hit:
                marca(e, h.get("titulo") or "Hallazgo")
            if not hit:
                sin.append(h.get("titulo") or "Hallazgo")
    return sorted(set(sin))


def _redondea(f):
    r = lambda v: round(v, 4)
    if f["tipo"] in ("barra", "estribos", "rectas"):
        return f
    if f["tipo"] == "caja":
        return {"tipo": "caja", "min": [r(v) for v in f["min"]], "max": [r(v) for v in f["max"]]}
    g = {**f, "poligono": [[r(a), r(b)] for a, b in f["poligono"]], "desde": r(f["desde"]), "hasta": r(f["hasta"])}
    if f.get("huecos"):
        g["huecos"] = [[[r(a), r(b)] for a, b in h] for h in f["huecos"]]
    return g


# ---------------------------------------------------------------- geometría para la autoprueba
def _vertices(f):
    if f["tipo"] == "caja":
        (x0, y0, z0), (x1, y1, z1) = f["min"], f["max"]
        return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    out = []
    for w in (f["desde"], f["hasta"]):
        for u, v in f["poligono"]:
            out.append((w, u, v) if f["eje"] == "x" else (u, w, v) if f["eje"] == "y" else (u, v, w))
    return out


def _ejes(f):
    """Normales de caras y direcciones de aristas de la pieza convexa (caja o prisma)."""
    if f["tipo"] == "caja":
        b = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        return b, b
    ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[f["eje"]]
    m = lambda u, v: (0, u, v) if f["eje"] == "x" else (u, 0, v) if f["eje"] == "y" else (u, v, 0)
    pol = f["poligono"]
    aristas = [m(q[0] - p[0], q[1] - p[1]) for p, q in zip(pol, pol[1:] + pol[:1])]
    normales = [m(q[1] - p[1], -(q[0] - p[0])) for p, q in zip(pol, pol[1:] + pol[:1])]
    return normales + [ax], aristas + [ax]


def _cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def penetracion(f, g):
    """Penetración mínima (m) entre dos piezas convexas por ejes separadores; ≤ 0 = no se solapan."""
    va, vb = _vertices(f), _vertices(g)
    na, ea = _ejes(f)
    nb, eb = _ejes(g)
    ejes = na + nb + [_cruz(a, b) for a in ea for b in eb]
    mejor = math.inf
    for ax in ejes:
        n = math.sqrt(sum(c * c for c in ax))
        if n < 1e-9:
            continue
        ax = tuple(c / n for c in ax)
        pa = [sum(a * c for a, c in zip(ax, v)) for v in va]
        pb = [sum(a * c for a, c in zip(ax, v)) for v in vb]
        pen = min(max(pa), max(pb)) - max(min(pa), min(pb))
        if pen <= 0:
            return pen
        mejor = min(mejor, pen)
    return mejor


def revisar(mod, tol=0.002):
    """Comprobaciones geométricas del modelo. Devuelve dict con listas de problemas (vacías = bien)."""
    els = [e for e in mod["elementos"] if e["grupo"] not in ACERO]
    caja = {e["id"]: (tuple(min(v[i] for v in _vertices(e["forma"])) for i in range(3)),
                      tuple(max(v[i] for v in _vertices(e["forma"])) for i in range(3))) for e in els}
    solapes = []
    piezas = [e for e in els if e["grupo"] not in SIN_SOLAPE]
    for i, a in enumerate(piezas):
        A = caja[a["id"]]
        for bb in piezas[i + 1:]:
            B = caja[bb["id"]]
            if any(min(A[1][k], B[1][k]) - max(A[0][k], B[0][k]) <= tol for k in range(3)):
                continue
            if "losa" in (a["grupo"], bb["grupo"]):
                pen = 1.0                                 # dentro de la losa (no convexa) no debe haber nada
            else:
                pen = penetracion(a["forma"], bb["forma"])
            if pen > tol:
                solapes.append((a["id"], bb["id"], round(pen, 4)))
    col_lad = [s for s in solapes if {s[0].split(":")[0], s[1].split(":")[0]} & {"columna"} and
               {s[0].split(":")[0], s[1].split(":")[0]} & {"muro", "divisorio", "cuchilla"}]
    # cuchillas apoyadas: su base está sobre la cara superior de una viga de amarre del mismo eje
    vigas = [e for e in els if e["grupo"] == "viga"]
    cuch_mal = []
    for e in (e for e in els if e["grupo"] == "cuchilla"):
        f = e["forma"]
        base = [u for u, v in f["poligono"] if abs(v - e["apoyo_z"]) < 1e-6]
        w0, w1 = f["desde"], f["hasta"]
        i = 0 if f["eje"] == "x" else 1          # eje del espesor
        j = 1 - i
        ok = sum(max(0, min(max(base), g["forma"]["max"][j]) - max(min(base), g["forma"]["min"][j]))
                 for g in vigas if abs(g["forma"]["max"][2] - e["apoyo_z"]) < 1e-6 and
                 g["forma"]["min"][i] <= w0 + 1e-6 and g["forma"]["max"][i] >= w1 - 1e-6)
        if ok < 0.5 * (max(base) - min(base)):
            cuch_mal.append((e["id"], round(ok, 3)))
    # correas apoyadas: en cada apoyo la cara inferior toca la cara superior de la viga de cierre
    cierres = [e for e in els if e["grupo"] == "viga_cierre"]
    corr_mal = []
    for e in (e for e in els if e["grupo"] == "correa"):
        f = e["forma"]
        abajo = sorted(f["poligono"], key=lambda q: q[1])[:2]
        for l in e["apoyos"]:
            toca = False
            for g in cierres:
                if not (g["forma"]["desde"] - 1e-6 <= l <= g["forma"]["hasta"] + 1e-6):
                    continue
                sup_ = [_arriba(g["forma"]["poligono"], u) for u, _ in abajo]
                if all(s_ is not None and abs(s_ - v) < 1e-3 for s_, (_, v) in zip(sup_, abajo)):
                    toca = True
            if not toca:
                corr_mal.append((e["id"], l))
    return {"solapes": solapes, "columnas_en_ladrillo": col_lad, "cuchillas_sin_apoyo": cuch_mal, "correas_sin_contacto": corr_mal}


def _arriba(pol, u):
    """Cota más alta del borde del polígono en la abscisa u (None si u queda fuera)."""
    vs = []
    for (u0, v0), (u1, v1) in zip(pol, pol[1:] + pol[:1]):
        if min(u0, u1) - 1e-4 <= u <= max(u0, u1) + 1e-4:
            vs.append(max(v0, v1) if abs(u1 - u0) < 1e-9 else v0 + (v1 - v0) * (u - u0) / (u1 - u0))
    return max(vs) if vs else None


def _poli_estribo(f, inst):
    T = _a_mundo(f["normal"], inst[:3], inst[3], inst[4])
    return [T(*p) for p in f["plantilla"]]


def revisar_acero(mod, tol=0.0005):
    """Comprobaciones del acero: barras enteras dentro del concreto (con su radio: su pieza y las piezas donde ancla) y con
    tramo en su pieza; recubrimiento
    medido de cada familia de estribos igual al de la especificación (±0,5 mm); estribos sin cruces con barras ni con
    otros estribos; barras sin cruces entre sí. Devuelve listas de problemas (vacías = bien)."""
    els = mod["elementos"]
    por_id = {e["id"]: e for e in els}
    conc = _Concreto(els)
    rej = _Rejilla()
    out = {"barras_fuera_del_concreto": [], "barras_fuera_de_su_pieza": [], "recubrimiento_distinto": [],
           "estribos_que_cruzan": [], "barras_que_cruzan": [], "recubrimientos": {}, "cruces_entre_piezas": 0}
    padre = lambda tag: por_id[tag.split("#")[0]]["padre"]

    def caja_de(i):                                        # caja envolvente de la pieza (caja o prisma, p. ej. la losa)
        f = por_id[i]["forma"]
        if f["tipo"] == "caja":
            return f
        v = _vertices(f)
        return {"min": [min(q[k] for q in v) for k in range(3)], "max": [max(q[k] for q in v) for k in range(3)]}
    barras = [e for e in els if e["forma"]["tipo"] == "barra"]
    for e in barras:
        f = e["forma"]
        pts, r = [tuple(p) for p in f["puntos"]], f["db"] / 2
        ms = []
        for p, q in zip(pts, pts[1:]):
            n = max(1, math.ceil(_nrm(_sub(q, p)) / 0.01))
            ms += [_add(p, _sub(q, p), k / n) for k in range(n)]
        ms.append(pts[-1])
        malos = sum(1 for m in ms if not conc.libre(m, r))
        if malos:
            out["barras_fuera_del_concreto"].append((e["id"], malos))
        pf = caja_de(e["padre"])
        if not any(all(pf["min"][i] - 1e-6 <= m[i] <= pf["max"][i] + 1e-6 for i in range(3)) for m in ms):
            out["barras_fuera_de_su_pieza"].append(e["id"])
        rej.add(pts, r, e["id"])
    tags_b = {e["id"] for e in barras}
    for e in barras:                                       # cruces dentro de la misma pieza = falla; entre piezas = informativo
        pts, r = [tuple(p) for p in e["forma"]["puntos"]], e["forma"]["db"] / 2
        otras = {t for t in tags_b if padre(t) != e["padre"]}
        if rej.choca(pts, r, ignora={e["id"]} | (tags_b - otras), tol=tol):
            out["cruces_entre_piezas"] += 1
        hit = rej.choca(pts, r, ignora={e["id"]} | otras, tol=tol)
        if hit:
            out["barras_que_cruzan"].append((e["id"], hit))
    est = []
    for e in (e for e in els if e["forma"]["tipo"] == "estribos"):
        f, pf = e["forma"], caja_de(e["padre"])
        ejes = {"z": (0, 1), "x": (1, 2), "y": (0, 2)}[f["normal"]]
        medido = math.inf
        for k, inst in enumerate(f["instancias"]):
            pol = _poli_estribo(f, inst)
            medido = min(medido, min(min(p[i] - pf["min"][i], pf["max"][i] - p[i]) for p in pol for i in ejes))
            hit = rej.choca(pol, f["db"] / 2, tol=tol)
            if hit and padre(hit) != e["padre"]:
                out["cruces_entre_piezas"] += 1
                hit = rej.choca(pol, f["db"] / 2, tol=tol, ignora={t for t in tags_b if padre(t) != e["padre"]})
            if hit:
                out["estribos_que_cruzan"].append((e["id"], k, hit))
            est.append((pol, f["db"] / 2, f"{e['id']}#{k}"))
        medido -= f["db"] / 2
        out["recubrimientos"].setdefault(por_id[e["padre"]]["grupo"], set()).add(round(medido * 1000, 1))
        if abs(medido - f["rec"]) > tol:
            out["recubrimiento_distinto"].append((e["id"], round(medido * 1000, 2), f["rec"] * 1000))
    # barras de ≤ 6 m; traslapo medido = el del método; empalme dentro del tercio medio salvo los avisados
    out.update({"barras_de_mas_de_6m": [], "traslapo_distinto": [], "empalme_fuera_sin_aviso": [], "empalmes": 0,
                "estribos_de_columna_con_franja": []})
    for e in barras:
        if _plen([tuple(p) for p in e["forma"]["puntos"]]) > 6.0 + 1e-6:
            out["barras_de_mas_de_6m"].append(e["id"])
        em = e.get("empalme")
        if not em:
            continue
        out["empalmes"] += 1
        u = em["eje"]
        a_pts, b_pts = por_id[em["con"]]["forma"]["puntos"], e["forma"]["puntos"]
        solape = max(_dot(u, p) for p in a_pts) - min(_dot(u, p) for p in b_pts)
        if abs(solape - em["ls"]) > 0.001 or abs(em["ls"] - _ls_esperado(mod, e)) > 0.001:
            out["traslapo_distinto"].append((e["id"], round(solape, 4), em["ls"], round(_ls_esperado(mod, e), 4)))
        if em["en_tercio_medio"]:
            t0, t1 = _dot(u, em["tercio_medio"][:3]), _dot(u, em["tercio_medio"][3:])
            if not (t0 - 1e-6 <= _dot(u, em["desde"]) and _dot(u, em["hasta"]) <= t1 + 1e-6):
                out["empalme_fuera_sin_aviso"].append(e["id"])
        elif not any("tercio medio" in a for a in mod["meta"]["avisos"]):
            out["empalme_fuera_sin_aviso"].append(e["id"])
    # estribos de columna continuos de la base al techo del nudo (sin franjas libres), primer estribo a la distancia pedida
    for e in (e for e in els if e["forma"]["tipo"] == "estribos" and e["forma"].get("tramo")):
        f = e["forma"]
        z0, z1 = f["tramo"]
        sp = f["sep"]
        zs = sorted(i[2] for i in f["instancias"] if i[2] >= z0 - 1e-6)
        tol = 0.0165                                      # un estribo puede correrse hasta 16 mm para no chocar
        huecos = [b - a for a, b in zip([z0] + zs, zs + [z1])]
        if not zs or abs(zs[0] - z0 - sp["primero"]) > tol or max(huecos[1:-1] or [0]) > sp["normal"] + 2 * tol or huecos[-1] > sp["junto"] + 2 * tol:
            out["estribos_de_columna_con_franja"].append((e["id"], round(zs[0] - z0, 3) if zs else None, round(max(huecos), 3)))
    rej2 = _Rejilla()
    for pol, r, tag in est:
        rej2.add(pol, r, tag)
    for pol, r, tag in est:
        hit = rej2.choca(pol, r, ignora={tag}, tol=tol)
        if hit and padre(hit) != padre(tag):
            out["cruces_entre_piezas"] += 1
            hit = None
        if hit:
            out["estribos_que_cruzan"].append((tag, hit))
    return out


def _ls_esperado(mod, e):
    """Traslapo que pide el método o pasaje citado, calculado aparte para la autoprueba (m)."""
    db = e["forma"]["db"]
    grupo = {x["id"]: x["grupo"] for x in mod["elementos"]}[e["padre"]]
    if mod["pais"] == "CO":                               # C.12.2.2 «otros casos» y C.12.15 clase B; f'c de la especificación
        fc = 17.0 if grupo == "cimiento" else 17.5
        return max(1.3 * 420 / (1.4 * min(math.sqrt(fc), 8.3)) * db * 1000, 300) / 1000
    if grupo == "columna":
        return 45 * db                                    # E.070 11.5
    import metodos as MET
    return MET.e060_traslape(MET.e060_ld(420, 17.15, db * 1000, tabla=True)["valor"])["valor"] / 1000


def muros_sin_pieza(proyecto, mod):
    """Muros del proyecto sin ninguna pieza propia (descontando los que quedan enteros dentro de columnas)."""
    con = {e["ref"] for e in mod["elementos"] if e["grupo"] in ("muro", "divisorio")}
    faltan = []
    for m in proyecto["muros"]:
        if m["id"] in con:
            continue
        d, c, a, b = _seg(m)
        cp = [k for k in proyecto.get("columnas", []) if int(k["piso"]) == int(m["piso"])]
        t = _f(proyecto["niveles"][str(m["piso"])]["t"])
        if _restar_total(_sin_columnas([(a, b)], d, c, t, cp)) > 0.05:
            faltan.append(m["id"])
    return faltan


def _restar_total(ivs):
    return sum(b - a for a, b in ivs)


# ---------------------------------------------------------------- ejemplos del front (app/web/index.html, ejemplo())
def ejemplo(pais):
    """La casa de 6 × 8 m y 2 pisos del botón «Cargar ejemplo», en formato proyecto, con las columnas que propone el
    script (plano.propuestas_de) aceptadas como del usuario."""
    muros, vanos = [], []

    def mu(piso, x0, y0, x1, y1, vs=()):
        L = abs(x1 - x0) + abs(y1 - y0)
        k = len([m for m in muros if m["piso"] == piso]) + 1
        pt = lambda s: (x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L)
        c = 0.0
        for tipo, d, w, alto, _alf in vs:
            if d > c:
                muros.append({"id": f"M{piso}{k}.{len(muros)}", "piso": piso, **dict(zip(("x0", "y0"), pt(c))), **dict(zip(("x1", "y1"), pt(d))),
                              "estructural": True, "origen": "cota"})
            vanos.append({"id": f"V{len(vanos) + 1}", "piso": piso, "tipo": tipo, **dict(zip(("x0", "y0"), pt(d))),
                          **dict(zip(("x1", "y1"), pt(d + w))), "alto": alto, "origen": "cota"})
            c = d + w
        muros.append({"id": f"M{piso}{k}.{len(muros)}", "piso": piso, **dict(zip(("x0", "y0"), pt(c))), **dict(zip(("x1", "y1"), pt(L))),
                      "estructural": True, "origen": "cota"})
    mu(1, 0, 0, 6, 0, [["puerta", 2.5, 1, 2.1, 0], ["ventana", 4.3, 1.2, 1.2, .9]]); mu(1, 6, 0, 6, 4); mu(1, 6, 4, 6, 8)
    mu(1, 0, 8, 3, 8, [["ventana", .9, 1.2, 1.2, .9]]); mu(1, 3, 8, 6, 8); mu(1, 0, 0, 0, 4); mu(1, 0, 4, 0, 8)
    mu(1, 0, 4, 3, 4); mu(1, 3, 4, 6, 4, [["puerta", .4, .9, 2.1, 0]]); mu(1, 3, 4, 3, 8)
    mu(2, 0, 0, 6, 0, [["ventana", 2.4, 1.2, 1.2, .9]]); mu(2, 6, 0, 6, 4); mu(2, 6, 4, 6, 8); mu(2, 0, 8, 6, 8); mu(2, 0, 0, 0, 4); mu(2, 0, 4, 0, 8)
    mu(2, 0, 4, 6, 4, [["puerta", 1, .9, 2.1, 0]])
    for m in muros + vanos:
        for k in ("x0", "y0", "x1", "y1"):
            m[k] = round(m[k], 3)
    p = {"version": 1, "pais": pais, "pisos": 2, "uso": "vivienda", "tipologia": "mamposteria_confinada",
         "ubicacion": {"departamento": "Meta", "municipio": "Villavicencio"} if pais == "CO" else
         {"departamento": "JUNIN", "provincia": "HUANCAYO", "distrito": "HUANCAYO"},
         "niveles": {"1": {"altura_libre": 2.4, "t": 0.12}, "2": {"altura_libre": 2.4, "t": 0.12}},
         "muros": muros, "vanos": vanos, "vanos_revisados": True, "columnas": []}
    if pais == "CO":
        p["tipo_cubierta"] = "liviana"
    import plano
    for _ in range(6):                                  # rondas, como servidor._proponer
        nuevas = plano.propuestas_de(p, metodo_co=True)
        if not nuevas:
            break
        p["columnas"] += [{"piso": c["piso"], "x": _f(c["x"]), "y": _f(c["y"]), "bx": _f(c["bx"]), "by": _f(c["by"]), "origen": "usuario"}
                          for c in nuevas]
    return p


def _autoprueba():
    import proyecto as PR
    evid = Path(__file__).resolve().parent / "evidencia" / "visor3d"
    evid.mkdir(parents=True, exist_ok=True)
    neiva = json.loads((RAIZ / "05_demo" / "plano_neiva" / "proyecto.json").read_text(encoding="utf-8"))
    casos = [("neiva", neiva), ("ejemplo_co", ejemplo("CO")), ("ejemplo_pe", ejemplo("PE"))]
    malos = 0
    for nombre, p in casos:
        err, _ = PR.validar(p)
        assert not err, (nombre, err[:5])
        res = None
        try:                                              # resultado real del motor por la misma vía del servidor
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import servidor as SV
            pc = PR.confirmar(p, "autoprueba", "2026-12-02")
            res = SV._respuesta_evaluacion(pc, PR.evaluar(pc, fila_sin_verificar=True), con_informe=False)
        except Exception as ex:                           # sin servidor la prueba de geometría sigue
            print(f"  ({nombre}: sin resultado del motor: {type(ex).__name__}: {ex})")
        t0 = time.perf_counter()
        mod = modelo3d(p, res)
        dt = time.perf_counter() - t0
        json.dumps(mod)
        rv = revisar(mod)
        faltan = muros_sin_pieza(p, mod)
        cuenta = {}
        for e in mod["elementos"]:
            cuenta[e["grupo"]] = cuenta.get(e["grupo"], 0) + 1
        n_h = sum(1 for e in mod["elementos"] if e.get("hallazgos"))
        print(f"{nombre}: {len(mod['elementos'])} piezas en {dt:.2f} s · " + ", ".join(f"{k} {v}" for k, v in cuenta.items()))
        print(f"  solapes {len(rv['solapes'])} · columnas dentro de ladrillo {len(rv['columnas_en_ladrillo'])} · "
              f"cuchillas sin apoyo {len(rv['cuchillas_sin_apoyo'])} · correas sin contacto {len(rv['correas_sin_contacto'])} · "
              f"muros sin pieza {len(faltan)} · elementos con hallazgo {n_h}")
        for k in ("solapes", "cuchillas_sin_apoyo", "correas_sin_contacto"):
            for x in rv[k][:8]:
                print(f"    {k}: {x}")
        for a in mod["meta"]["avisos"]:
            print(f"  aviso: {a}")
        t1 = time.perf_counter()
        ra = revisar_acero(mod)
        formas = {}
        for e in mod["elementos"]:
            if e["grupo"] in ACERO:
                formas[e["forma"]["tipo"]] = formas.get(e["forma"]["tipo"], 0) + (len(e["forma"]["instancias"]) if e["forma"]["tipo"] == "estribos" else 1)
        print(f"  acero ({time.perf_counter() - t1:.1f} s de revisión): {formas.get('barra', 0)} barras, {formas.get('estribos', 0)} estribos, "
              f"{formas.get('rectas', 0)} muros con la opción de juntas · fuera del concreto {len(ra['barras_fuera_del_concreto'])} · "
              f"sin tramo en su pieza {len(ra['barras_fuera_de_su_pieza'])} · recubrimiento distinto {len(ra['recubrimiento_distinto'])} · "
              f"estribos que cruzan en su pieza {len(ra['estribos_que_cruzan'])} · barras que cruzan en su pieza {len(ra['barras_que_cruzan'])} · "
              f"cruces entre piezas (informativo, se resuelven en obra) {ra['cruces_entre_piezas']}")
        print("  recubrimiento medido al estribo (mm): " + ", ".join(f"{g} {sorted(v)}" for g, v in ra["recubrimientos"].items()))
        print(f"  largo: barras de más de 6 m {len(ra['barras_de_mas_de_6m'])} · empalmes {ra['empalmes']} · traslapo distinto del método "
              f"{len(ra['traslapo_distinto'])} · empalme fuera del tercio medio sin aviso {len(ra['empalme_fuera_sin_aviso'])} · "
              f"columnas con franja sin estribos {len(ra['estribos_de_columna_con_franja'])}")
        for k in ("barras_de_mas_de_6m", "traslapo_distinto", "empalme_fuera_sin_aviso", "estribos_de_columna_con_franja"):
            for x in ra[k][:5]:
                print(f"    {k}: {x}")
        for k in ("barras_fuera_del_concreto", "recubrimiento_distinto", "estribos_que_cruzan", "barras_que_cruzan"):
            for x in ra[k][:5]:
                print(f"    {k}: {x}")
        bien_acero = not any(v for k, v in ra.items() if k not in ("recubrimientos", "cruces_entre_piezas", "empalmes")) and formas.get("barra", 0) and formas.get("estribos", 0)
        bien = (not any(rv.values()) and not faltan and dt < 5 and cuenta.get("cuchilla", 0) >= 2 and cuenta.get("correa", 0) >= 4
                and cuenta.get("teja") == 2 and len([m for m in p["muros"]]) <= cuenta.get("muro", 0) + cuenta.get("divisorio", 0)
                and bien_acero)
        (evid / f"{nombre}.json").write_text(json.dumps(mod, ensure_ascii=False), encoding="utf-8")
        for cum in ("x", "y"):                            # la cubierta girada: otras cuchillas, vigas de cierre y correas
            mc = modelo3d(p, res, cubierta={"cumbrera": cum})
            rc = revisar(mc)
            n_c = {g: sum(1 for e in mc["elementos"] if e["grupo"] == g) for g in ("cuchilla", "viga_cierre", "correa")}
            ok_c = mc["meta"]["cubierta"]["cumbrera"] == cum and not any(rc.values()) and n_c["correa"] >= 4
            print(f"  cumbrera {cum}: {n_c['cuchilla']} cuchillas, {n_c['viga_cierre']} vigas de cierre, {n_c['correa']} correas · "
                  f"solapes {len(rc['solapes'])} · cuchillas sin apoyo {len(rc['cuchillas_sin_apoyo'])} · correas sin contacto "
                  f"{len(rc['correas_sin_contacto'])}" + ("" if ok_c else "  ← FALLA"))
            for a in mc["meta"]["avisos"]:
                if "cumbrera" in a or "correa" in a or "cubierta" in a:
                    print(f"    aviso: {a}")
            bien = bien and ok_c
            (evid / f"{nombre}_cub_{cum}.json").write_text(json.dumps(mc, ensure_ascii=False), encoding="utf-8")
        malos += not bien
    # prueba negativa: una columna metida en medio de un muro sin descontar debe detectarse
    mod = modelo3d(ejemplo("CO"))
    m = next(e for e in mod["elementos"] if e["grupo"] == "muro" and e["forma"]["max"][0] - e["forma"]["min"][0] > 1)
    f = m["forma"]
    xm = (f["min"][0] + f["max"][0]) / 2
    mod["elementos"].append({"id": "columna:x", "grupo": "columna", "piso": 1, "forma": {"tipo": "caja", "min": [xm - .06, f["min"][1], f["min"][2]],
                             "max": [xm + .06, f["max"][1], f["max"][2]]}})
    assert revisar(mod)["columnas_en_ladrillo"], "la prueba negativa no detectó la columna dentro del ladrillo"
    assert penetracion({"tipo": "caja", "min": [0, 0, 0], "max": [1, 1, 1]}, {"tipo": "prisma", "eje": "x", "poligono": [[0.5, 0.5], [2, 0.5], [2, 2]], "desde": 0, "hasta": 1}) > 0.1
    assert penetracion({"tipo": "caja", "min": [0, 0, 0], "max": [1, 1, 1]}, {"tipo": "prisma", "eje": "x", "poligono": [[0, 1], [2, 1], [2, 2]], "desde": 0, "hasta": 1}) <= 0
    print("prueba negativa (columna dentro de ladrillo): detectada")
    # pruebas negativas del acero: barra que sale del concreto, recubrimiento distinto, estribo sobre una barra
    mod = modelo3d(ejemplo("PE"))
    br = next(e for e in mod["elementos"] if e["forma"]["tipo"] == "barra")
    br["forma"]["puntos"][0] = [v + 0.5 for v in br["forma"]["puntos"][0]]
    es = next(e for e in mod["elementos"] if e["forma"]["tipo"] == "estribos" and e["forma"]["normal"] == "z")
    es["forma"]["rec"] += 0.005
    es2 = next(e for e in mod["elementos"] if e["forma"]["tipo"] == "estribos" and e["forma"]["normal"] != "z")
    ra = revisar_acero(mod)
    i0 = es2["forma"]["instancias"][0]
    es2["forma"]["instancias"].append([i0[0] + 0.001, i0[1] + 0.001, i0[2], i0[3], i0[4]])   # estribo encimado a 1 mm de otro
    ra2 = revisar_acero(mod)
    assert ra["barras_fuera_del_concreto"], "no detectó la barra fuera del concreto"
    assert ra["recubrimiento_distinto"], "no detectó el recubrimiento distinto"
    assert any(str(x[0]).startswith(es2["id"]) for x in ra2["estribos_que_cruzan"]), "no detectó el estribo encimado"
    print("pruebas negativas del acero (barra fuera, recubrimiento distinto, estribo encimado): detectadas")
    mod = modelo3d(ejemplo("CO"))                       # barra de 7 m, traslapo acortado, nudo sin estribos
    br = next(e for e in mod["elementos"] if e["forma"]["tipo"] == "barra" and not e.get("empalme") and e["ficha"]["titulo"].startswith("Barra vertical"))
    br["forma"]["puntos"][-1] = [br["forma"]["puntos"][-1][0], br["forma"]["puntos"][-1][1], br["forma"]["puntos"][-1][2] + 7]
    em = next(e for e in mod["elementos"] if e.get("empalme"))
    em["forma"]["puntos"] = [[q[i] + em["empalme"]["eje"][i] * 0.05 for i in range(3)] for q in em["forma"]["puntos"]]
    es = next(e for e in mod["elementos"] if e["forma"]["tipo"] == "estribos" and e["forma"].get("tramo"))
    z1 = es["forma"]["tramo"][1]
    es["forma"]["instancias"] = [i for i in es["forma"]["instancias"] if i[2] < z1 - 0.25]
    ra = revisar_acero(mod)
    assert ra["barras_de_mas_de_6m"] and ra["traslapo_distinto"] and ra["estribos_de_columna_con_franja"], "no detectó largo, traslapo o nudo"
    print("pruebas negativas (barra de más de 6 m, traslapo acortado 5 cm, nudo sin estribos): detectadas")
    # cubierta con mancha en L (pedido de Sergio, 3-dic): 6,12 × 8,12 menos 2,06 × 3,06 (quiebre fuera de la cumbrera),
    # en una y dos aguas: correas recortadas en el quiebre, una correa de borde, nada de teja en la muesca, acero en 0
    pL = dict(ejemplo("CO"), cubierta_contorno=[[-0.06, -0.06], [6.06, -0.06], [6.06, 5.0], [4.0, 5.0], [4.0, 8.06], [-0.06, 8.06]])
    for ag in (2, 1):
        for cum in ("x", "y"):
            mL = modelo3d(dict(pL, cubierta_aguas=ag), cubierta={"cumbrera": cum})
            cor = [e for e in mL["elementos"] if e["grupo"] == "correa"]
            rL, aL = revisar(mL), revisar_acero(mL)
            ext = 4.0 + CUBIERTA["alero_frontal_m"] if cum == "x" else 5.0 + CUBIERTA["alero_frontal_m"]
            recortadas = sum(abs(e["forma"]["hasta"] - ext) < 0.01 for e in cor)      # termina en el quiebre + alero
            de_borde = sum(1 for e in cor if e.get("borde"))
            ok_L = (mL["meta"]["cubierta"]["aguas"] == ag and recortadas >= 2 and de_borde >= 1
                    and not any(rL.values()) and not aL["barras_fuera_del_concreto"] and not aL["barras_que_cruzan"]
                    and any(a.startswith("Borde sin apoyo") for a in mL["meta"]["avisos"]))   # el quiebre no tiene muro
            # toda la teja cae dentro de la mancha más el alero
            for e in (e for e in mL["elementos"] if e["grupo"] == "teja"):
                f = e["forma"]
                l0, l1, s0_, s1_ = f["desde"], f["hasta"], min(q[0] for q in f["poligono"]), max(q[0] for q in f["poligono"])
                x0_, y0_, x1_, y1_ = (l0, s0_, l1, s1_) if cum == "x" else (s0_, l0, s1_, l1)
                cx, cy = (x0_ + x1_) / 2, (y0_ + y1_) / 2
                ok_L = ok_L and not (cx > 4.0 + 0.45 and cy > 5.0 + 0.45)                 # nada de teja en la muesca
            if not ok_L:
                malos += 1
            print(f"  mancha en L, {ag} agua(s), cumbrera {cum}: {len(cor)} correas, {recortadas} recortadas en el quiebre, "
                  f"{de_borde} de borde · solapes {len(rL['solapes'])} · acero fuera {len(aL['barras_fuera_del_concreto'])}" + ("" if ok_L else "  ← FALLA"))
    # muro inclinado con puerta y ventana: piezas de muro, abertura, dintel, viga y cimiento, sin solapes
    for pais in ("CO", "PE"):
        pi = ejemplo(pais)
        pi["muros_inclinados"] = [{"id": "I9", "piso": 1, "x0": 0.5, "y0": 0.5, "x1": 2.3, "y1": 2.9, "estructural": True,
                                   "origen": "cota", "vanos": [{"id": "PI9", "tipo": "puerta", "desde": 0.8, "hasta": 1.6,
                                                                "alto": 2.1, "origen": "cota"}]}]
        mi = modelo3d(pi)
        g = {e["grupo"] for e in mi["elementos"] if "I9" in e["ficha"]["titulo"] + str(e.get("ref", ""))}
        ok_i = {"muro", "abertura", "dintel", "viga", "cimiento"} <= g
        if not ok_i:
            malos += 1
        print(f"  muro inclinado {pais}: grupos {sorted(g)}" + ("" if ok_i else "  ← FALLA"))
    print("autoprueba de modelo3d: " + ("OK" if not malos else f"FALLA ({malos} caso(s))"))
    return malos == 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        p = p.get("proyecto", p)
        s = json.dumps(modelo3d(p), ensure_ascii=False)
        (Path(sys.argv[2]).write_text(s, encoding="utf-8") if len(sys.argv) > 2 else print(s))
    else:
        sys.exit(0 if _autoprueba() else 1)
