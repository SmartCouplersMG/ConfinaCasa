"""Evalúa la recuperación (top 3 y top 5) de casos_busqueda.yaml. Uso: python -I -X utf8 03_diseno/evaluacion/evaluar_busqueda.py"""
import sys
from pathlib import Path
import yaml
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "02_corpus" / "_scripts"))
import indexar

casos = yaml.safe_load(open(Path(__file__).parent / "casos_busqueda.yaml", encoding="utf-8"))["casos"]
t3 = t5 = 0
for c in casos:
    ids = [r[0] for r in indexar.buscar(c["pregunta"], c["pais"], 5)]
    pos = next((i + 1 for i, x in enumerate(ids) if x.startswith(c["esperado"])), 0)
    t3 += 0 < pos <= 3; t5 += pos > 0
    print(f"{'OK ' if pos and pos <= 3 else ('~  ' if pos else 'NO ')}{c['id']:8} pos={pos or '-'}  {c['pregunta']}")
print(f"--- top3 {t3}/{len(casos)}  top5 {t5}/{len(casos)}")
