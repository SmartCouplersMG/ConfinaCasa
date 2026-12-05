"""Análisis sísmico aproximado de una casa de Colombia, informativo para el ingeniero (tarjeta de Resultados, prueba 3D).

No decide si la casa cumple (D4: una casa del Título E se aprueba por E.3.6.4); el estado de la app no lo usa.
Modelo (motor/reparto_pe.py, supuestos S1–S4 aprobados 4-dic-2026): cada paño confinado es un voladizo de la altura libre,
k = 1/(h³/(3I) + 1,2h/(0,4A)); diafragma rígido por piso; centro de masas supuesto al centro del rectángulo de muros;
reparto con e = 0 y ±0,05·B (fracción = máximo de los tres). Validación con elementos finitos de cáscara:
03_diseno/estructural_3d/validacion_fem/INFORME.md (válido como reparto por muro en 1 piso; en 2 pisos solo orienta).
Demanda: fuerza horizontal equivalente del Título A (SISMO_TITULOA_CO.yaml, D1–D6); E = Fs/R (A.3.1.1).
Capacidad por paño: D.10.7-18 (metodos.co_cortante_D10718), combinaciones B.2.4-5 y B.2.4-7 con ±E (C2) y la axial por
volteo PE = M·A·c/I (cota superior, acople total): Pu = 0,9D − PE para el cortante (tensión → 0). f'm es un SUPUESTO.
Lo usan 03_diseno/estructural_3d/generar.py y /api/analisis_sismico.
"""
import copy
import csv
import math
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "motor"), str(RAIZ / "app")]
import memoria  # noqa: E402
import metodos  # noqa: E402
import proyecto  # noqa: E402
import reparto_pe  # noqa: E402
from modelo3d import modelo3d  # noqa: E402

FM_SUPUESTO = 4.0       # MPa: f'm no sale de ninguna tabla aprobada (dato del ensayo de la mampostería)


def _libre(m, cols):
    """Longitud del paño sin las columnas que lo tocan (mm) y lista de columnas sobre él."""
    x0, y0, x1, y1, t = m["x0"], m["y0"], m["x1"], m["y1"], m["t"]
    L = math.hypot(x1 - x0, y1 - y0)
    c, s = (x1 - x0) / L, (y1 - y0) / L
    tapado, sobre = [], []
    for x, y, piso, bx, by in cols:
        if piso != m["piso"]:
            continue
        a = (x - x0) * c + (y - y0) * s                 # a lo largo del muro
        d = abs(-(x - x0) * s + (y - y0) * c)           # distancia al eje
        ancho = abs(bx * c) + abs(by * s)               # dimensión de la columna a lo largo del muro
        if d <= t / 2 + 0.05 and -ancho / 2 - 0.02 <= a <= L + ancho / 2 + 0.02:
            tapado.append((max(a - ancho / 2, 0), min(a + ancho / 2, L)))
            sobre.append([x, y])
    tapado.sort()
    total, fin = 0.0, -1.0
    for p, q in tapado:                                 # unión de intervalos
        if q > fin:
            total += q - max(p, fin); fin = q
    return max(L - total, 0.0) * 1000, L * 1000, sobre


def centro_rigidez(ts, xc, yc):
    T = np.array([[t["c"], t["s"], t["s"] * (t["x"] - xc) - t["c"] * (t["y"] - yc)] for t in ts])
    K = T.T @ (np.array([t["k"] for t in ts])[:, None] * T)
    Ki = np.linalg.inv(K)
    return xc - Ki[2, 1] / Ki[2, 2], yc + Ki[2, 0] / Ki[2, 2]


# Demanda sísmica, NSR-10 Título A (pasajes 04_reglas/pasajes/SISMO_TITULOA_CO.yaml, aprobados 4-dic con D1–D6). Valores
# que no salen del proyecto: SUPUESTOS, rotulados.
SISMO_PAS = "04_reglas/pasajes/SISMO_TITULOA_CO.yaml"
PERFIL = "D"          # SUPUESTO: A.2.4 no da perfil por defecto (lo fija el geotecnista)
FA = {"D": [1.6, 1.4, 1.2, 1.1, 1.0]}; FV = {"D": [2.4, 2.0, 1.8, 1.6, 1.5]}      # Tablas A.2.4-3 y A.2.4-4, fila D
SISMO_FUENTE = {"Fa": "NSR10-TituloA#TablaA.2.4-3", "Fv": "NSR10-TituloA#TablaA.2.4-4", "I": "NSR10-TituloA#A.2.5",
                "Sa": "NSR10-TituloA#A.2.6.1", "Ta": "NSR10-TituloA#A.4.2", "Vs": "NSR10-TituloA#A.4.3.1",
                "Fx": "NSR10-TituloA#A.4.3.2", "R": "NSR10-TituloA#A.3.3.3", "R0": "NSR10-TituloA#TablaA.3-1-2g",
                "phi_p": "NSR10-TituloA#TablaA.3-6", "Aa_Av": "TAB-CO-A4 (fila aprobada)"}


