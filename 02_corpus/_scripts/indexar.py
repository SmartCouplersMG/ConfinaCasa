"""Construye 02_corpus/indice.sqlite (SQLite FTS5) con los fragmentos y las notas-tema.
Uso:   python -I -X utf8 02_corpus/_scripts/indexar.py
Buscar: python -I -X utf8 02_corpus/_scripts/indexar.py --buscar "densidad de muros" [--pais PE]
"""
import json, re, sqlite3, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DB = RAIZ / "02_corpus" / "indice.sqlite"
NOTAS = RAIZ / "03_diseno" / "notas"


def notas():
    """Notas-tema: Markdown con frontmatter YAML (id, titulo, jurisdiccion)."""
    import yaml
    for f in sorted(NOTAS.glob("NOTA-*.md")) if NOTAS.exists() else []:
        s = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", s, re.S)
        meta, cuerpo = (yaml.safe_load(m.group(1)), m.group(2)) if m else ({}, s)
        yield {"id": meta.get("id", f.stem), "doc_id": "NOTA", "jurisdiccion": meta.get("jurisdiccion", "PE+CO"),
               "paginas": [], "numeral": None, "titulo": meta.get("titulo", f.stem), "texto": cuerpo,
               "publicar_texto": "si", "estado": meta.get("estado", "borrador"), "tipo": "nota"}


def construir():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE docs(id TEXT PRIMARY KEY, tipo TEXT, doc_id TEXT, jurisdiccion TEXT, paginas TEXT, "
                "numeral TEXT, titulo TEXT, publicar_texto TEXT, estado TEXT, texto TEXT)")
    con.execute("CREATE VIRTUAL TABLE fts USING fts5(id UNINDEXED, titulo, texto, tokenize='unicode61 remove_diacritics 2')")
    n = {"fragmento": 0, "nota": 0}
    filas = []
    for f in sorted((RAIZ / "02_corpus" / "fragmentos").glob("*.jsonl")):
        for l in open(f, encoding="utf-8"):
            x = json.loads(l); x["tipo"] = "fragmento"; filas.append(x)
    filas += list(notas())
    for x in filas:
        con.execute("INSERT INTO docs VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (x["id"], x["tipo"], x["doc_id"], x["jurisdiccion"], json.dumps(x["paginas"]), x["numeral"],
                     x["titulo"], x["publicar_texto"], x["estado"], x["texto"]))
        con.execute("INSERT INTO fts VALUES (?,?,?)", (x["id"], x["titulo"], x["texto"]))
        n[x["tipo"]] += 1
    con.commit()
    print(f"indice.sqlite: {n['fragmento']} fragmentos + {n['nota']} notas")


VACIAS = {"que", "como", "una", "uno", "los", "las", "del", "para", "con", "por", "mis", "sus", "esta", "este", "hay",
          "cual", "cuando", "donde", "puedo", "debo", "tengo", "quiero", "casa", "mas", "muy", "sin", "son", "ser"}


def _sin_tildes(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def expandir(q, pais=None):
    """Esquema §8 paso 2: agrega a la consulta los términos técnicos/normativos del glosario
    (03_diseno/glosario/glosario.csv) cuando la pregunta usa un término del propietario."""
    import csv
    g = RAIZ / "03_diseno" / "glosario" / "glosario.csv"
    extra = []
    if g.exists():
        qn = f" {' '.join(re.findall(r'[a-z0-9]+', _sin_tildes(q)))} "
        for r in csv.DictReader(open(g, encoding="utf-8")):
            if pais and r["pais"] not in (pais, "PE+CO"):
                continue
            for alt in r["termino_usuario"].split("/"):    # "teja / techo de lámina" = dos términos
                t = " ".join(re.findall(r"[a-z0-9]+", _sin_tildes(alt)))
                if t and f" {t} " in qn:
                    extra.append(r["termino_norma"])      # solo el término de la norma (mejor que añadir el técnico)
                    break
    return q + " " + " ".join(extra)


def buscar(q, pais=None, k=5, glosario=True):
    con = sqlite3.connect(DB)
    if glosario:
        q = expandir(q, pais)
    palabras = [w for w in dict.fromkeys(re.findall(r"\w{3,}", _sin_tildes(q))) if w not in VACIAS]
    terminos = " OR ".join(f'"{w}"' for w in palabras)       # cualquier término, orden bm25
    sql = ("SELECT d.id, d.tipo, d.jurisdiccion, d.paginas, d.titulo, bm25(fts, 0, 5, 1) FROM fts JOIN docs d ON d.id = fts.id "
           "WHERE fts MATCH ? " + ("AND d.jurisdiccion IN (?, 'INT', 'PE+CO') " if pais else "") + "{capa} ORDER BY bm25(fts, 0, 5, 1) LIMIT ?")
    args = [terminos] + ([pais] if pais else []) + [k * 4]   # más candidatos para reordenar (medido en 03_diseno/evaluacion/)
    # bm25: el título pesa 5 veces el texto (notas largas tapaban a las cortas; medido en 03_diseno/evaluacion/)
    # capas: primero notas-tema y normas, después el resto (cartillas, tesis…), medido en 03_diseno/evaluacion/
    primero = con.execute(sql.format(capa="AND (d.tipo = 'nota' OR d.doc_id IN " + NORMAS_SQL + ")"), args).fetchall()
    primero = sorted(primero, key=lambda r: r[5] * (1.6 if r[1] == 'nota' else 1))   # notas 1,6×: los artículos largos (E.050) las tapaban
    ids = {r[0] for r in primero}
    resto = [r for r in con.execute(sql.format(capa=""), args).fetchall() if r[0] not in ids]
    filas = []
    for r in primero + resto:            # texto modificado: el que lo modifica va antes (03_diseno/COTEJO_NSR10_E.md)
        nuevo = MODIFICADO_POR.get(r[0])
        if nuevo and nuevo not in {f[0] for f in filas}:
            filas.append(con.execute("SELECT id, tipo, jurisdiccion, paginas, titulo, ? FROM docs WHERE id = ?",
                                     (r[5], nuevo)).fetchone())
        if r[0] not in {f[0] for f in filas}:
            filas.append(r)
    return filas[:k]


# E.1.1.1.1 original ("máximo 15 viviendas y menos de 3000 m2") fue modificado por el D.945/2017 ("máximo 5 … 2000 m2")
MODIFICADO_POR = {"NSR10-TituloE#E.1.1": "Decreto-945-2017#p34"}


NORMAS_SQL = "('E070-2006','E030-2026','NSR10-TituloE','NSR10-TituloA','Decreto-945-2017','Ley-400-1997','E020-2006','E050-2018','E060-2009')"


if __name__ == "__main__":
    if "--buscar" in sys.argv:
        q = sys.argv[sys.argv.index("--buscar") + 1]
        pais = sys.argv[sys.argv.index("--pais") + 1] if "--pais" in sys.argv else None
        if "--sin-glosario" not in sys.argv:
            print("consulta expandida:", expandir(q, pais))
        for r in buscar(q, pais, glosario="--sin-glosario" not in sys.argv):
            print(f"{r[5]:7.2f}  {r[1]:9} {r[2]:5} {r[0]:40} p{r[3]}  {r[4][:60]}")
    else:
        construir()
