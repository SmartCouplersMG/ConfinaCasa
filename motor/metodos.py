"""Métodos deterministas para criterios que el motor aún no evalúa (configuración, simetría y verificaciones de diseño).

NO están liberados: la puerta (motor/puerta.py) no los carga y la app no debe mostrar su resultado como evaluación
normativa hasta que Sergio apruebe los pasajes que citan, escriba sus pruebas independientes y se conviertan en reglas.
Cada función devuelve un dict con: criterio, estado, valor, limite, pasajes, supuestos y detalle.

Estados: cumple_requisito · hallazgo · dato_faltante · no_evaluable · derivar.
Aritmética exacta con Fraction (las entradas se leen desde su texto decimal), como en motor.py.

Uso:  python -I -X utf8 motor/metodos.py            # autoprueba + plano de prueba 6 × 10 m
"""
import csv
import math
from fractions import Fraction as F
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parent.parent


def fr(x):
    return x if isinstance(x, F) else F(str(x))


def _estado_pasajes():
    est = {}
    for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]:
            est[p["pasaje_id"]] = p["estado"]
    return est


EST = _estado_pasajes()


def R(criterio, estado, pasajes, valor=None, limite=None, supuestos=(), detalle=""):
    return {"criterio": criterio, "estado": estado, "valor": valor, "limite": limite,
            "pasajes": {p: EST.get(p, "no existe") for p in pasajes}, "supuestos": list(supuestos), "detalle": detalle}


def _ok(c):
    return "cumple_requisito" if c else "hallazgo"


# ---------------------------------------------------------------- geometría común
def muros_csv(path):
    """Lee una tabla de muros con columnas id, piso, direccion, x0, y0, x1, y1, L, t, portante, confinado,
    continuo_cimentacion, tiene_abertura (formato de 05_demo/plano_prueba/muros.csv)."""
    b = lambda s: str(s).strip().lower() == "true"
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        out.append({"id": r["id"], "piso": int(r["piso"]), "dir": r["direccion"].strip().upper(),
                    "x0": fr(r["x0"]), "y0": fr(r["y0"]), "x1": fr(r["x1"]), "y1": fr(r["y1"]), "L": fr(r["L"]), "t": fr(r["t"]),
                    "portante": b(r["portante"]), "confinado": b(r["confinado"]), "continuo": b(r["continuo_cimentacion"]),
                    "abertura": b(r["tiene_abertura"])})
    return out


def eje(m):
    """Coordenada del eje del muro perpendicular a su dirección (X → y; Y → x)."""
    return (m["y0"] + m["y1"]) / 2 if m["dir"] == "X" else (m["x0"] + m["x1"]) / 2


# ================================================================ COLOMBIA — NSR-10 Título E
def co_simetria_E362(muros, rect, direccion, nivel=None):
    """E.3.6-2: |[Σ(Lmi·b)/ΣLmi − B/2]/B| ≤ 0,15, por dirección (y por nivel si se indica).
    rect = (xmin, ymin, xmax, ymax) del rectángulo menor que contiene la cubierta o el entrepiso. Para el 2.º piso se pasa
    el rectángulo del 1.er piso (Acta 154; decisión de Sergio, 30-nov-2026).
    b se mide al EJE del muro desde el borde xmin/ymin (decisión de Sergio, 30-nov-2026).
    Entran TODOS los muros estructurales (portantes y confinados), no solo los que cuentan según E.3.6.5
    (Acta 133; decisión de Sergio, 30-nov-2026)."""
    xmin, ymin, xmax, ymax = map(fr, rect)
    ms = [m for m in muros if m["dir"] == direccion and m["confinado"] and m["portante"] and (nivel is None or m["piso"] == nivel)]
    pas = ["NSR10-TituloE#E.3.6.6", "NSR10-TituloE#E.3.6.8"]
    sup = ["b medido al eje del muro desde el borde inferior/izquierdo del rectángulo (decisión de Sergio, 30-nov)",
           "entran todos los muros estructurales (Acta 133; decisión de Sergio, 30-nov)",
           "2.º piso con el rectángulo del 1.er piso (Acta 154; decisión de Sergio, 30-nov)"]
    if not ms:
        return R("Simetría E.3.6-2", "dato_faltante", pas, supuestos=sup, detalle=f"sin muros confinados en {direccion}")
    B = (ymax - ymin) if direccion == "X" else (xmax - xmin)
    base = ymin if direccion == "X" else xmin
    sL = sum(m["L"] for m in ms)
    centro = sum(m["L"] * (eje(m) - base) for m in ms) / sL
    v = abs((centro - B / 2) / B)
    r = R("Simetría E.3.6-2", _ok(v <= F(15, 100)), pas, valor=v, limite=F(15, 100), supuestos=sup,
          detalle=f"dirección {direccion}: ΣLmi = {float(sL):.2f} m, centro de longitudes a {float(centro):.3f} m, B = {float(B):.2f} m")
    # datos para dibujar la explicación: es una comparación geométrica de longitudes, no un centro de rigidez
    r["datos"] = {"muros": [m["id"] for m in ms], "direccion": direccion, "centro_longitudes": base + centro,
                  "centro_rectangulo": base + B / 2, "B": B, "rect": [xmin, ymin, xmax, ymax]}
    return r