def parametros(Aa, Av, phi_p):
    return {"Aa": Aa, "Av": Av, "Fa": float(np.interp(Aa, [0.1, 0.2, 0.3, 0.4, 0.5], FA[PERFIL])),
            "Fv": float(np.interp(Av, [0.1, 0.2, 0.3, 0.4, 0.5], FV[PERFIL])), "I": 1.0,     # grupo I (vivienda)
            "R": phi_p * 1.0 * 1.0 * 2.0, "Ct": 0.049, "alfa": 0.75}                         # R = φa·φp·φr·R0, φa = φr = 1 (supuesto)


def sismo_co(Aa, Av, Fa, Fv, I, R, Ct, alfa, niveles):
    """niveles = [(nombre, h_x en m desde la base, W_x en kN)] de abajo arriba. Fuerza horizontal equivalente:
    Ta = Ct·h^α; TC = 0,48·Av·Fv/(Aa·Fa); Sa = 2,5·Aa·Fa·I si T ≤ TC (si no, 1,2·Av·Fv·I/T); Vs = Sa·W;
    Fx = Cvx·Vs con Cvx = Wx·hx^k/Σ(Wi·hi^k), k = 1 si T ≤ 0,5 s; fuerzas para el diseño = Fs/R."""
    hn = max(h for _, h, _ in niveles)
    T = Ct * hn ** alfa
    TC = 0.48 * Av * Fv / (Aa * Fa)
    TL = 2.4 * Fv
    Sa = 2.5 * Aa * Fa * I if T <= TC else (1.2 * Av * Fv * I / T if T <= TL else 1.2 * Av * Fv * TL * I / T ** 2)
    W = sum(w for *_, w in niveles)
    k = 1.0 if T <= 0.5 else (0.75 + 0.5 * T if T < 2.5 else 2.0)
    den = sum(w * h ** k for _, h, w in niveles)
    F = [{"nivel": n, "h": h, "W": w, "Fs": Sa * W * w * h ** k / den} for n, h, w in niveles]
    for f in F:
        f["E"] = f["Fs"] / R
    return {"T": T, "TC": TC, "Sa": Sa, "W": W, "Vs": Sa * W, "k": k, "R": R, "fuerzas": F}


def cargas(p, niv, pisos):
    """D y L por piso desde el avalúo de la memoria (app/memoria.py, Título B; pasajes en revisión). Peso sísmico del nivel n
    (losa sobre el piso n) = muerta en planta + mitad de los muros de abajo + mitad de los de arriba (supuesto usual)."""
    filas, tot, sup = memoria.avaluo(p, memoria._correa(p, None)[0])
    out = []
    for n in sorted(tot):
        t = tot[n]
        arriba = tot.get(n + 1, {}).get("muros_kN", 0.0)
        q = lambda tipo: sum(f["valor"] for f in filas if f["piso"] == n and f["tipo"] == tipo and "muros" not in f["concepto"])
        muro = next((f["valor"] for f in filas if f["piso"] == n and "muros" in f["concepto"]), 0.0)
        out.append({"nivel": n, "z": sum(float(niv[n][k]) for k in ("z_base", "H", "hv", "hl")), "area": t["area_m2"],
                    "D_kN_m2": q("muerta") + q("cubierta"), "L_kN_m2": q("viva") + q("viva cubierta"), "muro_kN_m2": muro,
                    "D_kN": t["D_planta_kN"], "L_kN": t["L_kN"], "muros_kN": t["muros_kN"],
                    "W_kN": t["D_planta_kN"] + 0.5 * t["muros_kN"] + 0.5 * arriba,
                    "conceptos": [[f["tipo"], f["concepto"], f["valor"], ", ".join(f["fuente"])] for f in filas if f["piso"] == n]})
    return out, sup


