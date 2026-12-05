"""Informe en Markdown escrito por plantilla desde la salida del motor. Ningún texto sale de un modelo de IA.
Mismos datos y mismo motor, mismo informe: lleva la huella de ambos y no lleva fecha de generación.

Uso: python -I -X utf8 motor/informe.py proyecto.json informe.md        # exige proyecto confirmado
     python -I -X utf8 motor/informe.py                                 # autoprueba
"""
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proyecto as P
import requisitos_co

RAIZ = Path(__file__).resolve().parent.parent
GLOBAL = {
    "con_hallazgos": "CON HALLAZGOS: lo revisado muestra incumplimientos.",
    "verificacion_incompleta": "VERIFICACIÓN INCOMPLETA: faltan datos o chequeos; no se puede concluir.",
    "sin_hallazgos_en_lo_automatico": "SIN HALLAZGOS EN LO AUTOMÁTICO. No significa que la vivienda cumpla ni que esté "
                                      "diseñada: revise lo que no se comprobó.",
    "requiere_ingeniero": "REQUIERE UN INGENIERO: una respuesta impide cerrar la revisión con este método.",
    "sin_hallazgos_en_lo_revisado": "SIN HALLAZGOS EN LO REVISADO. Es un pre-chequeo; no dice que la vivienda cumpla.",
    "no_concluyente": "NO CONCLUYENTE: sin hallazgos, pero algo no se pudo demostrar.",
    "no_evaluable": "NO EVALUABLE: falta un dato o una aprobación para evaluar la regla principal.",
    "fuera_de_alcance": "FUERA DE ALCANCE: esta vivienda no se puede revisar con este método.",
}
SECCIONES = (("bloquea", "Impide usar el Título E"), ("hallazgo", "Hallazgos"), ("deriva", "Obliga a consultar un ingeniero"),
             ("falta_dato", "Falta información"),
             ("sin_liberar", "Chequeos sin liberar"), ("cumple_parcial", "Pasa solo en lo comprobado"),
             ("ingeniero", "Lo define un ingeniero"), ("especificado", "Mínimos que la vivienda debe cumplir en obra y planos"),
             ("cumple", "Pasa"), ("declarado", "Declarado por el propietario"), ("no_aplica", "No aplica"))