def co_mismo_plano_E363(muros, direccion, nivel=None, tol="0.05"):
    """E.3.6.3: los muros confinados en un mismo plano vertical no suman más de la mitad de la longitud total
    de muros confinados en esa dirección. Planos agrupados por eje con tolerancia `tol` (m)."""
    ms = [m for m in muros if m["dir"] == direccion and m["confinado"] and (nivel is None or m["piso"] == nivel)]
    pas = ["NSR10-TituloE#E.3.6.3"]
    if not ms:
        return R("Un plano ≤ mitad", "dato_faltante", pas)
    tot, planos = sum(m["L"] for m in ms), {}
    for m in ms:
        k = next((k for k in planos if abs(k - eje(m)) <= fr(tol)), eje(m))
        planos[k] = planos.get(k, 0) + m["L"]
    k, mx = max(planos.items(), key=lambda kv: kv[1])
    r = R("Un plano ≤ mitad", _ok(mx <= tot / 2), pas, valor=mx / tot, limite=F(1, 2), supuestos=[f"mismo plano = ejes a ≤ {tol} m"],
          detalle=f"dirección {direccion}: plano en {float(k):.2f} m suma {float(mx):.2f} de {float(tot):.2f} m")
    r["datos"] = {"muros": [m["id"] for m in ms], "direccion": direccion, "eje_plano": k, "suma_plano": mx, "total": tot,
                  "muros_plano": [m["id"] for m in ms if abs(k - eje(m)) <= fr(tol)]}
    return r


def co_altura_libre_E351(h, t):
    """E.3.5.1: altura libre entre diafragmas ≤ 25 t."""
    h, t = fr(h), fr(t)
    return R("Altura libre ≤ 25 t", _ok(h <= 25 * t), ["NSR10-TituloE#E.3.5.1"], valor=h, limite=25 * t)


def co_longitud_libre_E352(l, t):
    """E.3.5.2: distancia libre horizontal (entre columnas o muros transversales trabados) ≤ 35 t."""
    l, t = fr(l), fr(t)
    return R("Longitud libre ≤ 35 t", _ok(l <= 35 * t), ["NSR10-TituloE#E.3.5"], valor=l, limite=35 * t)


TABLA_E351 = {"alta": (110, 110, 100), "intermedia": (100, 110, 95), "baja": (95, 110, 95)}   # mm: 1 piso | 2p 1.º | 2p 2.º


def co_espesor_E35(t_mm, amenaza, pisos, nivel=1):
    """Tabla E.3.5-1: espesor nominal mínimo de muros estructurales (mm)."""
    fila = TABLA_E351[amenaza]
    lim = fila[0] if pisos == 1 else fila[1 if nivel == 1 else 2]
    return R("Espesor mínimo Tabla E.3.5-1", _ok(fr(t_mm) >= lim), ["NSR10-TituloE#E.3.5"], valor=fr(t_mm), limite=F(lim))


def co_separacion_columnas_E433(s, t, h):
    """E.4.3.3: columnas a distancias no mayores de 35 t, 1,5 h (distancia vertical entre elementos horizontales) o 4 m.
    Decisión de Sergio (30-nov-2026): s se mide a ejes de columna y h es la altura libre (el pasaje no lo dice)."""
    s, t, h = fr(s), fr(t), fr(h)
    lim = min(35 * t, F(3, 2) * h, F(4))
    return R("Separación de columnas", _ok(s <= lim), ["NSR10-TituloE#E.4.3.2-E.4.3.4"], valor=s, limite=lim)


def co_aberturas_E34(L_muro, anchos, separaciones=(), dim_min=()):
    """E.3.4.2-E.3.4.3: Σ vanos < mitad del muro; separación entre vanos > 500 mm y ≥ mitad de la menor dimensión del vano."""
    L, tot = fr(L_muro), sum(fr(a) for a in anchos)
    ok = tot < L / 2
    det = [f"vanos {float(tot):.2f} m de {float(L):.2f} m"]
    for i, s in enumerate(separaciones):
        lim = max(F(1, 2), fr(dim_min[i]) / 2 if i < len(dim_min) else F(0))
        ok &= fr(s) > F(1, 2) and fr(s) >= lim
        det.append(f"separación {s} m (mín. > 0,50 y ≥ {float(lim):.2f})")
    return R("Aberturas", _ok(ok), ["NSR10-TituloE#E.3.4.2-E.3.4.3"], valor=tot / L, limite=F(1, 2), detalle="; ".join(det))


def co_continuidad_E13411(L1, L2, llega_a_cubierta=True):
    """E.1.3.4.1.1 (lectura de Sergio, 30-nov-2026): ¿el muro cuenta como estructural en el 2.º nivel?
    - L2 = 0: muro solo del 1.er piso (termina en el entrepiso); es válido y cuenta en el 1.er nivel.
    - L1 = 0: muro del 2.º piso que no nace en el 1.º (sin continuidad hasta la cimentación): no es estructural.
    - Debe llegar a la cubierta y no reducir su longitud en más de la mitad de la del 1.er nivel.
    - Si L2 > L1, cuenta solo la longitud del 1.er piso (valor = longitud que cuenta en el 2.º nivel)."""
    L1, L2 = fr(L1), fr(L2)
    pas, sup = ["NSR10-TituloE#E.1.3.4.1.1"], ["E.1 está fuera del alcance verificado del Título E (E.2–E.6); liberado por decisión de Sergio"]
    if L2 == 0:
        return R("Continuidad 2.º piso", "cumple_requisito", pas, valor=F(0), supuestos=sup,
                 detalle="muro solo del 1.er piso: cuenta en el 1.er nivel; no aporta al 2.º")
    if L1 == 0:
        return R("Continuidad 2.º piso", "hallazgo", pas, valor=F(0), supuestos=sup,
                 detalle="muro del 2.º piso sin muro debajo: no tiene continuidad hasta la cimentación, no es estructural")
    if not llega_a_cubierta:
        return R("Continuidad 2.º piso", "hallazgo", pas, valor=F(0), supuestos=sup,
                 detalle="no es continuo hasta la cubierta: no es estructural en el 2.º nivel")
    ok = L2 >= L1 / 2
    return R("Continuidad 2.º piso", _ok(ok), pas, valor=min(L1, L2) if ok else L2, limite=L1 / 2, supuestos=sup,
             detalle="cuenta en el 2.º nivel solo con la longitud del 1.er piso" if L2 > L1 else "")


