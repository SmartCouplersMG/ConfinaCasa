# -*- coding: utf-8 -*-
"""Lista de compra de materiales a partir de las cantidades del modelo 3D.

    python -I -X utf8 06_costos/lista_compra.py        # autoprueba + la casa de ejemplo en CO y PE

Toma app.cantidades.cantidades() (m3 de concreto por elemento, m3 de mortero, unidades de ladrillo,
kg de acero), le aplica una dosificacion por elemento y multiplica por los precios de
06_costos/precios_insumos.csv.

NADA DE ESTO ESTA APROBADO. Cada factor lleva su fuente y su nivel:
  "cartilla"  : leido de una tabla de metrados del corpus (cantidad por m3 o por m2 de obra).
  "cita"      : tabla o equivalencia citada (p. ej. la tabla de morteros de CAPECO, pag. 71).
  "metodo"    : calculado con el metodo de CAPECO (volumenes absolutos) desde la proporcion de la
                cartilla colombiana, y comprobado contra un APU del mismo libro.
Los precios llevan su propio estado en el CSV (todos en 'pendiente').
"""
import csv, io, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "06_costos")]

BOLSA_PE_KG, BULTO_CO_KG = 42.5, 50.0

# Decisiones de Sergio del 4-dic-2026 sobre los factores que antes eran supuestos de Claude.
# Fijan la BASE de cálculo; las cantidades que salen de ellas siguen sin aprobarse una por una.
DECISIONES = {
  "a/c del concreto de Colombia": "0,50 (agua en peso = mitad del cemento, DOS-CO-concreto-AIS)",
  "densidad suelta del agregado": "1.600 kg/m³ para arena y grava (la de la arena en CAPECO pág. 67)",
  "mortero de pega de Colombia": "1:4, el mínimo de la cartilla (DOS-CO-mortero-pega-AIS)",
  "desperdicio del mortero": "5 %, el mismo parejo del acero, el concreto y el ladrillo, y no el 10 % de la tabla II.1.9 de CAPECO (decidido el 5-dic; antes el mortero salía sin desperdicio)",
  "cita de 250 kg/m³ del doc 04": "se deja en el corpus ANOTADA como contradicción; no se retira y no se usa",
}

# --- dosificaciones por m3 de concreto -------------------------------------------------------
# Colombia: la cartilla da la PROPORCION (1:2:3, 1:2:2) pero no la cantidad por m3. Se calcula con el
# método de CAPECO (págs. 67 y 71 del PDF: volúmenes absolutos + 1 % de aire incorporado) usando sus
# densidades (cemento 1 bolsa = 1 p3 y peso específico 3150 kg/m3; arena y grava sueltas 1600 kg/m3 y
# peso específico 2700) y la relación a/c = 0,50 de la propia cartilla (agua en peso = mitad del cemento).
# Las dos cifras que elegía Claude (a/c 0,50 y densidad suelta 1.600) las DECIDIÓ Sergio el 4-dic (ver DECISIONES).
# Comprobación: ese cálculo para 1:2:2 da 9,72 bolsas de 42,5 kg, y el APU de columnas de f'c = 210
# kg/cm2 del mismo libro (pág. 141) trae 9,73. Dos caminos distintos, misma cifra.
MET_CO = {   # proporción -> (bolsas de 42,5 kg, arena m3, grava m3, agua L) por m3
  "1:2:3": (8.35, 0.473, 0.709, 177),
  "1:2:2": (9.72, 0.550, 0.550, 207),
}
FUENTE_CO = ("DOS-CO-concreto-AIS (proporción y a/c) + método de CAPECO págs. 67 y 71; "
             "comprobado contra el APU de f'c = 210 del mismo libro; base decidida por Sergio 4-dic")

def _mezcla_co(prop):
    bolsas, arena, grava, agua = MET_CO[prop]
    return [("cemento gris bulto de 50 kg", bolsas * BOLSA_PE_KG / BULTO_CO_KG, "bulto", "metodo"),
            ("arena de pena lavada", arena, "m3", "metodo"),
            ("grava o triturado", grava, "m3", "metodo"),
            ("agua", agua, "litro", "metodo")]

