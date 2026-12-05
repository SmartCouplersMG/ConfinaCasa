"""Flujo de evaluación de una vivienda: lo que la app llama cuando el propietario confirma la tabla de muros.

Corre, por país y por separado:
  1. la regla liberada (PE: R-PE-E070-19.2b; CO: R-CO-NSR10-E.3.6.4), y
  2. los métodos de motor/metodos.py que la puerta libera (puerta.revisa_metodos) y cuyas entradas trae la vivienda.
Un método no liberado o sin datos no se corre: queda en `no_evaluados` con el motivo.

Entrada = la de las reglas (mismos nombres de campo) más:
  muros[*].x0, y0, x1, y1   coordenadas del eje del muro (m)
  columnas                  [[x, y], [x, y, piso] o [x, y, piso, bx, by], ...] centros (m) y sección; sin piso vale
                            para todos
  CO, chequeos de planta (cada uno corre si llegan sus datos; formato en motor/chequeos_co.py):
    muros[*].estructural    por omisión, `portante` (y True si tampoco viene)
    vanos                   [{"id","piso","direccion","eje","desde","hasta","alto"}]; [] = no hay vanos; sin la clave, falta
    panos, vigas            {nivel con losa: [[x0,y0,x1,y1]]} (con vacíos) y {nivel: [{x0,y0,x1,y1}]}
    vigas_cimentacion       [{x0,y0,x1,y1,b}]
    cimentacion             medidas en mm (co_cimentacion_medidas)
    losa_aligerada          {"placa_mm","vigueta_mm","separacion_mm"} o "no_aplica"
    declaraciones           respuestas a las preguntas de requisitos_co ({id: "si"|"no"|"no_se"})
  altura_libre              altura libre entre elementos horizontales de confinamiento (m): h de 19.1a, 20.1b y E.4.3.3
  rect                      [xmin, ymin, xmax, ymax] rectángulo menor de la planta (CO, E.3.6-2), opcional
  diafragmas                opcional (motor/geometria.py): de ellos salen rect, las áreas y Ap_p, que entonces no se envían
  cargas                    PE, opcional, para E.070 26.4: {"unidad": clave de metodos.TABLA9, "mortero": "1:4" (arcilla)
                            o "1:1/2:4" (sílice-cal), "niveles": {n: {"losa", "techo", "acabado_kPa", "otros_kN"}},
                            "alturas": {n: {"entrepiso", "libre"}}, "tarrajeo_m", "columnas_m2": {n}}; el área sale de Ap_p
  losa                      PE, opcional: {"luz_mm", "tipo": maciza|nervada, "apoyo": simple|un_extremo|ambos|voladizo, "h_mm"}

Salida: {"pais", "estado_global", "regla", "chequeos": [...], "no_evaluados": [...], "nota"}.
Uso: python -I -X utf8 motor/flujo.py          # autocomprobación con 05_demo/plano_prueba (datos ficticios)
"""
import math
import csv
import json
import sys
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anillos_pol
import chequeos_co as CH
import geometria
import global_pe
import motor
import metodos as M
import requisitos_co

RAIZ = Path(__file__).resolve().parent.parent
TOL = F(5, 100)   # m: un punto o muro está "sobre" un eje si dista ≤ 5 cm

NOTA = {"PE": "Pre-chequeo de mínimos (E.070 art. 2.3: no hay vía empírica). No reemplaza el diseño: lo hace y firma "
              "un ingeniero civil colegiado.",
        "CO": "Verificación de requisitos empíricos del Título E de la NSR-10. Si falta algún requisito, la verificación "
              "es incompleta."}

# Métodos liberados que no se corren con los datos del propietario (requieren análisis o son de especificación).
FUERA_DEL_FLUJO = {
    "pe_cargas_muro": "requiere áreas tributarias y acabados del proyecto (ingeniero)",
    "pe_esfuerzo_axial_191b": "requiere Pm (E.020) y f'm (Tabla 9 o ensayo): dato del ingeniero",
    "pe_vm_263": "requiere v'm y Pg: dato del ingeniero",
    "pe_refuerzo_horizontal_271": "requiere Vu del análisis sísmico: dato del ingeniero",
    "pe_cortante_basal_E030": "requiere el peso P del edificio (E.020): dato del ingeniero",
    "e060_ld, e060_ldg, e060_traslape": "valores de especificación: van al generador de especificaciones (pendiente)",
    "pe_relacion_Ec_Em": "solo aplica con placas de concreto, que 19.2b deriva al ingeniero",
}


@lru_cache(maxsize=1)
def liberados():
    import puerta
    return frozenset(m for m, err in puerta.revisa_metodos().items() if not err)


@lru_cache(maxsize=None)
def regla_liberada(rid):
    """La puerta también gobierna las reglas principales (crítico 3 de la revisión de Codex)."""
    import puerta
    ruta = next(RAIZ.glob(f"04_reglas/*/{rid}.yaml"))
    return not puerta.revisa(ruta)[1]


def _regla(rid, fn, e):
    if not regla_liberada(rid):
        return {"estado": "no_evaluable", "motivo": f"regla {rid} no liberada por la puerta"}
    return fn(e)


# ---------------------------------------------------------------- adaptación de la entrada
def _muros_metodo(e, pais):
    """Muros de la entrada (formato de las reglas) al formato de metodos.py. En CO, `portante` por omisión es True:
    la tabla de la app solo marca `confinado` (un muro no estructural va con confinado = false)."""
    out = []
    for m in e.get("muros") or []:
        if any(m.get(k) in (None, "") for k in ("x0", "y0", "x1", "y1")):
            return None
        t = M.fr(m["t"]) if pais == "PE" else M.fr((e.get("t_n") or {}).get(m["piso"], 0)) / 1000
        out.append({"id": m["id"], "piso": m["piso"], "dir": m["direccion"], "x0": M.fr(m["x0"]), "y0": M.fr(m["y0"]),
                    "x1": M.fr(m["x1"]), "y1": M.fr(m["y1"]), "L": M.fr(m["L"]), "t": t,
                    "portante": bool(m.get("portante", pais == "CO")), "confinado": bool(m.get("confinado"))})
    return out


def _sobre(m, x, y):
    """Posición a lo largo del muro si el punto (x, y) está sobre su eje; si no, None."""
    if m["dir"] == "X":
        a, b, c, p, q = min(m["x0"], m["x1"]), max(m["x0"], m["x1"]), M.eje(m), x, y
    else:
        a, b, c, p, q = min(m["y0"], m["y1"]), max(m["y0"], m["y1"]), M.eje(m), y, x
    return p if abs(q - c) <= TOL and a - TOL <= p <= b + TOL else None


def _extremos(m):
    k = "x" if m["dir"] == "X" else "y"
    return tuple(sorted((m[k + "0"], m[k + "1"])))


def _paredes(ms):
    """Une los paños colineales que se tocan en paredes completas: [{"dir", "eje", "a", "b"}]."""
    out = []
    for m in sorted(ms, key=lambda m: (m["dir"], M.eje(m), _extremos(m))):
        a, b = _extremos(m)
        u = out[-1] if out else None
        if u and u["dir"] == m["dir"] and abs(u["eje"] - M.eje(m)) <= TOL and a <= u["b"] + F(2, 100):
            u["b"] = max(u["b"], b)
        else:
            out.append({"dir": m["dir"], "eje": M.eje(m), "a": a, "b": b})
    return out