# ================================================================ PERÚ — E.070-2006 + E.030-2026
def pe_espesor_191a(t, h, zona):
    """19.1a: t ≥ h/20 (zonas 2 y 3) o h/25 (zona 1). Zona 4: decisión abierta de Sergio."""
    t, h = fr(t), fr(h)
    if zona == 4:
        return R("Espesor efectivo 19.1a", "no_evaluable", ["E070-2006#19.1a"], detalle="la E.070 cita zonas 1, 2 y 3; zona 4 pendiente de decisión")
    lim = h / (25 if zona == 1 else 20)
    return R("Espesor efectivo 19.1a", _ok(t >= lim), ["E070-2006#19.1a"], valor=t, limite=lim)


def pe_separacion_columnas_201b(s, h_entre_horizontales):
    """20.1 b: distancia centro a centro entre columnas ≤ 2 × distancia entre elementos horizontales y ≤ 5 m."""
    s, h = fr(s), fr(h_entre_horizontales)
    lim = min(2 * h, F(5))
    return R("Separación de columnas 20.1b", _ok(s <= lim), ["E070-2006#20.1"], valor=s, limite=lim)


def pe_proporcion_153(dim_mayor, dim_menor, altura=None):
    """15.3: proporción mayor/menor en planta entre 1 y 4; en elevación menor que 4 (la norma no dice contra qué
    dimensión de planta: se usa la menor, del lado seguro). El artículo 15 dice 'debe tender a lograr'."""
    a, b = fr(dim_mayor), fr(dim_menor)
    rp = a / b
    ok = 1 <= rp <= 4
    det = f"planta {float(rp):.2f}"
    if altura is not None:
        re = fr(altura) / b
        ok &= re < 4
        det += f"; elevación {float(re):.2f} (altura / dimensión menor)"
    return R("Proporción 15.3", _ok(ok), ["E070-2006#15-15.5"], valor=rp, limite=F(4),
             supuestos=["elevación medida contra la dimensión menor de planta (la norma no lo dice)",
                        "art. 15 es una orientación ('debe tender a lograr'), no un requisito cerrado"], detalle=det)


TABLA9 = {  # E.070 Tabla 9, MPa: (f'm pilas, v'm muretes); mortero 1:4 (arcilla) o 1:½:4 (sílice-cal, concreto)
    "kk_artesanal": ("3.4", "0.5"), "kk_industrial": ("6.4", "0.8"), "rejilla_industrial": ("8.3", "0.9"),
    "silice_kk_normal": ("10.8", "1.0"), "silice_dedalo": ("9.3", "1.0"),
}


def pe_resistencias_tabla9(unidad):
    """Tabla 9 + 13.8: f'm y v'm de diseño (MPa); v'm ≤ 0,319 √f'm. Otras unidades o morteros: ensayos (13.9)."""
    if unidad not in TABLA9:
        return R("f'm y v'm (Tabla 9)", "dato_faltante", ["E070-2006#13.8-13.9-Tabla9"], detalle=f"unidad '{unidad}' no está en el método")
    fm, vm = map(fr, TABLA9[unidad])
    tope_ok = vm * vm <= F(319, 1000) ** 2 * fm          # comparación exacta de v'm ≤ 0,319 √f'm
    vmd = vm if tope_ok else F(str(round(0.319 * math.sqrt(fm), 6)))
    return R("f'm y v'm (Tabla 9)", "cumple_requisito", ["E070-2006#13.8-13.9-Tabla9"], valor={"fm": fm, "vm": vmd},
             detalle="v'm de la Tabla 9" if tope_ok else "v'm limitado por 0,319 √f'm")


def pe_esfuerzo_axial_191b(Pm, L, t, h, fm):
    """19.1b: σm = Pm/(L·t) ≤ 0,2 f'm [1 − (h/(35 t))²] ≤ 0,15 f'm. Unidades: Pm en MN, L, t, h en m, f'm en MPa.
    Pm (carga de servicio con 100 % de sobrecarga) sale de cargas de la E.020, que NO está en el corpus."""
    Pm, L, t, h, fm = map(fr, (Pm, L, t, h, fm))
    s = Pm / (L * t)
    lim = min(F(2, 10) * fm * (1 - (h / (35 * t)) ** 2), F(15, 100) * fm)
    return R("Esfuerzo axial 19.1b", _ok(s <= lim), ["E070-2006#19.1b"], valor=s, limite=lim,
             supuestos=["Pm calculado por áreas tributarias con cargas de la E.020 (no está en el corpus): dato del ingeniero"])


def pe_alpha_263(Ve, L, Me):
    """26.3: 1/3 ≤ α = Ve·L/Me ≤ 1."""
    a = fr(Ve) * fr(L) / fr(Me)
    return min(max(a, F(1, 3)), F(1))


ALPHA_263 = F(1, 3)   # decisión de Sergio (30-nov-2026): α = 1/3, el mínimo de 26.3 (lado seguro), sin análisis elástico


def pe_vm_263(vm, alpha, t, L, Pg, silico=False):
    """26.3: Vm = 0,5 v'm·α·t·L + 0,23 Pg (arcilla y concreto); 0,35 para sílico-calcáreas. MPa, m, MN → MN.
    La app usa alpha = ALPHA_263 (1/3); pe_alpha_263 queda para cuando un ingeniero aporte Ve y Me."""
    c = F(35, 100) if silico else F(1, 2)
    return c * fr(vm) * fr(alpha) * fr(t) * fr(L) + F(23, 100) * fr(Pg)


def pe_fisuracion_262(Ve, Vm):
    """26.2: Ve ≤ 0,55 Vm (sismo moderado)."""
    Ve, Vm = fr(Ve), fr(Vm)
    return R("Control de fisuración 26.2", _ok(Ve <= F(55, 100) * Vm), ["E070-2006#26.2"], valor=Ve, limite=F(55, 100) * Vm)


def pe_resistencia_global_264(Vms, VE):
    """26.4: ΣVmi ≥ VEi por entrepiso y dirección (solo muros reforzados); si ΣVmi ≥ 3 VEi, comportamiento elástico."""
    s, VE = sum(map(fr, Vms)), fr(VE)
    return R("Resistencia global 26.4", _ok(s >= VE), ["E070-2006#26.4"], valor=s, limite=VE,
             detalle="elástico (ΣVm ≥ 3 VE)" if s >= 3 * VE else "")


