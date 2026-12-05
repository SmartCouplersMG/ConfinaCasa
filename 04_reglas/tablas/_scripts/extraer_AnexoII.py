"""TAB-PE-E030-AnexoII: zona sísmica por distrito, E.030-2026 Anexo II (doc 01, págs. PDF 40-83).

Dos transcripciones independientes de la capa de texto (esquema §3.6 / §7.4):
  T1 = PyMuPDF: celdas reconstruidas con los rectángulos dibujados; cada palabra va a la celda
       más pequeña que la contiene; un distrito toma la zona/provincia/departamento de la celda
       combinada cuyo rango vertical lo cubre.
  T2 = pdfplumber: find_tables() y relleno hacia abajo de las celdas combinadas (None).
Control adicional: el conteo de la columna ÁMBITO ("TRES DISTRITOS") contra los distritos del grupo.
Toda fila sale "pendiente": solo Sergio la aprueba contra la imagen.

Uso: python -I extraer_AnexoII.py <pdf_E030> <salida_dir>
"""
import csv, re, sys, unicodedata
from collections import Counter, OrderedDict
from pathlib import Path
import fitz, pdfplumber

PAG_INI, PAG_FIN = 40, 83
NUMS = {"UN": 1, "UNO": 1, "DOS": 2, "TRES": 3, "CUATRO": 4, "CINCO": 5, "SEIS": 6, "SIETE": 7, "OCHO": 8,
        "NUEVE": 9, "DIEZ": 10, "ONCE": 11, "DOCE": 12, "TRECE": 13, "CATORCE": 14, "QUINCE": 15,
        "DIECISÉIS": 16, "DIECISEIS": 16, "DIECISIETE": 17, "DIECIOCHO": 18, "DIECINUEVE": 19, "VEINTE": 20}
ENCAB = {"DEPARTAMENTO", "PROVINCIA", "DISTRITO", "ZONA", "SÍSMICA", "ÁMBITO", "ZONA SÍSMICA"}


def limpia(s):
    s = unicodedata.normalize("NFC", re.sub(r"\s+", " ", s or "").strip())
    return re.sub(r"\s+-\s*|\s*-\s+", "-", s)          # "QUITO -ARMA" → "QUITO-ARMA"


COLS_T1 = ("DEPARTAMENTO", "PROVINCIA", "DISTRITO", "ZONA", "ÁMBITO")


def t1_pymupdf(pdf):
    doc = fitz.open(pdf)
    filas, prev = [], {}
    for i in range(PAG_INI - 1, PAG_FIN):
        pag = doc[i]
        palabras = pag.get_text("words")
        cab = {}
        for w in sorted(palabras, key=lambda w: w[1]):     # primera aparición (la del encabezado)
            if w[4] in COLS_T1 and w[4] not in cab:
                cab[w[4]] = w
        if "DISTRITO" not in cab:
            continue
        xs = {k: (v[0] + v[2]) / 2 for k, v in cab.items()}
        dy = cab["DISTRITO"]
        marco = [d["rect"] for d in pag.get_drawings() if d["rect"].y0 <= dy[1] and d["rect"].y1 >= dy[3]
                 and d["rect"].height < 40]
        y_cab = max(r.y1 for r in marco) + 0.5 if marco else dy[3] + 8
        # segmentos horizontales (líneas de la cuadrícula del cuerpo)
        hs = []
        for d in pag.get_drawings():
            for it in d["items"]:
                if it[0] == "l" and abs(it[1].y - it[2].y) < 1:
                    hs.append((min(it[1].x, it[2].x), max(it[1].x, it[2].x), it[1].y))
                elif it[0] == "re" and it[1].height < 1.5:
                    hs.append((it[1].x0, it[1].x1, (it[1].y0 + it[1].y1) / 2))
        def limites(k):   # ys de las líneas que cruzan la columna k
            ys = sorted({round(y, 1) for x0, x1, y in hs if x0 - 1 <= xs[k] <= x1 + 1 and y > y_cab - 3})
            return ys
        # límites de columna: rectángulos rellenos del encabezado (uno por columna)
        rect_cab = [r for r in marco if r.height > 15]
        bandas = {}
        for k, xc in xs.items():
            r = [r for r in rect_cab if r.x0 <= xc <= r.x1]
            if r:
                r = min(r, key=lambda r: r.width)   # la celda gris, no el borde negro de todo el ancho
                bandas[k] = (r.x0, r.x1)
        def col(x):
            for k, (a, b) in bandas.items():
                if a <= x <= b:
                    return k
            return None
        celdas = {k: {} for k in xs}
        for k in xs:
            ys = limites(k)
            for x0, y0, x1, y1, w, *_ in palabras:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                if cy <= y_cab or col(cx) != k or w in ENCAB:
                    continue
                arriba = [y for y in ys if y <= cy]
                abajo = [y for y in ys if y > cy]
                if not arriba or not abajo:
                    continue
                celdas[k].setdefault((arriba[-1], abajo[0]), []).append((y0, x0, w))
        txt = {k: {r: limpia(" ".join(w for _, _, w in sorted(v))) for r, v in celdas[k].items()} for k in celdas}
        def cubre(k, y):
            c = [t for (a, b), t in txt.get(k, {}).items() if a - 0.5 <= y <= b + 0.5]
            return c[0] if c else None
        for (a, b), t in sorted(txt["DISTRITO"].items()):
            y = (a + b) / 2
            fila = {k: cubre(k, y) for k in ("DEPARTAMENTO", "PROVINCIA", "ZONA", "ÁMBITO")}
            for k in fila:   # celda combinada que viene de la página anterior: hereda
                if fila[k] is None:
                    fila[k] = prev.get(k)
            prev = dict(fila)
            filas.append({"departamento": fila["DEPARTAMENTO"], "provincia": fila["PROVINCIA"], "distrito": t,
                          "zona": fila["ZONA"], "ambito": fila["ÁMBITO"], "pagina_pdf": i + 1})
    return filas


