"""Pruebas de seguridad del servidor antes de publicarlo (túnel de Cloudflare). Corre:  python -X utf8 app/pruebas_seguridad.py

Dos grupos:
  YA      lo que el servidor ya hace; si alguna falla, algo se rompió.
  NUEVO   el contrato de las protecciones para publicar (código de acceso, tope de IA, límite por IP). Fallan hasta que
          servidor.py las implemente leyendo tres variables de módulo que estas pruebas cambian directamente:
            servidor.CODIGO_ACCESO  (str)  si no está vacío, todo /api/* exige la cabecera X-Codigo-Acceso con ese valor (401)
            servidor.TOPE_IA_DIA    (int)  llamadas al modelo por día; al llegar, la IA se apaga y el motor sigue (0 = sin tope)
            servidor.LIMITE_MINUTO  (int)  POST a /api/* por IP y por minuto; al pasarlo, 429 (0 = sin límite)
          La IP es la cabecera CF-Connecting-IP (la pone Cloudflare) o, si falta, la del cliente.
No imprime nunca el valor de una clave.
"""
import json
import os
import re
import sys
import traceback
import warnings
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

MARCA_SECRETO, MARCA_CLAVE = "MARCA-SECRETO-DE-PRUEBA-7f3a91", "sk-ant-MARCA-CLAVE-DE-PRUEBA-0c55d2"
warnings.filterwarnings("ignore", message="Using `httpx`")
os.environ.pop("ANTHROPIC_API_KEY", None)                    # sin modelo real: ninguna prueba gasta API
os.environ["SECRETO_CONFIRMACION"] = MARCA_SECRETO            # el servidor lo lee al importarse
sys.path.insert(0, str(Path(__file__).resolve().parent))
import servidor as S  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

RAIZ = S.RAIZ
c = TestClient(S.app, raise_server_exceptions=False)
PAGINAS = ("/", "/detalles", "/visor3d")
PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 64


def claves_reales():
    """Valores largos del .env de la raíz (la clave de verdad), para comprobar que no salen. No se imprimen."""
    env = RAIZ / ".env"
    if not env.exists():
        return []
    valores = [l.split("=", 1)[1].strip().strip("\"'") for l in env.read_text(encoding="utf-8-sig").splitlines()
               if "=" in l and not l.strip().startswith("#")]
    return [v for v in valores if len(v) >= 20]


@contextmanager
def con(**valores):
    """Cambia variables de módulo del servidor y las deja como estaban."""
    falta = object()
    antes = {k: getattr(S, k, falta) for k in valores}
    for k, v in valores.items():
        setattr(S, k, v)
    try:
        yield
    finally:
        for k, v in antes.items():
            delattr(S, k) if v is falta else setattr(S, k, v)


class SDKContador:
    """Sustituto del paquete anthropic: cuenta las llamadas y responde siempre que se abstiene."""
    def __init__(self):
        self.llamadas, self.messages = 0, self

    def Anthropic(self, **_kw):
        return self

    def create(self, **_kw):
        self.llamadas += 1
        return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(
            type="text", text=json.dumps({"abstiene": True, "afirmaciones": []}))])


def sin_secretos(texto, donde):
    for s in [MARCA_SECRETO, MARCA_CLAVE] + claves_reales():
        assert s not in texto, f"un secreto aparece en {donde}"        # no se imprime cuál


# ---------------------------------------------------------------- YA: lo que el servidor ya cumple
def ya_ningun_secreto_en_las_respuestas():
    os.environ["ANTHROPIC_API_KEY"] = MARCA_CLAVE
    try:
        for ruta in PAGINAS + ("/api/salud", "/api/catalogo", "/api/catalogo/CO", "/api/no-existe"):
            r = c.get(ruta)
            sin_secretos(r.text + json.dumps(dict(r.headers)), ruta)
        r = c.post("/api/validar", content=b"{", headers={"content-type": "application/json"})
        sin_secretos(r.text, "un error de /api/validar")
    finally:
        del os.environ["ANTHROPIC_API_KEY"]


