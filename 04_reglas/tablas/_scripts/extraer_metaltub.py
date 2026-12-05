"""Tubería estructural cuadrada y rectangular de la ficha técnica Acesco Metaltub (No. 16, agosto 2023).

Doble transcripción de la capa de texto (el PDF es digital):
  T1 = PyMuPDF  page.get_text("words")
  T2 = pdfplumber page.extract_words()
En las dos, cada peso se asigna a su columna de espesor por la x del encabezado (1,5 ... 10,0) y a su referencia por
la y del rótulo (p. ej. "60 x 40"). En las referencias con dos renglones, el de arriba (amarillo en la ficha) es
"Estructural Galvanizado" y el de abajo "Estructural Negro"; en las de un renglón solo hay negro. Lo que no coincide
entre T1 y T2 se escribe en TAB-ACESCO-Metaltub_discrepancias.csv y se resuelve mirando la imagen
(04_reglas/tablas/revision/Acesco_Metaltub_p3.png y _p4.png).

Propiedades geométricas: la ficha solo trae pesos. A, I, S, Z y r se CALCULAN aquí (motor/correas.py, función
propiedades) con el espesor nominal de la ficha y esquinas redondeadas de radio exterior 2t e interior t (convención
del Manual AISC para HSS; ASTM A500 solo limita el radio exterior a 3t: es un SUPUESTO). El espesor de diseño
(p. ej. 0,93 t) lo aplica motor/correas.py según el pasaje del Título F / E.090, no este CSV. Como control, el peso
calculado con 7850 kg/m³ se compara con el peso de la ficha.

Uso: python -I -X utf8 04_reglas/tablas/_scripts/extraer_metaltub.py
"""
import csv
import re
import sys
from pathlib import Path

import fitz
import pdfplumber

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "motor"))
import correas  # noqa: E402

PDF = RAIZ / "02_corpus" / "_catalogos" / "Acesco_ficha-tecnica-metaltub.pdf"
SALIDA = RAIZ / "04_reglas" / "tablas"
ESPESORES = ("1,5", "2,0", "2,5", "3,0", "4,0", "5,0", "6,0", "7,0", "8,0", "9,0", "10,0")
PAGINAS = {3: "cuadrada", 4: "rectangular"}          # página (1-based) → tabla
PESO = re.compile(r"^\d{1,3},\d\d\*?$")
REF = re.compile(r"^(\d{2,3}) x (\d{2,3})$")


def _lineas(palabras):
    """Agrupa palabras (x0, y0, x1, y1, texto) en renglones por su y central (tolerancia 2 pt)."""
    out = []
    for w in sorted(palabras, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= 2:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return out


def _tabla(palabras, tabla):
    lineas = _lineas(palabras)
    # tabla cuadrada: está en la mitad baja de la página 3 (la redonda arriba usa el mismo encabezado)
    if tabla == "cuadrada":
        corte = next(y for y, ws in lineas if "CUADRADA" in " ".join(w[4] for w in ws))
        lineas = [l for l in lineas if l[0] > corte]
    enc = next(ws for y, ws in lineas if sum(w[4] in ESPESORES for w in ws) == len(ESPESORES))
    cols = {w[4]: (w[0] + w[2]) / 2 for w in enc if w[4] in ESPESORES}
    paso = (cols["10,0"] - cols["1,5"]) / 10
    refs = []
    for y, ws in lineas:
        izq = " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]) if w[2] < cols["1,5"] - paso / 2)
        m = REF.match(izq.strip())
        if m:
            refs.append((y, int(m.group(1)), int(m.group(2))))
    filas = {}
    for y, ws in lineas:
        for w in ws:
            x = (w[0] + w[2]) / 2
            if not PESO.match(w[4]) or x > cols["10,0"] + paso / 2:
                continue
            esp = min(cols, key=lambda c: abs(cols[c] - x))
            yr, b, h = min(refs, key=lambda r: abs(r[0] - y))
            acabado = "galvanizado" if y - yr < -3 else "negro"
            clave = (b, h, float(esp.replace(",", ".")), acabado)
            assert clave not in filas, f"celda repetida {clave}"
            filas[clave] = w[4]
    return filas


def t1():
    doc = fitz.open(PDF)
    out = {}
    for pag, tabla in PAGINAS.items():
        ws = [w[:5] for w in doc[pag - 1].get_text("words")]
        out.update({(tabla, *k): v for k, v in _tabla(ws, tabla).items()})
    return out


def t2():
    out = {}
    with pdfplumber.open(PDF) as pdf:
        for pag, tabla in PAGINAS.items():
            ws = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pdf.pages[pag - 1].extract_words()]
            out.update({(tabla, *k): v for k, v in _tabla(ws, tabla).items()})
    return out


def main():
    a, b = t1(), t2()
    discrepancias = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    with open(SALIDA / "TAB-ACESCO-Metaltub_discrepancias.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tabla", "B_mm", "H_mm", "t_mm", "acabado", "T1_pymupdf", "T2_pdfplumber"])
        for k, x, y in discrepancias:
            w.writerow([*k, x, y])
    # una fila por sección (tabla, B, H, t) con el peso negro y el galvanizado
    secciones = sorted({k[:4] for k in a})
    filas = []
    for tabla, B, H, t in secciones:
        neg, gal = a.get((tabla, B, H, t, "negro")), a.get((tabla, B, H, t, "galvanizado"))
        p = correas.propiedades(H, B, t)          # H = lado mayor (alto, flexión fuerte), B = lado menor
        peso_calc = p["A_mm2"] * 7850e-6
        ref = float((neg or gal).rstrip("*").replace(",", "."))
        filas.append({
            "tabla": tabla, "referencia": f"{B} x {H}" if tabla == "cuadrada" else f"{max(B, H)} x {min(B, H)}",
            "H_mm": max(B, H), "B_mm": min(B, H), "t_mm": t,
            "peso_negro_kg_m": (neg or "").rstrip("*").replace(",", "."),
            "peso_galvanizado_kg_m": (gal or "").rstrip("*").replace(",", "."),
            "bajo_pedido": "si" if "*" in (neg or "") + (gal or "") else "no",
            **{k: f"{v:.6g}" for k, v in p.items()},
            "peso_calculado_kg_m": f"{peso_calc:.3f}", "dif_peso_pct": f"{100 * (peso_calc / ref - 1):.2f}",
            "revision": "pendiente", "revisado_por": "",
        })
    with open(SALIDA / "TAB-ACESCO-Metaltub.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    print(f"T1 {len(a)} celdas, T2 {len(b)} celdas, discrepancias {len(discrepancias)}; {len(filas)} secciones")
    for k, x, y in discrepancias:
        print("  DISCREPANCIA", k, x, y)
    peor = max(filas, key=lambda r: abs(float(r["dif_peso_pct"])))
    print(f"peso calculado vs ficha: máx. diferencia {peor['dif_peso_pct']} % en {peor['referencia']} x {peor['t_mm']}")


if __name__ == "__main__":
    main()
