"""Fragmenta los PDFs del corpus (esquema §3.5) → 02_corpus/fragmentos/<doc_id>.jsonl
Normas: por numeral. Resto: por página. Bibliografía: no se procesa. Tablas que ya son CSV, excluidas.
Metadatos mínimos: id, doc_id, jurisdiccion, paginas, numeral, titulo, texto, publicar_texto, estado.
Uso: python -I -X utf8 02_corpus/_scripts/fragmentar.py
"""
import json, re
from collections import Counter
from pathlib import Path
import fitz, yaml

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "02_corpus" / "fragmentos"
MAX_CAR = 6000            # un numeral más largo se parte en trozos con sufijo -a, -b…

# patrón de encabezado (al inicio de línea) y páginas a usar, por documento normativo
NORMAS = {
    "E070-2006": (r"^(?:Art[íi]culo\s+(\d+)(?:\s*$|\s+[A-ZÁÉÍÓÚÑ]{3})|(\d{1,2}\.\d{1,2})\s*$)", None),   # solo, o con título en mayúsculas
    "E030-2026": (r"^(?:Art[íi]culo\s+(\d+)\.-|(\d{1,2}\.\d{1,2})\.\s*$)", lambda p: p < 40 or p > 83),   # 40-83: Anexo II (CSV)
    "NSR10-TituloE": (r"^(E\.\d+\.\d+)\s*—", None),
    "NSR10-TituloA": (r"^(A\.2\.\d+)\s*—", "A2"),                                                       # solo capítulo A.2
    "Ley-400-1997": (r"^Art[íi]culo\s+(\d+)\s*[°º]", None),
    "E020-2006": (r"^(?:Art[íi]culo\s+(\d+)\s*\.?\s*-|ANEXO\s+(\d+))", None),
    "E050-2018": (r"^Art[íi]culo\s+(\d+)\s*\.?\s*-", None),
    "E060-2009": (r"^(?:CAP[ÍI]TULO\s+(\d+)\s*$|(\d{1,2}\.\d{1,2})(?:\s*$|\s+[A-ZÁÉÍÓÚÑ]{3}))", None),   # numeral solo en su línea
}


def lineas_repetidas(doc):
    """Encabezados/pies: líneas cortas que aparecen en más de la mitad de las páginas."""
    c = Counter()
    for p in doc:
        c.update({l.strip() for l in p.get_text().split("\n") if 0 < len(l.strip()) < 90})
    return {l for l, n in c.items() if n > max(3, doc.page_count / 2)}


def limpia_pagina(texto, ruido):
    out = []
    for l in texto.split("\n"):
        s = l.strip()
        if not s or s in ruido or re.search(r"\.{5,}", s) or re.fullmatch(r"\d{1,3}", s):
            continue
        out.append(s)
    return out


def trozos(texto):
    if len(texto) <= MAX_CAR:
        return [texto]
    partes, actual = [], ""
    for parrafo in re.split(r"(?<=\.)\s+", texto):
        if len(actual) + len(parrafo) > MAX_CAR and actual:
            partes.append(actual); actual = ""
        actual += parrafo + " "
    return partes + [actual] if actual.strip() else partes


def paginas_A2(doc):
    ini = fin = None
    for i, p in enumerate(doc):
        t = p.get_text()
        if ini is None and re.search(r"^A\.2\.0\s*—", t, re.M):
            ini = i
        if ini is not None and re.search(r"^A\.3\.0\s*—|^CAPÍTULO A\.3", t, re.M):
            fin = i; break
    return lambda pn: ini is not None and ini <= pn - 1 <= (fin if fin is not None else ini + 15)


def fragmenta(d, doc):
    ruido = lineas_repetidas(doc)
    base = {"doc_id": d["doc_id"], "jurisdiccion": d["jurisdiccion"],
            "publicar_texto": d["permisos"]["publicar_texto"], "estado": "candidato"}
    frags = []
    if d["doc_id"] in NORMAS:
        patron, filtro = NORMAS[d["doc_id"]]
        if filtro == "A2":
            filtro = paginas_A2(doc)
        actual = None
        for i, p in enumerate(doc):
            pn = i + 1
            if filtro and not filtro(pn):
                continue
            crudas = [l for l in p.get_text().split("\n") if l.strip()]
            if crudas and sum(bool(re.search(r"\.{5,}\s*\d+\s*$", l)) for l in crudas) / len(crudas) > 0.2:
                continue                                   # página de índice (TOC): puntos seguidos de número de página
            for l in limpia_pagina(p.get_text(), ruido):
                m = re.match(patron, l)
                if m:
                    num = next(g for g in m.groups() if g)
                    if re.fullmatch(r"\d+\.\d+", num):           # subnumeral: debe pertenecer al artículo en curso
                        art = actual and actual["numeral"].split(".")[0]
                        if art != num.split(".")[0]:
                            m = None
                if m:
                    if actual:
                        frags.append(actual)
                    actual = {"numeral": num, "titulo": l[:120], "paginas": [pn], "lineas": [l]}
                elif actual:
                    actual["lineas"].append(l)
                    if pn not in actual["paginas"]:
                        actual["paginas"].append(pn)
        if actual:
            frags.append(actual)
        # encabezado de artículo sin contenido propio (el texto está en sus subnumerales): se une al siguiente
        unidos = []
        for f in frags:
            if unidos and len(" ".join(unidos[-1]["lineas"])) < 80 and "." not in unidos[-1]["numeral"] \
                    and f["numeral"].split(".")[0] == unidos[-1]["numeral"]:
                prev = unidos.pop()
                f["lineas"] = prev["lineas"] + f["lineas"]
                f["paginas"] = sorted(set(prev["paginas"] + f["paginas"]))
            unidos.append(f)
        frags = unidos
    else:
        for i, p in enumerate(doc):
            ls = limpia_pagina(p.get_text(), ruido)
            if sum(len(l) for l in ls) < 80:          # página casi vacía (portada, imagen)
                continue
            frags.append({"numeral": None, "titulo": ls[0][:120], "paginas": [i + 1], "lineas": ls})
    salida, vistos = [], Counter()
    for f in frags:
        texto = re.sub(r"\s+", " ", " ".join(f["lineas"])).strip()
        clave = f["numeral"] or f"p{f['paginas'][0]}"
        vistos[clave] += 1
        sufijo = "" if vistos[clave] == 1 else f"~{vistos[clave]}"     # numeral repetido (p. ej. índice)
        partes = trozos(texto)
        for k, t in enumerate(partes):
            idp = f"{d['doc_id']}#{clave}{sufijo}" + (f"-{chr(97 + k)}" if len(partes) > 1 else "")
            salida.append({"id": idp, **base, "paginas": f["paginas"], "numeral": f["numeral"],
                           "titulo": f["titulo"], "texto": t, "temas": []})
    return salida


def main():
    inv = yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]
    SALIDA.mkdir(exist_ok=True)
    total = 0
    for d in inv:
        if d["procesamiento"] in ("bibliografia", "solo-pasajes"):
            print(f"  omitido ({d['procesamiento']}): {d['doc_id']}"); continue
        frags = fragmenta(d, fitz.open(RAIZ / d["archivo"]))
        with open(SALIDA / f"{d['doc_id']}.jsonl", "w", encoding="utf-8") as fo:
            for f in frags:
                fo.write(json.dumps(f, ensure_ascii=False) + "\n")
        total += len(frags)
        print(f"  {d['doc_id']:30} {d['procesamiento']:13} {len(frags):4} fragmentos")
    print(f"total: {total} fragmentos")


if __name__ == "__main__":
    main()
