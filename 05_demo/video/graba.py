"""Graba el recorrido de la app con cursor visible y subtítulos. Cada página (principal y ventanas nuevas) sale en su
propio .webm; `cortes.json` dice qué tramo de cuál video va en el video final (lo arma monta.py)."""
import json, time, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from srv import arranca

AQUI = Path(__file__).parent
AVIF = "C:/Users/TEST/Downloads/3-bedroom-2-story-house-plan.avif"
VID = AQUI / "crudo"; shutil.rmtree(VID, ignore_errors=True); VID.mkdir()
W, H = 1280, 800

OVERLAY = r"""
window.__ov = function () {
  if (document.getElementById('__cur')) return;
  const st = document.createElement('style');
  st.textContent = `#__cur{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;transform:translate(-3px,-2px)}
  #__sub{position:fixed;left:50%;top:6px;transform:translateX(-50%);max-width:1180px;z-index:2147483646;pointer-events:none;background:rgba(15,20,28,.92);
    color:#fff;font:600 19px/1.35 system-ui,Segoe UI,sans-serif;padding:9px 18px;border-radius:10px;box-shadow:0 6px 24px #0007;text-align:center}
  #__sub:empty{display:none} #__sub small{display:block;font-weight:400;font-size:15px;color:#c9d6e3}
  .__clk{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;border:3px solid #ff5a36;z-index:2147483646;pointer-events:none;animation:__k .5s ease-out forwards}
  @keyframes __k{from{transform:scale(.3);opacity:1}to{transform:scale(1.6);opacity:0}}`;
  document.documentElement.appendChild(st);
  const c = document.createElement('div'); c.id = '__cur';
  c.innerHTML = '<svg width="26" height="26" viewBox="0 0 26 26"><path d="M3 2 L3 21 L8.5 16 L12 24 L15.5 22.5 L12 15 L19.5 15 Z" fill="#fff" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  document.documentElement.appendChild(c);
  const s = document.createElement('div'); s.id = '__sub'; document.documentElement.appendChild(s);
};
window.__mv = (x, y) => { window.__ov(); const c = document.getElementById('__cur'); c.style.left = x + 'px'; c.style.top = y + 'px'; };
window.__ck = (x, y) => { const k = document.createElement('div'); k.className = '__clk'; k.style.left = x + 'px'; k.style.top = y + 'px';
  document.documentElement.appendChild(k); setTimeout(() => k.remove(), 600); };
window.__st = (t, s) => { window.__ov(); document.getElementById('__sub').innerHTML = t ? t + (s ? '<small>' + s + '</small>' : '') : ''; };
"""


