"""Genera 03_diseno/grafo/corpus_3d.html: grafo 3D del corpus leído del disco.
Nodos: documentos, fragmentos, pasajes, reglas, tablas decisorias, filas aprobadas, pruebas y notas-tema.
Por licencias, solo se incrusta texto de documentos con publicar_texto = "si".
Uso: python -I -X utf8 03_diseno/grafo/construir_grafo.py
"""
import csv, json, re
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "corpus_3d.html"
# pasaje → fragmento que lo contiene (doc + numeral)
PASAJE_FRAG = {"E070-2006#19.2b": "E070-2006#19.2", "E070-2006#19.2a": "E070-2006#19.2", "E070-2006#17": "E070-2006#17",
               "E070-2006#3.13": "E070-2006#3.13", "E030-2026#Tabla1": "E030-2026#11.2", "E030-2026#Tabla2": "E030-2026#14.6",
               "E030-2026#Tabla4": "E030-2026#17", "E030-2026#Tabla7": "E030-2026#19.1",
               "NSR10-TituloE#E.3.6.4": "NSR10-TituloE#E.3.6", "NSR10-TituloE#E.3.6.5": "NSR10-TituloE#E.3.6",
               "NSR10-TituloE#Tabla-E.3.6-1": "NSR10-TituloE#E.3.6", "NSR10-TituloA#A.2.2.3": "NSR10-TituloA#A.2.2"}
TABLAS = {"TAB-PE-E030-AnexoII": ("E030-2026", "R-PE-E070-19.2b"), "TAB-CO-A4": ("NSR10-TituloA", "R-CO-NSR10-E.3.6.4")}


