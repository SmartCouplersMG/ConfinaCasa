"""Mide la búsqueda del asistente (motor/asistente.buscar, k = 8) con el set de evaluación. NO evalúa respuestas
redactadas: eso requiere el modelo.
  pasajes: de los casos con `pasajes` esperados, en cuántos sale al menos uno, y qué fracción de todos.
  fuentes: de los casos con `recuperar`, en cuántos sale alguna fuente esperada.
Uso: python -I -X utf8 03_diseno/evaluacion/evaluar_asistente.py [--detalle]"""
import sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "motor"))
import asistente

casos = yaml.safe_load(open(Path(__file__).parent / "SET_EVALUACION_v0.yaml", encoding="utf-8"))["casos"]
con = alguno = total = hallados = nf = okf = 0
for c in casos:
    esp = c["esperado"]
    pas, rec = esp.get("pasajes") or [], esp.get("recuperar") or []
    if not (pas or rec) or c.get("pais") not in ("PE", "CO"):
        continue
    ids = [f["id"] for f in asistente.buscar(c["pregunta"], c["pais"], 8)]
    if pas:
        h = [p for p in pas if p in ids]
        con += 1; alguno += bool(h); total += len(pas); hallados += len(h)
        if "--detalle" in sys.argv and not h:
            print(f"sin pasaje {c['id']:8} {c['pregunta'][:60]}  esperaba {pas}")
    if rec:
        nf += 1; okf += any(i.startswith(r) for i in ids for r in rec)
print(f"pasajes: al menos uno en {alguno}/{con} casos; {hallados}/{total} pasajes esperados | fuentes: {okf}/{nf} casos")
