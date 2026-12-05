"""Estado de cada requisito de Colombia (decisiones de Sergio, 30-nov-2026).

Catálogo: 04_reglas/CO/REQUISITOS_CO.csv. Estados:
  cumple · cumple_parcial (pasa lo comprobado; el motivo dice qué no) · hallazgo · falta_dato
  sin_liberar (el chequeo existe pero la puerta no lo libera) · no_aplica
  especificado (mínimo que la app prescribe; no se comprueba en la planta) · declarado (respuesta del propietario)
  ingeniero (lo define un ingeniero) · deriva (la respuesta obliga a un ingeniero antes de usar la revisión)
  bloquea (la respuesta impide usar el Título E)
Preguntas (D1): el propietario responde e["declaraciones"] = {id: "si" | "no" | "no_se"}. Cada respuesta tiene su efecto
(EFECTOS); "no_se" o sin respuesta siempre es falta_dato.
Resultado global (D2): fuera_de_alcance · con_hallazgos · requiere_ingeniero · verificacion_incompleta ·
sin_hallazgos_en_lo_automatico. Este último NUNCA significa que la casa cumple: lo especificado, lo del ingeniero, lo
declarado y lo comprobado en parte se listan y se cuentan siempre.

Uso: python -I -X utf8 motor/requisitos_co.py          # autoprueba
"""
import csv
from collections import Counter
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Requisitos cuyo chequeo solo mira una parte: si pasa, salen `cumple_parcial` y dicen qué quedó sin comprobar.
PARCIAL = {
    "M5": "culata e inclinación de cubierta (E.3.5.1)",
    "M14": "que los vanos sean pequeños y bien espaciados (sin cifra)",
    "M16": "las vigas y columnas alrededor de cada vano (las columnas se ven en K5; las vigas no)",
    "K5": "sección ≥ 20 000 mm², espesor igual al muro y refuerzo (E.4.3.2, E.4.3.4)",
    "K11": "sección y refuerzo de las vigas, enrase de cubierta; una viga sin muro la diseña el ingeniero",
    "C4": "vigas interrumpidas o en voladizo",
    "C5": "sección, refuerzo y ganchos de la viga intermedia",
    "C6": "acero, estribos, f'c y anclaje de la Tabla E.2.2-1",
    "SC1": "anclaje y remate del sobrecimiento",
    "SC3": "si el ciclópeo corresponde (suelo firme a más de 700 mm)",
    "E6": "torta inferior, refuerzo, Tabla E.5.1-3, cargas admisibles y trabajo de diafragma",
    "M1": "que cada muro tenga vigas de confinamiento arriba y abajo (los anillos se ven en K11, sin sección ni refuerzo)",
    "M8": "que cada muro tenga vigas de confinamiento arriba y abajo (los anillos se ven en K11, sin sección ni refuerzo)",
    "M9": "que las longitudes de muro sean similares en cada dirección (E.3.6.3; sin cifra)",
    "M10": "la ubicación periférica y rigidez torsional (E.3.6.2) y la simetría de planta y módulos (E.1.3.3)",
    "T7": "que la cubierta sea realmente liviana (dato declarado)",
    "K4": "el refuerzo de la columna (E.4.3.4)",
    "C11": "juntas por estudio geotécnico y juntas ya previstas en la cimentación",
}
# Un chequeo cubre varios requisitos: cada falta se atribuye al suyo por su texto. {id: [(método, textos)]}
ATRIBUCION = {
    "C4": [("co_cimentacion_malla", ["E.2.1.4:"])], "C5": [("co_cimentacion_malla", ["E.2.1.5:"])],
    "C6": [("co_cimentacion_medidas", ["E.2.2.1:"])], "SC1": [("co_cimentacion_medidas", ["E.2.2.4:"])],
    "SC3": [("co_cimentacion_medidas", ["E.2.2.4.2:"])],
    "A7": [("co_espesor_altura", ["E.3.5.3:"])], "M4": [("co_espesor_altura", ["E.3.5.3:"])],
    "M5": [("co_espesor_altura", ["E.3.5.1:"])],
    "M14": [("co_aberturas", ["% del área", "en la esquina"])], "M15": [("co_aberturas", [" separados "])],
    "M16": [("co_aberturas", ["menos de la mitad"])],
    "M6": [("co_separacion_columnas_E433", ["supera 35 t"])],
    "K5": [("co_columnas", ["falta columna"])],
    "K6": [("co_separacion_columnas_E433", [""]), ("co_columnas", [" separadas "])],
}