def pe_factor_27c(Vm1, Ve1):
    """27 c): 2 ≤ Vm1/Ve1 ≤ 3; Vui = Vei · factor."""
    return min(max(fr(Vm1) / fr(Ve1), F(2)), F(3))


def pe_refuerzo_horizontal_271(Vu, Vm, sigma_m, fm, pisos):
    """27.1: obligatorio si Vu ≥ Vm o σm ≥ 0,05 f'm (a), o en todos los muros del 1.er nivel con más de 3 pisos (b)."""
    a = fr(Vu) >= fr(Vm) or fr(sigma_m) >= F(5, 100) * fr(fm)
    b = pisos > 3
    req = a or b
    return R("Refuerzo horizontal 27.1", "hallazgo" if req else "cumple_requisito", ["E070-2006#27.1"],
             valor={"Vu>=Vm": fr(Vu) >= fr(Vm), "sigma>=0.05fm": fr(sigma_m) >= F(5, 100) * fr(fm), "pisos>3": b},
             detalle="requiere refuerzo horizontal continuo (ρ ≥ 0,001)" if req else "no lo exige 27.1")


TP_TL = {"S0": ("0.3", "3.0"), "S1": ("0.4", "2.5"), "S2": ("0.6", "2.0"), "S3": ("0.9", "1.6"), "S4": ("1.2", "1.6")}  # S2/S3 sin Vs30


def pe_cortante_basal_E030(Z, S, P, hn, suelo, U="1", R0="3", Ia="1", Ip="1"):
    """E.030-2026: T = hn/CT (CT = 60, albañilería, 36.1); C = 2,5 si T ≤ TP (18.3, 34.1); TP < T < TL: 2,5·TP/T;
    T > TL: 2,5·TP·TL/T²; R = R0·Ia·Ip (26); C/R ≥ 0,11 (34.2); V = Z·U·C·S/R·P (34.1). P en MN; devuelve V en MN.
    S2 y S3 sin Vs30: TP y TL del final de la Tabla N° 5."""
    Z, S, P, hn, U, R0, Ia, Ip = map(fr, (Z, S, P, hn, U, R0, Ia, Ip))
    TP, TL = map(fr, TP_TL[suelo])
    T = hn / 60
    C = F(5, 2) if T <= TP else (F(5, 2) * TP / T if T < TL else F(5, 2) * TP * TL / T ** 2)
    Rr = R0 * Ia * Ip
    CR = max(C / Rr, F(11, 100))
    V = Z * U * CR * S * P
    pas = ["E030-2026#36.1-36.3", "E030-2026#17-Tabla5", "E030-2026#18-Tabla6", "E030-2026#22-Tabla10", "E030-2026#25-Tabla13-26", "E030-2026#34"]
    return R("Cortante basal E.030", "cumple_requisito", pas, valor={"T": T, "C": C, "R": Rr, "C/R": CR, "V": V},
             supuestos=["P = CM + 25 % CV (art. 31): cargas de la E.020, dato del ingeniero"])


def pe_fuerzas_altura_35(Pi, hi, V, T):
    """E.030 art. 35: Fi = αi·V, αi = Pi·hi^k / ΣPj·hj^k; k = 1 si T ≤ 0,5 s (en otro caso 0,75 + 0,5 T ≤ 2).
    Devuelve (Fi, V de cada entrepiso) desde el nivel 1 hacia arriba."""
    T = fr(T)
    if T > F(1, 2):
        raise ValueError("k ≠ 1: exponente no entero, fuera del alcance de viviendas de 1–2 pisos (T = hn/60)")
    w = [fr(p) * fr(h) for p, h in zip(Pi, hi)]
    Fi = [x / sum(w) * fr(V) for x in w]
    return Fi, [sum(Fi[i:]) for i in range(len(Fi))]


# ================================================================ PERÚ — cargas E.020 (para σm, Vm y P)
E020_GAMMA = {"solida": F(18), "hueca": F(27, 2), "concreto_armado": F(24), "mortero_cemento": F(20)}   # kN/m³ (Anexo 1; CA = 23 + 1)
E020_ALIGERADO = {"0.17": F(28, 10), "0.20": F(3), "0.25": F(35, 10), "0.30": F(42, 10)}                 # kPa, vigueta 0,10 @ 0,40
E020_CV = {"vivienda": F(2), "techo_losa": F(1), "techo_liviano": F(3, 10)}                              # kPa (Tabla 1 y art. 7)


def pe_cargas_muro(niveles, L, t, h, unidad="solida", tarrajeo=0, acabado_kPa=0):
    """Cargas de servicio sobre la base de un muro (kN), sumando el muro de cada nivel y su área tributaria de losa.
    niveles: lista desde el nivel del muro hacia arriba, cada uno {"At": m², "losa": "0.20" | "liviana", "techo": bool}.
    Pm = CM + 100 % CV (E.070 19.1b); Pg = CM + 25 % CV (E.070 26.3 remite a la E.030: art. 31, categoría C).
    Sin reducción de carga viva (art. 10): la E.070 pide el 100 % de la sobrecarga en 19.1b.
    acabado_kPa y tarrajeo (m por cara) son datos del proyecto: la E.020 da pesos unitarios, no espesores."""
    L, t, h, tar, acab = map(fr, (L, t, h, tarrajeo, acabado_kPa))
    g = E020_GAMMA[unidad]
    CM = CV = F(0)
    for nv in niveles:
        At = fr(nv["At"])
        muro = g * t * h * L + 2 * E020_GAMMA["mortero_cemento"] * tar * h * L
        losa = E020_ALIGERADO[nv["losa"]] * At if nv["losa"] in E020_ALIGERADO else F(0)
        CM += muro + losa + acab * At
        CV += (E020_CV["techo_liviano"] if nv["losa"] == "liviana" else E020_CV["techo_losa"] if nv.get("techo") else E020_CV["vivienda"]) * At
    Pm, Pg = CM + CV, CM + F(1, 4) * CV
    return R("Cargas sobre el muro (E.020)", "cumple_requisito",
             ["E020-2006#Anexo1", "E020-2006#6.1-6.4-Tabla1", "E020-2006#7", "E030-2026#31", "E070-2006#19.1b", "E070-2006#26.3"],
             valor={"CM_kN": CM, "CV_kN": CV, "Pm_kN": Pm, "Pg_kN": Pg, "Pm_MN": Pm / 1000, "Pg_MN": Pg / 1000},
             supuestos=["área tributaria de cada nivel dada por el proyecto", "acabados y tarrajeo: espesores del proyecto",
                        "losa aligerada en una dirección de la Tabla del Anexo 1 (vigueta 0,10 m @ 0,40 m)"])


