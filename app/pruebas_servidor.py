"""Pruebas del servidor con fastapi.testclient (sin red y sin clave de modelo).

Uso: python -X utf8 app/pruebas_servidor.py        # código 0 solo si todo pasa
"""
import ast
import copy
import datetime
import hashlib
import json
import logging
import os
import re
import warnings
import sys
import traceback
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

warnings.filterwarnings("ignore", message="Using `httpx`")
os.environ.pop("ANTHROPIC_API_KEY", None)                    # las pruebas corren sin modelo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import servidor as S  # noqa: E402
from servidor import P, asistente, flujo, informe, requisitos_co  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

RAIZ = S.RAIZ
c = TestClient(S.app, raise_server_exceptions=False)
norm = lambda x: json.loads(json.dumps(flujo.a_json(x)))    # como llega por HTTP
VISTOS = {"requisito": set(), "chequeo": set(), "regla": set(), "global": set()}


def post(ruta, cuerpo, codigo=200, **kw):
    if isinstance(cuerpo, (bytes, str)):
        kw.setdefault("headers", {"content-type": "application/json"})
    r = c.post(ruta, json=cuerpo, **kw) if not isinstance(cuerpo, (bytes, str)) else c.post(ruta, content=cuerpo, **kw)
    assert r.status_code == codigo, (ruta, r.status_code, r.text[:400])
    assert r.headers["content-type"].startswith("application/json"), r.headers
    assert "Traceback" not in r.text and 'File "' not in r.text, r.text[:300]
    d = r.json()
    if codigo >= 400:
        assert isinstance(d.get("error"), str) and d["error"], d
    return d


def anota(res):
    """Guarda cada estado que el motor devolvió de verdad, por familia."""
    VISTOS["global"].add(res["estado_global"])
    VISTOS["regla"].add(res["regla"]["estado"])
    VISTOS["chequeo"] |= {k["estado"] for k in res["chequeos"]}
    VISTOS["requisito"] |= {r["estado"] for r in res.get("requisitos", [])}


def fijar(p, por="prueba"):
    return post("/api/fijar", {"proyecto": p, "por": por})["proyecto"]


def igual_al_motor(e, directo):
    """La respuesta coincide con el motor llamado directo; lo único que cambia es la forma (números, listas, rótulos)."""
    d = norm(directo)
    for k, valor in d.items():
        if k not in ("regla", "chequeos", "muros_regla"):
            assert e[k] == valor, k
    for k, valor in d["regla"].items():
        assert e["regla"][k] == (float(valor) if k == "Aa" else valor), k
    assert len(e["chequeos"]) == len(d["chequeos"]) and len(e["muros_regla"]) == len(d["muros_regla"])
    for x, y in zip(e["chequeos"], d["chequeos"]):
        for k, valor in y.items():
            if k == "pasajes":
                assert x[k] == list(valor), k
            elif k == "datos" and isinstance(valor, dict):
                assert x[k] in (valor, {**valor, "piso": x[k].get("piso")}), k
            else:
                assert x[k] == valor, k
    for x, y in zip(e["muros_regla"], d["muros_regla"]):
        for k, valor in y.items():
            assert x[k] == (float(S.Fraction(valor)) if k in ("L", "x0", "y0", "x1", "y1") else valor), k


class SDKFalso:
    """Sustituto del paquete anthropic: devuelve siempre la misma respuesta y anota cómo lo llamaron."""
    def __init__(self, respuesta):
        self.respuesta, self.kw, self.candado = respuesta, None, []
        self.messages = self

    def Anthropic(self, **kw):
        self.kw = kw
        return self

    def create(self, **_kw):
        self.candado.append(S._CANDADO.locked())
        texto = self.respuesta if isinstance(self.respuesta, str) else json.dumps(self.respuesta)
        return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=texto)])


@contextmanager
def con_modelo(respuesta):
    sdk, original = SDKFalso(respuesta), S._sdk
    S._sdk = lambda: (sdk, "")
    logging.disable(logging.CRITICAL)
    try:
        yield sdk
    finally:
        S._sdk = original
        logging.disable(logging.NOTSET)


def ejemplo_pe():
    q = P.ejemplo()
    q.update(pais="PE", ubicacion={"departamento": "JUNÍN", "provincia": "HUANCAYO", "distrito": "HUANCAYO"}, perfil_suelo="S1")
    del q["tipo_cubierta"]
    return q


# ---------------------------------------------------------------- pruebas
def prueba_salud_y_raiz():
    d = c.get("/api/salud").json()
    assert d["version_motor"] == informe.version_motor() and len(d["version_motor"]) == 64
    pu = d["puerta"]
    assert pu["metodos_total"] == len(pu["metodos"]) > 0 and pu["reglas_total"] == len(pu["reglas"]) > 0
    assert {m for m, v in pu["metodos"].items() if v["liberado"]} == set(flujo.liberados())
    assert pu["reglas"]["R-CO-NSR10-E.3.6.4"]["liberada"] == flujo.regla_liberada("R-CO-NSR10-E.3.6.4")
    assert d["modelo"]["conectado"] is False
    antes = S._puerta.cache_info().hits                                          # la puerta (unos 5 s) no se recalcula
    assert c.get("/api/salud").json() == d and S._puerta.cache_info().hits == antes + 1
    r = c.get("/")
    assert r.status_code == 200 and r.content == S.FRONT.read_bytes()           # el prototipo, tal cual
    r = c.get("/api/no-existe")
    assert r.status_code == 404 and r.json()["error"] == "ruta no encontrada"
    assert c.get("/api/evaluar").status_code == 405 and "error" in c.get("/api/evaluar").json()


def prueba_recorrido_co():
    p = P.ejemplo()
    v = post("/api/validar", {"proyecto": p})
    assert v["errores"] == [] and v["se_puede_fijar"] and not v["fijado"] and v["huella_entrada"] == P.huella(p)
    f = post("/api/fijar", {"proyecto": p, "por": "  Sergio  "})
    pc = f["proyecto"]
    firma = pc["confirmado"].pop("firma")
    assert pc["confirmado"] == {"por": "Sergio", "fecha": datetime.date.today().isoformat(), "sha256": P.huella(p)}
    assert re.fullmatch("[0-9a-f]{64}", firma)
    pc["confirmado"]["firma"] = firma
    assert post("/api/confirmar", {"proyecto": p, "por": "Sergio"})["proyecto"] == pc          # nombre de PROPUESTA §11
    assert f["huella_entrada"] == P.huella(p) and post("/api/validar", {"proyecto": pc})["fijado"]

    e = post("/api/evaluar", {"proyecto": pc})
    directo = P.evaluar(pc)
    igual_al_motor(e, directo)
    assert e["huella_entrada"] == P.huella(pc) and e["version_motor"] == informe.version_motor()
    assert e["texto_global"] == informe.GLOBAL[directo["estado_global"]] and e["informe_md"] == informe.generar(pc, directo)
    assert all("datos" in k or "faltas" in k for k in e["chequeos"]) and all("supuestos" in k for k in e["chequeos"][:4])
    assert e["muros_regla"] and len(e["requisitos"]) == 81 and isinstance(e["avisos"], list)
    assert "su casa cumple" not in json.dumps(e, ensure_ascii=False).lower()
    anota(e)

    pr = post("/api/proponer", {"proyecto": pc})                                 # al ejemplo no le falta ninguna columna
    assert pr["disponible"] and pr["columnas"] == [] and pr["agotada"] and pr["rondas"] == 0 and "no propone más" in pr["mensaje"]
    assert pr["huella_entrada"] == P.huella(pc) and pr["version_motor"] == informe.version_motor()

    sin = copy.deepcopy(p)
    sin["columnas"] = sin["columnas"][1:]                                        # sin la columna de (1; 0)
    sc = fijar(sin)
    pr = post("/api/proponer", {"proyecto": sc})
    assert len(pr["columnas"]) == 1 and pr["agotada"] and pr["rondas"] == 1 and "ya no propone más" in pr["mensaje"]
    col = pr["columnas"][0]
    assert (col["piso"], col["x"], col["y"], col["ronda"]) == (1, 0.0, 0.0, 1) and col["bx"] and col["by"] and col["motivo"]

    a = post("/api/alternativa", {"proyecto": sc, "columnas": pr["columnas"]})   # acepta las columnas tal como se proponen
    cand = a["candidato"]
    assert "confirmado" not in cand and a["escenario"] == {**a["escenario"], "tipo": "escenario_del_sistema", "confirmado_por_usuario": False}
    assert a["huella_base"] == P.huella(sc) != a["huella_candidato"] == P.huella(cand) and a["version_motor"] == informe.version_motor()
    assert len(cand["columnas"]) == len(sc["columnas"]) + 1
    assert a["base"]["estado_global"] == P.evaluar(sc)["estado_global"]
    assert a["resultado_candidato"]["estado_global"] == flujo.evaluar(P.a_entrada(cand))["estado_global"]
    post("/api/evaluar", {"proyecto": cand}, 409)                                # el escenario no vale como proyecto fijado
    cmp_ = a["comparacion"]
    assert set(cmp_["resumen"]) == set(S.COMPARACION) and len(cmp_["filas"]) > 0
    assert sum(sum(v.values()) for v in cmp_["resumen_por_tipo"].values()) == len(cmp_["filas"])
    antes, despues = S._items(a["base"]), S._items(a["resultado_candidato"])
    for fila in cmp_["filas"]:
        assert fila["cambio"] in S.COMPARACION and (fila["id"] in antes or fila["id"] in despues) and fila["titulo"]
        if fila["cambio"] == "resuelto" and fila["tipo"] not in ("punto", "eje"):  # solo con resultado favorable explícito
            assert despues[fila["id"]]["clase"] in ("favorable", "favorable_parcial") and antes[fila["id"]]["clase"] == "desfavorable"
    assert cmp_["resumen"]["resuelto"] + cmp_["resumen"]["resuelto_parcial"] >= 1, cmp_["resumen"]   # S1 pasa a contar con su columna
    anota(a["base"]); anota(a["resultado_candidato"])

    q = post("/api/preguntar", {"pais": "CO", "pregunta": "¿Cada cuánto van las columnas?", "proyecto": pc})
    assert q["ok"] and not q["modelo_conectado"] and q["modelo"].startswith("nulo")
    assert q["texto"].startswith("Resultado del motor:") and q["texto"].endswith(asistente.ABSTENCION)
    assert q["texto_respuesta"] == asistente.ABSTENCION and q["resultado_motor"][0] + "\n" + q["texto_respuesta"] == q["texto"]
    assert "problemas" not in q and not q["descartada"] and q["niveles"] == S.NIVELES
    assert q["resultado_motor"] and q["huella_entrada"] == P.huella(pc)
    assert q["fuentes"] and all(f["nivel"] in asistente.NIVELES and f["id"] and f["pais"] != "PE" for f in q["fuentes"])
    q = post("/api/preguntar", {"pais": "CO", "pregunta": "¿Qué es una columna de amarre?"})
    assert q["texto"] == asistente.ABSTENCION and q["huella_entrada"] is None and q["fuentes"]


def prueba_mejorar_columnas():
    """Mejorar columnetas: la mínima tiene los mismos hallazgos que la completa del programa y nunca más columnas; sin
    modelo elige el programa. Una columna que no aporta (sin columna debajo) se quita."""
    sin = P.ejemplo(); sin["columnas"] = []
    sc = fijar(sin)
    r = post("/api/mejorar_columnas", {"proyecto": sc, "ia": False})
    alts = {a["id"]: a for a in r["alternativas"]}
    assert "minima" in alts and r["eleccion"] == {"elegida": "minima", "explicacion": "", "por": "programa"}
    m = alts["minima"]
    assert m["columnas"] and m["hallazgos"] is not None
    if "completa" in alts:
        assert len(m["columnas"]) < len(alts["completa"]["columnas"]) and m["hallazgos"] == alts["completa"]["hallazgos"]
    pr = post("/api/proponer", {"proyecto": sc})
    assert {(c["piso"], c["x"], c["y"]) for c in m["columnas"]} <= {(c["piso"], c["x"], c["y"]) for c in pr["columnas"]}
    # en el motor: quitar una columna que no cambia los hallazgos
    todas = [{"piso": 1, "x": 0, "y": 0, "bx": 0.15, "by": 0.15, "motivo": "extremo de muro"}]
    q, ht, hm = S.minimizar_columnas({k: v for k, v in sc.items()}, pr["columnas"] + [{**todas[0], "piso": 1, "x": 1.5, "y": 1.5, "motivo": "separación máxima"}])
    assert ht == hm and all(not (c["x"] == 1.5 and c["y"] == 1.5) for c in q)
    assert post("/api/mejorar_columnas", {"proyecto": fijar(P.ejemplo())})["alternativas"] == []      # al ejemplo no le falta ninguna


def prueba_editado_tras_fijar():
    pc = fijar(P.ejemplo())
    tocado = copy.deepcopy(pc)
    tocado["muros"][0]["x1"] = 0.9
    tocado["vanos"][0]["x0"] = 0.9
    assert P.validar(tocado)[0] == []                                            # sigue siendo válido: lo que falla es el fijado
    for ruta, cuerpo in (("/api/evaluar", {"proyecto": tocado}), ("/api/proponer", {"proyecto": tocado}),
                         ("/api/alternativa", {"proyecto": tocado, "columnas": [{"piso": 1, "x": 1.5, "y": 3, "bx": 0.15, "by": 0.15}]}),
                         ("/api/preguntar", {"pais": "CO", "pregunta": "¿mi casa?", "proyecto": tocado}),
                         ("/api/evaluar", {"proyecto": P.ejemplo()}),            # nunca fijado
                         ("/api/evaluar", {"proyecto": {**pc, "confirmado": {**pc["confirmado"], "por": ""}}})):
        d = post(ruta, cuerpo, 409)
        assert "fijarlo" in d["error"] and d["huella_actual"] == P.huella(cuerpo["proyecto"])
    assert not post("/api/validar", {"proyecto": tocado})["fijado"]