def _atribuye(r, resultados):
    """(estado, motivo) del requisito según las faltas que le tocan. resultados[m] = (estado, motivo[, faltas])."""
    fuentes = ATRIBUCION.get(r["id"], [(r["chequeo"], None)])
    base = resultados.get(r["chequeo"], ("falta_dato", "chequeo sin ejecutar"))
    for metodo, textos in fuentes:
        res = resultados.get(metodo)
        if not res or res[0] != "hallazgo":
            continue
        faltas = res[2] if len(res) > 2 else None
        if textos is None or faltas is None:                       # sin detalle no se puede descartar
            return "hallazgo", ""
        mias = [f for f in faltas if any(t in f for t in textos)]
        if mias:
            return "hallazgo", "; ".join(mias)
    # sin hallazgo propio: manda la peor de las fuentes (si una no corrió, el requisito no está comprobado)
    estados = [(resultados.get(m) or ("falta_dato", "chequeo sin ejecutar")) for m, _ in fuentes]
    for peor in ("falta_dato", "sin_liberar"):
        for e in estados:
            if e[0] == peor:
                return peor, e[1]
    if base[0] == "hallazgo":                                      # el chequeo falló, pero no por este requisito
        return "cumple", ""
    return base[0], base[1]


RESPUESTAS = ("si", "no", "no_se")
# {id: (efecto si responde "si", efecto si responde "no")}; cada efecto = (estado, motivo)
_SIN_CHEQUEO = "la app todavía no lo comprueba: faltan sus datos y su chequeo"
EFECTOS = {
    "A4": (("declarado", ""), ("deriva", "con otro uso o multifamiliar, el Título E puede no aplicar (actas 124, 171 y 193)")),
    "A8": (("declarado", ""), ("deriva", "ampliaciones y reformas no se revisan con este método")),
    "C8": (("deriva", "pendientes fuertes, cortes y contenciones van por el Título H (E.2.2.3)"), ("declarado", "")),
    "SC2": (("especificado", "sobrecimiento de altura constante o escalonado (E.2.2.4.1)"), ("no_aplica", "")),
    "M18": (("hallazgo", "E.3.1.4: se toman como dos muros, cada uno confinado; hay que corregir el plano y volver a revisar"),
            ("declarado", "")),
    "M20": (("deriva", "las adiciones en otro material deben evitarse o aislarse (E.1.3.4.2)"), ("no_aplica", "")),
    "E1": (("declarado", ""), ("bloquea", "sin diafragma no se puede usar el Título E (E.5.1.1)")),
    "E3": (("falta_dato", _SIN_CHEQUEO + " (E.5.1.2 c)"), ("no_aplica", "")),
    "E5": (("falta_dato", _SIN_CHEQUEO + " (Tabla E.5.1-2)"), ("no_aplica", "")),
    "T3": (("especificado", "la cubierta de concreto cumple E.5.1 (E.5.2.3)"), ("no_aplica", "")),
    "T8": (("falta_dato", _SIN_CHEQUEO + " (E.5.4)"), ("no_aplica", "")),
    "J2": (("especificado", "se recomienda junta sísmica (E.1.3.4.3); no es incumplimiento"), ("no_aplica", "")),
}


@lru_cache(maxsize=1)
def catalogo():
    return tuple(csv.DictReader(open(RAIZ / "04_reglas" / "CO" / "REQUISITOS_CO.csv", encoding="utf-8")))


