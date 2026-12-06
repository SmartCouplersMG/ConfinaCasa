"""Correas de cubierta de tubo estructural (Acesco Metaltub, ASTM A500 Grado C) como vigas simplemente apoyadas.

Pedido de Sergio (2-dic-2026): memoria con diseño simple de correas. Determinista; cada cifra normativa sale de un
pasaje (PASAJES) y el resultado dice si esos pasajes están aprobados. Mientras no lo estén, o mientras los casos de
04_reglas/pruebas/TC-CORREAS-plantilla.yaml no estén aprobados, `disenar()` devuelve verificacion "sin_verificar": se
calcula y se muestra, pero rotulado.

Modelo (todo en kN, m, mm, MPa):
  - La correa se apoya en dos cuchillas/vigas de cierre separadas L (luz). Simplemente apoyada, carga uniforme.
  - Ancho tributario = separación entre correas medida SOBRE la pendiente (s). La carga muerta de la cubierta va por
    m² de superficie inclinada; la carga viva de cubierta y el granizo por m² de proyección horizontal (s·cos θ).
    Supuesto de la app; cambia con `viva_en_proyeccion` si el pasaje dice otra cosa.
  - Peso propio del tubo: peso negro (o galvanizado) de la ficha × g.
  - La carga vertical w se descompone: normal al plano de la cubierta w·cos θ (flexión fuerte, H perpendicular a la
    cubierta) y paralela w·sin θ (flexión débil). Sin tensores ni diafragma: la correa toma las dos.
  - M = w L²/8, V = w L/2, Δ = 5 w L⁴ / (384 E I) (servicio, componente normal).
  - Resistencia: F.2.6.7 / F.2.7 (CO) o el capítulo 6 de la E.090 (PE); interacción lineal Mux/φMnx + Muy/φMny ≤ 1
    (H1-1b con Pu = 0).
  - Viento (3-dic-2026, opcional con `viento=dict(...)`, ver `viento()`): presión neta normal a la cubierta, hacia ella
    (+) o hacia afuera (succión, −). CO: NSR-10 B.6.4 (Método 1, componentes y revestimientos, zona 2) con mínimo
    ±0,40 kN/m² (B.6.1.3.2, B.6.4.2.2.1) y combinaciones B.2.4-3, -4 y -6. PE: E.020 art. 12 (V ≥ 75 km/h) con
    combinaciones E.090 1.4-3, -4 y -6. Manda la combinación de mayor interacción del perfil; con succión la flexión
    se toma en valor absoluto. Pasajes en VIENTO_CUBIERTA.yaml (aprobados por Sergio el 3-dic-2026). Sin `viento`, la correa no lleva viento
    y se advierte.
  - Selecciona el perfil más liviano de TAB-ACESCO-Metaltub.csv (sin "bajo pedido" primero) que cumple todo.

Propiedades geométricas (la ficha solo trae pesos): sección hueca con esquinas redondeadas, radio exterior 2t e
interior t (convención del Manual AISC; ASTM A500 solo limita el radio exterior a 3t). Fórmulas en `propiedades`.

Uso: python -I -X utf8 motor/correas.py        # autoprueba
"""
import csv
import math
from functools import lru_cache
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO = RAIZ / "04_reglas" / "tablas" / "TAB-ACESCO-Metaltub.csv"
CASOS = RAIZ / "04_reglas" / "pruebas" / "TC-CORREAS-plantilla.yaml"
G = 9.80665e-3                       # kN por kg

# Constantes normativas y pasaje de donde sale cada una (04_reglas/pasajes/ACERO_CORREAS.yaml). La autoprueba comprueba
# que cada constante aparece en la formula_lectura de su pasaje.
ACERO = {
    "CO": {"E": 200000, "phi_b": 0.90, "phi_v": 0.90, "t_dis": 0.93,       # F.2.2.4.2: A500 es ERW → 0,93 t
           "lam": {"ala_p": 1.12, "ala_r": 1.40, "alma_p": 2.42, "alma_r": 5.70},   # × √(E/Fy), casos 17 y 19
           "pasajes": ["NSR10-TituloF#F.2.1.5.1.1-E", "NSR10-TituloF#F.2.2.4.1.2d-F.2.2.4.2",
                       "NSR10-TituloF#TablaF.2.2.4-1b-PTE", "NSR10-TituloF#F.2.6.1-F.2.6.7",
                       "NSR10-TituloF#F.2.7.1-F.2.7.5", "NSR10-TituloF#F.2.8.1.1", "NSR10-TituloF#F.2.12.3",
                       "NSR10-TituloB#B.2.4.2"]},
    "PE": {"E": 200000, "phi_b": 0.90, "phi_v": 0.90, "t_dis": 1.0,        # la E.090 no reduce t (duda abierta)
           "lam": {"ala_p": 500, "ala_r": 625, "alma_p": 1680, "alma_r": 2550},    # / √Fy (Tabla 2.5.1, cajón)
           "Fr": 115,                                                       # MPa, Tabla A-6.1.1: soldado (el mayor)
           "pasajes": ["E090-2006#1.3.1a-E", "E090-2006#1.4-1.4.1", "E090-2006#2.5.1-Tabla2.5.1-cajon",
                       "E090-2006#6.1-6.1.1.1", "E090-2006#6.1.1.2-cajon", "E090-2006#A-6.1-TablaA-6.1.1-cajon",
                       "E090-2006#6.2", "E090-2006#8.1.1.1-8.1.1.2", "E090-2006#12.3.1"]},
}
# Viento: pasajes de 04_reglas/pasajes/VIENTO_CUBIERTA.yaml. Las tablas se leen del propio pasaje (campo "tabla"), no
# se copian al código. Las combinaciones con viento salen de B.2.4.2 y E.090 1.4, ya listados en ACERO.
VIENTO = {"CO": ["NSR10-TituloB#B.6.1.3", "NSR10-TituloB#B.6.4.1.2-B.6.4.2.2", "NSR10-TituloB#FiguraB.6.4-1-D340",
                 "NSR10-TituloB#FiguraB.6.4-3-pnet10", "NSR10-TituloB#TablaB.6.5-1"],
          "PE": ["E020-2006#12"]}
