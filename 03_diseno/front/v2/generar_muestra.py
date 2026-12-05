"""Respuestas congeladas del motor para prototipo_v2.html (el prototipo no calcula nada).

Abre el prototipo con Playwright, exporta la casa de ejemplo y sus variantes, las pasa por el motor REAL (proyecto.validar,
confirmar, evaluar; informe.generar; plano.propuestas_de; asistente.responder con un modelo de muestra) y escribe el
resultado dentro del HTML, entre /*MUESTRA*/ y /*FIN*/, indexado por la clave del proyecto exportado.

Este archivo es además el BORRADOR de lo que el servidor debe devolver y hoy no existe en motor/ (ver PROPUESTA_V2.md):
tablero por elemento, hallazgos con ubicación y datos para «Ver por qué», y comparación de una alternativa. Nada de eso está aprobado ni liberado.
Los textos en lenguaje sencillo son un borrador de Claude sin aprobar.

Uso: python -X utf8 03_diseno/front/v2/generar_muestra.py
"""
import csv
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent.parent
sys.path.insert(0, str(RAIZ / "motor"))
import asistente
import flujo
import informe
import plano
import proyecto as P
import requisitos_co

POR, FECHA = "Ejemplo", "2026-11-30"
HTML = AQUI / "prototipo_v2.html"

# ---------------------------------------------------------------- textos en lenguaje sencillo (BORRADOR, sin aprobar)
# (título, qué compara el chequeo, para qué sirve y qué NO demuestra, qué hacer). No afirman efectos físicos que el chequeo no calcula.
NO_CALCULA = " Esta revisión no calcula cómo se comportará la casa en un sismo."
TEXTOS = {
    "longitud": ("Faltan muros que cuenten en la dirección {dir} del piso {piso}",
                 "El chequeo suma los metros de muro de carga que cuentan en esa dirección y los compara con el mínimo que pide el "
                 "reglamento para esta casa y esta ubicación.",
                 "Sirve para saber si hay suficiente muro en cada dirección. Un tramo solo cuenta si tiene columna en sus dos extremos "
                 "y muro confinado debajo; los que no cuentan salen en gris con su motivo." + NO_CALCULA,
                 "Posibles cambios, por evaluar: añadir o alargar muros de carga en esa dirección, achicar vanos, o poner las columnas "
                 "que faltan a los tramos que hoy no cuentan. Cada cambio se revisa de nuevo."),
    "simetria": ("Los muros están repartidos hacia un lado (piso {piso}, dirección {dir})",
                 "El chequeo ubica el centro de las longitudes de los muros que cuentan y mide qué tan lejos queda del centro del "
                 "rectángulo de la planta. El reglamento limita esa distancia a una fracción del ancho.",
                 "Sirve para comprobar que los muros estén repartidos a ambos lados de la casa. Es una comparación geométrica: no "
                 "calcula giros ni esfuerzos." + NO_CALCULA,
                 "Posibles cambios, por evaluar: añadir muro de carga en el lado que tiene menos, o volver de carga (con columnas) uno "
                 "que hoy no cuenta."),
    "mismo_plano": ("Demasiado muro en una sola línea (piso {piso}, dirección {dir})",
                    "El chequeo suma los muros que cuentan sobre cada línea y compara la línea más cargada con el total de esa "
                    "dirección. El reglamento pide que una sola línea no pase de la mitad.",
                    "Sirve para comprobar que la casa no dependa de una sola línea de muros. Es una comparación de longitudes." + NO_CALCULA,
                    "Posible cambio, por evaluar: llevar parte de esos muros a otra línea paralela."),
    "separacion": ("Columnas demasiado separadas",
                   "El chequeo mide la distancia entre columnas seguidas sobre un mismo muro y la compara con el máximo del reglamento.",
                   "Sirve para comprobar que cada tramo de muro quede entre columnas a una distancia limitada. No calcula qué le "
                   "pasaría a ese tramo." + NO_CALCULA,
                   "Posible cambio, por evaluar: una columna intermedia en cada tramo marcado."),
    "columna_faltante": ("Faltan columnas en extremos, cruces o bordes de puertas y ventanas",
                         "El chequeo recorre los puntos donde el reglamento pide columna (extremos de muro, cruces de muros de carga y "
                         "bordes de vanos) y marca los que no tienen ninguna.",
                         "Sirve para saber qué muros quedan confinados: un tramo sin columna en un extremo no entra en la suma de muros "
                         "que cuentan." + NO_CALCULA,
                         "Posible cambio, por evaluar: una columna en cada punto marcado."),
    "columna_sin_apoyo": ("Columnas del 2.º piso sin columna debajo",
                          "En estos puntos el plano sí tiene columna en el 2.º piso, pero no hay una columna alineada en el 1.º. El "
                          "motor no la cuenta en ningún chequeo.",
                          "El reglamento pide columnas continuas desde la cimentación. Esta revisión no demuestra cómo bajaría la carga "
                          "de esa columna.",
                          "Posibles cambios, por evaluar: añadir la columna de abajo en el mismo punto, o mover el vano o el muro del "
                          "2.º piso para que coincida con una columna del 1.º."),
    "sin_apoyo": ("Muros del 2.º piso sin muro confinado debajo",
                  "El chequeo busca, bajo cada tramo de muro de carga del 2.º piso, un muro del 1.º en la misma línea y con columnas. "
                  "Estos tramos no lo tienen.",
                  "Un tramo así no entra en la suma de muros que cuentan. Esta revisión no demuestra cómo se transferirán sus cargas.",
                  "Posibles cambios, por evaluar: alinear el muro con uno de carga del 1.er piso que tenga columnas, o tratarlo como "
                  "divisorio y consultarlo con un ingeniero."),
    "reduccion": ("Muros del 2.º piso que se reducen más de la mitad",
                  "El chequeo compara la longitud del muro del 2.º piso con la del muro confinado que tiene debajo. El reglamento no "
                  "admite que se reduzca más de la mitad.",
                  "Sirve para comprobar la continuidad de los muros entre pisos. Es una comparación de longitudes." + NO_CALCULA,
                  "Posible cambio, por evaluar: alargar el muro del 2.º piso sobre el del 1.º."),
}
GENERICO = ("{criterio}", "El motor de revisión encontró un incumplimiento en este punto.", "",
            "Corrija ese dato en el plano o consúltelo con un ingeniero.")