def version_motor():
    """Huella del código del motor, reglas, pasajes, tablas y casos: cambia si cambia cualquiera."""
    h = hashlib.sha256()
    rutas = sorted([*(RAIZ / "motor").glob("*.py"), *(RAIZ / "04_reglas").rglob("*.yaml"), *(RAIZ / "04_reglas").rglob("*.csv"),
                    RAIZ / "02_corpus" / "inventario.yaml"])
    for r in rutas:
        h.update(r.relative_to(RAIZ).as_posix().encode())
        h.update(r.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def _celda(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def generar(p, res):
    o = [f"# Informe de revisión — {'Colombia (NSR-10 Título E)' if res['pais'] == 'CO' else 'Perú (pre-chequeo E.070 / E.030)'}", "",
         f"**{GLOBAL[res['estado_global']]}**", "", res["nota"], "",
         f"Datos confirmados por {_celda(p['confirmado']['por'])} el {_celda(p['confirmado']['fecha'])} · huella de datos "
         f"`{P.huella(p)[:12]}` · versión del motor `{version_motor()[:12]}`"]
    if res.get("piezas_sin_liberar"):
        o += ["", f"**Aviso: piezas del cálculo sin liberar ({', '.join(res['piezas_sin_liberar'])}).** Sus casos de prueba "
                  "no están aprobados; el resultado es preliminar."]
    for s in p.get("supuestos") or []:
        o.append(f"- Supuesto declarado: {_celda(s)}")
    if "requisitos" in res:
        c = Counter(x["estado"] for x in res["requisitos"])
        o += ["", f"**De {len(res['requisitos'])} requisitos, la app no comprueba completos {sum(c[k] for k in ('cumple_parcial', 'especificado', 'ingeniero', 'declarado', 'falta_dato', 'sin_liberar', 'deriva'))}:** "
                  f"{c['cumple_parcial']} revisados en parte, {c['especificado']} solo especificados, {c['ingeniero']} del ingeniero, "
                  f"{c['declarado']} declarados por el propietario, {c['falta_dato']} sin datos, {c['sin_liberar']} sin liberar y "
                  f"{c['deriva']} derivados."]
    r = res["regla"]
    o += ["", "## Regla principal", "",
          f"Estado: `{r['estado']}`" + (f" — {_celda(r['motivo'])}" if r.get("motivo") else "")]
    if r.get("falla"):
        o.append(f"No alcanza en: {', '.join(r['falla'])}.")
    if r.get("detalle"):
        o += ["", "| Nivel y dirección | Valores |", "|---|---|"]
        for k, v in r["detalle"].items():
            txt = f"{float(v[0]):.2f} m de {float(v[1]):.2f} m requeridos" if len(v) == 3 else f"{float(v[0]):.4f} de densidad"
            if len(v) != 3 and r.get("requerido"):
                txt += f" (mínimo {float(r['requerido']):.4f})"
            o.append(f"| {k} | {txt} |")
    o += [f"- Advertencia: {_celda(a)}" for a in r.get("advertencias", [])]

    o += ["", "## Chequeos ejecutados", "", "| Chequeo | Dónde | Resultado | Detalle | Fuente |", "|---|---|---|---|---|"]
    for c in res["chequeos"]:
        detalle = c.get("detalle") or ""
        if not detalle and isinstance(c.get("valor"), (int, float, Fraction)) and isinstance(c.get("limite"), (int, float, Fraction)):
            detalle = f"{float(c['valor']):.3f} (límite {float(c['limite']):.3f})"
        marca = " (PRELIMINAR, sin liberar)" if c.get("sin_liberar") else ""
        o.append(f"| {_celda(c.get('criterio', c['metodo']))} | {_celda(c['ambito'])} | {c['estado']}{marca} | {_celda(detalle)} | "
                 f"{_celda(', '.join(c.get('pasajes', [])))} |")
    supuestos = sorted({s for c in res["chequeos"] for s in c.get("supuestos", [])})
    if supuestos:
        o += ["", "## Supuestos de los chequeos", ""] + [f"- {_celda(s)}" for s in supuestos]
    avisos = sorted({a for c in res["chequeos"] for a in c.get("avisos", [])} | set(res.get("avisos_conversion", [])))
    if avisos:
        o += ["", "## Avisos", ""] + [f"- {_celda(a)}" for a in avisos]

    if "requisitos" in res:
        por_id = {x["id"]: x for x in requisitos_co.catalogo()}
        cuenta = Counter(x["estado"] for x in res["requisitos"])
        o += ["", f"## Estado de los {len(res['requisitos'])} requisitos", "", "| Estado | Cantidad |", "|---|---|"]
        o += [f"| {t} | {cuenta[k]} |" for k, t in SECCIONES if cuenta[k]]
        for k, titulo in SECCIONES:
            filas = [x for x in res["requisitos"] if x["estado"] == k]
            if not filas:
                continue
            o += ["", f"### {titulo}", ""]
            for x in filas:
                extra = x["motivo"] or (por_id[x["id"]]["texto"] if k in ("especificado", "ingeniero") else "")
                o.append(f"- **{x['id']}** · {_celda(x['numeral'])}" + (f": {_celda(extra)}" if extra else ""))
    else:
        o += ["", "## No evaluado", ""] + [f"- {_celda(x['metodo'])}: {_celda(x['motivo'])}" for x in res["no_evaluados"]]
    return "\n".join(o) + "\n"


def de_proyecto(p):
    return generar(p, P.evaluar(p))                    # P.evaluar exige proyecto confirmado e íntegro


def _autoprueba():
    p = P.confirmar(P.ejemplo(), "prueba", "2026-11-30")
    s = de_proyecto(p)
    assert s == de_proyecto(p) and "huella de datos" in s and "81 requisitos" in s and P.huella(p)[:12] in s
    assert "su casa cumple" not in s.lower()
    try:
        de_proyecto(P.ejemplo()); raise AssertionError("debió fallar")
    except ValueError:
        pass
    q = P.ejemplo(); q["pais"] = "PE"; q["ubicacion"] = {"departamento": "JUNÍN", "provincia": "HUANCAYO", "distrito": "HUANCAYO"}
    q["perfil_suelo"] = "S1"; del q["tipo_cubierta"]
    s = de_proyecto(P.confirmar(q, "prueba", "2026-11-30"))
    assert "Perú (pre-chequeo" in s and "No evaluado" in s and "NSR" not in s.split("## Chequeos")[1]
    print("autoprueba de informe: OK")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        _autoprueba()
    else:
        p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        Path(sys.argv[2]).write_text(de_proyecto(p), encoding="utf-8")
        print("escrito", sys.argv[2])