MEZCLAS = {
  # Colombia
  ("CO", "1:2:3"):  (_mezcla_co("1:2:3"), FUENTE_CO + " (pisos, dinteles, cimentación)"),
  ("CO", "1:2:2"):  (_mezcla_co("1:2:2"), FUENTE_CO + " (columnas y vigas)"),
  # Peru: metrados por m3 de la cartilla, ya con 3 % de desperdicio
  ("PE", "cimiento"): ([("cemento Portland bolsa de 42.5 kg", 3.0, "bolsa", "cartilla"),
                        ("hormigon", 1.24, "m3", "cartilla"),
                        ("piedra grande para cimiento", 0.5, "m3", "cartilla"),
                        ("agua", 155.0, "litro", "cartilla")], "MET-PE-cimiento-m3 (coincide con CAPECO pág. 67: 1:10 + 30 % P.M. = 2,9 bolsas)"),
  ("PE", "sobrecimiento"): ([("cemento Portland bolsa de 42.5 kg", 3.7, "bolsa", "cita"),
                             ("hormigon", 0.85, "m3", "cita"),
                             ("piedra grande para cimiento", 0.40, "m3", "cita"),
                             ("agua", 130.0, "litro", "cita")], "CAPECO pág. 67, fila 1:8 + 25 % P.M. (reemplaza a MET-PE-sobrecimiento-m3, cuya transcripción es DUDOSA; sin desperdicio)"),
  ("PE", "armado"): ([("cemento Portland bolsa de 42.5 kg", 7.2, "bolsa", "cartilla"),
                      ("arena gruesa", 0.44, "m3", "cartilla"),
                      ("piedra chancada de 1/2 pulgada", 0.9, "m3", "cartilla"),
                      ("agua", 175.0, "litro", "cartilla")], "MET-PE-columnas-vigas-losa-m3 (el APU de f'c = 140 de CAPECO, pág. 139, da 7,01 bolsas / 0,51 / 0,64)"),
}

# elemento que devuelve cantidades() -> mezcla
CLASE = {
 "CO": {"Viga de cimentación": "1:2:3", "Sobrecimiento": "1:2:3", "Columnetas": "1:2:2", "Vigas de amarre": "1:2:2",
        "Vigas de cierre": "1:2:2", "Dinteles": "1:2:3", "Losa de entrepiso": "1:2:3", "Losa de contrapiso": "1:2:3"},
 "PE": {"Cimiento corrido": "cimiento", "Sobrecimiento": "sobrecimiento", "Columnas de confinamiento": "armado",
        "Soleras": "armado", "Vigas de cierre": "armado", "Dinteles": "armado", "Losa de entrepiso": "armado",
        "Losa de contrapiso": "armado"},
}

# mortero de pega, por m3: tabla "Cantidad de materiales por m3 de mortero" de CAPECO (pág. 71, sin cal,
# sin desperdicio). PE usa 1:5 (cartilla PUCP) y CO 1:4 (AIS: nunca inferior a 1:4).
# CO usa 1:4 por decisión de Sergio (4-dic).
MORTERO = {"PE": ("1:5", 7.4, 1.05, 268, "cemento Portland bolsa de 42.5 kg", "bolsa", 1.0,
                  "DOS-PE-mortero-pega (1:5) + tabla de morteros de CAPECO pág. 71"),
           "CO": ("1:4", 8.9, 1.00, 272, "cemento gris bulto de 50 kg", "bulto", BOLSA_PE_KG / BULTO_CO_KG,
                  "DOS-CO-mortero-pega-AIS (nunca inferior a 1:4) + tabla de morteros de CAPECO pág. 71")}
# Aporte de materiales del encofrado, POR USO y por m2 de contacto, leido de los APU de CAPECO
# (imagen; el libro ya considera el numero de usos y el desperdicio). (madera p2, clavos kg, alambre kg)
ENCOFRADO = {
  "cimiento":      (5.47, 0.15, 0.30, "CAPECO pág. 114, APU 018 encofrado de viga de cimentación"),
  "sobrecimiento": (4.83, 0.13, 0.26, "CAPECO pág. 112, APU 016 encofrado de sobrecimiento ≤ 0,30 m"),
  "columna":       (5.16, 0.17, 0.30, "CAPECO pág. 119, APU 023 encofrado de columna típica"),
  "viga":          (6.71, 0.24, 0.21, "CAPECO pág. 121, APU 025 encofrado de vigas típicas"),
  "dintel":        (6.71, 0.24, 0.21, "CAPECO pág. 121, APU 025 encofrado de vigas típicas"),
  "viga_cierre":   (6.71, 0.24, 0.21, "CAPECO pág. 121, APU 025 encofrado de vigas típicas"),
  "losa":          (5.15, 0.11, 0.10, "CAPECO pág. 123, APU 027 encofrado de losa aligerada"),
}
MESES_FORMALETA = 1.0   # SUPUESTO: la formaleta de madera del IDU se cobra por m2 y MES de alquiler

