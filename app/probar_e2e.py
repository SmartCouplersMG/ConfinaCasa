"""Prueba de punta a punta del MVP con Playwright: levanta el servidor en un puerto libre y recorre el front real
(app/web/index.html) en 1300 px y en 375 px. Compara lo que se ve con lo que respondió /api/evaluar.

Uso: python -X utf8 app/probar_e2e.py        # código 0 solo si todo pasa; capturas en app/evidencia/
Necesita internet para Three.js (CDN). Corre sin clave de modelo: el lector queda deshabilitado y el chat en modo pasajes.
"""
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from arrancar import puerto_libre  # noqa: E402

EV = AQUI / "evidencia"
EV.mkdir(exist_ok=True)
TORSION_VISTA = []    # recorridos en que Mejora mostró la opción «Reducir el giro»
SISMO_VISTO = []      # recorridos de Colombia en que la tarjeta de análisis sísmico salió con barras
PROHIBIDO = ("su casa cumple", "se queda quieto", "se fisura", "la casa gira", "pivote", "centro de rigidez", "se abomba", "volcar", "ladearse")
LECTURA = {"nudos": [{"id": "N1", "piso": 1, "x": 0, "y": 0}, {"id": "N2", "piso": 1, "x": 4, "y": 0}, {"id": "N3", "piso": 1, "x": 4, "y": 3},
                     {"id": "N4", "piso": 1, "x": 0, "y": 3}],
           "muros": [{"id": "M1", "piso": 1, "a": "N1", "b": "N2", "origen": "cota"}, {"id": "M2", "piso": 1, "a": "N2", "b": "N3", "origen": "sin_cota"},
                     {"id": "M3", "piso": 1, "a": "N3", "b": "N4", "origen": "cota"}, {"id": "M4", "piso": 1, "a": "N4", "b": "N1", "origen": "cota"}],
           "vanos": [{"id": "V1", "muro": "M1", "tipo": "puerta", "d": 1.5, "w": None, "alto": None, "origen": "sin_cota"}]}
hechos = []


def ok(texto):
    hechos.append(texto)
    print("  ok ·", texto, flush=True)


def abre(pg, t):
    """Abre el panel Datos o Mejora, o la ventana de resultados. Los botones alternan (un clic de más cierra), así que solo se pulsa
    si no está ya abierto; la ventana de resultados tapa el plano y se cierra antes de ir a un panel."""
    if pg.evaluate("UI.tab") == t: return
    if pg.is_visible("#vres"): pg.click("#vres-x")
    if t == "res":
        if pg.evaluate("UI.tab") == "mejora": pg.click("#panel-x")              # con Mejora abierta el semáforo no se dibuja
        pg.click("#b-ver-res")
    else:
        pg.click(f"#t-{t}")
    assert pg.evaluate("UI.tab") == t


def cierra(pg):
    """Recoge el panel lateral y la ventana de resultados para dejar el plano libre."""
    if pg.is_visible("#vres"): pg.click("#vres-x")
    if pg.evaluate("UI.tab") in ("datos", "mejora"): pg.click("#panel-x")


def inicio(pg):
    cierra(pg); pg.click("#b-inicio")


def a_pais(pg, p):
    """Inicio en dos pasos: si ya se eligió país, «Cambiar de país» vuelve al paso 1."""
    if pg.is_visible("#b-otro-pais"): pg.click("#b-otro-pais")
    pg.click(f"#ini-pais [data-act=pais][data-p={p}]")


def ejemplo(pg, sel="#b-ej", pais=None):
    """Carga un ejemplo de la lista «Usar un ejemplo» del paso 2 (#b-ej = 2 pisos, #b-ejd = con muro inclinado, o la clave)."""
    if pais: a_pais(pg, pais)
    pg.select_option("#sel-ej", {"#b-ej": "dos", "#b-ejd": "diag"}.get(sel, sel)); pg.wait_for_function("!!E && E.muros.length > 0")
    assert pg.evaluate("UI.tab") is None and not pg.is_visible("#tab") and pg.is_visible("#b-revisar")      # el panel de Datos empieza cerrado