def _comparte(m, w):
    a, b = _extremos(m)
    return m["dir"] == w["dir"] and abs(M.eje(m) - w["eje"]) <= TOL and min(b, w["b"]) - max(a, w["a"]) > F(2, 100)


def _ch(nombre, r, ambito=""):
    return {"metodo": nombre, "ambito": ambito, **r}


# ---------------------------------------------------------------- chequeos por país
def _global_264(e, regla, lib, chequeos, faltan, extra=(), ip="1"):
    c = e.get("cargas")
    motivo = None
    if "pe_global_264" not in lib:
        motivo = "método no liberado por la puerta"
    elif not c:
        motivo = "faltan los datos de cargas (losas, acabados, alturas, ladrillo y mortero)"
    elif "S" not in regla or "zona" not in regla:
        motivo = "la regla 19.2b no resolvió la zona y el suelo"
    elif regla["zona"] == 4:
        motivo = "zona 4: la Tabla 7 de la E.070 solo trae zonas 1 a 3 (decisión abierta)"
    elif e.get("perfil_suelo") not in M.TP_TL:
        motivo = "requiere el perfil de suelo S0 a S4 (con solo el cuestionario no se fijan TP y TL)"
    elif c.get("mortero") != ("1:1/2:4" if str(c.get("unidad", "")).startswith("silice") else "1:4"):
        motivo = "la Tabla 9 exige mortero 1:4 (arcilla) o 1:1/2:4 (sílice-cal); con otro, ensayos (E.070 13.9)"
    if motivo is None:
        r = global_pe.global_264({
            "N": e["N"], "Z": motor.Z[regla["zona"]], "S": str(regla["S"]), "suelo": e["perfil_suelo"],
            "unidad": c["unidad"], "muros": e["muros"] + list(extra), "Ip": ip, "alturas": c["alturas"], "tarrajeo_m": c["tarrajeo_m"],
            "columnas_m2": c["columnas_m2"],
            "niveles": {n: dict(c["niveles"][n], area=e["Ap_p"][n]) for n in range(1, e["N"] + 1)}})
        if r["estado"] == "no_evaluable":
            motivo = r["motivo"]
    if motivo:
        faltan.append(("pe_global_264", motivo))
        return
    kn = lambda x: f"{float(x):.0f}"
    for x in r["filas"]:
        chequeos.append({"metodo": "pe_global_264", "ambito": f"piso {x['piso']} {x['dir']}",
                         "criterio": "Cortante global 26.4", "estado": x["estado"], "pasajes": r["pasajes"],
                         "valor": x["sumVm_min_kN"], "limite": x["VE_alto_kN"], "supuestos": r["supuestos"],
                         "detalle": f"ΣVm {kn(x['sumVm_min_kN'])} a {kn(x['sumVm_max_kN'])} kN; "
                                    f"VE {kn(x['VE_bajo_kN'])} a {kn(x['VE_alto_kN'])} kN", "cotas": x})


def _separaciones(nombre, fn, e, ms, cuenta, chequeos, faltan):
    h, cols = e.get("altura_libre"), e.get("columnas")
    if h in (None, "") or not cols:
        faltan.append((nombre, "faltan altura_libre o columnas"))
        return
    for m in ms:
        if not cuenta(m):
            continue
        pos = sorted({p for x, y, *piso in cols if (not piso or piso[0] == m["piso"])
                      and (p := _sobre(m, M.fr(x), M.fr(y))) is not None})
        if len(pos) < 2:
            faltan.append((nombre, f"muro {m['id']}: menos de 2 columnas sobre su eje"))
            continue
        s, a, b = max((b - a, a, b) for a, b in zip(pos, pos[1:]))
        r = fn(s, m["t"], h) if nombre == "co_separacion_columnas_E433" else fn(s, h)
        r["datos"] = {"muro": m["id"], "piso": m["piso"], "direccion": m["dir"], "eje": M.eje(m), "desde": a, "hasta": b}
        chequeos.append(_ch(nombre, r, m["id"]))


def _columnas_sobre_hueco(e, metodo, criterio, pasajes, chequeos):
    """Columna del 2.º piso dentro del ancho de una abertura del 1.º (proyecto.a_entrada): queda sobre el dintel, sin
    columna ni muro debajo. Es un hallazgo de continuidad; la viga que la recibiría la diseña un ingeniero."""
    for k in e.get("columnas_sobre_hueco") or []:
        chequeos.append({"metodo": metodo, "ambito": f"columna ({k['x']}; {k['y']})", "criterio": criterio, "estado": "hallazgo",
                         "pasajes": pasajes, "valor": 0, "limite": None, "supuestos": [],
                         "detalle": f"columna del 2.º piso sobre la abertura {k['vano']} del 1.er piso: se apoya en el dintel",
                         "datos": {"causa": "columna_sobre_hueco", "x": M.fr(k["x"]), "y": M.fr(k["y"]), "piso": 2, "vano": k["vano"]}})


def _sobre_inc(m, x, y):
    """Posición a lo largo de un muro inclinado (m) si (x, y) está sobre su eje (a ≤ TOL); si no, None."""
    x0, y0, x1, y1 = (float(m[k]) for k in ("x0", "y0", "x1", "y1"))
    L, tol = math.hypot(x1 - x0, y1 - y0), float(TOL)
    s = ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L
    d = abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / L
    return s if d <= tol and -tol <= s <= L + tol else None


def _largo_inc(m):
    return math.hypot(float(m["x1"]) - float(m["x0"]), float(m["y1"]) - float(m["y0"]))


# ---------------------------------------------------------------- aporte de los muros inclinados (decisiones de Sergio, 4-dic-2026)
TOL_ANG = 5         # grados: con menos, el muro se trata como alineado con el eje más próximo (decisión 2)
ANG_NO_PARALELO = 30   # E.030 Tabla N° 12, medido contra la dirección de análisis más próxima (decisión 3)


def _aportes(e):
    """Por muro inclinado: longitud que aporta a X y a Y y si cuenta (decisión 1: L·cos²θ en X y L·sin²θ en Y; es la
    proyección de la rigidez en el plano del muro, supuesto de método sin fuente en el corpus). Cuenta si es estructural,
    tiene columna en los dos extremos y, en el 2.º piso, un inclinado estructural del 1.º debajo; en PE además L ≥ 1,20 m
    (E.070 17 c, sobre la longitud real). Con menos de TOL_ANG grados respecto de un eje, aporta L entero a ese eje."""
    cols = [(float(c[0]), float(c[1]), c[2] if len(c) > 2 else 1) for c in e.get("columnas") or []]
    inc, out = e.get("muros_inclinados") or [], []
    for m in inc:
        dx, dy = abs(float(m["x1"]) - float(m["x0"])), abs(float(m["y1"]) - float(m["y0"]))
        L = math.hypot(dx, dy)
        th = math.degrees(math.atan2(dy, dx))                     # 0° = X, 90° = Y
        ang = min(th, 90 - th)                                    # contra el eje más próximo
        if ang < TOL_ANG:
            Lx, Ly = (L, 0.0) if th < 45 else (0.0, L)
        else:
            Lx, Ly = dx * dx / L, dy * dy / L                     # L·cos²θ, L·sin²θ
        pos = [s for x, y, p in cols if p == m["piso"] and (s := _sobre_inc(m, x, y)) is not None]
        conf = all(any(abs(q - s) <= float(TOL) for q in pos) for s in (0.0, L))
        apoyo = m["piso"] == 1 or any(o["piso"] == 1 and o["estructural"] and _sobre_inc(o, float(m["x0"]), float(m["y0"])) is not None
                                      and _sobre_inc(o, float(m["x1"]), float(m["y1"])) is not None for o in inc)
        motivo = ("no es estructural" if not m["estructural"] else "le falta columna en un extremo" if not conf
                  else "no tiene muro inclinado debajo" if not apoyo
                  else "mide menos de 1,20 m (E.070 17 c)" if e["pais"] == "PE" and L < 1.2 else "")
        out.append({"id": m["id"], "piso": m["piso"], "L": L, "ang": ang, "Lx": Lx, "Ly": Ly, "cuenta": not motivo,
                    "motivo": motivo, "estructural": bool(m["estructural"]), "confinado": conf, "apoyo": apoyo,
                    "t": m.get("t")})
    return out