ESTADOS_PE = {"cumple_requisito": "Pasa este mínimo", "no_concluyente": "No se pudo demostrar", "dato_faltante": "Falta información",
              "no_evaluado": "No evaluado: faltan datos o lo hace un ingeniero", "no_cumple_requisito": "Hallazgos",
              "condicionado": "Condicionado: solo vale si se confirma una condición (ver el motivo)",
              "no_evaluable": "No evaluable: falta un dato o una aprobación"}
ORDEN = ["bloquea", "hallazgo", "no_cumple_requisito", "deriva", "no_evaluable", "falta_dato", "dato_faltante", "sin_liberar", "no_concluyente",
         "condicionado", "no_evaluado", "cumple_parcial", "ingeniero", "especificado", "cumple", "cumple_requisito", "declarado", "no_aplica"]
ELEMENTOS = [("cimentacion", "Cimentación"), ("muros", "Muros"), ("columnas", "Columnas"), ("vigas", "Vigas de amarre"),
             ("losa", "Losa o entrepiso"), ("cubierta", "Cubierta"), ("general", "Alcance, ubicación y vecinos")]
SEMAFORO = {"rojo": "Con hallazgos", "ambar": "Falta información o lo debe ver un ingeniero",
            "gris": "Sin hallazgos en lo revisado; hay partes que no se comprueban aquí", "verde": "Sin hallazgos en lo revisado"}
PE_ELEMENTO = {"pe_separacion_columnas_201b": "columnas", "e060_espesor_minimo": "losa", "e060_ld, e060_ldg, e060_traslape": "vigas"}
# Catálogo exhaustivo: un estado que no esté aquí detiene el generador (nunca hereda un color favorable).
ROJO = {"hallazgo", "bloquea", "no_cumple_requisito"}
AMBAR = {"deriva", "falta_dato", "sin_liberar", "dato_faltante", "no_concluyente", "no_evaluado", "condicionado", "no_evaluable"}
GRIS = {"cumple_parcial", "ingeniero", "especificado", "declarado"}
VERDE = {"cumple", "cumple_requisito", "no_aplica"}
GLOBAL_SEMAFORO = {"con_hallazgos": "rojo", "fuera_de_alcance": "rojo", "verificacion_incompleta": "ambar", "requiere_ingeniero": "ambar",
                   "no_concluyente": "ambar", "no_evaluable": "ambar", "sin_hallazgos_en_lo_automatico": "gris",
                   "sin_hallazgos_en_lo_revisado": "gris"}
CMP = {"resuelto": "Resuelto: el motor lo evaluó y pasa", "persiste": "Sigue igual", "empeora": "Empeora", "nuevo": "Nuevo con la alternativa",
       "ya_no_evaluable": "Ya no se puede evaluar"}