def post(url, ruta, cuerpo):
    r = urllib.request.Request(url + ruta, json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.load(f)


def tramos(p):
    """Geometría de un proyecto sin ids ni sentido: para comparar lo guardado con lo que se volvió a abrir."""
    g = lambda x: tuple(sorted([(round(x["x0"], 3), round(x["y0"], 3)), (round(x["x1"], 3), round(x["y1"], 3))]))
    return {"muros": sorted((m["piso"], g(m), m["estructural"]) for m in p["muros"]),
            "vanos": sorted((v["piso"], v["tipo"], g(v), v["alto"]) for v in p["vanos"]),
            "columnas": sorted((c["piso"], c["x"], c["y"], c["bx"], c["by"]) for c in p["columnas"])}


def recorrido(nav, url, ancho):
    movil = ancho < 600
    ctx = nav.new_context(viewport={"width": ancho, "height": 812 if movil else 900}, has_touch=movil, is_mobile=movil, accept_downloads=True)
    pg = ctx.new_page()
    errores, pedidos = [], []
    pg.on("console", lambda m: m.type == "error" and errores.append(m.text))
    pg.on("pageerror", lambda e: errores.append(str(e)))
    pg.on("dialog", lambda d: d.accept())                                       # «volver al inicio» y «cambiar de país» piden confirmación
    pg.on("request", lambda r: "/api/" in r.url and pedidos.append(r.url.split("/api/")[1].split("?")[0]))
    ev = pg.evaluate
    foto = lambda n, **k: pg.screenshot(path=EV / f"{ancho}_{n}.png", **k)
    sin_desborde = lambda: ev("document.scrollingElement.scrollWidth") <= ancho
    ir = lambda i: ev(f"UI.verCambiar = true, irA('{i}')")           # las preguntas van plegadas en «Cambiar respuestas», una a la vez
    T = lambda i, t: (ir(i), pg.click(f"#paso .tarj[data-t={i}] button:text-is('{t}')"))
    num = lambda i, v: (ir(i), pg.fill(f"#paso [data-num={i}]", v), pg.locator(f"#paso [data-num={i}]").blur())
    fm = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")

    def px(x, y):                                           # metros del plano → píxeles de pantalla
        cierra(pg)                                          # los paneles flotan sobre el plano: se recogen antes de dibujar
        ev("document.querySelector('#svg').scrollIntoView({block: 'center'})")
        return ev("([x,y])=>{const p=new DOMPoint(x*100,y*100).matrixTransform(document.querySelector('#svg').getScreenCTM());return [p.x,p.y]}", [x, y])

    clic = lambda x, y: pg.mouse.click(*px(x, y))

    def medidas(x, y):                                      # clic derecho en escritorio, pulsación larga en celular
        p = px(x, y)
        if movil:
            ev("([x, y]) => document.elementFromPoint(x, y).dispatchEvent(new PointerEvent('pointerdown', {pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true}))", p)
            pg.wait_for_timeout(750)
        else:
            pg.mouse.click(*p, button="right")
        pg.wait_for_selector("#pop", state="visible")

    def columna(x, y, bx, by):
        pg.click("#h-col"); clic(x, y); pg.fill("#pop [data-p=bx]", bx); pg.fill("#pop [data-p=by]", by); pg.click("#pop-ok")

    def fija(nombre="Prueba E2E", boton="#b-fijar"):
        """Fija y evalúa por la pantalla (botón del panel Datos o el flotante «Revisar mi casa»); el resultado sale en el semáforo
        y se abre en su ventana. Devuelve la respuesta de /api/evaluar ya contrastada con lo que se ve."""
        abre(pg, "datos"); pg.wait_for_timeout(800)                     # que llegue cualquier respuesta pendiente de columnas automáticas
        assert not pg.is_visible("#b-revisar")                          # con Datos abierto el botón flotante se oculta
        pg.fill("#por", nombre); pg.locator("#por").blur()
        assert pg.locator("#bloq li").count() == 0, pg.locator("#bloq li").all_inner_texts()
        if boton == "#b-revisar": pg.click("#panel-x")
        with pg.expect_response(lambda r: r.url.endswith("/api/evaluar"), timeout=120000) as ri:
            pg.click(boton)
        pg.wait_for_selector("#semaforo[data-estado]", timeout=60000)
        assert ev("UI.tab") is None and not pg.is_visible("#vres") and not pg.is_visible("#tab")      # tras revisar no se abre nada: solo el semáforo
        assert pg.is_enabled("#b-lamina") and pg.is_enabled("#b-memoria") and pg.locator("#t-mejora").count() == 1
        pg.click("#b-ver-res"); pg.wait_for_selector("#vres #dictamen", timeout=60000)
        return contrasta(ri.value)

    def contrasta(resp):
        d = resp.json()
        fijado = resp.request.post_data_json["proyecto"]
        assert fijado["confirmado"]["firma"] and fijado["confirmado"]["sha256"] == d["huella_entrada"]      # la firma es del servidor
        assert pg.get_attribute("#dictamen", "data-estado") == d["estado_global"] and d["texto_global"] in pg.inner_text("#dictamen")
        assert pg.get_attribute("#semaforo", "data-estado") == d["estado_global"] and d["texto_global"] in pg.inner_text("#semaforo")
        sem = ev("(() => { const g = CAT().estados.global[UI.res.d.estado_global]; return clase(g.clase).semaforo; })()")
        assert sem in pg.get_attribute("#semaforo", "class").split(), sem
        n = pg.locator("#hallazgos > li").count()
        assert n == len(d["explicaciones"]), (n, len(d["explicaciones"]))
        if n:
            assert int(pg.get_attribute("#hallazgos", "data-motor")) == len(d["hallazgos"])
        else:
            assert pg.is_visible("#sin-hallazgos") and not d["hallazgos"]
        assert sorted(i for h in d["explicaciones"] for i in h["ids"]) == sorted(h["id"] for h in d["hallazgos"])      # ninguno se pierde al agrupar
        assert d["hallazgos"] or d["estado_global"] != "con_hallazgos"                                      # Codex MVP 3: «con hallazgos» nunca con la lista vacía
        ids = {h["id"] for h in d["hallazgos"]}
        for r in d.get("requisitos", []):
            assert r["estado"] != "hallazgo" or f"requisito:{r['id']}|" in ids or ev(f"CAT().requisitos_co.find(x => x.id == '{r['id']}').chequeo"), r
        assert pg.is_visible("#condicionados") == bool(d.get("condicionados")) and pg.is_visible("#cobertura-grafica")   # Codex MVP 4 y 8
        assert pg.locator("#supuestos-motor").count() == 0 and pg.locator("#conteo").count() == 1    # supuestos y avisos van a la memoria
        assert [pg.get_attribute(f"#tablero .tile[data-e={t['id']}]", "data-peor") for t in d["tablero"]] == [t["peor"] or "" for t in d["tablero"]]
        assert pg.locator("#regla table tr").count() - 1 == len(d["regla_por_direccion"]) or not d["regla_por_direccion"]
        otra = post(url, "/api/evaluar", {"proyecto": fijado})                      # la misma petición, sin el navegador
        assert (otra["estado_global"], len(otra["hallazgos"])) == (d["estado_global"], len(d["hallazgos"]))
        texto = pg.inner_text("#vres-c").lower()
        assert not any(p in texto for p in PROHIBIDO), [p for p in PROHIBIDO if p in texto]
        assert "borrador sin aprobar por el ingeniero" in texto and pg.is_visible("#faltan")
        assert sin_desborde()
        if fijado["pais"] == "CO":                                                 # tarjeta de análisis sísmico (4-dic): llega aparte
            pg.wait_for_function("UI.sis && UI.sis.estado != 'esperando'", timeout=120000)
            sis = post(url, "/api/analisis_sismico", {"proyecto": fijado})
            if sis.get("aviso"):                                               # p. ej. un piso sin muros confinados: aviso, no barras
                assert sis["aviso"] in pg.inner_text("#sismo-aviso") and pg.locator("#sismo .sis-p").count() == 0
                return d
            SISMO_VISTO.append(1)
            assert pg.locator("#sismo .sis-p").count() == len(sis["resultado"]) == 2 * int(fijado["pisos"])
            for x in sis["resultado"]:
                assert pg.get_attribute(f'#sismo .sis-p[data-piso="{x["piso"]}"][data-dir="{x["dir"]}"]', "data-rel") == f'{x["relacion"]:.3f}'.replace(".", ",")
            t = pg.inner_text("#sismo").lower()
            assert "no reemplaza" in t and not any(p in t for p in PROHIBIDO) and "frente a fondo" not in t
            pg.locator("#sismo").screenshot(path=EV / f"{ancho}_sismo.png")
            pg.click("#b-sis3d"); pg.wait_for_selector("#det3d #f-casa3d")         # capa «Sismo» del 3D: abre activa, un paño por paño
            VS = "document.querySelector('#f-casa3d').contentWindow.__visor"
            pg.wait_for_function(f"(() => {{ try {{ return {VS}.SIS_ON && {VS}.SISM.length > 0; }} catch (_) {{ return false; }} }})()", timeout=90000)
            v3 = sis["vista3d"]
            assert ev(f"{VS}.SISM.length") == len(v3["panos"]) + len(v3.get("no_cuentan", [])) and ev(f"{VS}.SIS.pisos.length") == int(fijado["pisos"])
            q = max((q for q in v3["panos"] if "X" in q["uso"]), key=lambda q: q["uso"]["X"]["uso"])
            assert abs(ev(f"{VS}.SISM.find(m => m.userData.q.id == '{q['id']}').userData.q.uso.X.uso") - q["uso"]["X"]["uso"]) < 1e-9
            assert abs(max(q["uso"]["X"]["uso"] for q in v3["panos"] if "X" in q["uso"] and q["piso"] == 1)
                       - next(1 / x["relacion"] for x in sis["resultado"] if x["piso"] == 1 and x["dir"] == "X")) < 0.01
            pg.wait_for_timeout(700); pg.locator("#f-casa3d").screenshot(path=EV / f"{ancho}_sismo3d.png"); pg.click("#det-x")
            if any(x["torsion"] for x in sis["resultado"]):                  # «Ver cómo reducir el giro»: Mejora con la opción de torsión
                TORSION_VISTA.append(1)
                pg.click("#b-giro-mej"); pg.wait_for_function("UI.pm && UI.pm.estado != 'esperando'", timeout=240000)
                assert ev("UI.pm.estado") == "ok"
                motivo = ev("UI.pm.d.torsion && !(UI.pm.d.torsion.acciones || []).length ? UI.pm.d.torsion.motivo : null")
                if motivo:                                                       # sin propuesta: se dice por qué (4-dic)
                    assert motivo in pg.inner_text("#pm-torsion-no"), motivo
                else:
                    assert ev("UI.pm.sel") == "torsion"
                    t = pg.inner_text("#pm-torsion"); assert "Δmáx/Δprom pasa de" in t and not any(p in t.lower() for p in PROHIBIDO), t
                    assert pg.locator("#pm-lista li").count() >= 1 and pg.is_visible("#b-acepta-m")
                pg.locator("#pm").screenshot(path=EV / f"{ancho}_torsion.png")
                ev("() => { UI.pm = null; UI.capaM = false; UI.tab = 'res'; pinta(); }")
        return d

    def por_que(n, archivo):
        h = ev("UI.res.d.explicaciones")[n]
        pg.click(f"#hallazgos > li >> nth={n} >> [data-act=pq]")
        pg.wait_for_selector("#pq", state="visible")
        t = pg.inner_text("#pq")
        assert h["titulo"].lower() in t.lower() and h["que_compara"] in t and "borrador sin aprobar por el ingeniero" in t and "ilustrativo" in t
        assert not any(p in t.lower() for p in PROHIBIDO)
        q = h["por_que"]
        if h["tipo"] == "longitud":
            assert pg.locator("#svgq line.cuenta").count() == len(q["cuentan"]) and pg.locator("#svgq line.excl").count() == len([e for e in q["excluidos"] if e["seg"]])
            assert fm(q["tiene"]) in pg.inner_text("#pq-cifras") and fm(q["necesita"]) in pg.inner_text("#pq-cifras")
        if h["tipo"] in ("sin_apoyo", "reduccion"):
            assert pg.locator("#svgq line.tramo").count() == len(q["segs"])
        if h["tipo"] == "separacion":
            assert pg.locator("#pq-tramos li").count() == len(q["tramos"])
        pg.wait_for_timeout(300); foto(archivo); pg.click("#pq-x")
        assert not pg.is_visible("#pq")
        return h["tipo"]

    print(f"== {ancho} px ==", flush=True)
    pg.goto(url); pg.wait_for_function("SALUD !== null", timeout=60000)
    # ------------------------------------------------------------ inicio en dos pasos: país y luego cómo empezar
    assert pg.is_visible("#ini-pais") and not pg.is_visible("#ini-modo")
    pg.click("#ini-pais [data-act=pais][data-p=PE]")
    assert not pg.is_visible("#ini-pais") and pg.is_visible("#ini-modo") and pg.is_visible("#b-blanco") and pg.is_visible("#b-foto") and pg.is_visible("#b-abrir")
    assert pg.is_visible("#sel-ej") and pg.locator("#sel-ej option").count() == 7      # ejemplos en una lista desplegable (6 + «Elija…»)
    assert "Perú" in pg.inner_text("#h-pais")
    pg.click("#b-otro-pais"); assert pg.is_visible("#ini-pais") and not pg.is_visible("#ini-modo")
    pg.click("#ini-pais [data-act=pais][data-p=CO]"); assert pg.is_visible("#ini-modo") and "Colombia" in pg.inner_text("#h-pais")
    ok("inicio en dos pasos: primero el país (botones grandes), después lienzo en blanco o bosquejo destacados; ejemplos en una lista; «Cambiar de país» vuelve al paso 1")
    # ------------------------------------------------------------ lector deshabilitado con su motivo
    assert not pg.is_disabled("#b-foto") and "solo lee archivos DXF" in pg.inner_text("#foto-motivo") and "modelo de IA" in pg.inner_text("#foto-motivo")
    assert "métodos liberados" in pg.inner_text("#h-srv") and "IA sin conectar" in pg.inner_text("#h-srv") and sin_desborde()
    pg.wait_for_function("document.querySelectorAll('#limites-lista li').length >= 6")
    lim = ev("document.querySelector('#limites-lista').textContent")
    assert all(k in lim for k in ("Lector", "inclinados", "Viguetas", "zoom", "3D"))
    foto("01_inicio")
    ok("inicio: los límites de esta versión (lector, inclinados, viguetas, celular sin zoom, 3D ilustrativo) están declarados en pantalla")
    codex_mvp(pg, ev, url)
    codex_mvp2(pg, ev, url)
    codex_mvp3(pg, ev, url)
    ida_y_vuelta(pg, ev, url)
    codex_mvp4(pg, ev, url)
    codex_mvp5(pg, ev, url)
    codex_mvp6(pg, ev, url)
    ok("inicio: sin clave de modelo, «Subir bosquejo» está deshabilitado y dice por qué; la cabecera muestra motor y métodos liberados")

    # ------------------------------------------------------------ (a) Colombia
    ejemplo(pg)
    assert pg.is_disabled("#b-lamina") and pg.is_disabled("#b-memoria") and pg.locator("#t-mejora").count() == 0 and pg.locator("#semaforo").count() == 0   # sin revisión
    # cuestionario precontestado: un resumen con una fila por pregunta; lo que supuso la app lleva su chip
    pg.click("#t-datos"); assert ev("UI.tab") == "datos" and pg.is_visible("#tab") and not pg.is_visible("#b-revisar")
    pg.click("#panel-x"); assert ev("UI.tab") is None and not pg.is_visible("#tab")
    pg.click("#t-datos"); pg.click("#t-datos"); assert ev("UI.tab") is None                 # el botón alterna
    abre(pg, "datos")
    sup = ev("tarjetas().filter(t => respondida(t) && supuestoDe(E, t)).map(t => t.id)")
    filas = pg.locator("#resumen-resp li[data-r]").evaluate_all("l => l.map(x => [x.dataset.r, !!x.querySelector('.chip')])")
    assert len(filas) == ev("tarjetas().filter(t => !(t.obl && (!respondida(t) || valor(t) === 'no_se'))).length") and sorted(i for i, c in filas if c) == sorted(sup), (filas, sup)
    assert {"vigas_cim", "sola", "pendiente", "A8", "M18"} <= set(sup) and {"E3", "losa_ent"} & set(sup) and ev("E.decl.SC2") == "no"                 # declaraciones y pendiente «plano» supuestas
    assert not pg.is_visible("#falta-dato") and ev("tarjetas().filter(t => t.obl && !respondida(t)).length") == 0
    if ev("document.querySelector('#d-cambiar').open"): pg.click("#d-cambiar > summary")                 # plegado: las preguntas no se ven
    assert not pg.is_visible("#paso")
    pg.click("#resumen-resp li[data-r=pendiente] [data-act=cambiaResp]")
    assert pg.is_visible("#edita-resp .tarj[data-t=pendiente]") and not ev("document.querySelector('#d-cambiar').open")   # ventana flotante, sin bajar (3-dic)
    pg.click("#edita-resp .tarj[data-t=pendiente] button:text-is('Suave (5 a 20 %)')"); assert not pg.is_visible("#edita-resp") and ev("E.datos.pendiente") == "suave"
    pg.click("#resumen-resp li[data-r=pendiente] [data-act=cambiaResp]"); pg.click("#edita-resp .tarj[data-t=pendiente] button:text-is('Plano o casi plano (hasta 5 %)')")
    pg.click("#resumen-resp li[data-r=altura] [data-act=cambiaResp]"); pg.keyboard.press("Escape"); assert not pg.is_visible("#edita-resp")
    T("vigas_cim", "Sí, bajo todos los muros")
    assert not ev("supuestoDe(E, tarjetas().find(t => t.id == 'vigas_cim'))") and pg.locator("#resumen-resp li[data-r=vigas_cim] .chip").count() == 0   # respondida: deja de ser supuesto
    ok(f"precontestado: el ejemplo trae {len(filas)} respuestas en el resumen de Datos, {len(sup)} con el chip «supuesto de la app»; «Cambiar» abre esa pregunta en una ventana flotante (se cierra al responder o con Esc) y responderla quita el chip")
    # el ejemplo trae columnas automáticas; se borran (como lo haría la persona) para recorrer la propuesta de columnas de Mejora, y no vuelven
    pg.wait_for_function("E.columnas.length > 0", timeout=30000); pg.wait_for_timeout(1500)       # la respuesta de /api/columnas_auto llega ~300 ms después del último cambio
    na = ev("E.columnas.filter(c => c.auto).length"); assert na > 0 and ev("E.columnas.every(c => c.auto)")
    ev("E.columnas.map(c => c.id).forEach(id => borraSel({k: 'c', id}))")
    pg.wait_for_timeout(1500)
    assert ev("[E.columnas.length, (E.colQuitadas || []).length]") == [0, na]
    ok(f"columnas automáticas: el ejemplo CO trae {na}; borradas quedan en E.colQuitadas y no vuelven al recalcular")
    # malla de cimentación: con «Sí» sale del dibujo (6 líneas de muros del piso 1, corridas bajo las puertas); con «No» no se envía
    T("vigas_cim", "Sí, bajo todos los muros"); vc = ev("exportar().proyecto.vigas_cimentacion")
    assert vc is None or len(vc) == 6, vc                                        # sin medidas de viga todavía no hay ancho que enviar
    T("vigas_cim", "No"); assert ev("exportar().proyecto.vigas_cimentacion") is None
    # formulario corto: «una sola casa» envía 1 vivienda y el área del dibujo; la pendiente responde SC2 y oculta su tarjeta
    T("sola", "Sí, una sola casa"); q = ev("exportar().proyecto")
    assert q["viviendas_programa"] == 1 and q["area_construida_conjunto_m2"] == ev("areaDibujo(E)") > 90, q
    T("pendiente", "Fuerte (20 a 30 %)"); assert ev("[E.decl.SC2, E.decl.C8, E.decl.J2]") == ["si", "si", None]
    T("pendiente", "Plano o casi plano (hasta 5 %)"); assert ev("[E.decl.SC2, E.decl.C8, E.decl.J2]") == ["no", None, None]
    ids = ev("tarjetas().map(t => t.id)"); assert "SC2" not in ids and "C8" in ids
    # J2 partida: la pendiente ya está, el 3 a 1 sale del dibujo (6 × 8 m: no) y solo se pregunta por las casas vecinas
    ev("UI.verCambiar = true, irA('vecinas')"); assert "J2" not in ev("tarjetas().map(t => t.id)") and "no es más de 3 veces" in pg.inner_text("#paso .tarj[data-t=vecinas]")
    T("vecinas", "No"); assert ev("exportar().proyecto.declaraciones.J2") == "no" and ev("E.decl.J2") is None
    con_esq = [i for i in ev("tarjetas().map(t => t.id)") if ev(f"!!ESQ['{i}']")]          # esquemas de ayuda (una tarjeta a la vez)
    assert len(con_esq) >= 5 and all((ev(f"UI.verCambiar = true, irA('{i}')"), pg.locator("#paso .tarj .esq svg").count() == 1)[1] for i in con_esq), con_esq
    # ubicación: departamento → municipio desde la tabla; una fila sin verificar se dice
    ev("UI.verCambiar = true, irA('ubicacion')"); pg.select_option("#paso [data-ub='0']", "Antioquia"); pg.select_option("#paso [data-ub='1']", "Abejorral")
    assert "sin verificar" in pg.inner_text("#ub-dato") and "Aa 0.20" in pg.inner_text("#ub-dato") and ev("exportar().proyecto.ubicacion") == {"departamento": "Antioquia", "municipio": "Abejorral"}
    pg.select_option("#paso [data-ub='0']", "Meta"); assert ev("UI.ubSel") == ["Meta"]
    pg.select_option("#paso [data-ub='1']", "Villavicencio"); assert "verificada" in pg.inner_text("#ub-dato")
    # cimentación: solo la profundidad; ancho, alto y sobrecimiento son los mínimos del catálogo para sus pisos
    ev("UI.verCambiar = true, irA('cim_medidas')"); pg.fill("#paso [data-cim=fondo_mm]", "600"); pg.click("#paso [data-act=cim]")
    assert ev("exportar().proyecto.cimentacion") == {"b_mm": 300, "h_mm": 300, "fondo_mm": 600, "sobresale_mm": 80, "ciclopeo": "no_aplica"}
    assert any("mínimos de la norma" in x for x in ev("exportar().proyecto.supuestos")) and "fondo 600" in pg.inner_text("#paso .tarj[data-t=cim_medidas] .esq")
    T("sola", "No, hace parte de un conjunto")
    num("viviendas", "1"); num("area_conjunto", "96")
    T("M18", "Sí"); T("M20", "Sí")                                              # dos declaraciones supuestas cambiadas a lo desfavorable
    pend = ["", "", "M18", "M20"] + ev("tarjetas().filter(t => !respondida(t)).map(t => t.id)")
    assert len(pend) == 5, pend
    T(pend[-1], "No sé")
    assert ev("tarjetas().filter(t => !respondida(t)).length") == 0
    d1 = fija()
    p1 = ev("UI.fijado.proyecto")
    assert p1["viviendas_programa"] == 1 and p1["area_construida_conjunto_m2"] == 96 and p1["declaraciones"][pend[-1]] == "no_se"
    assert next(r for r in d1["requisitos"] if r["id"] == "A1")["estado"] != "falta_dato"                # viviendas y área ya llegan al motor
    # memoria (/api/memoria): secciones 1 a 8; la luz de la correa sale de la cumbrera elegida (6 × 8 m: x → 6,00 m, y → 4,00 m)
    mem = {c: post(url, "/api/memoria", {"proyecto": p1, "cubierta": {"cumbrera": c}})["html"] for c in "xy"}
    luz = {c: re.search(r"Luz \(simplemente apoyada\)</td><td>([\d,]+) m", h).group(1) for c, h in mem.items()}
    assert all(f"<h2 id='sec-{i}'>{i}. " in h for h in mem.values() for i in range(1, 9)) and luz == {"x": "6,00", "y": "4,00"}, luz
    mp = post(url, "/api/memoria", {"proyecto": p1, "cubierta": {"cumbrera": "x"}, "pdf": True})                  # PDF con índice paginado
    assert base64.b64decode(mp["pdf_b64"])[:5] == b"%PDF-"
    assert pg.is_visible("#b-memoria")
    ok(f"memoria: /api/memoria trae las secciones 1 a 8; con cumbrera x la luz de la correa es {luz['x']} m y con cumbrera y {luz['y']} m")
    decl = [h for h in d1["explicaciones"] if any(i.startswith("requisito:") for i in h["ids"])]            # Codex MVP 3
    assert decl and all(h["titulo"] in pg.inner_text("#hallazgos") for h in decl), "una declaración desfavorable debe verse en la lista principal"
    assert pend[-1] in pg.inner_text("#faltan")                                                         # el «No sé» se ve como dato que falta
    foto("02_co_resultados", full_page=True)
    pg.click("#tablero .tile[data-e=muros]"); assert pg.is_visible("#detalle") and pg.locator("#hallazgos > li, #cumple li").count() > 0
    pg.click("#tablero .tile[data-e=muros]")
    ok(f"CO: ejemplo, {len(pend)} preguntas respondidas (una con «No sé»), fijado con firma del servidor; se ve {d1['estado_global']} con "
       f"{len(d1['explicaciones'])} hallazgos que agrupan {len(d1['hallazgos'])} resultados del motor, igual que /api/evaluar")
    con_pq = [h["n"] - 1 for h in d1["explicaciones"] if h["por_que"]]
    assert len(con_pq) >= 2, d1["explicaciones"]
    tipos = [por_que(con_pq[0], "03_co_por_que_1"), por_que(con_pq[-1], "04_co_por_que_2")]
    ok(f"CO: dos «Ver por qué» ({tipos[0]} y {tipos[1]}) dibujan los tramos y cifras que dio el motor, rotulados como borrador")
    pg.click("#hallazgos > li >> nth=0 >> [data-act=fuente]"); pg.wait_for_selector("#ficha-texto"); assert len(pg.inner_text("#ficha-texto")) > 40
    pg.click("#pq-x")
    pg.click("#hallazgos > li >> nth=0 >> [data-act=verH]")
    assert not pg.is_visible("#vres") and ev("UI.tab") is None and pg.locator("#svg .foco").count() > 0
    ok("CO: la fuente abre el pasaje literal (/api/fuente); «Ver en el plano» cierra los resultados y señala el hallazgo en el plano")
    pg.keyboard.press("Escape"); assert ev("UI.foco") and pg.locator("#svg .foco").count() > 0                  # Escape no borra el señalado
    abre(pg, "res"); pg.keyboard.press("Escape"); assert not pg.is_visible("#vres") and ev("UI.tab") is None      # Escape cierra los resultados
    # 3D completo: /visor3d en un iframe recibe el modelo de /api/modelo3d; «Girar cubierta» cambia la cumbrera y se vuelve a pedir el modelo
    assert ev("!window.THREE") and pg.locator("#tres, #b-3d").count() == 0                                         # la vista 3D vieja ya no existe
    pg.click("#b-casa3d"); pg.wait_for_selector("#det3d #f-casa3d")
    V = "document.querySelector('#f-casa3d').contentWindow.__visor"
    pg.wait_for_function(f"(() => {{ try {{ return {V}.n > 0 && !!{V}.D.meta.cubierta.cumbrera; }} catch (_) {{ return false; }} }})()", timeout=60000)
    c0, nel = ev(f"[{V}.D.meta.cubierta.cumbrera, {V}.n]")
    with pg.expect_response(lambda r: r.url.endswith("/api/modelo3d"), timeout=60000):
        pg.frame_locator("#f-casa3d").locator("#bGir").click()
    pg.wait_for_function(f"{V}.D.meta.cubierta.cumbrera != '{c0}'", timeout=30000)
    assert ev("E.cumbrera") == ev(f"{V}.D.meta.cubierta.cumbrera") != c0 and ev(f"{V}.n") > 0 and sin_desborde()
    foto("05b_co_casa3d")
    # ventana flotante de costo: lo que muestra tiene que ser lo mismo que devuelve /api/presupuesto
    pre = pg.evaluate("""async () => (await (await fetch('/api/presupuesto', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({proyecto: UI.fijado.proyecto, revision: UI.fijado.rev})})).json())""")
    assert pre["estimable"] is True and pre["total"] == pre["materiales_total"] + pre["mano_obra_total"]
    f3 = pg.frame_locator("#f-casa3d")
    assert f3.locator("#cos.on").count() == 1, "la ventana de costo no salió en el 3D"
    txt = f3.locator("#cos").inner_text()
    mil = lambda v: f"{round(v):,}".replace(",", ".")
    assert mil(pre["total"]) in txt and mil(pre["por_m2"]) in txt, (txt[:200], mil(pre["total"]))
    assert f"{pre['area_construida_m2']:,.2f}".replace(",", "@").replace(".", ",").replace("@", ".") in txt
    assert "A.I.U." in txt or "sin A.I.U." in txt or "acabados" in txt       # la ventana dice que es estimación
    f3.locator("#f-casa3d, #cos").first.screenshot(path=EV / f"{ancho}_costo3d.png")
    with pg.expect_popup() as pop:                                            # memoria de presupuesto, en ventana aparte
        f3.locator("#cos-mem").click()
    mem = pop.value                                                       # la escribe document.write cuando contesta la API
    mem.wait_for_function("document.body && document.body.innerText.includes('Memoria de presupuesto')", timeout=60000)
    assert "A.I.U." in mem.content()
    mem.close()
    with pg.expect_popup() as pop2:                                       # lista de compras, solo si se pide
        f3.locator("#cos-lis").click()
    lis = pop2.value
    lis.wait_for_function("document.body && document.body.innerText.includes('Lista de compras')", timeout=60000)
    ncomp = lis.evaluate("() => document.querySelectorAll('td.c').length")
    assert ncomp >= 5 and "mano de obra" in lis.content().lower()          # casillas para marcar; dice que no la incluye
    lis.close(); f3.locator("#cos-x").click(); assert f3.locator("#cos.on").count() == 0
    pg.click("#det-x"); assert not pg.is_visible("#det3d")
    ok(f"3D completo: «Ver la casa completa en 3D» carga /visor3d con {nel} elementos; «Girar cubierta» pasa la cumbrera de {c0} a {ev('E.cumbrera')} (E.cumbrera) y el visor recibe el modelo nuevo")
    ok(f"costo en el 3D: la ventana flotante muestra {mil(pre['total'])} {pre['moneda']} y {mil(pre['por_m2'])} por m² en {pre['area_construida_m2']:.2f} m², igual que /api/presupuesto; «Ver la memoria de presupuesto» abre la memoria y «Ver la lista de compras», una lista con casillas para marcar; la ✕ cierra la ventana")
    # «Techo»: la misma cumbrera del 3D (E.cumbrera) en planta sobre el último piso; cambiarla no invalida la revisión
    pg.click("#b-techo"); pg.wait_for_function("UI.cubP && UI.cubP.estado == 'ok'", timeout=30000)
    assert pg.locator(f"#b-techoDir-{ev('E.cumbrera')}.on").count() == 1 and pg.locator(".cub-capa rect").count() > 0
    otra = "y" if ev("E.cumbrera") == "x" else "x"
    with pg.expect_response(lambda r: r.url.endswith("/api/cubierta"), timeout=30000):
        pg.click(f"#b-techoDir-{otra}")
    pg.wait_for_function("UI.cubP && UI.cubP.estado == 'ok'", timeout=30000)
    assert ev("E.cumbrera") == otra == ev("UI.cubP.d.meta.cumbrera") and ev("vigente()") and sin_desborde()
    foto("05c_co_techo"); nco = ev("UI.cubP.d.rects.correa.length")
    # mancha de la cubierta (3-dic): clic a clic, a escuadra; se exporta como cubierta_contorno y el servidor recorta el techo
    ev("window._E0 = JSON.stringify(E)"); pg.click("#b-manchaDib-dib"); assert ev("UI.herr") == "mancha"
    X1, Y1 = ev("[Math.max(...E.nudos.map(n => n.x)), Math.max(...E.nudos.map(n => n.y))]")
    for x, y in ((0, 0), (X1, 0.03), (X1, Y1 / 2), (X1 / 2, Y1 / 2), (X1 / 2, Y1), (0.02, Y1), (0.05, 0.05)):   # los desvíos se llevan a escuadra
        ev(f"clic(null, {{x: {x}, y: {y}}}, [0, 0])")
    mc = ev("exportar().proyecto.cubierta_contorno")
    assert ev("UI.herr") == "sel" and len(mc) == 6 and all(a[0] == b[0] or a[1] == b[1] for a, b in zip(mc, mc[1:] + mc[:1])), mc
    pg.wait_for_timeout(700); pg.wait_for_function("UI.cubP && UI.cubP.estado == 'ok'", timeout=30000)
    assert ev("UI.cubP.d.meta.contorno") == mc and ev("UI.cubP.d.meta.contorno_propio") and pg.locator("#mancha").count() == 1     # el techo se arma con la mancha
    foto("05d_co_mancha"); ev("E = JSON.parse(window._E0); pinta()"); assert ev("vigente()") and not ev("E.cubMancha")
    pg.click("#b-techo"); assert not pg.is_visible("#techo")
    ok(f"Techo: el panel muestra la cumbrera del 3D; al pasarla a {otra} dibuja {nco} correas en planta (/api/cubierta) y la revisión sigue vigente; la mancha dibujada en L viaja como cubierta_contorno y el techo se arma recortado a ella")
    pg.click("#b-anillos"); pg.wait_for_function("UI.aniP && UI.aniP.estado == 'ok'", timeout=30000)
    assert pg.get_attribute("#anillos", "data-nivel") == "cim" and pg.locator(".ani-capa").count() == 1 and ev("UI.piso") == 1
    claves = ev("UI.aniP.d.niveles.map(n => n.clave)")
    pg.click(f"#b-ani-{claves[-1]}"); assert pg.get_attribute("#anillos", "data-nivel") == claves[-1] and pg.locator(".ani-capa").count() == 1
    assert "anillo" in pg.inner_text("#ani-estado") or "paño" in pg.inner_text("#ani-estado")
    # agregar vigas desde el panel (4-dic): «+ Viga» en la cimentación y «Agregar las vigas que faltan» en una losa
    ev("window._E1 = JSON.stringify(E)"); espera_ani = lambda: (pg.wait_for_timeout(500), pg.wait_for_function("UI.aniP && UI.aniP.estado == 'ok'", timeout=30000))
    pg.click("#b-ani-cim"); pg.click("#b-viga"); assert ev("UI.herr") == "viga" and ev("UI.vigaN") == "cim"
    X1, Y1 = ev("[Math.max(...E.nudos.map(n => n.x)), Math.max(...E.nudos.map(n => n.y))]")
    ev(f"clic(null, {{x: {X1 / 2}, y: 0}}, [0, 0])"); ev(f"clic(null, {{x: {X1 / 2 + 0.04}, y: {Y1}}}, [0, 0])")      # el desvío se lleva a escuadra
    vx = ev("E.datos.vigas_extra"); assert len(vx) == 1 and vx[0]["x0"] == vx[0]["x1"] and ev("E.datos.vigas_cim") == "si", vx
    espera_ani(); assert pg.locator(".mi-viga").count() == 1 and "Quitar mis vigas" in pg.inner_text("#ani-vigas")
    vc = ev("exportar().proyecto.vigas_cimentacion || []")
    assert any(abs(v["x0"] - vx[0]["x0"]) < 1e-6 and v["x0"] == v["x1"] for v in vc), vc
    pg.keyboard.press("Escape"); assert ev("UI.herr") == "sel"
    pg.click("#b-viga-quita"); assert ev("E.datos.vigas_extra") == []
    losas = [k for k in claves if k.startswith("losa")]; msg_losa = "sin losa en este ejemplo"
    if losas:
        k = losas[0]; espera_ani(); pg.click(f"#b-ani-{k}")
        lib0 = ev(f"UI.aniP.d.niveles.find(n => n.clave == '{k}').panos.filter(q => q.libres.length).length")
        if pg.locator("#b-viga-sug").count():
            pg.click("#b-viga-sug"); nv = ev(f"(E.datos.vigas_ent || {{}})['{k[4:]}'].length"); espera_ani()
            lib1 = ev(f"UI.aniP.d.niveles.find(n => n.clave == '{k}').panos.filter(q => q.libres.length).length")
            assert lib1 == 0 and ev(f"exportar().proyecto.vigas['{k[4:]}'].length") == nv, (lib0, lib1)
            msg_losa = f"{k}: {nv} viga(s) agregadas cierran los {lib0} paño(s) abiertos"
        else:
            pg.click("#b-viga"); assert ev("UI.vigaN") == k; pg.keyboard.press("Escape"); msg_losa = f"{k}: sin bordes abiertos, «+ Viga» disponible"
    ev("E = JSON.parse(window._E1); pinta()"); assert ev("vigente()")
    pg.click("#b-anillos"); assert not pg.is_visible("#anillos") and pg.locator(".ani-capa").count() == 0
    ok(f"Vigas y anillos: niveles {', '.join(claves)}; cada uno se dibuja en su piso (/api/anillos) y se cierra con el mismo botón; «+ Viga» en cimentación va a escuadra y viaja en vigas_cimentacion; {msg_losa}")
    # (f) chat
    if pg.is_visible("#b-chat"): pg.click("#b-chat")
    assert "Modo pasajes" in pg.inner_text("#chat-modo")
    with pg.expect_response(lambda r: r.url.endswith("/api/preguntar"), timeout=120000) as ri:
        pg.click("#chat [data-act=dice][data-q='¿Cada cuánto van las columnas?']")
    c = ri.value.json()
    pg.wait_for_selector("#chat .msg.ia .cita")
    assert c["modo"] == "pasajes" and c["modelo_conectado"] is False and c["resultado_motor"] and c["fuentes"]
    assert all(t.strip() in pg.inner_text("#chat .msg.ia .motor") for linea in c["resultado_motor"] for t in linea.splitlines())
    assert pg.locator("#chat .msg.ia .cita").count() == len(c["fuentes"])
    con_texto = next(i for i, f in enumerate(c["fuentes"]) if f["extracto"])
    pg.click(f"#chat .msg.ia .cita >> nth={con_texto}")
    assert c["fuentes"][con_texto]["extracto"][:60] in pg.inner_text("#chat .extracto")
    assert not any(p in pg.inner_text("#chat").lower() for p in PROHIBIDO)
    foto("06_co_chat")
    pg.click("#x-chat")                                                         # flota encima: se cierra para seguir
    ok(f"chat (modo pasajes): pega el resultado del motor y muestra {len(c['fuentes'])} pasajes; el extracto literal se abre al tocarlo")
    # columnas: proponer → editar → evaluar la alternativa → aceptar → fijar de nuevo → evaluar → comparación
    abre(pg, "mejora"); pg.wait_for_function("UI.prop && UI.prop.estado == 'ok'", timeout=120000)
    assert pg.locator("#mej button").count() == 1 and pg.locator("#prop").count() == 0                   # Mejora: un solo botón (3-dic)
    assert ev("UI.mej") == "mur" and ev("UI.pm.auto") and pg.locator("#pm").count() == 1                 # 5-dic: Revisar ya pidió las mejoras
    assert "der" in pg.get_attribute("#tab", "class").split() and pg.locator("#semaforo").count() == 0            # Mejora: panel a la derecha
    prop = post(url, "/api/proponer", {"proyecto": p1})
    assert prop["columnas"] and all(k["bx"] and k["by"] for k in prop["columnas"])                       # cada una con su sección
    pg.wait_for_function("UI.pm.estado != 'esperando'", timeout=300000)      # la de Revisar: muros + columnetas del programa y consejos de IA
    pedidos = []; pg.on("request", lambda r: r.url.endswith("/api/mejorar_ia") and pedidos.append(r))
    pg.click("#b-mej-ia")                                           # dibuja la propuesta que ya llegó, sin pedirla otra vez
    pg.wait_for_selector("#pm-lista, #pm-nada, #pm-error", timeout=300000)
    MI = ev("UI.pm.d"); n = len(MI["columnas"])
    assert not pedidos and ev("UI.capaM"), pedidos
    assert n > 0 and "Arregla" in pg.inner_text("#mej-resumen"), (n, MI["mensaje"])
    assert pg.is_visible("#mej-aviso-ia") and "Recomendaciones de IA" in pg.inner_text("#mej-aviso-ia") and pg.is_visible("#ia-sin-consejos")   # sin modelo: sin consejos, dicho
    assert ev("E.columnas.length") == 0 and ev("vigente()") and not errores, errores                    # proponer no toca el plano
    foto("07_co_alternativa", full_page=True)
    pg.click("#b-acepta-m")
    assert len(ev("E.columnas")) == n and all(k["origen"] == "usuario" and k["bx"] and k["by"] for k in ev("E.columnas")) and not ev("vigente()")
    assert "fije de nuevo" in pg.inner_text("#aviso") and ev("E.supuestos.length") == 1
    d2 = fija()
    assert MI["resultado_candidato"]["estado_global"] == d2["estado_global"] and len(MI["resultado_candidato"]["hallazgos"]) == len(d2["hallazgos"])
    assert len(ev("UI.fijado.proyecto.columnas")) == n and any("columna" in s for s in ev("UI.fijado.proyecto.supuestos"))
    foto("08_co_tras_columnas", full_page=True)
    ok(f"CO: «Mejorar con IA» propone {len(MI['acciones'])} cambio(s) de muros y {n} columnetas, revisados por el motor sin tocar el plano; aceptados quedan como dato del usuario, "
       f"se fija de nuevo y el motor da {d2['estado_global']} con {len(d2['hallazgos'])} hallazgos, igual que el candidato")
    # (g) guardar y volver a abrir
    abre(pg, "datos")
    with pg.expect_download() as di:
        pg.click("#b-guardar")
    archivo = EV / f"{ancho}_proyecto_guardado.json"
    di.value.save_as(archivo)
    guardado = json.loads(archivo.read_text(encoding="utf-8"))
    assert guardado["proyecto"] == ev("UI.fijado.proyecto") and guardado["extra"]["datos"]["ladrillo"] == "macizo"
    inicio(pg); pg.set_input_files("#f-abrir", archivo); pg.wait_for_selector("#aviso")
    assert "Proyecto abierto desde un archivo" in pg.inner_text("#aviso") and not ev("!!UI.fijado") and not ev("E.vanosRev")
    abierto = ev("exportar().proyecto")
    assert tramos(abierto) == tramos(guardado["proyecto"])
    for k in ("pais", "ubicacion", "pisos", "uso", "tipologia", "niveles", "tipo_cubierta", "declaraciones", "viviendas_programa", "area_construida_conjunto_m2", "diafragmas", "supuestos"):
        assert abierto.get(k) == guardado["proyecto"].get(k), k
    assert ev("E.datos.ladrillo") == "macizo" and ev("E.vanos.every(v => v.conf)")
    d3 = fija()
    assert (d3["estado_global"], len(d3["hallazgos"]), len(d3["explicaciones"])) == (d2["estado_global"], len(d2["hallazgos"]), len(d2["explicaciones"]))
    ok("guardar y abrir: el proyecto.json guardado se vuelve a abrir con la misma geometría y datos, exige fijar de nuevo y da el mismo resultado")
    # (d) editar después de fijar invalida
    abre(pg, "mejora"); ev("cambia(() => { E.datos.ladrillo = E.datos.ladrillo; })")      # cualquier cambio vence la revisión: Mejora se cierra sola
    assert not ev("vigente()") and ev("UI.tab") is None and not pg.is_visible("#tab")
    T("ladrillo", "Bloque de concreto")
    cierra(pg)
    assert "ambar" in pg.get_attribute("#semaforo", "class") and "cambió" in pg.inner_text("#semaforo") and not pg.get_attribute("#semaforo", "data-estado")
    assert pg.locator("#b-ver-res, #t-mejora").count() == 0 and pg.is_disabled("#b-lamina") and pg.is_disabled("#b-memoria")    # sin resultado vigente no hay Mejora, lámina ni memoria
    ev("UI.tab = 'res', pinta()")                     # la ventana de resultados ya no se ofrece con el plano cambiado; se abre a mano para ver cómo se ve
    assert pg.is_visible("#caducado") and pg.is_disabled("#vres-c .viejo [data-act=pq] >> nth=0") and pg.is_disabled("#vres-c .viejo [data-act=informe]")
    pg.click("#vres-x")
    inicio(pg); ejemplo(pg, "#b-ejd")
    abre(pg, "datos")
    dg = ev("diagonales().map(m => m.id)")
    assert dg and pg.locator("#bloq li").count() == 0 and any("inclinado" in t for t in pg.locator("#advertencias li").all_inner_texts()) and not pg.is_disabled("#b-guardar")
    foto("09_inclinado_advertencia")
    # ejes automáticos (4-dic): salen de los muros a escuadra; el inclinado no da eje
    assert ev("document.querySelectorAll('#ejes circle').length") >= 4 and ev("ejes(E).x.length + ejes(E).y.length") == ev("document.querySelectorAll('#ejes circle').length")
    # puerta en el muro inclinado (4-dic): sus bordes reciben columna automática y viaja al motor en muros_inclinados[].vanos
    ev(f"(() => {{ const m = E.muros.find(m => m.id == '{dg[0]}'), id = creaVano(E, m, geo(E, m).L / 2, 'puerta'); E.vanos.find(v => v.id == id).conf = true; E.rev = ++REV; autoCols(); }})()")
    pg.wait_for_function(f"""(() => {{ const m = E.muros.find(m => m.id == '{dg[0]}'), g = geo(E, m), v = E.vanos.find(v => v.muro == m.id);
      const s = E.columnas.filter(c => c.piso == m.piso && Math.abs(-(c.x - g.a.x) * g.uy + (c.y - g.a.y) * g.ux) < .06).map(c => (c.x - g.a.x) * g.ux + (c.y - g.a.y) * g.uy);
      return [v.d, v.d + v.w].every(b => s.some(q => Math.abs(q - b) < .02)) && !s.some(q => q > v.d + .05 && q < v.d + v.w - .05); }})()""", timeout=30000)
    dI = fija()                                                                 # ya no bloquea: se revisa sin el muro inclinado y se dice
    inc = ev("UI.fijado.proyecto.muros_inclinados")
    assert len(inc[0].get("vanos", [])) == 1 and {f"{dg[0]}~1", f"{dg[0]}~2"} <= {c["ambito"] for c in dI["chequeos"]}, [c["ambito"] for c in dI["chequeos"]]
    sI = ev("UI.fijado.proyecto.supuestos")
    assert any(s.startswith("ADVERTENCIA") and all(i in s for i in dg) for s in sI) and all(len(s) <= 300 for s in sI), sI
    assert all(m["piso"] and (abs(m["x0"] - m["x1"]) < 1e-6 or abs(m["y0"] - m["y1"]) < 1e-6) for m in ev("UI.fijado.proyecto.muros"))
    assert sorted(m["id"] for m in ev("UI.fijado.proyecto.muros_inclinados")) == sorted(dg)      # el inclinado viaja al motor aparte
    assert any(c["ambito"].split("~")[0] in dg for c in dI["chequeos"]) and "pieza_inclinados" not in dI.get("piezas_sin_liberar", []), dI.get("piezas_sin_liberar")      # casos aprobados (2-dic)
    ok(f"editar después de fijar deja el resultado vencido y sus botones deshabilitados; un muro inclinado ya no bloquea: va a «La app completará esto sola», "
       f"viaja en muros_inclinados, el motor revisa sus columnas ({dI['estado_global']}) y queda la ADVERTENCIA en proyecto.supuestos; ejes automáticos dibujados; una puerta en el muro inclinado recibe columna en sus dos bordes y parte el muro en dos tramos revisados")

    # ------------------------------------------------------------ (a2) propuesta de muros: un programa elige, el motor evalúa, la persona acepta
    inicio(pg); ejemplo(pg)
    pg.wait_for_function("E.columnas.length > 0", timeout=30000); pg.wait_for_timeout(1500)        # que lleguen las automáticas antes de borrarlas
    ev("E.columnas.map(c => c.id).forEach(id => borraSel({k: 'c', id}))"); pg.wait_for_timeout(1000)       # sin columnas: la propuesta de muros parte de 0 m (como antes de las automáticas)
    ev("E.datos.cim_auto = true, responde('cim_medidas', {b_mm: 300, h_mm: 300, fondo_mm: 600, sobresale_mm: 80}), responde('vigas_cim', 'si')")
    d4b = fija(); assert any(k["metodo"] == "co_cimentacion_malla" and k["estado"] == "hallazgo" for k in d4b["chequeos"])   # anillo de 5,70 m
    assert pg.is_visible("#cero-muros")                                         # sin columnas sale 0 m y se explica por qué
    abre(pg, "mejora"); pg.click("#b-mej-ia"); pg.wait_for_selector("#pm-lista, #pm-nada, #pm-error", timeout=300000)
    na = pg.locator("#pm-lista li").count()
    pg.click("#pm-det summary")
    assert na >= 1 and pg.locator("#svg .pm-linea").count() >= 1 and pg.is_visible("#pm-res") and ("ya no encuentra falta de muros" in pg.inner_text("#pm-msj") or "todavía falta muro" in pg.inner_text("#pm-msj"))
    assert not ev("UI.pm.d.arquitectura").__len__()                             # reglas de arquitectura: el conjunto propuesto las cumple
    cand = ev("UI.pm.d.resultado_candidato.regla_por_direccion.map(f => [f.piso, f.direccion, f.tiene, f.falla])")
    assert ev("UI.pm.d.acciones.filter(a => a.tipo == 'viga_cimentacion').length") >= 1 and ev("UI.pm.d.resultado_candidato.chequeos.find(k => k.metodo == 'co_cimentacion_malla').estado") == "cumple_requisito"
    foto("08b_co_propuesta_muros", full_page=True)
    n0 = ev("[E.muros.length, E.columnas.length, E.vanos.length]"); pg.click("#b-acepta-m"); n1 = ev("[E.muros.length, E.columnas.length, E.vanos.length]")
    assert (n1[0] > n0[0] or n1[2] > n0[2]) and n1[1] > n0[1] and not ev("vigente()") and "ya están en su plano" in pg.inner_text("#aviso")
    d5 = fija()                                                                 # el plano aceptado, fijado de nuevo, da lo que el motor dijo del candidato
    assert next(k for k in d5["chequeos"] if k["metodo"] == "co_cimentacion_malla")["estado"] == "cumple_requisito" and ev("E.datos.vigas_extra.length") >= 1
    # con las reglas de arquitectura (2-dic) el programa ya no parte cuartos de 4 m en franjas de 2 m: puede quedar falta de muro
    assert [[f["piso"], f["direccion"], f["tiene"], f["falla"]] for f in d5["regla_por_direccion"]] == cand, (cand, d5["regla_por_direccion"])
    cierra(pg); assert not pg.is_visible("#menu-det")
    pg.click("#b-det"); assert pg.is_visible("#menu-det"); hrefs = pg.locator("#menu-det [data-act=verDet]").evaluate_all("l => l.map(a => a.dataset.href)")
    pg.click("#menu-det [data-act=verDet] >> nth=1"); pg.wait_for_selector("#det3d iframe"); assert not pg.is_visible("#menu-det")
    assert "embed=1" in pg.get_attribute("#det3d iframe", "src") and "esc=aberturas" in pg.get_attribute("#det3d iframe", "src"); pg.click("#det-x")
    assert hrefs[0] == "/detalles?pais=CO&pisos=2&esc=muro" and len(hrefs) == 6
    assert ev("fetch('/detalles?pais=CO&pisos=2&esc=aberturas').then(r => r.status)") == 200
    lam = ev("api('/api/lamina', {proyecto: UI.fijado.proyecto}).then(r => r.ok && r.d.html)")
    assert lam and all(t in lam for t in ("Plantas con columnas", "Planta de cimentación", "casos_aprobados", "No es un plano para construir", "/detalles?pais=CO&pisos=2&esc=juntas"))
    ok(f"CO: propuesta de muros y vigas intermedias de cimentación ({na} cambio(s)) dibujada en verde y evaluada por el motor; aceptada pasa al plano, se fija de nuevo y la regla de muros coincide con la del candidato ({sum(1 for f in cand if f[3])} fila(s) con falta)")

    # ------------------------------------------------------------ (b) dibujo a mano
    inicio(pg); pg.click("#b-blanco"); pg.wait_for_selector("#svg")
    assert ev("UI.herr") == "muro"                                              # el lienzo en blanco empieza con la herramienta Muro
    for a, b in (((0, 0), (4, 0)), ((4, 0), (4, 3)), ((4, 3), (0, 3)), ((0, 3), (0, 0))):
        pg.click("#h-muro"); clic(*a); clic(*b)
    assert ev("[E.muros.length, E.nudos.length]") == [4, 4]
    # columnas automáticas: el servidor (/api/columnas_auto) las pone en las esquinas (y donde la separación lo pide); se dibujan en azul claro
    auto = lambda: sorted((c["x"], c["y"]) for c in ev("E.columnas.filter(c => c.auto)"))
    pg.wait_for_function("E.columnas.filter(c => c.auto).length >= 4", timeout=30000)
    esq = {(0, 0), (4, 0), (4, 3), (0, 3)}
    assert esq <= set(auto()) and ev("E.columnas.every(c => c.auto && c.bx && c.by)") and pg.locator("#svg rect[fill='#6c9fd6']").count() == len(auto())
    # puerta nueva: al colocarla se abre su ventana de medidas; sus bordes reciben columnas automáticas
    pg.click("#h-puerta"); clic(4, 1.5)
    assert pg.is_visible("#pop") and "Puerta" in pg.inner_text("#pop")
    pg.click("#pop-ok")
    pu = ev("E.vanos.find(v => v.tipo == 'puerta')"); assert pu["conf"] is True
    bordes = sorted([round(pu["d"], 3), round(pu["d"] + pu["w"], 3)])                 # el muro x = 4 va de y = 0 a y = 3: d se mide desde y = 0
    pg.wait_for_function("ys => ys.every(y => E.columnas.some(c => c.auto && c.x == 4 && Math.abs(c.y - y) < .01))", arg=bordes, timeout=30000)
    foto("10a_columnas_auto")
    # nudos con columna sin punto blanco; osnap a columnas (también a las de tramo, que parten su muro); columna de tramo que se desliza sobre su muro
    assert ev("E.nudos.filter(n => !E.columnas.some(c => c.piso == n.piso && c.x == n.x && c.y == n.y)).length") == pg.locator("#svg circle[fill='#fff']:not(.eje)").count() == 0
    yb = bordes[0]; mx = ev("E.muros.find(m => { const g = geo(E, m); return g.a.x == 4 && g.b.x == 4; }).id")
    a = ev("p => ajusta(p)", {"x": 4.03, "y": yb + 0.03})
    assert a["por"] == "columna" and (a["x"], a["muro"]) == (4, mx) and abs(a["y"] - yb) < .01 and abs(a["s"] - yb) < .01, a
    pg.click("#h-muro"); pg.mouse.move(*px(4.03, yb + 0.03)); pg.mouse.move(*px(4.02, yb + 0.02))
    assert pg.locator("#svg rect.osnap").count() == 1 and pg.locator("#svg path.osnap").count() == 0      # cuadrado: se pega a la columna
    pg.mouse.move(*px(1, 0.02)); assert pg.locator("#svg path.osnap").count() == 1                         # aspa: sobre un muro
    pg.mouse.move(*px(2.2, 1.7)); assert pg.locator("#svg .osnap").count() == 0                            # grilla: sin marcador
    pg.keyboard.press("Escape"); pg.click("#h-sel")
    ci = ev("y => E.columnas.find(c => c.x == 4 && Math.abs(c.y - y) < .01).id", yb)
    a, b = px(4, yb), px(4.6, yb - 0.5)
    pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move(*px(4.3, yb - 0.25), steps=3); pg.mouse.move(*b, steps=3); pg.mouse.up()
    c = ev(f"E.columnas.find(c => c.id == '{ci}')")
    assert c["x"] == 4 and abs(c["y"] - (yb - 0.5)) < .01 and c["auto"] is False, c                         # se queda en su muro y pasa a ser del usuario
    pg.click("#b-des"); assert abs(ev(f"E.columnas.find(c => c.id == '{ci}').y") - yb) < .01
    pg.wait_for_timeout(600)
    ok("osnap: el ajuste se pega a una columna de tramo (por: columna, con su muro y s) y se marca con un cuadrado; sobre un muro, aspa; en la grilla, nada; "
       "una columna de tramo arrastrada se desliza sobre su muro; los nudos con columna no dibujan el punto blanco")
    ok(f"columnas automáticas: tras dibujar 4 muros aparecen en las 4 esquinas; la puerta abre sus medidas al colocarla y sus dos bordes reciben columna ({len(auto())} automáticas, en azul claro)")
    # mover un muro: arrastrar el muro x = 0 hasta x = -0,5 lo traslada entero; los muros unidos se estiran y las columnas automáticas lo siguen
    pg.click("#h-sel")
    a, b = px(0, 1.5), px(-0.5, 1.5)
    pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move((a[0] + b[0]) / 2, a[1], steps=3); pg.mouse.move(*b, steps=3); pg.mouse.up()
    assert sorted((n["x"], n["y"]) for n in ev("E.nudos")) == [(-0.5, 0), (-0.5, 3), (4, 0), (4, 3)]
    assert sorted(round(x, 3) for x in ev("E.muros.map(m => geo(E, m).L)")) == [3, 3, 4.5, 4.5]
    pg.wait_for_function("E.columnas.filter(c => c.auto && c.x == -0.5).length == 2", timeout=30000)
    pg.click("#b-des"); assert sorted((n["x"], n["y"]) for n in ev("E.nudos")) == [(0, 0), (0, 3), (4, 0), (4, 3)]
    pg.wait_for_timeout(600); assert esq <= set(auto())
    pg.click("#b-casa3d"); pg.wait_for_selector("#det3d #f-casa3d")
    pg.wait_for_function("(() => { try { return document.querySelector('#f-casa3d').contentWindow.__visor.n > 0; } catch (_) { return false; } })()", timeout=60000)
    pg.click("#det-x")
    ok("mover muro: arrastrado con Seleccionar se traslada entero, perpendicular a sí mismo; los muros unidos pasan de 4,00 a 4,50 m, las columnas automáticas lo siguen y «Deshacer» lo devuelve; «Casa completa 3D» de la barra del lienzo carga el visor sin fijar")
    pg.click("#h-ventana"); clic(1, 0)                                         # en (2, 0) hay columna automática (muro de 4 m > 3,60 m)
    assert pg.is_visible("#pop") and "Ventana" in pg.inner_text("#pop"); pg.click("#pop [data-act=popNo]")      # se abre al colocarla; se cierra sin confirmar
    v = ev("E.vanos.find(v => v.tipo == 'ventana')"); assert v["conf"] is False and v["muro"] == ev("E.muros[0].id")
    medidas(*ev("(() => { const v = E.vanos.find(v => v.tipo == 'ventana'), g = geo(E, W(E, v.muro)); return en(g, v.d + v.w / 2); })()"))
    assert "Ventana" in pg.inner_text("#pop")
    pg.fill("#pop [data-p=w]", "1,00"); pg.fill("#pop [data-p=alf]", "1,00"); pg.click("#pop-ok")
    v = ev("E.vanos.find(v => v.tipo == 'ventana')"); assert v["conf"] is True and v["w"] == 1 and v["alf"] == 1
    pg.click("#h-muro"); clic(5, 3.05); clic(1, 3.05); pg.click("#h-sel")                               # muro montado sobre el de y = 3
    pg.wait_for_timeout(1000)                                                   # que llegue la respuesta de columnas automáticas
    n = int(pg.inner_text("#n-rep")); assert n >= 1
    pg.click("#b-rep"); pasos = pg.locator("#rep-card ol li").all_inner_texts(); assert any("se monta" in p or "sin estar unido" in p for p in pasos), pasos
    foto("10_reparacion"); assert ev("planReparacion(E).pasos.length") == n     # nada cambia hasta aceptar
    ev("responde('altura', 3)")                                                 # Codex MVP 6: se responde un dato con la propuesta abierta
    pg.wait_for_timeout(1000)
    pg.click("#rep-ok")
    assert ev("planReparacion(E).pasos.length") == n and pg.is_visible("#rep-card") and "no se aplicó" in pg.inner_text("#aviso") and ev("E.datos.altura") == 3
    pg.click("#rep-ok")
    assert ev("E.datos.altura") == 3                                            # la reparación aceptada no deshace la respuesta posterior
    assert ev("planReparacion(E).pasos.length") == 0 and not pg.is_visible("#rep-card")
    T("tipologia", "Sí"); T("uso", "Sí, solo vivienda"); ev("responde('ubicacion', ubic('CO').map((u, i) => [u, i]).filter(([u]) => u.ok)[1][1])"); T("pisos", "1 piso"); num("altura", "2,4"); num("espesor", "12")
    T("contorno", "No")                                                         # el contorno se supone solo si la persona no lo niega
    pg.wait_for_timeout(1000)
    d4 = fija(boton="#b-revisar")                                               # el botón flotante «Revisar mi casa» hace lo mismo que el del panel
    assert d4["condicionados"] and "SUPUESTO" in pg.inner_text("#condicionados") and "No confirmado" in pg.inner_text("#condicionados")   # Codex MVP 4: sin contorno
    assert ev("UI.fijado.proyecto.vanos.length") == 2 and ev("UI.fijado.proyecto.columnas.length") == ev("E.columnas.filter(c => c.auto).length") > 4
    foto("11_a_mano_resultados", full_page=True)
    ok(f"a mano: recinto de 4 muros con dos clics cada uno, ventana con un clic y editada con {'pulsación larga' if movil else 'clic derecho'}, "
       f"solape reparado al aceptar ({len(pasos)} cambios); fijado y evaluado: {d4['estado_global']}, {len(d4['explicaciones'])} hallazgos")

    # ------------------------------------------------------------ (c) Perú
    inicio(pg); ejemplo(pg, pais="PE")
    assert ev("E.pais") == "PE" and "viviendas" not in ev("tarjetas().map(t => t.id)")
    T("suelo", "Perfil S1")
    pg.wait_for_function("E.columnas.some(c => c.auto)", timeout=30000)
    columna(0, 0, "15", "25"); columna(0, 4, "15", "25")
    pg.wait_for_function("!E.columnas.some(c => c.auto && c.piso == 1 && c.x == 0 && (c.y == 0 || c.y == 4))", timeout=30000)   # la de la persona reemplaza a la automática del piso 1
    assert ev("E.columnas.filter(c => !c.auto).map(c => [c.bx, c.by, c.origen])") == [[0.15, 0.25, "usuario"]] * 2
    d5 = fija()
    assert ev("UI.fijado.proyecto.perfil_suelo") == "S1" and len(ev("UI.fijado.proyecto.columnas")) == ev("E.columnas.length") and "requisitos" not in d5
    assert d5["regla"]["estado"] in ("cumple_requisito", "no_cumple_requisito", "condicionado"), d5["regla"]              # con S1 la regla sí se evalúa
    texto = pg.inner_text("#vres-c")
    assert "NSR" not in texto and "Título E" not in texto                                               # nada de Colombia en Perú
    abre(pg, "mejora"); pg.click("#b-mej-ia"); pg.wait_for_selector("#pm-lista, #pm-nada, #pm-error", timeout=300000)      # Perú: propuesta con la metodología colombiana, avisada
    assert pg.is_visible("#mej-pe") and "metodología colombiana" in pg.inner_text("#mej-pe")
    foto("12_pe_resultados", full_page=True)
    ok(f"PE: ejemplo con suelo S1 y dos columnas a mano; el motor da {d5['estado_global']} (regla: {d5['regla']['estado']}); propuesta de columnas y muros con la metodología colombiana, avisada en pantalla")
    # el servidor no responde: error visible y ningún resultado
    T("ladrillo", "Bloque de concreto")
    pg.route("**/api/evaluar", lambda r: r.abort())
    limpios = len(errores)
    abre(pg, "datos"); pg.click("#b-fijar"); pg.wait_for_selector("#semaforo.rojo")
    assert "No hay resultado" in pg.inner_text("#semaforo") and not pg.get_attribute("#semaforo", "data-estado")
    pg.click("#b-ver-res"); pg.wait_for_selector("#res-error")
    assert pg.is_visible("#error-servidor") and "no responde" in pg.inner_text("#error-servidor") and not pg.is_visible("#dictamen") and not pg.is_visible("#hallazgos")
    foto("13_servidor_no_responde")
    pg.unroute("**/api/evaluar"); pg.wait_for_timeout(200)
    assert all("Failed to load resource" in e or "ERR_FAILED" in e for e in errores[limpios:]), errores[limpios:]
    del errores[limpios:]                                                                               # el único error de consola admitido: la petición cortada a propósito
    with pg.expect_response(lambda r: r.url.endswith("/api/evaluar"), timeout=120000) as ri:
        pg.click("[data-act=reevaluar]")
    pg.wait_for_selector("#dictamen"); contrasta(ri.value)
    ok("si el servidor no responde hay un error visible y ningún resultado; al volver, «Intentar de nuevo» evalúa")

    # ------------------------------------------------------------ plano real de Neiva: se abre, se fija sin reparar y da lo mismo que por la API
    neiva = AQUI.parent / "05_demo" / "plano_neiva" / "proyecto.json"
    orig = json.loads(neiva.read_text(encoding="utf-8"))
    ref = motor(url, orig)
    inicio(pg); a_pais(pg, "CO"); pg.set_input_files("#f-abrir", neiva); pg.wait_for_selector("#aviso"); abre(pg, "datos")
    assert ev("[E.muros.length, E.columnas.length, E.muros.filter(m => dirDe(geo(E, m)) == 'D').length]") == [len(orig["muros"]), len(orig["columnas"]), 0]
    assert not pg.is_visible("#n-rep") and ev(REPARA) == {"pasos": 0, "manual": 0, "tuerce": [], "lejos": []}        # nada que reparar: el motor lo acepta
    assert sin(ev("exportar().proyecto"), "vanos_revisados") == sin(orig, "vanos_revisados")                          # ningún campo perdido ni cambiado
    t = pg.inner_text("#del-archivo")
    assert all(k in t for k in ("vigas_cimentacion", "losa_aligerada", "2 vacío(s)", "tal como viene")) and (ev("UI.verCambiar = true, irA('cim_medidas')"), "ancho_mm" in pg.inner_text("#cim-ciclopeo"))[1]
    assert pg.locator("#svg .vacio-arch").count() == 2                                                               # los vacíos de la losa se ven en el plano
    foto("15_neiva_abierto")
    assert ev("tarjetas().filter(t => t.obl && !respondida(t)).map(t => t.id)") == []                                # el archivo trae todo lo necesario
    dN = fija()                                                                                                      # solo: casilla de vanos revisados y nombre
    assert sin(ev("UI.fijado.proyecto")) == sin(orig)
    assert RESUMEN(dN) == RESUMEN(ref) and DETALLE(dN) == DETALLE(ref), (RESUMEN(dN), RESUMEN(ref))
    foto("16_neiva_resultados", full_page=True)
    ok(f"Neiva (plano real, {len(orig['muros'])} muros y {len(orig['columnas'])} columnas): se abre y se fija sin reparar; pantalla = API: {dN['estado_global']}, "
       f"{len(dN['hallazgos'])} hallazgos del motor, requisitos por estado {dict(RESUMEN(dN)[2])}")
    # mover un muro con vigas de cimentación guardadas: se invalida a la vista, no en silencio; y la reparación nunca tuerce un muro
    ev("cambia(() => { const m = E.muros[0], n = N(E, m.b), x = dirDe(geo(E, m)) == 'X'; mueveNudo(E, n, n.x + (x ? .05 : 0), n.y + (x ? 0 : .05)); })")
    abre(pg, "datos"); assert "vigas de cimentación" in pg.inner_text("#arch-pend") and "contorno de la losa" in pg.inner_text("#arch-pend")
    assert any("ya no corresponden" in x for x in pg.locator("#bloq li").all_inner_texts())
    pg.click("#b-guardar"); assert "No se guardó" in pg.inner_text("#aviso")
    rp = ev(REPARA); assert rp["tuerce"] == [] and rp["lejos"] == [], rp
    abre(pg, "datos"); pg.click("#b-quitar-arch")
    assert "vigas de cimentación" in pg.inner_text("#arch-quitados") and not pg.is_visible("#arch-pend")
    q = ev("exportar().proyecto"); assert "vigas_cimentacion" not in q and "diafragmas" not in q and q["losa_aligerada"] == orig["losa_aligerada"] and q["cimentacion"] == orig["cimentacion"]
    pg.click("#b-des"); assert pg.is_visible("#arch-pend")                                                           # deshacer devuelve los datos del archivo
    pg.click("#b-des"); assert sin(ev("exportar().proyecto"), "vanos_revisados") == sin(orig, "vanos_revisados") and not pg.is_visible("#arch-pend")
    # un solape de verdad (lo que el motor rechaza) sí se ofrece reparar, sin torcer ni mover más de 5 cm
    ev("""cambia(() => { const m = E.muros.find(m => dirDe(geo(E, m)) == 'X' && geo(E, m).L > 1), g = geo(E, m), a = {id: nid(E, 'N'), piso: m.piso, x: r3(g.a.x + .2), y: r3(g.a.y + .03)}, b = {id: nid(E, 'N'), piso: m.piso, x: r3(g.b.x + .4), y: r3(g.b.y + .03)};
        E.nudos.push(a, b); E.muros.push({id: nid(E, 'M'), piso: m.piso, a: a.id, b: b.id, est: true, origen: 'usuario'}); })""")
    rp = ev(REPARA); assert rp["pasos"] >= 1 and rp["tuerce"] == [] and rp["lejos"] == [], rp
    assert int(pg.inner_text("#n-rep")) == rp["pasos"]
    ok(f"Neiva editado: mover un muro deja pendientes a la vista las vigas de cimentación y la losa del archivo (bloquea fijar y guardar; quitarlos queda anotado; deshacer los devuelve); "
       f"un solape real ofrece {rp['pasos']} paso(s) de reparación ({rp['manual']} manual(es)), ninguno tuerce un muro ni mueve un extremo más de 5 cm")

    # ------------------------------------------------------------ lectura (lo que devuelve /api/leer) → editor
    lectura = EV / "lectura_de_prueba.json"
    lectura.write_text(json.dumps(LECTURA, ensure_ascii=False, indent=1), encoding="utf-8")
    inicio(pg); a_pais(pg, "CO"); pg.set_input_files("#f-abrir", lectura); pg.wait_for_selector("#aviso")
    assert ev("[E.pais, E.muros.length, E.vanos.length, E.vanos[0].conf, E.muros[1].origen]") == ["CO", 4, 1, False, "sin_cota"]
    # revisar sin confirmar nada: solo bloquea la ubicación (no se supone); el resto lo completa la app y queda en proyecto.supuestos
    idv, idm = ev("[E.vanos[0].id, E.muros[1].id]")
    pg.wait_for_function("E.columnas.some(c => c.auto)", timeout=30000); pg.wait_for_timeout(500)      # las automáticas llegan del servidor
    abre(pg, "datos"); b = pg.locator("#bloq li").all_inner_texts()
    assert len(b) == 1 and "Dónde queda el lote" in b[0] and pg.is_visible("#falta-dato") and pg.locator("#datos-resumen .tarj[data-t=ubicacion]").count() == 1, b
    adv = " ".join(pg.locator("#advertencias li").all_inner_texts())
    assert idv in adv and idm in adv and "columna(s) las puso la app" in adv, adv
    foto("14_lectura_sin_confirmar")
    pg.select_option("#datos-resumen [data-ub='0']", "Meta"); pg.select_option("#datos-resumen [data-ub='1']", "Villavicencio")
    assert not pg.is_visible("#falta-dato") and pg.locator("#bloq li").count() == 0
    dL = fija()
    sL = ev("UI.fijado.proyecto.supuestos")
    assert any(idv in s and "no confirmadas" in s for s in sL) and any(idm in s and "sin cota" in s for s in sL), sL
    assert any("todas las puertas y ventanas" in s for s in sL) and any("puestas por la app" in s and "E.4.3" in s for s in sL) and all(len(s) <= 300 for s in sL), sL
    assert ev("[E.vanos.every(v => v.conf), E.muros.every(m => m.origen != 'sin_cota'), E.vanosRev]") == [True, True, True]
    ok(f"lectura de un bosquejo (formato de /api/leer) revisada sin confirmar nada: solo pidió la ubicación; el vano sin medidas, el muro sin cota, la lista de vanos y "
       f"las columnas automáticas van a «La app completará esto sola» y a proyecto.supuestos ({len(sL)} líneas); el motor da {dL['estado_global']}")
    assert sin_desborde()
    assert not errores, errores
    ctx.close()


def codex_mvp(pg, ev, url):
    """Hallazgos de REVISION_CODEX_MVP_ronda1.md que viven en el navegador, reproducidos con las funciones reales del front."""
    ev("conCat('CO')")
    pg.wait_for_function("!!CATS.CO")
    # 1 · abrir un proyecto con un tramo de carga y uno divisorio a los lados de una puerta conserva la función de cada tramo
    base = {"version": 1, "pais": "CO", "pisos": 1, "niveles": {"1": {"altura_libre": 2.4, "t": 0.12}}, "columnas": [],
            "vanos": [{"id": "V1", "piso": 1, "tipo": "puerta", "x0": 1, "y0": 0, "x1": 1.9, "y1": 0, "alto": 2.1, "origen": "cota"}]}
    tramo = lambda i, x0, x1, est: {"id": i, "piso": 1, "x0": x0, "y0": 0, "x1": x1, "y1": 0, "estructural": est, "origen": "cota"}
    abre = "p => { try { const M = importar(p).M; return exportar(M).proyecto.muros.map(m => [m.x0, m.x1, m.estructural]); } catch (e) { return e.message; } }"
    r = ev(abre, {**base, "muros": [tramo("A", 0, 1, True), tramo("B", 1.9, 2.9, False)]})
    assert r == [[0, 1, True], [1.9, 2.9, False]], r                                                     # cada tramo vuelve con su función (antes: se rechazaba)
    r = ev(abre, {**base, "muros": [tramo("A", 0, 1, True), tramo("B", 1.9, 2.9, True)]})
    assert r == [[0, 1, True], [1.9, 2.9, True]], r                                                      # con la misma función sí se abre, igual que estaba
    r = ev(abre, {**base, "vanos": [], "muros": [tramo("A", 0, 1, True), tramo("B", 1, 2, False)]})
    assert r == [[0, 1, True], [1, 2, False]], r                                                         # sin vano en medio cada tramo conserva su función
    # 2 · la reparación que une dos tramos en línea conserva la medida sin confirmar y lo dice
    r = ev("""() => { const M = nuevo('CO'); M.nudos = [[0, 0], [2, 0], [2.08, 0]].map(([x, y], i) => ({id: 'N' + (i + 1), piso: 1, x, y}));
        M.muros = [{id: 'M1', piso: 1, a: 'N1', b: 'N2', est: true, origen: 'cota'}, {id: 'M2', piso: 1, a: 'N2', b: 'N3', est: true, origen: 'sin_cota'}];
        const P = planReparacion(M); return {txt: P.pasos.map(p => p.texto), muros: P.M.muros.map(m => [m.id, m.origen])}; }""")
    assert r["muros"] == [["M1", "sin_cota"]] and "queda sin confirmar" in r["txt"][0], r
    # 5 · una lectura que llega después de empezar otro plano no lo sustituye: se ofrece aparte
    pendientes = []
    pg.route("**/api/leer", lambda ruta: pendientes.append(ruta))
    pg.route("**/api/indagar", lambda ruta: ruta.fulfill(status=200, content_type="application/json",
             body=json.dumps({"ve": "Veo una planta", "pisos": [1], "preguntas": [{"id": "q1", "q": "¿La calle está abajo?", "op": ["Sí", "No"]}]})))
    ev("SALUD.modelo.conectado = true, void leeFoto(new File(['x'], 'bosquejo.png', {type: 'image/png'}))")
    pg.wait_for_selector("#indaga #b-ind-leer:not([disabled])")                                         # antes de leer, la IA pregunta (3-dic)
    ev("SALUD.modelo.conectado = false")
    assert "Veo una planta" in pg.inner_text("#indaga") and ev("UI.indaga.resp.f_pisos") == "Solo el piso 1"
    pg.click("#indaga button:text-is('Sí')"); pg.click("#b-ind-leer")
    pg.wait_for_function("UI.ocupado == 'foto'"); pg.unroute("**/api/indagar")
    for _ in range(50):
        if pendientes: break
        pg.wait_for_timeout(100)
    from urllib.parse import unquote
    cx = json.loads(unquote(pendientes[0].request.headers["x-contexto"]))
    assert cx["piso"] == 1 and {"q": "¿La calle está abajo?", "r": "Sí"} in cx["respuestas"], cx               # las respuestas viajan con la foto
    ejemplo(pg)
    n = ev("E.muros.length"); ev("responde('altura', 2.7)")
    pendientes[0].fulfill(status=200, content_type="application/json", body=json.dumps({"lectura": LECTURA, "avisos": []}))
    pg.wait_for_selector("#lectura-tardia")
    assert ev("[E.muros.length, E.datos.altura, HIST.length > 0]") == [n, 2.7, True] and "no se cargó" in pg.inner_text("#lectura-tardia")
    pg.click("#lec-si")
    assert ev("[E.muros.length, E.muros[1].origen, !!UI.lectura]") == [4, "sin_cota", False]             # solo se carga si la persona lo pide
    pg.unroute("**/api/leer")
    inicio(pg)
    ok("Codex MVP 1, 2 y 5: abrir conserva la función de un muro de carga y un divisorio a los lados de un vano; unir un tramo de menos de 10 cm conserva «sin cota»; "
       "una lectura tardía no sustituye el plano en curso")


def codex_mvp2(pg, ev, url):
    """Hallazgos altos de REVISION_CODEX_MVP_ronda2.md: abrir un archivo o reparar no cambian en silencio lo que el motor evalúa."""
    base = ev("exportar(ejemplo('CO')).proyecto")
    base["vanos_revisados"] = True
    ida = "p => { try { const r = importar(p); return {p: exportar(r.M).proyecto, av: r.avisos.join(' '), cont: contOK(r.M), decl: r.M.decl, uso: r.M.datos.uso ?? null}; } catch (e) { return {err: e.message}; } }"
    con = lambda **k: {**json.loads(json.dumps(base)), **k}
    r = ev(ida, base)
    assert r["p"]["niveles"] == base["niveles"] and r["p"]["declaraciones"] == base["declaraciones"] and r["p"]["diafragmas"] == base["diafragmas"], r
    # 1 · pisos con distinto espesor o altura: no se convierten al espesor del piso 1; vuelven tal como vienen y se dice
    for campo, v in (("t", 0.08), ("altura_libre", 2.2)):
        p = con(); p["niveles"]["2"][campo] = v
        r = ev(ida, p)
        assert "err" not in r and r["p"]["niveles"] == p["niveles"] and "distinto por piso" in r["av"], r
    # 2 · una declaración del archivo que contradice lo que el editor deduciría se conserva y se muestra; nunca se deduce un «sí»
    p = con(declaraciones={**base["declaraciones"], "A4": "no"})
    r = ev(ida, p)
    assert r["p"]["declaraciones"]["A4"] == "no" and r["p"]["uso"] == "vivienda" and r["decl"]["A4"] == "no" and "A4" in r["av"], r
    estado_a4 = lambda q: next(x for x in post(url, "/api/evaluar", {"proyecto": post(url, "/api/fijar", {"proyecto": q, "por": "Prueba E2E"})["proyecto"]})["requisitos"] if x["id"] == "A4")["estado"]
    assert estado_a4(p) == estado_a4({**r["p"], "vanos_revisados": True}) == "deriva"                                                 # el motor sigue derivando tras abrir y guardar
    ev("p => { carga(importar(p).M); UI.tab = 'datos'; pinta(); }", p)
    ev("UI.verCambiar = true, irA('A4')"); pg.wait_for_selector("#paso .tarj[data-t=A4]")                                                        # la tarjeta A4 queda a la vista para resolverla
    assert "del archivo" in pg.inner_text("#paso .tarj[data-t=A4]")
    inicio(pg)
    sin = con(); del sin["declaraciones"]["A4"]
    r = ev(ida, sin)
    assert r["uso"] == "si" and "A4" not in r["p"].get("declaraciones", {}) and r["p"]["uso"] == "vivienda" and "unifamiliar" in r["av"], r   # igual que el archivo: sin A4
    r = ev(ida, con(tipo_cubierta="losa_concreto", declaraciones={**base["declaraciones"], "T3": "no"}))
    assert r["p"]["declaraciones"]["T3"] == "no" and "T3" in r["av"], r
    # 3 · losa con vacíos, con más de un paño o que no es un rectángulo: se conserva y se envía tal como viene, y se dice
    rect = base["diafragmas"]["1"][0]["contorno"]
    (x0, y0), (x1, y1) = rect[0], rect[2]
    for d1, clave in (([{"contorno": rect, "vacios": [[[1, 1], [2, 1], [2, 2], [1, 2]]]}], "vacíos"),
                      ([{"contorno": [[x0, y0], [x1, y0], [x1 - 1, y1], [x0, y1]]}], "rectángulo"),
                      ([{"contorno": rect}, {"contorno": rect}], "rectángulo")):
        q = con(diafragmas={**base["diafragmas"], "1": d1})
        r = ev(ida, q)
        assert r["cont"] is False and r["p"]["diafragmas"] == q["diafragmas"] and clave in r["av"] and "tal como viene" in r["av"], (clave, r)
    # 4 · dos muros en el mismo sitio: la función no la decide el orden, y la medida sin confirmar no desaparece
    dup = """([e1, o1, e2, o2]) => { const M = nuevo('CO'); M.nudos = [{id: 'N1', piso: 1, x: 0, y: 0}, {id: 'N2', piso: 1, x: 3, y: 0}];
        M.muros = [{id: 'M1', piso: 1, a: 'N1', b: 'N2', est: e1, origen: o1}, {id: 'M2', piso: 1, a: 'N2', b: 'N1', est: e2, origen: o2}];
        const P = planReparacion(M); return {txt: P.pasos.map(p => p.texto).join(' '), manual: P.pasos.map(p => !!p.manual), muros: P.M.muros.map(m => [m.est, m.origen])}; }"""
    for a, b in (((True, "cota"), (False, "sin_cota")), ((False, "sin_cota"), (True, "cota"))):
        r = ev(dup, [*a, *b])
        assert r["manual"] == [True] and len(r["muros"]) == 2 and "de carga" in r["txt"] and "divisorio" in r["txt"], r    # conflicto de función: decide la persona
    for a, b in (("cota", "sin_cota"), ("sin_cota", "cota")):
        r = ev(dup, [True, a, True, b])
        assert r["manual"] == [False] and r["muros"] == [[True, "sin_cota"]] and "sin confirmar" in r["txt"], r
    assert ev(dup, [True, "cota", True, "usuario"])["muros"] == ev(dup, [True, "usuario", True, "cota"])["muros"] == [[True, "usuario"]]
    ok("Codex MVP ronda 2 (1–4): abrir un archivo con espesor o altura distinta por piso los conserva; A4 y T3 del archivo se conservan y se muestran "
       "(el motor sigue derivando); una losa con vacíos o no rectangular vuelve tal como viene; reparar duplicados no elige función ni borra «sin cota»")


def codex_mvp3(pg, ev, url):
    """Hallazgos altos de REVISION_CODEX_MVP_ronda3.md: abrir un archivo no borra el ciclópeo ni un vano, ni los hallazgos que traían."""
    base = ev("exportar(ejemplo('CO')).proyecto")
    base["vanos_revisados"] = True
    ida = "p => { try { const r = importar(p); return {p: exportar(r.M).proyecto, av: r.avisos.join(' ')}; } catch (e) { return {err: e.message}; } }"
    con = lambda **k: {**json.loads(json.dumps(base)), **k}

    def motor(q):
        d = post(url, "/api/evaluar", {"proyecto": post(url, "/api/fijar", {"proyecto": q, "por": "Prueba E2E"})["proyecto"]})
        return d, {k["metodo"]: (k["estado"], k.get("faltas")) for k in d["chequeos"] if k["metodo"] in ("co_cimentacion_medidas", "co_aberturas")}, {r["id"]: r["estado"] for r in d["requisitos"]}

    # 1 · cimentación con ciclópeo: el objeto anidado vuelve completo y el motor da las mismas cinco faltas
    cim = {"b_mm": 300, "h_mm": 300, "fondo_mm": 600, "sobresale_mm": 100,
           "ciclopeo": {"ancho_mm": 250, "alto_mm": 150, "piedra_mm": 200, "piedra_pct": 50, "fc_matriz_MPa": 14, "fc_viga_MPa": 21}}
    p = con(cimentacion=cim)
    r = ev(ida, p)
    assert "err" not in r and r["p"]["cimentacion"] == cim and "ciclópeo" in r["av"], r
    _, ch0, rq0 = motor(p)
    _, ch1, rq1 = motor({**r["p"], "vanos_revisados": True})
    assert ch0["co_cimentacion_medidas"][0] == "hallazgo" and len(ch0["co_cimentacion_medidas"][1]) == 5 and rq0["SC3"] == "hallazgo"
    assert ch1 == ch0 and rq1 == rq0, "abrir el archivo cambió lo que el motor encuentra"
    ev("p => { carga(importar(p).M); UI.tab = 'datos'; pinta(); }", p); ev("UI.verCambiar = true, irA('cim_medidas')")
    pg.wait_for_selector("#cim-ciclopeo")
    assert "ancho_mm = 250" in pg.inner_text("#cim-ciclopeo") and "Se envían al motor" in pg.inner_text("#cim-ciclopeo")
    ev("UI.verCambiar = true, irA('cim_medidas')"); pg.click("#cim-mas summary"); pg.fill("#paso [data-cim=b_mm]", "350"); pg.click("#paso [data-act=cim]")                              # editar la viga no borra el ciclópeo
    assert ev("exportar().proyecto.cimentacion") == {**cim, "b_mm": 350}
    inicio(pg)
    r = ev(ida, con(cimentacion={**cim, "ciclopeo": "no_aplica"}))                                       # viga corrida: igual que antes
    assert r["p"]["cimentacion"] == {**cim, "ciclopeo": "no_aplica"} and "ciclópeo" not in r["av"], r
    # 2 · un vano que el motor admite (desvío de 1 cm) no se descarta: o vuelve igual o no se abre el archivo
    p = con()
    v = next(x for x in p["vanos"] if x["piso"] == 1 and x["y0"] == 0 and x["y1"] == 0)
    v["y1"] = 0.01
    _, ch0, _ = motor(p)                                                                                 # el motor sí lo acepta y lo revisa
    r = ev(ida, p)
    if "err" in r:
        assert "puerta o ventana" in r["err"] and v["id"] in r["err"] and "No se carga nada" in r["err"], r
    else:
        assert tramos(r["p"])["vanos"] == tramos(p)["vanos"] and motor({**r["p"], "vanos_revisados": True})[1]["co_aberturas"] == ch0["co_aberturas"], r
    for q in (con(vanos=[{**v, "y1": 0.5}]), con(vanos=[{**v, "y1": 0.0000005}])):                       # nunca una lista con menos vanos que el archivo
        r = ev(ida, q)
        assert "err" in r or len(r["p"]["vanos"]) == len(q["vanos"]), r
    r = ev(ida, base)
    assert tramos(r["p"]) == tramos(base), r                                                             # el ejemplo sigue abriendo igual
    ok("Codex MVP ronda 3 (1–2): abrir un archivo con ciclópeo conserva sus medidas (el motor da las mismas 5 faltas y SC3 sigue en hallazgo); "
       "un vano con 1 cm de desvío vuelve tal como viene; uno inclinado (más de 5 cm) no se abre y se dice por qué")


def codex_mvp4(pg, ev, url):
    """Hallazgos de REVISION_CODEX_MVP_ronda4.md: editar o reparar un muro no reconstruye los demás (no se rellena una junta de 2 cm),
    cambiar una columna invalida a la vista las cargas del archivo, el solape usa el espesor de cada piso y lo quitado sobrevive al guardado."""
    mu = lambda i, x0, y0, x1, y1, est=True: {"id": i, "piso": 1, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "estructural": est, "origen": "cota"}
    col = lambda x, y: {"piso": 1, "x": x, "y": y, "bx": 0.15, "by": 0.15, "origen": "cota"}
    Y = 5.32
    p = {"version": 1, "pais": "CO", "ubicacion": {"departamento": "Huila", "municipio": "Neiva"}, "pisos": 1, "uso": "vivienda", "tipologia": "mamposteria_confinada",
         "tipo_cubierta": "liviana", "niveles": {"1": {"altura_libre": 2.4, "t": 0.12}},
         "muros": [mu("S1", 0, 0, 0.98, 0), mu("S2", 2.02, 0, 3, 0), mu("N", 0, Y, 3, Y, False), mu("O", 0, 0, 0, Y), mu("E", 3, 0, 3, Y)],
         "vanos": [{"id": "P1", "piso": 1, "tipo": "puerta", "x0": 1, "y0": 0, "x1": 2, "y1": 0, "alto": 2.1, "origen": "cota"}], "vanos_revisados": True,
         "columnas": [col(x, y) for x, y in ((0, 0), (1, 0), (2, 0), (3, 0), (0, Y), (3, Y))],
         "diafragmas": {"1": [{"contorno": [[-0.06, -0.06], [3.06, -0.06], [3.06, Y + 0.06], [-0.06, Y + 0.06]]}]}}
    sur = lambda q: sorted((m["x0"], m["x1"]) for m in q["muros"] if m["y0"] == 0 == m["y1"])
    regla = lambda d: json.dumps(d["regla"], sort_keys=True)
    ref = motor(url, p)
    relleno = json.loads(json.dumps(p)); relleno["muros"][0]["x1"] = 1; relleno["muros"][1]["x0"] = 2
    assert regla(motor(url, relleno)) != regla(ref), "el caso no distingue 1,96 de 2,00 m"
    # 1a · abrir el divisorio y «Guardar medidas» sin tocar nada no cambia nada (ni el origen del muro)
    ev("p => { carga(importar(p).M); pinta(); }", p)
    idN = ev("E.muros.find(m => !m.est).id")
    ev(f"abrePop({{k: 'm', id: '{idN}'}}, [200, 200])"); pg.click("#pop-ok")
    assert ev("[intacto(E), pendientes(E).length]") == [True, 0] and sin(ev("exportar().proyecto"), "vanos_revisados") == sin(p, "vanos_revisados")
    # 1b · cambiar DE VERDAD otro muro (el divisorio pasa a «usuario») no toca los tramos del muro sur: siguen las juntas de 2 cm
    ev(f"cambia(() => {{ W(E, '{idN}').origen = 'usuario'; }})")
    q = ev("exportar().proyecto")
    assert ev("intacto(E)") is False and sur(q) == sur(p) == [(0, 0.98), (2.02, 3)], sur(q)
    assert next(m for m in q["muros"] if m["y0"] == Y)["origen"] == "usuario" and ev("pendientes(E)") == []
    d = motor(url, {**q, "vanos_revisados": True})
    assert regla(d) == regla(ref) and DETALLE(d) == DETALLE(ref), "editar otro muro cambió lo que el motor evalúa"
    abre(pg, "datos"); assert "con sus tramos y vanos exactos del archivo" in pg.inner_text("#arch-muros")
    # 1c · reparar un duplicado de OTRO muro tampoco rellena las juntas del sur
    r = ev(f"""() => {{ const M = JSON.parse(JSON.stringify(E)), m = W(M, '{idN}'); M.muros.push({{id: nid(M, 'M'), piso: 1, a: m.b, b: m.a, est: m.est, origen: m.origen}});
        const P = planReparacion(M); return {{pasos: P.pasos.map(x => !!x.manual), p: exportar(P.M).proyecto, pen: pendientes(P.M)}}; }}""")
    assert r["pasos"] == [False] and sur(r["p"]) == [(0, 0.98), (2.02, 3)] and r["pen"] == [], r
    # 1d · cambiar el propio muro sur: sus juntas no se rellenan en silencio; queda pendiente con las dos longitudes y bloquea
    ev("cambia(() => { const m = E.muros.find(m => E.vanos.some(v => v.muro == m.id)); m.origen = 'usuario'; })")
    pen = " ".join(ev("pendientes(E)"))
    assert "los tramos exactos del muro" in pen and "1,960" in pen and "2,000" in pen, pen
    abre(pg, "datos"); assert any("ya no corresponden" in x for x in pg.locator("#bloq li").all_inner_texts())
    assert "1,960" in pg.inner_text("#arch-pend")
    pg.click("#b-quitar-arch")                                                                            # la persona lo acepta a la vista: ahora sí va como está dibujado
    assert sur(ev("exportar().proyecto")) == [(0, 1), (2, 3)] and "1,960" in pg.inner_text("#arch-quitados")
    # 4 · lo quitado queda en el archivo guardado y se ve al reabrir
    abre(pg, "datos")
    with pg.expect_download() as di:
        pg.click("#b-guardar")
    g = json.loads(Path(di.value.path()).read_text(encoding="utf-8"))
    assert any("1,960" in t for t in g["extra"]["quitados"]), g["extra"]
    ev("o => { carga(importar(o.proyecto, o.extra).M); UI.tab = 'datos'; pinta(); }", g)
    assert "1,960" in pg.inner_text("#arch-quitados")
    inicio(pg)
    # 2 · Perú: cambiar la sección de una columna deja pendientes las cargas del archivo (columnas_m2 ya no corresponde)
    ev("conCat('PE')"); pg.wait_for_function("!!CATS.PE")
    hy = ev("ubic('PE').find(u => u.ok && /huancayo/i.test(u.t)).u")
    pe = {**json.loads(json.dumps(p)), "pais": "PE", "ubicacion": hy, "perfil_suelo": "S1",
          "cargas": {"tarrajeo_m": 0.01, "unidad": "kk_industrial", "mortero": "1:4", "niveles": {"1": {"acabado_kPa": 0, "techo": True, "losa": {"liviana_kPa": 0.5}, "otros_kN": 80}},
                     "alturas": {"1": {"entrepiso": 2.6, "libre": 2.4}}, "columnas_m2": {"1": 0.135}}}
    del pe["tipo_cubierta"]
    motor(url, pe)                                                                                        # el caso es válido para el motor
    r = ev("""p => { const M = importar(p).M, a = () => [intacto(M), pendientes(M), 'cargas' in exportar(M).proyecto], r = [a()];
        Object.assign(M.columnas[0], {bx: .6, by: .6}); r.push(a()); quitaArch(M); r.push(a()); return r; }""", pe)
    assert r == [[True, [], True], [True, ["cargas"], True], [True, [], False]], r                        # el dibujo sigue intacto; las cargas no
    ev("p => { carga(importar(p).M); cambia(() => Object.assign(E.columnas[0], {bx: .6, by: .6})); UI.tab = 'fijar'; pinta(); }", pe)
    assert any("cargas" in x and "ya no corresponden" in x for x in pg.locator("#bloq li").all_inner_texts())
    pg.click("#b-guardar"); assert "No se guardó" in pg.inner_text("#aviso")
    assert "a las columnas" in pg.inner_text("#del-archivo") and "cargas" in pg.inner_text("#arch-pend")
    inicio(pg)
    # 3 · dos pisos con espesores 12 y 8 cm: dos muros paralelos a 10 cm en el 2.º piso son válidos para el motor y aquí no se ofrece reparar
    co = ev("exportar(ejemplo('CO')).proyecto"); co["vanos_revisados"] = True; co["niveles"]["2"]["t"] = 0.08
    co["muros"].append({"id": "PAR", "piso": 2, "x0": 0, "y0": 4.1, "x1": 6, "y1": 4.1, "estructural": False, "origen": "cota"})
    assert post(url, "/api/validar", {"proyecto": sin(co)}).get("errores", []) == []
    r = ev("p => { const M = importar(p).M; return [rechazos(M).length, planReparacion(M).pasos.length, (M.datos.espesor = 11, rechazos(M).length)]; }", co)
    assert r[:2] == [0, 0] and r[2] >= 1, r                                                               # si la persona cambia el espesor, vale el suyo para todos los pisos
    ok("Codex MVP ronda 4 (1–4): guardar o cambiar un muro, o reparar un duplicado, no rellena las juntas de 2 cm de otro muro (1,96 m sigue en 1,96 m, misma respuesta del motor); "
       "cambiar el propio muro deja pendiente a la vista «1,960 → 2,000 m» hasta aceptarlo; cambiar una columna deja pendientes las cargas del archivo; "
       "el solape usa el espesor de cada piso; lo quitado queda en el archivo guardado y se ve al reabrir")


def codex_mvp5(pg, ev, url):
    """Hallazgos de REVISION_CODEX_MVP_ronda5.md: «Guardar medidas» sin tocar un campo no cambia la columna (ni redondea lo escrito);
    abrir y guardar no quitan los campos que el contrato no admite (el servidor mantiene su rechazo y se ve el motivo);
    el alféizar de un vano renombrado y los «No sé» que no caben en `proyecto` sobreviven a guardar y reabrir."""
    sys.path.insert(0, str(AQUI.parent / "motor"))
    import proyecto as contrato
    assert ev("CAMPOS") == {k: list(v) for k, v in contrato.CAMPOS.items()}                               # la lista del front es la del contrato
    co = contrato.ejemplo()                                                                               # el ejemplo del motor: un piso, 6 columnas
    seccion = lambda d: next(k["estado"] for k in d["chequeos"] if k["metodo"] == "co_seccion_columnas")
    # 1 · columna 0,1496 × 0,1336 m (19.986,56 mm²: hallazgo). Redondeada a 0,150 × 0,134 m el motor diría otra cosa
    p = json.loads(json.dumps(co)); p["columnas"][0].update(bx=0.1496, by=0.1336, origen="cota")
    redonda = json.loads(json.dumps(p)); redonda["columnas"][0].update(bx=0.15, by=0.134)
    ref = motor(url, p)
    assert seccion(ref) == "hallazgo" and seccion(motor(url, redonda)) == "cumple_requisito", "el caso no distingue la sección exacta de la redondeada"
    ev("p => { carga(importar(p).M); pinta(); }", p)
    idc = ev("E.columnas[0].id"); rev = ev("E.rev")
    assert ev("document.scrollingElement.scrollWidth") <= pg.viewport_size["width"]                       # el aviso largo «dato del archivo» no ensancha la página en celular
    ev(f"abrePop({{k: 'c', id: '{idc}'}}, [200, 200])")
    assert pg.input_value("#pop [data-p=bx]") == "14,96" and pg.input_value("#pop [data-p=by]") == "13,36"     # se ve la medida exacta, no «15»
    pg.click("#pop-ok")
    q = ev("exportar().proyecto")
    assert q["columnas"] == p["columnas"] and ev("[E.rev, HIST.length, pendientes(E).length]") == [rev, 0, 0], q["columnas"][0]
    assert DETALLE(motor(url, {**q, "vanos_revisados": True})) == DETALLE(ref)                             # misma respuesta del motor: sigue el hallazgo
    # escribir de nuevo los mismos textos tampoco redondea; cambiar un lado cambia solo ese lado y el origen
    ev(f"abrePop({{k: 'c', id: '{idc}'}}, [200, 200])"); pg.fill("#pop [data-p=bx]", "14,96"); pg.fill("#pop [data-p=by]", "13,37"); pg.click("#pop-ok")
    c0 = ev("exportar().proyecto.columnas[0]")
    assert c0 == {**p["columnas"][0], "by": 0.1337, "origen": "usuario"}, c0
    ev(f"abrePop({{k: 'c', id: '{idc}'}}, [200, 200])"); pg.fill("#pop [data-p=bx]", "7"); pg.click("#pop-ok")
    assert "entre 8 y 60" in pg.inner_text("#pop-err"); pg.click("#pop [data-act=popNo]")
    inicio(pg)
    # 2 · columna con campos que el contrato no admite: el servidor la rechaza antes y después de abrir/guardar, y el motivo se ve
    def rechazo(x):
        d = post(url, "/api/validar", {"proyecto": sin(x)})
        assert d["se_puede_fijar"] is False
        return sorted(d["errores"])
    p = json.loads(json.dumps(co)); p["columnas"][1].update(material="madera", continuo_cimentacion=False)
    r = ev("p => { const a = importar(p); return {q: exportar(a.M).proyecto, av: a.avisos.join(' ')}; }", p)
    assert r["q"]["columnas"] == p["columnas"] and "material" in r["av"] and "continuo_cimentacion" in r["av"], r["av"]
    assert rechazo({**r["q"], "vanos_revisados": True}) == rechazo(p) and any("material" in e for e in rechazo(p))
    ev("p => { carga(importar(p).M); E.vanosRev = true; UI.tab = 'datos'; pinta(); }", p)
    assert "material" in pg.inner_text("#arch-ajenos")
    idc = ev("E.columnas[1].id")                                                                          # moverla o cambiarle la sección tampoco los quita
    ev(f"abrePop({{k: 'c', id: '{idc}'}}, [200, 200])"); pg.fill("#pop [data-p=bx]", "20"); pg.click("#pop-ok")
    c1 = ev("exportar().proyecto.columnas[1]")
    assert c1["material"] == "madera" and c1["continuo_cimentacion"] is False and c1["bx"] == 0.2, c1
    abre(pg, "datos")
    assert any("material" in x and "no admite" in x for x in pg.locator("#bloq li").all_inner_texts())
    inicio(pg)
    # lo mismo en un muro: cambiar ese muro no borra el campo en silencio; queda pendiente a la vista y, si se quita, anotado
    p = json.loads(json.dumps(co)); p["muros"][0]["material"] = "madera"
    r = ev("""p => { const M = importar(p).M, m = W(M, M.arch.mapa[p.muros[0].id]), a = [pendientes(M).length, exportar(M).proyecto.muros.some(x => x.material == 'madera')];
        m.est = !m.est; const pen = pendientes(M); quitaArch(M); return {a, pen, q: M.arch.quitados, sigue: exportar(M).proyecto.muros.some(x => 'material' in x)}; }""", p)
    assert r["a"] == [0, True] and any("material" in t for t in r["pen"]) and any("material" in t for t in r["q"]) and r["sigue"] is False, r
    # 4 y 5 · alféizar de una ventana con un id que el editor renombra, y tres «No sé» que no caben en `proyecto`
    p = json.loads(json.dumps(co)); p["vanos"].append({"id": "VENTANA_SUR_LARGA", "piso": 1, "tipo": "ventana", "x0": 1, "y0": 3, "x1": 2, "y1": 3, "alto": 1.0, "origen": "cota"})
    viejo = p["muros"].pop(next(i for i, x in enumerate(p["muros"]) if x["id"] == "N"))
    p["muros"] += [{**viejo, "id": "NA", "x1": 1}, {**viejo, "id": "NB", "x0": 2}]
    motor(url, p)                                                                                         # el caso es válido para el motor
    ev("""p => { carga(importar(p).M); const v = E.vanos.find(v => v.aid == 'VENTANA_SUR_LARGA'); v.alf = 1.25;
        Object.assign(E.datos, {viviendas: 'no_se', area_conjunto: 'no_se', contorno: 'no_se'}); UI.tab = 'fijar'; pinta(); }""", p)
    assert ev("E.vanos.find(v => v.aid == 'VENTANA_SUR_LARGA').id") != "VENTANA_SUR_LARGA"                  # el editor sí la renombra
    with pg.expect_download() as di:
        pg.click("#b-guardar")
    g = json.loads(Path(di.value.path()).read_text(encoding="utf-8"))
    assert any(v["id"] == "VENTANA_SUR_LARGA" for v in g["proyecto"]["vanos"])                           # el archivo conserva el id original
    r = ev("o => { const M = importar(o.proyecto, o.extra).M; return [M.vanos.find(v => v.aid == 'VENTANA_SUR_LARGA').alf, M.datos.viviendas, M.datos.area_conjunto, M.datos.contorno]; }", g)
    assert r == [1.25, "no_se", "no_se", "no_se"], r
    inicio(pg)
    ok("Codex MVP ronda 5: «Guardar medidas» sin tocar una columna 14,96 × 13,36 cm no la redondea (el motor sigue dando el hallazgo de sección); "
       "los campos que el contrato no admite en columnas o muros no se quitan al abrir ni al guardar: el servidor mantiene su rechazo y el motivo se ve; "
       "el alféizar de una ventana renombrada y los «No sé» de viviendas, área y contorno vuelven al reabrir lo guardado")


def codex_mvp6(pg, ev, url):
    """Hallazgos de REVISION_CODEX_MVP_ronda6.md (H1, H2, H4): abrir y exportar no normalizan ni quitan un campo general (área como
    texto numérico, valores que el formato no admite); cambiar la altura no redondea el espesor (cada medida se conserva por separado)."""
    sys.path.insert(0, str(AQUI.parent / "motor"))
    import proyecto as contrato
    co = contrato.ejemplo()
    ida = "p => { try { const a = importar(p); return {q: exportar(a.M).proyecto, av: a.avisos.join(' ')}; } catch (e) { return {err: e.message}; } }"
    chq = lambda d, m: next(k["estado"] for k in d["chequeos"] if k["metodo"] == m)
    # H1 · área del conjunto en las representaciones numéricas que el motor admite: vuelve idéntica y el motor responde lo mismo
    for area, fuera in (("2500", True), (2500, True), ("2500.5", True), ("5000/2", True), ("1999", False), (1999.5, False)):
        p = {**json.loads(json.dumps(co)), "area_construida_conjunto_m2": area, "viviendas_programa": 1}
        ref = motor(url, p)
        assert (ref["estado_global"] == "fuera_de_alcance") is fuera, (area, ref["estado_global"])
        r = ev(ida, p)
        assert "err" not in r and sin(r["q"], "vanos_revisados") == sin(p, "vanos_revisados"), (area, r)
        assert json.dumps(r["q"]["area_construida_conjunto_m2"]) == json.dumps(area), (area, r["q"]["area_construida_conjunto_m2"])      # ni siquiera cambia de tipo
        assert DETALLE(motor(url, {**r["q"], "vanos_revisados": True})) == DETALLE(ref), area
    p = {**json.loads(json.dumps(co)), "area_construida_conjunto_m2": "2500"}
    r = ev("p => { const M = importar(p).M, a = M.datos.area_conjunto; M.datos.area_conjunto = 150; return [a, exportar(M).proyecto.area_construida_conjunto_m2]; }", p)
    assert r == [2500, 150], r                                                                            # se ve en su tarjeta; si la persona responde, vale lo suyo
    # H2 · t = 0,1096 m y h = 2,40 m; cambiar SOLO la altura a 2,45 m no toca el espesor (redondeado a 0,11 m el motor diría otra cosa)
    p = sin(json.loads(json.dumps(co)), "diafragmas"); p["niveles"]["1"] = {"altura_libre": 2.4, "t": 0.1096}
    nueva = {**p, "niveles": {"1": {"altura_libre": 2.45, "t": 0.1096}}}
    assert chq(motor(url, nueva), "co_espesor_altura") == "hallazgo" and chq(motor(url, {**p, "niveles": {"1": {"altura_libre": 2.45, "t": 0.11}}}), "co_espesor_altura") == "cumple_requisito", "el caso no distingue el espesor exacto del redondeado"
    ev("p => { carga(importar(p).M); UI.tab = 'datos'; pinta(); }", p)
    ev("UI.verCambiar = true, irA('espesor')"); assert pg.input_value("#paso [data-num=espesor]") == "10,96"                                           # se ve la medida exacta
    ev("UI.verCambiar = true, irA('altura')"); pg.fill("#paso [data-num=altura]", "2,45"); pg.locator("#paso [data-num=altura]").blur()
    q = ev("exportar().proyecto")
    assert q["niveles"] == nueva["niveles"] and ev("pendientes(E)") == [], (q["niveles"], ev("pendientes(E)"))
    assert "altura la cambió usted" in pg.inner_text("#arch-niveles") and "sin redondear" in pg.inner_text("#arch-niveles")
    assert DETALLE(motor(url, {**q, "vanos_revisados": True})) == DETALLE(motor(url, nueva))               # sigue el hallazgo
    inicio(pg)
    # al revés: cambiar solo el espesor conserva la altura del archivo; y por piso (dos pisos, mismo espesor con decimales)
    r = ev("p => { const M = importar(p).M; M.datos.espesor = 12.34; return exportar(M).proyecto.niveles; }", {**p, "niveles": {"1": {"altura_libre": 2.4321, "t": 0.1096}}})
    assert r == {"1": {"altura_libre": 2.4321, "t": 0.1234}}, r
    co2 = ev("exportar(ejemplo('CO')).proyecto"); co2["niveles"] = {"1": {"altura_libre": 2.4, "t": 0.1196}, "2": {"altura_libre": 2.4, "t": 0.1196}}
    r = ev("p => { const M = importar(p).M; M.datos.altura = 2.5; return [exportar(M).proyecto.niveles, pendientes(M).length]; }", co2)
    assert r == [{"1": {"altura_libre": 2.5, "t": 0.1196}, "2": {"altura_libre": 2.5, "t": 0.1196}}, 0], r
    # espesores distintos por piso + altura cambiada: queda pendiente a la vista; si la persona los quita, va su espesor exacto (no 0,12)
    co2["niveles"]["2"]["t"] = 0.10
    r = ev("p => { const M = importar(p).M; M.datos.altura = 2.5; const pen = pendientes(M); quitaArch(M); return [pen, exportar(M).proyecto.niveles]; }", co2)
    assert any("distinto por piso" in t for t in r[0]) and r[1] == {"1": {"altura_libre": 2.5, "t": 0.1196}, "2": {"altura_libre": 2.5, "t": 0.1196}}, r
    # H4 · campos generales que el servidor rechaza: abrir y exportar no los convierte en un proyecto aceptado
    def rechazo(x):
        d = post(url, "/api/validar", {"proyecto": sin(x)})
        assert d["se_puede_fijar"] is False, x
        return sorted(d["errores"])
    pe = ev("(() => { const M = ejemplo('PE'); M.datos.suelo = 'S2'; return exportar(M).proyecto; })()"); pe["vanos_revisados"] = True
    conserva = (("declaraciones", [], co), ("tipo_cubierta", "pesada_no_admitida", co), ("cimentacion", "no_se", co), ("viviendas_programa", "5", co),
                ("area_construida_conjunto_m2", "mucha", co), ("uso", 7, co), ("pisos", "1", co), ("perfil_suelo", "roca", pe), ("declaraciones", {"A4": "quizas"}, co))
    for k, v, base in conserva:
        p = {**json.loads(json.dumps(base)), k: v}
        antes = rechazo(p); r = ev(ida, p)
        assert "err" not in r and json.dumps(r["q"].get(k, "FALTA")) == json.dumps(v), (k, v, r)            # el dato sigue ahí, igual
        assert rechazo({**r["q"], "vanos_revisados": True}) == antes, (k, v)                               # y el servidor lo sigue rechazando por lo mismo
        assert v == {"A4": "quizas"} or (k in r["av"] and "no representa igual" in r["av"]), (k, r["av"])   # y se dice al abrir (la respuesta rara a A4 va tal cual y se ve en su tarjeta)
    for k, v, motivo in (("version", 2, "versión 1"), ("supuestos", [42, "Conservar"], "supuestos"), ("niveles", "x", "niveles"), ("columnas", [3], "columnas")):
        p = {**json.loads(json.dumps(co)), k: v}
        rechazo(p); r = ev(ida, p)
        assert motivo in r.get("err", "") and "No se abrió" in r["err"], (k, r)                             # lo que no se puede conservar ni corregir aquí: no se abre, con motivo
    # se ve en Datos, y deja de enviarse solo cuando la persona responde ESE dato
    ev("p => { carga(importar(p).M); UI.tab = 'datos'; pinta(); }", {**json.loads(json.dumps(co)), "tipo_cubierta": "pesada_no_admitida", "viviendas_programa": "5"})
    t = pg.inner_text("#arch-difiere")
    assert "tipo_cubierta" in t and "pesada_no_admitida" in t and "viviendas_programa" in t
    assert ev("document.scrollingElement.scrollWidth") <= pg.viewport_size["width"]
    ev("UI.verCambiar = true, irA('cubierta')"); pg.click("#paso .tarj[data-t=cubierta] button:text-is('Losa de concreto')")
    q = ev("exportar().proyecto")
    assert q["tipo_cubierta"] == "losa_concreto" and q["viviendas_programa"] == "5" and "tipo_cubierta" not in pg.inner_text("#arch-difiere"), q
    inicio(pg)
    ok(f"Codex MVP ronda 6 (H1, H2, H4): el área del conjunto como texto numérico vuelve idéntica (sigue «fuera de alcance»); cambiar solo la altura no redondea "
       f"el espesor 0,1096 m (sigue el hallazgo de espesor) y viceversa, por piso; {len(conserva)} campos generales que el servidor rechaza siguen rechazados tras abrir y exportar, "
       "con aviso; versión distinta de 1, supuestos que no son textos o listas mal formadas no se abren, con su motivo")


RESUMEN = lambda d: (d["estado_global"], len(d["hallazgos"]), sorted(Counter(r["estado"] for r in d.get("requisitos", [])).items()))
DETALLE = lambda d: (RESUMEN(d), sorted(h["id"] for h in d["hallazgos"]), sorted((k["metodo"], k["estado"]) for k in d.get("chequeos", [])),
                     sorted((r["id"], r["estado"]) for r in d.get("requisitos", [])))
sin = lambda p, *ks: {k: v for k, v in p.items() if k not in ("confirmado",) + ks}
REPARA = """() => { const P = planReparacion(E), pos = Object.fromEntries(E.nudos.map(n => [n.id, n]));
    return {pasos: P.pasos.length, manual: P.pasos.filter(p => p.manual).length,
      tuerce: P.M.muros.filter(m => { const o = W(E, m.id); return o && o.a != o.b && m.a != m.b && dirDe(geo(E, o)) != 'D' && dirDe(geo(P.M, m)) == 'D'; }).map(m => m.id),
      lejos: P.M.nudos.filter(n => pos[n.id] && Math.hypot(n.x - pos[n.id].x, n.y - pos[n.id].y) > .05 + 1e-9).map(n => n.id)}; }"""


def motor(url, p):
    return post(url, "/api/evaluar", {"proyecto": post(url, "/api/fijar", {"proyecto": sin(p), "por": "Prueba E2E"})["proyecto"]})


def ida_y_vuelta(pg, ev, url):
    """Propiedad: para cualquier proyecto válido, exportar(importar(p)) es p (y /api/evaluar responde lo mismo), o el archivo se rechaza
    con su motivo. Abrir, guardar y reparar no cambian ni pierden en silencio un dato que el motor usa."""
    for pais in ("CO", "PE"):
        ev(f"conCat('{pais}')"); pg.wait_for_function(f"!!CATS.{pais}")
    co = ev("exportar(ejemplo('CO')).proyecto"); co["vanos_revisados"] = True
    pe = ev("(() => { const M = ejemplo('PE'); M.datos.suelo = 'S2'; return exportar(M).proyecto; })()"); pe["vanos_revisados"] = True
    con = lambda b=co, **k: {**json.loads(json.dumps(b)), **k}
    rect = co["diafragmas"]["1"][0]["contorno"]
    casos = {}
    p = con(); p["niveles"]["2"]["t"] = 0.10; casos["dos pisos con espesores distintos"] = p
    p = con(); v = next(x for x in p["vanos"] if x["piso"] == 1 and x["y0"] == 4)                         # la puerta del muro interior y = 4
    m = next(x for x in p["muros"] if x["piso"] == 1 and x["y0"] == 4 == x["y1"] and abs(max(x["x0"], x["x1"]) - min(v["x0"], v["x1"])) < 1e-6)
    m["estructural"] = False; casos["divisorio junto a un vano"] = p
    casos["ciclópeo"] = con(cimentacion={"b_mm": 300, "h_mm": 300, "fondo_mm": 600, "sobresale_mm": 100,
                                         "ciclopeo": {"ancho_mm": 250, "alto_mm": 150, "piedra_mm": 200, "piedra_pct": 50, "fc_matriz_MPa": 14, "fc_viga_MPa": 21}})
    casos["vacíos de losa"] = con(diafragmas={**co["diafragmas"], "1": [{"contorno": rect, "vacios": [[[1, 1], [2, 1], [2, 2], [1, 2]]]}]})
    casos["declaración A4 = no"] = con(declaraciones={**co["declaraciones"], "A4": "no"})
    p = con(); next(x for x in p["vanos"] if x["piso"] == 1 and x["y0"] == 0 and x["y1"] == 0)["y1"] = 0.01; casos["vano con desvío de 1 cm"] = p
    casos["vigas de cimentación y losa aligerada"] = con(vigas_cimentacion=[{"x0": 0, "y0": 0, "x1": 6, "y1": 0, "b": 0.3}, {"x0": 0, "y0": 0, "x1": 0, "y1": 8, "b": 0.3}],
                                                          losa_aligerada={"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 650})
    p = con(); del p["declaraciones"]; del p["tipo_cubierta"]; del p["diafragmas"]; p.pop("supuestos", None); casos["sin declaraciones, cubierta ni losa"] = p
    casos["Perú con losa y otro uso"] = con(pe, losa={"luz_mm": 4000, "h_mm": 200, "tipo": "nervada", "apoyo": "simple"}, usos_otros=[{"area_m2": 20, "categoria": "C", "uso": "tienda"}])
    ida = """p => { try { const a = importar(p), p1 = exportar(a.M).proyecto, b = importar({...p1, vanos_revisados: true}, {datos: Object.fromEntries(EXTRA.filter(k => a.M.datos[k] !== undefined).map(k => [k, a.M.datos[k]]))});
        return {p1, p2: exportar(b.M).proyecto, av: a.avisos.join(' '), rep: planReparacion(a.M).pasos.length}; } catch (e) { return {err: e.message}; } }"""
    iguales = rechazados = 0
    for nombre, p in casos.items():
        ref = motor(url, p)                                                                             # el caso es válido para el motor
        r = ev(ida, p)
        assert "err" not in r, (nombre, r)
        for k in ("p1", "p2"):                                                                          # abrir → exportar, y abrir lo guardado → exportar
            assert sin(r[k], "vanos_revisados") == sin(p, "vanos_revisados"), (nombre, k, {c: (r[k].get(c), p.get(c)) for c in set(r[k]) | set(p) if r[k].get(c) != p.get(c)})
        assert r["rep"] == 0, (nombre, "un proyecto que el motor acepta no necesita reparación", r["rep"])
        # cambiar UN muro no reconstruye los demás: sus tramos del archivo salen idénticos y ningún id se repite (Codex ronda 4)
        assert ev("""p => { const M = importar(p).M, m = M.muros[0]; m.origen = m.origen == 'usuario' ? 'cota' : 'usuario'; const q = exportar(M).proyecto, A = M.arch.p, t = JSON.stringify;
            return M.muros.slice(1).flatMap(w => M.arch.pz[w.id].m.map(i => A.muros[i])).every(o => q.muros.some(x => t(x) == t(o))) && new Set(q.muros.map(x => x.id)).size == q.muros.length; }""", p), nombre
        assert DETALLE(motor(url, {**r["p2"], "vanos_revisados": True})) == DETALLE(ref), nombre
        iguales += 1
    for nombre, p, motivo in (("vano inclinado", con(vanos=[{**co["vanos"][0], "y1": co["vanos"][0]["y0"] + 0.5}]), "inclinada"),
                              ("sin coordenadas", con(muros=[{**co["muros"][0], "x0": None}]), "sin coordenadas")):
        r = ev(ida, p)
        assert motivo in r.get("err", ""), (nombre, r); rechazados += 1
    # editar el dibujo deja a la vista lo que ya no corresponde: bloquea hasta que la persona decide, y quitarlo queda anotado
    r = ev("""p => { const M = importar(p).M, m = M.muros[0], n = N(M, m.b); mueveNudo(M, n, n.x + (dirDe(geo(M, m)) == 'X' ? .1 : 0), n.y + (dirDe(geo(M, m)) == 'Y' ? .1 : 0));
        const pen = pendientes(M); quitaArch(M); const q = exportar(M).proyecto; return {pen, despues: pendientes(M), quitados: M.arch.quitados, claves: Object.keys(q), aligerada: q.losa_aligerada}; }""",
           casos["vigas de cimentación y losa aligerada"])
    assert any("vigas de cimentación" in t for t in r["pen"]) and r["despues"] == [] and r["quitados"] == r["pen"], r
    assert "vigas_cimentacion" not in r["claves"] and r["aligerada"] == {"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 650}, r   # lo que no depende del dibujo sigue
    ok(f"ida y vuelta sin pérdida: {iguales} proyectos variados ({'; '.join(casos)}) vuelven idénticos al abrir y al reabrir lo guardado, "
       f"con la misma respuesta de /api/evaluar y sin reparación; {rechazados} archivos que el motor tampoco acepta se rechazan con su motivo; "
       "cambiar el dibujo deja pendientes a la vista los datos del archivo que ya no corresponden")


def main():
    puerto = puerto_libre(8123)
    url = f"http://127.0.0.1:{puerto}"
    entorno = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}                          # la prueba corre sin modelo
    srv = subprocess.Popen([sys.executable, "-X", "utf8", str(AQUI / "arrancar.py"), "--puerto", str(puerto), "--sin-chat"], env=entorno,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(url + "/api/catalogo/CO", timeout=2).read()
                break
            except OSError:
                assert srv.poll() is None, srv.stderr.read().decode(errors="replace")[-2000:]
                time.sleep(0.5)
        else:
            raise AssertionError("el servidor no arrancó")
        print(f"servidor en {url}", flush=True)
        with sync_playwright() as pw:
            nav = pw.chromium.launch()
            for ancho in (1300, 375):
                recorrido(nav, url, ancho)
            nav.close()
    finally:
        srv.terminate()
    (EV / "prueba_e2e.txt").write_text("\n".join(hechos) + "\n", encoding="utf-8")
    assert SISMO_VISTO, "ningún recorrido de Colombia mostró la tarjeta de análisis sísmico con barras"
    print(f"prueba de punta a punta: OK ({len(hechos)} comprobaciones en 1300 px y 375 px; tarjeta sísmica con barras en {len(SISMO_VISTO)} revisiones; opción «Reducir el giro» en {len(TORSION_VISTA)})")


if __name__ == "__main__":
    main()