def analizar(p, fm_MPa=FM_SUPUESTO, origen=""):
    """Modelo analítico y demanda sísmica de un proyecto de Colombia (dict). Devuelve (est, arq): est = datos del modelo
    estructural más `resultado` por piso y dirección; arq = modelo 3D de la app (app/modelo3d.py)."""
    if p.get("pais") not in ("CO", "PE"):
        raise ValueError("país sin análisis sísmico")
    arq = modelo3d(p)
    e = proyecto.a_entrada(p)
    h = float(e["altura_libre"]) if not isinstance(e["altura_libre"], dict) else None
    hs = {n: h or float(e["altura_libre"][n]) for n in range(1, int(e["N"]) + 1)}
    # Rigidez: todos los muros de ladrillo del piso (centro de rigidez y giro reales). Resistencia: solo los confinados y
    # continuos, con el reparto entre ellos (lado seguro). Decisión de Sergio, 4-dic-2026.
    todos = reparto_pe.desde_entrada(e, todos=True)
    muros = [m for m in todos if m["motivo"] is None]
    rep = reparto_pe.reparto(muros, hs)
    rep_t = reparto_pe.reparto(todos, hs)
    cols = [[float(c[0]), float(c[1]), int(c[2]), float(c[3]), float(c[4])] for c in e["columnas"]]
    niv = arq["meta"]["niveles"]
    pisos, panos, no_cuentan = [], [], []
    for n in sorted(hs):
        mp = [m for m in muros if m["piso"] == n]
        if not mp:
            raise ValueError(f"el piso {n} no tiene muros confinados (con columna en los dos extremos): sin ellos no hay qué analizar")
        mt = [m for m in todos if m["piso"] == n]
        xs = [m[k] for m in mt for k in ("x0", "x1")]; ys = [m[k] for m in mt for k in ("y0", "y1")]
        xc, yc = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ts = [t for m in mt for t in reparto_pe.tramos(m, hs[n])]
        xr, yr = centro_rigidez(ts, xc, yc)
        z0 = float(niv[n]["z_base"])
        pisos.append({"piso": n, "z0": z0, "h": hs[n], "rect": [min(xs), min(ys), max(xs), max(ys)], "cm": [xc, yc],
                      "cr": [xr, yr], "delta": {d: rep_t[f"{n}{d}"]["delta_max_prom"] for d in "XY"},
                      "diez": {d: rep[f"{n}{d}"]["diez_por_ciento"] for d in "XY"}})
        for m in mt:
            if m["motivo"]:
                no_cuentan.append({"id": m["id"], "muro": m["id"], "piso": n, "x0": m["x0"], "y0": m["y0"], "x1": m["x1"],
                                   "y1": m["y1"], "t_mm": m["t"] * 1000, "motivo": m["motivo"]})
        for m in mp:
            for t in reparto_pe.tramos(m, hs[n]):
                Ll, Lt, sobre = _libre(m, cols)
                panos.append({"id": t["id"], "muro": m["id"], "piso": n, "x0": m["x0"], "y0": m["y0"], "x1": m["x1"],
                              "y1": m["y1"], "t_mm": m["t"] * 1000, "L_libre_mm": Ll, "L_total_mm": Lt, "k": t["k"],
                              "frac": {d: rep[f"{n}{d}"]["fracciones"][t["id"]] for d in "XY"}, "columnas": sobre})
    car, sup_car = cargas(p, niv, pisos)
    for n in sorted(hs):                      # D y L de los niveles que carga el piso, repartidas por longitud de muro (aproximación)
        Dn = sum(c["D_kN"] + c["muros_kN"] for c in car if c["nivel"] >= n)
        Ln = sum(c["L_kN"] for c in car if c["nivel"] >= n)
        Ls = sum(q["L_total_mm"] for q in panos if q["piso"] == n)
        for q in panos:
            if q["piso"] == n:
                f = 1000 * q["L_total_mm"] / Ls
                q["D_N"], q["L_N"] = Dn * f, Ln * f
                q["Pu_09D_N"] = 0.9 * q["D_N"]
    if e["pais"] == "PE":
        est = analizar_pe(p, e, car, sup_car, pisos, panos, cols, origen)
        est["no_cuentan"] = no_cuentan
        return est, arq
    ub = p.get("ubicacion") or {}
    fila = next((r for r in csv.DictReader(open(RAIZ / "04_reglas" / "tablas" / "TAB-CO-A4.csv", encoding="utf-8"))
                 if r["municipio"].upper() == str(ub.get("municipio", "")).upper() and r["departamento"].upper() == str(ub.get("departamento", "")).upper()), None)
    if fila is None:
        raise ValueError("la ubicación no está en el Apéndice A-4 (TAB-CO-A4.csv)")
    peor = max(P["delta"][d] for P in pisos for d in "XY")
    phi_p = 0.8 if peor > 1.4 else 0.9 if peor > 1.2 else 1.0                   # Tabla A.3-6, 1bP / 1aP (Δmáx/Δprom del reparto)
    SISMO = parametros(float(fila["Aa"]), float(fila["Av"]), phi_p)
    sis = sismo_co(niveles=[(c["nivel"], c["z"], c["W_kN"]) for c in car], **SISMO)
    sis["nota"] = (f"Perfil de suelo {PERFIL} SUPUESTO (supuesto de la app, D1: sin estudio de suelos); fila {fila['municipio']} del A-4 "
                   f"({fila['estado']}); h = cara superior del último nivel = {max(c['z'] for c in car):.2f} m (D2); "
                   f"φp = {phi_p} por la irregularidad torsional calculada (Δmáx/Δprom = {peor:.2f}); φa = φr = 1,0 (D6); "
                   "M sin carga viva (D3). Pasajes del Título A aprobados (SISMO_TITULOA_CO.yaml, decisiones D1–D6 de Sergio, 4-dic).")
    est = {"fm_MPa": fm_MPa, "pais": "CO", "cargas": car, "supuestos_cargas": sup_car, "sismo": sis, "sismo_param": SISMO, "sismo_fuente": SISMO_FUENTE, "sismo_nota": sis["nota"],
           "origen": origen,
           "pisos": pisos, "panos": panos, "no_cuentan": no_cuentan, "columnas": cols,
           "kmax": max(q["k"] for q in panos)}
    est["resultado"] = resultado(est, fm_MPa)
    return est, arq


