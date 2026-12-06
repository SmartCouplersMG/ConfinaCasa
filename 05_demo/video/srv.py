import os, socket, subprocess, time, urllib.request
from pathlib import Path
RAIZ = Path(r"C:\Proyectos\01-PLUGINS\ConfinaCasa"); PY = RAIZ / ".venv" / "Scripts" / "python.exe"
def arranca(log, ia=True):
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); puerto = s.getsockname()[1]
    url = f"http://127.0.0.1:{puerto}"
    env = dict(os.environ); env["CODIGO_ACCESO"] = ""
    args = [str(PY), "-X", "utf8", str(RAIZ / "app" / "arrancar.py"), "--puerto", str(puerto)] + ([] if ia else ["--sin-chat"])
    if not ia: env["ANTHROPIC_API_KEY"] = ""
    srv = subprocess.Popen(args, cwd=str(RAIZ), env=env, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    for _ in range(120):
        try: urllib.request.urlopen(url + "/api/catalogo/CO", timeout=2).read(); break
        except OSError: time.sleep(0.5)
    return srv, url
