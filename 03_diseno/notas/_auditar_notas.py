"""Audita las notas-tema: estructura, enlaces y licencias.
- frontmatter con los campos del formato y las 10 secciones de §3.8;
- todo pasaje citado existe y está aprobado; toda regla existe; todo fragmento existe; notas relacionadas existen;
- cada id de pasaje/fragmento/regla mencionado en el cuerpo está también en el frontmatter (y viceversa);
- licencias: ningún trozo de 8 palabras seguidas copiado de un documento con publicar_texto "no"/"por_confirmar".
Uso: python -I -X utf8 03_diseno/notas/_auditar_notas.py   (código 1 si hay errores)
"""
import json, re, sys, unicodedata
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parents[2]
SECCIONES = ["Para qué sirve", "Cómo se usa", "Fórmulas y métodos clave", "Entradas necesarias",
             "Límites de aplicabilidad", "Explicación para el propietario", "Errores comunes",
             "Cuándo consultar a un ingeniero", "Conflictos entre fuentes", "Reglas, pasajes y fichas enlazadas"]


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c)))


def main():
    pasajes = {}
    for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]:
            pasajes[p["pasaje_id"]] = p["estado"]
    reglas = {yaml.safe_load(open(f, encoding="utf-8"))["id"] for f in (RAIZ / "04_reglas").glob("[A-Z][A-Z]/R-*.yaml")}
    inv = {d["doc_id"]: d["permisos"]["publicar_texto"] for d in
           yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]}
    frags, gramas_restringidos, gramas_publicables = {}, {}, set()
    for f in (RAIZ / "02_corpus" / "fragmentos").glob("*.jsonl"):
        for l in open(f, encoding="utf-8"):
            x = json.loads(l); frags[x["id"]] = x
            w = norm(x["texto"])
            g = (" ".join(w[i:i + 8]) for i in range(len(w) - 7))
            if inv.get(x["doc_id"]) in ("no", "por_confirmar"):
                for k in g:
                    gramas_restringidos.setdefault(k, x["id"])
            else:
                gramas_publicables.update(g)
    # una frase que también está en una fuente publicable (p. ej. texto de la norma citado por una cartilla) no es copia
    gramas_restringidos = {k: v for k, v in gramas_restringidos.items() if k not in gramas_publicables}
    notas = sorted((RAIZ / "03_diseno" / "notas").glob("NOTA-*.md"))
    ids_notas = {f.stem for f in notas}
    total = 0
    for f in notas:
        err = []
        s = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", s, re.S)
        if not m:
            print(f"✗ {f.name}: sin frontmatter"); total += 1; continue
        meta, cuerpo = yaml.safe_load(m.group(1)), m.group(2)
        for k in ("id", "titulo", "jurisdiccion", "estado", "reglas", "pasajes", "fragmentos", "notas_relacionadas"):
            if k not in meta:
                err.append(f"falta campo {k}")
        if meta.get("id") != f.stem:
            err.append(f"id {meta.get('id')} ≠ nombre de archivo")
        titulos = re.findall(r"^## (\d+)\. (.+)$", cuerpo, re.M)
        for i, sec in enumerate(SECCIONES, 1):
            if not any(int(n) == i and sec.lower() in t.lower() for n, t in titulos):
                err.append(f"falta sección {i}. {sec}")
        for p in meta.get("pasajes") or []:
            if p not in pasajes:
                err.append(f"pasaje inexistente: {p}")
            elif pasajes[p] != "aprobado":
                err.append(f"pasaje no aprobado: {p}")
        for r in meta.get("reglas") or []:
            if r not in reglas:
                err.append(f"regla inexistente: {r}")
        for fr in meta.get("fragmentos") or []:
            if fr not in frags:
                err.append(f"fragmento inexistente: {fr}")
        for n in meta.get("notas_relacionadas") or []:
            if n not in ids_notas:
                err.append(f"nota relacionada aún no existe: {n}")
        # ids mencionados en el cuerpo que no están en el frontmatter
        for fr in set(re.findall(r"`?([A-Za-z0-9.\-]+#[A-Za-z0-9.\-~]+)`?", cuerpo)):
            if fr in frags and fr not in (meta.get("fragmentos") or []) and fr not in (meta.get("pasajes") or []):
                err.append(f"fragmento citado en el texto pero no en el frontmatter: {fr}")
            if fr not in frags and fr not in pasajes:
                err.append(f"id citado en el texto que no existe: {fr}")
        w = norm(cuerpo)
        copias = {gramas_restringidos[" ".join(w[i:i + 8])] for i in range(len(w) - 7) if " ".join(w[i:i + 8]) in gramas_restringidos}
        for c in sorted(copias):
            err.append(f"posible copia literal de fuente con licencia restringida: {c}")
        palabras = len(cuerpo.split())
        print(("✓ " if not err else "✗ ") + f"{f.name} ({palabras} palabras, {len(meta.get('fragmentos') or [])} fragmentos, "
              f"{len(meta.get('pasajes') or [])} pasajes)")
        for e in err:
            print("    -", e)
        total += len(err)
    print(f"--- {len(notas)} notas, {total} problemas")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
