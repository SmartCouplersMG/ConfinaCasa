"""Generador de especificaciones mínimas por vivienda (METODOLOGIA_PE_CO.md §4, paso 1): una sola fuente de cifras
para la lámina, el 3D y la lista de obra. Cada cifra sale de un pasaje APROBADO y lleva su pasaje_id.

Sus 4 casos (04_reglas/pruebas/TC-ESPECIFICACION-plantilla.yaml) los aprobó Sergio el 1-dic-2026: el estado de la salida
es "casos_aprobados" solo si los 4 siguen aprobados en la plantilla; si no, "borrador_sin_pruebas".

Lo que la norma no fija sale como `ilustrativo: true` o `derivar: true`, nunca como cifra.
Uso: python -I -X utf8 motor/especificacion.py      # autocomprobación
"""
import sys
from fractions import Fraction as F
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parent.parent / "04_reglas" / "pruebas" / "TC-ESPECIFICACION-plantilla.yaml"


def _estado():
    import yaml
    casos = (yaml.safe_load(PLANTILLA.read_text(encoding="utf-8")) or {}).get("pruebas") or []
    return "casos_aprobados" if len(casos) == 4 and all(c.get("revision") == "aprobada" for c in casos) else "borrador_sin_pruebas"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metodos import fr, EST

DB = {"No. 2": F(635, 100), "No. 3": F(9525, 1000), "No. 4": F(127, 10), "8 mm": F(8), "6 mm": F(6)}   # mm nominales


def it(campo, valor, pasaje, unidad="", nota="", **kw):
    return {"campo": campo, "valor": valor, "unidad": unidad, "pasaje": pasaje,
            "estado_pasaje": EST.get(pasaje, "no existe"), "nota": nota, **kw}