def _suma_activa():
    return "pieza_inclinados_suma" in liberados()


def _suma_regla(regla, e, aportes):
    """Suma el aporte de los inclinados que cuentan al detalle de la regla principal (19.2b o E.3.6.4) y recalcula
    falla y estado. No cambia la regla aprobada: trabaja sobre su resultado."""
    det = regla.get("detalle")
    if not det or not any(a["cuenta"] for a in aportes):
        return regla
    pe = e["pais"] == "PE"
    det = {k: list(v) for k, v in det.items()}
    for a in aportes:
        if not a["cuenta"]:
            continue
        for d, Ld in (("X", a["Lx"]), ("Y", a["Ly"])):
            k = f"piso{a['piso']}{d}" if pe else f"nivel{a['piso']}{d}"
            if Ld <= 0 or k not in det:
                continue
            det[k][0] += Ld * float(a["t"]) / float(M.fr(e["Ap_p"][a["piso"]])) if pe else Ld
            det[k][-1] = det[k][-1] + [a["id"]]
    det = {k: tuple(v) for k, v in det.items()}
    if pe:
        falla = [f"piso {k[4:-1]} {k[-1]}" for k, v in det.items() if v[0] < regla["requerido"]]
    else:
        falla = [f"nivel {k[5:-1]} {k[-1]}" for k, v in det.items() if v[0] < v[1]]
    base = "cumple_requisito" if not falla else "no_cumple_requisito"
    return dict(regla, detalle=det, falla=falla, base=base,
                estado="condicionado" if regla["estado"] == "condicionado" else base,
                advertencias=regla.get("advertencias", []) + ["suma el aporte L·cos²θ / L·sin²θ de los muros inclinados "
                                                              "(decisión de Sergio, 4-dic-2026)"])


def _virtuales_264(aportes):
    """Partes X e Y de cada inclinado para el 26.4: suman L (pesan todo el muro) y resisten con su proyección; el 1,20 m
    de 17 c se mira sobre la longitud real (L_total)."""
    out = []
    for a in aportes:
        for d, Ld in (("X", a["Lx"]), ("Y", a["Ly"])):
            if Ld > 0:
                out.append({"id": a["id"], "piso": a["piso"], "direccion": d, "L": repr(Ld), "L_total": repr(a["L"]),
                            "t": a["t"], "portante": a["estructural"], "confinado": a["confinado"],
                            "continuo_a_cimentacion": a["apoyo"]})
    return out


def _no_paralelos(aportes):
    """E.030 Tabla N° 12: inclinado estructural a 30° o más de la dirección de análisis más próxima. El 10 % del cortante
    no se calcula aquí (falta el reparto por rigidez): se supone que lo alcanza, del lado seguro."""
    return [a["id"] for a in aportes if a["estructural"] and a["ang"] >= ANG_NO_PARALELO]


def _avisos_aporte(e, aportes, activa):
    out = []
    for a in aportes:
        if not a["estructural"]:
            continue
        cifras = f"{a['Lx']:.2f} m en X y {a['Ly']:.2f} m en Y"
        if a["ang"] < TOL_ANG:
            cifras += f" (a {a['ang']:.1f}° del eje: se toma como alineado)"
        if not a["cuenta"]:
            out.append(f"muro inclinado {a['id']}: no suma a la longitud de muros porque {a['motivo']}")
        elif activa:
            out.append(f"muro inclinado {a['id']}: suma {cifras} (L·cos²θ, decisión de Sergio del 4-dic-2026)")
        else:
            out.append(f"muro inclinado {a['id']}: sumaría {cifras} (L·cos²θ); hoy no suma, hasta que se aprueben sus casos")
        if e["pais"] == "CO" and a["ang"] >= TOL_ANG:
            out.append(f"muro inclinado {a['id']}: forma {a['ang']:.0f}° con los ejes; E.1.3.2 pide muros en direcciones "
                       "ortogonales o aproximadamente ortogonales. Es una advertencia: la revisión sigue")
        if e["pais"] == "PE" and a["ang"] >= ANG_NO_PARALELO:
            out.append(f"muro inclinado {a['id']}: forma {a['ang']:.0f}° con la dirección de análisis; E.030 Tabla N° 12 "
                       "(sistemas no paralelos) da Ip = 0,90 y R = 3 × 0,90 = 2,7 en el cortante del 26.4"
                       + ("" if activa else " (se aplicará cuando se aprueben sus casos)"))
    return out


def _inclinados(e, lib=None):
    """Muros inclinados (decisión de Sergio, 2-dic-2026). Ninguna norma del corpus los trata: se revisan con las mismas
    exigencias que un muro en X o en Y (columna en cada extremo, separación entre columnas y, en el 2.º piso, muro
    debajo). Su aporte a la longitud o densidad lo calcula _aportes (decisión del 4-dic-2026).
    Devuelve (chequeos, avisos)."""
    pais, h = e["pais"], e.get("altura_libre")
    lib = liberados() if lib is None else lib        # los casos de la pieza pasan la lista: la puerta corre esos casos
    sep = "co_separacion_columnas_E433" if pais == "CO" else "pe_separacion_columnas_201b"
    cont, pcont = (("co_continuidad_E13411", ["NSR10-TituloE#E.1.3.4.1.1"]) if pais == "CO"
                   else ("pe_continuidad_17b", ["E070-2006#17"]))
    cols = [(float(c[0]), float(c[1]), c[2] if len(c) > 2 else 1) for c in e.get("columnas") or []]
    inc = e.get("muros_inclinados") or []
    tol = float(TOL)
    sobre, largo = _sobre_inc, _largo_inc

    chequeos, avisos = [], []
    for m in inc:
        avisos.append(f"muro inclinado {m['id']} (piso {m['piso']}): se revisan sus columnas y su apoyo")
        if not m["estructural"]:
            continue
        L, base = largo(m), {"metodo": sep, "ambito": m["id"], "supuestos": [],
                           "pasajes": ["NSR10-TituloE#E.4.3.2-E.4.3.4" if pais == "CO" else "E070-2006#20.1"]}
        pos = sorted({round(s, 3) for x, y, p in cols if p == m["piso"] and (s := sobre(m, x, y)) is not None})
        faltan = [k for k, s in (("inicio", 0.0), ("fin", L)) if not any(abs(q - s) <= tol for q in pos)]
        chequeos.append({**base, "criterio": "Columna en los extremos del muro inclinado",
                         "estado": "hallazgo" if faltan else "cumple_requisito", "valor": None, "limite": None,
                         "detalle": f"falta columna en el {' y el '.join(faltan)} del muro" if faltan else "",
                         "datos": {"muro": m["id"], "piso": m["piso"], "inclinado": True}})
        if sep in lib and h not in (None, "") and len(pos) >= 2:
            s = max(b - a for a, b in zip(pos, pos[1:]))
            t = M.fr(m["t"])
            r = M.co_separacion_columnas_E433(M.fr(str(s)), t, h) if pais == "CO" else M.pe_separacion_columnas_201b(M.fr(str(s)), h)
            r["datos"] = {"muro": m["id"], "piso": m["piso"], "inclinado": True}
            chequeos.append(_ch(sep, r, m["id"]))
        if m["piso"] == 2 and (pais == "PE" or cont in lib):   # en PE la continuidad 17 b) no es un método de la puerta
            apoyo = any(o["piso"] == 1 and o["estructural"] and sobre(o, float(m["x0"]), float(m["y0"])) is not None
                        and sobre(o, float(m["x1"]), float(m["y1"])) is not None for o in inc)
            chequeos.append({"metodo": cont, "ambito": m["id"], "criterio": "Muro inclinado del 2.º piso sobre muro del 1.º",
                             "estado": "cumple_requisito" if apoyo else "hallazgo", "pasajes": pcont, "valor": None,
                             "limite": None, "supuestos": [],
                             "detalle": "" if apoyo else "no tiene debajo un muro inclinado estructural del 1.er piso en toda su longitud",
                             "datos": {"muro": m["id"], "piso": 2, "inclinado": True}})
    return chequeos, avisos