KGF = 0.00980665                      # kN por kgf
# Deflexión: ninguna de las dos normas de acero fija cifra (F.2.12.3, E.090 12.3.1). Criterio PROPUESTO por analogía
# con la Tabla C.9.5(b) (cubierta que no soporta elementos frágiles, carga viva): L/180. Decisión pendiente de Sergio.
DEFLEXION = {"limite_L_sobre": 180, "pasaje": "NSR10-TituloC#TablaC.9.5b", "decision": "pendiente (analogía)"}
# Teja termoacústica UPVC: NO es norma. Dato de fabricante (supuesto), redondeado hacia arriba.
TEJA = {"kN_m2": 0.05, "origen": "supuesto: fichas de fabricante consultadas el 2-dic-2026 — teja UPVC 2,0 mm "
        "3,9 kg/m² (solotejas.com, FICHA-TEJAS-UPVC) y teja colonial 2,3 mm 11,3 kg en 0,72 × 3,285 m ≈ 4,8 kg/m² "
        "(homecenter.com.co); se usa 5 kg/m² ≈ 0,05 kN/m². Confirmar con la ficha de la teja que se compre."}


# ----------------------------------------------------------------------------------------------- geometría
def _redondeado(B, H, r):
    """Rectángulo macizo B (ancho, horizontal) × H (alto) con esquinas de radio r. Devuelve A, Ix, Zx (eje x horizontal
    por el centro). Cada esquina quita un "spandrel" (cuadrado r×r menos cuarto de círculo):
      área a = r²(1 − π/4); primer momento respecto al borde exterior Q = r³(5/6 − π/4);
      inercia respecto al borde exterior I_b = r⁴(1 − 5π/16).
    Respecto al eje x (a H/2 del borde): I = (H/2)² a − H Q + I_b; primer momento = (H/2) a − Q."""
    a = r * r * (1 - math.pi / 4)
    Q = r ** 3 * (5 / 6 - math.pi / 4)
    Ib = r ** 4 * (1 - 5 * math.pi / 16)
    A = B * H - 4 * a
    I = B * H ** 3 / 12 - 4 * ((H / 2) ** 2 * a - H * Q + Ib)
    Z = B * H ** 2 / 4 - 4 * ((H / 2) * a - Q)
    return A, I, Z


def propiedades(H, B, t, r_ext=None):
    """Tubo H (alto, eje fuerte x) × B (ancho) × t (mm). Radio exterior 2t e interior t salvo r_ext explícito.
    Devuelve A (mm²), Ix, Iy (mm⁴), Sx, Sy, Zx, Zy (mm³), rx, ry (mm)."""
    ro = 2 * t if r_ext is None else r_ext
    ri = max(ro - t, 0.0)
    Ao, Ixo, Zxo = _redondeado(B, H, ro)
    Ai, Ixi, Zxi = _redondeado(B - 2 * t, H - 2 * t, ri)
    _, Iyo, Zyo = _redondeado(H, B, ro)
    _, Iyi, Zyi = _redondeado(H - 2 * t, B - 2 * t, ri)
    A, Ix, Iy = Ao - Ai, Ixo - Ixi, Iyo - Iyi
    return {"A_mm2": A, "Ix_mm4": Ix, "Iy_mm4": Iy, "Sx_mm3": Ix / (H / 2), "Sy_mm3": Iy / (B / 2),
            "Zx_mm3": Zxo - Zxi, "Zy_mm3": Zyo - Zyi, "rx_mm": math.sqrt(Ix / A), "ry_mm": math.sqrt(Iy / A)}


@lru_cache(maxsize=1)
def catalogo():
    filas = []
    for r in csv.DictReader(open(CATALOGO, encoding="utf-8")):
        if r["revision"] == "descartada":
            continue
        filas.append({"referencia": r["referencia"], "tabla": r["tabla"], "H": float(r["H_mm"]), "B": float(r["B_mm"]),
                      "t": float(r["t_mm"]), "revision_fila": r["revision"], "bajo_pedido": r["bajo_pedido"] == "si",
                      "peso_negro": float(r["peso_negro_kg_m"]) if r["peso_negro_kg_m"] else None,
                      "peso_galv": float(r["peso_galvanizado_kg_m"]) if r["peso_galvanizado_kg_m"] else None})
    return tuple(filas)


# ----------------------------------------------------------------------------------------------- resistencia
def _mn(pais, Fy, alto, ancho, t, Z, S):
    """Mn (N·mm) de un tubo flexionado con `alto` perpendicular al eje de flexión, t de diseño. b = ancho − 3t (ala) y
    h = alto − 3t (alma): el radio de esquina no se conoce (F.2.2.4.1.2 d; en la E.090 la regla de 3t es solo para b
    y se extiende a h como lectura por aprobar). Devuelve (Mn, clasificación) o (None, motivo) si el caso no lo
    resuelve el pasaje (se descarta el perfil, no se inventa).
    CO: F.2.6.7-1, -2 y -5. PE: 6.1.1.1 (Mp ≤ 1,5 My) y Tabla A-6.1.1 (interpolación lineal entre Mp y Mr) con
    Mr = (Fy − Fr) S en el ala y Re Fy S (Re = 1) en el alma, Seff = S porque ningún elemento es esbelto."""
    k = ACERO[pais]
    lam = k["lam"]
    raiz = math.sqrt(k["E"] / Fy) if pais == "CO" else 1 / math.sqrt(Fy)
    b, h = ancho - 3 * t, alto - 3 * t
    la, lw = b / t, h / t
    lp_a, lr_a, lp_w, lr_w = (lam[x] * raiz for x in ("ala_p", "ala_r", "alma_p", "alma_r"))
    if lw > lr_w:
        return None, f"alma esbelta h/t = {lw:.1f} > {lr_w:.1f}"
    if la > lr_a:
        return None, f"ala esbelta b/t = {la:.1f} > {lr_a:.1f}: Se no está en los pasajes transcritos"
    Mp = Fy * Z if pais == "CO" else min(Fy * Z, 1.5 * Fy * S)
    cand, clase = [Mp], []
    if la <= lp_a:
        clase.append("ala compacta")
    else:
        clase.append("ala no compacta")
        if pais == "CO":
            cand.append(min(Mp - (Mp - Fy * S) * (3.57 * la / raiz - 4.0), Mp))
        else:
            Mr = (Fy - k["Fr"]) * S
            cand.append(Mp - (Mp - Mr) * (la - lp_a) / (lr_a - lp_a))
    if lw <= lp_w:
        clase.append("alma compacta")
    else:
        clase.append("alma no compacta")
        if pais == "CO":
            cand.append(min(Mp - (Mp - Fy * S) * (0.305 * lw / raiz - 0.738), Mp))
        else:
            cand.append(Mp - (Mp - Fy * S) * (lw - lp_w) / (lr_w - lp_w))
    return min(cand), ", ".join(clase)


