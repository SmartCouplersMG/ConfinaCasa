"""Compara las piezas que preparan y resumen datos (conversión, geometría, estados de requisitos y propuesta de
columnas) con los casos de TC-TUBERIA. La puerta usa `compara` para liberarlas.
Uso: python -I -X utf8 motor/casos_tuberia.py"""
import sys
from fractions import Fraction as F
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chequeos_co as CH
import geometria
import proyecto
import requisitos_co

RAIZ = Path(__file__).resolve().parent.parent
TOL = 0.011

# pieza -> pasajes que respaldan lo que decide (la puerta exige que estén aprobados)
PIEZAS = {
    "conversion": ["NSR10-TituloE#E.3.1.1-E.3.1.2", "NSR10-TituloE#E.1.3.4.1.1", "NSR10-TituloE#E.4.3.2-E.4.3.4", "E070-2006#17"],
    "geometria": ["NSR10-TituloE#E.3.6.4", "NSR10-TituloE#E.3.6.6", "E070-2006#19.2b"],
    "estados": ["Decreto-945-2017#A.1.3.11"],
    "propuesta": ["NSR10-TituloE#E.4.3.2-E.4.3.4", "NSR10-TituloE#E.3.4.2-E.3.4.3"],
    "vanos_pisos": ["NSR10-TituloE#E.1.3.4.1.1", "E070-2006#17"],
    "inclinados": ["NSR10-TituloE#E.4.3.2-E.4.3.4", "E070-2006#20.1", "NSR10-TituloE#E.1.3.4.1.1", "E070-2006#17"],
    # aporte L·cos²θ de los inclinados a 19.2b, E.3.6.4 y 26.4, tolerancia de 5° y sistemas no paralelos (4-dic-2026)
    "inclinados_suma": ["E070-2006#19.2b", "NSR10-TituloE#E.3.6.4", "E070-2006#26.4", "E070-2006#17", "E030-2026#Tabla12",
                        "NSR10-TituloE#E.1.3.2"],
    # anillos de cimentación y paños de losa con muros inclinados: rectángulo envolvente mínimo (4-dic-2026)
    "anillos_poligonales": ["NSR10-TituloE#E.2.1.4", "NSR10-TituloE#E.2.1.5", "NSR10-TituloE#E.4.4"],
}


def casos():
    return yaml.safe_load(open(RAIZ / "04_reglas" / "pruebas" / "TC-TUBERIA-plantilla.yaml", encoding="utf-8"))["pruebas"]


def _muro(m):
    return {"id": m[0], "piso": m[1], "x0": m[2], "y0": m[3], "x1": m[4], "y1": m[5], "estructural": m[6], "origen": "cota"}


def _columna(c):
    return {"piso": c[0], "x": c[1], "y": c[2], "bx": c[3] if len(c) > 3 else 0.15, "by": c[4] if len(c) > 4 else 0.15,
            "origen": "cota"}