def evaluar_pe(e):
    lib, chequeos, faltan = liberados(), [], []
    regla = _regla("R-PE-E070-19.2b", motor.pe_19_2b, e)
    aportes, activa = _aportes(e), _suma_activa()
    if activa:
        regla = _suma_regla(regla, e, aportes)
    ms = _muros_metodo(e, "PE")
    portante = lambda m: m["portante"] and m["confinado"]

    if "pe_espesor_191a" not in lib:
        faltan.append(("pe_espesor_191a", "método no liberado por la puerta"))
    elif "zona" not in regla or e.get("altura_libre") in (None, ""):
        faltan.append(("pe_espesor_191a", "falta la zona (la regla 19.2b no la resolvió) o altura_libre"))
    else:
        for t in sorted({M.fr(m["t"]) for m in e.get("muros") or [] if m.get("portante") and m.get("confinado")}):
            chequeos.append(_ch("pe_espesor_191a", M.pe_espesor_191a(t, e["altura_libre"], regla["zona"]), f"t = {float(t)} m"))

    if "pe_separacion_columnas_201b" not in lib:
        faltan.append(("pe_separacion_columnas_201b", "método no liberado por la puerta"))
    elif ms is None:
        faltan.append(("pe_separacion_columnas_201b", "muros sin coordenadas"))
    else:
        _separaciones("pe_separacion_columnas_201b", M.pe_separacion_columnas_201b, e, ms, portante, chequeos, faltan)

    losa = e.get("losa")
    if "e060_espesor_minimo" not in lib:
        faltan.append(("e060_espesor_minimo", "método no liberado por la puerta"))
    elif not losa:
        faltan.append(("e060_espesor_minimo", "falta losa (luz, tipo, apoyo y espesor)"))
    else:
        r = M.e060_espesor_minimo(losa["luz_mm"], losa["tipo"], losa["apoyo"])
        h = M.fr(losa["h_mm"])
        estado = M._ok(h >= r["limite"])
        chequeos.append(_ch("e060_espesor_minimo", dict(r, estado="condicionado" if estado == "cumple_requisito" else estado, valor=h,
                            supuestos=r["supuestos"] + ["no se comprobó que la losa no soporte tabiques ni las demás condiciones de la Tabla 9.1"]),
                            "losa"))

    ip = "0.9" if activa and _no_paralelos(aportes) else "1"         # decisión 5: sistemas no paralelos → R = 3 × 0,90
    _global_264(e, regla, lib, chequeos, faltan, _virtuales_264(aportes) if activa else [], ip)
    for c in chequeos:
        if c["metodo"] == "pe_global_264" and c["estado"] == "cumple_requisito":
            c["estado"] = "condicionado"
            c["supuestos"] = c["supuestos"] + ["estructura regular supuesta (Ia = Ip = 1): no se revisaron irregularidades" if ip == "1"
                                               else "Ia = 1 e Ip = 0,90 (sistemas no paralelos, E.030 Tabla N° 12): no se revisaron las demás irregularidades"]
    for m in e.get("muros") or []:
        if m.get("sin_apoyo"):
            v = m.get("sobre_vano")
            chequeos.append({"metodo": "pe_continuidad_17b", "ambito": m["id"], "criterio": "Continuidad vertical 17 b)",
                             "estado": "hallazgo", "pasajes": ["E070-2006#17"], "valor": 0, "limite": None, "supuestos": [],
                             "detalle": f"muro del 2.º piso sobre la abertura {v} del 1.er piso: se apoya en el dintel" if v else
                                        "muro del 2.º piso sin muro confinado debajo: no tiene continuidad hasta la cimentación",
                             "datos": {"muro": m["id"], "causa": "sobre_vano_abajo" if v else "sin_muro_confinado_debajo", **({"vano": v} if v else {})}})
    _columnas_sobre_hueco(e, "pe_continuidad_17b", "Continuidad vertical 17 b)", ["E070-2006#17"], chequeos)

    faltan += [(k, v) for k, v in FUERA_DEL_FLUJO.items() if k.startswith(("pe_", "e060_"))]
    hall = regla["estado"] == "no_cumple_requisito" or regla.get("base") == "no_cumple_requisito" \
        or any(c["estado"] == "hallazgo" for c in chequeos)
    if regla["estado"] in ("no_aplica",):
        glob = "fuera_de_alcance"
    elif regla["estado"] == "no_evaluable":
        glob = "no_evaluable"
    elif hall:
        glob = "con_hallazgos"
    elif any(c["estado"] in ("no_concluyente", "condicionado") for c in chequeos):
        glob = "no_concluyente"         # no se puede presentar como "sin hallazgos" lo que quedó sin demostrar
    else:
        glob = "sin_hallazgos_en_lo_revisado"
    return {"pais": "PE", "estado_global": glob, "regla": regla, "chequeos": chequeos,
            "no_evaluados": [{"metodo": k, "motivo": v} for k, v in faltan], "nota": NOTA["PE"]}


def _corre_pol(corre, res, chequeos, faltan, nombre, pol_ok, borradores, listo, falta, f):
    """Corre `nombre` con el método de anillos poligonales. Sin la pieza liberada: sin liberar (y, con borradores,
    el resultado preliminar marcado), nunca un «cumple» del método a escuadra, que no ve los muros inclinados."""
    if not pol_ok and not borradores:
        res[nombre] = ("sin_liberar", "con muros inclinados de carga: la puerta no libera el método de anillos poligonales "
                                      "(faltan casos aprobados)")
        faltan.append((nombre, res[nombre][1]))
        return
    n0 = len(chequeos)
    corre(nombre, listo, falta, f)
    if not pol_ok and res.get(nombre, ("",))[0] in ("cumple", "hallazgo"):
        for c in chequeos[n0:]:
            c["sin_liberar"] = True
        res[nombre] = ("sin_liberar", f"resultado preliminar: {res[nombre][0]}")