def t2_pdfplumber(pdf):
    filas, prev = [], [None] * 7
    with pdfplumber.open(pdf) as doc:
        for i in range(PAG_INI - 1, PAG_FIN):
            for tabla in doc.pages[i].find_tables():
                for r in tabla.extract():
                    r = [limpia(x) if x is not None else None for x in r]
                    if len(r) not in (5, 6, 7) or r[1] == "PROVINCIA" or "SÍSMICA" in r or "ZONA SÍSMICA" in r:
                        continue                       # encabezados (incluye "PROVINCIA CONSTITUCIONAL")
                    zona = next((x for x in r[3:-1] if x), None)   # la zona cae en una subcolumna 3..n-2
                    r = [r[0], r[1], r[2], zona, r[-1]]
                    if not r[2]:
                        continue
                    r = [x if x else p for x, p in zip(r, prev)]
                    prev = r + [None, None]
                    filas.append({"departamento": r[0], "provincia": r[1], "distrito": r[2], "zona": r[3],
                                  "ambito": r[4], "pagina_pdf": i + 1})
    return filas


def control_ambito(filas):
    """Agrupa distritos consecutivos con igual (depto, prov, zona, ámbito) y compara con el número escrito."""
    errores, grupo = [], []
    def cierra(g):
        if not g:
            return
        amb = (g[0]["ambito"] or "").upper()
        n = NUMS.get(amb.split(" ")[0]) if amb else None
        if n is not None and n != len(g):
            errores.append(f"{g[0]['departamento']}/{g[0]['provincia']} zona {g[0]['zona']}: ámbito '{amb}' pero {len(g)} distritos")
    for f in filas:
        clave = (f["departamento"], f["provincia"], f["zona"], f["ambito"])
        if grupo and clave != (grupo[0]["departamento"], grupo[0]["provincia"], grupo[0]["zona"], grupo[0]["ambito"]):
            cierra(grupo); grupo = []
        grupo.append(f)
    cierra(grupo)
    return errores


def main(pdf, salida):
    a, b = t1_pymupdf(pdf), t2_pdfplumber(pdf)
    salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    clave = lambda f: (f["departamento"], f["provincia"], f["distrito"])
    A = OrderedDict((clave(f), f) for f in a)
    B = OrderedDict((clave(f), f) for f in b)
    dup = [k for k, n in Counter(map(clave, a)).items() if n > 1]
    filas, difs = [], []
    difs += [(*k, "solo en T2", "", B[k]["zona"]) for k in B if k not in A]   # se registran, no entran al CSV
    for k in A:
        fa, fb = A[k], B.get(k)
        if not fb:
            difs.append((*k, "solo en T1", fa["zona"], "")); est = "solo_T1"
        else:
            d = [c for c in ("zona", "ambito") if fa[c] != fb[c]]
            difs += [(*k, c, fa[c], fb[c]) for c in d]
            est = "discrepancia_zona" if "zona" in d else "coinciden"   # ÁMBITO no decide
        f = fa
        filas.append({"departamento": k[0], "provincia": k[1], "distrito": k[2], "nombre_original": k[2],
                      "zona": f["zona"], "ubigeo": "", "fila_pagina": f["pagina_pdf"], "ambito_texto": f["ambito"],
                      "transcripciones": est, "estado": "pendiente", "revisado_por": ""})
    aprob = salida / "aprobaciones.csv"     # aprobaciones de Sergio: sobreviven a la regeneración
    if aprob.exists():
        idx = {(f["departamento"], f["provincia"], f["distrito"]): f for f in filas}
        for ap in csv.DictReader(open(aprob, encoding="utf-8")):
            if ap["tabla"] == "TAB-PE-E030-AnexoII":
                idx[tuple(ap["clave"].split("|"))].update(estado="aprobada", revisado_por=f"{ap['revisado_por']} {ap['fecha']}")
    with open(salida / "TAB-PE-E030-AnexoII.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.DictWriter(fo, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    with open(salida / "TAB-PE-E030-AnexoII_discrepancias.csv", "w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo); w.writerow(["departamento", "provincia", "distrito", "campo", "T1_pymupdf", "T2_pdfplumber"]); w.writerows(difs)
    ea, eb = control_ambito(a), control_ambito(b)
    with open(salida / "TAB-PE-E030-AnexoII_control_ambito.txt", "w", encoding="utf-8") as fo:
        fo.write("T1:\n" + "\n".join(ea) + "\n\nT2:\n" + "\n".join(eb) + "\n")
    print(f"T1={len(a)} T2={len(b)} filas={len(filas)} duplicados_T1={len(dup)} celdas_discrepantes={len(difs)}")
    print("transcripciones:", dict(Counter(f["transcripciones"] for f in filas)))
    print("zona:", dict(Counter(f["zona"] for f in filas)))
    print(f"control ámbito: errores T1={len(ea)} T2={len(eb)}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
