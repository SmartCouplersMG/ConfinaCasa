"""Losa de contrapiso (losa sobre el terreno) de una vivienda de 1–2 pisos: GUÍA ILUSTRATIVA, NO NORMA.

Pedido de Sergio (3-dic-2026). Ni el Título E de la NSR-10 ni la E.070 fijan espesor, concreto, juntas ni base de la
losa de contrapiso; lo único normativo (y aprobado) es que en Colombia va aislada del sobrecimiento (NSR-10 E.2.2.5).
Los demás valores son ilustrativos, guiados por guías y códigos del ACI que están en el vault de Sergio; cada valor
lleva `fuente` (documento y sección) y `origen: "ilustrativo"`.

Perú (decisión de Sergio, 3-dic-2026: "usa la E.070"): la E.070 no regula el contrapiso y la E.060 8.12.1 solo dice que
el falso piso no es sección resistente salvo que sea monolítico. `contrapiso("PE")` NO da cifras del ACI: devuelve solo
la clave `no_regulado` (valor None, origen "no regulado": lo define el ingeniero). Sin espesor, juntas ni verificación.

Fuentes (rutas del vault):
  ACI 332-10  : 00_DOCUMENTOS/10_NORMAS/03-ACI/ACI-332-Residencial/ACI-332-10.pdf, cap. 10 (págs. 17–18, leídas de la
                imagen el 3-dic-2026) y Tabla 5.1; nota 00_CONOCIMIENTO/10_NORMAS/ACI 332-10 - Residential Code ... .md
  ACI 302.1R-15: nota 00_CONOCIMIENTO/10_NORMAS/ACI 302.1R-15 - Guía para la Construcción de Losas y Pisos ... .md
  ACI 360R-06/10: notas 00_CONOCIMIENTO/10_NORMAS/ACI 360R-06 - Diseno de Losas sobre Terreno.md y ACI 360R-10 ... .md
  ACI 224.3R-95: nota 00_CONOCIMIENTO/10_NORMAS/ACI 224.3R-95 - Juntas en Construcciones de Concreto.md
  ASCE 7-22   : nota 00_CONOCIMIENTO/10_NORMAS/ASCE 7-22 - Reduccion de Cargas Vivas, ... (parte_004).md, §4.10.1

Uso:
    import contrapiso
    c = contrapiso.contrapiso("CO")            # dict de valores {clave: {valor, unidad, texto, fuente, origen}}
    v = contrapiso.verificar(c)                # Westergaard, carga interior (ilustrativo)
    python -I -X utf8 motor/contrapiso.py      # autoprueba
"""
import math

IN = 25.4            # mm por pulgada
FT = 0.3048          # m por pie
PSI = 0.00689476     # MPa por psi
ESTADO = "ilustrativo"
ESTADO_NORMA = "norma (pasaje aprobado)"   # origen del valor; no es un estado del motor
NO_REGULADO = "no regulado"

# ACI 332-10 Tabla 10.1 — separación máxima de juntas de contracción sin refuerzo (pies), por espesor h (pulgadas):
# (h_in, agregado < 3/4 in, agregado ≥ 3/4 in). Leída de la imagen de la pág. 17.
TABLA_10_1 = ((3.5, 8, 10), (4.5, 10, 13), (5.5, 12, 15))
A332 = "ACI 332-10"


def _v(valor, unidad, texto, fuente):
    return {"valor": valor, "unidad": unidad, "texto": texto, "fuente": fuente, "origen": ESTADO}


def separacion_juntas(h_mm, agregado_mm=19):
    """Separación máxima (m) de juntas de contracción sin refuerzo, ACI 332-10 Tabla 10.1. Entre filas se toma la fila de
    espesor menor (lado seguro); por encima de 5,5 in, la última fila. None si h < 3,5 in (fuera de la tabla)."""
    h_in = h_mm / IN
    filas = [f for f in TABLA_10_1 if f[0] <= h_in + 1e-9]
    if not filas:
        return None
    f = filas[-1]
    pies = f[2] if agregado_mm >= 19 - 1e-9 else f[1]        # 3/4 in = 19 mm (tamaño comercial)
    return round(pies * FT, 2)


