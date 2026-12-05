"""Hace una pregunta al chat del servidor simulado (puerto 8771); el modelo (agente Haiku) responde el pedido."""
import json, sys, urllib.request
q = urllib.request.Request("http://127.0.0.1:8771/api/preguntar", json.dumps({"pais": "CO", "pregunta": sys.argv[1]}).encode(), {"content-type": "application/json"})
r = json.loads(urllib.request.urlopen(q, timeout=1200).read())
print(json.dumps({k: r[k] for k in ("ok", "descartada", "modo", "modelo", "texto_respuesta")} | {"elegidas": [f["id"] for f in r["fuentes"] if f["elegida"]]}, ensure_ascii=False, indent=1))