def _planta_co(e, lib, borradores, chequeos, faltan):
    """Corre los chequeos de chequeos_co que traen datos. Devuelve {método: (estado, motivo)} para requisitos_co."""
    N, res = e.get("N", 1), {}
    muros = [dict(m, estructural=bool(m.get("estructural", m.get("portante", True))),
                  t=M.fr((e.get("t_n") or {}).get(m["piso"], 0)) / 1000) for m in e.get("muros") or []
             if all(m.get(k) not in (None, "") for k in ("x0", "y0", "x1", "y1"))]
    con_coords = bool(muros) and len(muros) == len(e.get("muros") or [])
    cols = [{"x": c[0], "y": c[1], "piso": p, **({"bx": c[3], "by": c[4]} if len(c) > 4 else {})}
            for c in e.get("columnas") or [] for p in ([c[2]] if len(c) > 2 else range(1, N + 1))]
    h = e.get("altura_libre")
    alturas = None if h in (None, "") else {n: h for n in range(1, N + 1)}
    u = e.get("ubicacion") or {}
    fila = motor._fila("TAB-CO-A4", lambda r: motor._n(r["municipio"]) == motor._n(u.get("municipio"))
                       and (not u.get("departamento") or motor._n(r["departamento"]) == motor._n(u.get("departamento"))))

    def corre(nombre, listo, falta, f):
        if nombre not in lib and not borradores:
            res[nombre] = ("sin_liberar", "la puerta no lo libera: faltan casos aprobados")
            faltan.append((nombre, res[nombre][1]))
            return
        if not listo:
            res[nombre] = ("falta_dato", falta); faltan.append((nombre, falta))
            return
        try:
            rs = f()
        except (KeyError, ValueError) as ex:
            res[nombre] = ("falta_dato", f"datos incompletos: {ex}"); faltan.append((nombre, res[nombre][1]))
            return
        malo = False
        for ambito, r in rs:
            malo |= r["estado"] == "hallazgo"
            chequeos.append({"metodo": nombre, "ambito": ambito, **r, "valor": len(r["faltas"]), "limite": 0,
                             "detalle": "; ".join(r["faltas"]), "sin_liberar": nombre not in lib})
        estado = "hallazgo" if malo else "cumple"
        res[nombre] = (estado, "", [x for _, r in rs for x in r["faltas"]]) if nombre in lib \
            else ("sin_liberar", f"resultado preliminar: {estado}")

    corre("co_espesor_altura", con_coords and alturas and fila and (fila["estado"] == "aprobada" or e.get("permitir_fila_sin_verificar")),
          "falta muros, altura libre o municipio aprobado",
          lambda: [("muros", CH.co_espesor_altura(muros, fila["zona_amenaza"], N, alturas))])
    corre("co_columnas", con_coords and cols and alturas and e.get("vanos") is not None,
          "faltan columnas, altura libre o vanos (envíe [] si no hay)",
          lambda: [("planta", CH.co_columnas(muros, cols, e["vanos"], alturas))])
    corre("co_seccion_columnas", con_coords and cols and all("bx" in c for c in cols),
          "faltan las columnas con su sección", lambda: [("columnas", CH.co_seccion_columnas(muros, cols))])
    corre("co_juntas_cimentacion", con_coords, "faltan las coordenadas de los muros",
          lambda: [("planta", CH.co_juntas_cimentacion(muros, e.get("vigas_cimentacion")))])
    corre("co_aberturas", con_coords and alturas and e.get("vanos") is not None, "faltan los vanos (envíe [] si no hay)",
          lambda: [("muros", CH.co_aberturas(muros, e["vanos"], alturas))])
    # muros inclinados de carga (decisión de Sergio, 4-dic-2026): anillos y paños con polígonos y su rectángulo envolvente
    # (anillos_pol). Solo con inclinados; si la pieza no está liberada, el chequeo queda sin liberar en vez de correr el
    # método a escuadra, que no los ve.
    inc = [m for m in e.get("muros_inclinados") or [] if m.get("estructural")]
    pol_ok = "pieza_anillos_poligonales" in lib

    def con_inclinados(nombre, piso):
        if not any(m["piso"] == piso for m in inc):
            return None
        return lambda listo, falta, f: _corre_pol(corre, res, chequeos, faltan, nombre, pol_ok, borradores, listo, falta, f)

    niveles = [n for n in range(1, N + 1) if n < N or e.get("tipo_cubierta") == "losa_concreto"]
    if not niveles:
        res["co_anillos_amarre"] = ("no_aplica", "un piso con cubierta liviana: el enrase no se evalúa (C-D3; ver T5)")
    elif any(con_inclinados("co_anillos_amarre", n) for n in niveles):
        con_inclinados("co_anillos_amarre", next(n for n in niveles if con_inclinados("co_anillos_amarre", n)))(
            con_coords and all(n in (e.get("panos") or {}) for n in niveles), f"faltan los paños de losa de los niveles {niveles}",
            lambda: [(f"nivel {n}", anillos_pol.co_anillos_amarre_pol(
                e["panos"][n], [m for m in muros if m["piso"] == n], [m for m in inc if m["piso"] == n],
                (e.get("vigas") or {}).get(n, []))) for n in niveles])
    else:
        corre("co_anillos_amarre", con_coords and all(n in (e.get("panos") or {}) for n in niveles),
              f"faltan los paños de losa de los niveles {niveles}",
              lambda: [(f"nivel {n}", CH.co_anillos_amarre(e["panos"][n], [m for m in muros if m["piso"] == n and m["estructural"]],
                                                          (e.get("vigas") or {}).get(n, []))) for n in niveles])
    if con_inclinados("co_cimentacion_malla", 1):
        con_inclinados("co_cimentacion_malla", 1)(
            con_coords and e.get("vigas_cimentacion"), "faltan las vigas de cimentación",
            lambda: [("cimentación", anillos_pol.co_cimentacion_malla_pol(muros, inc, e["vigas_cimentacion"]))])
    else:
        corre("co_cimentacion_malla", con_coords and e.get("vigas_cimentacion"), "faltan las vigas de cimentación",
              lambda: [("cimentación", CH.co_cimentacion_malla(muros, e["vigas_cimentacion"]))])
    corre("co_cimentacion_medidas", e.get("cimentacion"), "faltan las medidas de la cimentación",
          lambda: [("cimentación", CH.co_cimentacion_medidas(N, e["cimentacion"]))])
    if e.get("losa_aligerada") == "no_aplica":
        res["co_losa_aligerada"] = ("no_aplica", "no hay losa aligerada")
    else:
        corre("co_losa_aligerada", e.get("losa_aligerada"), "faltan los datos de la losa aligerada",
              lambda: [("losa", CH.co_losa_aligerada(e["losa_aligerada"]))])
    return res


# Supuesto que nace de un dato que la entrada no trae (no de una decisión de método): la app lo muestra aparte.
SUPUESTO_SIN_RECT = "rectángulo = envolvente de los ejes de muros del 1.er piso (la entrada no trae rect)"