def refuerzo_minimo(sep_m, h_mm):
    """Cuantía mínima en las dos direcciones (fracción del área bruta) según ACI 332-10 10.6.2: 0 hasta 24h,
    interpolación lineal 0,1 % (24h) a 0,5 % (100h), 0,5 % por encima de 100h."""
    r = sep_m * 1000 / h_mm
    if r <= 24:
        return 0.0
    if r >= 100:
        return 0.005
    return 0.001 + (0.005 - 0.001) * (r - 24) / (100 - 24)


def contrapiso(pais="CO", h_mm=100, fc_MPa=17.5, agregado_mm=19, sep_juntas_m=None, suelo_humedo=False,
               acabado_sensible=False):
    """Valores ilustrativos de la losa de contrapiso. `sep_juntas_m` (opcional) > Tabla 10.1 pide malla (10.6.2).
    Perú: solo {"no_regulado": ...} (ver el encabezado)."""
    if pais == "PE":
        return {"no_regulado": {"valor": None, "unidad": "—", "origen": NO_REGULADO,
                                "texto": "La E.070 no regula la losa de contrapiso (falso piso): espesor, concreto, juntas y base "
                                         "los define el ingeniero. La E.060 8.12.1 solo dice que no se cuenta como sección "
                                         "resistente salvo que se vacíe monolítica con lo que la soporta.",
                                "fuente": "E.070-2006 (no lo regula); E.060-2009 8.12.1"}}
    if h_mm < 3.5 * IN - 1e-6:
        raise ValueError(f"h = {h_mm} mm < 89 mm: menos que el mínimo de ACI 332-10 10.4 (3,5 in)")
    s_tab = separacion_juntas(h_mm, agregado_mm)
    s = sep_juntas_m or s_tab
    rho = refuerzo_minimo(s, h_mm) if s > s_tab + 1e-9 else 0.0
    prof = max(h_mm / 4, 25.0)
    c = {
        "espesor_mm": _v(h_mm, "mm", f"Espesor de la losa {h_mm} mm (mínimo 3,5 in = 89 mm; se usa {h_mm} mm).",
                         f"{A332} §10.4"),
        "concreto_fc_MPa": _v(fc_MPa, "MPa", f"Concreto f'c ≥ {fc_MPa:g} MPa (2 500 psi = {2500 * PSI:.1f} MPa para losas "
                              "sobre terreno sin exposición severa).", f"{A332} Tabla 5.1"),
        "agregado_max_mm": _v(agregado_mm, "mm", f"Tamaño máximo del agregado {agregado_mm} mm (supuesto; define la "
                              "columna de la Tabla 10.1).", f"{A332} Tabla 10.1"),
        "juntas_contraccion_m": _v(s, "m", f"Juntas de contracción a {s:.2f} m como máximo en las dos direcciones "
                                   f"(Tabla 10.1: {s_tab:.2f} m sin refuerzo para h = {h_mm} mm y agregado "
                                   f"{'≥' if agregado_mm >= 19 else '<'} 19 mm; entre filas se toma la de menor espesor).",
                                   f"{A332} §10.5.2 (b) y Tabla 10.1"),
        "relacion_pano_max": _v(1.5, "—", "Paños entre juntas con relación largo/ancho ≤ 1,5.", f"{A332} §10.5.2 (c)"),
        "profundidad_junta_mm": _v(round(prof), "mm", f"Profundidad de la junta ≥ h/4 = {h_mm / 4:.0f} mm y ≥ 25 mm; "
                                   "cortar con disco antes del endurecimiento final.",
                                   f"{A332} §10.5.2 (d)-(e); ACI 302.1R-15 (corte ≥ 25 mm); ACI 224.3R-95 (≥ 1/4 del espesor)"),
        "junta_aislamiento": _v(10, "mm", "Junta de aislamiento en todo el espesor contra muros, sobrecimientos, columnas y "
                                "tuberías que atraviesan la losa, con relleno premoldeado compresible de al menos 3/8 in "
                                "(≈ 10 mm).", f"{A332} §10.5.3 y R10.5.3"),
        "refuerzo": _v(rho, "fracción de Ag",
                       "Sin refuerzo: las juntas cumplen la Tabla 10.1." if rho == 0 else
                       f"Malla en las dos direcciones con cuantía ≥ {rho * 100:.2f} % ({rho * h_mm * 1000:.0f} mm²/m) "
                       f"por juntas a {s:.2f} m (> Tabla 10.1); en los 2/3 superiores, recubrimiento 3/4 in (≈ 20 mm).",
                       f"{A332} §10.6.1 y §10.6.2"),
        "base_granular_mm": _v(100, "mm", "Base de 100 mm (4 in) de arena, grava o triturado limpio y bien gradado que "
                               "pase el tamiz de 2 in (50 mm), sobre la subrasante preparada.", f"{A332} §10.2.2"),
        "relleno": _v(610, "mm", "Relleno compactado y uniforme, sin materia orgánica; espesor máximo 24 in (610 mm) de "
                      "arena o grava limpia u 8 in (200 mm) de otros suelos adecuados, salvo aprobación.", f"{A332} §10.2.1"),
        "barrera_vapor": _v(bool(suelo_humedo or acabado_sensible), "—",
                            ("Barrera o retardador de vapor de permeancia ≤ 0,1 perms (ASTM E1745) en contacto directo bajo "
                             "la losa: " + ("RECOMENDADA (suelo húmedo o acabado sensible a la humedad)."
                                            if suelo_humedo or acabado_sensible else
                                            "opcional; se pone si el piso final es sensible a la humedad (madera, vinilo) "
                                            "o el suelo es húmedo.")),
                            "ACI 302.1R-15 (barrera/retardador de vapor); ACI 332-10 R10.1 remite al código general"),
        "aislada_del_sobrecimiento": _v(True, "—",
                                        "La losa de contrapiso se aísla lateralmente del sobrecimiento, no se conecta a la "
                                        "cimentación ni se cuenta como parte de ella." if pais == "CO" else
                                        "La losa no forma parte de la cimentación: se aísla de sobrecimientos y muros "
                                        "(junta de aislamiento).",
                                        "NSR-10 E.2.2.5 (pasaje aprobado NSR10-TituloE#E.2.2.5)" if pais == "CO" else
                                        f"{A332} R10.5.3"),
    }
    if pais == "CO":
        c["aislada_del_sobrecimiento"]["origen"] = ESTADO_NORMA
        c["aislada_del_sobrecimiento"]["pasaje"] = "NSR10-TituloE#E.2.2.5"
    return c


