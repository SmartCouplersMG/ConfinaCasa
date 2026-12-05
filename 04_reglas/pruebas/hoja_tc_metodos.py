"""Hoja legible para revisar TC-METODOS-plantilla.yaml: cada caso con entradas, esperado, cálculo y el texto literal
de sus pasajes (y la imagen de evidencia). Uso: python -X utf8 hoja_tc_metodos.py → REVISION_TC_METODOS.md"""
from pathlib import Path
import yaml

AQUI = Path(__file__).resolve().parent
PAS = {}
for f in (AQUI.parent / "pasajes").glob("*.yaml"):
    for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]:
        PAS[p["pasaje_id"]] = p

casos = yaml.safe_load(open(AQUI / "TC-METODOS-plantilla.yaml", encoding="utf-8"))["pruebas"]
out = ["# Revisión de TC-METODOS (borrador de Claude)", "",
       "Para cada caso: revisa el cálculo contra el texto de la norma y responde `aprobar <id>` o la corrección.",
       "Los esperados los calculó un subagente que solo leyó los pasajes; `metodos.py` coincide en los 15.", ""]
for i, c in enumerate(casos, 1):
    out += [f"## {i}. {c['id']}", "", f"- **Método:** `{c['metodo']}`", f"- **Entradas:** `{c['entradas']}`",
            f"- **Esperado:** `{c['esperado']}`", f"- **Cálculo:** {c.get('calculo', '')}"]
    for k in ("supuestos", "dudas"):
        if c.get(k):
            out.append(f"- **{k.capitalize()}:**")
            out += [f"  - {s}" for s in c[k]]
    out.append("")
    for pid in c["pasajes"]:
        p = PAS.get(pid)
        if not p:
            out += [f"> **{pid}**: no encontrado", ""]
            continue
        ev = p.get("evidencia")
        ev = ev if isinstance(ev, str) else (ev or [{}])[0] if isinstance(ev, list) else (ev or {}).get("imagen", "")
        out += [f"<details><summary>{pid} · {p['numeral']} · {p['estado']}</summary>", "",
                "```text", str(p["texto"]).strip(), "```"]
        if p.get("formula_lectura"):
            out += ["", f"Fórmula: `{str(p['formula_lectura']).strip()}`"]
        out += ["", f"Evidencia: `{ev}`", "", "</details>", ""]
(AQUI / "REVISION_TC_METODOS.md").write_text("\n".join(out), encoding="utf-8")
print(f"{len(casos)} casos → REVISION_TC_METODOS.md")