# ================================================================ PERÚ — E.060 (lo que la E.070 remite: anclajes, empalmes, Ec, losas)
# Unidades: MPa y mm. Las raíces se calculan en coma flotante (√f'c no es racional); el resultado se informa en mm sin redondear.
DB_3_4 = 19.1          # mm: límite "barras de 3/4" y menores" (3/4" = 19,05 mm)


def _raiz_fc(fc):
    return min(math.sqrt(float(fc)), 8.3)        # 12.1.2: √f'c ≤ 8,3 MPa


def e060_ld(fy, fc, db, psi_t=1, psi_e=1, lam=1, tabla=True, cb=None, ktr=0):
    """12.2: longitud de desarrollo en tracción (mm), ≥ 300 mm.
    tabla=True: Tabla 12.1 (solo si se cumplen sus condiciones de espaciamiento, recubrimiento y estribos).
    tabla=False: ecuación 12-1 de 12.2.3 con (cb + Ktr)/db ≤ 2,5 (se permite Ktr = 0).
    Tope Ψt·Ψe ≤ 1,7: la E.060 (edición SENCICO y texto oficial del portal MVCS) imprime "Ψt Ψs", que nunca actuaría;
    se aplica Ψt·Ψe como NSR-10 C.12.2.4 b) y ACI 318-25 Tabla 25.4.2.5 y R25.4.2.5 (interpretación técnica, decisión de
    Sergio 30-nov; evidencias en 04_reglas/pasajes/revision/)."""
    fy, db, rc = float(fy), float(db), _raiz_fc(fc)
    pas = ["E060-2009#12.2.1-12.2.2-Tabla12.1", "E060-2009#12.2.4-Tabla12.2"]
    te = min(psi_t * psi_e, 1.7)                     # Ψt·Ψe ≤ 1,7
    if tabla:
        ld = fy * te * lam / ((2.6 if db <= DB_3_4 else 2.1) * rc) * db
        sup = ["se cumplen las condiciones de la Tabla 12.1 (espaciamiento ≥ db o 2 db, recubrimiento ≥ db, estribos mínimos)"]
    else:
        if cb is None:
            return R("ℓd 12.2.3", "dato_faltante", pas + ["E060-2009#12.2.3"], detalle="falta cb (recubrimiento o media separación)")
        psi_s = 0.8 if db <= DB_3_4 else 1.0
        ld = fy / (1.1 * rc) * te * psi_s * lam / min((float(cb) + float(ktr)) / db, 2.5) * db
        pas.append("E060-2009#12.2.3"); sup = ["Ktr según 12-2 o 0"]
    v = max(ld, 300.0)
    return R("Longitud de desarrollo ℓd", "cumple_requisito", pas, valor=v, limite=300.0, supuestos=sup,
             detalle=f"ℓd calculado {ld:.0f} mm; mínimo 300 mm")


def e060_ldg(fy, fc, db, psi_e=1, lam=1, factor=1):
    """12.5: desarrollo de gancho estándar en tracción (mm): (0,24 Ψe λ fy/√f'c) db × factor, ≥ menor(8 db, 150 mm)."""
    db = float(db)
    l = 0.24 * psi_e * lam * float(fy) / _raiz_fc(fc) * db * float(factor)
    m = min(8 * db, 150.0)
    return R("Desarrollo de gancho ℓdg", "cumple_requisito", ["E060-2009#12.5", "E060-2009#7.1"], valor=max(l, m), limite=m,
             detalle=f"ℓdg calculado {l:.0f} mm; mínimo {m:.0f} mm")


def e060_ldc(fy, fc, db, factor=1):
    """12.3: desarrollo a compresión (mm): mayor(0,24 fy/√f'c·db ; 0,043 fy·db) × factor, ≥ 200 mm."""
    fy, db = float(fy), float(db)
    l = max(0.24 * fy / _raiz_fc(fc) * db, 0.043 * fy * db) * float(factor)
    return R("Desarrollo a compresión ℓdc", "cumple_requisito", ["E060-2009#12.3"], valor=max(l, 200.0), limite=200.0)


def e060_traslape(ld, as_prop_sobre_req=1, pct_empalmado=100):
    """12.15 y Tabla 12.3: Clase A (1,0 ℓd) si As prop/As req ≥ 2 y se empalma ≤ 50 %; si no, Clase B (1,3 ℓd); ≥ 300 mm.
    Sin cálculo de As requerido se toma Clase B. ℓd sin el factor de 12.2.5."""
    clase = "A" if float(as_prop_sobre_req) >= 2 and float(pct_empalmado) <= 50 else "B"
    v = max((1.0 if clase == "A" else 1.3) * float(ld), 300.0)
    return R(f"Traslape clase {clase}", "cumple_requisito", ["E060-2009#12.14.2-12.15.2-Tabla12.3", "E070-2006#11.5"], valor=v, limite=300.0,
             supuestos=["porcentajes intermedios entre 50 % y 100 %: la Tabla 12.3 no los fija (se toma Clase B)"],
             detalle="E.070 11.5: en albañilería confinada no se traslapa el vertical en el 1.er entrepiso ni en zonas confinadas; su propio traslape es 45 db")


