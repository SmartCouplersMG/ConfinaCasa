"""Prueba de prototipo_v2.html con Playwright (escritorio 1300 px y celular 375 px) y del JSON exportado contra
motor/proyecto.py y el motor. Escribe evidencia/ y termina con código 1 si algo falla.
Uso: python -X utf8 03_diseno/front/v2/probar_v2.py        (antes: generar_muestra.py; la vista 3D necesita internet)
"""
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent.parent
EV = AQUI / "evidencia"
EV.mkdir(exist_ok=True)
hechos = []


def ok(texto):
    hechos.append(texto); print("  ok ·", texto)


def validar(ruta):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(RAIZ / "motor" / "proyecto.py"), "validar", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


def motor(ruta):
    """Salida real del motor para un JSON exportado (confirmado aquí), para contrastar lo que pinta el front."""
    cod = ("import sys, json; sys.path.insert(0, sys.argv[1]); import proyecto as P, flujo;"
           "p = json.load(open(sys.argv[2], encoding='utf-8'));"
           "print(json.dumps(flujo.a_json(P.evaluar(P.confirmar(p, 'prueba', '2026-11-30')))))")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", cod, str(RAIZ / "motor"), str(ruta)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-1500:]
    return json.loads(r.stdout)


def largo(m):
    from fractions import Fraction as F
    return round(float(F(str(m["L"]))), 3)


PROHIBIDO = ("se queda quieto", "se fisura", "la casa gira", "pivote", "centro de rigidez", "se abomba", "volcar", "ladearse")