def _resumen_metodo(nombre, chequeos, faltan, lib):
    """(estado, motivo) de un método de metodos.py para requisitos_co."""
    mios = [c for c in chequeos if c["metodo"] == nombre]
    if any(c["estado"] == "hallazgo" for c in mios):
        return "hallazgo", ""
    if any(c["estado"] in ("dato_faltante", "no_evaluable") for c in mios):      # revisión del front de Codex, crítico 2
        return "falta_dato", "; ".join(c.get("detalle") or c["estado"] for c in mios if c["estado"] in ("dato_faltante", "no_evaluable"))
    sin = [v for k, v in faltan if k == nombre]
    if nombre not in lib:
        return "sin_liberar", "la puerta no lo libera"
    if sin or not mios:
        return "falta_dato", "; ".join(sin) or "sin datos para correrlo"
    return "cumple", ""


def evaluar_co(e, borradores=False):
    lib, chequeos, faltan = liberados(), [], []
    regla = _regla("R-CO-NSR10-E.3.6.4", motor.co_e364, e)
    if _suma_activa():
        regla = _suma_regla(regla, e, _aportes(e))
    ms = _muros_metodo(e, "CO")
    N = e.get("N", 1)

    def corre(nombre, f):
        if nombre not in lib:
            faltan.append((nombre, "método no liberado por la puerta"))
        elif ms is None:
            faltan.append((nombre, "muros sin coordenadas"))
        else:
            f()

    def simetria_y_plano():
        if e.get("rect"):
            rect, sup = e["rect"], []
        else:   # ponytail: envolvente de los ejes del 1.er piso; la app debe enviar el rectángulo de la cubierta
            p1 = [m for m in ms if m["piso"] == 1]
            rect = (min(min(m["x0"], m["x1"]) for m in p1), min(min(m["y0"], m["y1"]) for m in p1),
                    max(max(m["x0"], m["x1"]) for m in p1), max(max(m["y0"], m["y1"]) for m in p1))
            sup = [SUPUESTO_SIN_RECT]
        for n in range(1, N + 1):
            for d in ("X", "Y"):
                r = M.co_simetria_E362(ms, rect, d, n); r["supuestos"] += sup
                chequeos.append(_ch("co_simetria_E362", r, f"nivel {n} {d}"))
                chequeos.append(_ch("co_mismo_plano_E363", M.co_mismo_plano_E363(ms, d, n), f"nivel {n} {d}"))

    def continuidad():
        p1 = [m for m in ms if m["piso"] == 1 and m["confinado"]]
        orig = {m["id"]: m for m in e["muros"]}
        paredes = _paredes(p1)
        arriba = [m for m in ms if m["piso"] == 2 and m["confinado"]]
        for m in ms:
            if m["piso"] == 2 and orig[m["id"]].get("sin_apoyo"):    # tramo sin muro confinado debajo: no es estructural
                r = M.co_continuidad_E13411(0, m["L"])
                v = orig[m["id"]].get("sobre_vano")
                r["datos"] = {"muro": m["id"], "causa": "sobre_vano_abajo" if v else "sin_muro_confinado_debajo", "L1": F(0), "L2": m["L"],
                              **({"vano": v} if v else {})}
                if v:
                    r["detalle"] = f"muro del 2.º piso sobre la abertura {v} del 1.er piso: se apoya en el dintel, no es estructural"
                chequeos.append(_ch("co_continuidad_E13411", r, m["id"]))
            elif m["piso"] == 2 and m["confinado"]:
                # E.1.3.4.1.1: la mitad se mide contra la pared COMPLETA del 1.er piso, con todo lo que sigue arriba sobre ella
                debajo = [w for w in paredes if _comparte(m, w)]
                L1 = sum((w["b"] - w["a"] for w in debajo), F(0))
                L2 = sum((k["L"] for k in arriba if any(_comparte(k, w) for w in debajo)), F(0)) if debajo else m["L"]
                r = M.co_continuidad_E13411(L1, L2, orig[m["id"]].get("continuo_hasta_cubierta", True))
                r["datos"] = {"muro": m["id"], "L1": L1, "L2": L2,
                              "causa": "reduccion_mayor_a_la_mitad" if r["estado"] == "hallazgo" else "continuo"}
                chequeos.append(_ch("co_continuidad_E13411", r, m["id"]))

    for nombre in ("co_simetria_E362", "co_mismo_plano_E363"):
        if nombre not in lib:
            faltan.append((nombre, "método no liberado por la puerta"))
    if {"co_simetria_E362", "co_mismo_plano_E363"} <= lib:
        corre("co_simetria_E362", simetria_y_plano)
    if N == 2:
        corre("co_continuidad_E13411", continuidad)
        if "co_continuidad_E13411" in lib:
            _columnas_sobre_hueco(e, "co_continuidad_E13411", "Continuidad 2.º piso", ["NSR10-TituloE#E.1.3.4.1.1"], chequeos)
    corre("co_separacion_columnas_E433", lambda: _separaciones(
        "co_separacion_columnas_E433", M.co_separacion_columnas_E433, e, ms, lambda m: m["confinado"], chequeos, faltan))

    res = _planta_co(e, lib, borradores, chequeos, faltan)
    for nombre in ("co_simetria_E362", "co_mismo_plano_E363", "co_continuidad_E13411", "co_separacion_columnas_E433"):
        res[nombre] = _resumen_metodo(nombre, chequeos, faltan, lib)
    if res["co_separacion_columnas_E433"][0] == "hallazgo":
        # M6 (E.3.5.2) solo falla si la separación pasa 35 t; el resto de excesos son de E.4.3.3 (K6)
        pisos = {m["id"]: m["piso"] for m in e["muros"]}
        faltas = [f"{c['ambito']}: separación {float(c['valor']):.2f} m"
                  + (" supera 35 t" if c["valor"] > 35 * M.fr(e["t_n"][pisos[c["ambito"]]]) / 1000 else "")
                  for c in chequeos if c["metodo"] == "co_separacion_columnas_E433" and c["estado"] == "hallazgo"]
        res["co_separacion_columnas_E433"] = ("hallazgo", "", faltas)
    if N == 1:
        res["co_continuidad_E13411"] = ("no_aplica", "un solo piso")
    if regla.get("base") == "no_cumple_requisito":
        res["regla_E364"] = ("hallazgo", "")
    elif regla["estado"] in ("cumple_requisito", "condicionado"):
        res["regla_E364"] = ("cumple", "condicionado" if regla["estado"] == "condicionado" else "")
    else:
        res["regla_E364"] = ("falta_dato", regla.get("motivo", ""))
    sin_alcance = [k for k in ("viviendas_programa", "area_construida_conjunto_m2") if e.get(k) in (None, "")]
    cim = (e.get("cimentacion") or {}).get("ciclopeo")
    requisitos = requisitos_co.evaluar(res, e.get("declaraciones"), N,
                                       "dado" if isinstance(cim, dict) else "no_aplica" if cim == "no_aplica" else None)
    # A1 (programa de viviendas) y A3 (pisos) son de alcance: no heredan la falta de longitud de muros de la regla.
    # Sin el dato del programa no se presume favorable (revisión de Codex, alto 7).
    if regla["estado"] != "no_aplica":
        for r in requisitos:
            if r["id"] == "A3" and r["estado"] == "hallazgo":
                r["estado"], r["motivo"] = "cumple", ""
            if r["id"] == "A1" and r["estado"] in ("hallazgo", "cumple"):
                r["estado"], r["motivo"] = ("falta_dato", f"faltan {', '.join(sin_alcance)} (A.1.3.11: 5 o más viviendas o "
                                            "2.000 m²)") if sin_alcance else ("cumple", "")
    glob = "fuera_de_alcance" if regla["estado"] == "no_aplica" else requisitos_co.global_de(requisitos)
    return {"pais": "CO", "estado_global": glob, "regla": regla, "chequeos": chequeos,
            "no_evaluados": [{"metodo": k, "motivo": v} for k, v in faltan], "requisitos": requisitos, "nota": NOTA["CO"]}