def elemento_co(r):
    if r["tema"].startswith(("Suelo", "Sobrecimiento")):
        return "cimentacion"
    if r["tema"].startswith("Confinamiento"):
        return "columnas" if int(r["id"][1:]) <= 8 else "vigas"
    return {"Muros": "muros", "Entrepiso": "losa", "Cubierta": "cubierta"}.get(r["tema"], "general")


def semaforo(estados):
    e = set(estados)
    raros = e - ROJO - AMBAR - GRIS - VERDE
    if raros:
        raise ValueError(f"estado desconocido {sorted(raros)}: añádalo al catálogo antes de mostrarlo")
    return "rojo" if e & ROJO else "ambar" if e & AMBAR else "gris" if e & GRIS or not e else "verde"


def proponer(p):
    """Columnas propuestas por el script real (posición y sección de chequeos_co.seccion_propuesta), en rondas hasta
    que no proponga más."""
    cols, rondas = [], 0
    for _ in range(6):
        q = P.confirmar(dict(p, columnas=p["columnas"] + [{k: c[k] for k in ("piso", "x", "y", "bx", "by")} | {"origen": "usuario"} for c in cols]), POR, FECHA)
        nuevas = []
        for c in plano.propuestas_de(q):
            x, y = round(float(c["x"]), 3), round(float(c["y"]), 3)
            if any(k["piso"] == c["piso"] and abs(k["x"] - x) < 0.011 and abs(k["y"] - y) < 0.011 for k in cols + nuevas + p["columnas"]):
                continue
            bx, by = round(float(c["bx"]), 3), round(float(c["by"]), 3)       # sección del motor (E.4.3.2)
            nuevas.append({"piso": c["piso"], "x": x, "y": y, "bx": bx, "by": by, "motivo": c["motivo"]})
        if not nuevas:
            break
        cols += nuevas
        rondas += 1
    return cols, rondas


num = lambda v: float(Fraction(str(v)))
f2 = lambda v: f"{v:.2f}".replace(".", ",")


