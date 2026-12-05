"""Genera REVISION_DETALLES.md: hoja legible para revisar DETALLES_PE.yaml y DETALLES_CO.yaml por tema.
Las decisiones se anotan en los YAML (estado, revisado_por).
Uso: python -I -X utf8 03_diseno/hoja_detalles.py"""
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parents[1]
P = RAIZ / "04_reglas" / "pasajes"
TEMAS = {1: "Unión muro–columna", 2: "Refuerzo horizontal", 3: "Columnas de confinamiento", 4: "Vigas soleras / de amarre",
         5: "Anclajes, traslapes y arranques", 6: "Materiales, recubrimiento y vaciado", 7: "Juntas",
         8: "Cimentación", 9: "Mortero, asentado / aberturas", 10: "Diafragma, cubierta y culatas", 11: "Instalaciones"}


def temas(x):
    t = x.get("tema")
    return [int(v) for v in (t if isinstance(t, list) else [t]) if str(v).isdigit()] or [0]


out = ["# Revisión de pasajes de detalles constructivos", "",
       "Cada pasaje es texto literal de la norma. Marque **OK**, **cambiar** (diga qué) o **quitar**. "
       "La imagen de evidencia manda sobre el texto.", ""]
for pais, f in (("Perú — E.070-2006", "DETALLES_PE.yaml"), ("Colombia — NSR-10 Título E", "DETALLES_CO.yaml")):
    ps = yaml.safe_load(open(P / f, encoding="utf-8"))["pasajes"]
    out += [f"## {pais} ({len(ps)} pasajes)", ""]
    for t in sorted({temas(x)[0] for x in ps}):
        out += [f"### Tema {t}: {TEMAS.get(t, 'otros')}", ""]
        for x in (x for x in ps if temas(x)[0] == t):
            ev = x["evidencia"] if isinstance(x["evidencia"], list) else [x["evidencia"]]
            out += [f"#### {x['pasaje_id']} · {x['estado']}",
                    f"> {' '.join(str(x['texto']).split())}", "",
                    "- **Evidencia:** " + ", ".join(f"[{Path(e).name}](../{e})" for e in ev)]
            for k, nombre in (("modificado_por", "Modificado por"), ("actas", "Actas"), ("nota_lectura", "Nota de lectura")):
                if x.get(k):
                    out.append(f"- **{nombre}:** {' '.join(str(x[k]).split())}")
            out += ["- **Decisión:** ☐ OK ☐ cambiar ☐ quitar", ""]
(RAIZ / "03_diseno" / "REVISION_DETALLES.md").write_text("\n".join(out), encoding="utf-8")
print("REVISION_DETALLES.md generado")