def ya_ninguna_clave_en_los_archivos():
    """Ningún archivo de texto del proyecto (salvo .env) trae una clave de Anthropic ni la clave real."""
    patron, reales = re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"), claves_reales()
    fuera = {"02_corpus", "__pycache__", ".git", "node_modules", "qa", "evidencia"}
    for f in RAIZ.rglob("*"):
        if f.suffix.lower() not in {".py", ".html", ".js", ".json", ".md", ".yaml", ".yml", ".txt", ".csv", ".toml", ".cfg", ".ini"}:
            continue
        if fuera & set(f.relative_to(RAIZ).parts) or f.name == Path(__file__).name or f.stat().st_size > 3_000_000:
            continue
        texto = f.read_text(encoding="utf-8", errors="ignore")
        assert not patron.search(texto) and not any(s in texto for s in reales), f"clave escrita en {f.relative_to(RAIZ)}"


def ya_no_se_sirven_archivos_del_proyecto():
    for ruta in ("/.env", "/.gitignore", "/CLAUDE.md", "/requirements.txt", "/app/servidor.py", "/app/arrancar.py", "/servidor.py",
                 "/web/index.html", "/app/web/index.html", "/02_corpus/indice.sqlite", "/02_corpus/inventario.yaml",
                 "/05_demo/plano_neiva/proyecto.json", "/detalles/../../.env", "/detalles/..%2f..%2f.env", "/%2e%2e/.env",
                 "/..%2f.env", "/..%5c.env", "/static/../.env", "/visor3d/%2e%2e/%2e%2e/.env", "http://testserver//.env", "/.env/"):   # «//.env» suelto lo lee el cliente como otro servidor
        r = c.get(ruta)
        assert r.status_code in (404, 405), (ruta, r.status_code)
        assert "ANTHROPIC" not in r.text and "import " not in r.text, ruta
        sin_secretos(r.text, ruta)
    for ruta in ("/docs", "/redoc", "/openapi.json"):                 # la documentación automática de FastAPI está apagada
        assert c.get(ruta).status_code == 404, ruta
    rutas = sorted(r.path for r in S.app.routes)                       # nada montado como carpeta: solo rutas fijas
    assert not [r for r in S.app.routes if type(r).__name__ == "Mount"], rutas
    assert not [p for p in rutas if "{" in p and not p.startswith("/api/")], rutas


def ya_subida_del_bosquejo_limitada():
    for cuerpo, tipo, codigo in ((b"hola", "text/plain", 415), (b"MZ\x90\0", "application/pdf", 415),
                                 (b"<svg onload=alert(1)>", "image/svg+xml", 415), (b"MZ\x90\0", "image/png", 415),
                                 (PNG + b"\0" * S.MAX_IMAGEN, "image/png", 413)):
        for ruta in ("/api/leer", "/api/indagar"):
            r = c.post(ruta, content=cuerpo, headers={"content-type": tipo})
            assert r.status_code == codigo, (ruta, tipo, r.status_code)
    r = c.post("/api/validar", content=b"{" + b" " * S.MAX_JSON + b"}", headers={"content-type": "application/json"})
    assert r.status_code == 413, r.status_code


def ya_otro_sitio_no_puede_usar_la_api():
    for ruta, kw in (("/api/validar", {"content": b"{}", "headers": {"content-type": "application/json", "origin": "https://otro.example"}}),
                     ("/api/leer", {"content": PNG, "headers": {"content-type": "image/png", "origin": "https://otro.example"}})):
        r = c.post(ruta, **kw)
        assert r.status_code == 403, (ruta, r.status_code)
        assert "access-control-allow-origin" not in r.headers, ruta


def ya_los_errores_no_cuentan_nada():
    original = S.validar_lectura
    for ruta, kw in (("/api/validar", {"content": b"\xff\xfe", "headers": {"content-type": "application/json"}}),
                     ("/api/evaluar", {"json": {"proyecto": {"pais": "CO", "muros": "x" * 5000}}}),
                     ("/api/preguntar", {"json": {"pais": "CO", "pregunta": "<script>alert(1)</script>"}})):
        r = c.post(ruta, **kw)
        assert r.status_code >= 400 and r.headers["content-type"].startswith("application/json"), (ruta, r.status_code)
        assert "Traceback" not in r.text and 'File "' not in r.text and str(RAIZ) not in r.text and "<script>" not in r.text, ruta
    assert S.validar_lectura is original