def caso(ex, base=None):
    p, mapa = ex["proyecto"], ex["mapa"]
    errores, _ = P.validar(p)
    assert not errores, errores
    c = P.confirmar(p, POR, FECHA)
    crudo = P.evaluar(c)
    res = flujo.a_json(crudo)
    md = informe.generar(c, crudo)
    pais, glob = res["pais"], res["estado_global"]
    MR = [{**m, **{k: num(m[k]) for k in ("L", "x0", "y0", "x1", "y1")}} for m in res["muros_regla"]]      # lo que entró en la regla
    mr = {m["id"]: m for m in MR}
    seg = lambda i: [mr[i]["x0"], mr[i]["y0"], mr[i]["x1"], mr[i]["y1"], mr[i]["piso"]] if i in mr else None
    segs = lambda ids: [s for s in map(seg, ids) if s]
    pared = lambda i: mapa.get(i.split("~")[0], i)                       # id estable del editor para un tramo del motor
    tramo = lambda d, eje, a, b, piso: [a, eje, b, eje, piso] if d == "X" else [eje, a, eje, b, piso]
    H, ocs = [], {}

    def oc(clave, titulo, estado, texto, metodo, peor=None):
        """Ocurrencia comparable: estado hallazgo | pasa | sin_dato. Si una clave se repite, queda la peor."""
        rango = {"hallazgo": 0, "sin_dato": 1, "pasa": 2}
        v = ocs.get(clave)
        if v is None or rango[estado] < rango[v["estado"]] or (estado == v["estado"] and (peor or 0) > (v["peor"] or 0)):
            ocs[clave] = {"titulo": titulo, "estado": estado, "texto": texto, "metodo": metodo, "peor": peor}

    def hallazgo(tipo, rid, elem, detalle, fuentes, ubic=None, pq=None, criterio="", **fmt):
        tit, exp, _, hacer = TEXTOS.get(tipo, GENERICO)
        H.append({"id": rid, "elemento": elem, "titulo": tit.format(criterio=criterio, **fmt), "explicacion": exp, "detalle": detalle,
                  "que_hacer": hacer, "fuentes": sorted(fuentes), "ubic": ubic or None, "pq": {"tipo": tipo, **pq} if pq else None})

    simple = lambda e: {"hallazgo": "hallazgo", "cumple_requisito": "pasa"}.get(e, "sin_dato")
    r = res["regla"]
    corrio = r["estado"] in ("cumple_requisito", "condicionado", "no_cumple_requisito")
    for k, v in (r.get("detalle") or {}).items():
        piso, d = int(re.search(r"\d", k).group()), k[-1]
        f = next((x for x in r.get("falla") or [] if x.replace(" ", "") == k), None)
        tiene, nec, unidad = (v[0], v[1], "m") if pais == "CO" else (v[0], r.get("requerido"), "")
        mios = [m for m in MR if m["piso"] == piso and m["direccion"] == d]
        texto = (f"tiene {f2(tiene)} m de muros que cuentan; necesita {f2(nec)} m" if unidad else f"densidad {tiene:.4f}; mínimo {nec:.4f}") if nec is not None else "sin dato"
        oc(f"regla|{piso}|{d}", f"{'Longitud' if unidad else 'Densidad'} de muros, piso {piso}, dirección {d}",
           "hallazgo" if f else "pasa" if corrio else "sin_dato", texto, "regla", peor=None if nec is None else nec - tiene)
        if not f:
            continue
        cuentan = [m for m in mios if m["cuenta"]]
        if unidad:
            assert abs(sum(m["L"] for m in cuentan) - tiene) < 1e-6, (k, tiene)          # lo que se pinta es lo que sumó el motor
        hallazgo("longitud", "M7" if pais == "CO" else "E.070 19.2b", "muros", texto + f" ({f})",
                 ["NSR10-TituloE#E.3.6.4"] if pais == "CO" else ["E070-2006#19.2b"], ubic={"piso": piso, "segs": segs(m["id"] for m in mios)},
                 pq={"piso": piso, "dir": d, "tiene": tiene, "necesita": nec, "unidad": unidad, "cuentan": segs(m["id"] for m in cuentan),
                     "excluidos": [{"seg": seg(m["id"]), "motivo": m["motivo"]} for m in mios if not m["cuenta"]]}, piso=piso, dir=d)
    cont, seps, faltan, sin_apoyo, pas_col = {}, [], [], [], set()
    for k in res["chequeos"]:
        m, amb, pas, D, est = k["metodo"], k["ambito"], list(k.get("pasajes") or []), k.get("datos"), simple(k["estado"])
        nivel = re.fullmatch(r"nivel (\d) ([XY])", amb)
        if m == "co_simetria_E362":
            oc(f"{m}|{amb}", f"Simetría de muros, {amb}", est, f"desvío {f2(k['valor'])} del ancho (máximo {f2(k['limite'])})" if D and k.get("limite") else k.get("detalle", ""), m, k.get("valor"))
            if est == "hallazgo":
                assert abs(abs(D["centro_longitudes"] - D["centro_rectangulo"]) / D["B"] - k["valor"]) < 1e-6      # misma referencia
                piso, d = int(nivel.group(1)), D["direccion"]
                hallazgo("simetria", "M10", "muros", f"desvío {f2(k['valor'])} del ancho; máximo {f2(k['limite'])} (centro de longitudes en "
                         f"{f2(D['centro_longitudes'])} m; centro del rectángulo en {f2(D['centro_rectangulo'])} m; ancho {f2(D['B'])} m)", pas,
                         ubic={"piso": piso, "segs": segs(D["muros"])}, pq={"piso": piso, "dir": d, "valor": k["valor"], "limite": k["limite"],
                         "rect": D["rect"], "centro_longitudes": D["centro_longitudes"], "centro_rectangulo": D["centro_rectangulo"], "B": D["B"],
                         "cuentan": segs(D["muros"])}, piso=piso, dir=d)
        elif m == "co_mismo_plano_E363":
            oc(f"{m}|{amb}", f"Muros en una sola línea, {amb}", est, f"{f2(D['suma_plano'])} m de {f2(D['total'])} m en la línea {f2(D['eje_plano'])}" if D and "total" in D else k.get("detalle", ""), m, k.get("valor"))
            if est == "hallazgo":
                piso, d = int(nivel.group(1)), D["direccion"]
                hallazgo("mismo_plano", "M9", "muros", f"la línea en {f2(D['eje_plano'])} m suma {f2(D['suma_plano'])} m de {f2(D['total'])} m", pas,
                         ubic={"piso": piso, "segs": segs(D["muros_plano"])}, pq={"piso": piso, "dir": d, "eje": D["eje_plano"], "suma": D["suma_plano"],
                         "total": D["total"], "cuentan": segs(D["muros"]), "plano": segs(D["muros_plano"])}, piso=piso, dir=d)
        elif m in ("co_continuidad_E13411", "pe_continuidad_17b"):
            causa = (D or {}).get("causa") or ("sin_muro_confinado_debajo" if est == "hallazgo" else "continuo")     # PE no trae `datos`
            oc(f"{m}|{pared(amb)}", f"Continuidad del muro {pared(amb)} (2.º piso)", est, {"sin_muro_confinado_debajo": "sin muro confinado debajo",
               "reduccion_mayor_a_la_mitad": "se reduce más de la mitad", "continuo": "continuo"}.get(causa, causa), m)
            if est == "hallazgo":
                g = cont.setdefault(causa, {"segs": [], "pas": set()})
                g["segs"] += segs([amb]); g["pas"] |= set(pas)
        elif m in ("co_separacion_columnas_E433", "pe_separacion_columnas_201b"):
            oc(f"sep|{pared(amb)}", f"Separación de columnas en el muro {pared(amb)}", est, f"{f2(k['valor'])} m (máximo {f2(k['limite'])})", m, k.get("valor"))
            if est == "hallazgo" and D:
                seps.append({"piso": D["piso"], "seg": tramo(D["direccion"], D["eje"], D["desde"], D["hasta"], D["piso"]), "valor": k["valor"], "limite": k["limite"]})
                pas_col |= set(pas)
        elif m == "co_columnas":
            pas_col |= set(pas)
            for q in (D or {}).get("faltan", []):
                existe = any(x["piso"] == q["piso"] and abs(float(x["x"]) - q["x"]) < 0.011 and abs(float(x["y"]) - q["y"]) < 0.011 for x in p["columnas"])
                (sin_apoyo if existe else faltan).append([q["x"], q["y"], q["piso"]])
                oc(f"co_columnas|{'sinapoyo' if existe else 'col'}|{q['piso']}|{q['x']}|{q['y']}", f"Columna en ({f2(q['x'])}; {f2(q['y'])}), piso {q['piso']}", "hallazgo",
                   "hay columna, pero sin columna alineada debajo" if existe else f"falta columna ({q['motivo']})", m)
            for q in (D or {}).get("separaciones", []):
                s = tramo(q["direccion"], q["eje"], q["desde"], q["hasta"], q["piso"])
                if not any(x["seg"] == s for x in seps):
                    seps.append({"piso": q["piso"], "seg": s, "valor": q["valor"], "limite": q["limite"]})
                oc(f"co_columnas|sep|{q['piso']}|{q['direccion']}|{q['eje']}", f"Separación de columnas, piso {q['piso']}, eje {q['direccion']} en {f2(q['eje'])} m", "hallazgo",
                   f"{f2(q['valor'])} m (máximo {f2(q['limite'])})", m, q["valor"])
        else:
            oc(f"{m}|{amb}", f"{k.get('criterio', m)} ({amb})", est, k.get("detalle") or "", m)
            if est == "hallazgo":           # sin datos estructurados: se conserva el hallazgo, sin ubicación ni animación
                elem = {"co_cimentacion_malla": "cimentacion", "co_cimentacion_medidas": "cimentacion", "co_juntas_cimentacion": "cimentacion",
                        "co_losa_aligerada": "losa", "co_anillos_amarre": "vigas", "co_seccion_columnas": "columnas"}.get(m, PE_ELEMENTO.get(m, "muros"))
                det = k.get("detalle") or (f"valor {k['valor']:.3f}; límite {k['limite']:.3f}" if isinstance(k.get("limite"), float) else "")
                hallazgo("", m, elem, f"{amb}: {det}", pas, criterio=k.get("criterio", m))
    idc = "M12" if pais == "CO" else "E.070 17 b)"
    for causa in cont:
        tipo = {"sin_muro_confinado_debajo": "sin_apoyo", "reduccion_mayor_a_la_mitad": "reduccion"}[causa]        # una causa nueva detiene el generador
        g = cont[causa]
        hallazgo(tipo, idc, "muros", f"{len(g['segs'])} tramo(s) de muro del 2.º piso", g["pas"], ubic=g["segs"] and {"piso": 2, "segs": g["segs"]},
                 pq=g["segs"] and {"piso": 2, "segs": g["segs"]})
    for pts, tipo in ((faltan, "columna_faltante"), (sin_apoyo, "columna_sin_apoyo")):
        if pts:
            piso = Counter(q[2] for q in pts).most_common(1)[0][0]
            hallazgo(tipo, "K5", "columnas", f"{len(pts)} punto(s)", pas_col, ubic={"piso": piso, "pts": pts}, pq={"piso": piso, "pts": pts})
    if seps:
        seps.sort(key=lambda x: x["limite"] - x["valor"])                # primero el tramo que más se pasa; cada tramo con SU valor y SU piso
        hallazgo("separacion", "K6" if pais == "CO" else "E.070 20.1 b)", "columnas",
                 "; ".join(f"piso {x['piso']}: {f2(x['valor'])} m (máximo {f2(x['limite'])})" for x in seps), pas_col,
                 ubic={"piso": seps[0]["piso"], "segs": [x["seg"] for x in seps]}, pq={"piso": seps[0]["piso"], "tramos": seps})
    cat = {x["id"]: x for x in requisitos_co.catalogo()}
    limpio = lambda s: re.sub(r"[*`]", "", s or "").strip(" —")
    if pais == "CO":
        vistos = {h["id"] for h in H}
        for x in res["requisitos"]:
            if x["estado"] == "hallazgo" and x["id"] not in vistos and cat[x["id"]]["categoria"] == "dato":
                oc(f"req|{x['id']}", f"{x['id']} · {x['numeral']}", "hallazgo", x["motivo"], "declaracion")
                hallazgo("", x["id"], elemento_co(cat[x["id"]]), x["motivo"], [], criterio=f"Por su respuesta: {limpio(cat[x['id']]['pregunta'])}")
        items = [{"id": x["id"], "numeral": x["numeral"], "estado": x["estado"], "motivo": x["motivo"], "texto": limpio(cat[x["id"]]["texto"]),
                  "elemento": elemento_co(cat[x["id"]])} for x in res["requisitos"]]
    else:
        items = [{"id": "E.070 19.2b", "numeral": "densidad mínima de muros", "estado": r["estado"], "motivo": r.get("motivo", ""), "texto": "", "elemento": "muros"}]
        peor = {}
        for k in res["chequeos"]:
            if ORDEN.index(k["estado"]) < ORDEN.index(peor.get(k["metodo"], (0, "no_aplica"))[1]):
                peor[k["metodo"]] = (k.get("criterio", k["metodo"]), k["estado"])
        items += [{"id": m, "numeral": cr, "estado": e, "motivo": "", "texto": "", "elemento": PE_ELEMENTO.get(m, "muros")} for m, (cr, e) in peor.items()]
        items += [{"id": x["metodo"], "numeral": "", "estado": "no_evaluado", "motivo": x["motivo"], "texto": "",
                   "elemento": PE_ELEMENTO.get(x["metodo"], "muros")} for x in res["no_evaluados"] if x["metodo"] not in peor]
    for n, h in enumerate(H, 1):
        h["n"] = n
    tablero = []
    for e, titulo in ELEMENTOS:
        mios = [i for i in items if i["elemento"] == e]
        cta = Counter(i["estado"] for i in mios)
        s = semaforo(cta)
        notas = []
        if e == "losa":
            notas.append("Viguetas: pendiente del backend. El motor no propone viguetas; solo comprueba medidas ya dadas de una losa aligerada.")
        if pais == "PE" and e == "columnas":
            notas.append("La ubicación de columnas en Perú no se revisa todavía: su regla (E.070 art. 20.1) está en borrador.")
        if e == "cimentacion":
            notas += [x for x in p.get("supuestos") or [] if x.startswith("Cimentación")]
        if not mios:
            notas.append("El pre-chequeo de este país todavía no revisa este elemento.")
        nh = sum(v for k, v in cta.items() if k in ROJO)
        nc = sum(v for k, v in cta.items() if k in GRIS | {"no_evaluado"})
        nf = sum(v for k, v in cta.items() if k in AMBAR - {"no_evaluado"})
        resumen = " · ".join(t for t in (f"{nh} con hallazgo" if nh else "", f"{nf} sin datos o por consultar" if nf else "",
                                         f"{nc} no se comprueban aquí" if nc else "") if t) or ("sin requisitos revisados" if not mios else "revisado")
        tablero.append({"elemento": e, "titulo": titulo, "semaforo": s, "etiqueta": SEMAFORO[s] if mios else "No se revisa aquí", "resumen": resumen,
                        "items": mios, "notas": notas})
    conteo = next((l.strip("*").replace("**", "") for l in md.splitlines() if l.startswith("**De ")), None)
    if pais == "PE":
        conteo = f"Es un pre-chequeo: {len(res['no_evaluados'])} chequeos no corrieron (faltan datos o los hace un ingeniero)."
    out = {"pais": pais, "huella": P.huella(c)[:12], "version_motor": informe.version_motor()[:12], "estado_global": glob,
           "texto_global": informe.GLOBAL[glob], "semaforo": GLOBAL_SEMAFORO[glob],
           "nota": res["nota"], "conteo_texto": conteo, "piezas_sin_liberar": res.get("piezas_sin_liberar", []),
           "tablero": tablero, "hallazgos": H, "no_evaluados": res["no_evaluados"], "informe_md": md,
           "avisos": sorted({a for k in res["chequeos"] for a in k.get("avisos", [])} | set(res.get("avisos_conversion", [])) | set(r.get("advertencias", []))),
           "ocurrencias": ocs, "corridos": sorted({k["metodo"] for k in res["chequeos"]} | ({"regla"} if corrio else set())), "comparacion": None}
    s = asistente.Sesion(pais, c)
    s.evaluar_vivienda()
    out["chat_casa"] = {"motor": "\n".join(s.motor), "texto": asistente.ABSTENCION}
    if pais == "PE":
        out["propuesta"] = {"disponible": False, "motivo": "Propuesta de columnas no disponible para Perú: la regla de ubicación de columnas "
                                                           "(E.070 art. 20.1) está en borrador. Puede añadir columnas a mano con «+ Columna»."}
    else:
        cols, rondas = proponer(p)
        out["propuesta"] = {"disponible": bool(cols), "motivo": "El script ya no propone más columnas. Lo que el chequeo todavía marca son columnas del "
                            "2.º piso sin columna alineada debajo: el script aún no propone la de abajo (pendiente del backend)."
                            if sin_apoyo else "El script no propone más columnas para este plano.",
                            "columnas": cols,
                            "nota": f"Posiciones calculadas por el script del motor (chequeos_co.proponer_columnas) en {rondas} ronda(s): extremos de "
                                    "muro, cruces, bordes de vanos y tramos demasiado largos. Es una propuesta, no un diseño: el acero lo define la "
                                    "especificación o un ingeniero.",
                            "texto_motor": f"Herramienta proponer (script, no IA): {len(cols)} columnas propuestas con posición y sección."}
    if base:
        out["comparacion"] = comparar(base, out)
    return out