def e060_recubrimiento(condicion, elemento=None, db=None):
    """7.7.1 (mm). condicion: 'contra_suelo' (70), 'suelo_o_intemperie' (50 si db ≥ 3/4", 40 si menor),
    'interior' con elemento 'losa_muro_vigueta' (40 si db ≥ 1 11/16", 20 si ≤ 1 3/8"), 'viga_columna' (40),
    'cascara' (20 si db ≥ 3/4", 15 si menor). En albañilería confinada la E.070 11.10 fija su propio recubrimiento."""
    db = float(db) if db is not None else 0
    if condicion == "contra_suelo":
        v = 70
    elif condicion == "suelo_o_intemperie":
        v = 50 if db >= DB_3_4 else 40
    else:
        v = {"losa_muro_vigueta": 40 if db >= 42.9 else 20, "viga_columna": 40, "cascara": 20 if db >= DB_3_4 else 15}[elemento]
    return R("Recubrimiento mínimo 7.7.1", "cumple_requisito", ["E060-2009#7.7.1"], valor=F(v), limite=F(v))


def e060_Ec(fc, wc=None):
    """8.5: Ec = 4700 √f'c (MPa, peso normal ≈ 2300 kg/m³) o Ec = wc^1,5 · 0,043 √f'c (1450 ≤ wc ≤ 2500 kg/m³)."""
    r = math.sqrt(float(fc))
    return 4700 * r if wc is None else float(wc) ** 1.5 * 0.043 * r


E070_EM = {"arcilla": 500, "silico": 600, "concreto": 700}     # E.070 24.7: Em = k · f'm


def pe_relacion_Ec_Em(fc, fm, unidad="arcilla"):
    """E.070 24.6 + 24.7 + E.060 8.5: n = Ec/Em para transformar el concreto de las columnas en albañilería equivalente."""
    Ec, Em = e060_Ec(fc), E070_EM[unidad] * float(fm)
    return R("Relación Ec/Em", "cumple_requisito", ["E060-2009#8.5.1-8.5.2", "E070-2006#24.7", "E070-2006#24.6"],
             valor={"Ec_MPa": Ec, "Em_MPa": Em, "n": Ec / Em})


def e060_espesor_minimo(luz_mm, tipo, apoyo, fy=420):
    """9.6.2.1 + Tabla 9.1: espesor mínimo sin calcular deflexiones (referencia; no aplica si soporta tabiques dañables).
    tipo: 'maciza' o 'nervada' (aligerado, interpretación pendiente); apoyo: 'simple', 'un_extremo', 'ambos', 'voladizo'.
    Si fy ≠ 420 MPa se multiplica por (0,4 + fy/700). ℓ: la norma no dice si es luz libre o a ejes."""
    div = {"maciza": {"simple": 20, "un_extremo": 24, "ambos": 28, "voladizo": 10},
           "nervada": {"simple": 16, "un_extremo": F(37, 2), "ambos": 21, "voladizo": 8}}[tipo][apoyo]
    h = fr(luz_mm) / div * (1 if fr(fy) == 420 else F(2, 5) + fr(fy) / 700)
    return R("Espesor mínimo Tabla 9.1", "cumple_requisito", ["E060-2009#9.6.2.1-Tabla9.1"], valor=h, limite=h,
             supuestos=["aligerado leído como losa nervada", "ℓ: luz libre o a ejes no está definido", "solo si no soporta tabiques dañables"])


# ================================================================ NSR-10 Título D, muros confinados (N, mm, MPa)
PHI_CORTANTE_D1072 = 0.50   # D.10.7.2 (d)
PASAJES_D10718 = ["NSR10-TituloD#D.10.7.7", "NSR10-TituloD#D.10.7.2", "NSR10-TituloD#D.5.4.1-D.5.4.5"]


def co_cortante_D10718(Vu_N, Pu_N, fm_MPa, t_mm, L_libre_mm, L_total_mm):
    """D.10.7.7, ecuación D.10.7-18, de UN muro confinado sin aberturas (D.10.3.1: cada paño entre vanos es un muro):
    Vu ≤ φ·Vn, φ = 0,50 (D.10.7.2 d); Vn = (√f'm/12 + Pu/(3·Ae))·Amv ≤ (√f'm/6)·Amv.
    Decisiones de Sergio (4-dic-2026, 03_diseno/diagonales_fem/DUDAS_TITULOD.md):
      Amv = t·L_libre (espesor real × longitud del paño entre caras de columnas, área bruta; las columnas no suman);
      Pu = 0,9·D por área tributaria, sin viva; si sale tensión (Pu < 0) se toma 0.
    Ae = t·L_total (D.5.4.1: en confinada incluye los elementos de confinamiento; columnas del ancho del muro).
    Sensibilidad: φVn con Amv = t·L_total. √f'm en coma flotante."""
    Vu, Pu, fm, t, Ll, Lt = (float(x) for x in (Vu_N, Pu_N, fm_MPa, t_mm, L_libre_mm, L_total_mm))
    if min(fm, t, Ll) <= 0 or Lt < Ll:
        raise ValueError("f'm, t y L_libre deben ser > 0 y L_total ≥ L_libre")
    Pu = max(Pu, 0.0)
    Ae = t * Lt
    vn = lambda Amv: min((math.sqrt(fm) / 12 + Pu / (3 * Ae)) * Amv, math.sqrt(fm) / 6 * Amv)
    Vn = vn(t * Ll)
    phiVn = PHI_CORTANTE_D1072 * Vn
    return R("Cortante del muro D.10.7-18", _ok(Vu <= phiVn * (1 + 1e-12)),   # 1e-12: empate exacto sin ruido de coma flotante
 PASAJES_D10718, valor=Vu, limite=phiVn,
             supuestos=["Amv = t × paño sin columnas; Ae = t × longitud total (decisión de Sergio 4-dic-2026)",
                        "Pu = 0,9·D sin carga viva; 0 si sale tensión (decisión de Sergio 4-dic-2026)",
                        "Vu y Pu del análisis (reparto por rigidez): dato de entrada"],
             detalle={"Vn_N": Vn, "Amv_mm2": t * Ll, "Ae_mm2": Ae, "Pu_usado_N": Pu,
                      "tope_activo": Vn == math.sqrt(fm) / 6 * t * Ll,
                      "phiVn_con_L_total_N": PHI_CORTANTE_D1072 * vn(t * Lt)})