with sync_playwright() as pw:
    nav = pw.chromium.launch()
    pg = nav.new_page(viewport={"width": 1300, "height": 900})
    errores = []
    pg.on("console", lambda m: m.type == "error" and errores.append(m.text))
    pg.on("pageerror", lambda e: errores.append(str(e)))
    pg.goto((AQUI / "prototipo_v2.html").as_uri())
    ev = pg.evaluate
    foto = lambda n, **k: pg.screenshot(path=EV / n, **k)

    def px(x, y):                                           # metros del plano → píxeles de pantalla
        pg.evaluate("document.querySelector('#svg').scrollIntoView({block: 'center'})")
        return pg.evaluate("([x,y])=>{const p=new DOMPoint(x*100,y*100).matrixTransform(document.querySelector('#svg').getScreenCTM());return [p.x,p.y]}", [x, y])

    clic = lambda x, y, **k: pg.mouse.click(*px(x, y), **k)

    def arrastra(x0, y0, x1, y1):
        a = px(x0, y0); pg.mouse.move(*a); pg.mouse.down(); b = px(x1, y1)
        pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pg.mouse.move(*b); pg.mouse.up()

    def exporta(nombre):
        pg.click("#t-fijar"); pg.click("#b-exp")
        f = EV / nombre; f.write_text(pg.input_value("#json"), encoding="utf-8"); return f

    def fija(nombre="Prueba Playwright"):
        pg.click("#t-fijar")
        if not pg.is_checked("#rev"): pg.check("#rev")
        pg.fill("#por", nombre); pg.locator("#por").blur()
        assert pg.locator("#bloq li").count() == 0, pg.locator("#bloq li").all_inner_texts()
        pg.click("#b-fijar")

    T = lambda i, t: pg.click(f"#tab .tarj[data-t={i}] button:text-is('{t}')")

    # ------------------------------------------------------------ dibujo por nudos
    print("1. dibujo por nudos")
    pg.click("#b-blanco")
    clic(0, 0); pg.mouse.move(*px(4.02, 0.13))
    assert "4,00 m · 0° · 0°" in pg.text_content("#medida"), pg.text_content("#medida")       # longitud, ángulo y ajuste visibles
    clic(4.02, 0.13)
    assert ev("[E.muros.length, E.nudos.length]") == [1, 2] and ev("geo(E, E.muros[0]).L") == 4
    ok("un muro con dos clics; el segundo se ajustó a 0° y a la grilla (4,02; 0,13 → 4,00; 0,00) con medida visible")
    for a, b in (((4, 0), (4, 3)), ((4, 3), (0, 3)), ((0, 3), (0, 0))):
        pg.click("#h-muro"); clic(*a); clic(*b)
    assert ev("[E.muros.length, E.nudos.length]") == [4, 4]
    ok("los nudos se comparten: 4 muros cerrados usan 4 nudos")
    pg.click("#h-muro"); clic(0, 0); pg.mouse.move(*px(1.52, 1.47)); assert "45°" in pg.text_content("#medida"); pg.keyboard.press("Escape")
    ok("ajuste a 45° indicado mientras se dibuja; Esc cancela")
    pg.click("#h-sel"); arrastra(4, 0, 4.52, 0.03)
    assert ev("E.nudos.find(n => n.id == E.muros[0].b).x") == 4.5 and ev("geo(E, E.muros[1]).L") > 3
    ok("arrastrar un nudo mueve los dos muros que lo comparten (uno queda inclinado)")
    pg.click("#b-des"); assert ev("geo(E, E.muros[1]).L") == 3
    clic(*ev("(() => { const g = geo(E, E.muros[0]); return en(g, g.L / 2, -.3); })()"))               # clic en la cota
    assert pg.is_visible("#pop") and pg.input_value("#pop [data-p=L]") == "4,00"
    pg.fill("#pop [data-p=L]", "4/2"); pg.click("#pop-ok"); assert "no es un número" in pg.inner_text("#pop-err")
    pg.fill("#pop [data-p=L]", "5"); pg.click("#pop-ok"); assert ev("geo(E, E.muros[0]).L") == 5
    pg.click("#b-des"); assert ev("geo(E, E.muros[0]).L") == 4
    ok("cota editable escribiendo un número (clic en la cota); «4/2» se rechaza completo")

    # ------------------------------------------------------------ vanos
    print("2. puertas y ventanas")
    ev("cambia(() => E.vanosRev = true)")
    pg.click("#h-ventana"); clic(2, 0)
    v = ev("E.vanos[0]"); assert v["muro"] == ev("E.muros[0].id") and v["conf"] is False and v["d"] == 1.4, v
    assert ev("E.vanosRev") is False
    ok(f"ventana colocada con un clic y asignada al muro {v['muro']}; crear un vano anula «están todos los vanos»")
    clic(2, 0, button="right"); assert pg.is_visible("#pop") and "Ventana" in pg.inner_text("#pop")
    for k, val in (("w", "1,00"), ("alto", "1,10"), ("alf", "1,00"), ("d", "0,80")):
        pg.fill(f"#pop [data-p={k}]", val)
    foto("02_editor_vano_clic_derecho.png"); pg.click("#pop-ok")
    v = ev("E.vanos[0]"); assert (v["w"], v["alto"], v["alf"], v["d"], v["conf"]) == (1, 1.1, 1, 0.8, True), v
    ok("clic derecho abre el editor: ancho, alto, alféizar y distancia desde el extremo guardados")
    clic(1.3, 0, button="right"); pg.fill("#pop [data-p=d]", "3,50"); pg.click("#pop-ok")
    assert "No cabe" in pg.inner_text("#pop-err") and ev("E.vanos[0].d") == 0.8; pg.click("[data-act=popNo]")
    arrastra(1.3, 0, 9, 0.4); assert ev("E.vanos[0].d") == 2.9                       # tope: L − ancho − 0,10
    arrastra(3.4, 0, -5, 0); assert ev("E.vanos[0].d") == 0.1
    ok("la ventana se desliza sobre su muro y no se sale (topes 0,10 y 2,90 m)")
    arrastra(0, 0, -0.5, 0)                                                          # mover el nudo inicial del muro
    assert ev("en(geo(E, E.muros[0]), E.vanos[0].d).map(r3)") == [-0.4, 0]
    pg.click("#b-des"); ok("si el muro se mueve, el vano lo acompaña (−0,50 m en x)")
    foto("01_dibujo_1300.png")

    # ------------------------------------------------------------ columna a mano; mover el nudo por cota o por arrastre
    print("3. columnas a mano y nudos")
    pg.click("#h-col"); clic(0.04, 0.03)
    assert pg.is_visible("#pop") and ev("E.columnas[0]") | {"id": 0} == {"id": 0, "piso": 1, "x": 0, "y": 0, "bx": None, "by": None, "origen": "usuario"}
    pg.click("#pop-ok"); assert "no es un número" in pg.inner_text("#pop-err")           # no se supone ninguna sección
    pg.fill("#pop [data-p=bx]", "15,5"); pg.fill("#pop [data-p=by]", "12"); pg.click("#pop-ok")
    assert ev("[E.columnas[0].bx, E.columnas[0].by]") == [0.155, 0.12]
    ok("columna añadida a mano: posición con un clic (pegada al nudo), sección escrita por el usuario; sin sección no se guarda")
    clic(0, 0, button="right")                                                       # el nudo está encima de la columna
    assert "NUDO" in pg.inner_text("#pop").upper(); pg.fill("#pop [data-p=x]", "-0,50"); pg.click("#pop-ok")
    assert ev("[E.columnas[0].x, E.columnas[0].y]") == [-0.5, 0]; pg.click("#b-des")
    arrastra(0, 0, -0.5, 0); assert ev("[E.columnas[0].x, E.columnas[0].y]") == [-0.5, 0]; pg.click("#b-des")
    clic(*ev("(() => { const g = geo(E, E.muros[3]); return en(g, g.L / 2, -.3); })()"))               # muro que termina en ese nudo: cambiar su longitud
    pg.fill("#pop [data-p=L]", "3,50"); pg.click("#pop-ok"); assert ev("[E.columnas[0].x, E.columnas[0].y]") == [0, -0.5]; pg.click("#b-des")
    ok("mover un nudo por cota (coordenada o longitud del muro) o por arrastre lleva igual su columna")
    ev("UI.sel = {k: 'c', id: E.columnas[0].id}; abrePop(UI.sel, [300, 300])")
    assert pg.input_value("#pop [data-p=bx]") == "15,5"; pg.click("#pop-ok"); assert ev("E.columnas[0].bx") == 0.155
    ok("la sección se muestra con un decimal (15,5 cm) y guardar sin tocarla conserva el valor exacto")
    ev("cambia(() => E.columnas = [])")

    # ------------------------------------------------------------ datos guiados, contorno, cimentación, exportar y validar
    print("4. preguntas guiadas, contorno y exportación")
    pg.click("#t-datos")
    T("tipologia", "Sí"); T("uso", "Sí, solo vivienda"); T("ubicacion", "Villavicencio (Meta)"); T("pisos", "1 piso")
    for i, val in (("altura", "2,40"), ("espesor", "12")):
        pg.fill(f"#tab [data-num={i}]", val); pg.press(f"#tab [data-num={i}]", "Tab")
    T("cubierta", "Liviano, a un agua"); T("suelo", "No sé")
    assert pg.get_attribute("#contorno", "data-ok") == "false" and "4,12 × 3,12 m · 12,85 m² · sin confirmar" in pg.text_content("#contorno-t")
    assert "4,12 × 3,12 m" in pg.inner_text("#tab .tarj[data-t=contorno]")
    T("contorno", "Sí, es ese rectángulo"); assert pg.get_attribute("#contorno", "data-ok") == "true" and "confirmado" in pg.text_content("#contorno-t")
    T("cimentacion", "Zapatas aisladas"); assert pg.locator("#tab .tarj[data-t=cim_medidas]").count() == 0
    p = ev("exportar().proyecto"); assert "cimentacion" not in p and any("zapatas aisladas" in x and "no cubre" in x for x in p["supuestos"]), p.get("supuestos")
    T("cimentacion", "Vigas de concreto corridas bajo los muros")
    for k, val in (("b_mm", "300"), ("h_mm", "300"), ("fondo_mm", "600"), ("sobresale_mm", "100")):
        pg.fill(f"#tab [data-cim={k}]", val)
    pg.click("#tab [data-act=cim]"); p2 = ev("exportar().proyecto")
    assert p2["cimentacion"]["b_mm"] == 300 and p2["cimentacion"]["ciclopeo"] == "no_aplica" and any("vigas de concreto corridas" in x for x in p2["supuestos"])
    ok("cimentación: el tipo elegido viaja en el proyecto; con zapatas no se piden ni envían medidas de viga y se deriva; con vigas corridas sí")
    pg.click("#t-fijar"); pg.check("#rev"); pg.fill("#por", "Prueba"); pg.locator("#por").blur()
    assert pg.locator("#bloq li").count() == 0, pg.locator("#bloq li").all_inner_texts()
    f = exporta("a_dibujado_ortogonal.json"); cod, txt = validar(f); assert cod == 0, txt
    c = json.loads(f.read_text(encoding="utf-8"))["diafragmas"]["1"][0]["contorno"]
    assert [round(c[2][0] - c[0][0], 3), round(c[2][1] - c[0][1], 3)] == [float(pg.get_attribute("#contorno", "data-w")), float(pg.get_attribute("#contorno", "data-h"))] == [4.12, 3.12]
    ok(f"plano dibujado a mano exportado → proyecto.py validar: {txt.splitlines()[-1]}; el contorno exportado (4,12 × 3,12 m) es el dibujado y confirmado")
    pg.click("#b-fijar"); pg.wait_for_selector("#sin-caso")
    ok("plano que no es el del ejemplo: «no hay respuesta del motor», sin resultado inventado")
    pg.click("#h-sel"); clic(4, 3, button="right"); pg.fill("#pop [data-p=x]", "4,50"); pg.click("#pop-ok")            # mover un nudo cambia el contorno
    assert pg.get_attribute("#contorno", "data-ok") == "false" and "sin confirmar" in pg.text_content("#contorno-t")
    pg.click("#t-fijar"); assert any("contorno de la losa cambió" in x for x in pg.locator("#bloq li").all_inner_texts())
    assert "diafragmas" not in ev("exportar().proyecto")
    pg.click("#t-datos"); assert "confírmelo de nuevo" in pg.inner_text("#tab .tarj[data-t=contorno]")
    pg.click("#b-des"); assert pg.get_attribute("#contorno", "data-ok") == "true"
    ok("contorno: mover un nudo anula la confirmación, bloquea el fijado y deja de exportarse hasta confirmarlo de nuevo")

    # ------------------------------------------------------------ reparación
    print("5. reparación")
    pg.click("#h-muro"); clic(5, 3.05); clic(1, 3.05)                               # muro montado sobre el de y = 3
    pg.click("#h-sel"); n = int(pg.inner_text("#n-rep")); assert n >= 2
    ev("E.vanosRev = true"); antes = ev("E.muros.length"); pg.click("#b-rep"); assert pg.is_visible("#rep-card")
    pasos = pg.locator("#rep-card ol li").all_inner_texts(); assert any("se monta" in p for p in pasos), pasos
    assert ev("E.muros.length") == antes                                            # proponer no cambia nada
    pg.click("[data-act=repVer][data-v=antes]"); foto("03_reparacion_antes.png")
    pg.click("[data-act=repVer][data-v=despues]"); foto("04_reparacion_despues.png")
    pg.click("#rep-ok"); assert ev("planReparacion(E).pasos.length") == 0 and not pg.is_visible("#rep-card") and ev("E.vanosRev") is False
    ok(f"reparación de un solape: {len(pasos)} cambios propuestos con antes/después, aplicados solo al aceptar; reparar anula la revisión de vanos")
    for p in pasos: print("       ·", p)
    ev("cambia(() => { creaMuro(E, {x: 1, y: 1}, {x: 3, y: 4}, 1); creaMuro(E, {x: 2, y: 2}, {x: 2.04, y: 2.03}, 1); })")       # cruce y nudos casi juntos
    t = " ".join(p["texto"] for p in ev("planReparacion(E).pasos")); assert "se cruzan" in t and "se unen" in t, t
    pg.click("#b-des"); ok("la misma función detecta cruces sin nudo y nudos casi coincidentes")
    pg.click("[data-act=piso][data-n='2']"); ev("cambia(() => E.vanosRev = true)"); pg.click("[data-act=copiar]")
    assert ev("E.muros.filter(m => m.piso == 2).length") > 0 and ev("E.vanosRev") is False; pg.click("#b-des"); pg.click("[data-act=piso][data-n='1']")
    ok("copiar los muros al piso 2 anula la revisión de vanos")

    # ------------------------------------------------------------ 3D
    print("6. vista 3D")
    pg.click("#b-3d"); pg.wait_for_selector("#tres canvas"); pg.wait_for_timeout(300)
    assert ev("!!window.THREE && THREE.REVISION") == "128" and not errores, errores
    n1 = ev("T.g.children.length"); assert "sin definir / ilustrativo" in pg.inner_text("#tres-ley")
    foto("05_3d_dibujado.png"); pg.click("#b-ilus"); n2 = ev("T.g.children.length"); assert n2 < n1; pg.click("#b-ilus"); pg.click("#b-plano")
    ok(f"3D con Three.js r128 sin errores de consola; lo no definido va en malla con la etiqueta «sin definir / ilustrativo» y se puede ocultar ({n1} → {n2} piezas)")

    # ------------------------------------------------------------ resultados del ejemplo CO
    print("7. resultados, tablero y «Ver por qué» (Colombia)")
    pg.click("#b-inicio"); pg.click("#b-ej")
    assert ev("planReparacion(E).pasos.length") == 0 and pg.locator("#tab .chip:text('dato del ejemplo')").count() >= 10
    assert "6,12 × 8,12 m · 49,69 m² · confirmado" in pg.text_content("#contorno-t")
    pg.click("#t-fijar"); assert any("todas las puertas y ventanas" in x for x in pg.locator("#bloq li").all_inner_texts())
    fija(); pg.wait_for_selector("#dictamen")
    fbase = exporta("c_ejemplo_co.json"); cod, txt = validar(fbase); assert cod == 0, txt
    d = json.loads(fbase.read_text(encoding="utf-8"))["diafragmas"]
    assert d["1"][0]["contorno"] == d["2"][0]["contorno"] == [[-0.06, -0.06], [6.06, -0.06], [6.06, 8.06], [-0.06, 8.06]]
    ok("ejemplo: el contorno mostrado (6,12 × 8,12 m, 49,69 m²) es exactamente el exportado en los dos niveles")
    pg.click("#t-res"); r = pg.inner_text("#tab")
    assert "SIMULADO" in r and "De 81 requisitos, la app no comprueba completos" in r and "CON HALLAZGOS" in r
    assert "su casa cumple" not in r.lower() and pg.locator("#tablero .tile").count() == 7 and pg.locator("#hallazgos > li").count() == 5
    pg.click("#tablero .tile >> nth=1"); assert "Qué hacer" in pg.inner_text("#detalle")
    foto("06_resultados_1300.png", full_page=True)
    ok("resultados: dictamen del servidor, «81 requisitos… no comprueba completos», tablero de 7 elementos, 5 hallazgos con «qué hacer»")

    def por_que(texto, archivo, pide, cerrar=True):
        pg.click(f"#hallazgos > li:has-text('{texto}') >> [data-act=pq]")
        t = pg.inner_text("#pq")
        assert pg.is_visible("#pq") and "ilustrativo" in pg.inner_text("#pq-ilus") and "Qué compara" in t and "Para qué sirve" in t and "Qué hacer" in t
        assert not any(x in t.lower() for x in PROHIBIDO), [x for x in PROHIBIDO if x in t.lower()]
        assert pg.locator(f"#pq {pide}").count() > 0, (texto, pide)
        pg.wait_for_timeout(350); pg.locator("#pq").screenshot(path=EV / archivo); cifras = pg.inner_text("#pq-cifras").replace("\n", " ")
        if cerrar: pg.click("#pq-x")
        ok(f"«Ver por qué» · {texto}: comparación geométrica + cifras del motor [{cifras[:80]}]")

    verdes = lambda: sorted(float(x) for x in ev("[...document.querySelectorAll('#svgq line.cuenta')].map(l => l.dataset.l)"))
    R0 = motor(fbase)
    por_que("dirección X del piso 1", "07_porque_longitud.png", "#svgq line.excl", cerrar=False)
    regla = lambda R, piso, d, cuenta: sorted(largo(m) for m in R["muros_regla"] if m["piso"] == piso and m["direccion"] == d and m["cuenta"] is cuenta)
    assert verdes() == regla(R0, 1, "X", True) == [] and ev("document.querySelectorAll('#svgq line.excl').length") == len(regla(R0, 1, "X", False)) == 9
    assert "9 no cuentan: no tiene columna en sus dos extremos" in pg.inner_text("#pq-excl"); pg.click("#pq-x")
    ok("sin columnas, ningún tramo se pinta en verde: los 9 de X salen en gris con el motivo que da muros_regla")
    por_que("sin muro confinado debajo", "08_porque_sin_apoyo.png", "#svgq line.tramo")
    pg.click("#hallazgos > li:has-text('sin muro confinado debajo') >> [data-act=verH][data-m='3d']"); pg.wait_for_timeout(300)
    assert ev("UI.modo") == "3d" and ev("UI.piso") == 2 and not errores; foto("09_3d_hallazgo.png")
    pg.click("#hallazgos > li:has-text('sin muro confinado debajo') >> [data-act=verH][data-m=plano]"); assert pg.locator("#svg line.foco").count() == 9
    ok("cada hallazgo se señala en el plano (9 tramos en rojo, piso 2) y en 3D")

    # chat
    pg.click("[data-act=dice][data-q='¿Mi casa está bien?']"); m = pg.locator("#msgs .msg.ia").last.inner_text()
    assert "Resultado del motor: CON HALLAZGOS" in m and "No puedo responder esto con el material disponible" in m and "SIMULADO" in m
    pg.click("[data-act=dice][data-q='¿Cada cuánto van las columnas?']"); pg.click("#msgs .cita >> nth=0")
    m = pg.locator("#msgs .msg.ia").last.inner_text(); assert "NSR10-TituloE#E.4.3.2-E.4.3.4" in m and "E.4.3.3 — UBICACIÓN" in m
    pg.fill("#q", "¿puedo quitar una columna?"); pg.press("#q", "Enter")
    assert "No puedo darle una respuesta verificada" in pg.locator("#msgs .msg.ia").last.inner_text()
    pg.click("[data-act=dice][data-q='Revisa mi dibujo']"); assert "reparar_geometria" in pg.locator("#msgs .msg.ia").last.inner_text()
    foto("10_chat_1300.png")
    ok("chat: resultado del motor pegado tal cual + abstención real, respuesta de muestra con cita y ficha de la fuente, texto seguro, herramienta reparar")

    # ------------------------------------------------------------ alternativa: versión propia y comprobación al aceptar
    print("8. propuesta de mejora")
    pg.click("#t-mejora"); t = pg.inner_text("#tab")
    assert "42 COLUMNAS" in t.upper() and "17 × 12 cm" in t and "12 × 17 cm" in t and "seccion_propuesta" in t and "Resuelto" not in t
    pg.click("#b-capa"); assert pg.locator("#svg rect[stroke='#d00000']").count() > 10; foto("11_mejora_capa_plano.png")
    pg.click("#b-3d"); pg.wait_for_timeout(300); foto("12_mejora_capa_3d.png"); pg.click("#b-plano")
    # (a) editar mientras se espera: la respuesta atrasada no puede validar otra alternativa
    ev("UI.latencia = 900"); d0 = ev("UI.descartadas"); pg.click("#b-eval-alt"); pg.wait_for_selector("#alt-espera")
    pg.click("#alt-tabla summary"); pg.fill("#tab [data-alt='0'][data-c=bx]", "8"); pg.press("#tab [data-alt='0'][data-c=bx]", "Tab")
    pg.wait_for_timeout(1300)
    assert ev("UI.descartadas") == d0 + 1 and ev("UI.alt.estado") is None and ev("UI.alt.res") is None
    assert not pg.is_visible("#alt-res") and not pg.is_visible("#b-acepta") and "Resuelto" not in pg.inner_text("#tab")
    ok("alternativa editada (17 → 8 cm) mientras el motor respondía: la respuesta se descarta, no hay «Resuelto» ni botón de aceptar")
    ev("UI.latencia = 350"); pg.click("#b-eval-alt"); pg.wait_for_selector("#alt-sin")
    ok("la alternativa editada no tiene respuesta congelada: no se afirma nada")
    pg.fill("#tab [data-alt='0'][data-c=bx]", "17"); pg.press("#tab [data-alt='0'][data-c=bx]", "Tab")
    pg.click("#b-eval-alt"); pg.wait_for_selector("#alt-res"); t = pg.inner_text("#alt-res")
    res = ev("UI.alt.res"); assert res["base"] == ev("UI.fijado.clave") and res["cand"] == ev("claveAlt()") and res["altRev"] == ev("UI.alt.rev")
    cta = {e: pg.locator(f"#alt-res details[data-cmp={e}] li").count() for e in ("resuelto", "persiste", "empeora", "nuevo", "ya_no_evaluable")}
    assert cta == {"resuelto": 6, "persiste": 5, "empeora": 0, "nuevo": 8, "ya_no_evaluable": 0}, cta
    assert "Longitud de muros, piso 1, dirección Y" in pg.inner_text("#alt-res details[data-cmp=resuelto]") and "faltaban columnas" not in t
    assert "tiene 13,70 m de muros que cuentan; necesita 16,56 m" in pg.text_content("#alt-res details[data-cmp=persiste]")
    foto("13_mejora_resultado.png", full_page=True)
    ok(f"alternativa evaluada con su revisión y las claves de base y candidato; comparación por chequeo y ámbito: {cta}")
    # (b) al aceptar se comprueba otra vez: se altera la alternativa por debajo de la interfaz
    ev("UI.alt.cols[0].bx = 0.08"); ev("ACT.aceptaAlt(); pinta()")
    assert ev("E.columnas.length") == 0 and ev("vigente()") is True and "no corresponde a la alternativa actual" in pg.inner_text("#aviso")
    ok("aceptar con un resultado que no es de la alternativa actual se rechaza: el plano no cambia")
    # (c) variante: quitar una columna propuesta → resultado propio (columna faltante), aceptar y fijar de nuevo
    ev("UI.alt.cols[0].bx = 0.17; UI.alt.rev++; pinta()")
    pg.click("#tab [data-alt='0'][data-c=usar]"); pg.click("#b-eval-alt"); pg.wait_for_selector("#alt-res"); pg.click("#b-acepta")
    assert ev("E.columnas.length") == 41 and ev("vigente()") is False and "fije de nuevo" in pg.inner_text("#aviso")
    assert pg.locator("#msgs .msg.viejo").count() >= 1                                # el chat marca lo de la versión anterior
    ok("aceptar una alternativa evaluada cambia la geometría (41 columnas), invalida el fijado y marca como antiguos los mensajes del chat")

    # ------------------------------------------------------------ resultados vencidos
    print("9. resultados vencidos")
    pg.click("#t-res"); assert pg.is_visible("#caducado")
    act = pg.locator("#tab .viejo button:not([disabled])").all_inner_texts(); assert act == ["Fijar de nuevo"], act
    ev("ACT.pq({dataset: {n: '1'}}); ACT.verH({dataset: {n: '1', m: '3d'}}); pinta()"); assert not pg.is_visible("#pq") and ev("UI.modo") == "plano" and ev("UI.foco") is None
    pg.click("#t-mejora"); assert pg.is_visible("#mejora-vencida") and not pg.is_visible("#b-eval-alt")
    ok("tras editar, los botones de resultados, «Ver por qué», 3D del hallazgo y la alternativa quedan deshabilitados; solo queda «Fijar de nuevo»")
    fija(); pg.wait_for_selector("#dictamen"); assert pg.locator("#hallazgos > li").count() == 12
    por_que("Faltan columnas", "17_porque_columna_faltante.png", "#svgq circle.foco animate", cerrar=False)
    ev("cambia(() => E.decl.A8 = 'si')"); assert not pg.is_visible("#pq")
    ok("«Ver por qué» abierto se cierra al editar el plano (no se dibuja una explicación antigua sobre la casa modificada)")
    ev("cambia(() => delete E.decl.A8)")

    # ------------------------------------------------------------ «Ver por qué» con los datos estructurados (plano con las 42 columnas)
    print("10. «Ver por qué» contra muros_regla y datos del motor")
    pg.click("#b-inicio"); pg.click("#b-ej"); fija(); pg.wait_for_selector("#dictamen"); pg.click("#t-mejora")
    pg.click("#b-eval-alt"); pg.wait_for_selector("#alt-res"); pg.click("#b-acepta"); fija(); pg.wait_for_selector("#dictamen")
    assert pg.locator("#hallazgos > li").count() == 7
    falt = exporta("d_ejemplo_co_con_columnas.json"); cod, txt = validar(falt); assert cod == 0, txt
    R1 = motor(falt); pg.click("#t-res")
    por_que("dirección X del piso 1", "07b_porque_longitud_con_columnas.png", "#svgq line.cuenta animate", cerrar=False)
    v = verdes(); assert v == regla(R1, 1, "X", True) and abs(sum(v) - 13.7) < 1e-6 and "13,70 m" in pg.inner_text("#pq-cifras"); pg.click("#pq-x")
    ok(f"longitud piso 1 X: los {len(v)} tramos en verde son exactamente los de muros_regla con cuenta = true y suman 13,70 m (la cifra de la barra)")
    por_que("dirección X del piso 2", "07c_porque_longitud_piso2.png", "#svgq line.excl", cerrar=False)
    v = verdes(); assert v == regla(R1, 2, "X", True) and abs(sum(v) - 7.0) < 1e-6
    nex = ev("document.querySelectorAll('#svgq line.excl').length"); assert nex == len(regla(R1, 2, "X", False)) > 0; pg.click("#pq-x")
    ok(f"longitud piso 2 X: 7,00 m en verde (no los 15,90 m dibujados); {nex} tramos excluidos en gris con su motivo")
    chq = lambda met, amb: next(k for k in R1["chequeos"] if k["metodo"] == met and k["ambito"] == amb)
    por_que("repartidos hacia un lado", "14_porque_simetria.png", "#svgq circle animate", cerrar=False)
    D = chq("co_simetria_E362", "nivel 2 X")["datos"]; mr = {m["id"]: largo(m) for m in R1["muros_regla"]}
    assert verdes() == sorted(mr[i] for i in D["muros"]) and abs(sum(verdes()) - 7.0) < 1e-6
    assert f"{D['centro_longitudes']:.2f}".replace(".", ",") in pg.inner_text("#pq-cifras") and ev("document.querySelectorAll('#svgq animateTransform').length") == 0
    pg.click("#pq-x"); ok("simetría: en verde solo los muros de datos.muros; se comparan el centro de longitudes y el del rectángulo, sin giro")
    por_que("una sola línea", "15_porque_mismo_plano.png", "#svgq line.plano", cerrar=False)
    D = chq("co_mismo_plano_E363", "nivel 2 X")["datos"]
    assert sorted(float(x) for x in ev("[...document.querySelectorAll('#svgq line.plano')].map(l => l.dataset.l)")) == sorted(mr[i] for i in D["muros_plano"]); pg.click("#pq-x")
    ok("un solo plano: en rojo exactamente datos.muros_plano")
    por_que("Columnas demasiado separadas", "16_porque_separacion.png", "#svgq line.peor", cerrar=False)
    assert float(pg.get_attribute("#svgq line.peor", "data-l")) == 3.9 and "Piso 2: 3,90 m entre columnas (máximo 3,60 m)" in pg.inner_text("#pq-tramos"); pg.click("#pq-x")
    ok("separación: el tramo animado (3,90 m, piso 2) lleva su propio valor, límite y piso")
    por_que("sin columna debajo", "17b_porque_columna_sin_apoyo.png", "#svgq circle.foco")
    ok("causas separadas: «columna del 2.º piso sin columna debajo» ya no se presenta como columna faltante")
    pg.click("#t-mejora"); assert "columna alineada debajo" in pg.inner_text("#sin-prop")

    # ------------------------------------------------------------ respuestas atrasadas del evaluar
    print("11. respuestas atrasadas")
    ev("UI.latencia = 900"); pg.click("#t-datos"); T("A8", "Sí"); assert ev("vigente()") is False
    fija(); pg.click("#t-datos"); T("A8", "No sé")                                   # se edita antes de que llegue la respuesta
    pg.wait_for_timeout(1200); pg.click("#t-res")
    assert pg.is_visible("#descartadas") and pg.is_visible("#caducado") and not pg.is_visible("#dictamen")
    ev("UI.latencia = 350"); ok("una respuesta de evaluación que llega después de editar se descarta y se avisa")

    # ------------------------------------------------------------ revisión de vanos al borrar
    print("12. revisión de vanos")
    pg.click("#b-inicio"); pg.click("#b-ej"); pg.click("#t-fijar"); pg.check("#rev"); assert ev("E.vanosRev") is True
    clic(3, 0, button="right"); assert "Puerta" in pg.inner_text("#pop"); pg.click("[data-act=popDel]")
    assert ev("E.vanosRev") is False and not pg.is_checked("#rev") and any("todas las puertas y ventanas" in x for x in pg.locator("#bloq li").all_inner_texts())
    ok("borrar una puerta desmarca «están todas las puertas y ventanas» y bloquea el fijado hasta revisarlo de nuevo")

    # ------------------------------------------------------------ muro inclinado: bloquea
    print("13. muro inclinado")
    pg.click("#b-inicio"); pg.click("#b-ejd"); pg.click("#t-fijar")
    assert "El motor todavía no evalúa muros inclinados: enderécelo o quítelo para revisar" in pg.inner_text("#av-diag")
    pg.check("#rev"); pg.fill("#por", "Prueba"); pg.locator("#por").blur()
    b = pg.locator("#bloq li").all_inner_texts(); assert len(b) == 1 and "muros inclinados" in b[0] and "M40" in b[0], b
    assert pg.is_disabled("#b-exp"); pg.click("#b-fijar"); assert ev("UI.fijado") is None and ev("UI.tab") == "fijar"
    foto("18_diagonal_bloquea_fijar.png", full_page=True)
    pg.click("#b-3d"); pg.wait_for_timeout(300); foto("19_diagonal_3d.png"); pg.click("#b-plano")
    ok("muro inclinado: se dibuja y se ve en 3D, pero bloquea el fijado y la exportación (no se evalúa un plano sin él)")
    ev("borraSel({k: 'm', id: 'M40'}); pinta()"); pg.click("#b-rep"); pg.click("#rep-ok"); fija(); pg.wait_for_selector("#dictamen")
    ok("al quitar el muro inclinado (y aceptar la reparación del tramo partido) el plano vuelve a poder fijarse y evaluarse")

    # ------------------------------------------------------------ Perú
    print("14. Perú")
    pg.click("#b-inicio"); pg.click("[data-act=pais][data-p=PE]"); pg.click("#b-ej"); fija(); pg.wait_for_selector("#dictamen")
    assert "NO EVALUABLE" in pg.inner_text("#dictamen")
    pg.click("#t-mejora"); assert "no disponible para Perú" in pg.inner_text("#sin-prop")
    pg.click("#t-datos"); T("suelo", "Perfil S1"); fija(); pg.wait_for_selector("#dictamen"); assert "CON HALLAZGOS" in pg.inner_text("#dictamen")
    fpe = exporta("f_ejemplo_pe.json"); cod, txt = validar(fpe); assert cod == 0, txt
    pg.click("#t-res"); por_que("dirección X del piso 1", "20_porque_densidad_pe.png", "#svgq line.excl")
    assert "NSR" not in pg.inner_text("#tab"); foto("21_resultados_pe.png", full_page=True)
    pg.click("#h-col"); clic(0, 0); pg.fill("#pop [data-p=bx]", "15"); pg.fill("#pop [data-p=by]", "25"); pg.click("#pop-ok")
    pg.click("#h-col"); clic(0, 4); pg.fill("#pop [data-p=bx]", "15"); pg.fill("#pop [data-p=by]", "25"); pg.click("#pop-ok")
    assert ev("E.columnas.length") == 2 and ev("vigente()") is False
    fpe2 = exporta("g_ejemplo_pe_columnas_a_mano.json"); cod, txt = validar(fpe2); assert cod == 0, txt
    Rp = motor(fpe2); cuenta = [m["id"] for m in Rp["muros_regla"] if m["cuenta"]]; assert cuenta, "con dos columnas debería contar un tramo"
    ok(f"Perú: «no evaluable» sin suelo; con S1, hallazgos de densidad; propuesta «no disponible para Perú»; dos columnas añadidas a mano → el JSON valida y el motor ya cuenta {cuenta}")
    assert not errores, errores

    # ------------------------------------------------------------ celular 375 px
    print("15. celular 375 px")
    cel = nav.new_page(viewport={"width": 375, "height": 812}, has_touch=True, is_mobile=True)
    cel.on("console", lambda m: m.type == "error" and errores.append(m.text)); cel.on("pageerror", lambda e: errores.append(str(e)))
    cel.goto((AQUI / "prototipo_v2.html").as_uri())
    ancho = lambda: cel.evaluate("document.scrollingElement.scrollWidth")
    assert ancho() <= 375; cel.screenshot(path=EV / "30_inicio_375.png")
    cel.click("#b-ej"); assert ancho() <= 375, ancho(); cel.screenshot(path=EV / "31_editor_375.png", full_page=True)
    p = cel.evaluate("(() => { const m = W(E, 'M1'), q = en(geo(E, m), 3); const s = document.querySelector('#svg'); s.scrollIntoView({block: 'center'});"
                     "const r = new DOMPoint(q[0] * 100, q[1] * 100).matrixTransform(s.getScreenCTM()); return [r.x, r.y]; })()")
    cel.evaluate("([x, y]) => document.elementFromPoint(x, y).dispatchEvent(new PointerEvent('pointerdown', {pointerType: 'touch', pointerId: 7, clientX: x, clientY: y, bubbles: true}))", p)
    cel.wait_for_timeout(750); assert cel.is_visible("#pop") and "Puerta" in cel.inner_text("#pop")
    caja = cel.locator("#pop").bounding_box(); assert caja["x"] <= 1 and caja["width"] >= 370 and caja["y"] + caja["height"] >= 810
    cel.screenshot(path=EV / "32_pulsacion_larga_375.png"); cel.click("[data-act=popNo]")
    ok("celular: pulsación larga (evento táctil sintético) abre el editor de la puerta como hoja inferior")
    cel.tap("#t-fijar"); cel.check("#rev"); cel.fill("#por", "Prueba"); cel.locator("#por").blur(); cel.tap("#b-fijar"); cel.wait_for_selector("#dictamen")
    assert ancho() <= 375, ancho(); cel.screenshot(path=EV / "33_resultados_375.png", full_page=True)
    cel.tap("#hallazgos > li >> nth=0 >> [data-act=pq]"); assert cel.is_visible("#pq"); cel.wait_for_timeout(300); cel.screenshot(path=EV / "34_porque_375.png"); cel.tap("#pq-x")
    cel.tap("#b-3d"); cel.wait_for_selector("#tres canvas"); cel.wait_for_timeout(300); assert ancho() <= 375; cel.screenshot(path=EV / "35_3d_375.png")
    cel.tap("#b-chat"); assert cel.is_visible("#chat"); c = cel.locator("#chat").bounding_box(); assert c["y"] > 100 and c["y"] + c["height"] >= 810
    cel.tap("[data-act=dice][data-q='¿Mi casa está bien?']"); cel.screenshot(path=EV / "36_chat_hoja_inferior_375.png")
    ok("celular: sin desborde horizontal en inicio, editor, resultados y 3D; «Ver por qué» y chat como hoja inferior")
    assert not errores, errores
    nav.close()
(EV / "prueba_v2.txt").write_text("\n".join(hechos) + "\n", encoding="utf-8")
print(f"prueba del prototipo v2: OK ({len(hechos)} comprobaciones)")