def ya_gitignore_cubre_el_env():
    lineas = [l.strip() for l in (RAIZ / ".gitignore").read_text(encoding="utf-8", errors="ignore").splitlines()]
    assert ".env" in lineas, "falta .env en .gitignore"


# ---------------------------------------------------------------- NUEVO: contrato para publicar
def nuevo_codigo_de_acceso():
    codigo = "codigo-de-prueba-41"
    with con(CODIGO_ACCESO=codigo):
        for ruta in PAGINAS:                                           # la página carga sin código: es la que lo pide
            assert c.get(ruta).status_code == 200, ruta
        for cab in ({}, {"x-codigo-acceso": "otro"}, {"x-codigo-acceso": ""}, {"x-codigo-acceso": codigo + "x"}):
            for r in (c.get("/api/salud", headers=cab), c.get("/api/catalogo", headers=cab),
                      c.post("/api/validar", json={"proyecto": {}}, headers=cab),
                      c.post("/api/preguntar", json={"pais": "CO", "pregunta": "hola"}, headers=cab),
                      c.post("/api/leer", content=PNG, headers={"content-type": "image/png", **cab})):
                assert r.status_code == 401, (str(r.url), r.status_code)
                assert codigo not in r.text and isinstance(r.json().get("error"), str)
        bien = {"x-codigo-acceso": codigo}
        assert c.get("/api/catalogo", headers=bien).status_code == 200
        assert c.post("/api/validar", json={"proyecto": {}}, headers=bien).status_code != 401
    with con(CODIGO_ACCESO=""):                                        # sin código configurado (uso local): abierto
        assert c.get("/api/catalogo").status_code == 200


def nuevo_tope_diario_de_ia():
    sdk, original = SDKContador(), S._sdk
    S._sdk = lambda: (sdk, "")
    try:
        with con(TOPE_IA_DIA=2):
            if hasattr(S, "reiniciar_contadores"):
                S.reiniciar_contadores()
            for _ in range(5):
                r = c.post("/api/preguntar", json={"pais": "CO", "pregunta": "¿Cada cuánto van las columnas?"})
                assert r.status_code in (200, 429, 503), r.status_code
            assert sdk.llamadas == 2, f"el modelo recibió {sdk.llamadas} llamadas con tope 2"
            r = c.post("/api/leer", content=PNG, headers={"content-type": "image/png"})
            assert r.status_code in (429, 503) and "tope" in r.json()["error"].lower(), (r.status_code, r.text[:200])
            assert sdk.llamadas == 2
            assert c.post("/api/validar", json={"proyecto": {}}).status_code not in (429, 503)   # el motor sigue
    finally:
        S._sdk = original
        if hasattr(S, "reiniciar_contadores"):
            S.reiniciar_contadores()


def nuevo_limite_por_ip():
    def pide(ip):
        return c.post("/api/validar", json={"proyecto": {}}, headers={"cf-connecting-ip": ip}).status_code
    with con(LIMITE_MINUTO=5):
        if hasattr(S, "reiniciar_contadores"):
            S.reiniciar_contadores()
        codigos = [pide("203.0.113.7") for _ in range(8)]
        assert 429 not in codigos[:5] and codigos[5:] == [429, 429, 429], codigos
        assert pide("203.0.113.8") != 429                                # otra IP no paga por la primera
        assert c.get("/").status_code == 200                            # la página sigue cargando
    if hasattr(S, "reiniciar_contadores"):
        S.reiniciar_contadores()


PRUEBAS = [ya_ningun_secreto_en_las_respuestas, ya_ninguna_clave_en_los_archivos, ya_no_se_sirven_archivos_del_proyecto,
           ya_subida_del_bosquejo_limitada, ya_otro_sitio_no_puede_usar_la_api, ya_los_errores_no_cuentan_nada,
           ya_gitignore_cubre_el_env, nuevo_codigo_de_acceso, nuevo_tope_diario_de_ia, nuevo_limite_por_ip]

if __name__ == "__main__":
    fallas = 0
    for prueba in PRUEBAS:
        try:
            prueba()
            print(f"OK     {prueba.__name__}")
        except Exception:
            fallas += 1
            print(f"FALLA  {prueba.__name__}")
            traceback.print_exc(limit=2)
    print(f"--- {len(PRUEBAS) - fallas}/{len(PRUEBAS)} pruebas pasan")
    sys.exit(1 if fallas else 0)
