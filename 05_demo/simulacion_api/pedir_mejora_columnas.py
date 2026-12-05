"""Pide «Mejorar columnetas» al servidor simulado (puerto 8771) con la casa de 6 × 8 m sin columnas del piso 2, que
tiene dos alternativas: así el servidor deja un pedido de rol «mejora» y espera la respuesta del agente Sonnet."""
import json, sys, urllib.request
def post(ruta, cuerpo):
    q = urllib.request.Request("http://127.0.0.1:8771" + ruta, json.dumps(cuerpo).encode(), {"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(q, timeout=1200).read())
p = json.load(open(sys.argv[1], encoding="utf-8"))["p"]
p["columnas"] = [c for c in p["columnas"] if c["piso"] == 1][:6]
fij = post("/api/fijar", {"proyecto": p, "por": "simulacion"})["proyecto"]
r = post("/api/mejorar_columnas", {"proyecto": fij, "ia": True})
print(json.dumps({"alternativas": [(a["id"], len(a["columnas"]), a["hallazgos"]) for a in r["alternativas"]], "eleccion": r["eleccion"]}, ensure_ascii=False, indent=1))