def _ceil5(x):
    """Redondea hacia arriba a múltiplo de 5 mm (dimensión constructiva, del lado seguro)."""
    q = -(-fr(x) // 5) * 5
    return F(q)


# ================================================================ PERÚ — E.070-2006
def especificacion_pe(N, t_m, losa_h_m, acabado="tarrajeado", fy_MPa=420):
    """t_m: espesor efectivo del muro (m). losa_h_m: espesor de la losa de techo (m). acabado: tarrajeado | caravista.
    fy_MPa: dato del proyecto (la E.070 no lo fija); entra solo en el mínimo As ≥ 0,1 f'c Ac / fy."""
    t, hl = fr(t_m), fr(losa_h_m)
    fc = F(1715, 100)                                         # 11.6: f'c ≥ 17,15 MPa
    t_mm, d_mm = t * 1000, F(150)                             # 20.5: peralte de columna ≥ 15 cm
    Ac = t_mm * d_mm                                          # mm²; 27.3-a.1: Ac ≥ 15 t cm² ⇔ d ≥ 15 cm
    As_min = F(1, 10) * fc * Ac / fr(fy_MPa)
    As_4phi8 = 4 * F(314159, 100000) * 16                     # 4 × π·8²/4 mm² (π con 6 cifras: solo comparación)
    zona_conf = max(F(450), F(3, 2) * d_mm)                   # 27.3-a.3: ≥ 45 cm o 1,5 d
    rec = {"tarrajeado": 20, "caravista": 30}[acabado]       # 11.10, medido al estribo (D-1)
    sup = [f"fy = {fy_MPa} MPa: dato del proyecto, la E.070 no lo fija"]
    columna = [
        it("ancho", t_mm, "E070-2006#20.3-20.5", "mm", "igual al espesor efectivo del muro (20.3)"),
        it("peralte mínimo", d_mm, "E070-2006#20.3-20.5", "mm", "20.5; equivale a Ac ≥ 15 t cm² de 27.3-a.1"),
        it("área mínima Ac", Ac, "E070-2006#27.3-a.1", "mm²", "15 t (cm²); el diseño puede exigir más"),
        it("acero vertical mínimo", "4 φ 8 mm", "E070-2006#27.3-a.2", "",
           f"As ≥ 0,1 f'c Ac/fy = {float(As_min):.0f} mm² " + ("(lo cubre 4 φ 8 mm)" if As_min <= As_4phi8 else "(EXCEDE 4 φ 8 mm: más acero)")),
        it("estribos 1.er piso", "[] 6 mm: 1 @ 5, 4 @ 10, r @ 25 cm", "E070-2006#27.3-a.3",
           nota="más 2 estribos en la unión solera-columna y estribos @ 10 cm en el sobrecimiento"),
        it("zona confinada en extremos", zona_conf, "E070-2006#27.3-a.3", "mm", "≥ 45 cm o 1,5 d, encima y debajo de solera, dintel o sobrecimiento"),
        it("tipo de estribo", "cerrado a 135°, o 1 ¾ de vuelta, o zuncho con ganchos a 180°", "E070-2006#11.4"),
        it("concreto", fc, "E070-2006#11.6", "MPa", "f'c mínimo; piedra ≤ ½\" en columnas de muros en soga; revenimiento ≈ 5\""),
        it("recubrimiento al estribo", F(rec), "E070-2006#11.10", "mm", f"muro {acabado} (decisión D-1: rige 11.10)"),
        it("traslape", "45 db (8 mm: 360 mm)" if N == 2 else "sin traslape: barra vertical continua", "E070-2006#11.5", "",
           ("no se traslapa el vertical en el 1.er entrepiso ni en las zonas confinadas" if N == 2 else
            "con 1 piso todo el vertical está en el 1.er entrepiso, donde no se permite traslapar")
           + "; D-2 abierta (E.070 11.5 frente a E.060 12.15)"),
        it("anclaje del vertical", "parte recta dentro de la solera o la cimentación; el doblez no se monta sobre la última hilada",
           "E070-2006#11.9"),
        it("vaciado", "desde el borde superior del cimiento, después de levantar el muro", "E070-2006#11.7-11.8"),
    ]
    if N == 2:
        columna.append(it("estribos 2.º piso", "[] ¼\": 1 @ 5, 4 @ 10, r @ 25 cm", "E070-2006#27.4c-e", nota="27.4 e: 'podrá colocarse'"))
    solera = [
        it("ancho", t_mm, "E070-2006#20.3-20.5", "mm", "igual al espesor efectivo del muro (20.3)"),
        it("peralte mínimo", hl * 1000, "E070-2006#20.3-20.5", "mm", "igual al espesor de la losa de techo (20.4)"),
        it("acero mínimo", "4 φ 8 mm", "E070-2006#27.3-b", "", "As ≥ 0,1 f'c Acs/fy; el diseño a tracción puede exigir más"),
        it("acero mínimo por cuantía", F(1, 10) * fc * t_mm * hl * 1000 / fr(fy_MPa), "E070-2006#27.3-b", "mm²", "0,1 f'c Acs / fy"),
        it("estribos 1.er piso", "[] 6 mm: 1 @ 5, 4 @ 10, r @ 25 cm", "E070-2006#27.3-b"),
        it("recubrimiento al estribo", F(rec), "E070-2006#11.10", "mm", f"muro {acabado}"),
    ]
    if N == 2:
        solera.append(it("estribos 2.º piso", "[] ¼\": 1 @ 5, 4 @ 10, r @ 25 cm", "E070-2006#27.4c-e", nota="27.4 e: 'podrá colocarse'"))
    cimiento = [
        it("dimensiones", None, "E070-2006#11.7-11.8", nota="la E.070 no fija dimensiones de cimiento ni sobrecimiento: lo dimensiona el ingeniero",
           derivar=True),
        it("estribos de columna en el sobrecimiento", "@ 10 cm", "E070-2006#27.3-a.3"),
        it("profundidad", None, "E050-2018#26.1-26.2", nota="Df ≥ 0,80 m: alcance por decidir (D-3)", derivar=True),
    ]
    return {"pais": "PE", "estado": _estado(), "supuestos": sup,
            "limite": "Pre-chequeo de mínimos. No es un plano de obra ni de licencia; lo diseña y firma un ingeniero civil colegiado.",
            "piezas": {"columna": columna, "solera": solera, "cimiento": cimiento}}


# ================================================================ COLOMBIA — NSR-10 Título E (+ Título C)
REC_CO = ("C.7.7.1 (c) 'Losas, muros, viguetas', No. 11 y menores: 20 mm (decisión de Sergio, 30-nov-2026; "
          "el renglón 'Vigas, columnas' daría 40 mm, que no cabe en elementos de 100–120 mm)")
def especificacion_co(N, t_mm, suelo_humedo=False, entrepiso_losa_maciza=False):
    """t_mm: espesor del muro (mm). suelo_humedo: recubrimiento de cimentación 75 mm en vez de 50 mm (E.6.2.3)."""
    t = fr(t_mm)
    pas_cim = "NSR10-TituloE#E.2.2.1"
    dos = N == 2
    cimiento = [
        it("ancho", F(300 if dos else 250), pas_cim, "mm", "Tabla E.2.2-1, mampostería"),
        it("altura", F(300 if dos else 200), pas_cim, "mm", "Tabla E.2.2-1, mampostería"),
        it("acero longitudinal", "4 No. 4 (ó 12M)" if dos else "4 No. 3 (ó 10M)", pas_cim, "", "fy 420 MPa; superior e inferior"),
        it("estribos", "No. 2 a 200 mm", pas_cim, "", "fy 240 MPa, en toda la longitud"),
        it("acero para anclaje de muros", "No. 3", pas_cim, "", "fy impreso '412' (D-8, sin corregir); la tabla no fija longitud ni separación"),
        it("concreto", F(17), pas_cim, "MPa", "f'c de la Tabla E.2.2-1 (D-8: 17 frente a 17,5 MPa de E.4.2.1)"),
        it("recubrimiento al suelo", F(75 if suelo_humedo else 50), "NSR10-TituloE#E.6.2", "mm",
           f"suelo {'húmedo' if suelo_humedo else 'seco'}; tolerancia 10 mm (E.6.2.3; decisión de Sergio, no C.7.7.1 a)"),
        it("solado", "mortero pobre de unos 40 mm", "NSR10-TituloE#E.6.2"),
    ]
    d_col = _ceil5(F(20000) / t)
    columna = [
        it("espesor", t, "NSR10-TituloE#E.4.3.2-E.4.3.4", "mm", "igual al del muro que confina"),
        it("área mínima", F(20000), "NSR10-TituloE#E.4.3.2-E.4.3.4", "mm²"),
        it("peralte mínimo", d_col, "NSR10-TituloE#E.4.3.2-E.4.3.4", "mm", f"20 000 / {float(t):g} redondeado a 5 mm hacia arriba"),
        it("acero longitudinal", "4 No. 3 (ó 10M) o 3 No. 4 (ó 12M)", "NSR10-TituloE#E.4.3.2-E.4.3.4"),
        it("estribos", "cerrados No. 2 (ó 6M) a 200 mm; los 6 primeros a 100 mm junto a los elementos horizontales",
           "NSR10-TituloE#E.4.3.2-E.4.3.4", "", "el Título E no exige gancho de 135°"),
        it("gancho del estribo", "90° + 6 db o 135° + 6 db", "NSR10-TituloC#C.7.1", "", "C.7.1.3 (a) y (c), barras No. 5 y menores"),
        it("remate del vertical", "gancho de 90° + 12 db, a ≤ 50 mm de la cara superior de la viga", "NSR10-TituloE#E.6.3.1-E.6.3.2",
           "", f"12 db con No. 3 = {float(12 * DB['No. 3']):.0f} mm (C.7.1.2)", pasaje_2="NSR10-TituloC#C.7.1"),
        it("concreto", F(35, 2), "NSR10-TituloE#E.4.2.1", "MPa", "f'c a 28 días; fy ≥ 240 MPa, liso o corrugado"),
        it("recubrimiento", F(20), "NSR10-TituloC#C.7.7.1", "mm", REC_CO),
        it("traslapo", None, "NSR10-TituloC#C.12.15", nota="clase B = 1,3 ℓd ≥ 300 mm: falta el método ℓd del Título C (C.12.2)", derivar=True),
    ]
    angosta = t < 110 or entrepiso_losa_maciza
    d_viga = max(_ceil5(F(20000) / t), F(150))          # E.1.2: altura no menor de 150 mm (revisión de Codex)
    viga = [
        it("ancho", t, "NSR10-TituloE#E.4.4", "mm", "igual al espesor del muro (puede reducirse 75 mm si se enchapa, con más altura)"),
        it("área mínima", F(20000), "NSR10-TituloE#E.4.4", "mm²"),
        it("altura mínima", d_viga, "NSR10-TituloE#E.4.4", "mm", f"20 000 / {float(t):g} redondeado a 5 mm hacia arriba"),
        it("acero longitudinal", "2 No. 4 (ó 12M), fy ≥ 420 MPa" if angosta else "4 No. 3 (ó 10M) en rectángulo",
           "NSR10-TituloE#E.4.4", "", "ancho < 110 mm o entrepiso de losa maciza" if angosta else "ancho ≥ 110 mm; simétrico, mínimo en dos filas"),
        it("estribos", "No. 2 (ó 6M) a 100 mm en los primeros 500 mm de cada extremo de la luz y a 200 mm en el resto", "NSR10-TituloE#E.4.4"),
        it("anclaje en extremos", "ganchos de 90° + 12 db", "NSR10-TituloE#E.4.4", "",
           f"12 db = {float(12 * DB['No. 4' if angosta else 'No. 3']):.1f} mm (C.7.1.2)", pasaje_2="NSR10-TituloC#C.7.1"),
        it("recubrimiento", F(20), "NSR10-TituloC#C.7.7.1", "mm", REC_CO),
        it("advertencia", "si la viga es dintel o apoya losa, se diseña por el Título C además de este mínimo", "NSR10-TituloE#E.4.4",
           "", "E.4.4.4.1; la app lo advierte siempre (D-10)"),
    ]
    return {"pais": "CO", "estado": _estado(), "supuestos": [],
            "limite": "Especificación empírica del Título E de la NSR-10: verificación completa o incompleta.",
            "piezas": {"cimiento": cimiento, "columna": columna, "viga_de_amarre": viga}}


# ================================================================ autocomprobación (cálculos a mano)
def _autoprueba():
    v = lambda esp, pieza, campo: next(i for i in esp["piezas"][pieza] if i["campo"] == campo)
    pe = especificacion_pe(2, "0.13", "0.20")
    assert v(pe, "columna", "ancho")["valor"] == 130 and v(pe, "columna", "área mínima Ac")["valor"] == 19500   # 15 t cm² = 195 cm²
    assert v(pe, "columna", "zona confinada en extremos")["valor"] == 450                                     # máx(450; 225)
    assert "lo cubre" in v(pe, "columna", "acero vertical mínimo")["nota"]                                     # 0,1·17,15·19 500/420 = 79,6
    assert v(pe, "columna", "recubrimiento al estribo")["valor"] == 20
    assert v(pe, "solera", "peralte mínimo")["valor"] == 200 and any(i["campo"] == "estribos 2.º piso" for i in pe["piezas"]["solera"])
    assert abs(float(v(pe, "solera", "acero mínimo por cuantía")["valor"]) - 106.17) < 0.01           # 0,1·17,15·130·200/420
    assert v(pe, "columna", "traslape")["valor"].startswith("45 db")
    assert especificacion_pe(1, "0.13", "0.17")["piezas"]["columna"][9]["valor"].startswith("sin traslape")
    assert any(i["campo"] == "estribos 2.º piso" for i in pe["piezas"]["columna"])
    assert especificacion_pe(1, "0.13", "0.17", "caravista")["piezas"]["columna"][8]["valor"] == 30
    co = especificacion_co(2, 120)
    assert v(co, "cimiento", "ancho")["valor"] == 300 and v(co, "cimiento", "recubrimiento al suelo")["valor"] == 50
    assert v(co, "columna", "peralte mínimo")["valor"] == 170                                                 # 20 000/120 = 166,7 → 170
    assert v(co, "viga_de_amarre", "acero longitudinal")["valor"].startswith("4 No. 3")
    assert v(co, "columna", "recubrimiento")["valor"] == 20 and v(co, "viga_de_amarre", "recubrimiento")["valor"] == 20
    co1 = especificacion_co(1, 100, suelo_humedo=True)
    assert v(co1, "cimiento", "altura")["valor"] == 200 and v(co1, "cimiento", "recubrimiento al suelo")["valor"] == 75
    assert v(co1, "columna", "peralte mínimo")["valor"] == 200 and v(co1, "viga_de_amarre", "acero longitudinal")["valor"].startswith("2 No. 4")
    malos = [(e["pais"], i["campo"], i["pasaje"]) for e in (pe, co, co1) for p in e["piezas"].values() for i in p
             if i["estado_pasaje"] != "aprobado"]
    assert not malos, malos                                                                                  # toda cifra cita un pasaje aprobado
    assert pe["estado"] in ("casos_aprobados", "borrador_sin_pruebas")
    print("autoprueba de especificación: OK")


if __name__ == "__main__":
    _autoprueba()
    import json
    for esp in (especificacion_pe(2, "0.13", "0.20"), especificacion_co(2, 130)):
        print(f"\n== {esp['pais']} ({esp['estado']}) — {esp['limite']}")
        for pieza, items in esp["piezas"].items():
            print(f"  [{pieza}]")
            for i in items:
                val = float(i["valor"]) if isinstance(i["valor"], F) else ("DERIVAR" if i.get("derivar") else i["valor"])
                print(f"    {i['campo']:34} {str(val):>10} {i['unidad']:4} {i['pasaje']:34} {i['nota']}")