def evaluar(resultados, declaraciones=None, pisos=2, ciclopeo=None):
    """resultados = {metodo: (estado, motivo[, faltas])} con estado cumple | hallazgo | falta_dato | sin_liberar |
    no_aplica. ciclopeo: "dado" (se revisaron sus medidas), "no_aplica" (declarado que no hay) o None (sin datos, D3)."""
    dec = declaraciones or {}
    desconocidas = [k for k, v in dec.items() if k not in EFECTOS or v not in RESPUESTAS]
    if desconocidas:
        raise ValueError(f"declaración no válida en {desconocidas}: solo si, no o no_se a las preguntas del catálogo")
    out = []
    for r in catalogo():
        estado, motivo = r["categoria"], ""
        if r["categoria"] == "chequeo":
            estado, motivo = _atribuye(r, resultados)
            if estado == "cumple" and motivo:                      # p. ej. regla principal "condicionado"
                estado = "cumple_parcial"
            elif estado == "cumple" and r["id"] in PARCIAL:
                estado, motivo = "cumple_parcial", f"no comprobado: {PARCIAL[r['id']]}"
        elif r["categoria"] == "dato":
            if r["id"] == "E1" and pisos == 1:
                estado, motivo = "no_aplica", "un solo piso: no hay entrepiso"
            elif dec.get(r["id"], "no_se") == "no_se":
                estado, motivo = "falta_dato", r["pregunta"]
            else:
                estado, motivo = EFECTOS[r["id"]][0 if dec[r["id"]] == "si" else 1]
        if r["id"] == "SC3" and estado not in ("sin_liberar", "hallazgo"):            # D3: sin datos de ciclópeo no se ha mirado nada
            if ciclopeo == "no_aplica":
                estado, motivo = "no_aplica", "declarado: no hay relleno de concreto ciclópeo"
            elif ciclopeo != "dado":
                estado, motivo = "falta_dato", "faltan las medidas del ciclópeo, o declarar que no hay"
        out.append({"id": r["id"], "tema": r["tema"], "numeral": r["numeral"], "estado": estado, "motivo": motivo})
    # ningún hallazgo se pierde: si las faltas de un chequeo no caen en ningún requisito, caen en todos los suyos
    for metodo, res in resultados.items():
        if res[0] != "hallazgo":
            continue
        suyos = {c["id"] for c in catalogo() if c["chequeo"] == metodo or metodo in [m for m, _ in ATRIBUCION.get(c["id"], [])]}
        # cada falta, una por una: si alguna no pertenece a ningún requisito, no se descarta
        textos = [t for i in suyos for m, ts in ATRIBUCION.get(i, [(metodo, [""])]) if m == metodo for t in ts]
        faltas = res[2] if len(res) > 2 else None
        perdida = any(not any(t in f for t in textos) for f in faltas or [])
        if perdida or not any(x["id"] in suyos and x["estado"] == "hallazgo" for x in out):
            for x in out:
                if x["id"] in suyos:
                    x["estado"], x["motivo"] = "hallazgo", f"falta sin atribuir de {metodo}"
        if not any(x["estado"] == "hallazgo" for x in out):
            raise ValueError(f"hallazgo de {metodo} sin requisito en el catálogo")
    return out


def global_de(requisitos):
    c = Counter(r["estado"] for r in requisitos)
    if c["bloquea"]:
        return "fuera_de_alcance"
    if c["hallazgo"]:
        return "con_hallazgos"
    if c["deriva"]:
        return "requiere_ingeniero"
    return "verificacion_incompleta" if c["falta_dato"] or c["sin_liberar"] else "sin_hallazgos_en_lo_automatico"