def co_axial_bloque_ph_D10322(Pu_N, fm_MPa, t_mm, L_total_mm, pisos, piso):
    """D.10.3.2.2: bloque de perforación horizontal de arcilla solo en edificaciones de 1–2 pisos o en los 2 pisos
    superiores, y en muros con Pu/Ae ≤ 0,15 f'm. Ae = t·L_total (D.5.4.1). Pu: dato de entrada. Duda abierta: aquí es un
    tope de compresión y el lado seguro sería la combinación de MAYOR compresión, no 0,9·D (la decisión del 4-dic es
    para el cortante)."""
    Pu, fm, Ae = max(float(Pu_N), 0.0), float(fm_MPa), float(t_mm) * float(L_total_mm)
    permitido = pisos <= 2 or piso > pisos - 2
    return R("Bloque de perforación horizontal D.10.3.2.2", _ok(permitido and Pu / Ae <= 0.15 * fm),
             ["NSR10-TituloD#D.10.3.1-D.10.3.2", "NSR10-TituloD#D.5.4.1-D.5.4.5"], valor=Pu / Ae, limite=0.15 * fm,
             detalle="; ".join(x for x in ("" if permitido else "piso no permitido para bloque de perforación horizontal",
                                           "" if Pu / Ae <= 0.15 * fm else "Pu/Ae > 0,15 f'm") if x))