def verificar(c, P_kN=13.35, lado_mm=114, k_MPa_m=27.0, q_kN_m2=None, FS=2.0, nu=0.15):
    """Verificación ILUSTRATIVA de la losa con una carga concentrada interior (Westergaard 1926, fórmula de Bradbury):
        σ = 0,316 P / h² · [4 log10(ℓ / b) + 1,069],  ℓ = (E h³ / (12 (1 − ν²) k))^¼
        b = √(1,6 a² + h²) − 0,675 h si a < 1,724 h; si no, b = a      (a = radio del círculo de igual área)
    contra MOR / FS con MOR = 0,75 √f'c (MPa). Carga por defecto: gato o rueda en garaje de vehículos de pasajeros,
    13,35 kN en 114 × 114 mm (ASCE 7-22 §4.10.1). E = 4 700 √f'c (E.060 8.5 = C.8.5.1). k = 27 MPa/m (≈ 100 pci,
    subrasante media: supuesto). FS entre 1,4 y 2,0 (ACI 360R-06): se toma 2,0 (lado seguro). La carga repartida de
    vivienda sobre una losa apoyada en todo el terreno no la flexiona: solo se informa la presión sobre la subrasante."""
    h = float(c["espesor_mm"]["valor"])
    fc = float(c["concreto_fc_MPa"]["valor"])
    E = 4700 * math.sqrt(fc)
    k = k_MPa_m / 1000                                     # N/mm³
    ell = (E * h ** 3 / (12 * (1 - nu ** 2) * k)) ** 0.25  # mm
    a = math.sqrt(lado_mm ** 2 / math.pi)
    b = math.sqrt(1.6 * a ** 2 + h ** 2) - 0.675 * h if a < 1.724 * h else a
    P = P_kN * 1000
    sigma = 0.316 * P / h ** 2 * (4 * math.log10(ell / b) + 1.069)
    MOR = 0.75 * math.sqrt(fc)
    adm = MOR / FS
    out = {"E_MPa": round(E), "ell_mm": round(ell), "a_mm": round(a, 1), "b_mm": round(b, 1), "P_kN": P_kN,
           "sigma_MPa": round(sigma, 3), "MOR_MPa": round(MOR, 3), "FS": FS, "admisible_MPa": round(adm, 3),
           "relacion": round(sigma / adm, 3), "pasa": sigma <= adm, "k_MPa_m": k_MPa_m, "origen": ESTADO,
           "fuente": "Westergaard 1926 (ACI 360R-10 §: radio de rigidez relativa ℓ); MOR 0,75√f'c y FS 1,4–2,0 (ACI 360R-06); "
                     "carga 13,35 kN en 114 × 114 mm (ASCE 7-22 §4.10.1); E = 4 700√f'c (E.060 8.5)"}
    if q_kN_m2 is not None:
        out["q_kN_m2"] = q_kN_m2
        out["nota_q"] = (f"Carga repartida {q_kN_m2:g} kN/m² + peso propio {24 * h / 1000:.2f} kN/m²: la toma la subrasante "
                         "directamente (sin flexión de la losa); la subrasante debe ser uniforme y compactada.")
    return out