def comparar(base, cand):
    """Comparación por identificador estable (requisito + ámbito). «Resuelto» exige un resultado favorable explícito del motor."""
    a, b, filas = base["ocurrencias"], cand["ocurrencias"], []
    for k in dict.fromkeys([*a, *b]):
        x, y = a.get(k), b.get(k)
        antes = x["estado"] if x else None
        if y is None:                                                   # ya no aparece
            if antes != "hallazgo":
                continue
            # un punto o un eje de co_columnas solo se lista cuando falla: si el chequeo corrió y ya no lo lista, pasó
            cmp_ = "resuelto" if x["metodo"] == "co_columnas" and "co_columnas" in cand["corridos"] else "ya_no_evaluable"
            texto = "el chequeo de columnas corrió y ya no marca este punto" if cmp_ == "resuelto" else "el motor ya no lo evalúa con este plano"
        elif y["estado"] == "hallazgo":
            if antes == "hallazgo":
                cmp_ = "empeora" if x["peor"] is not None and y["peor"] is not None and y["peor"] > x["peor"] + 1e-9 else "persiste"
            else:
                cmp_ = "nuevo"
            texto = y["texto"]
        elif antes == "hallazgo":
            cmp_, texto = ("resuelto", y["texto"]) if y["estado"] == "pasa" else ("ya_no_evaluable", "ahora falta información para evaluarlo")
        else:
            continue
        filas.append({"clave": k, "titulo": (y or x)["titulo"], "cmp": cmp_,
                      "antes": {None: "no se evaluaba", "sin_dato": "no se podía evaluar: faltaban datos", "pasa": "pasaba"}.get(antes) or x["texto"],
                      "despues": texto})
    return {"base": base["clave"], "filas": filas, "etiquetas": CMP,
            "tablero": [{"titulo": t0["titulo"], "antes": {k: t0[k] for k in ("semaforo", "etiqueta")},
                         "despues": {k: t1[k] for k in ("semaforo", "etiqueta")}} for t0, t1 in zip(base["tablero"], cand["tablero"])]}