def correr(c):
    """Salida de la pieza con la misma forma que `esperado`."""
    e, pieza = c["entradas"], c["pieza"]
    if pieza == "conversion":
        N = e["pisos"]
        p = {"version": 1, "pais": e["pais"], "ubicacion": {}, "pisos": N, "uso": "vivienda", "tipologia": "mamposteria_confinada",
             "niveles": {str(n): {"altura_libre": 2.4, "t": 0.12} for n in range(1, N + 1)},
             "muros": [_muro(m) for m in e["muros"]], "vanos": [], "vanos_revisados": True,
             "columnas": [_columna(k) for k in e["columnas"]]}
        cim = "continuo_a_cimentacion" if e["pais"] == "PE" else "continuo_desde_cimentacion"
        # la regla de Perú no usa continuidad hasta la cubierta: se mide con la misma entrada en CO
        arriba = {m["id"]: m["continuo_hasta_cubierta"] for m in proyecto.a_entrada(dict(p, pais="CO"))["muros"]}
        out = {}
        for m in proyecto.a_entrada(p)["muros"]:
            x = m["direccion"] == "X"
            out.setdefault(m["id"].split("~")[0], []).append(
                [float(F(m["x0" if x else "y0"])), float(F(m["x1" if x else "y1"])), m["confinado"], m[cim], arriba[m["id"]]])
        return {"muros": {k: sorted(v) for k, v in out.items()}}
    if pieza == "vanos_pisos":
        # lo del 2.º piso que cae sobre una abertura del 1.º: tramos de muro (con el vano de abajo) y columnas sobre el dintel
        p = {"version": 1, "pais": e["pais"], "ubicacion": {}, "pisos": 2, "uso": "vivienda", "tipologia": "mamposteria_confinada",
             "niveles": {str(n): {"altura_libre": 2.4, "t": 0.12} for n in (1, 2)},
             "muros": [_muro(m) for m in e["muros"]], "vanos_revisados": True,
             "vanos": [{"id": v[0], "piso": v[1], "x0": v[2], "y0": v[3], "x1": v[4], "y1": v[5], "tipo": v[6] if len(v) > 6 else "ventana",
                        "alto": 1.2, "origen": "cota"} for v in e["vanos"]],
             "columnas": [_columna(k) for k in e["columnas"]]}
        x = proyecto.a_entrada(p)
        tramos = {}
        for m in x["muros"]:
            if m.get("sobre_vano"):
                d = m["direccion"] == "X"
                tramos.setdefault(m["id"].split("~")[0], []).append(
                    [float(F(m["x0" if d else "y0"])), float(F(m["x1" if d else "y1"])), m["sobre_vano"]])
        return {"tramos": {k: sorted(v) for k, v in tramos.items()},
                "columnas": sorted([float(F(k["x"])), float(F(k["y"])), k["vano"]] for k in x.get("columnas_sobre_hueco", []))}
    if pieza == "inclinados_suma" and "regla" in e:
        # suma de aportes dados al resultado de una regla dado: {"pais", "Ap_p", "regla", "aportes"}
        import flujo
        r = flujo._suma_regla(e["regla"], {"pais": e["pais"], "Ap_p": e.get("Ap_p", {})},
                              [dict(a, cuenta=a.get("cuenta", True)) for a in e["aportes"]])
        return {"estado": r["estado"], "falla": r["falla"], "valores": {k: v[0] for k, v in r["detalle"].items()}}
    if pieza in ("inclinados", "inclinados_suma"):
        # muros inclinados [id, piso, x0, y0, x1, y1, estructural]: revisión de columnas y apoyo, o su aporte (suma)
        p = {"version": 1, "pais": e["pais"], "ubicacion": {}, "pisos": e["pisos"], "uso": "vivienda",
             "tipologia": "mamposteria_confinada", "vanos": [], "vanos_revisados": True,
             "niveles": {str(n): {"altura_libre": e.get("altura_libre", 2.4), "t": e.get("t", 0.12)} for n in range(1, e["pisos"] + 1)},
             "muros": [_muro(m) for m in e["muros"]], "muros_inclinados": [_muro(m) for m in e["inclinados"]],
             "columnas": [_columna(k) for k in e["columnas"]]}
        errores, _ = proyecto.validar(p)
        if any(not x.startswith("ubicacion") for x in errores):      # el caso no trae ubicación
            return {"error": True}
        import flujo                                   # aquí: flujo importa la puerta, que importa este módulo
        if pieza == "inclinados_suma":
            ap = flujo._aportes(proyecto.a_entrada(p))
            return {"aportes": {a["id"]: [a["Lx"], a["Ly"], a["cuenta"]] for a in ap},
                    "no_paralelos": flujo._no_paralelos(ap) if e["pais"] == "PE" else []}
        chequeos, _ = flujo._inclinados(proyecto.a_entrada(p), lib=("co_separacion_columnas_E433", "pe_separacion_columnas_201b",
                                                                  "co_continuidad_E13411"))
        return {"chequeos": sorted([c["ambito"], c["criterio"], c["estado"]] for c in chequeos)}
    if pieza == "anillos_poligonales":
        # muros y vigas [x0, y0, x1, y1] (+ estructural / b); cimentación: anillos con su envolvente; losa: bordes libres
        import anillos_pol
        mur = [{"id": f"M{i}", "piso": 1, "x0": m[0], "y0": m[1], "x1": m[2], "y1": m[3], "estructural": m[4]} for i, m in enumerate(e["muros"], 1)]
        inc = [{"id": f"I{i}", "piso": 1, "x0": m[0], "y0": m[1], "x1": m[2], "y1": m[3], "estructural": m[4]} for i, m in enumerate(e["inclinados"], 1)]
        if "panos" in e:
            vig = [{"x0": v[0], "y0": v[1], "x1": v[2], "y1": v[3]} for v in e.get("vigas", [])]
            pz = anillos_pol.panos_partidos(e["panos"], mur, inc, vig)
            return {"panos": sorted([round(q["largo"], 2), round(q["ancho"], 2), len(q["libres"]) > 0] for q in pz)}
        vig = [{"x0": v[0], "y0": v[1], "x1": v[2], "y1": v[3], "b": v[4]} for v in e["vigas"]]
        r = anillos_pol.co_cimentacion_malla_pol(mur, inc, vig)
        an, _ = anillos_pol.anillos(vig + anillos_pol.vigas_de_inclinados(inc, 1, min(v["b"] for v in vig)))
        return {"anillos": sorted([round(a["largo"], 2), round(a["ancho"], 2), a["falla"]] for a in an),
                "sin_viga": sorted(f.split()[3] for f in r["faltas"] if "no tiene viga" in f)}
    if pieza == "geometria":
        try:
            nuevo, res = geometria.completar({"pais": e["pais"], "N": e["pisos"], "diafragmas": e["diafragmas"]})
        except ValueError:
            return {"error": True}
        claves = ("area_cubierta", "area_entrepiso") if e["pais"] == "CO" else ("Ap_p",)
        derivado = {k: ({n: float(v) for n, v in nuevo[k].items()} if k == "Ap_p" else float(nuevo[k])) for k in claves if k in nuevo}
        return {"areas": {n: [float(v["bruta"]), float(v["neta"])] for n, v in res["areas_m2"].items()},
                "rect": [float(v) for v in res["rect_m"]], "derivado": derivado}
    if pieza == "estados":
        cat = requisitos_co.catalogo()
        res = {r["chequeo"]: ("cumple", "", []) for r in cat if r["chequeo"]}
        res["co_columnas"] = ("cumple", "", [])
        for k, v in (e.get("resultados") or {}).items():
            if v[0] == "cumple" and isinstance(v[1], str):
                res[k] = (v[0], v[1])
            else:
                res[k] = (v[0], "", v[1])
        texto = lambda v: {True: "si", False: "no"}.get(v, v)     # YAML lee si/no sin comillas como texto
        dec = {i: ("si" if i in ("A4", "A8", "E1") else "no") for i in requisitos_co.EFECTOS if i not in e.get("sin_responder", [])}
        dec.update({k: texto(v) for k, v in (e.get("respuestas") or {}).items()})
        out = requisitos_co.evaluar(res, dec, e.get("pisos", 2), e.get("ciclopeo", "dado"))
        por_id = {r["id"]: r["estado"] for r in out}
        return {"estados": {i: por_id[i] for i in e["consultar"]}, "global": requisitos_co.global_de(out)}
    if pieza == "propuesta":
        muros = [dict(_muro(m), t=str(e["t"])) for m in e["muros"]]
        vanos = []
        for v in e["vanos"]:
            d, eje, a, b = CH._seg(dict(zip(("id", "piso", "x0", "y0", "x1", "y1"), v)))
            vanos.append({"id": v[0], "piso": v[1], "direccion": d, "eje": str(eje), "desde": str(a), "hasta": str(b)})
        h = {n: e["h"] for n in (1, 2)}
        nuevas = CH.proponer_columnas(muros, vanos, h, [_columna(k) for k in e["columnas"]])
        if c.get("con_seccion"):
            return {"columnas": [[k["piso"], float(k["x"]), float(k["y"]), float(k["bx"]), float(k["by"])] for k in nuevas]}
        return {"columnas": [[k["piso"], float(k["x"]), float(k["y"])] for k in nuevas]}
    raise KeyError(pieza)