# Perú (pedido de Sergio, 4-dic-2026): mismo modelo de muros y cargas, demanda de la E.030-2026 con R = 3 (sismo severo,
# E.070 22 a) y resistencia de cada muro Vm de E.070 26.3 (α = 1/3, decisión de Sergio; Pg = CM + 25 % CV, art. 31).
# Por piso y dirección: ΣVm de los muros que trabajan en esa dirección (× cos²θ si están inclinados) frente a VE (26.4,
# 23.2 d) y muros que se fisurarían con el sismo moderado (Ve = VE·fracción/2 > 0,55 Vm, 26.2 y 22 b). Informativo:
# no cambia el estado (el 26.4 del motor sigue pidiendo `cargas` declaradas). Δmáx/Δprom se informa, pero R no se reduce
# por torsión: la Tabla N° 12 de la E.030 no está transcrita (la revisa el ingeniero).
UNIDAD_PE = "kk_artesanal"   # SUPUESTO si el proyecto no declara cargas.unidad: el v'm más bajo de la Tabla 9 para arcilla
PE_FUENTE = {"Z": "TAB-PE-E030-AnexoII + E.030 Tabla N° 1", "S": "E030-2026#Tabla4", "V": "E030-2026#34",
             "C": "E030-2026#17-Tabla5, E030-2026#36.1-36.3", "R": "E030-2026#25-Tabla13-26, E070-2006#22-23.2",
             "Fi": "E030-2026#35", "P": "E030-2026#31", "Vm": "E070-2006#26.3", "vm": "E070-2006#13.8-13.9-Tabla9",
             "global": "E070-2006#26.4", "fisura": "E070-2006#26.2"}


def analizar_pe(p, e, car, sup_car, pisos, panos, cols, origen):
    import motor as MT
    # solo se leen la zona y S de la regla (Anexo II y Tabla N° 4 con sus decisiones); Ap no interviene en ellas
    regla = MT.pe_19_2b({**e, "permitir_fila_sin_verificar": True, "Ap_p": {n: 1 for n in range(1, int(e["N"]) + 1)}})
    if "zona" not in regla and str(regla.get("motivo", "")).startswith("perfil_suelo"):
        raise ValueError("falta el tipo de suelo (S0 a S4): respóndalo en «Datos de la casa» y revise de nuevo")
    if "zona" not in regla:
        raise ValueError(f"no se pudo fijar la zona y el suelo ({regla.get('motivo', regla.get('estado'))})")
    suelo = e.get("perfil_suelo")
    if suelo not in metodos.TP_TL:
        raise ValueError("hace falta el perfil de suelo S0 a S4 (TP y TL de la Tabla N° 5)")
    unidad = (p.get("cargas") or {}).get("unidad") or UNIDAD_PE
    vm = float(metodos.pe_resistencias_tabla9(unidad)["valor"]["vm"])
    silico = unidad.startswith("silice")
    for c in car:
        c["P_kN"] = c["W_kN"] + 0.25 * c["L_kN"]                              # E.030 art. 31 b) y d)
    hn = max(c["z"] for c in car)
    b = metodos.pe_cortante_basal_E030(str(MT.Z[regla["zona"]]), str(regla["S"]),
                                        sum(c["P_kN"] for c in car) / 1000, f"{hn:.4f}", suelo)["valor"]
    Fi, _ = metodos.pe_fuerzas_altura_35([f"{c['P_kN']:.6f}" for c in car], [f"{c['z']:.4f}" for c in car], b["V"], b["T"])
    F = [{"nivel": c["nivel"], "h": c["z"], "W": c["P_kN"], "E": float(f) * 1000, "Fs": float(f) * 1000 * float(b["R"])}
         for c, f in zip(car, Fi)]
    sis = {"T": float(b["T"]), "C": float(b["C"]), "R": float(b["R"]), "Z": float(MT.Z[regla["zona"]]), "S": regla["S"],
           "zona": regla["zona"], "suelo": suelo, "W": sum(c["P_kN"] for c in car), "Vs": float(b["V"]) * 1000, "fuerzas": F}
    for q in panos:                            # Pg = CM + 25 % CV, repartida por longitud como en Colombia (aproximación)
        q["Pg_N"] = q["D_N"] + 0.25 * q["L_N"]
    nota = (f"Zona {regla['zona']} (Z = {sis['Z']:g}), suelo {suelo} (S = {regla['S']:g}), U = 1, R = 3 (sismo severo, E.070 22 a); "
            f"T = hn/60 = {sis['T']:.2f} s, C = {sis['C']:g}; P = CM + 25 % CV (art. 31). Vm de 26.3 con α = 1/3 y v'm = {vm:g} MPa "
            f"({unidad}{', SUPUESTO' if unidad == UNIDAD_PE and not (p.get('cargas') or {}).get('unidad') else ''}).")
    est = {"pais": "PE", "vm_MPa": vm, "unidad": unidad, "silico": silico, "cargas": car, "supuestos_cargas": sup_car,
           "sismo": sis, "sismo_param": {"zona": regla["zona"], "Z": sis["Z"], "S": regla["S"], "suelo": suelo, "U": 1, "R": sis["R"]},
           "sismo_fuente": PE_FUENTE, "sismo_nota": nota, "advertencias": regla.get("advertencias", []), "origen": origen,
           "pisos": pisos, "panos": panos, "columnas": cols, "kmax": max(q["k"] for q in panos)}
    est["resultado"] = resultado(est, None)
    return est