ETQ = {**dict(informe.SECCIONES), **ESTADOS_PE}
assert set(ETQ) <= ROJO | AMBAR | GRIS | VERDE and set(ORDEN) == set(ETQ), set(ORDEN) ^ set(ETQ)


def muestras_chat():
    """Respuestas de muestra pasadas por el verificador REAL (el «modelo» es una función fija)."""
    out = {"CO": [], "PE": []}
    cid = "NSR10-TituloE#E.4.3.2-E.4.3.4"
    intentos = [("CO", "¿Cada cuánto van las columnas?", "Según E.4.3.3, van columnas de amarre en lugares intermedios a distancias no mayores de 35 veces el espesor efectivo del muro, 1.5 veces la distancia vertical entre elementos horizontales de confinamiento ó 4 m.", cid)]
    pe = next((i for i, f in asistente.pasajes().items() if f["pais"] == "PE" and i.startswith("E070") and "19.1" in i and f["publicable"]), None)
    if pe:
        intentos.append(("PE", "¿Qué espesor debe tener un muro?", "El espesor efectivo mínimo de los muros lo fija el artículo 19.1 de la norma.", pe))
    for pais, q, texto, fid in intentos:
        s = asistente.Sesion(pais)
        s.fuentes[fid] = asistente.pasajes()[fid]
        r = asistente.responder(q, s, lambda ctx: {"abstiene": False, "afirmaciones": [{"texto": texto, "citas": [fid]}]})
        if not r["ok"]:
            print(f"   muestra de chat {pais} rechazada por el verificador: {r['problemas']}")
            continue
        f = s.fuentes[fid]
        out[pais].append({"pregunta": q, "texto": r["texto"], "fuentes": [{"id": fid, "nivel_texto": "pasaje aprobado", "titulo": f["titulo"],
                                                                         "extracto": f["texto"][:420] + ("…" if len(f["texto"]) > 420 else "")}]})
    return out


