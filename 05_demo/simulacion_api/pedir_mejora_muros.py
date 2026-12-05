"""Pide «Mejorar muros» al servidor simulado (puerto 8771) con la casa del bosquejo (pedidos/proyecto_fijado.json): el
servidor deja un pedido de rol «mejora» y espera que el agente Sonnet proponga opciones; luego las revisa el motor."""
import json, sys, urllib.request
from pathlib import Path
def post(ruta, cuerpo):
    q = urllib.request.Request("http://127.0.0.1:8771" + ruta, json.dumps(cuerpo).encode(), {"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(q, timeout=1200).read())
t = json.loads((Path(__file__).parent / "pedidos" / "proyecto_fijado.json").read_text(encoding="utf-8")); t = json.loads(t) if isinstance(t, str) else t
p = t["proyecto"]; p.pop("confirmado", None)
fij = post("/api/fijar", {"proyecto": p, "por": "simulacion"})["proyecto"]
r = post("/api/proponer_muros", {"proyecto": fij})
res = lambda d: d["comparacion"]["resumen"]
out = {"programa": {"cambios": len(r["acciones"]), "resumen": res(r)}, "ia_motivo": r["ia"]["motivo"], "descartadas": r["ia"]["descartadas"],
       "opciones": [{"nombre": o["nombre"], "explicacion": o["explicacion"], "por": o["por"],
                     "cambios": [a.get("texto") or a["tipo"] for a in o["acciones"]], "resumen": res(o)} for o in r["ia"]["opciones"]]}
Path(__file__).with_name("resultado_mejora_muros_ia.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
