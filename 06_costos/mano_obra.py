# -*- coding: utf-8 -*-
"""Costo de mano de obra por partida, a partir de las cantidades del modelo 3D.

    python -I -X utf8 06_costos/mano_obra.py      # autoprueba + la casa de ejemplo en PE y CO

costo de la partida = (suma de n_obreros x costo dia-hombre) / rendimiento x cantidad de obra

Perú: el costo día-hombre se arma con la estructura de CAPECO (pág. 81 del PDF): remuneración básica +
BUC + leyes y beneficios sociales sobre la básica y sobre el BUC + movilidad + overol. La autoprueba
reproduce la tabla de 2003 del libro con sus propias cifras, así que la estructura está verificada; lo
que cambia al traerla a 2026 son los jornales, el porcentaje de leyes sociales y la movilidad.

Colombia: el IDU publica el jornal con el factor de prestaciones YA incluido, así que no se arma nada.
DECIDIDO por Sergio el 5-dic-2026: ese jornal es la referencia provisional de Colombia (ver DECISIONES).

NADA DE ESTO ESTÁ APROBADO. Rendimientos y cuadrillas: 06_costos/rendimientos_PE.yaml (candidatos).
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "06_costos")]

# --- costo día-hombre -------------------------------------------------------------------------
# Jornales básicos 2026 (convenio CAPECO-FTCCP; fuente secundaria, ver precios_insumos.csv)
RB_2026 = {"operario": 89.30, "oficial": 69.75, "peon": 62.80}
BUC = {"operario": 0.32, "oficial": 0.30, "peon": 0.30}

# Leyes y beneficios sociales: tabla de CAPECO pág. 79, vigente al 01.06.03.
LS_2003 = (1.1610, 0.1400)
# Sin el Impuesto Extraordinario de Solidaridad (Ley 27884), que esa tabla incluye con 2,00 % sobre la
# básica y 2,00 % sobre el BUC, más 0,65 % de sus deducidos. Si el IES ya no rige, la tabla queda en
# 113,45 % y 12,00 % — que es de donde sale el "113 %" que repiten las fuentes secundarias.
# PENDIENTE DE COTEJO: no se verificó en El Peruano que el IES esté derogado.
LS_SIN_IES = (1.1345, 0.1200)

MOVILIDAD_2003, OVEROL = 7.20, 0.40   # 6 pasajes urbanos al día y 2 overoles al año (R.D. 777-87-DR-LIM)
MOVILIDAD_2026 = 12.00                # SUPUESTO: 6 pasajes x S/ 2,00. No verificado.


def costo_dia_pe(rb=None, ls=LS_SIN_IES, movilidad=MOVILIDAD_2026, overol=OVEROL):
    rb = rb or RB_2026
    out = {}
    for cat, b in rb.items():
        buc = b * BUC[cat]
        out[cat] = round(b + buc + b * ls[0] + buc * ls[1] + movilidad + overol, 2)
    out["capataz"] = round(out["operario"] * 1.20, 2)   # SUPUESTO: el convenio no lo trae; +20 % sobre operario
    return out


# Colombia: jornal del IDU, con prestaciones incluidas, de 7,0 h. Los rendimientos son de jornada de 8 h,
# así que el día de cuadrilla se escala 8/7.
DECISIONES = {
  "jornal de referencia de Colombia": (
      "el del visor de precios del IDU 2026-I Fase II, oficial $121.212 y ayudante $97.414 por día de 7 h, "
      "con prestaciones incluidas (Ley 2101 de 2021). Es la referencia provisional nacional mientras no haya "
      "una tabla de jornales de vivienda: no existe tabla nacional y el salario mínimo por sí solo no trae "
      "prestaciones. Límite declarado: es obra pública de Bogotá, no del Meta"),
  "jornada del jornal de Colombia": (
      "el jornal del IDU es de 7,0 h y los rendimientos de CAPECO son de 8,0 h, así que el día de cuadrilla "
      "se escala 8/7 (oficial $138.528, ayudante $111.330): se paga la hora, no el día"),
  "rendimientos de Colombia": (
      "son los de CAPECO (Lima y Callao, tabla II.2.4), porque no hay fuente colombiana de rendimientos de "
      "vivienda: el visor del IDU solo trae APU de obra vial y la lista de Boyacá publica precios pero no "
      "rendimientos ni cuadrillas. DECIDIDO por Sergio el 5-dic-2026 que esto se declara en la memoria de "
      "presupuesto y NO en la pantalla del propietario, que solo dice que es una estimación de referencia"),
  "categorías de Colombia": (
      "el IDU solo publica dos, así que capataz, operario y oficial se cobran como oficial y el peón como "
      "ayudante (lado seguro: el capataz no sale más caro que un oficial, pero tampoco más barato)"),
}
IDU_JORNAL = {"oficial": 121212.0, "ayudante": 97414.0}
H_IDU, H_REND = 7.0, 8.0


def costo_dia_co():
    f = H_REND / H_IDU
    of, ay = IDU_JORNAL["oficial"] * f, IDU_JORNAL["ayudante"] * f
    # el IDU solo tiene dos categorías: capataz, operario y oficial van como oficial; peón como ayudante
    return {"capataz": round(of, 2), "operario": round(of, 2), "oficial": round(of, 2), "peon": round(ay, 2)}


# --- partidas: cuadrilla (capataz, operario, oficial, peon) y rendimiento por dia de 8 h ------------
# Todas salen de 06_costos/rendimientos_PE.yaml (CAPECO, tabla II.2.4, Lima y Callao). En Colombia se
# usan los mismos rendimientos: el visor del IDU solo trae APU de obra vial y Boyaca no publica
# rendimientos (DECIDIDO por Sergio el 5-dic; se declara en la memoria, no en pantalla).
PARTIDAS = [
  # (clave, descripcion, unidad, (cap, op, of, peon), rendimiento, id del rendimiento)
  ("cimiento",     "Cimiento corrido (vaciado)",            "m3", (1, 1, 2, 8),    25.0,  "REND-PE-2.01-cimientos"),
  ("sobrecimiento","Sobrecimiento (vaciado)",               "m3", (1, 1, 2, 8),    10.0,  "REND-PE-2.02b-sobrecimiento-15"),
  ("columna",      "Columnas de confinamiento (vaciado)",   "m3", (0.2, 2, 2, 10), 10.0,  "REND-PE-4.06-columnas"),
  ("viga",         "Vigas, soleras y dinteles (vaciado)",   "m3", (0.2, 2, 2, 10), 20.0,  "REND-PE-4.07-vigas-losas-macizas"),
  ("losa",         "Losa de entrepiso (vaciado)",           "m3", (0.3, 3, 2, 11), 25.0,  "REND-PE-4.08-losa-aligerada"),
  ("acero_hab",    "Acero: habilitacion",                   "kg", (0.1, 1, 1, 0),  250.0, "REND-PE-4.13a-acero-habilitacion"),
  ("acero_col",    "Acero: colocacion",                     "kg", (0.1, 1, 1, 0),  250.0, "REND-PE-4.13b-acero-colocacion"),
  ("muro",         "Muro de albanileria",                   "m2", (0.1, 1, 0, 0.5), 8.0,  "REND-PE-5.01-muro-KK-canto"),
  ("contrapiso_n", "Contrapiso: nivelacion y apisonado",    "m2", (0.1, 0, 0, 1),  120.0, "REND-PE-1.05-nivelacion"),
  ("contrapiso_v", "Contrapiso: vaciado",                   "m2", (0.2, 2, 1, 6),  200.0, "REND-PE-2.03b-falso-piso-vaciado"),
  ("contrapiso_r", "Contrapiso: reglado",                   "m2", (0.1, 1, 0, 3),  100.0, "REND-PE-2.03a-falso-piso-reglado"),
  # encofrado: habilitacion, encofrado y desencofrado van por separado en CAPECO
  ("enc_cim_h",  "Encofrado de viga de cimentacion: habilitacion",  "m2", (0.1, 1, 1, 0), 50.0, "REND-PE-3.03a-enc-viga-cim-habilitacion"),
  ("enc_cim_e",  "Encofrado de viga de cimentacion: encofrado",     "m2", (0.1, 1, 1, 0), 10.0, "REND-PE-3.03b-enc-viga-cim-encofrado"),
  ("enc_cim_d",  "Encofrado de viga de cimentacion: desencofrado",  "m2", (0, 0, 1, 2),   35.0, "REND-PE-3.03c-enc-viga-cim-desencofrado"),
  ("enc_sob_h",  "Encofrado de sobrecimiento: habilitacion",        "m2", (0.1, 1, 1, 0), 40.0, "REND-PE-3.01a-enc-sobrecim-habilitacion"),
  ("enc_sob_e",  "Encofrado de sobrecimiento: encofrado",           "m2", (0.1, 1, 1, 0), 14.0, "REND-PE-3.01b-enc-sobrecim-encofrado"),
  ("enc_sob_d",  "Encofrado de sobrecimiento: desencofrado",        "m2", (0, 0, 1, 2),   28.0, "REND-PE-3.01c-enc-sobrecim-desencofrado"),
  ("enc_col_h",  "Encofrado de columnas: habilitacion",             "m2", (0.1, 1, 1, 0), 40.0, "REND-PE-3.08a-enc-columna-habilitacion"),
  ("enc_col_e",  "Encofrado de columnas: encofrado",                "m2", (0.1, 1, 1, 0), 10.0, "REND-PE-3.08b-enc-columna-encofrado"),
  ("enc_col_d",  "Encofrado de columnas: desencofrado",             "m2", (0, 0, 1, 2),   40.0, "REND-PE-3.08c-enc-columna-desencofrado"),
  ("enc_vig_h",  "Encofrado de vigas y dinteles: habilitacion",     "m2", (0.1, 1, 1, 0), 40.0, "REND-PE-3.10a-enc-viga-habilitacion"),
  ("enc_vig_e",  "Encofrado de vigas y dinteles: encofrado",        "m2", (0.1, 1, 1, 0),  9.0, "REND-PE-3.10b-enc-viga-encofrado"),
  ("enc_vig_d",  "Encofrado de vigas y dinteles: desencofrado",     "m2", (0, 0, 1, 2),   36.0, "REND-PE-3.10c-enc-viga-desencofrado"),
  ("enc_los_h",  "Encofrado de losa: habilitacion",                 "m2", (0.1, 1, 1, 0), 75.0, "REND-PE-3.12a-enc-losa-alig-habilitacion"),
  ("enc_los_e",  "Encofrado de losa: encofrado",                    "m2", (0.1, 1, 1, 0), 12.0, "REND-PE-3.12b-enc-losa-alig-encofrado"),
  ("enc_los_d",  "Encofrado de losa: desencofrado",                 "m2", (0, 0, 1, 2),   36.0, "REND-PE-3.12c-enc-losa-alig-desencofrado"),
  # acabados: tarrajeo, cielo raso y derrames
  ("tar_int_p",  "Tarrajeo interior: paneteo",                      "m2", (0.1, 1, 0, 0.333), 34.0, "REND-PE-6.02a-paneteo-interior"),
  ("tar_int_t",  "Tarrajeo interior: tarrajeo",                     "m2", (0.1, 1, 0, 0.5),   20.0, "REND-PE-6.02b-tarrajeo-interior"),
  ("tar_ext_p",  "Tarrajeo exterior: paneteo",                      "m2", (0.1, 1, 0, 0.333), 25.0, "REND-PE-6.03a-paneteo-exterior"),
  ("tar_ext_t",  "Tarrajeo exterior: tarrajeo",                     "m2", (0.1, 1, 0, 0.5),   12.0, "REND-PE-6.03b-tarrajeo-exterior"),
  ("tar_col",    "Tarrajeo de columnas (cara vista)",               "m2", (0.1, 1, 0, 0.333),  8.0, "REND-PE-6.04-tarrajeo-columnas"),
  ("tar_vig",    "Tarrajeo de vigas y dinteles (cara vista)",       "m2", (0.1, 1, 0, 0.333),  6.5, "REND-PE-6.06-tarrajeo-vigas"),
  ("tar_ari",    "Tarrajeo de aristas",                             "ml", (0.1, 1, 0, 0.333), 20.0, "REND-PE-6.05-tarrajeo-aristas"),
  ("tar_der",    "Vestidura de derrames de puertas y ventanas",     "ml", (0.1, 1, 0, 0.333), 18.0, "REND-PE-6.08-vestidura-derrames"),
  ("cielo_p",    "Cielo raso: paneteo y cintas",                    "m2", (0.1, 1, 0, 0.5),   20.0, "REND-PE-7.03a-cielo-raso-paneteo"),
  ("cielo_r",    "Cielo raso: revestimiento",                       "m2", (0.1, 1, 0, 0.5),    6.0, "REND-PE-7.03b-cielo-raso-revestimiento"),
]

# superficies() -> claves de partida (el encofrado va en 3 pasos: habilitacion, encofrado, desencofrado)
ENC = {"cimiento": "enc_cim", "sobrecimiento": "enc_sob", "columna": "enc_col",
       "viga": "enc_vig", "dintel": "enc_vig", "viga_cierre": "enc_vig", "losa": "enc_los"}

# elemento de cantidades() -> clave de partida
ELEM = {
 "PE": {"Cimiento corrido": "cimiento", "Sobrecimiento": "sobrecimiento", "Columnas de confinamiento": "columna",
        "Soleras": "viga", "Dinteles": "viga", "Vigas de cierre": "viga", "Losa de entrepiso": "losa"},
 "CO": {"Viga de cimentación": "cimiento", "Sobrecimiento": "sobrecimiento", "Columnetas": "columna",
        "Vigas de amarre": "viga", "Dinteles": "viga", "Vigas de cierre": "viga", "Losa de entrepiso": "losa"},
}
H_CONTRAPISO = 0.10   # espesor del contrapiso en m (motor/contrapiso.py), para pasar de m3 a m2

FALTA_SIEMPRE = ["excavacion de zanja (la app no calcula el volumen)"]
FALTA_CUBIERTA = "cubierta: teja, correas y cuchillas (CAPECO no trae rendimiento de cubierta liviana)"
FALTA_ALIGERAMIENTO = "aligeramiento del entrepiso (ladrillo de techo o PlacaFacil)"
FALTAN = FALTA_SIEMPRE + [FALTA_CUBIERTA, FALTA_ALIGERAMIENTO]      # todo lo que puede faltar


def _falta(proyecto):
    """Lo que no se cuenta EN ESTA casa: con techo de losa no hay correas ni cuchillas, y una losa maciza (o una
    casa de 1 piso con techo liviano, que no tiene entrepiso) no lleva aligeramiento. Sin proyecto, todo."""
    if proyecto is None:
        return list(FALTAN)
    from app import modelo3d as M
    out = list(FALTA_SIEMPRE)
    if proyecto.get("tipo_cubierta", "liviana") == "liviana":
        out.append(FALTA_CUBIERTA)
    hay_losa = proyecto["pisos"] > 1 or proyecto.get("tipo_cubierta") == "losa_concreto"
    if hay_losa and M._tipo_losa(proyecto)[0] != "maciza":
        out.append(FALTA_ALIGERAMIENTO)
    return out


def mano_obra(proyecto, pais, cant=None, dia=None, sup=None):
    from app import cantidades as C
    q = cant or C.cantidades(proyecto)
    dia = dia or (costo_dia_pe() if pais == "PE" else costo_dia_co())
    cantidades_por_partida = {}

    def mas(clave, n):
        cantidades_por_partida[clave] = cantidades_por_partida.get(clave, 0.0) + n

    sin_partida = []
    for c in q["concreto"]:
        k = ELEM[pais].get(c["elemento"])
        if k:
            mas(k, c["m3"])
        elif "ontrapiso" in c["elemento"]:
            a = c["m3"] / H_CONTRAPISO
            for kk in ("contrapiso_n", "contrapiso_v", "contrapiso_r"):
                mas(kk, a)
        else:
            sin_partida.append(c["elemento"])
    mas("acero_hab", q["acero"]["total_kg_con_desperdicio"])
    mas("acero_col", q["acero"]["total_kg_con_desperdicio"])
    mas("muro", q["ladrillo"]["area_muro_m2"])

    if sup is None and proyecto is not None:
        import superficies as S
        sup = S.superficies(proyecto)
    if sup:
        for g, m2 in sup["encofrado_m2"].items():
            for paso in ("h", "e", "d"):
                mas(ENC[g] + "_" + paso, m2)
        mas("tar_int_p", sup["muro_interior_m2"]); mas("tar_int_t", sup["muro_interior_m2"])
        mas("tar_ext_p", sup["muro_exterior_m2"]); mas("tar_ext_t", sup["muro_exterior_m2"])
        mas("tar_col", sup["cara_vista_m2"].get("columna", 0.0))
        mas("tar_vig", sup["cara_vista_m2"].get("viga", 0.0) + sup["cara_vista_m2"].get("dintel", 0.0))
        mas("tar_ari", sup["aristas_ml"]); mas("tar_der", sup["derrames_ml"])
        mas("cielo_p", sup["cielo_raso_m2"]); mas("cielo_r", sup["cielo_raso_m2"])

    filas, total, dias = [], 0.0, 0.0
    grupos = {}
    for clave, desc, unidad, (cap, op, of, peon), rend, rid in PARTIDAS:
        n = cantidades_por_partida.get(clave)
        if not n:
            continue
        costo_cuadrilla = cap * dia["capataz"] + op * dia["operario"] + of * dia["oficial"] + peon * dia["peon"]
        d = n / rend
        sub = costo_cuadrilla * d
        total += sub
        dias += d
        g = "acabados" if clave.startswith(("tar_", "cielo_")) else "obra gris"
        grupos[g] = grupos.get(g, 0.0) + sub
        filas.append({"partida": desc, "grupo": g, "unidad": unidad, "cantidad": round(n, 2), "rendimiento": rend,
                      "cuadrilla": {"capataz": cap, "operario": op, "oficial": of, "peon": peon},
                      "dias_cuadrilla": round(d, 2), "costo_unitario": round(costo_cuadrilla / rend, 2),
                      "subtotal": round(sub), "rendimiento_id": rid})
    return {"pais": pais, "moneda": "PEN" if pais == "PE" else "COP", "costo_dia_hombre": dia,
            "decisiones": dict(DECISIONES) if pais == "CO" else {},
            "filas": filas, "total": round(total), "dias_cuadrilla": round(dias, 1),
            "por_grupo": {k: round(v) for k, v in grupos.items()},
            "elementos_sin_partida": sin_partida, "falta_por_no_tener_cantidad": _falta(proyecto),
            "nota_acabados": ("El grupo 'acabados' son tarrajeo, aristas, derrames y cielo raso; desde el 4-dic su "
                              "material (cemento y arena fina de revoque) sí está en la lista de compra."),
            "advertencia": ("ESTIMACIÓN de mano de obra, sin aprobar. Rendimientos de CAPECO (Lima y Callao, "
                            "cuadrilla de edificio, no de autoconstrucción). No incluye equipo, herramienta, "
                            "gastos generales, utilidad ni impuestos.")}


def imprimir(r):
    print(f"\n=== MANO DE OBRA — {r['pais']} ({r['moneda']}) ===")
    print("costo día-hombre:", ", ".join(f"{k} {v:,.2f}" for k, v in r["costo_dia_hombre"].items()))
    print(f"{'partida':40} {'cantidad':>10} {'u':3} {'rend':>7} {'días':>7} {'$/u':>12} {'subtotal':>14}")
    for f in r["filas"]:
        print(f"{f['partida'][:40]:40} {f['cantidad']:>10,.2f} {f['unidad']:3} {f['rendimiento']:>7,.0f} "
              f"{f['dias_cuadrilla']:>7,.2f} {f['costo_unitario']:>12,.2f} {f['subtotal']:>14,.0f}")
    for g, v in sorted(r["por_grupo"].items()):
        print(f"{'subtotal ' + g:40} {'':10} {'':3} {'':7} {'':7} {'':12} {v:>14,.0f}")
    print(f"{'TOTAL':40} {'':10} {'':3} {'':7} {r['dias_cuadrilla']:>7,.1f} {'':12} {r['total']:>14,.0f}")
    print("falta (la app no calcula la cantidad):", "; ".join(r["falta_por_no_tener_cantidad"]))


def _autoprueba():
    import importlib.util
    from app import modelo3d as M, cantidades as C
    # 1. la estructura reproduce la tabla de CAPECO de 2003 (pág. 81): DH 81,07 / 73,33 / 66,00
    rb03 = {"operario": 29.09, "oficial": 26.26, "peon": 23.33}
    d03 = costo_dia_pe(rb03, LS_2003, MOVILIDAD_2003, OVEROL)
    assert abs(d03["operario"] - 81.07) < 0.02, d03
    assert abs(d03["oficial"] - 73.33) < 0.02 and abs(d03["peon"] - 66.00) < 0.02, d03
    # 2. el día-hombre de 2026 guarda la misma proporción con el jornal básico
    d26 = costo_dia_pe()
    assert 2.5 < d26["operario"] / RB_2026["operario"] < 2.9, d26
    print("costo día-hombre 2003 (CAPECO):", d03, "— coincide con la tabla del libro")
    print("costo día-hombre 2026 (jornales nuevos, sin IES, movilidad supuesta):", d26)

    spec = importlib.util.spec_from_file_location("lc", str(RAIZ / "06_costos" / "lista_compra.py"))
    lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
    for pais in ("PE", "CO"):
        p = M.ejemplo(pais)
        q = C.cantidades(p)
        r = mano_obra(p, pais, cant=q)
        assert not r["elementos_sin_partida"], r["elementos_sin_partida"]
        # 3. el total es la suma de los subtotales
        assert abs(sum(f["subtotal"] for f in r["filas"]) - r["total"]) < len(r["filas"])
        imprimir(r)
        if pais == "CO":
            mat = lc.lista(p, "CO", cant=q)["total_con_precio"]
            gris, acab = r["por_grupo"]["obra gris"], r["por_grupo"]["acabados"]
            print(f"   materiales {mat:,.0f} + mano de obra {r['total']:,.0f} = {mat + r['total']:,.0f} COP "
                  f"({100 * r['total'] / (mat + r['total']):.0f} % mano de obra) · "
                  f"{(mat + r['total']) / 96:,.0f} COP/m² en 96 m²")
            print(f"   mano de obra: obra gris {gris:,.0f} + acabados {acab:,.0f} COP")
    for k, v in DECISIONES.items():
        print(f"decidido (Sergio 5-dic) · {k}: {v}")
    # la decision va en el resultado de Colombia y no en el de Peru
    assert mano_obra(M.ejemplo("CO"), "CO")["decisiones"], "CO sin decisiones"
    assert not mano_obra(M.ejemplo("PE"), "PE")["decisiones"], "PE no usa el jornal del IDU"
    # el escalado 8/7 sigue dando lo que dice la decision
    d = costo_dia_co()
    assert round(d["oficial"]) == 138528 and round(d["peon"]) == 111330, d
    print("\nautoprueba de mano_obra: OK")


if __name__ == "__main__":
    _autoprueba()