def main():
    nodos, enlaces = {}, []
    def nodo(i, tipo, nombre, **kw):
        nodos[i] = {"id": i, "tipo": tipo, "nombre": nombre, **kw}
    def enlace(a, b, rel):
        if a in nodos and b in nodos:
            enlaces.append({"source": a, "target": b, "rel": rel})

    inv = yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]
    permiso = {}
    for d in inv:
        permiso[d["doc_id"]] = d["permisos"]["publicar_texto"]
        nodo(d["doc_id"], "documento", d["titulo"][:80], pais=d["jurisdiccion"], estado=d["estado_version"],
             detalle=f"{d['tipo']} · {d['procesamiento']} · texto: {d['permisos']['publicar_texto']}")
    for f in sorted((RAIZ / "02_corpus" / "fragmentos").glob("*.jsonl")):
        for l in open(f, encoding="utf-8"):
            x = json.loads(l)
            txt = x["texto"][:600] if permiso.get(x["doc_id"]) == "si" else "(texto no publicable por licencia)"
            nodo(x["id"], "fragmento", x["titulo"][:60], pais=x["jurisdiccion"], estado=x["estado"],
                 detalle=f"págs. {x['paginas']}", texto=txt)
            enlace(x["id"], x["doc_id"], "parte de")
    for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]:
            nodo("P:" + p["pasaje_id"], "pasaje", p["numeral"], pais=p["doc_id"][:3], estado=p["estado"],
                 detalle=f"{p['doc_id']} · pág. PDF {p['fuente_trabajo']['pagina_pdf']}", texto=p["texto"][:600])
            enlace("P:" + p["pasaje_id"], p["doc_id"], "cita")
            if p["pasaje_id"] in PASAJE_FRAG:
                enlace("P:" + p["pasaje_id"], PASAJE_FRAG[p["pasaje_id"]], "está en")
    for f in (RAIZ / "04_reglas").glob("[A-Z][A-Z]/R-*.yaml"):
        r = yaml.safe_load(open(f, encoding="utf-8"))
        nodo(r["id"], "regla", r["titulo"], pais=r["jurisdiccion"], estado=r["revision"]["estado"],
             detalle=f"fuente {r['fuente']['numeral']} · {len(r.get('pruebas_independientes') or [])} pruebas")
        for p in r.get("evidencias", []):
            enlace(r["id"], "P:" + p, "evidencia")
    for t, (doc, regla) in TABLAS.items():
        filas = list(csv.DictReader(open(RAIZ / "04_reglas" / "tablas" / f"{t}.csv", encoding="utf-8")))
        nodo(t, "tabla", t, pais=t.split("-")[1], estado=f"{sum(x['estado'] == 'aprobada' for x in filas)} filas aprobadas",
             detalle=f"{len(filas)} filas, doble transcripción")
        enlace(t, doc, "transcrita de"); enlace(regla, t, "usa")
    for a in csv.DictReader(open(RAIZ / "04_reglas" / "tablas" / "aprobaciones.csv", encoding="utf-8")):
        i = f"{a['tabla']}:{a['clave']}"
        nodo(i, "fila aprobada", a["clave"].split("|")[-1].title(), pais=a["tabla"].split("-")[1], estado="aprobada",
             detalle=a["nota"])
        enlace(i, a["tabla"], "fila de")
    for f, regla in (("TC-PE-19.2b.yaml", "R-PE-E070-19.2b"), ("TC-CO-E.3.6.4.yaml", "R-CO-NSR10-E.3.6.4")):
        for c in yaml.safe_load(open(RAIZ / "04_reglas" / "pruebas" / f, encoding="utf-8"))["pruebas"]:
            nodo(c["id"], "prueba", c["id"].split("-", 3)[-1], pais=regla[2:4], estado=c["salida_esperada"],
                 detalle=c["intencion"])
            enlace(c["id"], regla, "prueba")
    for f in sorted((RAIZ / "03_diseno" / "notas").glob("NOTA-*.md")):
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", f.read_text(encoding="utf-8"), re.S)
        meta = yaml.safe_load(m.group(1))
        nodo(meta["id"], "nota", meta["titulo"], pais=meta.get("jurisdiccion"), estado=meta.get("estado"),
             detalle=f"{len(m.group(2).split())} palabras", texto=m.group(2)[:800])
    for f in sorted((RAIZ / "03_diseno" / "notas").glob("NOTA-*.md")):
        meta = yaml.safe_load(re.match(r"^---\n(.*?)\n---", f.read_text(encoding="utf-8"), re.S).group(1))
        for k, rel in (("reglas", "explica"), ("pasajes", "cita"), ("fragmentos", "usa"), ("notas_relacionadas", "enlaza")):
            for x in meta.get(k) or []:
                enlace(meta["id"], ("P:" + x) if k == "pasajes" else x, rel)

    grado = {}
    for e in enlaces:
        for k in ("source", "target"):
            grado[e[k]] = grado.get(e[k], 0) + 1
    usados = {e["target"] for e in enlaces if e["rel"] in ("usa", "está en")} | {e["source"] for e in enlaces if e["rel"] == "está en"}
    for n in nodos.values():
        n["grado"] = grado.get(n["id"], 0)
        n["usado"] = n["tipo"] != "fragmento" or n["id"] in usados
    sueltos = sorted(n["id"] for n in nodos.values() if n["tipo"] in ("nota", "pasaje", "regla", "tabla") and n["grado"] <= 1)
    stats = {t: sum(n["tipo"] == t for n in nodos.values()) for t in
             ("documento", "fragmento", "pasaje", "regla", "tabla", "fila aprobada", "prueba", "nota")}
    stats["fragmentos enlazados"] = sum(1 for n in nodos.values() if n["tipo"] == "fragmento" and n["usado"])
    datos = json.dumps({"nodes": list(nodos.values()), "links": enlaces, "stats": stats, "sueltos": sueltos}, ensure_ascii=False)
    OUT.write_text(PLANTILLA.replace("__DATOS__", datos), encoding="utf-8")
    print(f"{OUT.name}: {len(nodos)} nodos, {len(enlaces)} enlaces | {stats} | sueltos: {sueltos}")