# Mortero de revoque por m2, leido de los APU de CAPECO (incluye el desperdicio): (bolsas 42,5 kg, arena fina m3)
REVOQUE = {"tarrajeo":   (0.117, 0.016, "CAPECO pág. 178, APU 082 tarrajeo en interiores (1,5 cm, mezcla 1:5)"),
           "cielo_raso": (0.257, 0.033, "CAPECO pág. 189, APU 093 cielo raso con mezcla con cintas "
                                        "(pañeteo 1:4 + revestimiento 1:5, 1,5 cm)")}

LADRILLO = {"CO": "bloque de arcilla numero 5 Santafe", "PE": "ladrillo King Kong"}
ACERO = {"CO": "acero de refuerzo figurado", "PE": "acero corrugado fy 4200"}


def precios(pais):
    """{insumo: (precio, unidad, moneda, fuente)} con las filas del CSV que tienen precio."""
    out = {}
    with io.open(RAIZ / "06_costos" / "precios_insumos.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["pais"] != pais or not r["precio"]:
                continue
            try:
                p = float(r["precio"])
            except ValueError:
                continue
            out[r["insumo"]] = (p, r["unidad"], r["moneda"], r["fuente"])
    return out


def lista(proyecto, pais, cant=None):
    from app import cantidades as C
    q = cant or C.cantidades(proyecto)
    pz = precios(pais)
    acum, fuentes, avisos = {}, {}, []

    def suma(insumo, n, unidad, nivel, fuente):
        k = (insumo, unidad)
        acum[k] = acum.get(k, 0.0) + n
        fuentes.setdefault(k, set()).add(f"{fuente} [{nivel}]")

    sin_clase = 0.0
    for c in q["concreto"]:
        clase = CLASE[pais].get(c["elemento"])
        if not clase:
            sin_clase += c["m3"]
            avisos.append(f"elemento de concreto sin dosificación: {c['elemento']} ({c['m3']} m³)")
            continue
        filas, fuente = MEZCLAS[(pais, clase)]
        for insumo, n, unidad, nivel in filas:
            suma(insumo, n * c["m3"], unidad, nivel, fuente)

    prop, bolsas, arena, agua, cem, saco, conv, f_mor = MORTERO[pais]
    m3 = q.get("mortero_m3_con_desperdicio", q["mortero_m3"])   # 5 % (decision de Sergio 5-dic)
    suma("arena de pena lavada" if pais == "CO" else "arena gruesa", arena * m3, "m3", "cita", f_mor)
    suma(cem, bolsas * conv * m3, saco, "cita", f_mor)
    suma("agua", agua * m3, "litro", "cita", f_mor)

    sup = None
    if proyecto is not None:
        import superficies as S
        sup = S.superficies(proyecto)
    if sup:
        for g, m2 in sup["encofrado_m2"].items():
            madera, clavos, alambre, f_enc = ENCOFRADO[g]
            if pais == "CO":
                suma("formaleta o madera de encofrado", m2 * MESES_FORMALETA, "m2-mes", "supuesto",
                     f"IDU, alquiler por m² y mes × {MESES_FORMALETA:g} mes de uso (SUPUESTO de Claude)")
            else:
                suma("madera para encofrado", m2 * madera, "p2", "cita", f_enc)
            suma("clavos de 3 pulgadas", m2 * clavos, "kg", "cita", f_enc)
            suma("alambre negro calibre 18" if pais == "CO" else "alambre negro numero 8",
                 m2 * alambre, "kg", "cita", f_enc)
        rev = sup["muro_interior_m2"] + sup["muro_exterior_m2"] + sum(sup["cara_vista_m2"].values())
        for clave, area in (("tarrajeo", rev), ("cielo_raso", sup["cielo_raso_m2"])):
            bls, ar, f_rev = REVOQUE[clave]
            suma(cem, bls * conv * area, saco, "cita", f_rev)
            suma("arena de pena lavada" if pais == "CO" else "arena fina", ar * area, "m3", "cita", f_rev)
        avisos.append("el tarrajeo de aristas (%.1f ml) y de derrames (%.1f ml) no suma material: es menos del 2 %% "
                      "del mortero de revoque." % (sup["aristas_ml"], sup["derrames_ml"]))
        if pais == "CO":
            avisos.append("en Colombia no hay precio de arena fina en el CSV: el revoque se cotiza con arena lavada "
                          "de peña, la misma del mortero de pega (SUPUESTO).")

    suma(LADRILLO[pais], q["ladrillo"]["unidades_con_desperdicio"], "unidad", "cartilla",
         "cantidades.py (área de muro × 12,25 un/m², + 5 % de desperdicio)")
    suma(ACERO[pais], q["acero"]["total_kg_con_desperdicio"], "kg", "cartilla",
         "cantidades.py (despiece del 3D, + 5 % de desperdicio)")

    filas, total, sin_precio = [], 0.0, []
    for (insumo, unidad), n in sorted(acum.items()):
        p = pz.get(insumo)
        sub, pu, mon = None, None, ""
        if p:
            pu, u_pre, mon, _ = p
            factor = 1 / 1000.0 if "millar" in u_pre else 1.0
            sub = n * pu * factor
            total += sub
        else:
            sin_precio.append(insumo)
        filas.append({"insumo": insumo, "cantidad": round(n, 2), "unidad": unidad,
                      "precio_unitario": pu, "moneda": mon, "subtotal": None if sub is None else round(sub),
                      "fuentes": sorted(fuentes[(insumo, unidad)])})
    if pais == "PE":
        avisos.append("el ladrillo contado es el Bloque N.º 5 Santafé que usa la app (12,25 un/m²), pero el único "
                      "precio peruano del CSV es el del King Kong por millar: la cantidad y el precio no son del mismo ladrillo.")
    return {"pais": pais, "filas": filas, "total_con_precio": round(total), "sin_precio": sin_precio,
            "concreto_sin_dosificacion_m3": round(sin_clase, 3), "avisos": avisos,
            "moneda": "COP" if pais == "CO" else "PEN",
            "no_incluye": ["mano de obra y equipo", "clavos en Colombia (el IDU no los lista)",
                           "aligeramiento del entrepiso (PlacaFácil, bloquelón o ladrillo de techo)",
                           "malla del contrapiso", "teja, correas y cuchillas de la cubierta",
                           "transporte, instalaciones, acabados, carpintería",
                           "gastos generales, utilidad e impuestos (IVA/IGV)"],
            "decisiones": DECISIONES,
            "advertencia": ("ESTIMACIÓN de materiales de la estructura, sin aprobar. Los factores de dosificación "
                            "salen de una tabla citada [cita], de un metrado de cartilla [cartilla] o del método de "
                            "CAPECO sobre la proporción de la cartilla [metodo]; la base de este último la decidió "
                            "Sergio el 4-dic (ver 'decisiones'). Los precios siguen todos en 'pendiente'.")}


def imprimir(r):
    print(f"\n=== LISTA DE COMPRA DE MATERIALES — {r['pais']} ({r['moneda']}) ===")
    print(f"{'insumo':38} {'cantidad':>12} {'unidad':8} {'p. unit.':>12} {'subtotal':>14}")
    for f in r["filas"]:
        pu = "sin precio" if f["precio_unitario"] is None else f"{f['precio_unitario']:,.0f}"
        st = "—" if f["subtotal"] is None else f"{f['subtotal']:,.0f}"
        print(f"{f['insumo'][:38]:38} {f['cantidad']:>12,.2f} {f['unidad']:8} {pu:>12} {st:>14}")
    print(f"{'TOTAL de lo que tiene precio':38} {'':12} {'':8} {'':12} {r['total_con_precio']:>14,.0f}")
    if r["sin_precio"]:
        print("sin precio en el CSV:", ", ".join(r["sin_precio"]))
    for a in r["avisos"]:
        print("aviso:", a)
    print("no incluye:", "; ".join(r["no_incluye"]))
    for k, v in r["decisiones"].items():
        print(f"decidido (Sergio 4-dic) · {k}: {v}")


def _autoprueba():
    from app import modelo3d as M, cantidades as C
    # 1. el método de CAPECO, recalculado aquí, tiene que devolver los factores de MET_CO
    P3 = 1 / 35.315
    def _capeco(a, g, ac=0.5, d_suelta=1600.0):
        v = 42.5 / 3150 + a * P3 * d_suelta / 2700 + g * P3 * d_suelta / 2700 + 42.5 * ac / 1000
        b = 1 / (v * 1.01)
        return round(b, 2), round(a * P3 * b, 3), round(g * P3 * b, 3), round(42.5 * ac * b)
    assert _capeco(2, 3) == MET_CO["1:2:3"], (_capeco(2, 3), MET_CO["1:2:3"])
    assert _capeco(2, 2) == MET_CO["1:2:2"], (_capeco(2, 2), MET_CO["1:2:2"])
    # 1b. 1:2:2 por el método vs el APU de f'c = 210 del mismo libro (9,73 bolsas, 0,52 m3, 0,53 m3)
    assert abs(MET_CO["1:2:2"][0] - 9.73) < 0.05 and abs(MET_CO["1:2:2"][2] - 0.53) < 0.03
    # 2. todos los elementos que devuelve cantidades() tienen dosificación, en los dos países
    for pais in ("CO", "PE"):
        pr = M.ejemplo(pais)
        q = C.cantidades(pr)
        faltan = {c["elemento"] for c in q["concreto"]} - set(CLASE[pais])
        assert not faltan, (pais, faltan)
        r = lista(pr, pais, cant=q)
        import superficies as S
        sup = S.superficies(pr)
        assert r["concreto_sin_dosificacion_m3"] == 0
        # 3. el cemento de la lista = suma por elemento, a mano
        cem = next(f for f in r["filas"] if f["insumo"].startswith("cemento"))
        amano = sum(dict((i, n) for i, n, _u, _nv in MEZCLAS[(pais, CLASE[pais][c["elemento"]])][0])
                    .get("cemento gris bulto de 50 kg" if pais == "CO" else "cemento Portland bolsa de 42.5 kg", 0) * c["m3"]
                    for c in q["concreto"])
        amano += q["mortero_m3_con_desperdicio"] * MORTERO[pais][1] * MORTERO[pais][6]
        rev = sup["muro_interior_m2"] + sup["muro_exterior_m2"] + sum(sup["cara_vista_m2"].values())
        amano += (REVOQUE["tarrajeo"][0] * rev + REVOQUE["cielo_raso"][0] * sup["cielo_raso_m2"]) * MORTERO[pais][6]
        assert abs(cem["cantidad"] - amano) < 0.02, (pais, cem["cantidad"], amano)
        # 4. el ladrillo y el acero pasan tal cual desde cantidades()
        lad = next(f for f in r["filas"] if "adrillo" in f["insumo"] or "loque" in f["insumo"])
        assert abs(lad["cantidad"] - q["ladrillo"]["unidades_con_desperdicio"]) < 0.01
        imprimir(r)
        if pais == "CO":
            # 5. contraste con el premezclado del IDU: el concreto hecho en obra debe salir más barato
            pz = precios("CO")
            m3 = sum(c["m3"] for c in q["concreto"])
            obra = 0.0
            for c in q["concreto"]:   # solo el concreto, sin el mortero de pega ni el revoque
                for insumo, n, _u, _nv in MEZCLAS[(pais, CLASE[pais][c["elemento"]])][0]:
                    pu = pz.get(insumo)
                    if pu:
                        obra += n * c["m3"] * pu[0]
            pre = pz["concreto premezclado 21 MPa"][0] * m3
            print(f"   contraste: {m3:.1f} m³ de concreto hecho en obra (solo materiales) {obra:,.0f} "
                  f"vs premezclado 21 MPa del IDU {pre:,.0f} COP")
            assert obra < pre, (obra, pre)
    print("\nautoprueba de lista_compra: OK")


if __name__ == "__main__":
    _autoprueba()