class Rec:
    def __init__(self, ctx, pg, t0):
        self.ctx, self.pg, self.t0 = ctx, pg, t0
        self.cur = (640, 400); self.cortes = []; self.desde = 0.0
        self.vista = pg                      # página que se ve ahora (principal o ventana nueva)
        pg.evaluate(OVERLAY); pg.evaluate("__ov()")

    def t(self): return time.monotonic() - self.t0

    # --- subtítulos y cursor
    def sub(self, txt, s="", espera=0):
        self.vista.evaluate("([a,b]) => __st(a,b)", [txt, s])
        if espera: self.pausa(espera)

    def pausa(self, seg): self.vista.wait_for_timeout(int(seg * 1000))

    def mover(self, x, y, dur=0.7):
        x0, y0 = self.cur; n = max(int(dur * 30), 2)
        for i in range(1, n + 1):
            f = i / n; f = f * f * (3 - 2 * f)
            px, py = x0 + (x - x0) * f, y0 + (y - y0) * f
            self.vista.mouse.move(px, py); self.vista.evaluate("([a,b]) => __mv(a,b)", [px, py])
            self.vista.wait_for_timeout(15)
        self.cur = (x, y)

    def clic(self, x, y, dur=0.7, antes=0.25):
        self.mover(x, y, dur); self.pausa(antes)
        self.vista.evaluate("([a,b]) => __ck(a,b)", [x, y]); self.vista.mouse.click(x, y); self.pausa(0.35)

    def centro(self, loc):
        loc.scroll_into_view_if_needed(timeout=5000)
        bb = loc.bounding_box()
        if bb["y"] < 64 and loc.page == self.pg and self.vista == self.pg:       # tapado por la cabecera fija: bajar la vista
            self.pg.mouse.wheel(0, -200); self.pausa(0.4); bb = loc.bounding_box()
        return bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2

    def toca(self, sel_o_loc, dur=0.7, antes=0.25):
        loc = self.vista.locator(sel_o_loc).first if isinstance(sel_o_loc, str) else sel_o_loc
        for i in range(5):                      # la página repinta con innerHTML: el nodo puede cambiar entre espera y clic
            try:
                loc.wait_for(state="visible", timeout=60000); xy = self.centro(loc); break
            except Exception as e:
                if "not attached" not in str(e) or i == 4: raise
                self.pausa(0.3)
        self.clic(*xy, dur=dur, antes=antes)

    def arrastra(self, x0, y0, x1, y1, dur=1.2):
        self.mover(x0, y0); self.vista.mouse.down(); n = int(dur * 30)
        for i in range(1, n + 1):
            px, py = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            self.vista.mouse.move(px, py); self.vista.evaluate("([a,b]) => __mv(a,b)", [px, py]); self.vista.wait_for_timeout(15)
        self.vista.mouse.up(); self.cur = (x1, y1)

    def rueda(self, dy, veces=4, x=None, y=None):
        if x is not None: self.mover(x, y)
        for _ in range(veces):
            self.vista.mouse.wheel(0, dy); self.pausa(0.35)

    def escribe(self, txt, ms=45): self.vista.keyboard.type(txt, delay=ms)

    def pregunta(self, txt):
        """Escribe en el chat y envía; si un repintado borró lo tecleado, lo vuelve a poner entero."""
        self.toca("#q"); self.escribe(txt, 40); self.pausa(0.4)
        for _ in range(3):
            if self.pg.input_value("#q") == txt: break
            self.pg.fill("#q", txt); self.pausa(0.4)
        self.pg.focus("#q"); self.pg.keyboard.press("Enter")

    # --- espera larga: se recorta del video dejando `deja` s a cada lado
    def espera_larga(self, cond, deja=1.5, timeout=400000, pag=None):
        p = pag or self.pg; a = self.t()
        p.wait_for_function(cond, timeout=timeout)
        b = self.t()
        if b - a > 2 * deja + 1:
            self.cortes.append(["main", self.desde, a + deja]); self.desde = b - deja
        return b - a

    # --- ventana nueva: se graba en su propio video y se intercala
    def abre_ventana(self, accion, listo, sub=None):
        with self.ctx.expect_page(timeout=300000) as nv:
            accion()
        w = nv.value; tw0 = self.t()
        a = self.t()
        w.wait_for_function(listo, timeout=300000, polling=500)
        w.wait_for_timeout(800)
        w.evaluate(OVERLAY); w.evaluate("__ov()")
        tl = self.t()
        # principal hasta que empezó a cargar (más 1,5 s de «generando»), luego la ventana desde que está lista
        self.cortes.append(["main", self.desde, min(a + 1.5, tl)])
        self.vista = w; self._w0, self._wl, self._w = tw0, tl, w
        self.cur = (W / 2, H / 2); w.evaluate("([a,b]) => __mv(a,b)", [W / 2, H / 2])
        if sub: self.sub(*sub)
        return w

    def cierra_ventana(self):
        w, t = self._w, self.t()
        self.cortes.append([str(w.video.path()), self._wl - self._w0, t - self._w0])
        self.desde = t; self.vista = self.pg; self.cur = (W / 2, H / 2)
        w.close()

    def fin(self):
        self.cortes.append(["main", self.desde, self.t()])


S2P = """(([x,y]) => { const m = $('#svg').getScreenCTM(); const p = new DOMPoint(x*U, y*U).matrixTransform(m); return [p.x, p.y]; })"""