def _muros_regla(e, regla):
    """Por cada tramo de muro: si entró en la regla principal y, si no, el primer motivo. Es lo que se pinta."""
    cuentan = {i for v in (regla.get("detalle") or {}).values() for i in v[-1]}
    pe = e["pais"] == "PE"
    cim = "continuo_a_cimentacion" if pe else "continuo_desde_cimentacion"
    out = []
    for m in e.get("muros") or []:
        motivo = ""
        if m["id"] not in cuentan:
            motivo = ("la regla no se pudo evaluar" if not regla.get("detalle") else
                      "no es estructural" if not m.get("estructural", m.get("portante")) and not m.get("sin_apoyo") else
                      "no tiene muro confinado debajo" if m.get("sin_apoyo") or not m.get(cim) else
                      "no tiene columna en sus dos extremos" if not m.get("confinado") else
                      "tiene una abertura" if m.get("tiene_abertura") else
                      "mide menos de 1,20 m" if pe and M.fr(m["L"]) < F(6, 5) else "no cuenta en la regla")
        out.append({"id": m["id"], "piso": m["piso"], "direccion": m["direccion"], "L": m["L"], "cuenta": m["id"] in cuentan,
                    "motivo": motivo, **{k: m[k] for k in ("x0", "y0", "x1", "y1") if k in m}})
    return out


def evaluar(e, borradores=False):
    """borradores=True (solo para revisión) corre además los chequeos de planta sin liberar; salen marcados
    `sin_liberar` y no cuentan como comprobados."""
    geo = None
    if e.get("diafragmas"):
        e, geo = geometria.completar(e)
    res = evaluar_co(e, borradores) if e["pais"] == "CO" else {"PE": evaluar_pe}[e["pais"]](e)
    if e.get("avisos_conversion"):
        res["avisos_conversion"] = e["avisos_conversion"]
    if geo:
        res["geometria"] = geo
    res["muros_regla"] = _muros_regla(e, res["regla"])
    inc, avisos_inc = _inclinados(e)
    if e.get("muros_inclinados"):
        res["chequeos"] += inc
        res["avisos_conversion"] = res.get("avisos_conversion", []) + avisos_inc + _avisos_aporte(e, _aportes(e), _suma_activa())
        if any(c["estado"] == "hallazgo" for c in inc) and res["estado_global"] not in ("fuera_de_alcance", "no_evaluable"):
            res["estado_global"] = "con_hallazgos"
    usadas = ["pieza_conversion"] + (["pieza_geometria"] if geo else []) + (["pieza_estados"] if e["pais"] == "CO" else [])
    if e.get("columnas_sobre_hueco") or any(m.get("sobre_vano") for m in e.get("muros") or []):
        usadas.append("pieza_vanos_pisos")             # vanos entre pisos (2-dic-2026): preliminar hasta aprobar sus casos
    if e.get("muros_inclinados"):
        usadas.append("pieza_inclinados")              # muros inclinados (2-dic-2026): preliminar hasta aprobar sus casos
        if _suma_activa():
            usadas.append("pieza_inclinados_suma")     # aporte cos² (4-dic-2026): solo se usa si la puerta lo liberó
        if e["pais"] == "CO" and any(m.get("estructural") for m in e["muros_inclinados"]):
            usadas.append("pieza_anillos_poligonales")    # anillos y paños con inclinados (4-dic-2026)
    res["piezas_sin_liberar"] = [p for p in usadas if p not in liberados()]
    if res["piezas_sin_liberar"]:
        limpio = {"sin_hallazgos_en_lo_automatico": "verificacion_incompleta", "sin_hallazgos_en_lo_revisado": "no_concluyente"}
        res["estado_global"] = limpio.get(res["estado_global"], res["estado_global"])
    return res


