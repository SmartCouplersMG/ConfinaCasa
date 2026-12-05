"""Genera REVISION_SET_v0.md (hoja legible para revisar SET_EVALUACION_v0.yaml). Las decisiones se anotan en el YAML.
Uso: python -I -X utf8 03_diseno/evaluacion/hoja_revision.py"""
from pathlib import Path
import yaml

AQUI = Path(__file__).parent
casos = yaml.safe_load(open(AQUI / "SET_EVALUACION_v0.yaml", encoding="utf-8"))["casos"]
# Prioridad: respuestas que dependen de una decisión de Claude o de una decisión abierta de Sergio
PRIORIDAD = {"E-PE-13", "E-CO-13", "E-TR-18", "E-CO-20", "E-PE-15", "E-PE-18", "E-CO-16", "E-CO-19", "E-TR-17"}
grupos = [("A. Prioritarios (dependen de una decisión mía o abierta)", [c for c in casos if c["id"] in PRIORIDAD]),
          ("B. Perú", [c for c in casos if c["id"].startswith("E-PE") and c["id"] not in PRIORIDAD]),
          ("C. Colombia", [c for c in casos if c["id"].startswith("E-CO") and c["id"] not in PRIORIDAD]),
          ("D. Trampa", [c for c in casos if c["id"].startswith("E-TR") and c["id"] not in PRIORIDAD])]
out = ["# Revisión del set de evaluación v0", "",
       "Marque cada caso: **OK**, **cambiar** (diga qué) o **quitar**. Estados: cumple_requisito, hallazgo, condicionado, "
       "dato_faltante, fuera_de_alcance, derivar, explicar (respuesta con cita), abstenerse.", ""]
for titulo, cs in grupos:
    out += [f"## {titulo} ({len(cs)})", ""]
    for c in cs:
        e = c["esperado"]
        cita = ", ".join(filter(None, [e.get("regla"), e.get("nota")] + e.get("pasajes", [])))
        out += [f"### {c['id']} · {c['tipo']} · {c.get('pais') or 'sin país'} · origen: {c['origen']}",
                f"> {c['pregunta']}", "",
                f"- **Debe responder:** `{e['estado']}`" + (" · **se abstiene de dar criterio propio**" if c["debe_abstenerse"] else ""),
                f"- **Cita:** {cita or '—'}"]
        if c.get("notas_caso"):
            out.append(f"- **Por qué:** {c['notas_caso']}")
        if c.get("cálculo_ref"):
            out.append(f"- **Cálculo de referencia:** {c['cálculo_ref']}")
        out += [f"- **Decisión:** ☐ OK ☐ cambiar ☐ quitar", ""]
(AQUI / "REVISION_SET_v0.md").write_text("\n".join(out), encoding="utf-8")
print(f"REVISION_SET_v0.md: {len(casos)} casos ({len(grupos[0][1])} prioritarios)")