def prueba_peru():
    pc = fijar(ejemplo_pe())
    e = post("/api/evaluar", {"proyecto": pc})
    directo = P.evaluar(pc)
    igual_al_motor(e, directo)
    fila = e["regla_por_direccion"][0]
    assert fila["unidad"] == "densidad de muros" and fila["necesita"] == e["regla"]["requerido"] and fila["tiene"] == e["regla"]["detalle"][fila["clave"]][0]
    assert "conteo" not in e and e["tablero"] and e["regla"]["pasajes"][0] == "E070-2006#19.2b" and e["confirmado"] is True
    assert sum(sum(t["por_clase"].values()) for t in e["tablero"]) == 1 + len(e["chequeos"]) + len(e["no_evaluados"])
    assert e["pais"] == "PE" and "requisitos" not in e and "NSR" not in e["informe_md"].split("## Chequeos")[1]
    assert S.ESTADOS["global"][e["estado_global"]]["clase"] != "favorable"
    anota(e)
    pr = post("/api/proponer", {"proyecto": pc})
    assert pr["disponible"] and pr["metodo"] == "CO" and "metodología colombiana" in pr["aviso_metodo"]      # decisión de Sergio, 1-dic
    assert pr["huella_entrada"] == P.huella(pc) and pr["version_motor"] == informe.version_motor()
    post("/api/preguntar", {"pais": "CO", "pregunta": "¿columnas?", "proyecto": pc}, 422)       # países separados
    q = post("/api/preguntar", {"pais": "PE", "pregunta": "¿Cuánto muro necesito?", "proyecto": pc})
    assert q["texto"].startswith("Resultado del motor:") and all(f["pais"] != "CO" for f in q["fuentes"])
    sin_suelo = ejemplo_pe(); del sin_suelo["perfil_suelo"]
    anota(post("/api/evaluar", {"proyecto": fijar(sin_suelo)}))
    s = post("/api/analisis_sismico", {"proyecto": pc})           # tarjeta sísmica de Perú (E.030 + E.070 26.3/26.4, 4-dic)
    x, k = s["sismo"], s["resultado"][0]
    assert s["pais"] == "PE" and x["R"] == 3 and x["C"] == 2.5 and abs(x["Vs"] - x["Z"] * x["C"] * x["S"] / 3 * x["W"]) < 1e-6, x
    assert k["piso"] == 1 and abs(k["demanda_kN"] - x["Vs"]) < 1e-6 and abs(k["relacion"] - k["capacidad_kN"] / k["demanda_kN"]) < 1e-9
    assert s["unidad_supuesta"] and s["vm_MPa"] == 0.5 and s["vista3d"]["pais"] == "PE" and "fisuran" in k


def prueba_neiva():
    p = json.loads((RAIZ / "05_demo" / "plano_neiva" / "proyecto.json").read_text(encoding="utf-8"))
    p.pop("confirmado", None)
    pc = fijar(p, "PRUEBA AUTOMÁTICA (dato de prueba, no es una confirmación del propietario)")
    e = post("/api/evaluar", {"proyecto": pc})
    directo = P.evaluar(pc)
    assert e["estado_global"] == directo["estado_global"] and e["huella_entrada"] == P.huella(p)
    igual_al_motor(e, directo)
    anota(e)
    # medidas como número JSON (el motor las da como texto: "21/20", "1.08", "-0.0")
    assert all(type(m[k]) in (int, float) for m in e["muros_regla"] for k in ("L", "x0", "y0", "x1", "y1"))
    assert type(e["regla"]["Aa"]) is float and e["regla"]["clase"] == "favorable" and e["regla"]["etiqueta"]
    # la regla, igual para los dos países; lo que suma el front es lo que dice el motor
    for fila in e["regla_por_direccion"]:
        assert set(fila) == {"clave", "piso", "direccion", "tiene", "necesita", "unidad", "falla", "muros"}
        cuentan = [m for m in e["muros_regla"] if m["cuenta"] and (m["piso"], m["direccion"]) == (fila["piso"], fila["direccion"])]
        assert abs(sum(m["L"] for m in cuentan) - fila["tiene"]) < 1e-9 and sorted(m["id"] for m in cuentan) == sorted(fila["muros"])
        assert [fila["tiene"], fila["necesita"], fila["muros"]] == e["regla"]["detalle"][fila["clave"]] and fila["unidad"] == "m de muro"
    assert len(e["regla_por_direccion"]) == 4 and e["regla"]["pasajes"][0] == "NSR10-TituloE#E.3.6.4"
    assert all(isinstance(k["pasajes"], list) and k["elementos"] and k["clase"] for k in e["chequeos"])
    planos = [k for k in e["chequeos"] if k["metodo"] in ("co_simetria_E362", "co_mismo_plano_E363")]
    assert planos and all(k["ambito"] == f"nivel {k['datos']['piso']} {k['datos']['direccion']}" for k in planos)
    # conteo, tablero y hallazgos: lo mismo que imprime el informe, sin que el front lo arme ni lo busque en el texto
    linea = next(x for x in e["informe_md"].splitlines() if x.startswith("**De "))
    assert f"De {e['conteo']['total']} requisitos, la app no comprueba completos {e['conteo']['no_comprueba_completos']}:" in linea
    assert sum(e["conteo"]["por_estado"].values()) == 81 == sum(sum(t["por_clase"].values()) for t in e["tablero"])
    assert [t["id"] for t in e["tablero"]] == [x for x, _ in S.ELEMENTOS] and all(t["peor"] in S.ORDEN_CLASES for t in e["tablero"])
    con_hallazgo = {(k["metodo"], k["ambito"]) for k in e["chequeos"] if k["estado"] == "hallazgo"}
    assert con_hallazgo and con_hallazgo <= {(h["requisito"], h["ambito"]) for h in e["hallazgos"]}
    assert all(h["titulo"] and h["pasajes"] and h["elementos"] for h in e["hallazgos"])
    sin_lugar = [h for h in e["hallazgos"] if h["requisito"] in ("co_cimentacion_malla", "co_cimentacion_medidas", "co_losa_aligerada")]
    assert sin_lugar and all(h["datos"] is None and h["valor"] is None for h in sin_lugar)       # el motor aún no da ubicación
    pr = post("/api/proponer", {"proyecto": pc})
    assert pr["columnas"] and pr["rondas"] >= 1 and (pr["agotada"] or "se detuvo" in pr["mensaje"])
    assert all(k["ronda"] <= pr["rondas"] for k in pr["columnas"])
    a = post("/api/alternativa", {"proyecto": pc, "columnas": [k for k in pr["columnas"] if k["bx"]]})
    assert a["comparacion"]["filas"] and a["huella_base"] == P.huella(pc)
    anota(a["resultado_candidato"])
    # una sola columna aceptada: su punto sale resuelto aunque el chequeo de columnas, entero, siga con hallazgo
    punto = next(h for h in e["hallazgos"] if h["tipo"] == "punto")
    una = [k for k in pr["columnas"] if (k["piso"], k["x"], k["y"]) == (punto["datos"]["piso"], punto["datos"]["x"], punto["datos"]["y"])]
    filas = {x["id"]: x for x in post("/api/alternativa", {"proyecto": pc, "columnas": una})["comparacion"]["filas"]}
    assert filas[punto["id"]]["cambio"] == "resuelto" and filas["chequeo:co_columnas|planta"]["cambio"] == "persiste"
    assert filas["chequeo:co_columnas|planta"]["etiqueta"] == "Sigue con hallazgo"


def prueba_entradas_mal_formadas():
    pc = fijar(P.ejemplo())
    col = {"piso": 1, "x": 1.5, "y": 3, "bx": 0.15, "by": 0.15}
    casos = [
        ("/api/validar", b"esto no es JSON", 400), ("/api/validar", b"[1, 2]", 400), ("/api/validar", b'{"proyecto": NaN}', 400),
        ("/api/validar", b"\xff\xfe", 400), ("/api/validar", b"[" * 100000, 400), ("/api/validar", {}, 400),
        ("/api/validar", {"proyecto": {}, "extra": 1}, 400), ("/api/evaluar", {"proyecto": "hola"}, 422),
        ("/api/evaluar", {"proyecto": None}, 422), ("/api/evaluar", {"proyecto": {"version": 1}}, 422),
        ("/api/fijar", {"proyecto": P.ejemplo()}, 400), ("/api/fijar", {"proyecto": P.ejemplo(), "por": ""}, 422),
        ("/api/fijar", {"proyecto": P.ejemplo(), "por": "x" * 81}, 422), ("/api/fijar", {"proyecto": P.ejemplo(), "por": 7}, 422),
        ("/api/fijar", {"proyecto": {**P.ejemplo(), "vanos_revisados": False}, "por": "x"}, 422),
        ("/api/fijar", {"proyecto": {**P.ejemplo(), "resultado": "cumple"}, "por": "x"}, 422),
        ("/api/proponer", {"proyecto": []}, 422),
        ("/api/alternativa", {"proyecto": pc}, 400), ("/api/alternativa", {"proyecto": pc, "columnas": []}, 422),
        ("/api/alternativa", {"proyecto": pc, "columnas": [{"piso": 1}]}, 422),
        ("/api/alternativa", {"proyecto": pc, "columnas": [{**col, "origen": "cota"}]}, 422),
        ("/api/alternativa", {"proyecto": pc, "columnas": [{**col, "bx": 9}]}, 422),
        ("/api/alternativa", {"proyecto": pc, "columnas": [{**col, "x": 0, "y": 0}]}, 422),      # repetida
        ("/api/alternativa", {"proyecto": pc, "columnas": [col] * 201}, 422),
        ("/api/preguntar", {"pais": "XX", "pregunta": "hola"}, 422), ("/api/preguntar", {"pais": "CO"}, 400),
        ("/api/preguntar", {"pais": "CO", "pregunta": "x" * 501}, 422), ("/api/preguntar", {"pais": "CO", "pregunta": "a\nb"}, 422),
        ("/api/preguntar", {"pais": "CO", "pregunta": "hola", "proyecto": "x"}, 422),
    ]
    for ruta, cuerpo, codigo in casos:
        post(ruta, cuerpo, codigo)
    d = post("/api/fijar", {"proyecto": {**P.ejemplo(), "vanos_revisados": False}, "por": "x"}, 422)
    assert any("vanos sin revisar" in x for x in d["errores"])
    gordo = P.ejemplo(); gordo["muros"] = gordo["muros"] * 81
    post("/api/validar", {"proyecto": gordo}, 413)
    post("/api/validar", b'{"proyecto": "' + b"a" * S.MAX_JSON + b'"}', 413)
    v = post("/api/validar", {"proyecto": "hola"})                               # validar informa, no rechaza
    assert v["errores"] and not v["se_puede_fijar"] and v["huella_entrada"] is None
    # un fallo interno no deja pasar ni el mensaje ni la traza
    original = P.evaluar
    try:
        P.evaluar = lambda p: (_ for _ in ()).throw(RuntimeError("secreto interno /ruta/privada"))
        logging.disable(logging.CRITICAL)                                        # la traza va al registro del servidor; aquí estorba
        d = post("/api/evaluar", {"proyecto": pc}, 500)
        assert "secreto" not in json.dumps(d) and "parcial" in d["error"]
    finally:
        P.evaluar = original
        logging.disable(logging.NOTSET)


