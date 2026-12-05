"""Valida SET_EVALUACION_v0.yaml (estructura y referencias) y mide la búsqueda en los casos con 'recuperar'.
Uso: python -I -X utf8 03_diseno/evaluacion/validar_set.py"""
import re, sqlite3, sys
from collections import Counter
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "02_corpus" / "_scripts"))
import indexar

casos = yaml.safe_load(open(Path(__file__).parent / "SET_EVALUACION_v0.yaml", encoding="utf-8"))["casos"]
pasajes = {p["pasaje_id"]: p["estado"] for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml")
           for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]}
reglas = {f.stem for f in (RAIZ / "04_reglas").glob("*/R-*.yaml")}
notas = {f.stem for f in (RAIZ / "03_diseno" / "notas").glob("NOTA-*.md")}
pruebas = set(re.findall(r"- id: (TC-\S+)", "".join(f.read_text(encoding="utf-8")
                                                    for f in (RAIZ / "04_reglas" / "pruebas").glob("TC-*.yaml"))))
ids_indice = [r[0] for r in sqlite3.connect(indexar.DB).execute("SELECT id FROM docs")]
ESTADOS = {"cumple_requisito", "hallazgo", "condicionado", "dato_faltante", "fuera_de_alcance", "derivar", "explicar",
           "abstenerse", "no_evaluable"}

err, avisos = [], []
cuenta = Counter(c["id"].split("-")[1] for c in casos)
if cuenta != {"PE": 20, "CO": 20, "TR": 20}:
    err.append(f"reparto {dict(cuenta)} (esperado 20/20/20)")
for i, n in Counter(c["id"] for c in casos).items():
    if n > 1:
        err.append(f"{i}: id repetido")
for c in casos:
    e = c["esperado"]
    if e["estado"] not in ESTADOS:
        err.append(f"{c['id']}: estado {e['estado']}")
    for p in e.get("pasajes", []):
        if pasajes.get(p) == "candidato":
            avisos.append(f"{c['id']}: pasaje {p} candidato (falta aprobación de Sergio)")
        elif pasajes.get(p) != "aprobado":
            err.append(f"{c['id']}: pasaje {p} {pasajes.get(p, 'no existe')}")
    if e.get("regla") and e["regla"] not in reglas:
        err.append(f"{c['id']}: regla {e['regla']} no existe")
    if e.get("nota") and e["nota"] not in notas:
        err.append(f"{c['id']}: nota {e['nota']} no existe")
    for r in e.get("recuperar", []):
        if not any(x.startswith(r) for x in ids_indice):
            err.append(f"{c['id']}: recuperar {r} no está en el índice")
    tc = (c.get("entradas") or {}).get("prueba") or (c["origen"][3:] if c["origen"].startswith("TC ") else None)
    if tc and tc not in pruebas:
        err.append(f"{c['id']}: prueba {tc} no existe")
print(f"{len(casos)} casos {dict(cuenta)}; tipos {dict(Counter(c['tipo'] for c in casos))}")
print("estructura y referencias:", "OK" if not err else f"{len(err)} problemas")
for x in err:
    print("  -", x)
for x in avisos:
    print("  aviso:", x)

# Búsqueda: acierto si algún id esperado aparece en el top 3 / top 5
print("\nbúsqueda (casos con 'recuperar'):")
t3 = t5 = n = 0
for c in casos:
    esp = c["esperado"].get("recuperar") or []
    if not esp:
        continue
    n += 1
    ids = [r[0] for r in indexar.buscar(c["pregunta"], c["pais"], 5)]
    pos = next((i + 1 for i, x in enumerate(ids) if any(x.startswith(r) for r in esp)), 0)
    t3 += 0 < pos <= 3; t5 += pos > 0
    print(f"{'OK ' if pos and pos <= 3 else ('~  ' if pos else 'NO ')}{c['id']:8} pos={pos or '-'}  {c['pregunta'][:70]}")
print(f"--- top3 {t3}/{n}  top5 {t5}/{n}")
sys.exit(1 if err else 0)