PLANTILLA = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Corpus ConstruThon 3D</title>
<style>
:root{--bg:#0f1115;--panel:#181b22;--txt:#e6e6e6;--mut:#9aa0aa;--line:#2a2f3a}
body{margin:0;background:var(--bg);color:var(--txt);font:14px system-ui,sans-serif;overflow:hidden}
#g{position:absolute;inset:0}
#barra{position:absolute;top:10px;left:10px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;max-width:340px}
#barra h1{font-size:15px;margin:0 0 6px}
#barra label{display:flex;gap:6px;align-items:center;margin:2px 0;cursor:pointer}
.sw{width:10px;height:10px;border-radius:50%;display:inline-block}
#info{position:absolute;top:10px;right:10px;width:360px;max-height:85vh;overflow:auto;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px;display:none}
#info pre{white-space:pre-wrap;font-size:12px;color:var(--mut);margin:6px 0 0}
small{color:var(--mut)}
#buscar{width:100%;box-sizing:border-box;margin:6px 0;padding:5px;background:#0d0f13;color:var(--txt);border:1px solid var(--line);border-radius:4px}
@media (max-width:700px){#barra{max-width:calc(100vw - 32px)}#info{left:10px;right:10px;width:auto;top:auto;bottom:10px;max-height:45vh}}
</style></head><body>
<div id="g"></div>
<div id="barra"><h1>Corpus ConstruThon 2026</h1><div id="stats"></div>
<input id="buscar" placeholder="Buscar nodo (id o nombre)…"><div id="tipos"></div>
<label><input type="checkbox" id="todos"> Mostrar fragmentos no enlazados</label>
<small>Clic en un nodo para ver su detalle. Arrastra para girar, rueda para acercar.</small><div id="sueltos"></div></div>
<div id="info"></div>
<script src="https://cdn.jsdelivr.net/npm/3d-force-graph@1.73.3/dist/3d-force-graph.min.js"></script>
<script>
const D = __DATOS__;
const COL = {"documento":"#8ab4f8","fragmento":"#5f6368","pasaje":"#fbbc04","regla":"#ea4335","tabla":"#34a853",
             "fila aprobada":"#81c995","prueba":"#c58af9","nota":"#ff8bcb"};
const activos = new Set(Object.keys(COL));
let verTodos = false, foco = null;
document.getElementById("stats").innerHTML = Object.entries(D.stats).map(([k,v])=>`<small>${k}: <b>${v}</b></small>`).join(" · ");
document.getElementById("tipos").innerHTML = Object.keys(COL).map(t=>`<label><input type="checkbox" checked data-t="${t}"><span class="sw" style="background:${COL[t]}"></span>${t}</label>`).join("");
document.getElementById("sueltos").innerHTML = D.sueltos.length ? `<small>Sin enlaces (${D.sueltos.length}): ${D.sueltos.join(", ")}</small>` : "<small>Ningún nodo clave suelto.</small>";
function datos(){
  const ok = n => activos.has(n.tipo) && (verTodos || n.usado);
  const nodes = D.nodes.filter(ok), ids = new Set(nodes.map(n=>n.id));
  return {nodes, links: D.links.filter(l=>ids.has(l.source.id||l.source) && ids.has(l.target.id||l.target))};
}
const G = ForceGraph3D()(document.getElementById("g")).backgroundColor("#0f1115")
  .nodeLabel(n=>`${n.tipo}: ${n.id}<br>${n.nombre||""}`).nodeColor(n=>foco && n.id!==foco ? COL[n.tipo]+"55" : COL[n.tipo])
  .nodeVal(n=>n.tipo==="fragmento"?1:Math.max(3,n.grado)).linkColor(()=>"#3a4150").linkOpacity(0.5)
  .linkDirectionalParticles(l=>l.rel==="evidencia"||l.rel==="explica"?2:0)
  .onNodeClick(n=>{foco=n.id;G.nodeColor(G.nodeColor());const i=document.getElementById("info");i.style.display="block";
    const vec=D.links.filter(l=>(l.source.id||l.source)===n.id||(l.target.id||l.target)===n.id).map(l=>{const s=l.source.id||l.source,t=l.target.id||l.target;return s===n.id?`→ ${l.rel} ${t}`:`← ${l.rel} ${s}`});
    i.innerHTML=`<b>${n.id}</b><br><small>${n.tipo} · ${n.pais||""} · ${n.estado||""}</small><p>${n.nombre||""}</p><small>${n.detalle||""}</small><pre>${(n.texto||"").replace(/</g,"&lt;")}</pre><small><b>Enlaces (${vec.length})</b><br>${vec.slice(0,60).join("<br>")}</small>`;
    G.cameraPosition({x:n.x*1.4,y:n.y*1.4,z:n.z*1.4},n,800);})
  .graphData(datos());
document.querySelectorAll("#tipos input").forEach(c=>c.onchange=()=>{c.checked?activos.add(c.dataset.t):activos.delete(c.dataset.t);G.graphData(datos());});
document.getElementById("todos").onchange=e=>{verTodos=e.target.checked;G.graphData(datos());};
document.getElementById("buscar").onkeydown=e=>{if(e.key!=="Enter")return;const q=e.target.value.toLowerCase();
  const n=G.graphData().nodes.find(n=>n.id.toLowerCase().includes(q)||(n.nombre||"").toLowerCase().includes(q));if(n)G.onNodeClick()(n);};
</script></body></html>"""

if __name__ == "__main__":
    main()
