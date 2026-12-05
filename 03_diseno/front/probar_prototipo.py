"""Prueba del prototipo con Playwright (celular 375 px) y del JSON que exporta contra motor/proyecto.py.
Uso: python -X utf8 03_diseno/front/probar_prototipo.py      # escribe evidencia/ y termina con código 1 si algo falla
"""
import json
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
EV = AQUI / "evidencia"
EV.mkdir(exist_ok=True)


def validar(ruta):
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(RAIZ / "motor" / "proyecto.py"), "validar", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


def motor(codigo, *args):
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", f"import sys; sys.path.insert(0, r'{RAIZ / 'motor'}')\n" + codigo, *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-1500:]
    return r.stdout.strip()


with sync_playwright() as pw:
    nav = pw.chromium.launch()
    pg = nav.new_page(viewport={"width": 375, "height": 812}, has_touch=True)
    errores = []
    pg.on("console", lambda m: m.type == "error" and errores.append(m.text))
    pg.on("pageerror", lambda e: errores.append(str(e)))
    pg.goto((AQUI / "prototipo.html").as_uri())
    ancho = lambda: pg.evaluate("document.scrollingElement.scrollWidth")
    estado = lambda: pg.evaluate("JSON.parse(JSON.stringify(S))")
    exporta = lambda nombre: (EV / nombre).write_text(pg.evaluate("JSON.stringify(exportar(), null, 1)"), encoding="utf-8") and EV / nombre

    def pantalla(x, y):                                  # metros del plano → píxeles de pantalla
        pg.evaluate("scrollTo(0, 0)")
        return pg.evaluate("([x,y])=>{const p=new DOMPoint(x*100,y*100).matrixTransform(document.querySelector('#svg').getScreenCTM());return [p.x,p.y]}", [x, y])

    def arrastra(x0, y0, x1, y1):
        a, b = pantalla(x0, y0), pantalla(x1, y1)
        pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pg.mouse.move(*b); pg.mouse.up()

    def campo(f, valor):
        pg.fill(f"[data-f={f}]", valor); pg.press(f"[data-f={f}]", "Enter"); pg.locator(f"[data-f={f}]").blur()

    assert ancho() <= 375, ancho()
    pg.click("text=Cargar ejemplo")
    assert ancho() <= 375, f"desborde horizontal en el editor: {ancho()}"
    pg.screenshot(path=EV / "1_editor_375.png", full_page=True)

    # Fijar bloqueado con motivo visible; el validador de Python también rechaza ese JSON
    pg.click("#b-fijar")
    assert pg.is_visible("#v-editor") and not pg.is_visible("#v-res")
    motivos = pg.locator("#bloq li").all_inner_texts()
    assert len(motivos) == 3 and "sin cota" in motivos[0] and pg.inner_text("#mot").startswith("No se puede fijar (3)"), motivos
    cod, txt = validar(exporta("a_bloqueado.json"))
    assert cod == 1 and "sin cota" in txt and "vanos sin revisar" in txt, txt
    print("bloqueado:", motivos, "| proyecto.py:", txt.splitlines()[-1])

    # arrastre con ajuste a 5 cm, y deshacer
    arrastra(1.0, 4.0, 1.37, 4.33)
    m1 = next(w for w in estado()["paredes"] if w["id"] == "P1-M1")
    assert (m1["c"], m1["a"], m1["b"]) == (4.35, 0.35, 6.35), m1          # 0,33 → 0,35 y 0,37 → 0,35
    assert next(v for v in m1["vanos"])["s"] == 3.75
    pg.click("#b-des")
    m1 = next(w for w in estado()["paredes"] if w["id"] == "P1-M1")
    assert (m1["c"], m1["a"], m1["b"]) == (4, 0, 6), m1
    # alargar por el extremo (círculo) y editar la longitud con número
    pg.mouse.click(*pantalla(3.0, 6.0))                                  # selecciona P1-M2 (sin cota)
    assert "sin cota" in pg.inner_text("#panel")
    arrastra(3.0, 4.0, 3.0, 4.52)                                        # extremo a: 4,00 → 4,50
    assert next(w for w in estado()["paredes"] if w["id"] == "P1-M2")["a"] == 4.5
    assert next(w for w in estado()["paredes"] if w["id"] == "P1-M2")["origen"] == "sin_cota"     # arrastrar no lo resuelve
    campo("ini", "4"); campo("L", "4,00")
    m2 = next(w for w in estado()["paredes"] if w["id"] == "P1-M2")
    assert (m2["a"], m2["b"], m2["origen"]) == (4, 8, "usuario"), m2
    # ventana sin cota: se confirma con el botón; puerta nueva sobre P1-O y se desliza
    pg.mouse.click(*pantalla(2.1, 8.0))
    pg.click("text=La medida es correcta")
    pg.mouse.click(*pantalla(0.0, 6.5))
    pg.click("text=+ Puerta")
    nueva = estado()["paredes"][2]["vanos"][0]
    assert nueva["tipo"] == "puerta" and nueva["s"] == 3.55, nueva
    arrastra(0.0, 4.0, 0.0, 1.62)                                        # deslizar: −2,38 → −2,40
    nueva = estado()["paredes"][2]["vanos"][0]
    assert nueva["s"] == 1.15, nueva
    campo("an", "1,00")
    arrastra(0.0, 1.5, 0.0, -3.0)                                        # no puede salirse del muro
    assert estado()["paredes"][2]["vanos"][0]["s"] == 0

    campo("d", "1,20")
    pg.check("#rev"); pg.fill("#por", "Prueba Playwright")
    assert pg.locator("#bloq li").count() == 0, pg.locator("#bloq li").all_inner_texts()
    cod, txt = validar(exporta("b_sin_columnas.json"))
    assert cod == 0, txt
    print("listo para fijar | proyecto.py:", txt.splitlines()[-1])

    pg.click("#b-fijar")
    assert pg.is_visible("#v-res") and "DATOS SIMULADOS" in pg.inner_text("#v-res") and ancho() <= 375, ancho()
    assert "cumple" not in pg.inner_text("#v-res").lower().replace("incumplimientos", "")
    n = pg.locator("#svg2 rect[data-act=prop]").count()
    assert n > 0 and "Pendiente del backend" in pg.inner_text("#v-res")
    pg.screenshot(path=EV / "2_resultados_375.png", full_page=True)

    # responder una pregunta invalida el fijado; aceptar columnas devuelve al editor y obliga a fijar de nuevo
    pg.click("[data-act=resp][data-id=A8][data-r=si]")
    assert "cambiaron después de fijar" in pg.inner_text("#v-res") and pg.is_disabled("[data-act=aceptar]")
    pg.click("text=Volver al plano y fijar de nuevo"); pg.click("#b-fijar")
    pg.click("[data-act=aceptar]")
    assert pg.is_visible("#v-editor") and pg.evaluate("UI.fijado") is None and len(estado()["columnas"]) > 0
    pg.screenshot(path=EV / "3_columnas_aceptadas_375.png", full_page=True)
    pg.click("#b-fijar")
    assert pg.is_visible("#v-res")
    final = exporta("proyecto_exportado.json")
    cod, txt = validar(final)
    assert cod == 0, txt
    print(f"con {len(estado()['columnas'])} columnas | proyecto.py:", txt.splitlines()[-1])

    # extremo a extremo: confirmar en Python, pasar el JSON confirmado por el navegador y volver a exigir la huella
    conf = motor("import json, proyecto as P; p = json.load(open(sys.argv[1], encoding='utf-8'));"
                 "print(json.dumps(P.confirmar(p, 'Prueba Playwright', '2026-11-30'), ensure_ascii=False))", final)
    ida_vuelta = pg.evaluate("t => JSON.stringify(JSON.parse(t))", conf)
    (EV / "c_confirmado_ida_vuelta.json").write_text(ida_vuelta, encoding="utf-8")
    print(motor("import json, proyecto as P, flujo; p = json.load(open(sys.argv[1], encoding='utf-8')); P.exigir_confirmado(p);"
                "r = P.evaluar(p); print('huella intacta tras pasar por JS:', P.huella(p)[:12], '| estado_global del motor:', r['estado_global'],"
                "'| chequeos:', len(r['chequeos']), '| requisitos:', len(r.get('requisitos', [])), '| propuestas reales:', "
                "len(__import__('plano').propuestas_de(p)))", EV / "c_confirmado_ida_vuelta.json"))

    # Perú exporta su ubicación y también valida
    pg.reload(); pg.click("[data-act=pais][data-p=PE]"); pg.click("text=Cargar ejemplo")
    pg.mouse.click(*pantalla(3.0, 6.0)); pg.click("text=La medida es correcta")
    pg.mouse.click(*pantalla(2.1, 8.0)); pg.click("text=La medida es correcta")
    pg.check("#rev"); pg.fill("#por", "Prueba")
    cod, txt = validar(exporta("d_peru.json"))
    assert cod == 0, txt
    pg.click("#b-fijar"); assert "NO CONCLUYENTE" in pg.inner_text("#v-res")
    print("Perú | proyecto.py:", txt.splitlines()[-1])

    pg.set_viewport_size({"width": 1280, "height": 800}); pg.click("text=Volver a editar")
    pg.screenshot(path=EV / "4_editor_1280.png")
    assert not errores, errores
    nav.close()
print("prueba del prototipo: OK")
