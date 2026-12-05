"""Mide el chat completo (/api/preguntar en modo prosa: modelo + verificador) con las preguntas del set de evaluación.
El modelo se elige como en la app: MODELO_CLI=claude MODELO_ASISTENTE=sonnet usa la suscripción (sin gastar API);
sin MODELO_CLI usa ANTHROPIC_API_KEY. Por caso guarda qué vio el usuario y por qué se descartó la redacción.
  mostrada: la redacción del modelo pasó el verificador · pasajes: se mostraron los pasajes que citó
  abstiene: el modelo dijo que las fuentes no alcanzan · generica: se descartó todo («No puedo darle una respuesta verificada»)
  cita_ok: alguna fuente citada/elegida está entre las esperadas (pasajes, recuperar o nota del caso)
Uso: python -X utf8 03_diseno/evaluacion/evaluar_chat.py salida.json [--solo E-CO-01,E-PE-04]"""
import json
import logging
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "app"))
os.environ["CHAT_PROSA"] = "1"
clave = os.environ.get("ANTHROPIC_API_KEY")
import pruebas_servidor as T  # noqa: E402  (reusa post; quita la clave al importarse)

if clave and not os.environ.get("MODELO_CLI"):
    os.environ["ANTHROPIC_API_KEY"] = clave
S = T.S
S.CHAT_PROSA = True
problemas = []


class Captura(logging.Handler):
    def emit(self, rec):
        if rec.getMessage().startswith("preguntar: respuesta descartada"):
            problemas.extend(rec.args[1])


S.log.addHandler(Captura())
S.log.setLevel(logging.INFO)

casos = yaml.safe_load(open(Path(__file__).parent / "SET_EVALUACION_v0.yaml", encoding="utf-8"))["casos"]
solo = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
filas = []
for c in casos:
    if c.get("pais") not in ("PE", "CO") or c["pregunta"].startswith("(") or c.get("entradas") or (solo and c["id"] not in solo):
        continue
    esp = c["esperado"]
    esperadas = [*(esp.get("pasajes") or []), *(esp.get("recuperar") or []), *([esp["nota"]] if esp.get("nota") else [])]
    del problemas[:]
    t = time.time()
    try:
        r = T.post("/api/preguntar", {"pais": c["pais"], "pregunta": c["pregunta"]})
    except AssertionError as ex:
        filas.append({"id": c["id"], "error": str(ex)[:300]})
        continue
    elegidas = [f["id"] for f in r["fuentes"] if f["elegida"]]
    no_puedo = r["texto_respuesta"].startswith("No puedo")
    vista = ("generica" if not r["ok"] else "pasajes" if elegidas else "abstiene" if no_puedo
             else "mostrada" if not r["descartada"] else "generica")
    filas.append({"id": c["id"], "estado_esperado": esp.get("estado"), "abstenerse": c.get("debe_abstenerse"), "vista": vista,
                  "cita_ok": any(e.startswith(x) or x.startswith(e) for e in elegidas for x in esperadas) if elegidas else None,
                  "elegidas": elegidas, "problemas": list(problemas), "texto": r["texto_respuesta"][:1500], "s": round(time.time() - t, 1)})
    print(f"{c['id']:8} {vista:9} {len(problemas):2} problemas  {filas[-1]['s']} s", flush=True)

Path(sys.argv[1]).write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")
v = Counter(f.get("vista", "error") for f in filas)
tipos = Counter(re.sub(r"^afirmación \d+: ", "", p).split(";")[0].split("'")[0].strip()[:60] for f in filas for p in f.get("problemas", []))
print(f"\n{len(filas)} casos · {dict(v)} · cita_ok {sum(1 for f in filas if f.get('cita_ok'))}/{sum(1 for f in filas if f.get('elegidas'))}")
print("motivos de descarte:", tipos.most_common(8))