def a_json(x):
    """Fracciones a float para la app."""
    if isinstance(x, F):
        return float(x)
    if isinstance(x, dict):
        return {str(k): a_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [a_json(v) for v in x]
    return x


# ---------------------------------------------------------------- autocomprobación con el plano de prueba 6 × 10 m
def entrada_plano_prueba(pais):
    d = RAIZ / "05_demo" / "plano_prueba"
    g = yaml.safe_load(open(d / "datos_generales.yaml", encoding="utf-8"))
    b = lambda s: s.strip().lower() == "true"
    muros = []
    for r in csv.DictReader(open(d / "muros.csv", encoding="utf-8")):
        m = {"id": r["id"], "piso": int(r["piso"]), "direccion": r["direccion"], "L": r["L"], "t": r["t"],
             "x0": r["x0"], "y0": r["y0"], "x1": r["x1"], "y1": r["y1"], "origen": "plano_acotado",
             "portante": b(r["portante"]), "confinado": b(r["confinado"]), "tiene_abertura": b(r["tiene_abertura"])}
        m["continuo_a_cimentacion" if pais == "PE" else "continuo_desde_cimentacion"] = b(r["continuo_cimentacion"])
        muros.append(m)
    e = {"pais": pais, "N": g["pisos"], "uso": g["uso"], "tipologia": g["sistema"], "muros": muros,
         "altura_libre": g["altura_libre_m"], "rect": [0, 0, 6, 10]}
    if pais == "PE":
        e.update(ubicacion={"provincia": "HUANCAYO", "distrito": "HUANCAYO"}, perfil_suelo="S1",
                 Ap_p={1: g["area_planta_m2"]["piso_1"], 2: g["area_planta_m2"]["piso_2"]})
    else:
        e.update(ubicacion={"departamento": "Meta", "municipio": "Villavicencio"}, tipo_cubierta="liviana",
                 area_cubierta=g["area_planta_m2"]["piso_2"], area_entrepiso=g["area_planta_m2"]["piso_1"],
                 t_n={1: 130, 2: 130})
    return e


def _demo():
    pe, co = evaluar(entrada_plano_prueba("PE")), evaluar(entrada_plano_prueba("CO"))
    for r in (pe, co):
        print(f"\n== {r['pais']}: {r['estado_global']}  (regla: {r['regla']['estado']}, falla {r['regla'].get('falla')})")
        for c in r["chequeos"]:
            v = c["valor"]
            v = f"{float(v):.3f}" if isinstance(v, F) else v
            lim = f"{float(c['limite']):.3f}" if isinstance(c["limite"], F) else c["limite"]
            print(f"   {c['estado']:17} {c['metodo']:28} {c['ambito']:14} valor={v} límite={lim}")
        for n in r["no_evaluados"]:
            print(f"   no evaluado      {n['metodo']:28} {n['motivo']}")
    json.dumps(a_json(pe)), json.dumps(a_json(co))          # la salida se puede enviar a la app
    # valores conocidos del plano de prueba (README y CLAUDE.md): falla X en ambos países; E.3.6.3 en el nivel 1 X
    # (fondo 3,0 de 5,5 m); los muros de dormitorios del 2.º piso no tienen muro debajo
    assert pe["regla"]["falla"] and all("X" in f for f in pe["regla"]["falla"])
    assert co["regla"]["falla"] and all("X" in f for f in co["regla"]["falla"])
    est = {(c["metodo"], c["ambito"]): c for c in co["chequeos"]}
    assert est[("co_mismo_plano_E363", "nivel 1 X")]["estado"] == "hallazgo"
    assert est[("co_mismo_plano_E363", "nivel 1 X")]["valor"] == F(3, 1) / F(11, 2)
    assert est[("co_continuidad_E13411", "P2-X-dorm-a")]["estado"] == "hallazgo"
    assert est[("co_continuidad_E13411", "P2-X-fach-a")]["valor"] == 1        # cuenta solo L1 = 1,00 m
    assert co["estado_global"] == "con_hallazgos" and pe["estado_global"] == "con_hallazgos"
    pe191 = [c for c in pe["chequeos"] if c["metodo"] == "pe_espesor_191a"]
    assert pe191 and pe191[0]["limite"] == F(12, 100)                         # h/20 = 2,40/20 (zona 3)
    # separación: sin columnas en la entrada no se evalúa; con columnas sí
    assert any(n["metodo"] == "co_separacion_columnas_E433" for n in co["no_evaluados"])
    e = entrada_plano_prueba("CO"); e["columnas"] = [[0, 0], [0, "3.4"], [0, "6.8"], [0, 10]]
    sep = [c for c in evaluar(e)["chequeos"] if c["metodo"] == "co_separacion_columnas_E433"]
    assert {c["ambito"] for c in sep} == {"P1-Y-izq", "P2-Y-izq"} and sep[0]["valor"] == F(34, 10)
    assert sep[0]["limite"] == F(36, 10) and sep[0]["estado"] == "cumple_requisito"   # mín(35·0,13; 1,5·2,40; 4)
    # columnas con piso: una columna que solo existe en el piso 1 no cuenta para los muros del piso 2
    e["columnas"] = [[0, 0, 1], [0, 10, 1], [0, "3.4", 1], [0, 0, 2], [0, 10, 2]]
    sep = {c["ambito"]: c["valor"] for c in evaluar(e)["chequeos"] if c["metodo"] == "co_separacion_columnas_E433"}
    assert sep == {"P1-Y-izq": F(66, 10), "P2-Y-izq": F(10)}
    # con diafragmas, el rectángulo y las áreas salen de los contornos (aquí 6 × 10 m en ambos niveles)
    e = entrada_plano_prueba("CO")
    for k in ("rect", "area_cubierta", "area_entrepiso"):
        del e[k]
    e["diafragmas"] = {n: [{"contorno": [[0, 0], [6, 0], [6, 10], [0, 10]]}] for n in (1, 2)}
    r = evaluar(e)
    assert r["regla"]["detalle"] == co["regla"]["detalle"] and r["geometria"]["areas_m2"][2]["bruta"] == 60
    # E.070 26.4: sin `cargas` no se evalúa; con ellas da una fila por piso y dirección y el global no queda "sin hallazgos"
    assert any(n["metodo"] == "pe_global_264" for n in pe["no_evaluados"])
    e = entrada_plano_prueba("PE")
    nivel = {"losa": "0.20", "techo": False, "acabado_kPa": 1}
    e["cargas"] = {"unidad": "kk_industrial", "mortero": "1:4", "tarrajeo_m": "0.01", "columnas_m2": {1: 0, 2: 0},
                   "alturas": {n: {"entrepiso": "2.6", "libre": "2.4"} for n in (1, 2)},
                   "niveles": {1: nivel, 2: {"losa": {"liviana_kPa": "0.5"}, "techo": True, "acabado_kPa": 0}}}
    filas = {c["ambito"]: c["estado"] for c in evaluar(e)["chequeos"] if c["metodo"] == "pe_global_264"}
    assert filas == {"piso 1 X": "no_concluyente", "piso 1 Y": "condicionado",
                     "piso 2 X": "no_concluyente", "piso 2 Y": "condicionado"}
    for cambio, clave in (({"cargas": dict(e["cargas"], mortero="1:5")}, "mortero"),
                          ({"ubicacion": {"provincia": "LIMA", "distrito": "MIRAFLORES"}}, "zona 4")):
        r = evaluar(dict(e, **cambio))
        assert any(n["metodo"] == "pe_global_264" and clave in n["motivo"] for n in r["no_evaluados"]), clave
    # el global no se presenta como "sin hallazgos" si queda una dirección sin demostrar: se alargan los muros en X
    largos = [dict(m, L="4.00") if m["direccion"] == "X" else m for m in e["muros"]]
    r = evaluar(dict(e, muros=largos))
    assert r["estado_global"] == "no_concluyente", r["estado_global"]
    # cada uno de los 81 requisitos sale con estado; los chequeos sin liberar solo corren con borradores=True
    assert len(co["requisitos"]) == 81 and all(r["estado"] for r in co["requisitos"])
    e = entrada_plano_prueba("CO"); e["vanos"] = []; e["columnas"] = [[0, 0], [0, 10]]
    estados = {r["id"]: r["estado"] for r in evaluar(e)["requisitos"]}
    assert estados["K5"] == ("sin_liberar" if "co_columnas" not in liberados() else "hallazgo") and estados["A8"] == "falta_dato"
    assert any(c["metodo"] == "co_columnas" and c["estado"] == "hallazgo" for c in evaluar(e, borradores=True)["chequeos"])
    assert {r["id"]: r["estado"] for r in evaluar(dict(e, declaraciones={"A8": "si"}))["requisitos"]}["A8"] == "declarado"
    # la puerta gobierna la regla principal: si se revoca su liberación, no hay resultado
    regla_liberada.cache_clear()
    import puerta
    antes = puerta.revisa
    puerta.revisa = lambda ruta: (ruta.stem, ["revocada en la prueba"])
    try:
        assert evaluar(entrada_plano_prueba("CO"))["regla"]["estado"] == "no_evaluable"
    finally:
        puerta.revisa = antes; regla_liberada.cache_clear()
    # datos estructurados para las explicaciones: cada tramo dice si contó y por qué no
    mr = {x["id"]: x for x in co["muros_regla"]}
    assert set(mr) == {x["id"] for x in entrada_plano_prueba("CO")["muros"]} and all(x["cuenta"] or x["motivo"] for x in mr.values())
    assert {i for i, x in mr.items() if x["cuenta"]} == {i for v in co["regla"]["detalle"].values() for i in v[2]}
    d = est[("co_mismo_plano_E363", "nivel 1 X")]["datos"]
    assert d["suma_plano"] == 3 and d["total"] == F(11, 2) and est[("co_continuidad_E13411", "P2-X-dorm-a")]["datos"]["causa"]
    # sin datos de alcance, A1 no se presume
    assert {r["id"]: r["estado"] for r in co["requisitos"]}["A1"] == "falta_dato"
    print("\nautocomprobación del flujo: OK")


if __name__ == "__main__":
    _demo()
