"""Mapa de cobertura del corpus: temas de mampostería/albañilería confinada × documento, y referencias a
otras normas citadas en el corpus. Escribe 03_diseno/COBERTURA_CORPUS.md.
Uso: python -I -X utf8 02_corpus/_scripts/cobertura.py
"""
import json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parents[2]

TEMAS = {  # regex sobre texto normalizado (minúsculas, sin tildes)
    "Cimentación": r"cimiento|cimentacion|sobrecimiento|zapata|viga de cimentacion",
    "Muros portantes y densidad/longitud": r"muro(s)? portante|muros? estructural|densidad de muros|longitud (minima )?de muros",
    "Columnas de confinamiento": r"columna(s)? de (confinamiento|amarre)|columnetas?|columna confinante",
    "Vigas soleras / de amarre": r"viga(s)? (solera|de amarre|collar|cinta)|cinta de amarre|viga de remate",
    "Refuerzo: estribos, traslapes, anclajes": r"estribo|traslape|empalme|anclaje|gancho|varilla|fierro|acero de refuerzo",
    "Unidades (ladrillo, bloque)": r"ladrillo|bloque|unidad(es)? de (albanileria|mamposteria)|king kong|pandereta|tolete",
    "Mortero y juntas": r"mortero|junta(s)? de mortero|pega|asentado",
    "Concreto (f'c, vaciado, curado)": r"concreto|vaciado|fundida|curado|dosificacion|slump|asentamiento del cono",
    "Vanos (puertas, ventanas, dinteles)": r"vano|abertura|dintel|alfeizar|ventana",
    "Losas, entrepiso, diafragma, cubierta": r"losa|aligerado|entrepiso|diafragma|cubierta|techo|placa",
    "Tabiques, cercos, parapetos": r"tabique|cerco|parapeto|muro divisorio|muro no portante",
    "Configuración (simetría, forma, juntas sísmicas)": r"simetri|regularidad|planta (en )?forma|forma de l|junta sismica|separacion sismica|torsion",
    "Suelo y estudio de suelos": r"suelo|estudio de suelos|relleno|napa|freatico|licuac",
    "Instalaciones en muros (tuberías, picado)": r"tuberia|picad|instalaciones? (sanitarias|electricas)|ducto",
    "Ampliación / segundo piso / continuidad vertical": r"segundo piso|ampliacion|continuidad vertical|crecimiento progresivo|piso adicional",
    "Escaleras": r"escalera",
    "Control de calidad y ensayos": r"ensayo|control de calidad|inspeccion|supervision|probeta|resistencia a la compresion",
    "Daños, reparación y reforzamiento": r"grieta|fisura|reparacion|reforzamiento|refuerzo de vivienda|vulnerabilidad|dano",
}
REFS = {  # referencias a otras normas (texto normalizado)
    "Perú RNE E.020 Cargas": r"\be[\. ]?020\b", "Perú RNE E.050 Suelos y cimentaciones": r"\be[\. ]?050\b",
    "Perú RNE E.060 Concreto armado": r"\be[\. ]?060\b", "Perú RNE E.080 Adobe/tierra": r"\be[\. ]?080\b",
    "Perú RNE E.090 Estructuras metálicas": r"\be[\. ]?090\b", "Perú RNE A.010 / A.020 (arquitectura)": r"\ba[\. ]?0[12]0\b",
    "Perú NTP (normas técnicas peruanas)": r"\bntp\b", "Colombia NTC (normas técnicas colombianas)": r"\bntc\b",
    "ASTM": r"\bastm\b", "ACI": r"\baci\b",
    "NSR-10 Título B (cargas)": r"titulo b\b", "NSR-10 Título C (concreto)": r"titulo c\b",
    "NSR-10 Título D (mampostería estructural)": r"titulo d\b", "NSR-10 Título H (geotecnia)": r"titulo h\b",
    "NSR-10 Título J/K (incendio/complementarios)": r"titulo [jk]\b", "Ley 1796/2016 o Decreto 1077/2015 (Colombia)": r"ley 1796|decreto 1077",
    "Ley 29090 (licencias, Perú)": r"29090",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def main():
    inv = {d["doc_id"]: d for d in yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]}
    frags = []
    for f in sorted((RAIZ / "02_corpus" / "fragmentos").glob("*.jsonl")):
        for l in open(f, encoding="utf-8"):
            x = json.loads(l); x["n"] = norm(x["texto"]); frags.append(x)
    tema_doc = defaultdict(Counter)
    for x in frags:
        for t, rx in TEMAS.items():
            if re.search(rx, x["n"]):
                tema_doc[t][x["doc_id"]] += 1
    ref_doc = defaultdict(Counter)
    ejemplos = {}
    for x in frags:
        for r, rx in REFS.items():
            if re.search(rx, x["n"]):
                ref_doc[r][x["doc_id"]] += 1
                ejemplos.setdefault(r, x["id"])
    normas = [d for d, v in inv.items() if v["tipo"] == "norma" and v["procesamiento"] != "bibliografia"]
    out = ["# Cobertura del corpus: mampostería/albañilería confinada (generado por `02_corpus/_scripts/cobertura.py`)", "",
           f"{len(frags)} fragmentos de {len({x['doc_id'] for x in frags})} documentos. Conteo = fragmentos que mencionan el tema "
           "(búsqueda por palabras clave: indica dónde buscar, no que el tema esté tratado a fondo).", "",
           "## 1. Temas × fuentes", "",
           "| Tema | Normas PE | Normas CO | Cartillas/manuales PE | Cartillas/manuales CO+INT | Documentos con más menciones |",
           "|---|---:|---:|---:|---:|---|"]
    for t in TEMAS:
        c = tema_doc[t]
        g = lambda pred: sum(n for d, n in c.items() if pred(inv[d]))
        npe = g(lambda v: v["tipo"] == "norma" and v["jurisdiccion"] == "PE")
        nco = g(lambda v: v["tipo"] == "norma" and v["jurisdiccion"] == "CO")
        cpe = g(lambda v: v["tipo"] != "norma" and v["jurisdiccion"] == "PE")
        cco = g(lambda v: v["tipo"] != "norma" and v["jurisdiccion"] in ("CO", "INT"))
        top = ", ".join(f"{d} ({n})" for d, n in c.most_common(3))
        out.append(f"| {t} | {npe} | {nco} | {cpe} | {cco} | {top} |")
    out += ["", "## 2. Referencias a otras normas dentro del corpus", "",
            "| Norma citada | Menciones (fragmentos) | Documentos que la citan | Ejemplo |", "|---|---:|---|---|"]
    for r in REFS:
        c = ref_doc[r]
        if c:
            out.append(f"| {r} | {sum(c.values())} | {', '.join(f'{d} ({n})' for d, n in c.most_common(4))} | `{ejemplos[r]}` |")
    (RAIZ / "03_diseno" / "COBERTURA_CORPUS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