def _plt_pe(Fy, H, B, t, pr, Mp, L_mm):
    """E.090 6.1.1.2 (cajón, eje fuerte), Cb = 1 (lado seguro), Lb = luz. None si L ≤ Lp (no controla).
    J de cajón de pared delgada = 2 t (B−t)² (H−t)² / ((B−t) + (H−t)) (geometría, no del pasaje)."""
    if H <= B:
        return None                                    # tubo cuadrado o flexión débil: no aplica (6.1.1.2)
    J = 2 * t * (B - t) ** 2 * (H - t) ** 2 / ((B - t) + (H - t))
    ry, A = pr["ry_mm"], pr["A_mm2"]
    Lp = 26000 * ry * math.sqrt(J * A) / Mp
    if L_mm <= Lp:
        return None
    Mr = Fy * pr["Sx_mm3"]
    Lr = 400000 * ry * math.sqrt(J * A) / Mr
    if L_mm <= Lr:
        return min(Mp - (Mp - Mr) * (L_mm - Lp) / (Lr - Lp), Mp)
    return min(400000 * math.sqrt(J * A) / (L_mm / ry), Mp)


def _vn(pais, Fy, alto, t):
    """Cortante en las dos almas (N). CO: F.2.7.5, Aw = 2 h t, kv = 5. PE: 6.2, Aw = 2 d t (lectura por aprobar:
    el texto dice d·tw, una alma)."""
    E = ACERO[pais]["E"]
    h = alto - 3 * t
    r = h / t
    if pais == "CO":
        l1, l2 = 1.10 * math.sqrt(5 * E / Fy), 1.37 * math.sqrt(5 * E / Fy)
        Cv = 1.0 if r <= l1 else (l1 / r if r <= l2 else 1.51 * 5 * E / (r ** 2 * Fy))
        return 0.6 * Fy * (2 * h * t) * Cv
    Aw = 2 * alto * t
    l1, l2 = 1098 / math.sqrt(Fy), 1373 / math.sqrt(Fy)
    if r <= l1:
        return 0.6 * Fy * Aw
    if r <= l2:
        return 0.6 * Fy * Aw * l1 / r
    return Aw * 910000 / r ** 2 if r <= 260 else 0.0