# ================================================================ autoprueba (cálculos a mano)
def _autoprueba():
    # E.3.6-2 con el ejemplo del agente de pasajes: B = 6 m
    m = lambda d, y, L: {"id": "", "piso": 1, "dir": d, "x0": F(0), "y0": fr(y), "x1": fr(L), "y1": fr(y), "L": fr(L), "t": F(1, 10),
                         "portante": True, "confinado": True, "continuo": True, "abertura": False}
    r = co_simetria_E362([m("X", 0, 6), m("X", 6, 6)], (0, 0, 6, 6), "X"); assert r["valor"] == 0 and r["estado"] == "cumple_requisito"
    r = co_simetria_E362([m("X", 0, 6), m("X", 6, 3)], (0, 0, 6, 6), "X"); assert r["valor"] == F(1, 6) and r["estado"] == "hallazgo"
    r = co_simetria_E362([m("X", 0, 6)], (0, 0, 6, 6), "X"); assert r["valor"] == F(1, 2)
    # E.3.6.3: dos planos iguales = 1/2 (cumple, límite inclusivo "no más de la mitad")
    assert co_mismo_plano_E363([m("X", 0, 3), m("X", 6, 3)], "X")["estado"] == "cumple_requisito"
    assert co_mismo_plano_E363([m("X", 0, 4), m("X", 6, 2)], "X")["estado"] == "hallazgo"
    assert co_separacion_columnas_E433("3.0", "0.11", "2.40")["limite"] == F(18, 5)          # mín(3,85; 3,60; 4) = 3,60
    assert co_altura_libre_E351("3.30", "0.11")["estado"] == "hallazgo"                       # 3,30 > 2,75
    assert co_espesor_E35(100, "alta", 2, 2)["estado"] == "cumple_requisito"
    assert co_continuidad_E13411("4.0", "1.9")["estado"] == "hallazgo"
    assert co_continuidad_E13411("4.0", "0")["estado"] == "cumple_requisito"          # termina en el entrepiso
    assert co_continuidad_E13411("0", "3.0")["estado"] == "hallazgo"                  # no nace en el 1.er piso
    assert co_continuidad_E13411("4.0", "4.0", llega_a_cubierta=False)["estado"] == "hallazgo"
    assert co_continuidad_E13411("3.0", "4.5")["valor"] == 3                          # cuenta solo L1
    assert pe_espesor_191a("0.13", "2.40", 3)["limite"] == F(12, 100)
    assert pe_separacion_columnas_201b("5.2", "2.6")["estado"] == "hallazgo"                 # 2 × 2,6 = 5,2 pero tope 5 m
    # 19.1b: Pm = 0,15 MN, L = 3 m, t = 0,13 m, h = 2,4 m, f'm = 6,4 MPa
    r = pe_esfuerzo_axial_191b("0.15", "3", "0.13", "2.4", "6.4")
    assert r["limite"] == min(F(2, 10) * F(64, 10) * (1 - (F(24, 10) / (35 * F(13, 100))) ** 2), F(96, 100))
    assert pe_alpha_263("1", "3", "9") == F(1, 3) and pe_alpha_263("1", "3", "2") == 1 and ALPHA_263 == F(1, 3)
    assert pe_vm_263("0.8", "1", "0.13", "3", "0.1") == F(1, 2) * F(8, 10) * F(13, 100) * 3 + F(23, 1000)
    assert pe_factor_27c("1", "0.2") == 3 and pe_factor_27c("1", "0.8") == 2
    r = pe_cortante_basal_E030("0.35", "1.15", "1", "5.4", "S2")
    assert r["valor"]["C"] == F(5, 2) and r["valor"]["R"] == 3 and r["valor"]["V"] == F(35, 100) * F(5, 2) / 3 * F(115, 100)
    Fi, Ve = pe_fuerzas_altura_35(["1", "1"], ["2.6", "5.2"], "0.3", "0.09")
    assert Fi[1] == 2 * Fi[0] and Ve[0] == F(3, 10)
    assert pe_resistencias_tabla9("kk_industrial")["valor"]["vm"] == F(8, 10)
    # cargas: muro de 3 m × 0,13 × 2,4 sólido (18 kN/m³) = 16,848 kN por nivel; 2 niveles con At = 6 m²:
    # entrepiso aligerado 0,20 (3,0 kPa) + CV vivienda 2,0; techo aligerado 0,20 + CV techo 1,0
    c = pe_cargas_muro([{"At": 6, "losa": "0.20"}, {"At": 6, "losa": "0.20", "techo": True}], "3", "0.13", "2.4")["valor"]
    assert c["CM_kN"] == 2 * F(16848, 1000) + 2 * 18 and c["CV_kN"] == 12 + 6
    assert c["Pm_kN"] == c["CM_kN"] + 18 and c["Pg_kN"] == c["CM_kN"] + F(18, 4)
    # E.060 con f'c = 21 MPa (√21 = 4,5826), fy = 420 MPa, barra de 3/8" (db = 9,5 mm)
    ap = lambda a, b, tol=0.5: abs(a - b) <= tol
    ld = e060_ld(420, 21, 9.5)["valor"]; assert ap(ld, 420 / (2.6 * math.sqrt(21)) * 9.5)        # 334,9 mm
    assert e060_ld(420, 21, 6)["valor"] == 300.0                                                   # mínimo 300 mm
    assert ap(e060_ld(420, 21, 9.5, tabla=False, cb=25)["valor"], max(420 / (1.1 * math.sqrt(21)) * 0.8 / 2.5 * 9.5, 300))   # (cb/db) topado en 2,5 → 253 → 300
    assert ap(e060_ld(420, 21, 25.4, tabla=False, cb=40)["valor"], 420 / (1.1 * math.sqrt(21)) * 1.0 / (40 / 25.4) * 25.4)  # barra 1": Ψs = 1,0
    assert ap(e060_ld(420, 21, 9.5, psi_t=1.3, psi_e=1.5)["valor"], 420 * 1.7 / (2.6 * math.sqrt(21)) * 9.5)  # 1,3·1,5 = 1,95 → tope 1,7
    assert ap(e060_ldg(420, 21, 9.5)["valor"], 0.24 * 420 / math.sqrt(21) * 9.5)                  # 209 mm
    assert ap(e060_ldc(420, 21, 9.5)["valor"], 0.24 * 420 / math.sqrt(21) * 9.5)                  # mayor que 0,043·fy·db = 171,6
    assert ap(e060_traslape(ld)["valor"], 1.3 * ld) and ap(e060_traslape(ld, 2, 50)["valor"], ld)
    assert e060_recubrimiento("contra_suelo")["valor"] == 70 and e060_recubrimiento("interior", "viga_columna")["valor"] == 40
    n = pe_relacion_Ec_Em(21, 6.4)["valor"]; assert ap(n["Ec_MPa"], 4700 * math.sqrt(21)) and n["Em_MPa"] == 3200
    assert e060_espesor_minimo(4000, "nervada", "simple")["valor"] == 250
    # D.10.7-18: f'm 4 MPa (√ = 2), t 110, paño 2700, total 3000 mm, Pu 50 kN: Ae = 330 000; Amv = 297 000;
    # (2/12 + 50 000/990 000)·297 000 = 49 500 + 15 000 = 64 500 N ≤ tope 2/6·297 000 = 99 000 → φVn = 32 250 N
    r = co_cortante_D10718(30000, 50000, 4, 110, 2700, 3000)
    assert ap(r["limite"], 32250, 1e-6) and r["estado"] == "cumple_requisito" and not r["detalle"]["tope_activo"]
    assert co_cortante_D10718(33000, 50000, 4, 110, 2700, 3000)["estado"] == "hallazgo"
    assert ap(co_cortante_D10718(0, -10000, 4, 110, 2700, 3000)["detalle"]["Vn_N"], 49500, 1e-6)   # tensión → Pu = 0
    assert co_cortante_D10718(0, 1e7, 4, 110, 2700, 3000)["detalle"]["tope_activo"]                # tope √f'm/6
    # D.10.3.2.2: 0,15·4 = 0,6 MPa; Pu/Ae = 150 000/330 000 = 0,4545 → cumple; piso 1 de 3 pisos → no permitido
    assert co_axial_bloque_ph_D10322(150000, 4, 110, 3000, 2, 1)["estado"] == "cumple_requisito"
    assert co_axial_bloque_ph_D10322(150000, 4, 110, 3000, 3, 1)["estado"] == "hallazgo"
    print("autoprueba: OK (todos los valores esperados calculados a mano en los comentarios)")


def _plano_prueba():
    d = RAIZ / "05_demo" / "plano_prueba"
    ms = muros_csv(d / "muros.csv")
    rect = (0, 0, 6, 10)                       # lote 6 × 10 m a ejes (datos_generales.yaml)
    print("\nPlano de prueba 6 × 10 m (datos ficticios), métodos NO liberados:")
    out = []
    for niv in (1, 2):
        for dr in ("X", "Y"):
            out.append((f"N{niv} {dr}", co_simetria_E362(ms, rect, dr, niv)))
            out.append((f"N{niv} {dr}", co_mismo_plano_E363(ms, dr, niv)))
    out.append(("PE", pe_proporcion_153("10", "6", "5.4")))
    out.append(("PE", pe_espesor_191a("0.13", "2.40", 3)))
    out.append(("CO", co_espesor_E35(130, "alta", 2, 1)))
    out.append(("CO", co_altura_libre_E351("2.40", "0.13")))
    for k, r in out:
        v = r["valor"]
        v = f"{float(v):.3f}" if isinstance(v, F) else v
        lim = f"{float(r['limite']):.3f}" if isinstance(r["limite"], F) else r["limite"]
        print(f"  {k:6} {r['criterio']:28} {r['estado']:17} valor={v} límite={lim}  {r['detalle']}")


if __name__ == "__main__":
    _autoprueba()
    _plano_prueba()
