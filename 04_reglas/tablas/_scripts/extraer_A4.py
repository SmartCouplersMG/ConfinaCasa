"""TAB-CO-A4: Aa por municipio, NSR-10 Título A, Apéndice A-4 (doc 09, págs. PDF 154-175).

Dos transcripciones independientes de la capa de texto (esquema §3.6 / §7.4):
  T1 = PyMuPDF, palabras agrupadas por renglón y columnas por coordenada x.
  T2 = pdfplumber, tablas detectadas por las líneas de la cuadrícula.
Se comparan celda por celda por código DIVIPOLA. Toda fila sale con estado "pendiente":
solo Sergio la pasa a "aprobada" tras revisarla contra la imagen de la página.

Luego aplica las modificaciones vigentes (fuentes/A4_modificaciones.csv): 29 correcciones del
D.092/2011 (págs. 9-11, el doc 09 es el texto de ene-2010 sin ellas) y 6 municipios agregados por el
D.945/2017 (pág. 18). Ambas listas se transcribieron dos veces: texto (md/OCR) y lectura de la imagen.

Uso: python -I extraer_A4.py <pdf_titulo_A> <salida_dir> <A4_modificaciones.csv>
"""
import csv, re, sys, unicodedata
from pathlib import Path
import fitz, pdfplumber

PAG_INI, PAG_FIN = 154, 175            # 1-based, inclusive
COLS = ["municipio", "divipola", "Aa", "Av", "zona_amenaza", "Ae", "Ad"]
X_CORTES = [240, 290, 330, 375, 445, 490]   # límites de columna (pt), medidos en la pág. 160
NUM = re.compile(r"^0\.\d\d$")


def limpia(s):
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", s or "").strip())


def depto(texto):
    m = re.search(r"Departamento (?:de |del )?(.+)", texto)
    if not m and texto.startswith("Archipiélago"):     # "Archipiélago de San Andrés" no lleva "Departamento"
        return limpia(texto)
    return limpia(m.group(1)) if m else None


def t1_pymupdf(pdf):
    filas, dep = {}, None
    doc = fitz.open(pdf)
    for i in range(PAG_INI - 1, PAG_FIN):
        renglones = {}
        for x0, y0, x1, y1, w, *_ in doc[i].get_text("words"):
            renglones.setdefault(round((y0 + y1) / 2), []).append((x0, w))
        for y in sorted(renglones):
            pal = sorted(renglones[y])
            linea = " ".join(w for _, w in pal)
            if linea.startswith(("Departamento", "Archipiélago")):
                dep = depto(linea); continue
            celdas = [[] for _ in COLS]
            for x, w in pal:
                celdas[sum(x >= c for c in X_CORTES)].append(w)
            c = [limpia(" ".join(v)) for v in celdas]
            if re.fullmatch(r"\d{5}", c[1]) and NUM.match(c[2]):
                filas[c[1]] = dict(zip(COLS, c), departamento=dep, pagina_pdf=i + 1)
    return filas


def t2_pdfplumber(pdf):
    filas, dep = {}, None
    with pdfplumber.open(pdf) as doc:
        for i in range(PAG_INI - 1, PAG_FIN):
            pag = doc.pages[i]
            # departamento: el encabezado que precede a cada tabla en la página
            heads = [(w["top"], depto(w["text"])) for w in pag.extract_words(keep_blank_chars=True, x_tolerance=2)
                     if w["text"].startswith(("Departamento", "Archipiélago"))]
            for tabla in pag.find_tables():
                top = tabla.bbox[1]
                previos = [d for t, d in heads if t < top]
                if previos:
                    dep = previos[-1]
                for r in tabla.extract():
                    r = [limpia(x) for x in r]
                    if len(r) == 7 and re.fullmatch(r"\d{5}", r[1]) and NUM.match(r[2]):
                        filas[r[1]] = dict(zip(COLS, r), departamento=dep, pagina_pdf=i + 1)
    return filas


def main(pdf, salida, mods):
    a, b = t1_pymupdf(pdf), t2_pdfplumber(pdf)
    salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    campos = ["departamento"] + COLS
    VAL = ["Aa", "Av", "zona_amenaza", "Ae", "Ad"]
    filas, difs = {}, []
    for cod in sorted(set(a) | set(b)):
        fa, fb = a.get(cod), b.get(cod)
        if not fa or not fb:
            difs.append((cod, "solo en " + ("T1" if fa else "T2"), "", ""))
            estado_t = "discrepancia"
        else:
            d = [k for k in campos if fa[k] != fb[k]]
            difs += [(cod, k, fa[k], fb[k]) for k in d]
            # un nombre vacío en una sola transcripción no es conflicto de valores
            estado_t = "coinciden" if not d else ("omision_nombre" if d == ["municipio"] and "" in (fa["municipio"], fb["municipio"]) else "discrepancia")
        f = dict(fa or fb)
        if fa and fb and not f["municipio"]:
            f["municipio"] = fb["municipio"]
        filas[cod] = {**{k: f[k] for k in campos}, "pagina_pdf": f["pagina_pdf"], "fuente_valores": "A-4 (2010)",
                      "valores_2010": "", "transcripciones": estado_t, "estado": "pendiente", "revisado_por": ""}
    for m in csv.DictReader(open(mods, encoding="utf-8")):
        cod, nuevo = m["divipola"], {k: m[k] for k in VAL}
        if m["tipo"] == "correccion":
            f = filas[cod]
            f["valores_2010"] = "/".join(f[k] for k in VAL)
            f.update(nuevo, fuente_valores=f"{m['decreto']} p.{m['pagina_pdf_decreto']}")
        else:
            assert cod not in filas, cod
            filas[cod] = {"departamento": m["departamento"], "municipio": m["municipio"], "divipola": cod, **nuevo,
                          "pagina_pdf": "", "fuente_valores": f"{m['decreto']} p.{m['pagina_pdf_decreto']}",
                          "valores_2010": "no estaba", "transcripciones": "texto+imagen", "estado": "pendiente",
                          "revisado_por": ""}
    aprob = salida / "aprobaciones.csv"     # aprobaciones de Sergio: sobreviven a la regeneración
    if aprob.exists():
        for ap in csv.DictReader(open(aprob, encoding="utf-8")):
            if ap["tabla"] == "TAB-CO-A4":
                filas[ap["clave"]].update(estado="aprobada", revisado_por=f"{ap['revisado_por']} {ap['fecha']}")
    filas = [filas[c] for c in sorted(filas)]
    with open(salida / "TAB-CO-A4.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.DictWriter(fo, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    with open(salida / "TAB-CO-A4_discrepancias.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo); w.writerow(["divipola", "campo", "T1_pymupdf", "T2_pdfplumber"]); w.writerows(difs)
    from collections import Counter
    print(f"T1={len(a)} T2={len(b)} filas={len(filas)} celdas_discrepantes={len(difs)}")
    print("transcripciones:", dict(Counter(f["transcripciones"] for f in filas)))
    print("fuente_valores:", dict(Counter(f["fuente_valores"].split(" p.")[0] for f in filas)))


if __name__ == "__main__":
    main(*sys.argv[1:4])