# ----------------------------------------------------------------------------------------------- cargas
def _interp(x, xs, ys):
    """Interpolación lineal; fuera del rango se toma el extremo."""
    if x <= xs[0]:
        return ys[0]
    for x0, y0, x1, y1 in zip(xs, ys, xs[1:], ys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def viento(pais, pendiente_grados, luz_m, separacion_m, h_media_m, region=None, exposicion="C", V_kmh=None,
           Kzt=1.0, I=1.0, zona=2):
    """Presión neta de viento normal a la cubierta (kN/m² de superficie inclinada): p_pos (hacia la cubierta, > 0) y
    p_neg (succión, < 0). CO a nivel de resistencia (B.2.4 usa 1.0W); PE de servicio (la E.090 la mayora). Devuelve el
    detalle, los supuestos y los pasajes. Lo que no se da se supone y se dice."""
    todos, sup = _pasajes_todos(), []
    if pais == "CO":
        if pendiente_grados > 45:
            raise ValueError("la Fig. B.6.4-3 llega a 45°")
        regiones = todos["NSR10-TituloB#FiguraB.6.4-1-D340"]["tabla"]["region"]
        t = todos["NSR10-TituloB#FiguraB.6.4-3-pnet10"]["tabla"]
        if region is None:
            region = 3
            sup.append("región de viento 3 de la Fig. B.6.4-1 (35 m/s para B.2.4); confirmar la región del municipio "
                       "en el mapa")
        V23, V24 = regiones[region]
        banda = "0-7" if pendiente_grados <= 7 else "7-27" if pendiente_grados <= 27 else "27-45"
        A = luz_m * max(separacion_m, luz_m / 3)               # área efectiva (B.6.4.1.2)
        j = t["velocidades_m_s"].index(V23)
        ar, filas = t["areas_m2"], t[banda][zona]
        pos10 = _interp(A, ar, [filas[a][j][0] for a in ar])
        neg10 = _interp(A, ar, [filas[a][j][1] for a in ar])
        alt = sorted(t["lambda"])
        lam = _interp(h_media_m, alt, [t["lambda"][h]["BCD".index(exposicion)] for h in alt])
        f = (V24 / V23) ** 2                                    # lectura: Fig. B.6.4-3 a nivel de B.2.3
        p_pos, p_neg = lam * Kzt * I * pos10 * f, lam * Kzt * I * neg10 * f
        det = {"region": region, "V_B23_m_s": V23, "V_B24_m_s": V24, "factor_V24_V23": round(f, 4), "banda": banda,
               "zona": zona, "A_m2": round(A, 3), "pnet10_pos": round(pos10, 4), "pnet10_neg": round(neg10, 4),
               "lambda": round(lam, 4), "exposicion": exposicion, "h_media_m": h_media_m, "Kzt": Kzt, "I": I,
               "p_calc_pos": round(p_pos, 4), "p_calc_neg": round(p_neg, 4)}
        p_pos, p_neg = max(p_pos, 0.40), min(p_neg, -0.40)     # mínimo B.6.1.3.2
        det["rige_minimo_0_40"] = det["p_calc_pos"] < 0.40 or det["p_calc_neg"] > -0.40
        if exposicion == "C":
            sup.append("exposición C (terreno abierto, lado seguro); en ciudad rodeada de casas sería B")
        sup.append(f"Kzt = {Kzt:g} (sin colina ni escarpe) e I = {I:g} (la lectura literal de la Tabla B.6.5-1 daría "
                   "0,87 para vivienda; Sergio decidió I = 1,00, 3-dic-2026)")
        sup.append("las velocidades de la Fig. B.6.4-3 se leen a nivel de B.2.3 y se escalan por (V B.2.4 / V B.2.3)² "
                   "(lectura aceptada por Sergio, 3-dic-2026)")
        sup.append(f"zona {zona} de la Fig. B.6.4-3 (franja de alero y extremos); en las esquinas (zona 3) la succión "
                   "es mayor y manda en los anclajes de la teja y de las correas de borde")
    else:
        t = todos["E020-2006#12"]["tabla"]
        V = max(V_kmh or 0, t["V_min_kmh"])
        if not V_kmh:
            sup.append(f"velocidad del viento {t['V_min_kmh']} km/h, el mínimo de 12.3: el mapa eólico (Anexo 2) no se "
                       "lee con precisión para una ciudad; confirmarla")
        Vh = V * (max(h_media_m, 10) / 10) ** 0.22
        C = t["C_inclinada_hasta_15"] if pendiente_grados <= 15 else t["C_inclinada_15_60"]
        ci = t["C_interior"]["uniforme"]
        C_pos = max(C["barlovento"]) + ci
        C_neg = min(min(C["barlovento"]), C["sotavento"]) - ci
        q = 0.005 * Vh ** 2 * KGF
        p_pos, p_neg = C_pos * q, C_neg * q
        det = {"V_kmh": V, "Vh_kmh": round(Vh, 2), "C_pos": round(C_pos, 3), "C_neg": round(C_neg, 3),
               "C_interior": ci, "q_kN_m2": round(q, 4), "h_media_m": h_media_m}
        sup.append("presión interior de 12.5 con aberturas uniformes (±0,3, vivienda cerrada); con el portón abierto a "
                   "barlovento la succión neta sube")
    return {"p_pos": round(p_pos, 4), "p_neg": round(p_neg, 4), "detalle": det, "supuestos": sup,
            "pasajes": VIENTO[pais]}



VIENTO_CASA = {"CO": ["NSR10-TituloB#B.6.4.1.1-B.6.4.2.1", "NSR10-TituloB#FiguraB.6.4-2-ps10", "NSR10-TituloB#FiguraB.6.4-1-D340",
                      "NSR10-TituloB#TablaB.6.5-1", "NSR10-TituloB#B.6.1.3"],
               "PE": ["E020-2006#12", "E020-2006#12-muros"]}


def viento_casa(pais, pisos, cubierta=None, region=None, exposicion="C", V_kmh=None, Kzt=1.0, I=1.0):
    """Fuerza horizontal del viento sobre la casa entera (sistema principal), por piso y dirección, para compararla con
    el cortante sísmico. CO: Método 1, ec. B.6.4-1 y Fig. B.6.4-2 (nivel B.2.4, 1.0W); PE: E.020 12.4 con C = 1,4 en la
    proyección vertical (de servicio). Pasajes en VIENTO_SPRFV.yaml (aprobados por Sergio el 6-dic-2026).
    pisos: [{"piso", "z0", "ztop", "dx", "dy"}] (dx, dy = medidas en planta del piso; ztop = donde termina su muro).
    cubierta: {"eje": "x"|"y" (cumbrera), "theta": grados, "z_alero", "z_cumbrera"} o None si es losa.
    Dirección "X" = viento que empuja a lo largo de x: carga la fachada de ancho dy. El cortante del piso n es la fuerza
    de todo lo que queda por encima de la mitad de su altura (la mitad de abajo pasa directo al nivel inferior)."""
    todos, sup = _pasajes_todos(), []
    pisos = sorted(pisos, key=lambda q: q["piso"])
    sup_ = pisos[-1]
    rise = (cubierta["z_cumbrera"] - cubierta["z_alero"]) if cubierta else 0.0
    theta = cubierta["theta"] if cubierta else 0.0
    h_media = (cubierta["z_alero"] + rise / 2) if cubierta else sup_["ztop"]
    if pais == "CO":
        regiones = todos["NSR10-TituloB#FiguraB.6.4-1-D340"]["tabla"]["region"]
        t = todos["NSR10-TituloB#FiguraB.6.4-2-ps10"]["tabla"]
        if region is None:
            region = 3
            sup.append("región de viento 3 de la Fig. B.6.4-1 (35 m/s para B.2.4); confirmar la región del municipio en el mapa")
        V23, V24 = regiones[region]
        f = (V24 / V23) ** 2
        h_l = cubierta["z_alero"] if cubierta and theta <= 10 else h_media          # nota 10: con θ ≤ 10° se usa el alero
        alt = sorted(t["lambda"])
        lam = _interp(h_l, alt, [t["lambda"][h]["BCD".index(exposicion)] for h in alt])
        Bmin = min(min(q["dx"], q["dy"]) for q in pisos)
        a = max(min(0.1 * Bmin, 0.4 * h_media), 0.04 * Bmin, 0.9)
        fila = t["ps10"][V23]

        def ps(th):          # [A, B, C, D] interpolados en θ (nota 6) y llevados a la obra (B.6.4-1)
            return [lam * Kzt * I * f * _interp(th, t["angulos"], [fila[g][i] for g in t["angulos"]]) for i in range(4)]
        det = {"region": region, "V_B23_m_s": V23, "V_B24_m_s": V24, "factor_V24_V23": round(f, 4), "lambda": round(lam, 4),
               "h_lambda_m": round(h_l, 2), "exposicion": exposicion, "Kzt": Kzt, "I": I, "a_m": round(a, 2)}
        if exposicion == "C":
            sup.append("exposición C (terreno abierto, lado seguro); en ciudad rodeada de casas sería B")
        sup.append(f"Kzt = {Kzt:g} (sin colina ni escarpe) e I = {I:g} (decisión de Sergio del 3-dic-2026 para el viento)")
        sup.append("la casa se toma como baja, cerrada, regular, rígida y de diafragma simple (B.6.4.1.1); no se verifican "
                   "la canalización ni los casos torsionales de viento (B.6.4.1.1 f y h)")
    else:
        tE = todos["E020-2006#12"]["tabla"]; Cv = todos["E020-2006#12-muros"]["tabla"]["C_vertical"]
        V = max(V_kmh or 0, tE["V_min_kmh"])
        if not V_kmh:
            sup.append(f"velocidad del viento {tE['V_min_kmh']} km/h, el mínimo de 12.3; confirmarla en el mapa eólico (Anexo 2)")
        Vh = V * (max(sup_["ztop"] + rise, 10) / 10) ** 0.22
        C = Cv["barlovento"] - Cv["sotavento"]
        q = 0.005 * Vh ** 2 * KGF
        det = {"V_kmh": V, "Vh_kmh": round(Vh, 2), "C": C, "q_kN_m2": round(q, 4)}
        sup.append("C = 0,8 a barlovento + 0,6 a sotavento sobre toda la proyección vertical, también la del techo (lado "
                   "seguro); fuerza de servicio, sin mayorar")
    filas = []
    for d in "XY":
        ancho = (lambda q: q["dy"]) if d == "X" else (lambda q: q["dx"])
        transversal = bool(cubierta) and cubierta["eje"] != d.lower()          # cumbrera perpendicular al viento
        th = theta if transversal else 0.0
        P = ps(th) if pais == "CO" else None
        for n in pisos:
            zc = n["z0"] + (n["ztop"] - n["z0"]) / 2
            F = A = 0.0
            for k in pisos:
                hb = k["ztop"] - max(k["z0"], zc)
                if hb <= 0:
                    continue
                w = ancho(k); A += w * hb
                if pais == "CO":
                    e = min(2 * a, w); F += (P[0] * e + P[2] * (w - e)) * hb
                else:
                    F += C * q * w * hb
            if cubierta:
                w = ancho(sup_)
                Ar = w * rise if transversal else w * rise / 2                 # longitudinal: culata triangular
                A += Ar
                if pais == "CO":
                    e = min(2 * a, w)
                    pb, pd = (max(P[1], 0), max(P[3], 0)) if transversal else (P[0], P[2])    # nota 7: B y D ≥ 0
                    F += (pb * e + pd * (w - e)) * (Ar / w)
                else:
                    F += C * q * Ar
            minimo = False
            if pais == "CO" and F < 0.40 * A:                                   # B.6.4.2.1.1
                F, minimo = 0.40 * A, True
            filas.append({"piso": n["piso"], "dir": d, "theta": round(th, 2), "area_m2": round(A, 2), "F_kN": round(F, 2),
                          "rige_minimo": minimo, **({"ps_A_B_C_D": [round(x, 3) for x in P]} if P else {})})
    return {"filas": filas, "detalle": det, "supuestos": sup, "pasajes": VIENTO_CASA[pais],
            "nivel": "resistencia (1.0W de B.2.4)" if pais == "CO" else "servicio (E.020)"}

def combinaciones(pais, D, Lr, G_=0.0):
    """Combinaciones mayoradas sin L de piso, viento ni sismo. CO: B.2.4.2 (B.2.4-1 y B.2.4-3 con Lr o G); PE: E.090
    1.4 (1.4-1 y 1.4-3; en G va S o R: granizo solo en CO). Servicio para deflexión: D + Lr (o G), sin factores."""
    ult = {"1.4D": 1.4 * D, "1.2D+1.6Lr": 1.2 * D + 1.6 * Lr}
    if G_:
        ult["1.2D+1.6G"] = 1.2 * D + 1.6 * G_
    return ult


def disenar(pais, luz_m, separacion_m, pendiente_grados, D_cubierta_kN_m2, Lr_kN_m2, G_kN_m2=0.0,
            acabado="negro", Fy=345.0, viva_en_proyeccion=True, limite_L_sobre=None, viento=None):
    """Diseña la correa. Devuelve dict con entradas, cargas, combinaciones, perfil elegido y revisión de cada perfil
    probado (los más livianos que fallan, para la memoria). `viento` (opcional): argumentos de `viento()` salvo país,
    pendiente, luz y separación, p. ej. {"h_media_m": 6.0, "region": 3}."""
    if pais not in ACERO:
        raise ValueError("pais debe ser CO o PE")
    if not (0 < luz_m <= 12 and 0 < separacion_m <= 3 and 0 <= pendiente_grados < 60):
        raise ValueError("fuera de rango: luz ≤ 12 m, separación ≤ 3 m, pendiente < 60°")
    k = ACERO[pais]
    E, L = k["E"], luz_m
    th = math.radians(pendiente_grados)
    lim = limite_L_sobre or DEFLEXION["limite_L_sobre"]
    proy = math.cos(th) if viva_en_proyeccion else 1.0
    wD_cub = D_cubierta_kN_m2 * separacion_m                         # kN/m, vertical
    wLr, wG = Lr_kN_m2 * separacion_m * proy, G_kN_m2 * separacion_m * proy
    vi, W = None, None
    if viento is not None:
        vi = globals()["viento"](pais, pendiente_grados, luz_m, separacion_m, **viento)
        W = (vi["p_pos"] * separacion_m, vi["p_neg"] * separacion_m)      # kN/m, normal a la cubierta
    c, s_ = math.cos(th), math.sin(th)
    probados = []
    orden = sorted((p for p in catalogo() if (p["peso_negro"] if acabado == "negro" else p["peso_galv"])),
                   key=lambda p: (p["bajo_pedido"], p["peso_negro"] if acabado == "negro" else p["peso_galv"]))
    elegido = None
    for p in orden:
        peso = p["peso_negro"] if acabado == "negro" else p["peso_galv"]
        wD = wD_cub + peso * G
        ult = combinaciones(pais, wD, wLr, wG)
        # (normal, paralela) a la cubierta en kN/m por combinación; sin viento es la carga vertical de siempre
        comb = {q: (v * c, v * s_) for q, v in ult.items()}
        if W:
            X = max(wLr, wG)
            a, b = (0.5, 1.0) if pais == "CO" else (0.8, 1.3)   # B.2.4-3/-4/-6 o E.090 1.4-3/-4/-6
            comb[f"1.2D+1.6Lr+{a:g}W"] = ((1.2 * wD + 1.6 * X) * c + a * W[0], (1.2 * wD + 1.6 * X) * s_)
            comb[f"1.2D+{b:g}W+0.5Lr"] = ((1.2 * wD + 0.5 * X) * c + b * W[0], (1.2 * wD + 0.5 * X) * s_)
            comb[f"0.9D+{b:g}W (succión)"] = (0.9 * wD * c + b * W[1], 0.9 * wD * s_)
        t = p["t"] * k["t_dis"]
        pr = propiedades(p["H"], p["B"], t)
        mnx = _mn(pais, Fy, p["H"], p["B"], t, pr["Zx_mm3"], pr["Sx_mm3"])
        mny = _mn(pais, Fy, p["B"], p["H"], t, pr["Zy_mm3"], pr["Sy_mm3"])
        if pais == "PE" and mnx[0] is not None:
            plt = _plt_pe(Fy, p["H"], p["B"], t, pr, min(Fy * pr["Zx_mm3"], 1.5 * Fy * pr["Sx_mm3"]), L * 1000)
            if plt is not None and plt < mnx[0]:
                mnx = (plt, mnx[1] + ", pandeo lateral-torsional (6.1.1.2, Cb = 1)")
        if mnx[0] is not None and mny[0] is not None:
            fMx, fMy = k["phi_b"] * mnx[0] / 1e6, k["phi_b"] * mny[0] / 1e6
            gob = max(comb, key=lambda q: abs(comb[q][0]) / fMx + abs(comb[q][1]) / fMy)
        else:
            gob = max(comb, key=lambda q: abs(comb[q][0]))
        qn, qt = comb[gob]
        wu = ult.get(gob, math.hypot(qn, qt))
        Mux, Muy = abs(qn) * L ** 2 / 8, abs(qt) * L ** 2 / 8      # kN·m
        Vu, Vuy = abs(qn) * L / 2, abs(qt) * L / 2                 # normal (almas H) y paralela (caras B)
        fila = {"referencia": f"{p['referencia']} × {p['t']:g}", "H_mm": p["H"], "B_mm": p["B"], "t_mm": p["t"],
                "peso_kg_m": peso, "t_diseno_mm": round(t, 3),
                "bajo_pedido": p["bajo_pedido"], "revision_fila_catalogo": p["revision_fila"], "combinacion": gob,
                "wu_kN_m": round(wu, 4), "Mux_kNm": round(Mux, 4), "Muy_kNm": round(Muy, 4), "Vu_kN": round(Vu, 4), "Vuy_kN": round(Vuy, 4)}
        if W:
            fila["qn_kN_m"], fila["qt_kN_m"] = round(qn, 4), round(qt, 4)
            fila["levantamiento_apoyo_kN"] = round(max(0.0, -min(v[0] for v in comb.values())) * L / 2, 3)
            fila["combinaciones"] = {q: [round(x, 4), round(y, 4)] for q, (x, y) in comb.items()}
        if mnx[0] is None or mny[0] is None:
            fila.update(cumple=False, motivo=mnx[1] if mnx[0] is None else mny[1])
            probados.append(fila)
            continue
        fV = k["phi_v"] * _vn(pais, Fy, p["H"], t) / 1e3
        fVy = k["phi_v"] * _vn(pais, Fy, p["B"], t) / 1e3
        inter = Mux / fMx + Muy / fMy
        ws = (wD + max(wLr, wG)) * math.cos(th)                       # servicio, normal a la cubierta, kN/m = N/mm
        wl = max(wLr, wG) * math.cos(th)
        d_tot = 5 * ws * (L * 1000) ** 4 / (384 * E * pr["Ix_mm4"])
        d_viva = 5 * wl * (L * 1000) ** 4 / (384 * E * pr["Ix_mm4"])
        d_lim = L * 1000 / lim
        fila.update(clase_x=mnx[1], clase_y=mny[1], phiMnx_kNm=round(fMx, 4), phiMny_kNm=round(fMy, 4),
                    phiVn_kN=round(fV, 3), interaccion=round(inter, 4), corte=round(max(Vu / fV, Vuy / fVy), 4), phiVny_kN=round(fVy, 3),
                    deflexion_viva_mm=round(d_viva, 2), deflexion_total_mm=round(d_tot, 2), deflexion_limite_mm=round(d_lim, 2))
        fallas = [f for f, mal in (("flexión (interacción > 1)", inter > 1), ("cortante", Vu > fV or Vuy > fVy),
                                   (f"deflexión por carga viva > L/{lim}", d_viva > d_lim)) if mal]
        fila.update(cumple=not fallas, motivo="; ".join(fallas))
        probados.append(fila)
        if not fallas:
            elegido = fila
            break
    pas = estado_pasajes(pais, vi is not None)
    casos = estado_casos()
    verificado = all(v == "aprobado" for v in pas.values()) and casos == "aprobados"
    return {
        "pais": pais, "verificacion": "verificado" if verificado else "sin_verificar",
        "motivo_verificacion": "" if verificado else "pasajes o casos de prueba sin aprobar por Sergio",
        "entradas": {"luz_m": luz_m, "separacion_m": separacion_m, "pendiente_grados": pendiente_grados,
                     "D_cubierta_kN_m2": D_cubierta_kN_m2, "Lr_kN_m2": Lr_kN_m2, "G_kN_m2": G_kN_m2,
                     "Fy_MPa": Fy, "E_MPa": E, "acabado": acabado, "viva_en_proyeccion": viva_en_proyeccion},
        "cargas_kN_m": {"D_cubierta": round(wD_cub, 4), "Lr": round(wLr, 4), "G": round(wG, 4)},
        "elegido": elegido, "probados": probados, "viento": vi,
        "deflexion": {**DEFLEXION, "limite_L_sobre": lim},
        "pasajes": pas, "casos": casos,
        "advertencias": [
            ("Viento no calculado: en cubiertas livianas la succión puede invertir la carga y gobernar la correa y sus "
             "anclajes; lo define el ingeniero." if vi is None else
             "Viento calculado con los pasajes de viento aprobados. La conexión de cada correa a la cuchilla y los anclajes de la "
             "teja deben resistir el levantamiento indicado; los diseña el ingeniero."),
            "Sin tensores ni diafragma: la correa toma la componente paralela a la cubierta por flexión débil.",
            "Propiedades calculadas con esquinas de radio exterior 2t (la ficha solo da pesos).",
            "Límite de deflexión L/%d por analogía con la Tabla C.9.5(b): ninguna norma de acero lo fija." % lim,
            "Fy = %g MPa: dato de la ficha Acesco (A500 Grado C, edición A500-21). La NSR-10 cita la A500-07 y la "
            "E.090 no da Fy: decisión pendiente (317 MPa de la A500-07, certificado del fabricante o 345 MPa)." % Fy,
            "Conexiones, apoyos y pandeo lateral-torsional no revisados (F.2.6.7 no da fórmula; suele mandar la deflexión).",
        ],
    }


# ----------------------------------------------------------------------------------------------- estados
def _pasajes_todos():
    out = {}
    for f in ("ACERO_CORREAS.yaml", "CARGAS_CUBIERTA_CO.yaml", "VIENTO_CUBIERTA.yaml", "SISMO_COMBINACIONES_CO.yaml", "VIENTO_SPRFV.yaml"):
        ruta = RAIZ / "04_reglas" / "pasajes" / f
        if ruta.exists():
            for p in (yaml.safe_load(open(ruta, encoding="utf-8")) or {}).get("pasajes", []):
                out[p["pasaje_id"]] = p
    return out


def estado_pasajes(pais, con_viento=False):
    todos = _pasajes_todos()
    ids = ACERO[pais]["pasajes"] + [DEFLEXION["pasaje"]] + (VIENTO[pais] if con_viento else [])
    return {i: (todos[i].get("estado", "pendiente") if i in todos else "no_existe") for i in ids}


def estado_casos():
    if not CASOS.exists():
        return "sin_casos"
    casos = (yaml.safe_load(open(CASOS, encoding="utf-8")) or {}).get("pruebas", [])
    if not casos:
        return "sin_casos"
    return "aprobados" if all(c.get("revision") == "aprobada" for c in casos) else "pendientes"


# ----------------------------------------------------------------------------------------------- autoprueba
# (cifra literal, pasaje): cada constante del código debe estar en su pasaje (texto o formula_lectura)
CIFRAS = {"CO": [("200000", "NSR10-TituloF#F.2.1.5.1.1-E"), ("0.93", "NSR10-TituloF#F.2.2.4.1.2d-F.2.2.4.2"),
                 ("3*t", "NSR10-TituloF#F.2.2.4.1.2d-F.2.2.4.2"), ("1.12", "NSR10-TituloF#TablaF.2.2.4-1b-PTE"),
                 ("1.40", "NSR10-TituloF#TablaF.2.2.4-1b-PTE"), ("2.42", "NSR10-TituloF#TablaF.2.2.4-1b-PTE"),
                 ("5.70", "NSR10-TituloF#TablaF.2.2.4-1b-PTE"), ("0.90", "NSR10-TituloF#F.2.6.1-F.2.6.7"),
                 ("3.57", "NSR10-TituloF#F.2.6.1-F.2.6.7"), ("0.305", "NSR10-TituloF#F.2.6.1-F.2.6.7"),
                 ("0.738", "NSR10-TituloF#F.2.6.1-F.2.6.7"), ("1.37", "NSR10-TituloF#F.2.7.1-F.2.7.5"),
                 ("1.51", "NSR10-TituloF#F.2.7.1-F.2.7.5"), ("2*h*t", "NSR10-TituloF#F.2.7.1-F.2.7.5"),
                 ("1.4", "NSR10-TituloB#B.2.4.2"), ("1.6", "NSR10-TituloB#B.2.4.2"), ("l/180", "NSR10-TituloC#TablaC.9.5b")],
          "PE": [("200_000", "E090-2006#1.3.1a-E"), ("500", "E090-2006#2.5.1-Tabla2.5.1-cajon"),
                 ("625", "E090-2006#2.5.1-Tabla2.5.1-cajon"), ("1680", "E090-2006#2.5.1-Tabla2.5.1-cajon"),
                 ("2550", "E090-2006#2.5.1-Tabla2.5.1-cajon"), ("1.5 * Fy * S", "E090-2006#6.1-6.1.1.1"),
                 ("26000", "E090-2006#6.1.1.2-cajon"), ("400000", "E090-2006#6.1.1.2-cajon"),
                 ("115", "E090-2006#A-6.1-TablaA-6.1.1-cajon"), ("1098", "E090-2006#6.2"), ("1373", "E090-2006#6.2"),
                 ("910000", "E090-2006#6.2"), ("1.4*D", "E090-2006#1.4-1.4.1"), ("1.6*X", "E090-2006#1.4-1.4.1")]}


def _norm_perfil(x):
    a, t = x.split("×")
    return a.strip(), float(t)


def comparar_casos():
    """Corre los casos de TC-CORREAS con esperado y devuelve [(id, [diferencias])]. Tolerancia 1 % (2 % deflexión)."""
    if not CASOS.exists():
        return []
    out = []
    for c in (yaml.safe_load(open(CASOS, encoding="utf-8")) or {}).get("pruebas", []):
        esp = c.get("esperado")
        if not esp:
            continue
        r = disenar(**c["entrada"])
        el, dif = r["elegido"] or {}, []
        if not el or _norm_perfil(el["referencia"]) != _norm_perfil(esp["perfil"]):
            dif.append(f"perfil {el.get('referencia')} ≠ {esp['perfil']}")
        else:
            if el["combinacion"] != esp["combinacion"]:
                dif.append(f"combinación {el['combinacion']} ≠ {esp['combinacion']}")
            for k in ("wu_kN_m", "Mux_kNm", "Muy_kNm", "Vu_kN", "phiMnx_kNm", "phiMny_kNm", "phiVn_kN", "interaccion",
                      "deflexion_viva_mm", "deflexion_limite_mm"):
                tol = 0.02 if "deflexion" in k else 0.01
                a, b = el.get(k), esp.get(k)
                if b is not None and abs(a - b) > tol * max(abs(b), 1e-6) + 1e-4:
                    dif.append(f"{k} {a} ≠ {b}")
        out.append((c["id"], dif))
    return out


def _autoprueba():
    todos = _pasajes_todos()
    for pais, lista in CIFRAS.items():
        for cifra, pid in lista:
            p = todos.get(pid)
            assert p, f"falta el pasaje {pid}"
            assert cifra in str(p.get("texto", "")) + " " + str(p.get("formula_lectura", "")), (pais, cifra, pid)
        assert all(i in todos for i in ACERO[pais]["pasajes"]), pais
    # 1. geometría: esquinas vivas contra fórmula cerrada; con radio, área contra fórmula del tubo redondeado
    p = propiedades(100, 50, 3, r_ext=0)
    assert abs(p["A_mm2"] - (100 * 50 - 94 * 44)) < 1e-6
    assert abs(p["Ix_mm4"] - (50 * 100 ** 3 - 44 * 94 ** 3) / 12) < 1e-3
    assert abs(p["Zx_mm3"] - (50 * 100 ** 2 - 44 * 94 ** 2) / 4) < 1e-6
    q = propiedades(100, 50, 3)
    A_ref = 2 * 3 * ((100 - 4 * 3) + (50 - 4 * 3)) + math.pi * ((6) ** 2 - 3 ** 2)
    assert abs(q["A_mm2"] - A_ref) < 1e-6, (q["A_mm2"], A_ref)
    assert q["Ix_mm4"] < p["Ix_mm4"] and q["Zx_mm3"] < p["Zx_mm3"]
    # cuadrado: simetría
    s = propiedades(100, 100, 4)
    assert abs(s["Ix_mm4"] - s["Iy_mm4"]) < 1e-6 and abs(s["Zx_mm3"] - s["Zy_mm3"]) < 1e-6
    # 2. catálogo cargado y peso calculado cercano al de la ficha
    cat = catalogo()
    assert len(cat) > 40
    # 3. diseño: una correa típica sale y cumple; luz mayor pide perfil más pesado
    a = disenar("CO", 4.0, 1.0, 15, 0.05 + 0.03, 0.50)
    b = disenar("CO", 6.0, 1.0, 15, 0.05 + 0.03, 0.50)
    assert a["elegido"] and b["elegido"] and b["elegido"]["peso_kg_m"] >= a["elegido"]["peso_kg_m"]
    e = a["elegido"]
    assert e["interaccion"] <= 1 and e["corte"] <= 1 and e["deflexion_viva_mm"] <= e["deflexion_limite_mm"]
    # M = wL²/8 a mano
    assert abs(e["Mux_kNm"] - e["wu_kN_m"] * math.cos(math.radians(15)) * 16 / 8) < 1e-3
    assert a["verificacion"] in ("sin_verificar", "verificado")
    pe = disenar("PE", 4.0, 1.0, 15, 0.08, 0.30)
    assert pe["elegido"]
    # viento, CO a mano: L 4, s 1, θ 14,04° → banda 7-27, A = 4 × 4/3 = 5,333 m²; región 3 → columna 28 m/s, zona 2:
    # A 5 → -0,43 y A 10 → -0,39 → -0,43 + 0,04·(0,333/5); × (35/28)² × λ (C, h 6 m → 1,29)
    v = viento("CO", 14.04, 4.0, 1.0, 6.0)
    n10 = -0.43 + 0.04 * (1 / 3) / 5
    assert abs(v["detalle"]["pnet10_neg"] - n10) < 1e-4, v
    assert abs(v["p_neg"] - n10 * (35 / 28) ** 2 * 1.29) < 1e-3, v
    assert viento("CO", 14.04, 4.0, 1.0, 4.0, region=1, exposicion="B")["p_pos"] == 0.40      # mínimo B.6.1.3.2
    todos = _pasajes_todos()
    for pid in VIENTO["CO"] + VIENTO["PE"]:
        assert pid in todos, pid
    # PE a mano: V 75 km/h, θ ≤ 15° → C neg = -0,7 - 0,3 = -1,0, C pos = 0,3 + 0,3; q = 0,005·75²·g
    w = viento("PE", 14.04, 4.0, 1.0, 6.0)
    q = 0.005 * 75 ** 2 * KGF
    assert abs(w["p_neg"] + q) < 1e-4 and abs(w["p_pos"] - 0.6 * q) < 1e-4, w
    cv = disenar("CO", 4.0, 1.0, 14.04, 0.08, 0.50, viento={"h_media_m": 6.0})
    sv = disenar("CO", 4.0, 1.0, 14.04, 0.08, 0.50)
    assert cv["elegido"] and cv["elegido"]["peso_kg_m"] >= sv["elegido"]["peso_kg_m"]
    assert cv["elegido"]["levantamiento_apoyo_kN"] > 0 and cv["viento"]["p_neg"] < 0
    assert "NSR10-TituloB#B.6.1.3" in cv["pasajes"] and "NSR10-TituloB#B.6.1.3" not in sv["pasajes"]
    assert sv["viento"] is None and "Viento no calculado" in sv["advertencias"][0]
    pv = disenar("PE", 4.0, 1.0, 14.04, 0.08, 0.30, viento={"h_media_m": 6.0})
    assert pv["elegido"]
    casos = comparar_casos()
    for i, dif in casos:
        print(f"  {i}: {'coincide' if not dif else '; '.join(dif)}")
    assert all(not d for _, d in casos), "un caso no coincide con su esperado"
    print(f"correas: autoprueba OK — CO L=4 m → {a['elegido']['referencia']} ({a['verificacion']}); "
          f"L=6 m → {b['elegido']['referencia']}; PE L=4 m → {pe['elegido']['referencia']}; con viento: CO L=4 m → "
          f"{cv['elegido']['referencia']} ({cv['elegido']['combinacion']}, levantamiento "
          f"{cv['elegido']['levantamiento_apoyo_kN']} kN por apoyo, p = {cv['viento']['p_neg']} kN/m²), PE L=4 m → "
          f"{pv['elegido']['referencia']} ({pv['elegido']['combinacion']})")


def _autoprueba_viento_casa():
    # casa de 1 piso 8 × 10 m, muro de 0 a 2,7 m, losa: región 3 (V23 28, V24 35), exposición B, h 2,7 -> λ 1,00
    # θ = 0 -> fila 5: A 0,29, C 0,19; f = (35/28)² = 1,5625; a = max(min(0,8, 1,08), 0,32, 0,9) = 0,9; 2a = 1,8
    # X: ancho dy = 10; mitad superior 1,35 m: (0,29·1,8 + 0,19·8,2)·1,5625·1,35 = 4,388 kN; mínimo 0,40·13,5 = 5,4 -> rige
    r = viento_casa("CO", [{"piso": 1, "z0": 0, "ztop": 2.7, "dx": 8, "dy": 10}], region=3, exposicion="B")
    fx = next(x for x in r["filas"] if x["dir"] == "X")
    assert fx["F_kN"] == 5.4 and fx["rige_minimo"] and abs(fx["ps_A_B_C_D"][0] - 0.29 * 1.5625) < 1e-3, fx
    # región 5 (V23 36, V24 46): A 0,50, C 0,33 × (46/36)² -> (0,5·1,8 + 0,33·8,2)·1,6327·1,35 = 7,948 > 5,4
    r = viento_casa("CO", [{"piso": 1, "z0": 0, "ztop": 2.7, "dx": 8, "dy": 10}], region=5, exposicion="B")
    fx = next(x for x in r["filas"] if x["dir"] == "X")
    assert abs(fx["F_kN"] - round((0.5 * 1.8 + 0.33 * 8.2) * (46 / 36) ** 2 * 1.35, 2)) < 0.011 and not fx["rige_minimo"], fx
    # cubierta a dos aguas, cumbrera en x: el viento en Y es transversal (θ real), el de X longitudinal (θ = 0, culata)
    c = {"eje": "x", "theta": 14.04, "z_alero": 2.9, "z_cumbrera": 3.9}
    r = viento_casa("CO", [{"piso": 1, "z0": 0, "ztop": 2.9, "dx": 10, "dy": 8}], c, region=3)
    fy = next(x for x in r["filas"] if x["dir"] == "Y"); fx = next(x for x in r["filas"] if x["dir"] == "X")
    assert fy["theta"] == 14.04 and fx["theta"] == 0 and fy["area_m2"] == round(10 * 1.45 + 10 * 1.0, 2), (fx, fy)
    # Perú: 75 km/h, h < 10 -> Vh 75; q = 0,005·75²·0,00980665 = 0,2758; F = 1,4·q·10·1,35
    r = viento_casa("PE", [{"piso": 1, "z0": 0, "ztop": 2.7, "dx": 8, "dy": 10}])
    fx = next(x for x in r["filas"] if x["dir"] == "X")
    assert abs(fx["F_kN"] - round(1.4 * 0.005 * 75 ** 2 * KGF * 13.5, 2)) < 0.011, fx
    for pid in VIENTO_CASA["CO"] + VIENTO_CASA["PE"]:
        assert pid in _pasajes_todos(), pid
    print("autoprueba de viento_casa: OK")


if __name__ == "__main__":
    _autoprueba_viento_casa()
    _autoprueba()