def _difiere(esp, obt, ruta=""):
    """Lista de diferencias; números con tolerancia de 0,011."""
    if isinstance(esp, dict):
        if not isinstance(obt, dict) or {str(k) for k in esp} != {str(k) for k in obt}:
            return [f"{ruta}: claves esperado {sorted(map(str, esp))}, método {sorted(map(str, obt)) if isinstance(obt, dict) else obt}"]
        o = {str(k): v for k, v in obt.items()}
        return [x for k, v in esp.items() for x in _difiere(v, o[str(k)], f"{ruta}.{k}")]
    if isinstance(esp, list):
        if not isinstance(obt, list) or len(esp) != len(obt):
            return [f"{ruta}: esperado {esp}, método {obt}"]
        return [x for i, (a, b) in enumerate(zip(esp, obt)) for x in _difiere(a, b, f"{ruta}[{i}]")]
    if isinstance(esp, (int, float)) and not isinstance(esp, bool):
        return [] if isinstance(obt, (int, float)) and not isinstance(obt, bool) and abs(esp - obt) <= TOL \
            else [f"{ruta}: esperado {esp}, método {obt}"]
    return [] if esp == obt else [f"{ruta}: esperado {esp}, método {obt}"]


def compara(c):
    esp, obt = c["esperado"], correr(c)
    if c["pieza"] == "propuesta":                       # sin orden
        orden = lambda l: sorted(l, key=lambda k: (k[0], round(k[1], 2), round(k[2], 2)))
        esp, obt = {"columnas": orden(esp["columnas"])}, {"columnas": orden(obt["columnas"])}
    return [f"{c['id']} {x}" for x in _difiere(esp, obt)]


if __name__ == "__main__":
    todos = casos()
    fallas = []
    for c in todos:
        if not c.get("esperado"):
            fallas.append(f"{c['id']} sin esperado"); continue
        try:
            fallas += compara(c)
        except Exception as ex:
            fallas.append(f"{c['id']} error al correr: {type(ex).__name__}: {ex}")
    for f in fallas:
        print("   ✗", f)
    malos = {f.split()[0] for f in fallas}
    print(f"casos del cálculo ciego: {len(todos) - len(malos)}/{len(todos)} coinciden; "
          f"aprobados por Sergio: {sum(c.get('revision') == 'aprobada' for c in todos)}/{len(todos)}")
    sys.exit(1 if fallas else 0)