def main():
    casos, resumen = {}, []
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pg = nav.new_page(viewport={"width": 1300, "height": 900})
        pg.goto(HTML.as_uri())
        exporta = lambda js="E": pg.evaluate(f"(() => {{ const x = exportar({js}); return {{...x, clave: clave(x.proyecto)}}; }})()")
        escenarios = [("CO ejemplo", "CO", "false", ""), ("CO ejemplo, obra nueva = sí", "CO", "false", "E.decl.A8 = 'si';"),
                      ("PE ejemplo (suelo: no sé)", "PE", "false", ""),
                      ("PE ejemplo, perfil S1", "PE", "false", "E.datos.suelo = 'S1';")]
        for nombre, pais, diag, extra in escenarios:
            pg.evaluate(f"carga(ejemplo('{pais}', {diag})); {extra} E.vanosRev = true; pinta()")
            ex = exporta()
            k = caso(ex)
            k["clave"] = ex["clave"]
            casos[ex["clave"]] = k
            resumen.append((nombre, ex["clave"], k["estado_global"], len(k["hallazgos"])))
            if k["propuesta"]["disponible"]:
                pg.evaluate("cols => { UI.alt = nuevaAlt(cols); }", k["propuesta"]["columnas"])
                ex2 = exporta("modeloAlt()")
                k2 = caso(ex2, base=k)
                k2["clave"] = ex2["clave"]
                casos[ex2["clave"]] = k2
                resumen.append((nombre + " + columnas propuestas", ex2["clave"], k2["estado_global"], len(k2["hallazgos"])))
                if nombre == "CO ejemplo":                   # variante: el usuario quita la primera columna propuesta
                    pg.evaluate("UI.alt.cols[0].usar = false")
                    ex3 = exporta("modeloAlt()")
                    k3 = caso(ex3, base=k)
                    k3["clave"] = ex3["clave"]
                    casos[ex3["clave"]] = k3
                    resumen.append((nombre + " + columnas propuestas menos la primera", ex3["clave"], k3["estado_global"], len(k3["hallazgos"])))
        nav.close()
    A = asistente
    muestra = {"generado": f"{FECHA}, motor {informe.version_motor()[:12]}", "casos": casos,
               "nota_textos": "Títulos, explicaciones y «qué hacer»: borrador en lenguaje sencillo, sin aprobar por el ingeniero. Las cifras son del motor.",
               "etiquetas": {"estados": ETQ, "orden": ORDEN, "semaforo": SEMAFORO},
               "porque": {k: {"para_que": v[2]} for k, v in TEXTOS.items()},
               "catalogo": {"preguntas": [{"id": r["id"], "pregunta": r["pregunta"], "numeral": re.sub(r"[*`]", "", r["numeral"])}
                                          for r in requisitos_co.catalogo() if r["categoria"] == "dato"]},
               "asistente": {"FALLBACK": A.FALLBACK, "ABSTENCION": A.ABSTENCION, "PIE": A.PIE, "muestras": muestras_chat()}}
    txt = json.dumps(muestra, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML.read_text(encoding="utf-8")
    nuevo, n = re.subn(r"/\*MUESTRA\*/.*?/\*FIN\*/", lambda _: "/*MUESTRA*/" + txt + "/*FIN*/", html, count=1, flags=re.S)
    assert n == 1
    HTML.write_text(nuevo, encoding="utf-8", newline="\n")
    (AQUI / "evidencia").mkdir(exist_ok=True)
    (AQUI / "evidencia" / "muestra_resumen.txt").write_text("\n".join(f"{c}  {e:32} {h:2} hallazgos  {n}" for n, c, e, h in resumen) + "\n", encoding="utf-8")
    for n, c, e, h in resumen:
        print(f"   {c:12} {e:32} {h:2} hallazgos  {n}")
    print(f"muestra escrita en {HTML.name}: {len(casos)} casos, {len(txt) // 1024} KB")


if __name__ == "__main__":
    main()