def _autoprueba():
    cat = catalogo()
    assert len(cat) == 81 and len({r["id"] for r in cat}) == 81
    assert {r["id"] for r in cat if r["categoria"] == "dato"} == set(EFECTOS)
    todos = {r["chequeo"]: ("cumple", "") for r in cat if r["chequeo"]}
    bien = {k: ("si" if k in ("A4", "A8", "E1") else "no") for k in EFECTOS}
    corre = lambda res=todos, dec=bien, **k: evaluar(res, dec, **{"ciclopeo": "dado", **k})
    glob = lambda **k: global_de(corre(**k))
    est = lambda **k: {x["id"]: x["estado"] for x in corre(**k)}
    assert glob() == "sin_hallazgos_en_lo_automatico"
    # D1: cada respuesta con su efecto; "no_se" o sin respuesta nunca cierra
    assert glob(dec=dict(bien, M18="si")) == "con_hallazgos"
    assert glob(dec=dict(bien, E1="no")) == "fuera_de_alcance" and est(dec=dict(bien, E1="no"), pisos=1)["E1"] == "no_aplica"
    for k, v in (("A8", "no"), ("C8", "si"), ("M20", "si"), ("A4", "no")):
        assert glob(dec=dict(bien, **{k: v})) == "requiere_ingeniero", k
    for k in ("E3", "E5", "T8"):
        assert glob(dec=dict(bien, **{k: "si"})) == "verificacion_incompleta", k
    for k in EFECTOS:
        assert est(dec=dict(bien, **{k: "no_se"}))[k] == "falta_dato"
        assert est(dec={x: y for x, y in bien.items() if x != k})[k] == "falta_dato"
    for mala in ({"A8": "confirmado"}, {"ZZ": "si"}):
        try:
            evaluar(todos, mala); raise AssertionError("debió fallar")
        except ValueError:
            pass
    # D3
    assert est(ciclopeo=None)["SC3"] == "falta_dato" and est(ciclopeo="no_aplica")["SC3"] == "no_aplica"
    assert glob(res=dict(todos, co_anillos_amarre=("falta_dato", ""))) == "verificacion_incompleta"
    assert glob(res=dict(todos, co_columnas=("sin_liberar", ""))) == "verificacion_incompleta"
    assert glob(res=dict(todos, co_columnas=("hallazgo", ""))) == "con_hallazgos"
    sin = dict(todos); del sin["co_aberturas"]
    assert glob(res=sin) == "verificacion_incompleta"
    e = est()
    assert any(v == "ingeniero" for v in e.values()) and set(PARCIAL) <= {r["id"] for r in cat if r["chequeo"]}
    assert all(e[i] == "cumple_parcial" for i in ("C6", "M1", "M8", "M9", "M10", "T7", "K4", "C11")) and e["K6"] == "cumple"
    de = lambda m, *f: est(res=dict(todos, **{m: ("hallazgo", "", list(f))}))
    x = de("co_cimentacion_medidas", "E.2.2.4: profundidad del fondo de la viga 420 (mínimo 500)")
    assert (x["C6"], x["SC1"], x["SC3"]) == ("cumple_parcial", "hallazgo", "cumple_parcial")
    x = de("co_cimentacion_malla", "E.2.1.5: anillo")
    assert (x["C4"], x["C5"]) == ("cumple_parcial", "hallazgo")
    x = de("co_columnas", "piso 1: eje Y 0.00, columnas en 0.00 y 4.00 separadas 4.00 m")
    assert (x["K5"], x["K6"]) == ("cumple_parcial", "hallazgo")           # la separación no se pierde
    for faltas in ([], ["texto que nadie reconoce"]):
        assert glob(res=dict(todos, co_cimentacion_medidas=("hallazgo", "", faltas))) == "con_hallazgos"
    x = est(res=dict(todos, co_columnas=("sin_liberar", "")))
    assert (x["K5"], x["K6"]) == ("sin_liberar", "sin_liberar")
    assert est(res=dict(todos, regla_E364=("cumple", "condicionado")))["M7"] == "cumple_parcial"
    # declarar que no hay ciclópeo no borra un hallazgo, y una falta no reconocida no se pierde junto a otra reconocida
    f1 = "E.2.2.4.2: la piedra es el 50 % del volumen"
    assert est(res=dict(todos, co_cimentacion_medidas=("hallazgo", "", [f1])), ciclopeo="no_aplica")["SC3"] == "hallazgo"
    x = de("co_cimentacion_medidas", "E.2.2.4: profundidad 420", "falta rara")
    assert (x["C6"], x["SC1"], x["SC3"]) == ("hallazgo", "hallazgo", "hallazgo")
    print("autoprueba de requisitos CO: OK")


if __name__ == "__main__":
    _autoprueba()