def _vm_pe(est, q):
    """Vm de 26.3 del paño (kN), longitud total del muro (incluye las columnas)."""
    return float(metodos.pe_vm_263(f"{est['vm_MPa']}", metodos.ALPHA_263, f"{q['t_mm'] / 1000:.4f}", f"{q['L_total_mm'] / 1000:.4f}",
                                   f"{q['Pg_N'] / 1e6:.8f}", est["silico"])) * 1000


def _cos2(q, d):
    dx, dy = q["x1"] - q["x0"], q["y1"] - q["y0"]
    return (dx if d == "X" else dy) ** 2 / (dx * dx + dy * dy)


def volteo(est, piso, d):
    """M de volteo del piso (N·m) y, por paño, la axial PE = M·A·c/I (N), sección plana sobre todos los paños del piso."""
    ps = [q for q in est["panos"] if q["piso"] == piso]
    A = lambda q: q["t_mm"] * q["L_total_mm"]
    c = lambda q: (q["x0"] + q["x1"]) / 2 if d == "X" else (q["y0"] + q["y1"]) / 2
    At = sum(A(q) for q in ps)
    c0 = sum(A(q) * c(q) for q in ps) / At
    I = sum(A(q) * (c(q) - c0) ** 2 for q in ps)
    F = est["sismo"]["fuerzas"]
    hb = 0.0 if piso == 1 else next(f["h"] for f in F if f["nivel"] == piso - 1)
    M = sum(f["E"] * 1000 * (f["h"] - hb) for f in F if f["nivel"] >= piso)
    return M, {q["id"]: (abs(M * A(q) * (c(q) - c0) / I) if I > 0 else 0.0) for q in ps}


def usos(est, fm_MPa):
    """Por paño y dirección: Vu = cortante de diseño del piso × fracción (kN), φVn de D.10.7-18 con Pu = 0,9D − PE (kN)
    y uso = Vu/φVn. Paños sin fracción en esa dirección o sin longitud libre: sin entrada."""
    out, pe = {}, est.get("pais") == "PE"
    for P in est["pisos"]:
        n = P["piso"]
        V = sum(f["E"] for f in est["sismo"]["fuerzas"] if f["nivel"] >= n)              # kN
        for d in "XY":
            _, PE = ({}, {}) if pe else volteo(est, n, d)
            for q in est["panos"]:
                if q["piso"] != n or q["frac"][d] <= 1e-6 or q["L_libre_mm"] <= 0:
                    continue
                if pe:                             # «phiVn_kN» = Vm de 26.3 (mismo campo para la tarjeta y el 3D)
                    vm = _vm_pe(est, q)
                    out[q["id"], d] = {"Vu_kN": V * q["frac"][d], "phiVn_kN": vm, "uso": V * q["frac"][d] / vm,
                                       "fisura": V * q["frac"][d] / 2 > 0.55 * vm}
                    continue
                r = metodos.co_cortante_D10718(0, 0.9 * q["D_N"] - PE[q["id"]], fm_MPa, q["t_mm"], q["L_libre_mm"], q["L_total_mm"])
                fv = r["limite"] / 1000
                out[q["id"], d] = {"Vu_kN": V * q["frac"][d], "phiVn_kN": fv, "uso": V * q["frac"][d] / fv if fv > 0 else math.inf}
    return out