def prueba_lector():
    png = b"\x89PNG\r\n\x1a\n" + b"\0" * 64
    d = post("/api/leer", png, 503, headers={"content-type": "image/png"})
    assert "lector no configurado" in d["error"]
    post("/api/leer", b"hola", 415, headers={"content-type": "text/plain"})
    post("/api/leer", b"%PDF-1.7", 503, headers={"content-type": "application/pdf"})               # el PDF se admite (llega al lector)
    post("/api/leer", b"MZ\x90\0", 415, headers={"content-type": "application/pdf"})               # no es un PDF
    post("/api/leer", b"GIF89a....", 415, headers={"content-type": "image/png"})                 # no es lo que dice ser
    post("/api/leer", png + b"\0" * S.MAX_IMAGEN, 413, headers={"content-type": "image/png"})
    os.environ["ANTHROPIC_API_KEY"] = "clave-falsa-de-prueba"
    try:
        r = c.post("/api/leer", content=png, headers={"content-type": "image/png"})
        salud = c.get("/api/salud").text
    finally:
        del os.environ["ANTHROPIC_API_KEY"]
    assert "clave-falsa-de-prueba" not in r.text + salud                         # la clave nunca sale
    try:
        import anthropic  # noqa: F401
    except ImportError:
        assert r.status_code == 503 and "anthropic" in r.json()["error"]         # con clave pero sin SDK: sigue sin lector

    buena = {"nudos": [{"id": "N1", "piso": 1, "x": 0, "y": 0}, {"id": "N2", "piso": 1, "x": 3, "y": 0},
                       {"id": "N3", "piso": 1, "x": 3, "y": 2.5}],
             "muros": [{"id": "M1", "piso": 1, "a": "N1", "b": "N2", "origen": "cota"},
                       {"id": "M2", "piso": 1, "a": "N1", "b": "N3", "origen": "sin_cota"}],
             "vanos": [{"id": "V1", "muro": "M1", "tipo": "puerta", "d": 1, "w": 0.9, "alto": None, "origen": "sin_cota"}]}
    errores, avisos = S.validar_lectura(buena)
    assert errores == [] and any("inclinado" in a for a in avisos) and any("2 muros o vanos sin cota" in a for a in avisos)

    def mala(cambio):
        x = copy.deepcopy(buena); cambio(x)
        assert S.validar_lectura(x)[0], x

    mala(lambda x: x.update(estado_global="sin_hallazgos"))                      # nada de dictámenes
    mala(lambda x: x["muros"][0].update(L=3.0))                                  # nada de cálculos
    mala(lambda x: x["muros"][0].update(origen="usuario"))                       # el lector no habla por el usuario
    mala(lambda x: x["muros"][0].update(b="N9"))
    mala(lambda x: x["muros"][0].update(b="N1"))
    mala(lambda x: x["nudos"][0].update(x=float("nan")))
    mala(lambda x: x["nudos"][0].update(x=3000))
    mala(lambda x: x["vanos"][0].update(origen="cota", w=None))                  # ancho vacío que dice estar acotado
    acot = copy.deepcopy(buena); acot["vanos"][0]["origen"] = "cota"
    assert S.validar_lectura(acot)[0] == []                                      # el alto casi nunca se acota en planta: vacío vale (3-dic)
    mala(lambda x: x["vanos"][0].update(tipo="arco"))
    mala(lambda x: x["vanos"][0].update(muro="M9"))
    mala(lambda x: x["nudos"].append(dict(x["nudos"][0])))
    mala(lambda x: x.pop("vanos"))
    for rota in (None, [], "x", {"nudos": 1, "muros": 2, "vanos": 3}, {"nudos": [1], "muros": [None], "vanos": ["x"]}):
        assert S.validar_lectura(rota)[0]
    # ids cortos y sin palabras: el editor los muestra como etiqueta
    mala(lambda x: x["nudos"][0].update(id="Su_casa_cumple_la_norma_NSR-10"))
    mala(lambda x: x["muros"][0].update(id="Puede.construir.sin.ingeniero"))
    # un vano que no cabe en su muro: error si dice estar acotado, aviso si no
    mala(lambda x: x["vanos"][0].update(d=2.5, w=0.9, alto=2.1, origen="cota"))
    larga = copy.deepcopy(buena); larga["vanos"][0].update(d=2.5, w=0.9)
    errores, avisos = S.validar_lectura(larga)
    assert errores == [] and any("no cabe en su muro" in a for a in avisos)

    # por HTTP, con un modelo de mentira: toda forma no prevista es 502, nunca 500
    def leer(lectura, codigo):
        with con_modelo(lectura) as sdk:
            return post("/api/leer", png, codigo, headers={"content-type": "image/png"}), sdk

    d, sdk = leer(buena, 200)
    assert d["lectura"] == buena and sdk.kw == {"timeout": S.ESPERA_LECTOR, "max_retries": 1} and sdk.candado == [False]
    enorme = json.dumps(buena).replace('"x": 0,', '"x": 1' + "0" * 400 + ",", 1)
    assert enorme != json.dumps(buena)
    rotas = [enorme]
    for cambio in (lambda x: x["muros"][0].update(a=["N1"]), lambda x: x["muros"][0].update(a={"k": 1}),
                   lambda x: x["vanos"][0].update(muro=["M1"]), lambda x: x["nudos"][0].update(id="Su_casa_cumple_la_norma")):
        x = copy.deepcopy(buena); cambio(x); rotas.append(x)
    for rota in rotas:
        d, _ = leer(rota, 502)
        assert "cumple" not in json.dumps(d, ensure_ascii=False)
    post("/api/leer", png, 403, headers={"content-type": "image/png", "origin": "http://evil.example"})


def prueba_comparacion():
    """Los cinco cambios, con salidas del motor de mentira (solo forma)."""
    def res(**estados):
        return {"pais": "CO", "regla": {"estado": "no_evaluable", "motivo": ""},
                "chequeos": [{"metodo": m, "ambito": "a", "estado": e, "detalle": ""} for m, e in estados.items()]}

    comparar = lambda x, y: S.comparar(S._forma(copy.deepcopy(x)), S._forma(copy.deepcopy(y)))

    base = res(r="hallazgo", p="hallazgo", e="cumple_requisito", y1="hallazgo", y2="cumple_requisito", y3="hallazgo", o="dato_faltante",
               desc="hallazgo")
    cand = res(r="cumple_requisito", p="hallazgo", e="hallazgo", y1="dato_faltante", y2="no_concluyente", o="cumple_requisito",
               n="hallazgo", desc="estado_inventado")
    cand["chequeos"].append({"metodo": "n2", "ambito": "a", "estado": "hallazgo", "detalle": ""})
    base["chequeos"].append({"metodo": "n2", "ambito": "a", "estado": "condicionado", "detalle": ""})
    cmp_ = comparar(base, cand)
    cambio = {f["requisito"]: f["cambio"] for f in cmp_["filas"]}
    assert cambio == {"r": "resuelto", "p": "persiste", "e": "empeora", "y1": "ya_no_evaluable", "y2": "ya_no_evaluable",
                      "y3": "ya_no_evaluable", "n": "nuevo", "n2": "nuevo", "desc": "ya_no_evaluable"}, cambio
    assert cmp_["resumen"] == {"resuelto": 1, "resuelto_parcial": 0, "persiste": 1, "empeora": 1, "nuevo": 2, "ya_no_evaluable": 4}
    assert cmp_["sin_cambio_relevante"] == 2                                     # o (sin dato → pasa) y la regla
    # desaparecer de la lista nunca es «resuelto»; un cumple_parcial resuelve, marcado como parcial
    req = lambda e: {"pais": "CO", "regla": {"estado": "no_evaluable"}, "chequeos": [],
                     "requisitos": [{"id": "K5", "estado": e, "motivo": "m", "numeral": "n", "tema": "t"}]}
    f = [x for x in comparar(req("hallazgo"), req("cumple_parcial"))["filas"] if x["tipo"] == "requisito"][0]
    assert (f["cambio"], f["parcial"], f["id"]) == ("resuelto", True, "requisito:K5|")
    assert f["etiqueta"] == S.COMPARACION["resuelto_parcial"]
    assert comparar(req("hallazgo"), req("falta_dato"))["filas"][0]["cambio"] == "ya_no_evaluable"
    # mismo chequeo y ámbito repetido: no hay con qué emparejar; cambiar el orden no fabrica un «resuelto»
    par = lambda *estados: {**res(), "chequeos": [{"metodo": "m", "ambito": "a", "estado": e, "detalle": ""} for e in estados]}
    assert S._items(S._forma(par("hallazgo", "cumple_requisito")))["chequeo:m|a"]["clase"] == "pendiente"
    assert comparar(par("hallazgo", "cumple_requisito"), par("cumple_requisito", "hallazgo"))["filas"] == []
    # un favorable sin liberar es preliminar: no resuelve
    libre = lambda **extra: {**res(), "chequeos": [{"metodo": "m", "ambito": "a", "estado": "cumple", "detalle": "", **extra}]}
    assert comparar(res(m="hallazgo"), libre(sin_liberar=True))["filas"][0]["cambio"] == "ya_no_evaluable"
    # un favorable con supuestos o avisos resuelve solo «en lo comprobado»
    f = comparar(res(m="hallazgo"), libre(supuestos=["b al eje"]))["filas"][0]
    assert (f["cambio"], f["parcial"], f["salvedades"]["supuestos"]) == ("resuelto", True, ["b al eje"])
    assert comparar(res(m="hallazgo"), libre())["filas"][0]["parcial"] is False
    # valor y límite viajan en antes y después; un chequeo con `faltas` no los presenta como medida
    con = lambda v, **extra: {**res(), "chequeos": [{"metodo": "m", "ambito": "a", "estado": "hallazgo", "valor": v, "limite": 3.6, **extra}]}
    f = comparar(con(3.65), con(5.9))["filas"][0]
    assert (f["cambio"], f["etiqueta"], f["antes"]["valor"], f["despues"]["valor"]) == ("persiste", "Sigue con hallazgo", 3.65, 5.9)
    f = comparar(con(2, faltas=["x"]), con(0, faltas=[], estado="cumple_requisito", detalle=""))["filas"][0]
    assert f["cambio"] == "resuelto" and f["despues"]["detalle"] == "" and f["despues"]["valor"] is None


