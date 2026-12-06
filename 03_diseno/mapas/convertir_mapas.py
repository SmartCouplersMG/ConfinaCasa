"""Convierte los mapas descargados (03_diseno/mapas/fuente/) en los que usa la app (app/web/mapas/).

Origen y licencias en 03_diseno/mapas/README.md. El script no inventa límites: solo decodifica TopoJSON, redondea a
3 decimales (unos 100 m: basta para elegir con un clic) y pone a cada polígono el nombre que usa la tabla de la norma
(A-4 en Colombia por código DIVIPOLA, Anexo II en Perú por nombre sin tildes), para que el mapa y los desplegables
elijan la misma fila. Lo que no casa con la tabla se informa y no entra al mapa.

    python -I -X utf8 03_diseno/mapas/convertir_mapas.py
"""
import csv
import json
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FUENTE = RAIZ / "03_diseno" / "mapas" / "fuente"
SALIDA = RAIZ / "app" / "web" / "mapas"
TABLAS = RAIZ / "04_reglas" / "tablas"


def llave(s):
    s = unicodedata.normalize("NFD", str(s).upper().strip())
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def topo_a_geo(t):
    """TopoJSON (arcos cuantizados y en deltas) → lista de (propiedades, MultiPolygon como lista de polígonos)."""
    sx, sy = t["transform"]["scale"]; tx, ty = t["transform"]["translate"]
    arcos = []
    for a in t["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcos.append(pts)

    def anillo(ids):
        r = []
        for i in ids:
            pts = arcos[i] if i >= 0 else arcos[~i][::-1]
            r.extend(pts if not r else pts[1:])
        return r

    for o in t["objects"].values():
        for g in o["geometries"]:
            if g["type"] == "Polygon":
                polis = [[anillo(r) for r in g["arcs"]]]
            elif g["type"] == "MultiPolygon":
                polis = [[anillo(r) for r in p] for p in g["arcs"]]
            else:
                continue
            yield g.get("properties") or {}, polis


def redondea(polis, dec=3, tol=0.0):
    """Redondea y, con `tol` (grados), simplifica cada polígono (shapely, sin cruzar sus propios bordes)."""
    if tol:
        from shapely.geometry import Polygon
        polis = [[p[0], *[r for r in p[1:] if len(r) >= 4]] for p in polis if len(p[0]) >= 4]   # anillo exterior válido; huecos degenerados fuera
        polis = [[list(r.coords) for r in (g.exterior, *g.interiors)]
                 for g in (Polygon(p[0], p[1:]).simplify(tol, preserve_topology=True) for p in polis) if not g.is_empty and g.geom_type == "Polygon"]
    out = []
    for p in polis:
        q = []
        for r in p:
            rr = []
            for x, y in r:
                pt = [round(x, dec), round(y, dec)]
                if not rr or rr[-1] != pt:
                    rr.append(pt)
            if len(rr) >= 4:
                q.append(rr)
        if q:
            out.append(q)
    return out


def geojson_polis(geom):
    return [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]


def clave(dep):
    """Nombre de archivo de las subdivisiones de un departamento: solo A-Z, 0-9 y _ (lo exige la ruta /mapas del servidor)."""
    return "".join(c for c in llave(dep).replace(" ", "_") if c.isascii() and (c.isalnum() or c == "_"))[:40]


def _json(ruta, items):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps({"origen": "ver 03_diseno/mapas/README.md", "items": items}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def escribe(pais, deps, subs):
    """mapas/<PAÍS>/departamentos.json (con la clave de cada uno) y mapas/<PAÍS>/<CLAVE>.json con sus municipios o
    provincias: el front baja solo el departamento que se elige."""
    import shutil
    shutil.rmtree(SALIDA / pais, ignore_errors=True)
    juntos = {}                                  # en el A-4, Bogotá (código 11) va bajo «Cundinamarca»: un solo departamento
    for d in deps:
        juntos.setdefault(d["d"], {"d": d["d"], "p": []})["p"].extend(d["p"])
    deps = list(juntos.values())
    for d in deps:
        d["k"] = clave(d["d"])
    assert len({d["k"] for d in deps}) == len(deps), "dos departamentos con la misma clave"
    _json(SALIDA / pais / "departamentos.json", deps)
    for d in deps:
        _json(SALIDA / pais / f"{d['k']}.json", [x for x in subs if x["d"] == d["d"]])
    tam = sorted((p.stat().st_size // 1024, p.name) for p in (SALIDA / pais).iterdir())
    print(f"{pais}: {len(deps)} departamentos, {len(subs)} subdivisiones; archivo mayor {tam[-1]}, total {sum(t for t, _ in tam)} KB")


def colombia():
    filas = list(csv.DictReader(open(TABLAS / "TAB-CO-A4.csv", encoding="utf-8")))
    mpio = {f["divipola"]: (f["departamento"], f["municipio"]) for f in filas}
    dep = {}
    for f in filas:
        dep.setdefault(f["divipola"][:2], f["departamento"])
    deps, faltan = [], []
    for pr, polis in topo_a_geo(json.loads((FUENTE / "co_departamentos_q3.topo.json").read_text(encoding="utf-8"))):
        c = pr["codigo_departamento_s"].zfill(2)
        if c in dep:
            deps.append({"d": dep[c], "p": redondea(polis, 2, 0.02)})
        else:
            faltan.append(c)
    muns, faltan_m = [], []
    for pr, polis in topo_a_geo(json.loads((FUENTE / "co_municipios_q3.topo.json").read_text(encoding="utf-8"))):
        c = pr["codigo_municipio_s"].zfill(5)
        if c in mpio:
            muns.append({"d": mpio[c][0], "s": mpio[c][1], "p": redondea(polis, 3, 0.006)})
        else:
            faltan_m.append(c)
    print("CO departamentos sin fila en el A-4:", faltan, "· municipios sin fila:", len(faltan_m), faltan_m[:12])
    print("CO filas del A-4 sin polígono:", sorted(set(mpio) - {k for k in mpio if any(m["s"] == mpio[k][1] and m["d"] == mpio[k][0] for m in muns)})[:20])
    escribe("CO", deps, muns)
    return not faltan


def peru():
    filas = list(csv.DictReader(open(TABLAS / "TAB-PE-E030-AnexoII.csv", encoding="utf-8")))
    dep = {llave(f["departamento"]): f["departamento"] for f in filas}
    prov = {(llave(f["departamento"]), llave(f["provincia"])): (f["departamento"], f["provincia"]) for f in filas}
    # nombres del mapa del INEI 2007 escritos distinto (o con errata) que en el Anexo II
    alias = {"DANIEL ALCIDES CARRION": "DANIEL A. CARRION", "HUANCA SANCOS": "HUANCASANCOS", "PUIRA": "PIURA",
             "QUISPICANCHI": "QUISPICANCHIS", "VICTOR FAFARDO": "VICTOR FAJARDO", "VILCAS HUAMAN": "VILCASHUAMAN"}
    deps, faltan = [], []
    for f in json.loads((FUENTE / "pe_departamental_simple.geojson").read_text(encoding="utf-8"))["features"]:
        k = llave(f["properties"]["NOMBDEP"])
        if k in dep:
            deps.append({"d": dep[k], "p": redondea(geojson_polis(f["geometry"]), 2, 0.02)})
        else:
            faltan.append(k)
    provs, faltan_p = [], []
    for f in json.loads((FUENTE / "pe_provincial_simple.geojson").read_text(encoding="utf-8"))["features"]:
        k = (llave(f["properties"]["FIRST_NOMB"]), alias.get(llave(f["properties"]["NOMBPROV"]), llave(f["properties"]["NOMBPROV"])))
        if k in prov:
            provs.append({"d": prov[k][0], "s": prov[k][1], "p": redondea(geojson_polis(f["geometry"]), 3, 0.006)})
        else:
            faltan_p.append(k)
    print("PE departamentos sin fila en el Anexo II:", faltan, "· provincias sin fila:", faltan_p)
    print("PE provincias del Anexo II sin polígono:", sorted(set(prov) - {(llave(p["d"]), llave(p["s"])) for p in provs}))
    escribe("PE", deps, provs)
    return not faltan


def _autoprueba():
    # cuadrado de 2 arcos (uno invertido) cuantizado: decodifica y cierra el anillo
    t = {"transform": {"scale": [1, 1], "translate": [10, 20]}, "arcs": [[[0, 0], [1, 0], [0, 1]], [[0, 0], [0, 1], [1, 0]]],
         "objects": {"o": {"geometries": [{"type": "Polygon", "arcs": [[0, ~1]], "properties": {"a": 1}}]}}}
    (pr, polis), = list(topo_a_geo(t))
    assert pr == {"a": 1} and polis == [[[(10, 20), (11, 20), (11, 21), (10, 21), (10, 20)]]], polis
    assert redondea([[[(0, 0), (0.001, 0), (1, 0), (1, 1), (0, 0)]]], 2) == [[[[0, 0], [1, 0], [1, 1], [0, 0]]]]
    assert llave(" Ápurímac  ") == "APURIMAC" and clave("Bogotá, D.C.") == "BOGOTA_DC" and clave("Norte de Santander") == "NORTE_DE_SANTANDER"
    print("autoprueba de convertir_mapas: OK")


if __name__ == "__main__":
    _autoprueba()
    ok = colombia() & peru()
    sys.exit(0 if ok else 1)