def resultado(est, fm_MPa):
    """Por piso y dirección: cortante de diseño (Σ E de los niveles que soporta) y cortante de piso que agota el primer
    paño (min φVn/fracción), con Pu = 0,9D − PE (B.2.4-7, la de menor compresión, gobierna el cortante)."""
    if est.get("pais") == "PE":
        return _resultado_pe(est)
    U, out = usos(est, fm_MPa), []
    for P in est["pisos"]:
        n = P["piso"]
        V = sum(f["E"] for f in est["sismo"]["fuerzas"] if f["nivel"] >= n)              # kN
        for d in "XY":
            cap, gob = math.inf, None
            for q in est["panos"]:
                u = U.get((q["id"], d))
                if q["piso"] == n and u and u["phiVn_kN"] / q["frac"][d] < cap:
                    cap, gob = u["phiVn_kN"] / q["frac"][d], q["muro"]
            out.append({"piso": n, "dir": d, "demanda_kN": V, "capacidad_kN": cap if gob else 0.0, "muro": gob,
                        "relacion": (cap / V if gob else 0.0), "delta": P["delta"][d],
                        "torsion": "1bP" if P["delta"][d] > 1.4 else "1aP" if P["delta"][d] > 1.2 else None,
                        "excentricidad_m": abs(P["cr"][1] - P["cm"][1]) if d == "X" else abs(P["cr"][0] - P["cm"][0])})
    return out


def _resultado_pe(est):
    """Por piso y dirección: VE (sismo severo) frente a ΣVm (26.4); `muro` = el más exigido (mayor Vu/Vm del reparto);
    `fisuran` = muros que se fisurarían con el sismo moderado (26.2)."""
    U, out = usos(est, None), []
    for P in est["pisos"]:
        n = P["piso"]
        V = sum(f["E"] for f in est["sismo"]["fuerzas"] if f["nivel"] >= n)
        for d in "XY":
            ps = [q for q in est["panos"] if q["piso"] == n]
            cap = sum(_vm_pe(est, q) * _cos2(q, d) for q in ps)
            us = [(U[q["id"], d], q) for q in ps if (q["id"], d) in U]
            peor = max(us, key=lambda t: t[0]["uso"])[1]["muro"] if us else None
            out.append({"piso": n, "dir": d, "demanda_kN": V, "capacidad_kN": cap, "muro": peor, "relacion": cap / V if V else 0.0,
                        "fisuran": sorted({q["muro"] for u, q in us if u["fisura"]}), "delta": P["delta"][d],
                        "torsion": "giro" if P["delta"][d] > UMBRAL_TORSION else None,
                        "excentricidad_m": abs(P["cr"][1] - P["cm"][1]) if d == "X" else abs(P["cr"][0] - P["cm"][0])})
    return out


def vista3d(est):
    """Datos para la capa «Sismo» del visor 3D (app/web/visor3d.html): pisos con centro de masas y de rigidez, fuerza E
    del nivel y Δmáx/Δprom; paños con su uso Vu/φVn por dirección."""
    U = usos(est, est.get("fm_MPa"))
    F = {f["nivel"]: f["E"] for f in est["sismo"]["fuerzas"]}
    r = lambda v: round(v, 3)
    return {"pais": est.get("pais", "CO"), "pisos": [{"piso": P["piso"], "z0": r(P["z0"]), "h": P["h"], "rect": [r(v) for v in P["rect"]],
                       "cm": [r(v) for v in P["cm"]], "cr": [r(v) for v in P["cr"]], "delta": {d: r(P["delta"][d]) for d in "XY"},
                       "E_kN": r(F.get(P["piso"], 0.0)), "V_kN": r(sum(e for n, e in F.items() if n >= P["piso"]))}
                      for P in est["pisos"]],
            "panos": [{"id": q["id"], "muro": q["muro"], "piso": q["piso"], "x0": q["x0"], "y0": q["y0"], "x1": q["x1"], "y1": q["y1"],
                       "t": q["t_mm"] / 1000, "uso": {d: {k: r(v) for k, v in U[q["id"], d].items()} for d in "XY" if (q["id"], d) in U}}
                      for q in est["panos"]],
            "no_cuentan": [{k: q[k] for k in ("id", "muro", "piso", "x0", "y0", "x1", "y1", "motivo")} | {"t": q["t_mm"] / 1000}
                           for q in est.get("no_cuentan", [])]}