def espesor_que_pasa(P_kN=13.35, pais="CO", h_max=200, **kw):
    """Menor espesor (múltiplo de 10 mm, desde 100 mm) que pasa `verificar` con la carga P; None si ninguno hasta h_max
    o si el país no tiene guía (Perú)."""
    if pais != "CO":
        return None
    for h in range(100, h_max + 1, 10):
        if verificar(contrapiso(pais, h_mm=h), P_kN=P_kN, **kw)["pasa"]:
            return h
    return None


def _autoprueba():
    assert separacion_juntas(89) == round(10 * FT, 2) and separacion_juntas(89, 12) == round(8 * FT, 2)
    assert separacion_juntas(100) == round(10 * FT, 2)                 # 3,94 in: fila de 3,5 in (lado seguro)
    assert separacion_juntas(140, 12) == round(12 * FT, 2) and separacion_juntas(200) == round(15 * FT, 2)
    assert separacion_juntas(80) is None
    assert refuerzo_minimo(2.4, 100) == 0.0 and refuerzo_minimo(10.0, 100) == 0.005
    assert abs(refuerzo_minimo(6.2, 100) - 0.003) < 1e-12                # 62h: mitad entre 24h y 100h
    c = contrapiso("CO")
    for k, v in c.items():
        assert v["fuente"] and v["origen"] and v["texto"], k
        assert v["origen"] == ESTADO or k == "aislada_del_sobrecimiento", k
    assert c["aislada_del_sobrecimiento"]["pasaje"] == "NSR10-TituloE#E.2.2.5"
    assert c["refuerzo"]["valor"] == 0.0 and c["profundidad_junta_mm"]["valor"] == 25
    assert contrapiso("CO", sep_juntas_m=4.5)["refuerzo"]["valor"] > 0.001
    m = contrapiso("PE")
    assert set(m) == {"no_regulado"} and m["no_regulado"]["valor"] is None and m["no_regulado"]["origen"] == NO_REGULADO
    assert espesor_que_pasa(pais="PE") is None
    try:
        contrapiso("CO", h_mm=75)
        raise AssertionError("debió rechazar 75 mm")
    except ValueError:
        pass
    v = verificar(c, q_kN_m2=1.8)
    # a mano: E = 4700√17,5 = 19 662; ℓ = (19662·10⁶/(12·0,9775·0,027))^¼ ≈ 762 mm
    assert abs(v["ell_mm"] - (19662 * 1e6 / (12 * 0.9775 * 0.027)) ** 0.25) < 2, v
    assert v["sigma_MPa"] > 0 and v["admisible_MPa"] == round(0.75 * math.sqrt(17.5) / 2, 3)
    assert verificar(contrapiso("CO", h_mm=150))["sigma_MPa"] < v["sigma_MPa"]   # más espesor, menos esfuerzo
    hp = espesor_que_pasa()
    assert hp and verificar(contrapiso("CO", h_mm=hp))["pasa"] and not verificar(contrapiso("CO", h_mm=hp - 10))["pasa"]
    print(f"contrapiso: autoprueba OK — h 100 mm, juntas {c['juntas_contraccion_m']['valor']} m, "
          f"σ = {v['sigma_MPa']} MPa vs {v['admisible_MPa']} MPa ({'pasa' if v['pasa'] else 'no pasa'}); con rueda de garaje pasa desde {hp} mm")


if __name__ == "__main__":
    _autoprueba()