def main():
    srv, url = arranca(str(AQUI / "srv_graba.log"), ia=True)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
            ctx = b.new_context(viewport={"width": W, "height": H}, record_video_dir=str(VID), record_video_size={"width": W, "height": H})
            ctx.add_init_script(OVERLAY)
            # memoria: el navegador sin pantalla no dibuja PDF; se pide la versión HTML (mismo contenido)
            ctx.route("**/api/memoria", lambda r: r.fulfill(status=501, content_type="application/json", body=json.dumps({"error": "sin pdf", "peticion": json.loads(r.request.post_data)["peticion"]}))
                      if '"pdf":true' in (r.request.post_data or "").replace(" ", "") else r.continue_())
            pg = ctx.new_page(); t0 = time.monotonic(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url); pg.wait_for_function("!!SALUD"); pg.wait_for_timeout(500)
            R = Rec(ctx, pg, t0)
            R.desde = max(0.0, R.t() - 0.5)                    # sin los segundos de «conectando con el servidor»
            plano = lambda p: pg.evaluate(S2P, p)

            R.sub("ConfinaCasa · revisión de casas de mampostería confinada", "Tres maneras de empezar: lienzo en blanco con el asistente, un plano en archivo o un ejemplo", 4)

            def inicio_corto(titulo, detalle):
                pg.goto(url); pg.wait_for_function("!!SALUD"); pg.wait_for_timeout(400); R.sub(titulo, detalle)
                R.toca("#ini-pais [data-act=pais][data-p=CO]"); pg.wait_for_selector("#ub-mapa-ubMapa path[data-d='Meta']")
                R.toca(pg.locator("#ub-mapa-ubMapa path[data-d='Meta']")); pg.wait_for_selector("#ub-mapa-ubMapa path[data-s='Villavicencio']")
                R.toca(pg.locator("#ub-mapa-ubMapa path[data-s='Villavicencio']")); R.pausa(0.8)

            # ---------------- camino 1: lienzo en blanco y el asistente traza el esquema
            inicio_corto("Camino 1 · Lienzo en blanco y el asistente", "Colombia, Villavicencio; se empieza sin dibujo")
            R.toca("#b-blanco"); pg.wait_for_selector("#v-app:not([hidden])"); pg.evaluate("scrollTo(0, 0)"); R.pausa(1)
            R.sub("Le pedimos un esquema al asistente", "Vivienda de 1 piso de 8 × 13 m con 3 alcobas, sala, baño y cocina")
            R.toca("#b-chat"); n0 = pg.evaluate("UI.chat.length")
            R.pregunta("Haz el esquema de una vivienda de 1 piso de 8 x 13 m con 3 alcobas, una sala, un baño y una cocina")
            R.espera_larga(f"UI.chat.length > {n0} + 1 && UI.chat.at(-1).de == 'ia' && !UI.chat.at(-1).piensa", timeout=400000); R.pausa(1)
            print("camino 1:", pg.evaluate("JSON.stringify({t: UI.chat.at(-1).t, n: ((UI.chat.at(-1).ped || {}).acciones || []).length})"))
            R.sub("Propone los muros y explica la distribución", "Nada cambia hasta pulsar «Aplicar al plano»", 3)
            if pg.locator("[data-act=pedSi]").count():
                R.toca(pg.locator("[data-act=pedSi]").last); R.pausa(1.5)
            R.toca("#min-chat"); R.pausa(0.8); pg.evaluate("scrollTo(0, 0)")
            pg.wait_for_function("E.muros.length > 4", timeout=30000); R.pausa(1.5)
            R.sub("Esquema de 8 × 13 m en el plano", "Sala y cocina adelante; pasillo, 3 alcobas y baño atrás. Se corrige con el mouse o pidiendo cambios", 4)

            # ---------------- camino 2: plano en un archivo (imagen AVIF de una casa de 2 pisos)
            inicio_corto("Camino 2 · Subir el plano de un archivo", "Una imagen con las plantas de una casa de 2 pisos (formato AVIF)")
            pg.wait_for_selector("#b-foto:not([disabled])")
            with pg.expect_file_chooser() as fc:
                R.toca("#b-foto")
            fc.value.set_files(AVIF)
            R.sub("La IA mira el plano antes de leerlo", "Encuentra los dos dibujos de planta y pregunta lo que no entiende")
            R.espera_larga("UI.indaga && !UI.indaga.cargando", timeout=300000); R.pausa(3)
            R.sub("Llenamos el cuestionario", "Qué dibujo es cada piso, hacia dónde da la calle y las medidas dudosas")
            for q in pg.evaluate("UI.indaga.preguntas.map(q => q.id)"):
                R.toca(f"[data-iq='{q}'] button >> nth=0"); R.pausa(0.7)
            R.toca("[data-ind-txt=medida]"); R.escribe("La sala mide 4,5 x 4,0 m y la cocina 4,5 x 2,6 m", 35); R.pausa(0.8)
            R.toca("#b-ind-leer")
            R.sub("La IA lee cada planta por separado", "Primero el piso 1 y después el piso 2, con el mismo origen")
            R.espera_larga("UI.ocupado != 'foto' && E && E.muros.length", timeout=600000); pg.evaluate("scrollTo(0, 0)"); R.pausa(1.5)
            print("camino 2:", pg.evaluate("[1, 2].map(n => E.muros.filter(m => m.piso == n).length)"))
            R.sub("Piso 1 leído del archivo", "Sala, baño, cocina y escalera. Las medidas con «?» se confirman antes de revisar", 4)
            R.toca("#lienzo [data-act=piso][data-n='2']"); R.pausa(1)
            R.sub("Piso 2 leído del archivo", "Tres alcobas y baño, sobre los mismos ejes del piso 1", 4)

            # ---------------- camino 3: el ejemplo y el recorrido completo
            pg.goto(url); pg.wait_for_function("!!SALUD"); pg.wait_for_timeout(400)
            R.sub("Camino 3 · Un ejemplo y el recorrido completo", "Dibujo, revisión, IA, asistente, 3D con acero, sismo, costos, memorias y planos", 3)
            R.sub("1 · Elegimos el país", "Colombia: la norma es la NSR-10 (Título E para casas de 1 y 2 pisos)")
            R.toca("#ini-pais [data-act=pais][data-p=CO]"); pg.wait_for_selector("#ub-mapa-ubMapa path[data-d='Meta']")
            R.sub("2 · Ubicamos el lote en el mapa", "Al pasar el mouse se resalta la región; la rueda acerca. De ahí sale la amenaza sísmica (Apéndice A-4)")
            R.mover(*R.centro(pg.locator("#ub-mapa-ubMapa path[data-d='Antioquia']")), dur=1.0); R.pausa(0.8)
            R.mover(*R.centro(pg.locator("#ub-mapa-ubMapa path[data-d='Cundinamarca']")), dur=1.0); R.pausa(0.8)
            R.toca(pg.locator("#ub-mapa-ubMapa path[data-d='Meta']")); pg.wait_for_selector("#ub-mapa-ubMapa path[data-s='Villavicencio']"); R.pausa(1)
            R.toca(pg.locator("#ub-mapa-ubMapa path[data-s='Villavicencio']")); R.pausa(1.2)
            R.sub("Municipio elegido: Villavicencio (Meta)", "La tabla de la norma da Aa = 0,35: amenaza sísmica alta", 2.5)
            R.sub("3 · Partimos de un ejemplo base", "Casa de 2 pisos de 6 × 8 m; también se puede dibujar desde cero o subir una foto del bosquejo")
            R.mover(*R.centro(pg.locator("#sel-ej"))); R.pausa(0.6)
            pg.select_option("#sel-ej", "dos"); pg.wait_for_selector("#v-app:not([hidden])"); pg.evaluate("scrollTo(0, 0)"); R.pausa(2)
            pg.wait_for_function("E.columnas.length > 0", timeout=60000)
            R.sub("El plano del piso 1", "Muros de carga en naranja, puertas y ventanas en azul; las columnetas (cuadros) las pone el programa solo", 3.5)

            # ---------------- 2. dibujar muros, ventana y puerta
            R.sub("4 · Dibujamos un muro recto", "Herramienta «+ Muro»: un clic en el inicio y otro en el final; se pega a los muros y a la grilla")
            R.toca("#h-muro"); R.clic(*plano([0, 2]), dur=0.9); R.mover(*plano([1.2, 2]), dur=0.7); R.clic(*plano([2.5, 2]), dur=0.7); R.pausa(1.5)
            R.sub("5 · Ahora un muro en diagonal", "Con el mouse a 45° el muro se ajusta solo; la app lo marca en morado y cuenta su proyección en cada dirección")
            R.toca("#h-muro"); R.clic(*plano([4.5, 4]), dur=0.9); R.mover(*plano([5.3, 3.1]), dur=0.7); R.clic(*plano([6, 2.5]), dur=0.7); R.pausa(2)
            R.sub("6 · Ponemos una ventana", "«+ Ventana» y clic sobre el muro: se abre su ficha para escribir ancho, alto y alféizar")
            R.toca("#h-ventana"); R.clic(*plano([0, 1]), dur=0.9); pg.wait_for_selector("#pop input[data-p=w]")
            vent = pg.evaluate("UI.sel && UI.sel.id"); R.pausa(1.2)
            R.toca("#pop input[data-p=w]"); pg.fill("#pop input[data-p=w]", ""); R.escribe("1,00", 120); R.pausa(0.6)
            R.toca("#pop-ok"); R.pausa(1)
            R.sub("7 · Y una puerta en el muro nuevo", "Igual: «+ Puerta», clic en el muro y se guardan sus medidas (0,90 m)")
            R.toca("#h-puerta"); R.clic(*plano([1.25, 2]), dur=0.9); pg.wait_for_selector("#pop-ok"); R.pausa(1.2); R.toca("#pop-ok"); R.pausa(0.6)
            R.toca("#h-sel"); R.pausa(0.5); pg.screenshot(path="d3_dibujo.png")
            print("dibujo: muros", pg.evaluate("E.muros.filter(w=>w.piso==1).length"), "ventana", vent, pg.evaluate(f"(V(E,'{vent}')||{{}}).w"), "editaResp", pg.evaluate("UI.editaResp"))
            import os
            if os.environ.get("HASTA") == "dibujo": raise SystemExit("alto")
            pg.wait_for_function("E.columnas.length > 0", timeout=60000)
            R.sub("Plano listo con los cambios", "Muro recto, muro diagonal, ventana de 1,00 m y puerta de 0,90 m", 2.5)

            # ---------------- 3. revisión y hallazgos
            R.sub("8 · Revisar mi casa", "El motor de reglas aplica la norma criterio por criterio: los cálculos no los hace la IA")
            R.toca("#b-revisar"); R.espera_larga("vigente() && UI.res && UI.res.estado == 'ok'"); R.pausa(1.5)
            R.sub("Resultado: semáforo y hallazgos", "En el plano, rojo = elemento con problema; naranja = dirección a la que le falta muro", 3.5)
            R.sub("La IA busca mejoras mientras tanto", "Propone alternativas y el motor revisa cada una contando cuántos hallazgos quedarían")
            R.espera_larga("UI.pm && UI.pm.estado != 'esperando'"); R.pausa(1.5)
            R.toca("#b-ver-res"); pg.wait_for_selector("#res-mej"); R.pausa(1)
            R.sub("9 · Hallazgos de la revisión", "Cada criterio con su fuente normativa: cumple, no cumple o sin dato")
            m = pg.locator("#res-mej"); x, y = R.centro(m)
            R.rueda(350, 5, x, y); R.pausa(1.5)
            R.sub("Se pueden filtrar por tema y ver solo lo que falla", "")
            R.rueda(-350, 5); R.pausa(0.8); pg.locator("#res-mej").scroll_into_view_if_needed(); R.pausa(0.5)
            R.sub("10 · Alternativas de mejora (IA + motor)", "Cada una dice cuántos hallazgos quedan; ninguna se aplica sola: el usuario decide", 4)
            R.sub("Vemos la mejor alternativa en el plano", "«Ver y aplicar» la dibuja como capa para compararla antes de aceptarla")
            R.toca(pg.locator("#res-mej [data-act=verMej]").first); pg.wait_for_selector("#b-acepta-m"); R.pausa(3)
            R.sub("La aceptamos", "Los cambios propuestos pasan al plano (se puede deshacer)")
            R.toca("#b-acepta-m"); R.pausa(1.5); pg.evaluate("scrollTo(0, 0)"); R.pausa(1)

            # ---------------- 4. asistente
            R.sub("11 · El asistente con IA", "Responde con su análisis citando las fuentes; no dictamina si la casa cumple")
            R.toca("#b-chat"); pg.wait_for_selector("#q"); R.pausa(1)
            n0 = pg.evaluate("UI.chat.length"); R.pregunta("¿Cada cuánto deben ir las columnetas en un muro de carga?")
            R.espera_larga(f"UI.chat.length > {n0} + 1 && UI.chat.at(-1).de == 'ia' && !UI.chat.at(-1).piensa"); R.pausa(1)
            R.sub("Respuesta con fuentes", "Las citas [1], [2]… llevan al pasaje literal de la norma", 1)
            ch = pg.locator("#chat"); x, y = R.centro(ch); R.rueda(250, 3, x, y); R.pausa(2.5)
            R.sub("12 · También edita el plano", f"Le pedimos cambiar el ancho de la ventana {vent}")
            n0 = pg.evaluate("UI.chat.length"); R.pregunta(f"Cambia el ancho de la ventana {vent} a 1,40 m")
            R.espera_larga(f"UI.chat.length > {n0} + 1 && UI.chat.at(-1).de == 'ia' && !UI.chat.at(-1).piensa", timeout=240000)
            print("respuesta pedido:", pg.evaluate("JSON.stringify(UI.chat.at(-1)).slice(0, 400)"))
            R.pausa(1)
            if pg.locator("[data-act=pedSi]").count():
                R.sub("Propone el cambio y espera la confirmación", "«Aplicar al plano» lo hace; «Descartar» lo deja como estaba", 2)
                R.toca(pg.locator("[data-act=pedSi]").last); R.pausa(1.5)
                print("ventana:", pg.evaluate(f"(V(E,'{vent}')||{{}}).w"))
            R.toca("#min-chat"); R.pausa(0.8)
            R.sub("La ventana quedó de 1,40 m", "", 2)

            # ---------------- 5. revisar de nuevo
            R.sub("13 · Revisamos otra vez", "Con la mejora aceptada y el cambio del asistente")
            pg.evaluate("scrollTo(0, 0)"); R.pausa(0.5)
            if pg.evaluate("UI.tab == 'datos'"): R.toca("#t-datos"); R.pausa(0.8)
            print("antes:", pg.evaluate("JSON.stringify({tab: UI.tab, rep: !!UI.rep, bloq: bloqueos(), ocup: UI.ocupado, vig: vigente()})"))
            R.toca("#b-revisar"); R.pausa(3)
            print("despues:", pg.evaluate("JSON.stringify({tab: UI.tab, bloq: bloqueos(), ocup: UI.ocupado, err: UI.errFijar, res: UI.res && UI.res.estado, vig: vigente()})"))
            pg.screenshot(path=str(AQUI / "f_rev2.png"))
            if pg.evaluate("!!UI.errFijar"):
                (AQUI / "falla_panos.json").write_text(pg.evaluate("JSON.stringify(exportar().proyecto)"), encoding="utf-8")
                raise SystemExit("errFijar: proyecto volcado")
            R.espera_larga("vigente() && UI.res && UI.res.estado == 'ok'", timeout=150000); R.pausa(1.5)
            R.espera_larga("UI.sis && UI.sis.estado == 'ok' && UI.sis.d.revision == UI.fijado.rev", timeout=120000)
            print("hallazgos 2:", pg.evaluate("UI.res.d.explicaciones.length"))
            R.sub("Menos hallazgos que al principio", "El semáforo se actualiza y la memoria y los planos quedan habilitados", 3)

            # ---------------- 6. 3D
            R.sub("14 · La casa completa en 3D", "Cimentación, muros, columnetas, vigas, losa y cubierta salen del mismo modelo de los planos")
            R.toca("#b-casa3d")
            fr = None
            for _ in range(120):
                fr = next((f for f in pg.frames if "visor3d" in f.url), None)
                if fr and fr.evaluate("!!document.querySelector('#bCos') && document.querySelector('#bCos').style.display != 'none'"): break
                pg.wait_for_timeout(500)
            pg.wait_for_timeout(2500)
            if fr.locator("#cos-x").is_visible(): R.toca(fr.locator("#cos-x"))
            if fr.evaluate("document.querySelector('#bHal').getAttribute('aria-pressed') == 'true'"): R.toca(fr.locator("#bHal"))
            bb = pg.locator("#f-casa3d").bounding_box(); cx, cy = bb["x"] + bb["width"] / 2 + 60, bb["y"] + bb["height"] / 2 + 30
            R.sub("Se recorre con el mouse", "Arrastrar para girar, rueda para acercar")
            R.arrastra(cx, cy, cx + 220, cy + 10, 1.8); R.pausa(0.6); R.arrastra(cx + 220, cy + 10, cx - 60, cy - 30, 1.8); R.pausa(0.6)
            R.rueda(-200, 3, cx, cy); R.pausa(0.8)
            R.sub("15 · Clic en una pieza: su ficha", "Medidas, acero, lo que encontró el motor y su detalle constructivo")
            R.clic(cx, cy); R.pausa(1.5)
            if not fr.evaluate("!document.querySelector('#der').classList.contains('off')"):
                R.clic(cx - 40, cy + 20); R.pausa(1.5)
            R.pausa(2)
            if fr.locator("#bDet").count() and fr.locator("#bDet").is_visible():
                R.sub("El detalle constructivo de esa pieza", "En 3D, con rótulos: se gira y se toca cada barra")
                R.toca(fr.locator("#bDet")); R.pausa(3.5)
                d = fr.locator("#det"); bb = d.bounding_box()
                R.arrastra(bb["x"] + 400, bb["y"] + 500, bb["x"] + 520, bb["y"] + 480, 1.4); R.pausa(1.5)
                R.toca(fr.locator("#detX")); R.pausa(0.8)
            R.sub("16 · El acero de refuerzo", "Las barras y estribos dentro del concreto, del mismo modelo de los planos")
            R.toca(fr.locator("label.fila.g", has_text="Columnetas").first.locator(".car")); R.pausa(0.8)
            R.sub("Elegimos una columneta en la lista", "La ficha dice cuántas barras y estribos lleva")
            R.toca(fr.locator("label.fila.el").first); R.pausa(2)
            if fr.locator("#bSuAc").count() and fr.locator("#bSuAc").is_visible():
                R.sub("Solo esa pieza con su acero", "Concreto transparente: barras longitudinales, estribos y anclaje en la viga")
                R.toca(fr.locator("#bSuAc")); R.pausa(2.5)
                R.arrastra(cx, cy, cx + 160, cy + 20, 1.6); R.pausa(1); R.rueda(-200, 2, cx, cy); R.pausa(2.5)
                R.toca(fr.locator("#bTodo")); R.pausa(1.5)
            R.sub("El acero de toda la casa", "Botón «Acero»: se ve dentro de cimentación, columnetas, vigas y losa")
            if fr.evaluate("document.querySelector('#bAc').getAttribute('aria-pressed') != 'true'"):
                R.toca(fr.locator("#bAc")); R.pausa(1)
            print("acero encendido:", fr.evaluate("document.querySelector('#bAc').getAttribute('aria-pressed')"))
            R.pausa(1.5); R.arrastra(cx, cy, cx - 180, cy + 10, 1.8); R.pausa(1); R.rueda(-200, 3, cx, cy); R.pausa(3)
            R.toca(fr.locator("#bAc")); R.pausa(0.8); R.toca(fr.locator("#bTodo")); R.pausa(1)
            R.sub("17 · El sismo en 3D", "Cómo se movería la casa y cuánto trabaja cada muro (verde < 75 %, rojo > 100 %)")
            R.toca(fr.locator("#bSis")); R.pausa(4)
            R.toca(fr.locator("#sisp [data-sd=Y]")); R.pausa(3.5)
            R.sub("18 · Costo estimado", "Materiales y mano de obra con las cantidades del mismo modelo (referencia, sin A.I.U.)")
            R.toca(fr.locator("#bCos")); R.pausa(3.5)
            R.sub("Memoria de presupuesto", "De dónde sale cada cantidad, cada precio y cada rendimiento")
            R.abre_ventana(lambda: R.toca(fr.locator("#cos-mem")), "document.body && document.body.innerText.length > 2000",
                           ("Memoria de presupuesto", "Cantidades, materiales, mano de obra y sus fuentes"))
            R.pausa(2); R.rueda(400, 6, 640, 450); R.pausa(1.5); R.rueda(400, 6); R.pausa(1.5)
            R.cierra_ventana()
            R.toca(pg.locator("#det-x")); R.pausa(0.8)

            # ---------------- 7. memoria de cálculo
            (AQUI / "fijado.json").write_text(pg.evaluate("JSON.stringify({proyecto: UI.fijado.proyecto, revision: UI.fijado.rev, cubierta: {cumbrera: E.cumbrera || 'auto'}})"), encoding="utf-8")
            R.sub("19 · Memoria descriptiva y de cálculo", "Avalúo de cargas, cada criterio, sismo, viento, correas y losas, con sus fuentes")
            R.abre_ventana(lambda: R.toca("#b-memoria"), "document.body && document.body.innerText.length > 5000",
                           ("Memoria descriptiva y de cálculo", "Borrador para el ingeniero: resumen e índice"))
            w = R.vista
            R.pausa(2.5); R.rueda(450, 5, 640, 450); R.pausa(1.5)
            for sec, t1, t2 in (("sec-6", "Capítulo 6 · Análisis sísmico", "Parámetros del Título A y el espectro de respuesta con el punto de la casa"),
                                ("sec-7", "Capítulo 7 · Viento sobre la casa", "Método 1 de la NSR-10 (Fig. B.6.4-2) comparado piso a piso con el sismo")):
                w.evaluate(f"document.getElementById('{sec}').scrollIntoView({{behavior:'smooth'}})"); R.pausa(1.2); R.sub(t1, t2)
                R.pausa(2); R.rueda(300, 4); R.pausa(2.5)
            R.cierra_ventana()

            # ---------------- 8. planos
            R.sub("20 · Los planos (lámina)", "32 hojas: isométrico, plantas, cimentación, despieces, alzados, cubierta y cantidades")
            R.abre_ventana(lambda: R.toca("#b-lamina"), "document.body && document.body.innerText.length > 2000 && document.querySelectorAll('svg, img').length > 3",
                           ("Lámina del proyecto", "Borrador generado desde el mismo modelo: lo revisa y firma un ingeniero"))
            w = R.vista
            R.pausa(2.5); R.rueda(500, 6, 640, 500); R.pausa(2)
            lk = w.locator("a", has_text="E-05").first
            if lk.count():
                R.sub("Planta estructural con columnas", ""); R.toca(lk); R.pausa(3)
            lk = w.locator("a", has_text="E-06").first
            if lk.count():
                R.sub("Planta de cimentación", ""); R.toca(lk); R.pausa(3)
            R.rueda(500, 4); R.pausa(2)
            R.sub("Fin del recorrido", "ConfinaCasa: pre-chequeo para preparar la visita del ingeniero; no reemplaza el diseño", 4)
            R.cortes.append([str(w.video.path()), R._wl - R._w0, R.t() - R._w0]); R.desde = None
            main_v = str(pg.video.path())
            ctx.close(); b.close()
            cortes = [[main_v if s == "main" else s, a, z] for s, a, z in R.cortes]
            (AQUI / "cortes.json").write_text(json.dumps(cortes, indent=1), encoding="utf-8")
            print("cortes:", len(cortes), "errores JS:", errs)
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