# Propuesta para reducir el giro por torsión (pedido de Sergio, 4-dic-2026). Es un buscador, NO un chequeo: prueba los
# cambios de motor/propuesta_muros.py (volver de carga un divisorio, muro nuevo sobre una línea del dibujo, cerrar una
# ventana) en el piso y la dirección que giran y se queda con el que más acerca Δmáx/Δprom a 1. Solo reparto por rigidez
# (rápido); el servidor evalúa después el plano elegido con el motor y con analizar(). Sin casos ciegos: la puerta no lo carga.
UMBRAL_TORSION = 1.2      # Tabla A.3-6 (en Perú, solo umbral de aviso de la app: la Tabla N° 12 de la E.030 no está transcrita): irregularidad torsional 1aP si Δmáx/Δprom > 1,2
MAX_ACCIONES_TORSION = 3


def torsiones(p):
    """Δmáx/Δprom por (piso, dirección), solo con el reparto (sin cargas ni 3D)."""
    e = proyecto.a_entrada(p)
    h = float(e["altura_libre"]) if not isinstance(e["altura_libre"], dict) else None
    hs = {n: h or float(e["altura_libre"][n]) for n in range(1, int(e["N"]) + 1)}
    rep = reparto_pe.reparto(reparto_pe.desde_entrada(e, todos=True), hs)      # rigidez con todos los muros
    return {(n, d): float(rep[f"{n}{d}"]["delta_max_prom"]) for n in hs for d in "XY" if f"{n}{d}" in rep}


def _con_columnas(q, c):
    """Copia para el tanteo con columnas en los extremos del muro cambiado (si no hay una ahí): sin ellas no estaría confinado."""
    for x, y in ((c["x0"], c["y0"]), (c["x1"], c["y1"])):
        if not any(k["piso"] == c["piso"] and math.hypot(k["x"] - x, k["y"] - y) <= 0.05 for k in q["columnas"]):
            q["columnas"].append({"piso": c["piso"], "x": x, "y": y, "bx": 0.15, "by": 0.15, "origen": "usuario"})
    return q


def _pegado(q, c, PM):
    """¿El muro nuevo corre junto a otro paralelo a menos de ANCHO_MIN (0,90 m), dejando una franja inútil?"""
    d = c["direccion"]
    a0, a1 = PM._iv(c, d)
    for m in q["muros"]:
        if m["piso"] == c["piso"] and PM._dir(m) == d and 0 < abs(PM._eje(m, d) - PM._eje(c, d)) < PM.ANCHO_MIN:
            b0, b1 = PM._iv(m, d)
            if min(a1, b1) - max(a0, b0) > 0.1:
                return True
    return False


def proponer_torsion(p):
    """Cambios de muros que bajan Δmáx/Δprom donde pasa de UMBRAL_TORSION. Devuelve {acciones, antes, despues}; antes y
    despues: {"1X": Δ, ...}. Cada acción lleva `torsion` = [piso, dirección, Δ antes, Δ después]."""
    import propuesta_muros as PM
    limpio = {k: copy.deepcopy(v) for k, v in p.items() if k != "confirmado"}
    tanteo, acciones = copy.deepcopy(limpio), []
    base = torsiones(tanteo)
    for (n, d), _ in sorted(((k, v) for k, v in base.items() if v > UMBRAL_TORSION), key=lambda kv: -kv[1]):
        while len(acciones) < MAX_ACCIONES_TORSION:
            act = torsiones(tanteo)
            if act[n, d] <= UMBRAL_TORSION:
                break
            mejor = None
            for c in PM.candidatos(tanteo, n, d):
                c = PM._cuidando(tanteo, c)
                if not c:
                    continue
                if c["tipo"] == "nuevo" and _pegado(tanteo, c, PM):
                    continue
                r = PM.aplicar(tanteo, [c])
                if proyecto.validar(r)[0]:
                    continue                                 # p. ej. un tramo casi encima de un muro que ya existe
                try:
                    t = torsiones(_con_columnas(r, c))
                except (ValueError, KeyError, ZeroDivisionError, np.linalg.LinAlgError):
                    continue
                if t.get((n, d), 9) > act[n, d] - 0.02 or any(t.get(k, 9) > max(UMBRAL_TORSION, v) + 1e-6 for k, v in act.items()):
                    continue                                 # no baja lo suficiente o hace girar otro piso o dirección
                llega = t[n, d] <= UMBRAL_TORSION
                clave = (0, PM.ORDEN[c["tipo"], c.get("linea")], c["L"]) if llega else (1, t[n, d], PM.ORDEN[c["tipo"], c.get("linea")], c["L"])
                if mejor is None or clave < mejor[0]:
                    mejor = (clave, c, t)
            if mejor is None:
                break
            _, c, t = mejor
            acciones.append({**c, "torsion": [n, d, round(act[n, d], 3), round(t[n, d], 3)]})
            tanteo = _con_columnas(PM.aplicar(tanteo, [c]), c)
    fin = torsiones(tanteo)
    k = lambda r: {f"{n}{d}": round(v, 3) for (n, d), v in sorted(r.items())}
    return {"acciones": acciones, "antes": k(base), "despues": k(fin)}


