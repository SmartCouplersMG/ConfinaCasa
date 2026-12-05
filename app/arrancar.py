"""Arranca el servidor del MVP en un puerto libre e imprime la URL.

Uso:  python -X utf8 app/arrancar.py            # solo esta máquina
      python -X utf8 app/arrancar.py --red      # también desde el celular en la misma red (0.0.0.0)
      python -X utf8 app/arrancar.py --puerto 8010
      python -X utf8 app/arrancar.py --chat codex    # el chat usa el programa Codex (o «claude») y la suscripción de quien lo corre
      python -X utf8 app/arrancar.py --chat codex --prosa   # además muestra la redacción del modelo si pasa el verificador
      python -X utf8 app/arrancar.py --simulado carpeta   # sin API: el pedido al modelo queda en la carpeta y espera respuesta
      Sin --chat: usa Claude Code si tiene sesión iniciada, si no Codex, con redacción verificada (--sin-chat lo apaga).
Las claves (ANTHROPIC_API_KEY, SECRETO_CONFIRMACION) van en el entorno o en el archivo .env de la raíz del proyecto
(excluido de git); una variable ya puesta en el entorno manda sobre el .env. Con ANTHROPIC_API_KEY el asistente usa la API.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import uvicorn


def chat_disponible():
    """Programa de IA instalado y con sesión en esta máquina: Claude Code si tiene sesión iniciada, si no Codex. Usa la
    suscripción de quien corre la app; nada de claves en archivos."""
    claude = shutil.which("claude")
    if claude:
        entorno = {k: v for k, v in os.environ.items() if not re.match(r"(CLAUDE|ANTHROPIC_|USE_LOCAL_OAUTH|USE_STAGING_OAUTH)", k)}
        try:
            r = subprocess.run([claude, "auth", "status"], capture_output=True, text=True, timeout=20, env=entorno)
            if json.loads(r.stdout or "{}").get("loggedIn"):
                return "claude"
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return "codex" if shutil.which("codex") else None


def cargar_env(ruta):
    """Líneas CLAVE=valor del .env (sin comillas ni comentarios); no pisa lo que ya está en el entorno."""
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            os.environ.setdefault(clave.strip(), valor.strip().strip('"').strip("'"))


def puerto_libre(preferido=8000):
    """El preferido si está libre; si no, uno que asigne el sistema."""
    for p in (preferido, 0):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p))
                return s.getsockname()[1]
            except OSError:
                continue
    raise OSError("no hay puerto libre")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    arg = sys.argv[1:]
    puerto = int(arg[arg.index("--puerto") + 1]) if "--puerto" in arg else puerto_libre()
    red = "--red" in arg
    if "--env" in arg:                                       # variables de publicación aparte (p. ej. .env.publica): mandan sobre el .env
        cargar_env(Path(arg[arg.index("--env") + 1]))
    cargar_env(Path(__file__).resolve().parent.parent / ".env")
    if os.environ.get("CODIGO_ACCESO", "").strip():          # con código de acceso la app va a publicarse (app/DESPLIEGUE.md)
        if red or "--chat" in arg or "--simulado" in arg or os.environ.get("MODELO_CLI") or os.environ.get("MODELO_SIMULADO"):
            sys.exit("Con CODIGO_ACCESO la app se publica: no admite --red, --chat, --simulado ni MODELO_CLI "
                     "(usarían su red local o su suscripción personal). Use solo ANTHROPIC_API_KEY, o quite CODIGO_ACCESO.")
        if not os.environ.get("ANTHROPIC_API_KEY"):
            arg.append("--sin-chat")                         # nunca el programa de IA de esta máquina
            print("Publicación sin ANTHROPIC_API_KEY: la IA queda apagada.", flush=True)
        print(f"Protecciones: código de acceso sí · tope de IA {os.environ.get('TOPE_IA_DIA') or 'NO'} por día · "
              f"límite {os.environ.get('LIMITE_MINUTO') or 'NO'} pedidos por minuto e IP", flush=True)
    if "--simulado" in arg:                  # sin API: el pedido queda en una carpeta y lo responde quien hace de modelo
        os.environ["MODELO_SIMULADO"] = arg[arg.index("--simulado") + 1]
        os.environ.setdefault("CHAT_PROSA", "1")
        print(f"Asistente: SIMULADO (pedidos en {os.environ['MODELO_SIMULADO']}; no gasta API)", flush=True)
    elif "--chat" in arg:                      # se fija antes de cargar el servidor, que lee el entorno al importarse
        os.environ["MODELO_CLI"] = arg[arg.index("--chat") + 1]
    elif not os.environ.get("MODELO_CLI") and not os.environ.get("ANTHROPIC_API_KEY") and "--sin-chat" not in arg:
        auto = chat_disponible()
        if auto:
            os.environ["MODELO_CLI"] = auto
            os.environ.setdefault("CHAT_PROSA", "1")
        print(f"Asistente: {'programa ' + auto + ' de esta máquina (su suscripción)' if auto else 'sin modelo (instale Codex o inicie sesión en Claude Code)'}"
              " · para elegir: --chat claude | --chat codex | --sin-chat", flush=True)
    elif os.environ.get("ANTHROPIC_API_KEY") and not os.environ.get("MODELO_CLI") and "--sin-chat" not in arg:
        os.environ.setdefault("CHAT_PROSA", "1")
        print("Asistente: API de Anthropic (chat con Haiku; lector y mejora con Sonnet; MODELO_CHAT/LECTOR/MEJORA los cambian)", flush=True)
    if "--sin-chat" in arg:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    if "--prosa" in arg:
        os.environ["CHAT_PROSA"] = "1"
    print(f"Asistente de vivienda: http://localhost:{puerto}/" + ("  (abierto a la red local)" if red else ""), flush=True)
    uvicorn.run("servidor:app", host="0.0.0.0" if red else "127.0.0.1", port=puerto, log_level="warning")