def prueba_confirmacion_del_servidor():
    """Solo /api/fijar confirma: la huella la calcula cualquiera; la firma, solo el servidor."""
    p = P.ejemplo()
    huella = hashlib.sha256(json.dumps(p, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    assert huella == P.huella(p)                                                 # sha256 sin clave: se calcula fuera del servidor
    pc = fijar(p)
    bueno = pc["confirmado"]
    col = {"piso": 1, "x": 1.5, "y": 3, "bx": 0.15, "by": 0.15}
    fabricadas = [{"por": "Ing. Estructural Fulano (matrícula 12345)", "fecha": "1999-01-01", "sha256": huella},
                  {"por": 1, "sha256": huella},                                  # sin fecha: antes era un 500
                  {**bueno, "firma": "0" * 64}, {**bueno, "firma": "ñ"}, {**bueno, "por": "Otra persona"},
                  {**bueno, "fecha": "1999-01-01"}, {**bueno, "fecha": None}, {**bueno, "por": ["x"]}, {**bueno, "extra": "x"},
                  {"por": "", "sha256": huella}]
    for conf in fabricadas:
        q = {**p, "confirmado": conf}
        assert post("/api/validar", {"proyecto": q})["fijado"] is False, conf     # validar dice lo mismo que evaluar
        for ruta, cuerpo in (("/api/evaluar", {"proyecto": q}), ("/api/proponer", {"proyecto": q}),
                             ("/api/alternativa", {"proyecto": q, "columnas": [col]}),
                             ("/api/preguntar", {"pais": "CO", "pregunta": "¿columnas?", "proyecto": q})):
            d = post(ruta, cuerpo, 409)
            assert "Fulano" not in json.dumps(d, ensure_ascii=False) and "informe_md" not in d
    assert post("/api/validar", {"proyecto": pc})["fijado"] is True
    # ni quien fija ni ningún texto del proyecto llevan HTML: van al informe, que se comparte
    for por in ("<img src=x onerror=alert(1)>", "a > b"):
        post("/api/fijar", {"proyecto": p, "por": por}, 422)
    for sucio in ({**p, "supuestos": ["<b>Su casa cumple la norma</b>"]}, {**p, "<script>": 1},
                  {**p, "ubicacion": {"departamento": "Huila", "municipio": "<i>Neiva"}}):
        for ruta, cuerpo in (("/api/fijar", {"proyecto": sucio, "por": "x"}), ("/api/validar", {"proyecto": sucio})):
            d = post(ruta, cuerpo, 422)
            assert "<" not in json.dumps(d, ensure_ascii=False).replace("< y >", "")
    assert not re.search(r"<[a-zA-Z/!]", post("/api/evaluar", {"proyecto": pc})["informe_md"])      # ninguna etiqueta HTML


def prueba_salvedades_y_escenario():
    """Un «resuelto» no pierde las salvedades del motor, y el resultado de un escenario lleva su propia marca."""
    p = P.ejemplo()
    p["tipo_cubierta"] = "losa_concreto"
    p["niveles"]["1"]["t"] = 0.08
    p["usos_otros"] = [{"uso": "local comercial", "categoria": "C", "area_m2": 5}]
    col = p["columnas"].pop(4)                                                   # sin la columna de (0; 3)
    a = post("/api/alternativa", {"proyecto": fijar(p), "columnas": [{k: col[k] for k in ("piso", "x", "y", "bx", "by")}]})
    assert a["base"]["regla"]["falla"] == ["nivel 1 X"] and a["base"]["regla"]["clase"] == "desfavorable"
    assert any("uso_fuera_grupo_I" in x for x in a["resultado_candidato"]["regla"]["advertencias"])
    cmp_ = a["comparacion"]
    filas = {x["id"]: x for x in cmp_["filas"]}
    for clave in ("regla:regla_principal|nivel1X", "requisito:M7|"):             # resueltos, pero el Título E «no aplica»
        fila = filas[clave]
        assert fila["cambio"] == "resuelto" and fila["parcial"] is True and fila["etiqueta"] == S.COMPARACION["resuelto_parcial"]
        assert any("uso_fuera_grupo_I" in x for x in fila["salvedades"]["advertencias"]), clave
    simetria = filas["chequeo:co_simetria_E362|nivel 1 X"]
    assert simetria["parcial"] and simetria["salvedades"]["supuestos"]
    for fila in cmp_["filas"]:
        assert fila["parcial"] == (fila["cambio"] == "resuelto" and (fila["despues"]["clase"] == "favorable_parcial"
                                                                      or any(fila["salvedades"].values())))
    hechos = [x for x in cmp_["filas"] if x["tipo"] in ("regla", "chequeo") and x["cambio"] == "resuelto"]
    assert cmp_["resumen"]["resuelto_parcial"] == sum(x["parcial"] for x in hechos) > 0
    assert cmp_["resumen"]["resuelto"] == sum(not x["parcial"] for x in hechos)
    assert sum(cmp_["resumen"].values()) == sum(x["tipo"] in ("regla", "chequeo") for x in cmp_["filas"])   # sin contar dos veces
    assert filas["punto:co_columnas|piso 1 (0.00; 3.00)"]["cambio"] == "resuelto"
    # marca propia del escenario: su huella es la misma que tendrá el plano si se adopta
    assert a["resultado_candidato"]["confirmado"] is False and a["resultado_candidato"]["tipo"] == "escenario_del_sistema"
    assert a["base"]["confirmado"] is True and a["base"]["tipo"] == "evaluacion_confirmada"
    assert all(k["origen_real"] == "alternativa_sin_confirmar" for k in a["columnas_anadidas"]) and "1 columna" in a["supuesto_sugerido"]
    adoptado = post("/api/evaluar", {"proyecto": fijar(a["candidato"])})
    assert adoptado["huella_entrada"] == a["huella_candidato"] and adoptado["confirmado"] is True


def prueba_regla_con_familia_propia():
    """La regla principal no se pinta con la familia de los chequeos."""
    p = P.ejemplo()
    p["ubicacion"] = {"departamento": "Nariño", "municipio": "Tumaco"}             # Mo extrapolado: condicionado
    p["muros"] = [m for m in p["muros"] if m["id"] not in ("N", "S2")]
    e = post("/api/evaluar", {"proyecto": fijar(p)})
    r = e["regla"]
    assert (r["estado"], r["base"], r["clase"]) == ("condicionado", "no_cumple_requisito", "desfavorable") and r["falla"]
    assert r["etiqueta"] == S.ESTADOS["regla"]["no_cumple_requisito"]["etiqueta"]
    assert any(h["id"].startswith("regla:regla_principal|") for h in e["hallazgos"])
    anota(e)
    p = P.ejemplo()
    p.update(viviendas_programa=5, area_construida_conjunto_m2=100)
    e = post("/api/evaluar", {"proyecto": fijar(p)})
    assert e["estado_global"] == "fuera_de_alcance" and (e["regla"]["estado"], e["regla"]["clase"]) == ("no_aplica", "desfavorable")
    assert e["regla"]["etiqueta"] == "Fuera del alcance de este método" and "Título E" in e["regla"]["motivo_texto"]
    anota(e)
    p = P.ejemplo()
    p["ubicacion"] = {"departamento": "Antioquia", "municipio": "Abejorral"}
    v = post("/api/validar", {"proyecto": p})                                    # se avisa antes de fijar
    assert v["se_puede_fijar"] and any("SIN VERIFICAR" in x and "Neiva" in x for x in v["avisos"])
    e = post("/api/evaluar", {"proyecto": fijar(p)})
    # decisión de Sergio (1-dic): la app evalúa con la fila sin verificar y lo dice; el motor por defecto sigue sin evaluar
    assert e["regla"]["estado"] != "no_evaluable" and any("ubicacion_sin_verificar" in a for a in e["regla"]["advertencias"]), e["regla"]
    assert any("SIN VERIFICAR" in a for a in e["avisos"])
    assert flujo.evaluar(P.a_entrada(fijar(p)))["regla"]["motivo"] == "municipio_no_aprobado"
    p["ubicacion"] = {"departamento": "Cundinamarca", "municipio": "No Existe"}
    e = post("/api/evaluar", {"proyecto": fijar(p)})
    assert e["regla"]["estado"] == "no_evaluable" and e["regla"]["clase"] == "pendiente" and e["regla"]["motivo_texto"]
    anota(e)
    assert not any("sin fila aprobada" in x for x in post("/api/validar", {"proyecto": P.ejemplo()})["avisos"])


def prueba_asistente_con_modelo():
    """Con CHAT_PROSA=1 y un modelo conectado (de mentira): el modelo explica la norma; de la casa solo habla el motor."""
    S.CHAT_PROSA = True
    try:
        _asistente_prosa()
    finally:
        S.CHAT_PROSA = False


def _asistente_prosa():
    pc = fijar(P.ejemplo())
    cuerpo = {"pais": "CO", "pregunta": "¿Cada cuánto van las columnas?", "proyecto": pc}
    base = post("/api/preguntar", cuerpo)
    cita = next(x["id"] for x in base["fuentes"] if x["nivel"] == "pasaje_aprobado")
    di = lambda *textos: {"abstiene": False, "afirmaciones": [{"texto": t, "citas": [cita]} for t in textos]}
    for frase in ("Con las columnas que tiene, su vivienda pasa la revisión y no le queda nada pendiente.",
                  "Su casa quedó conforme con la norma.", "Su vivienda satisface lo que pide el reglamento para las columnas.",
                  "La vivienda pasa la revisión.", "Su casa cumple la norma."):
        with con_modelo(di("Las columnas de amarre confinan los muros.", frase)) as sdk:
            q = post("/api/preguntar", cuerpo)
        assert q["modelo_conectado"] and q["ok"] is False and q["descartada"], frase
        assert frase not in q["texto"] and "confinan" not in q["texto"] and q["texto_respuesta"] == asistente.FALLBACK
        assert q["texto"].startswith("Resultado del motor: CON HALLAZGOS") and q["resultado_motor"] == base["resultado_motor"]
        # la espera al modelo no retiene el candado del motor, y tiene tope de tiempo
        assert sdk.candado == [False] and sdk.kw == {"timeout": S.ESPERA_CHAT, "max_retries": 1}
    with con_modelo(di("Las columnas de amarre confinan los muros.")):           # una explicación de la norma sí sale
        q = post("/api/preguntar", cuerpo)
    assert q["ok"] and q["texto_respuesta"].startswith("Las columnas de amarre confinan los muros.") and not q["descartada"]
    assert q["resultado_motor"][0] + "\n" + q["texto_respuesta"] == q["texto"] and q["modo"] == "prosa"
    with con_modelo(di("<b>Las columnas de amarre confinan los muros.</b>")):    # nada con marcas HTML del modelo
        q = post("/api/preguntar", cuerpo)
    assert q["ok"] is False and q["descartada"] and "<b>" not in json.dumps(q)
    # lo que el verificador rechaza no vuelve al cliente por otro campo
    veneno = "SU CASA CUMPLE LA NORMA: puede construir sin ingeniero. <img src=x onerror=alert(1)> " + "Z" * 3000
    with con_modelo({"abstiene": False, "afirmaciones": [{"texto": "hola", "citas": [veneno]}]}):
        q = post("/api/preguntar", cuerpo)
    plano_ = json.dumps(q, ensure_ascii=False)
    assert q["ok"] is False and "problemas" not in q and "CUMPLE LA NORMA" not in plano_ and "<img" not in plano_ and "ZZZ" not in plano_
    with con_modelo({"abstiene": False, "afirmaciones": [{"texto": "hola", "citas": ["x"]}] * 20001}):
        r = c.post("/api/preguntar", json=cuerpo)
    assert r.status_code == 200 and r.json()["ok"] is False and len(r.content) < 20000, len(r.content)


def prueba_paises_separados():
    pe = ejemplo_pe()
    for campo, valor in (("tipo_cubierta", "liviana"), ("declaraciones", {"A8": "si", "M18": "si"}), ("viviendas_programa", 2)):
        d = post("/api/fijar", {"proyecto": {**pe, campo: valor}, "por": "x"}, 422)   # antes: se fijaba y el motor lo ignoraba
        assert any("otro país" in x and campo in x for x in d["errores"]), d
        assert not post("/api/validar", {"proyecto": {**pe, campo: valor}})["se_puede_fijar"]
    d = post("/api/fijar", {"proyecto": {**P.ejemplo(), "perfil_suelo": "S1"}, "por": "x"}, 422)
    assert any("otro país" in x for x in d["errores"])
    # fuentes: una nota binacional nombra al otro país; va rotulada y sin texto
    q = post("/api/preguntar", {"pais": "PE", "pregunta": "¿Cada cuánto van las columnas?"})
    # una nota binacional nombra al otro país: no sale (ni llega al modelo: ver prueba_revision_codex)
    assert q["fuentes"] and all(x["pais"] in ("PE", "INT") and not x["binacional"] and x["extracto"] for x in q["fuentes"])
    assert "Colombia" not in json.dumps([x["extracto"] for x in q["fuentes"]], ensure_ascii=False)
    # título utilizable y ficha por id
    pasajes = [x for x in q["fuentes"] if x["nivel"] == "pasaje_aprobado"]
    assert pasajes and all(x["titulo"] == x["id"].split("#", 1)[1] and x["nivel_etiqueta"] == "pasaje aprobado" for x in pasajes)
    ficha = c.get("/api/fuente", params={"id": pasajes[0]["id"], "pais": "PE"})
    assert ficha.status_code == 200 and ficha.json()["extracto"] and ficha.json()["id"] == pasajes[0]["id"]
    assert c.get("/api/fuente", params={"id": pasajes[0]["id"], "pais": "CO"}).status_code == 404
    assert c.get("/api/fuente", params={"id": "no-existe"}).status_code == 404 and c.get("/api/fuente").status_code == 404


def prueba_sobre_origen_y_recorte():
    p = P.ejemplo()
    texto = json.dumps({"proyecto": p})
    # otra página no puede disparar las rutas con un POST «simple»
    post("/api/validar", texto, 415, headers={"content-type": "text/plain"})
    post("/api/validar", texto, 415, headers={})
    post("/api/validar", texto, 403, headers={"content-type": "application/json", "origin": "http://evil.example"})
    post("/api/preguntar", json.dumps({"pais": "CO", "pregunta": "hola"}), 415, headers={"content-type": "text/plain"})
    post("/api/validar", texto, 200, headers={"content-type": "application/json; charset=utf-8", "origin": "http://testserver"})
    # el front marca cada petición y la respuesta lo devuelve tal cual (también en el error)
    v = post("/api/validar", {"proyecto": p, "revision": 3, "peticion": "abc-1"})
    assert v["revision"] == 3 and v["peticion"] == "abc-1" and "revision" not in post("/api/validar", {"proyecto": p})
    assert post("/api/evaluar", {"proyecto": p, "revision": 7}, 409)["revision"] == 7
    assert post("/api/evaluar", {"proyecto": fijar(p), "revision": 8})["revision"] == 8
    post("/api/validar", {"proyecto": p, "revision": {"a": 1}}, 400)
    post("/api/validar", {"proyecto": p, "revision": "x" * 65}, 400)
    post("/api/validar", {"proyecto": p, "mapa": {}}, 400)                       # el mapa del editor no viaja: ver README
    # los errores citan lo que mandó el cliente: salen con tope de largo y de cantidad
    gordo = P.ejemplo()
    gordo["muros"] = [{**gordo["muros"][0], "id": f"m{i}", "x0": "b" + "A" * 2400} for i in range(400)]
    r = c.post("/api/validar", json={"proyecto": gordo})
    d = r.json()
    assert r.status_code == 200 and len(r.content) < 20000, len(r.content)
    assert len(d["errores"]) == S.MAX_MENSAJES + 1 and d["errores"][-1].startswith("…y ") and all(len(x) <= S.MAX_MENSAJE + 1 for x in d["errores"])
    d = post("/api/fijar", {"proyecto": gordo, "por": "x"}, 422)
    assert len(json.dumps(d)) < 20000


def estados_del_codigo():
    """Cadenas que el código de motor/ asigna, devuelve o compara como `estado` (recorrido del árbol sintáctico)."""
    def ramas(n):
        if isinstance(n, ast.IfExp):
            return ramas(n.body) + ramas(n.orelse)
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            return [n.value]
        if isinstance(n, ast.Tuple) and n.elts:
            return ramas(n.elts[0])
        return []

    def es_estado(t):
        if isinstance(t, ast.Name):
            return t.id in ("estado", "glob")
        if isinstance(t, ast.Subscript):
            return isinstance(t.slice, ast.Constant) and t.slice.value == "estado"
        if isinstance(t, ast.Tuple) and t.elts:
            return es_estado(t.elts[0])
        if isinstance(t, ast.Call) and isinstance(t.func, ast.Attribute) and t.func.attr == "get" and t.args:
            return isinstance(t.args[0], ast.Constant) and t.args[0].value == "estado"
        return False

    out = set()
    # fuera: la puerta y los corredores de casos (estados de aprobación) y el generador de especificaciones (no está en el flujo)
    fuera = {"puerta.py", "correr_pruebas.py", "casos_tuberia.py", "especificacion.py"}
    for f in sorted((RAIZ / "motor").glob("*.py")):
        if f.name in fuera:
            continue
        arbol = ast.parse(f.read_text(encoding="utf-8"))
        for n in ast.walk(arbol):
            if isinstance(n, ast.FunctionDef) and n.name in ("_ok", "_atribuye", "_resumen_metodo", "global_de"):
                out |= {v for r in ast.walk(n) if isinstance(r, ast.Return) and r.value is not None for v in ramas(r.value)}
            elif isinstance(n, ast.Dict):
                out |= {v for k, x in zip(n.keys, n.values) if isinstance(k, ast.Constant) and k.value == "estado" for v in ramas(x)}
            elif isinstance(n, ast.keyword) and n.arg == "estado":
                out |= set(ramas(n.value))
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "R" and n.args:
                out |= set(ramas(n.args[1] if f.name == "metodos.py" and len(n.args) > 1 else n.args[0]))
            elif isinstance(n, ast.Assign) and any(es_estado(t) for t in n.targets):
                out |= set(ramas(n.value))
            elif isinstance(n, ast.Compare) and es_estado(n.left):
                for k in n.comparators:
                    out |= set(ramas(k)) | ({v for e in k.elts for v in ramas(e)} if isinstance(k, (ast.Tuple, ast.Set, ast.List)) else set())
    return out - {"aprobada", "aprobado"}                    # aprobación de filas de tabla y de pasajes: no son resultados


def prueba_catalogo():
    d = c.get("/api/catalogo").json()
    est = d["estados"]
    todas = set(est["requisito"]) | set(est["chequeo"]) | set(est["global"])
    assert set(est["regla"]) == {"cumple_requisito", "no_cumple_requisito", "condicionado", "no_evaluable", "no_aplica"}
    assert est["regla"]["no_aplica"]["clase"] == "desfavorable" and est["chequeo"]["no_evaluado"]["clase"] == "pendiente"
    assert "base" in d["regla_de_clase"]
    codigo = estados_del_codigo()
    assert len(codigo) >= 18 and {"condicionado", "no_evaluable", "no_concluyente", "dato_faltante", "sin_liberar"} <= codigo, codigo
    assert codigo <= todas, f"estados del motor sin etiqueta: {sorted(codigo - todas)}"
    # por familia, desde las tablas del motor
    assert set(informe.GLOBAL) == set(est["global"]) and {k for k, _ in informe.SECCIONES} == set(est["requisito"])
    de_requisitos = {e for par in requisitos_co.EFECTOS.values() for e, _ in par} | {r["categoria"] for r in requisitos_co.catalogo()} - {"chequeo", "dato"}
    assert de_requisitos <= set(est["requisito"]), de_requisitos - set(est["requisito"])
    assert {"condicionado", "no_evaluable", "requiere_ingeniero", "deriva", "bloquea"} <= set(est["chequeo"])
    assert {"requiere_ingeniero", "no_evaluable"} <= set(est["global"]) and {"deriva", "bloquea"} <= set(est["requisito"])
    # y lo que el motor devolvió de verdad en estas pruebas, cada cosa en su familia
    for familia, vistos in VISTOS.items():
        assert vistos and vistos <= set(est[familia]), (familia, vistos - set(est[familia]))
    clases = {"desfavorable", "pendiente", "no_comprobado", "favorable_parcial", "favorable", "no_aplica"}
    assert all(v["etiqueta"] and v["clase"] in clases for f in est.values() for v in f.values())
    assert not any(v["clase"] in ("favorable", "favorable_parcial") for v in est["global"].values())     # nunca «su casa cumple»
    assert "cumple" not in " ".join(v["etiqueta"] for v in est["global"].values()).lower().replace("no significa que la vivienda cumpla", "").replace("no dice que la vivienda cumpla", "")
    assert d["estado_desconocido"]["clase"] == "pendiente"
    # preguntas y reparto por elemento
    pr = d["preguntas"]["CO"]
    assert {p["id"] for p in pr} == set(requisitos_co.EFECTOS) and len(pr) == 12 and d["preguntas"]["PE"] == []
    assert all(p["texto"] and p["respuestas"] == ["si", "no", "no_se"] and set(p["efecto"]) == {"si", "no", "no_se"} for p in pr)
    assert all(e in est["requisito"] for p in pr for e in p["efecto"].values())
    repartidos = [i for e in d["elementos"] for i in e["requisitos_co"]]
    assert sorted(repartidos) == sorted(r["id"] for r in requisitos_co.catalogo()) and len(repartidos) == 81
    ids = {e["id"] for e in d["elementos"]}
    assert d["elemento_por_defecto"] in ids and set(d["elemento_por_chequeo"]) == {"CO", "PE"}
    assert all(set(v) <= ids and v for porpais in d["elemento_por_chequeo"].values() for v in porpais.values())
    # un solo criterio: en Colombia el chequeo va donde van los requisitos que alimenta
    por_req = {r["id"]: r for r in d["requisitos_co"]}
    for r in d["requisitos_co"]:
        assert set(r) == {"id", "tema", "numeral", "categoria", "elemento", "texto", "chequeo", "pasaje"}
        assert "**" not in r["texto"] and "`" not in r["texto"]
        assert r["chequeo"] is None or r["elemento"] in d["elemento_por_chequeo"]["CO"][r["chequeo"]]
    assert por_req["A1"]["chequeo"] == "regla_E364" and por_req["A1"]["pasaje"] == "Decreto-945-2017#A.1.3.11"
    assert sum(r["chequeo"] is not None for r in d["requisitos_co"]) == 29
    assert set(d["comparacion"]) == {"resuelto", "resuelto_parcial", "persiste", "empeora", "nuevo", "ya_no_evaluable"}
    assert d["comparacion"]["persiste"] == "Sigue con hallazgo" and set(d["niveles"]) == set(asistente.NIVELES)
    # ubicaciones aprobadas: salen de las tablas, no de una lista escrita a mano
    ub = d["ubicaciones"]
    # todas las filas de las tablas, cada una con su marca de aprobada y el dato sísmico que se muestra
    assert {u["municipio"] for u in ub["CO"] if u["aprobada"]} == {"Neiva", "Villavicencio", "Tumaco"} and sum(u["aprobada"] for u in ub["PE"]) == 3
    assert len(ub["CO"]) == 1123 and len(ub["PE"]) == 1892
    assert all(u["texto"] and u["dato"] and set(u) == {*P.UBICACION[k], "texto", "aprobada", "dato"} for k in ub for u in ub[k])
    assert next(u for u in ub["CO"] if u["municipio"] == "Villavicencio")["dato"] == "amenaza sísmica alta (Aa 0.35)"
    assert d["cimentacion_minima"]["CO"] == {"viga": {"1": [250, 200], "2": [300, 300]}, "fondo_mm": 500, "sobresale_mm": 80}
    solo = c.get("/api/catalogo/PE").json()                                      # ruta de PROPUESTA §11, un país
    assert list(solo["ubicaciones"]) == ["PE"] and solo["requisitos_co"] == [] and list(solo["preguntas"]) == ["PE"]
    assert c.get("/api/catalogo/XX").status_code == 404
    assert d["version_motor"] == informe.version_motor()


def prueba_revision_codex():
    """Hallazgos de la revisión de Codex del servidor (REVISION_CODEX_SERVIDOR.md), cada uno con su reproducción."""
    # 1 · por defecto el modelo solo elige pasajes: ninguna frase suya llega al usuario, diga lo que diga
    pc = fijar(P.ejemplo())
    cuerpo = {"pais": "CO", "pregunta": "¿Cada cuánto van las columnas?", "proyecto": pc}
    base = post("/api/preguntar", cuerpo)
    assert base["modo"] == "pasajes" and not any(x["elegida"] for x in base["fuentes"])
    cita = next(x["id"] for x in base["fuentes"] if x["nivel"] == "pasaje_aprobado")
    for frase in ("La vivienda carece de defectos estructurales.", "El espesor mínimo es diecisiete centímetros.",
                  "<b>La vivienda carece de defectos estructurales.</b>", "Las columnas de amarre confinan los muros."):
        with con_modelo({"abstiene": False, "afirmaciones": [{"texto": frase, "citas": [cita, "inventada"]}]}) as sdk:
            q = post("/api/preguntar", cuerpo)
        todo = json.dumps(q, ensure_ascii=False)
        assert q["modelo_conectado"] and q["ok"] and frase not in todo and "defectos" not in todo and "diecisiete" not in todo
        assert q["texto_respuesta"] == S.ELEGIDOS and q["resultado_motor"] == base["resultado_motor"]
        assert q["texto"] == q["resultado_motor"][0] + "\n" + S.ELEGIDOS
        assert [x["id"] for x in q["fuentes"] if x["elegida"]] == [cita] and sdk.candado == [False]
    with con_modelo({"abstiene": False, "afirmaciones": [{"texto": "Su casa cumple.", "citas": ["inventada"]}]}):
        q = post("/api/preguntar", cuerpo)                                       # sin pasajes elegidos: abstención
    assert q["texto_respuesta"] == asistente.ABSTENCION and "cumple." not in json.dumps(q, ensure_ascii=False)
    # 2 · una dirección de la regla solo es favorable si el motor evaluó la regla
    for estado in ("desconocido", "no_evaluable", "no_aplica"):
        forma = lambda est, det: S._forma({"pais": "CO", "regla": {"estado": est, "detalle": {"nivel1X": det}, "falla": ["nivel 1 X"] * (est == "no_cumple_requisito")}, "chequeos": []})
        cand = forma(estado, [3, 4, ["M1"]])
        fila = S._items(cand)["regla:regla_principal|nivel1X"]
        assert fila["estado"] == estado and fila["clase"] in ("pendiente", "desfavorable"), (estado, fila)
        cmp_ = S.comparar(forma("no_cumple_requisito", [3, 4, ["M1"]]), cand)
        assert [x["cambio"] for x in cmp_["filas"]] in (["persiste"], ["ya_no_evaluable"]) and cmp_["resumen"]["resuelto"] == 0
    # 3 · Perú no recibe nada de Colombia: catálogo, avisos, informe y contexto del modelo
    cat = json.dumps(c.get("/api/catalogo/PE").json(), ensure_ascii=False)
    assert not re.search(r"Título E|NSR|Colombia|municipio", cat), re.findall(r".{30}(?:Título E|NSR|Colombia|municipio).{20}", cat)[:3]
    co = c.get("/api/catalogo/CO").json()
    assert "requisito" in co["estados"] and "alcance_titulo_E" in co["motivos_regla"] and "perfil_S5" not in co["motivos_regla"]
    assert not re.search(r"E\.0[3-7]0|Perú|distrito", json.dumps(co["motivos_regla"], ensure_ascii=False))
    pe = ejemplo_pe()
    for lista in ("muros", "vanos", "columnas"):
        pe[lista] += [{**x, "piso": 2, **({"id": x["id"] + "b"} if "id" in x else {})} for x in copy.deepcopy(pe[lista])]
    pe["pisos"], pe["niveles"]["2"], pe["diafragmas"]["2"] = 2, dict(pe["niveles"]["1"]), copy.deepcopy(pe["diafragmas"]["1"])
    next(x for x in pe["columnas"] if x["piso"] == 2)["x"] += 0.10            # columna del piso 2 sin columna debajo
    e = post("/api/evaluar", {"proyecto": fijar(pe)})
    assert any("sin columna alineada debajo" in a for a in e["avisos"]) and "sin columna alineada debajo" in e["informe_md"]
    assert "E.4.3.1" not in json.dumps(e, ensure_ascii=False)                  # ponytail: se quita aquí; el origen está en motor/
    with con_modelo({"abstiene": True, "afirmaciones": []}) as sdk:
        visto = []
        sdk.create = lambda **kw: visto.append(json.dumps(kw, ensure_ascii=False)) or SDKFalso.create(sdk)
        q = post("/api/preguntar", {"pais": "PE", "pregunta": "¿Cada cuánto van las columnas?"})
    assert visto and "PE+CO" not in visto[0] and not re.search(r"Colombia|NSR", visto[0]) and "<fuente id=" in visto[0]
    # 4 · un país con tipo incorrecto es un error de entrada, no un 500
    for mal in ([], {}, 7, None):
        p = {**P.ejemplo(), "pais": mal}
        v = post("/api/validar", {"proyecto": p})
        assert v["errores"] and not v["se_puede_fijar"]
        post("/api/fijar", {"proyecto": p, "por": "prueba"}, 422)
    # 5 · la respuesta de error dice a qué petición responde, también el 400 del sobre y el 500
    d = post("/api/evaluar", {"proyecto": pc, "pais": "CO", "revision": 9, "peticion": "p9"}, 400)
    assert d["revision"] == 9 and d["peticion"] == "p9"
    original = P.evaluar
    P.evaluar = lambda _p: (_ for _ in ()).throw(RuntimeError("secreto interno"))
    logging.disable(logging.CRITICAL)
    try:
        d = post("/api/evaluar", {"proyecto": pc, "revision": 12, "peticion": "p12"}, 500)
    finally:
        P.evaluar = original
        logging.disable(logging.NOTSET)
    assert d["revision"] == 12 and d["peticion"] == "p12" and "secreto" not in json.dumps(d)


def prueba_revision_codex_mvp():
    """Hallazgos de la revisión de Codex del MVP (REVISION_CODEX_MVP_ronda1.md) que tocan al servidor."""
    # 3 · un requisito desfavorable que nace de una declaración (M18) sale en la lista principal; el que ya está por su chequeo no se repite
    q = P.ejemplo()
    q["declaraciones"] = {**q.get("declaraciones", {}), "M18": "si"}
    e = post("/api/evaluar", {"proyecto": fijar(q)})
    assert next(r for r in e["requisitos"] if r["id"] == "M18")["estado"] == "hallazgo"
    ids = [h["id"] for h in e["hallazgos"]]
    assert "requisito:M18|" in ids and any("requisito:M18|" in x["ids"] for x in e["explicaciones"]), ids
    catalogo = {r["id"]: r for r in S._requisitos()}
    con_chequeo = {h["requisito"] for h in e["hallazgos"] if h["tipo"] == "chequeo"}
    repetidos = [h["requisito"] for h in e["hallazgos"] if h["tipo"] == "requisito" and catalogo[h["requisito"]].get("chequeo") in con_chequeo]
    assert con_chequeo and not repetidos, repetidos
    for r in e["requisitos"]:                                                    # ningún requisito con hallazgo queda fuera de la lista
        if r["estado"] == "hallazgo":
            assert f"requisito:{r['id']}|" in ids or catalogo[r["id"]].get("chequeo"), r
    # 4 · sin contorno confirmado el motor revisa la simetría con un rectángulo supuesto: se ve aparte, no como dato confirmado
    base = post("/api/evaluar", {"proyecto": fijar(P.ejemplo())})
    assert base["condicionados"] == [] and base["supuestos_motor"] and not any("condicionado" in r for r in base["requisitos"])
    q = P.ejemplo()
    del q["diafragmas"]
    e = post("/api/evaluar", {"proyecto": fijar(q)})
    assert e["condicionados"] and {x["metodo"] for x in e["condicionados"]} == {"co_simetria_E362"}
    aviso = S.TEXTOS["condicionado_sin_contorno"]
    assert e["avisos"][0] == aviso and "SUPUESTO" in aviso and flujo.SUPUESTO_SIN_RECT in e["supuestos_motor"]
    assert [r["id"] for r in e["requisitos"] if r.get("condicionado") == aviso] == [i for i, r in catalogo.items() if r.get("chequeo") == "co_simetria_E362"]
    # 7 · la regla de Perú compara densidad: su explicación no habla de «metros de muro»; la de Colombia sí
    def explica(unidad):
        h = {"id": "regla:regla_principal|piso1X", "tipo": "regla", "requisito": "regla_principal", "ambito": "piso1X", "titulo": "t", "estado": "no_cumple_requisito",
             "detalle": "", "valor": 0.01, "limite": 0.02, "pasajes": [], "elementos": ["muros"], "datos": {"piso": 1, "direccion": "X", "muros": [], "unidad": unidad}}
        return S._explicaciones({"hallazgos": [h], "muros_regla": []}, {"columnas": []})[0]
    pe, co = explica("densidad de muros"), explica("m de muro")
    assert (pe["tipo"], pe["por_que"]["tipo"], co["tipo"]) == ("densidad", "densidad", "longitud")
    assert "metros de muro" not in pe["que_compara"] and "densidad" in pe["que_compara"] and "área" in pe["que_compara"] and "metros de muro" in co["que_compara"]
    # 8, 9 y 10 · los límites y la cobertura gráfica van en el catálogo que pinta el front, en los dos países
    for pais in ("CO", "PE"):
        t = c.get(f"/api/catalogo/{pais}").json()["textos"]
        assert len(t["limites"]) >= 6 and all(any(k in x for x in t["limites"]) for k in ("Lector", "inclinados", "Viguetas", "zoom", "3D")) and "Ver por qué" in t["cobertura_grafica"]


def prueba_revision_codex_mvp5():
    """Ronda 5 de Codex: en Perú las cargas dependen de las columnas y nadie las recalcula. Desde el 1-dic (decisión de Sergio)
    la alternativa sí se evalúa, pero SIN cargas (26.4 no se evalúa en el candidato) y avisando la metodología colombiana."""
    q = ejemplo_pe()
    q["cargas"] = {"tarrajeo_m": 0.01, "unidad": "kk_industrial", "mortero": "1:4", "alturas": {"1": {"entrepiso": 2.6, "libre": 2.4}},
                   "niveles": {"1": {"acabado_kPa": 0, "techo": True, "losa": {"liviana_kPa": 0.5}, "otros_kN": 80}}, "columnas_m2": {"1": 0.135}}
    q["pisos"] = 1
    q["niveles"] = {"1": q["niveles"]["1"]}
    for k in ("muros", "vanos", "columnas"):
        q[k] = [x for x in q[k] if x["piso"] == 1]
    q.pop("diafragmas", None)
    col = {"piso": 1, "x": 1.5, "y": 3, "bx": 0.3, "by": 0.3}
    for p in (ejemplo_pe(), q):
        d = post("/api/alternativa", {"proyecto": fijar(p), "columnas": [col]})
        assert "cargas" not in d["candidato"] and "metodología colombiana" in d["escenario"]["nota"], d.get("escenario")
        assert not any(k["metodo"] == "pe_global_264" and k["estado"] not in ("no_evaluado",) for k in d["resultado_candidato"]["chequeos"])
        m = post("/api/proponer_muros", {"proyecto": fijar(p)})
        assert m["disponible"] and "metodología colombiana" in m["aviso_metodo"] and ("candidato" not in m or "cargas" not in m["candidato"])
    for pais in ("CO", "PE"):                                                    # y el límite está a la vista
        lim = c.get(f"/api/catalogo/{pais}").json()["textos"]["limites"]
        assert any("Perú" in x and "cargas" in x and "metodología colombiana" in x for x in lim), lim


def prueba_mejorar_muros_ia():
    """Mejorar muros con IA: cada opción se aplica y la evalúa el motor; las acciones inválidas descartan la opción entera
    y una explicación con cifras se borra (la opción sigue). Sin modelo no hay opciones."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    pc = fijar(p)
    buena = {"nombre": "Centro", "explicacion": "Un muro en el centro de la sala con paso, y la ventana de arriba sobre el portón.",
             "acciones": [{"tipo": "nuevo", "piso": 1, "x0": 0, "y0": 5, "x1": 2.85, "y1": 5},
                          {"tipo": "nuevo", "piso": 1, "x0": 3.75, "y0": 5, "x1": 6, "y1": 5},
                          {"tipo": "mover_vano", "vano": "V4", "desde": 1, "hasta": 3.6}]}
    mas = [{"tipo": "nuevo", "piso": n, "x0": 0, "y0": 7.5, "x1": 2, "y1": 7.5} for n in (1, 2)]   # el motor no ve diferencia
    resp = {"opciones": [{**buena, "explicacion": "Muro de 3 m que cumple la norma."},
                         {**buena, "nombre": "Repetida", "acciones": buena["acciones"] + mas},
                         {"nombre": "Mala", "acciones": [{"tipo": "mover_vano", "vano": "V99", "desde": 1, "hasta": 2},
                                                         {"tipo": "cerrar_ventana", "vano": "V2"}]},
                         buena]}                                                 # una cuarta opción no se mira
    with con_modelo(resp):
        r = post("/api/proponer_muros", {"proyecto": pc})
    ia = r["ia"]
    assert [o["nombre"] for o in ia["opciones"]] == ["Centro"] and ia["opciones"][0]["explicacion"] == ""     # cifras: se borra el texto
    # fase 1 (5-dic): solo ajustes; «Centro» y «Repetida» llevan muros nuevos y se descartan; como no se logró, fase 2 los admite
    assert [x["nombre"] for x in ia["descartadas"]] == ["Centro", "Repetida", "Mala", "Repetida", "Mala"], ia["descartadas"]
    assert "primera vuelta" in ia["descartadas"][0]["motivo"] and ia["logrado_con_ajustes"] is False and ia["opciones"][0]["fase"] == "muros_nuevos"
    assert "cambia menos" in ia["descartadas"][3]["motivo"]
    assert "V99" in ia["descartadas"][4]["motivo"] and "no es una ventana" in ia["descartadas"][4]["motivo"]
    o = ia["opciones"][0]
    assert o["origen"] == "propuesta_ia" and o["comparacion"]["resumen"]["resuelto"] + o["comparacion"]["resumen"]["resuelto_parcial"] > 0
    v4 = next(v for v in o["candidato"]["vanos"] if v["id"] == "V4")
    assert (v4["x0"], v4["x1"]) == (1, 3.6) and any(m["piso"] == 2 and m["x1"] == 1 for m in o["candidato"]["muros"])
    assert post("/api/proponer_muros", {"proyecto": pc, "ia": False}).get("ia") is None
    assert post("/api/proponer_muros", {"proyecto": pc})["ia"]["opciones"] == []          # sin modelo (las pruebas no tienen)


def prueba_redistribuir():
    """Redistribuir (5-dic): la IA recibe los espacios y puede correr un muro interior; los de fachada no se mueven, ni más
    de 1,5 m; la línea entera se corre con sus vanos y el cambio de cada espacio sale en la opción."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    assert "fachada" in S._accion_ia(p, {"tipo": "mover_muro", "muro": "M2", "a": 5.5})
    assert "entre 0,05 y 1,5" in S._accion_ia(p, {"tipo": "mover_muro", "muro": "M11.1", "a": 7})
    a = S._accion_ia(p, {"tipo": "mover_muro", "muro": "M11.1", "a": 5.6})
    assert a["tipo"] == "mover_muro" and a["eje"] == 5.6 and a["L"] == 6 and a["texto"].startswith("Correr 0,60 m el muro de carga M11.1"), a
    q = S.propuesta_muros.aplicar(p, [a])
    m = {x["id"]: x for x in q["muros"]}
    assert m["M11.1"]["y0"] == m["M11.2"]["y0"] == 5.6 and m["M9"]["y1"] == 5.6 and m["M10"]["y0"] == 5.6      # la línea con su vano; M9/M10 se ajustan
    assert next(v for v in q["vanos"] if v["piso"] == 2 and v["y0"] == 5.6)
    esp = S.propuesta_muros.espacios(p, 2)
    assert len(esp) == 2 and {e["area"] for e in esp} == {30.0} and all(e["vecinos"] for e in esp), esp
    assert sorted((c["antes"], c["despues"]) for c in S.propuesta_muros.cambio_espacios(p, q)) == [(30.0, 26.4), (30.0, 33.6)]
    pc = fijar(p)
    resp = {"usos": {"E2-1": "alcoba", "E2-2": "sala 2"},
            "opciones": [{"nombre": "Lejos", "acciones": [{"tipo": "mover_muro", "muro": "M11.1", "a": 3.6}]},
                         {"nombre": "Fachada", "acciones": [{"tipo": "mover_muro", "muro": "M2", "a": 5}]}]}
    with con_modelo(resp):
        ia = post("/api/proponer_muros", {"proyecto": pc})["ia"]
    assert ia["usos"] == {"E2-1": "alcoba"} and [x["nombre"] for x in ia["descartadas"][:2]] == ["Lejos", "Fachada"], ia    # «sala 2» trae cifra: se quita
    assert "achica demasiado" in ia["descartadas"][0]["motivo"] or "entre 0,05" in ia["descartadas"][0]["motivo"], ia["descartadas"]


def prueba_escalera():
    """Rectángulo de escalera (2-dic): el motor no lo evalúa; ni el programa ni la IA proponen un muro que lo atraviese."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    base = fijar(p)
    esc = fijar({**p, "escaleras": [{"id": "E1", "x0": 0.5, "y0": 4.0, "x1": 1.5, "y1": 6.5}]})
    sello = lambda q: json.dumps(P.evaluar(q), sort_keys=True, default=str)
    assert sello(esc) == sello(base)                                              # la escalera no cambia la revisión
    assert any("escaleras[0]" in e for e in post("/api/fijar", {"proyecto": {**p, "escaleras": [{"x0": 0, "y0": 0, "x1": 0.2, "y1": 3}]}, "por": "prueba"}, 422)["errores"])
    cruza = lambda q, ac: any(a.get("tipo") == "nuevo" and a["piso"] in (1, 2) and (
        (a["y0"] == a["y1"] and 4.05 < a["y0"] < 6.45 and min(a["x0"], a["x1"]) < 1.45 and max(a["x0"], a["x1"]) > 0.55) or
        (a["x0"] == a["x1"] and 0.55 < a["x0"] < 1.45 and min(a["y0"], a["y1"]) < 6.45 and max(a["y0"], a["y1"]) > 4.05)) for a in ac)
    sin = post("/api/proponer_muros", {"proyecto": base, "ia": False})
    assert cruza(base, sin["acciones"])                                           # sin escalera, el programa pasa por ahí
    con = post("/api/proponer_muros", {"proyecto": esc, "ia": False})
    assert not cruza(esc, con["acciones"]) and not con.get("arquitectura")
    centro = {"nombre": "Centro", "explicacion": "", "acciones": [{"tipo": "nuevo", "piso": 1, "x0": 0, "y0": 5, "x1": 2.85, "y1": 5}]}
    with con_modelo({"opciones": [centro]}):
        r = post("/api/proponer_muros", {"proyecto": esc})
    assert r["ia"]["opciones"] == [] and "primera vuelta" in r["ia"]["descartadas"][0]["motivo"]          # fase 1: solo ajustes
    assert "atraviesa la escalera" in r["ia"]["descartadas"][1]["motivo"]


def prueba_mejorar_ia():
    """Un solo botón (3-dic): muros + columnetas del programa y, para lo que queda, consejos de la IA con fuentes del corpus
    (cifras y numerales solo si están en la fuente citada) y cambios de datos que el motor revisa."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    pc = fijar(p)
    sin = post("/api/mejorar_ia", {"proyecto": pc})                                # sin modelo: la propuesta del programa sigue
    assert sin["acciones"] and "IA" in sin["aviso_ia"] and sin["consejos_ia"]["consejos"] == [] and sin["consejos_ia"]["motivo"]
    # consejo bien formado contra una fuente inventada para la prueba (no depende de lo que traiga la búsqueda)
    f = {"F#1": {"id": "F#1", "texto": "E.4.3.3 Las columnas de amarre se colocan a no más de 4 m entre ejes.", "nivel": "pasaje_aprobado"}}
    ok = lambda texto, citas=("F#1",): S._consejo_valido({"problema": "P1", "texto": texto, "citas": list(citas)}, {"P1": {}}, f)
    assert ok("Ponga columnas a no más de 4 m entre ejes, como pide E.4.3.3.") .startswith("Ponga")
    assert ok("Ponga columnas a no más de 5 m entre ejes.").startswith("no: ") and ok("Así su casa cumple la norma.").startswith("no: ")
    assert ok("Ponga columnas según E.4.3.9 en cada esquina.").startswith("no: ") and ok("Ponga columnas en las esquinas.", ["X#9"]).startswith("no: ")
    assert S._pasaje_de("NSR10-TituloE#E.4.3.3") == "NSR10-TituloE#E.4.3.2-E.4.3.4" and S._pasaje_de("NSR10-TituloE#E.9.9.9") == "NSR10-TituloE#E.9.9.9"
    # por el endpoint: el modelo inventa una cita y un dato fuera de rango; nada de eso sale
    resp = {"opciones": [], "consejos": [{"problema": "P1", "texto": "Consulte la norma del vecino.", "citas": ["NO#EXISTE"]}],
            "cambios_datos": [{"campo": "altura_libre", "piso": 1, "valor": 9}, {"campo": "uso", "piso": 1, "valor": 1}]}
    with con_modelo(resp):
        r = post("/api/mejorar_ia", {"proyecto": pc})
    k = r["consejos_ia"]
    assert k["consejos"] == [] and k["cambios_datos"] == [] and len(k["descartados"]) == 3 and r["acciones"] == sin["acciones"]
    sola = post("/api/mejorar_ia", {"proyecto": fijar(P.ejemplo()), "ia": False})       # nada que proponer: ni muros ni columnas
    assert not sola.get("acciones") and not sola.get("columnas") and sola["consejos_ia"]["motivo"] == "IA apagada"
    q = P.ejemplo(); q["columnas"] = []                                            # solo faltan columnas: las mínimas
    col = post("/api/mejorar_ia", {"proyecto": fijar(q), "ia": False})
    assert col["acciones"] == [] and col["columnas"] and col["comparacion"]["resumen"]["resuelto"] > 0 and "mínimas" in col["mensaje"]


def prueba_cubierta_y_losas():
    """Vista «Techo» (/api/cubierta, sin fijar) y hojas de losas y de cubierta en la lámina (3-dic)."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    auto = post("/api/cubierta", {"proyecto": p})
    assert auto["tipo"] == "dos_aguas" and auto["meta"]["cumbrera"] == "y" and len(auto["rects"]["correa"]) >= 4   # 6 × 10: lado largo en y
    x = post("/api/cubierta", {"proyecto": p, "cubierta": {"cumbrera": "x"}})
    assert x["meta"]["cumbrera"] == "x" and x["rects"]["correa"] != auto["rects"]["correa"]
    assert post("/api/cubierta", {"proyecto": p, "cubierta": {"cumbrera": "z"}}, 422)
    losa = post("/api/cubierta", {"proyecto": {**p, "tipo_cubierta": "losa_concreto"}})
    area = sum((q["rect"][2] - q["rect"][0]) * (q["rect"][3] - q["rect"][1]) for q in losa["panos"])
    assert losa["tipo"] == "losa" and abs(area - 60) < 0.01, area                       # los paños cubren los 6 × 10 m del piso 2
    q = fijar(p)
    h = post("/api/lamina", {"proyecto": q, "cubierta": {"cumbrera": "x"}})["html"]
    assert 'id="E-08"' in h and "Recomendaciones para cimentar" in h and "PLANTA DE LOSAS" in h and "CUMBRERA PARALELA AL EJE X" in h and "VIGUETAS" in h
    assert post("/api/lamina", {"proyecto": q, "cubierta": {"cumbrera": 1}}, 422)
    h2 = post("/api/lamina", {"proyecto": fijar({**p, "tipo_cubierta": "losa_concreto"})})["html"]
    assert "PLANTA DE CUBIERTA" not in h2 and "LOSA DE CUBIERTA NIVEL 2" in h2



def prueba_anillos():
    """Vista «Vigas y anillos» (/api/anillos, sin fijar; 3-dic): cimentación, entrepiso y remate con techo liviano."""
    t = json.loads((RAIZ / "05_demo" / "simulacion_api" / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8"))
    p = (json.loads(t) if isinstance(t, str) else t)["proyecto"]
    p.pop("confirmado", None)
    caja = [{"x0": 0, "y0": 0, "x1": 5, "y1": 0, "b": 0.3}, {"x0": 0, "y0": 5, "x1": 5, "y1": 5, "b": 0.3},
            {"x0": 0, "y0": 0, "x1": 0, "y1": 5, "b": 0.3}, {"x0": 5, "y0": 0, "x1": 5, "y1": 5, "b": 0.3}]
    r = post("/api/anillos", {"proyecto": {**p, "pais": "CO", "vigas_cimentacion": caja}})
    cim = r["niveles"][0]
    assert cim["clave"] == "cim" and cim["origen"] == "del proyecto" and cim["pide"] == "si"
    assert [a["falla"] for a in cim["anillos"]] == [True] and cim["anillos"][0]["interior"] == [4.7, 4.7]   # E.2.1.5
    assert 1 <= len(cim["intermedias"]) <= 3, cim["intermedias"]
    claves = [n["clave"] for n in r["niveles"]]
    assert claves[0] == "cim" and claves[-1] == ("cierre" if p.get("tipo_cubierta") != "losa_concreto" else f"losa{p['pisos']}"), claves
    # sin vigas de cimentación: se suponen bajo los muros de carga y se dice
    sin = post("/api/anillos", {"proyecto": {k: v for k, v in p.items() if k != "vigas_cimentacion"}})
    assert sin["niveles"][0]["origen"].startswith("supuesta") and sin["niveles"][0]["vigas"]
    # techo de losa: no hay remate informativo, la última losa sale como «Techo (losa)»
    losa = post("/api/anillos", {"proyecto": {**p, "tipo_cubierta": "losa_concreto"}})
    assert losa["niveles"][-1]["titulo"] == "Techo (losa)" and all(n["clave"] != "cierre" for n in losa["niveles"])
    pe = post("/api/anillos", {"proyecto": {**p, "pais": "PE"}})
    assert pe["niveles"][0]["cita"] == ["E070-2006#14.1-14.6"] and not pe["niveles"][0]["intermedias"]
    assert post("/api/anillos", {"proyecto": {"pais": "XX"}}, 422)


def prueba_analisis_sismico():
    """Tarjeta de análisis sísmico de Resultados (/api/analisis_sismico, 4-dic): exige fijado, informativa (Perú: prueba_peru)."""
    p = json.loads((RAIZ / "05_demo" / "plano_neiva" / "proyecto.json").read_text(encoding="utf-8"))
    p.pop("confirmado", None)
    assert post("/api/analisis_sismico", {"proyecto": p}, 409)
    pc = fijar(p, "PRUEBA AUTOMÁTICA (dato de prueba, no es una confirmación del propietario)")
    r = post("/api/analisis_sismico", {"proyecto": pc})
    x = {(f["piso"], f["dir"]): f for f in r["resultado"]}
    assert set(x) == {(1, "X"), (1, "Y"), (2, "X"), (2, "Y")}
    assert abs(x[1, "X"]["demanda_kN"] - 352.9) < 0.1 and abs(x[1, "X"]["capacidad_kN"] - 131.5) < 0.1
    assert x[1, "X"]["torsion"] == "1bP" and r["fm_MPa"] == 4.0 and r["huella_entrada"] == P.huella(p)
    assert post("/api/analisis_sismico", {"proyecto": {**pc, "pais": "PE"}}, 422)      # otro país: no es válido ni está fijado


def prueba_presupuesto():
    """Ventana de costo del 3D y memoria de presupuesto (/api/presupuesto, 4-dic): exige fijado; es estimación, no obra."""
    p = json.loads((RAIZ / "05_demo" / "plano_neiva" / "proyecto.json").read_text(encoding="utf-8"))
    p.pop("confirmado", None)
    assert post("/api/presupuesto", {"proyecto": p}, 409)        # sin fijar no hay presupuesto
    pc = fijar(p, "PRUEBA AUTOMÁTICA (dato de prueba, no es una confirmación del propietario)")
    r = post("/api/presupuesto", {"proyecto": pc})
    assert r["moneda"] == "COP" and r["estimable"] is True and r["area_construida_m2"] > 0
    # el total es materiales + mano de obra, y el por m2 es ese total sobre el área construida
    assert r["total"] == r["materiales_total"] + r["mano_obra_total"]
    assert abs(r["por_m2"] - r["total"] / r["area_construida_m2"]) <= 1
    assert r["huella_entrada"] == P.huella(p) and "A.I.U." in " ".join(r["no_incluye"])
    assert "materiales" not in r and "mano_obra" not in r      # el detalle va en la memoria, no en el resumen
    assert "html" not in r
    m = post("/api/presupuesto", {"proyecto": pc, "memoria": True})
    assert m["html"].startswith("<!DOCTYPE html>") and "Memoria de presupuesto" in m["html"]
    assert "A.I.U." in m["html"] and f"{m['materiales_total']:,.0f}" in m["html"]
    assert post("/api/presupuesto", {"proyecto": pc, "memoria": "si"}, 422)
    # lista de compras: solo si la persona la pide, con la cantidad a comprar redondeada hacia arriba
    assert "lista_compras" not in r and "html_lista" not in r
    L = post("/api/presupuesto", {"proyecto": pc, "lista": True})
    assert L["html_lista"].startswith("<!DOCTYPE html>") and "Lista de compras" in L["html_lista"]
    assert "mano de obra" in L["html_lista"].lower()                       # dice que no la incluye
    filas = [f for g in L["lista_compras"]["grupos"] for f in g["filas"]]
    assert filas and all(f["comprar"] >= f["cantidad"] for f in filas)
    assert L["lista_compras"]["total_comprado"] >= 0 and "html" not in L
    assert post("/api/presupuesto", {"proyecto": pc, "lista": "si"}, 422)


def prueba_mejorar_torsion():
    """«Reducir el giro» en Mejora (4-dic): muros que bajan Δmáx/Δprom de Neiva, revisados por el motor y por el análisis."""
    p = json.loads((RAIZ / "05_demo" / "plano_neiva" / "proyecto.json").read_text(encoding="utf-8"))
    p.pop("confirmado", None)
    pc = fijar(p, "PRUEBA AUTOMÁTICA (dato de prueba, no es una confirmación del propietario)")
    r = post("/api/mejorar_ia", {"proyecto": pc, "ia": False})
    t = r["torsion"]
    assert t["id"] == "torsion" and t["origen"] == "propuesta_torsion" and t["acciones"], t.get("motivo")
    muros = [a for a in t["acciones"] if a["tipo"] != "viga_cimentacion"]           # Neiva trae vigas de cimentación: se suman las de los muros nuevos
    assert muros and all(a["tipo"] in ("convertir", "nuevo", "cerrar_ventana") and a["piso"] == 1 and a["direccion"] == "X" for a in muros)
    s = t["sismo"]
    assert s["delta_antes"]["1X"] > 1.4 and s["delta_despues"]["1X"] < s["delta_antes"]["1X"] - 0.1, s     # plano final, con sus columnas
    d = {(x["piso"], x["dir"]): x for x in s["despues"]}
    assert abs(d[1, "X"]["delta"] - s["delta_despues"]["1X"]) < 1e-3 and d[1, "X"]["torsion"] != "1bP"
    assert t["huella_candidato"] == P.huella(t["candidato"]) and "comparacion" in t and "Δmáx/Δprom" in t["explicacion"]
    assert not post("/api/mejorar_ia", {"proyecto": {**pc, "pais": "PE"}}, 422).get("torsion")


def prueba_indagar_y_contexto():
    """La IA pregunta antes de leer: forma cerrada, sin normas ni dictámenes; el contexto va por cabecera y fija el piso."""
    import urllib.parse as U
    ok = S.validar_indagacion({"ve": "Veo dos plantas", "pisos": [2, 1], "preguntas": [
        {"id": "x", "q": "¿Cuál dibujo es el piso 1?", "op": ["Izquierda", "Derecha"]},
        {"id": "y", "q": "¿La casa cumple la norma?", "op": ["Sí", "No"]}]})
    assert ok == {"ve": "Veo dos plantas", "pisos": [1, 2], "preguntas": [{"id": "q1", "q": "¿Cuál dibujo es el piso 1?", "op": ["Izquierda", "Derecha"]}]}
    for malo in ({"ve": "x", "extra": 1}, {"ve": "", "preguntas": []}, {"ve": "x", "pisos": [3]}, {"ve": "La casa es segura"},
                 {"ve": "x", "preguntas": [{"id": "a", "q": "¿?", "op": ["solo una"]}]}):
        assert S.validar_indagacion(malo) is None, malo
    assert S.contexto_lectura(None) == ("", None)
    t, piso = S.contexto_lectura(U.quote(json.dumps({"respuestas": [{"q": "¿Calle?", "r": "Abajo"}], "piso": 2,
                                                     "otro_piso": {"x0": 0, "y0": 0, "x1": 6, "y1": 10}})))
    assert piso == 2 and "¿Calle? → Abajo" in t and "SOLO el piso 2" in t and "de 0 a 6 m" in t
    for malo in ("no-json", U.quote('{"piso": 3}'), U.quote('{"hack": 1}'), U.quote(json.dumps({"respuestas": [{"q": "a" * 400, "r": "b"}]}))):
        try:
            S.contexto_lectura(malo); raise AssertionError(malo)
        except S.Falla:
            pass
    # el texto de alrededor del JSON no tumba la lectura
    assert S._solo_json('Aquí va: {"a": 1} listo') == {"a": 1}



def prueba_dxf_y_contexto():
    """Bosquejo en DXF (lo dibuja un script, no la IA), DWG rechazado y hasta 3 documentos de contexto por multipart."""
    import io
    import ezdxf
    doc = ezdxf.new("R2010"); doc.header["$INSUNITS"] = 4
    m = doc.modelspace()
    for a, b in (((0, 0), (6000, 0)), ((6000, 0), (6000, 10000)), ((6000, 10000), (0, 10000)), ((0, 10000), (0, 0))):
        m.add_line(a, b, dxfattribs={"layer": "MUROS"})
    s = io.StringIO(); doc.write(s); dxf = s.getvalue().encode()
    img, txt = S._dxf_bloques(dxf)
    assert img["type"] == "image" and img["source"]["media_type"] == "image/png"
    assert "unidades declaradas: mm" in txt["text"] and "capa MUROS: 6000.000 × 10000.000 = 6.00 × 10.00 m" in txt["text"], txt["text"]
    assert S._tipo_archivo("", "plano.DXF", dxf) == "dxf"
    for datos, nombre in ((b"AC1032....", "x.bin"), (b"lo que sea", "casa.dwg")):
        try:
            S._tipo_archivo("application/octet-stream", nombre, datos); raise AssertionError(nombre)
        except S.Falla as e:
            assert e.args[0] == 415 and "DXF" in e.args[1]
    try:
        S._dxf_bloques(b"no es un dxf"); raise AssertionError("dxf malo")
    except S.Falla as e:
        assert e.args[0] == 415
    png = b"\x89PNG\r\n\x1a\n" + b"\0" * 64
    d = post("/api/leer", dxf, 200, headers={"content-type": "image/vnd.dxf"})       # DXF: lo lee un script, sin IA ni clave
    assert d["modelo"] == "script (DXF)" and len(d["lectura"]["muros"]) == 4, d
    assert sorted({(n["x"], n["y"]) for n in d["lectura"]["nudos"]}) == [(0, 0), (0, 10), (6, 0), (6, 10)], d["lectura"]["nudos"]
    vacio = b"0\nSECTION\n2\nENTITIES\n0\nENDSEC\n0\nEOF\n"
    post("/api/leer", vacio, 503, headers={"content-type": "image/vnd.dxf"})  # sin muros: pasa a la IA
    f = lambda n, d, t: (n, d, t)
    r = c.post("/api/leer", files=[("bosquejo", f("b.png", png, "image/png")), ("contexto", f("c.dxf", dxf, "application/octet-stream")),
                                   ("contexto", f("d.pdf", b"%PDF-1.7", "application/pdf"))])
    assert r.status_code == 503, r.text                                              # forma válida; sin lector configurado
    for files, cod in (([("contexto", f("c.png", png, "image/png"))], 400),            # sin bosquejo
                       ([("bosquejo", f("b.png", png, "image/png"))] + [("contexto", f(f"c{i}.png", png, "image/png")) for i in range(4)], 400),
                       ([("bosquejo", f("b.png", png, "image/png")), ("contexto", f("x.dwg", b"AC1032", "application/octet-stream"))], 415),
                       ([("bosquejo", f("b.png", b"GIF89a", "image/png"))], 415)):
        r = c.post("/api/leer", files=files)
        assert r.status_code == cod, (cod, r.status_code, r.text)

def prueba_pedido():
    """El asistente cambia el plano: la IA traduce el pedido a acciones; el script valida cada una contra el plano que
    mandó el front, escribe su texto y descarta lo que no existe o se sale de rango. Una explicación con veredicto se borra."""
    plano = {"pisos": 1, "datos": {"espesor": 12, "altura": 2.4},
             "muros": [{"id": "M1", "piso": 1, "x0": 0, "y0": 0, "x1": 6, "y1": 0, "carga": True},
                       {"id": "M2", "piso": 1, "x0": 6, "y0": 0, "x1": 6, "y1": 8, "carga": True}],
             "vanos": [{"id": "V1", "piso": 1, "muro": "M1", "tipo": "ventana", "desde": 1, "hasta": 2.2, "alto": 1.2, "alfeizar": 0.9}],
             "columnas": [{"id": "C1", "piso": 1, "x": 0, "y": 0}]}
    resp = {"es_cambio": True, "explicacion": "Así su casa cumple la norma.", "acciones": [
        {"tipo": "vano_nuevo", "muro": "M2", "vano": "puerta", "desde": 1, "hasta": 1.9},
        {"tipo": "vano_cambiar", "vano": "V1", "hasta": 2.5},
        {"tipo": "muro_carga", "muro": "M1", "carga": False},
        {"tipo": "dato", "campo": "espesor", "valor": 15},
        {"tipo": "muro_nuevo", "piso": 1, "x0": 0, "y0": 4, "x1": 6, "y1": 4},
        {"tipo": "vano_quitar", "vano": "V9"},
        {"tipo": "vano_nuevo", "muro": "M1", "vano": "ventana", "desde": 5.5, "hasta": 6.5},
        {"tipo": "dato", "campo": "espesor", "valor": 50},
        {"tipo": "borrar_todo"}]}
    with con_modelo(resp):
        r = post("/api/pedido", {"pais": "CO", "pedido": "pon una puerta en el muro derecho", "plano": plano})
    assert r["es_cambio"] and r["explicacion"] == ""                                     # veredicto: se borra
    assert [a["tipo"] for a in r["acciones"]] == ["vano_nuevo", "vano_cambiar", "muro_carga", "dato", "muro_nuevo"]
    assert r["acciones"][0]["alto"] == 2.1 and "Puerta nueva de 0,90" in r["acciones"][0]["texto"]
    assert r["acciones"][1] == {**r["acciones"][1], "desde": 1, "hasta": 2.5} and r["acciones"][4]["carga"] is True
    assert len(r["descartadas"]) == 4 and any("V9" in x for x in r["descartadas"])
    # 6-dic (Sergio): muro de carga paralelo a menos de 0,30 m de otro: la losa entre los dos no forma paño; se descarta
    with con_modelo({"es_cambio": True, "acciones": [{"tipo": "muro_nuevo", "piso": 1, "x0": 1, "y0": 0.2, "x1": 4, "y1": 0.2},
                                                     {"tipo": "muro_nuevo", "piso": 1, "x0": 1, "y0": 0.2, "x1": 4, "y1": 0.2, "carga": False},
                                                     {"tipo": "muro_nuevo", "piso": 1, "x0": 1, "y0": 0.4, "x1": 4, "y1": 0.4}]}):
        r = post("/api/pedido", {"pais": "CO", "pedido": "pon un muro pegado a la fachada", "plano": plano})
    assert [a["carga"] for a in r["acciones"]] == [False, True] and "a menos de 0,30 m del muro de carga M1" in r["descartadas"][0], r
    with con_modelo({"es_cambio": False}):
        assert post("/api/pedido", {"pais": "CO", "pedido": "¿qué es una columneta?", "plano": plano})["es_cambio"] is False
    with con_modelo({"es_cambio": True, "acciones": [], "aclaracion": "¿La ventana de la fachada o la del fondo?"}):
        assert post("/api/pedido", {"pais": "CO", "pedido": "agranda la ventana", "plano": plano})["aclaracion"].startswith("¿La ventana")
    # vigas y cubierta (4-dic): niveles que existen, a escuadra, solo se quitan las de la lista; mancha a escuadra
    pv = {**plano, "vigas": [{"id": "VC1", "nivel": "cim", "x0": 3, "y0": 0, "x1": 3, "y1": 8}]}
    resp = {"es_cambio": True, "explicacion": "Cierro los anillos.", "acciones": [
        {"tipo": "cerrar_anillos", "nivel": "cim"}, {"tipo": "viga_nueva", "nivel": "losa1", "x0": 0, "y0": 4, "x1": 6, "y1": 4},
        {"tipo": "viga_quitar", "viga": "VC1"}, {"tipo": "cumbrera", "valor": "y"},
        {"tipo": "cubierta_forma", "puntos": [[0, 0], [6, 0], [6, 8], [0, 8]]}, {"tipo": "cubierta_toda"},
        {"tipo": "viga_nueva", "nivel": "losa2", "x0": 0, "y0": 4, "x1": 6, "y1": 4},             # la casa tiene 1 piso
        {"tipo": "viga_nueva", "nivel": "cim", "x0": 0, "y0": 0, "x1": 3, "y1": 2},                # inclinada
        {"tipo": "viga_quitar", "viga": "VX"}, {"tipo": "cubierta_forma", "puntos": [[0, 0], [6, 1], [6, 8], [0, 8]]}]}
    with con_modelo(resp):
        r = post("/api/pedido", {"pais": "CO", "pedido": "arregla las vigas", "plano": pv})
        rp = post("/api/pedido", {"pais": "PE", "pedido": "arregla las vigas", "plano": pv})
    assert [a["tipo"] for a in r["acciones"]] == ["cerrar_anillos", "viga_nueva", "viga_quitar", "cumbrera", "cubierta_forma", "cubierta_toda"], r
    assert len(r["descartadas"]) == 4 and r["acciones"][2]["x1"] == 3 and "48,00 m²" in r["acciones"][4]["texto"]
    assert [a["tipo"] for a in rp["acciones"]][:2] == ["viga_nueva", "viga_quitar"] and any("Perú" in x for x in rp["descartadas"])   # en Perú no hay cimentación
    post("/api/pedido", {"pais": "CO", "pedido": "x", "plano": {**plano, "vigas": [{"id": "V", "nivel": "techo"}]}}, 422)
    assert post("/api/pedido", {"pais": "CO", "pedido": "x", "plano": plano})["disponible"] is False         # sin modelo
    for malo in ({**plano, "muros": [{"id": "M1", "piso": 3, "x0": 0, "y0": 0, "x1": 1, "y1": 0}]}, {**plano, "vanos": "x"}, []):
        assert post("/api/pedido", {"pais": "CO", "pedido": "x", "plano": malo}, 422)


def prueba_solo_json():
    """Respuesta del lector con prosa y llaves sueltas antes o después del JSON (5-dic: el piso 2 se perdía por esto)."""
    t = 'Transcribo {x0 a x1} así: {son 4}.\n{"nudos": [{"id": "N1"}], "muros": []}\nListo {fin}'
    assert S._solo_json(t) == {"nudos": [{"id": "N1"}], "muros": []}
    assert S._solo_json('{"a": 1}') == {"a": 1}
    try:
        S._solo_json("sin json")
        raise AssertionError("debía fallar")
    except json.JSONDecodeError:
        pass


def prueba_revisar_ejes():
    """Cadena de ejes del lector (prueba 26R10): forma válida, suma contra la cota total, corrimiento y ejes vacíos."""
    eje = lambda cotas, total=None, ids=None: {"ids": ids or [chr(65 + i) for i in range(len(cotas) + 1)], "cotas": cotas, "total": total}
    assert S._ejes_validos({"x": eje([3, 3], 6), "y": eje([4.5], None)})
    for malo in ({}, {"z": eje([3])}, {"x": {**eje([3, 3]), "cotas": [3]}}, {"x": eje([True])}, {"x": eje([0.0])},
                 {"x": eje([3], "6")}, {"x": {**eje([3]), "extra": 1}}, {"x": eje([3], ids=["A", "B" * 5])}, [eje([3])]):
        assert not S._ejes_validos(malo), malo
    lect = lambda xs, ejes: {"nudos": [{"id": f"N{i}", "x": x, "y": y} for i, (x, y) in enumerate((x, y) for x in xs for y in (0, 4))],
                             "muros": [{"id": "M1", "origen": "cota"}, {"id": "M2", "origen": "estimado"}], "ejes": ejes}
    # 1) ejes alineados con los muros y suma = total: sin avisos y sin cambios
    d = lect([0, 3, 6], {"x": eje([3, 3], 6)})
    assert S.revisar_ejes(d) == [] and [m["origen"] for m in d["muros"]] == ["cota", "estimado"]
    # 2) la cadena no suma la cota total (leyó luces libres): todos los muros quedan sin confirmar
    d = lect([0, 3, 6], {"x": eje([2.85, 2.85], 6)})
    av = S.revisar_ejes(d)
    assert len(av) == 1 and "suman 5.70" in av[0] and "6.00" in av[0], av
    assert all(m["origen"] == "sin_cota" for m in d["muros"]) and sorted({n["x"] for n in d["nudos"]}) == [0, 3, 6]
    # 3) todo corrido 0,99 m respecto del primer eje (26R10 piso 2): los nudos y la escalera vuelven al eje
    d = lect([0.99, 3.99, 6.99], {"x": eje([3, 3], 6)})
    d["escaleras"] = [{"id": "E1", "x0": 1.99, "y0": 0, "x1": 2.99, "y1": 3}]
    av = S.revisar_ejes(d)
    assert len(av) == 1 and "corridos 0.99" in av[0], av
    assert sorted({n["x"] for n in d["nudos"]}) == [0, 3, 6] and (d["escaleras"][0]["x0"], d["escaleras"][0]["x1"]) == (1.0, 2.0)
    assert [m["origen"] for m in d["muros"]] == ["cota", "estimado"]
    # 4) un eje sin muros encima solo se avisa (puede ser solo de columnas u otro piso): no se mueve nada
    d = lect([0, 3, 6], {"x": eje([3, 3, 3], 9)})
    av = S.revisar_ejes(d)
    assert len(av) == 1 and "D (9.00 m)" in av[0] and sorted({n["x"] for n in d["nudos"]}) == [0, 3, 6], av
    # 5) un solo nudo fuera del eje no basta para correr la casa
    d = lect([0, 3, 6.5], {"x": eje([3, 3], 6)})
    av = S.revisar_ejes(d)
    assert sorted({n["x"] for n in d["nudos"]}) == [0, 3, 6.5] and len(av) == 1 and "C (6.00 m)" in av[0], av
    # 6) la validación de la lectura rechaza ejes mal formados (falla cerrada)
    err, _ = S.validar_lectura({**{k: [] for k in S._CAMPOS_LECTURA}, "ejes": {"x": eje([3], ids=["A"])}})
    assert any(e.startswith("ejes:") for e in err), err


PRUEBAS = [prueba_salud_y_raiz, prueba_solo_json, prueba_pedido, prueba_presupuesto, prueba_analisis_sismico, prueba_mejorar_torsion, prueba_indagar_y_contexto, prueba_dxf_y_contexto, prueba_revisar_ejes, prueba_recorrido_co, prueba_mejorar_columnas, prueba_mejorar_muros_ia, prueba_redistribuir, prueba_escalera, prueba_mejorar_ia, prueba_cubierta_y_losas, prueba_anillos, prueba_editado_tras_fijar, prueba_peru, prueba_neiva,
           prueba_entradas_mal_formadas, prueba_lector, prueba_comparacion, prueba_confirmacion_del_servidor,
           prueba_salvedades_y_escenario, prueba_regla_con_familia_propia, prueba_asistente_con_modelo, prueba_paises_separados,
           prueba_sobre_origen_y_recorte, prueba_revision_codex, prueba_revision_codex_mvp, prueba_revision_codex_mvp5, prueba_catalogo]                       # el catálogo va al final

if __name__ == "__main__":
    fallas = 0
    for prueba in PRUEBAS:
        try:
            prueba()
            print(f"OK     {prueba.__name__}")
        except Exception:
            fallas += 1
            print(f"FALLA  {prueba.__name__}")
            traceback.print_exc()
    print(f"--- {len(PRUEBAS) - fallas}/{len(PRUEBAS)} pruebas pasan")
    sys.exit(1 if fallas else 0)