def _autoprueba():
    m = lambda i, a, b, c, d: {"id": i, "piso": 1, "x0": a, "y0": b, "x1": c, "y1": d, "t": 0.12, "vanos": []}
    ts = [t for q in (m("a", 0, 0, 6, 0), m("b", 0, 4, 6, 4), m("c", 0, 0, 0, 4), m("d", 6, 0, 6, 4)) for t in reparto_pe.tramos(q, 2.4)]
    assert np.allclose(centro_rigidez(ts, 3, 2), (3, 2))
    ts = [t for q in (m("a", 0, 0, 6, 0), m("b", 0, 4, 6, 4), m("c", 0, 0, 0, 4), m("d", 6, 1, 6, 3)) for t in reparto_pe.tramos(q, 2.4)]
    assert centro_rigidez(ts, 3, 2)[0] < 3
    # volteo: dos paños iguales simétricos → PE iguales y M = Σ E·h
    est = {"panos": [{"id": "a", "piso": 1, "x0": 0, "x1": 0, "y0": 0, "y1": 2, "t_mm": 100, "L_total_mm": 2000},
                     {"id": "b", "piso": 1, "x0": 4, "x1": 4, "y0": 0, "y1": 2, "t_mm": 100, "L_total_mm": 2000}],
           "sismo": {"fuerzas": [{"nivel": 1, "h": 2.5, "E": 10.0}]}}
    M, PE = volteo(est, 1, "X")
    assert abs(M - 25000) < 1e-6 and abs(PE["a"] - PE["b"]) < 1e-9 and abs(PE["a"] - 25000 / 4) < 1e-6   # M/(brazo 4 m)
    import json
    e, _ = analizar(json.load(open(RAIZ / "05_demo" / "plano_neiva" / "proyecto.json", encoding="utf-8")))
    r = {(x["piso"], x["dir"]): x for x in e["resultado"]}
    assert abs(r[1, "X"]["demanda_kN"] - 352.9) < 0.1 and abs(r[1, "X"]["capacidad_kN"] - 131.5) < 0.1, r[1, "X"]
    assert r[1, "X"]["torsion"] == "1bP" and r[1, "X"]["muro"] == "P1-X05"
    v = vista3d(e)                                  # el paño que gobierna llega justo a uso = demanda/capacidad del piso
    u = max(q["uso"]["X"]["uso"] for q in v["panos"] if q["piso"] == 1 and "X" in q["uso"])
    assert abs(u - 352.9 / 131.5) < 0.01, u
    # rigidez con todos los muros, resistencia solo con los que cuentan (4-dic): quitar una columna de un muro de Neiva lo
    # deja sin confinar; sale en no_cuentan, el centro de rigidez casi no cambia y su resistencia no entra
    p = json.load(open(RAIZ / "05_demo" / "plano_neiva" / "proyecto.json", encoding="utf-8"))
    nc0 = {q["muro"] for q in e["no_cuentan"]}
    cr0 = {P["piso"]: P["cr"] for P in e["pisos"]}
    for i in range(len(p["columnas"])):
        q = {**p, "columnas": p["columnas"][:i] + p["columnas"][i + 1:]}
        try:
            e2, _ = analizar(q)
        except ValueError:
            continue
        nuevos = {x["muro"] for x in e2["no_cuentan"]} - nc0
        if nuevos:
            break
    assert nuevos and all(x["motivo"] for x in e2["no_cuentan"]), nuevos
    P2 = {P["piso"]: P["cr"] for P in e2["pisos"]}
    assert all(abs(P2[n][k] - cr0[n][k]) < 0.05 for n in cr0 for k in (0, 1)), (P2, cr0)
    assert not nuevos & {x["muro"] for x in e2["panos"]}, "un muro que no cuenta no entra en la resistencia"
    assert {x["muro"] for x in vista3d(e2)["no_cuentan"]} >= nuevos
    t = proponer_torsion(json.load(open(RAIZ / "05_demo" / "plano_neiva" / "proyecto.json", encoding="utf-8")))
    assert t["antes"]["1X"] > 1.4 and t["acciones"] and t["despues"]["1X"] < t["antes"]["1X"] - 0.02, t
    assert all(t["despues"][k] <= max(UMBRAL_TORSION, v) + 1e-6 for k, v in t["antes"].items()), t     # nada gira más que antes
    print("analisis_sismico: autoprueba OK")


if __name__ == "__main__":
    _autoprueba()
