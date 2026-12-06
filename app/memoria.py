"""Memoria descriptiva y de cálculo de la vivienda (pedido de Sergio, 2-dic-2026).

    memoria(proyecto, resultado, cubierta=None) -> str (HTML imprimible, autocontenido)

- proyecto: el proyecto v1 CONFIRMADO (motor/proyecto.py).
- resultado: lo que devolvió proyecto.evaluar(proyecto, ...) para ese mismo proyecto (no se vuelve a evaluar).
- cubierta (opcional): {"luz_m", "separacion_m", "pendiente_grados", "teja_kN_m2", "granizo_kN_m2", "acabado",
  "region_viento" (CO, 1–5), "V_viento_kmh" (PE)}; lo que falte se supone y se dice en la memoria.

Desde el 3-dic-2026 (decisión de Sergio: calcular ya con pasajes en borrador, rotulando cada cifra «pasaje sin
aprobar"): viento en las correas (succión y presión mínima), verificación de la vigueta o franja de la losa de
entrepiso (flexión, cortante y espesor mínimo), guía ilustrativa del contrapiso (motor/contrapiso.py, no norma) y la
sección «Supuestos y avisos del motor» (supuestos del proyecto y avisos de la validación, la conversión y el motor).

Reglas: toda cifra sale del motor (resultado, metodos, especificacion, correas) o de un pasaje; la cifra de un pasaje
se comprueba contra su texto literal (`_cifra`) y se rotula con su estado (aprobado / pendiente). Nunca dice "su casa
cumple": cada criterio dice qué se comprobó, con qué dato y qué salió. Nada bloquea la memoria: lo que falta se dice
en "Supuestos y advertencias" y "Lo que define el ingeniero".

Uso: python -I -X utf8 app/memoria.py      # autoprueba (Neiva CO y la misma casa en Huancayo PE); escribe ejemplos
en app/evidencia/memoria_CO.html y memoria_PE.html
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "motor"))
sys.path.insert(0, str(RAIZ / "app"))
import contrapiso as CP  # noqa: E402
import correas  # noqa: E402
import especificacion as ESP  # noqa: E402
import flujo  # noqa: E402
import geometria  # noqa: E402
import lamina  # noqa: E402
import metodos as M  # noqa: E402
import proyecto as P  # noqa: E402
import yaml  # noqa: E402


# --------------------------------------------------------------------------------------------- pasajes
def _pasajes():
    out = {}
    for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for p in (yaml.safe_load(open(f, encoding="utf-8")) or {}).get("pasajes", []):
            out[p["pasaje_id"]] = p
    return out


PAS = _pasajes()


def _est(pid):
    return PAS[pid].get("estado", "pendiente") if pid in PAS else "no existe"


def _cifra(pid, texto):
    """La cifra `texto` (como aparece en la norma, p. ej. "1,80") debe estar en el texto literal del pasaje.
    Si no está, la memoria lo dice (no se inventa)."""
    p = PAS.get(pid)
    return bool(p) and texto in " ".join(str(p.get(k, "")) for k in ("texto", "formula_lectura"))


# Muro CO: Tabla B.3.4.2-4, mampostería de bloque de arcilla pañetado en ambas caras (kN/m² de muro) por espesor (mm).
MURO_CO = {100: 1.80, 150: 2.50, 200: 3.10, 250: 3.80, 300: 4.40}
MURO_CO_PAS = "NSR10-TituloB#B.3.4.2-Tablas"

# Cargas: (valor kN/m² o kN/m³, cifra literal en la norma, pasaje). PE: pasajes aprobados de la E.020 (las mismas
# constantes de motor/metodos.py). CO: Título B (pasajes de CARGAS_CUBIERTA_CO.yaml).
CARGAS = {
    "PE": {
        "viva_piso": (float(M.E020_CV["vivienda"]), "2,0", "E020-2006#6.1-6.4-Tabla1"),
        "viva_cubierta_liviana": (float(M.E020_CV["techo_liviano"]), "0,30", "E020-2006#7"),
        "viva_techo_losa": (float(M.E020_CV["techo_losa"]), "1,0", "E020-2006#7"),
        "gamma_solida": (float(M.E020_GAMMA["solida"]), "18,0", "E020-2006#Anexo1"),
        "gamma_hueca": (float(M.E020_GAMMA["hueca"]), "13,5", "E020-2006#Anexo1"),
        "gamma_mortero": (float(M.E020_GAMMA["mortero_cemento"]), "20,0", "E020-2006#Anexo1"),
        "gamma_concreto_armado": (float(M.E020_GAMMA["concreto_armado"]), "Añadir 1,0", "E020-2006#Anexo1"),
    },
    "CO": {
        "viva_piso": (1.8, "Cuartos privados y sus corredores | 1.8", "NSR10-TituloB#B.4.2.1-Tablas"),
        "viva_cubierta_liviana": (0.50, "else 0.50", "NSR10-TituloB#B.4.2.1-Tablas"),          # pendiente ≤ 15°
        "viva_cubierta_liviana_15": (0.35, "0.35 if pendiente_grados > 15", "NSR10-TituloB#B.4.2.1-Tablas"),
        "gamma_concreto_armado": (2400 * 9.8 / 1000, "Concreto reforzado | 2 400", "NSR10-TituloB#B.3.2-TablaB.3.2-1"),
        "gamma_mortero": (2100 * 9.8 / 1000, "Mortero de pega para mampostería | 2 100", "NSR10-TituloB#B.3.2-TablaB.3.2-1"),
        "granizo": (1.0, "1.0 kN/m2", "NSR10-TituloB#B.4.8.3"),
        "granizo_15pct": (0.5, "0.5 kN/m2", "NSR10-TituloB#B.4.8.3"),
    },
}

ESTADO_TXT = {
    "cumple": "Comprobado sin hallazgo", "cumple_requisito": "Comprobado sin hallazgo",
    "cumple_parcial": "Comprobado en parte", "hallazgo": "HALLAZGO", "falta_dato": "Falta un dato",
    "sin_liberar": "Chequeo sin liberar", "no_aplica": "No aplica", "especificado": "Especificado (mínimo para la obra)",
    "declarado": "Declarado por el propietario", "ingeniero": "Lo define el ingeniero", "deriva": "Requiere ingeniero",
    "bloquea": "Fuera del alcance del Título E", "no_concluyente": "No concluyente", "no_evaluable": "No evaluable",
    "condicionado": "Condicionado", "advertencia": "Advertencia",
}
GLOBAL_TXT = {
    "con_hallazgos": "Con hallazgos en lo revisado", "verificacion_incompleta": "Verificación incompleta",
    "sin_hallazgos_en_lo_automatico": "Sin hallazgos en lo que la app comprueba (no significa que la casa cumpla)",
    "sin_hallazgos_en_lo_revisado": "Sin hallazgos en lo revisado (pre-chequeo: no significa que la casa cumpla)",
    "requiere_ingeniero": "Requiere ingeniero", "fuera_de_alcance": "Fuera del alcance", "no_concluyente": "No concluyente",
    "no_evaluable": "No evaluable",
}


# --------------------------------------------------------------------------------------------- utilidades
def _n(x, d=2):
    if x is None or x == "":
        return "—"
    if isinstance(x, str):
        try:
            x = float(sum(__import__("fractions").Fraction(s) for s in [x]))
        except ValueError:
            return escape(x)
    try:
        v = float(x)
    except (TypeError, ValueError):
        return escape(str(x))
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",")


def _e(s):
    return escape(str(s).replace("**", "").replace("`", ""))


def _tabla(cab, filas, clase=""):
    h = "".join(f"<th>{_e(c)}</th>" for c in cab)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f'<table class="{clase}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def _pas_html(pid):
    e = _est(pid)
    cls = "ok" if e == "aprobado" else "pend"
    return f'<code>{_e(pid)}</code> <span class="{cls}">{_e(e)}</span>'


def _sa(*pids):
    """Rótulo «pasaje sin aprobar» si alguno de los pasajes de la cifra no está aprobado."""
    return "" if all(_est(i) == "aprobado" for i in pids) else ' <span class="pend">(pasaje sin aprobar)</span>'


def _pids(x):
    """Los chequeos traen `pasajes` como dict {id: estado} o como lista de ids."""
    return list(x.keys()) if isinstance(x, dict) else list(x or [])


def _largo(m):
    return math.hypot(float(m["x1"]) - float(m["x0"]), float(m["y1"]) - float(m["y0"]))


# --------------------------------------------------------------------------------------------- avalúo de cargas
def _areas(p, resultado):
    if resultado.get("geometria", {}).get("areas_m2"):
        return {int(k): float(v["bruta"]) for k, v in resultado["geometria"]["areas_m2"].items()}, None
    if p.get("diafragmas"):
        return {int(k): float(v["bruta"]) for k, v in geometria.areas(p["diafragmas"]).items()}, None
    out = {}
    for n in range(1, p["pisos"] + 1):
        ms = [m for m in p["muros"] if m["piso"] == n]
        xs = [float(m[k]) for m in ms for k in ("x0", "x1")]
        ys = [float(m[k]) for m in ms for k in ("y0", "y1")]
        out[n] = (max(xs) - min(xs)) * (max(ys) - min(ys)) if ms else 0.0
    return out, "área de cada piso = rectángulo envolvente de los ejes de muros (el proyecto no trae contorno de losa)"


def avaluo(p, cor):
    """Filas del avalúo por piso: (piso, tipo, concepto, valor kN/m², fuente, supuesto). Más totales por piso (kN)."""
    pais, N = p["pais"], p["pisos"]
    C = CARGAS[pais]
    filas, sup = [], []

    def fila(piso, tipo, concepto, valor, fuente, nota="", supuesto=False):
        filas.append({"piso": piso, "tipo": tipo, "concepto": concepto, "valor": valor, "fuente": fuente,
                      "nota": nota, "supuesto": supuesto})

    def norma(clave):
        v, txt, pid = C[clave]
        return v, pid, ("" if _cifra(pid, txt) else f"cifra «{txt}» NO encontrada en el pasaje")

    # muros: peso por m² de muro (γ t + pañete en dos caras)
    c = p.get("cargas") or {}
    tar = float(c.get("tarrajeo_m", 0.015))
    if "tarrajeo_m" not in c and pais == "PE":
        sup.append("pañete o tarrajeo de 15 mm en cada cara del muro (dato de obra no declarado)")
    if pais == "PE":
        clave = "gamma_hueca" if str(c.get("unidad", "")).find("hueca") >= 0 else "gamma_solida"
        if "unidad" not in c:
            sup.append("unidades de arcilla cocida sólidas (18,0 kN/m³), el caso más pesado del Anexo 1")
        gm, pid_m, err_m = norma(clave)
    else:
        sup.append("muros de bloque de arcilla pañetados en ambas caras (Tabla B.3.4.2-4, que es para muros no "
                   "estructurales: se usa por analogía; espesor redondeado al tabulado siguiente)")
    gmo, pid_mo, err_mo = norma("gamma_mortero")
    areas, sup_area = _areas(p, {})
    if sup_area:
        sup.append(sup_area)
    totales = {}
    for n in range(1, N + 1):
        t = float(p["niveles"][str(n)]["t"]) if str(n) in p["niveles"] else float(p["niveles"][n]["t"])
        h = float((p["niveles"].get(str(n)) or p["niveles"][n])["altura_libre"])
        if pais == "PE":
            q_muro = gm * t + 2 * gmo * tar
            txt_muro = f"muros: γ {_n(gm, 1)} kN/m³ × t {_n(t, 3)} m + tarrajeo 2 × {_n(gmo, 1)} × {_n(tar, 3)} m"
            fu_muro = [pid_m, pid_mo]
        else:
            e_tab = min((e for e in MURO_CO if e >= t * 1000 - 1e-6), default=300)
            q_muro = MURO_CO[e_tab]
            err_m = "" if _cifra(MURO_CO_PAS, f"{q_muro:.2f}") else "cifra NO encontrada en el pasaje"
            txt_muro = f"muros: bloque de arcilla pañetado, espesor tabulado {e_tab} mm (t = {_n(t * 1000, 0)} mm)"
            fu_muro, err_mo = [MURO_CO_PAS], ""
        # los muros del proyecto ya terminan en los bordes de cada vano: su largo no incluye los vanos. Cada vano suma
        # solo el paño sobre él (dintel) y, en ventanas, el de abajo: ancho × (h − alto del vano). Sin doble descuento.
        L_mur = sum(_largo(m) for m in p["muros"] if m["piso"] == n)
        vn = [v for v in p["vanos"] if v["piso"] == n]
        A_llenos = sum(_largo(v) * max(0.0, h - float(v.get("alto", 0))) for v in vn)
        W_muros = q_muro * (L_mur * h + A_llenos)
        fila(n, "muerta", txt_muro, q_muro, fu_muro,
             f"{_n(L_mur)} m de muro sin vanos × h {_n(h)} m + {_n(A_llenos)} m² de muro sobre y bajo los {len(vn)} vanos "
             f"= {_n(L_mur * h + A_llenos)} m² × {_n(q_muro)} = {_n(W_muros, 1)} kN (kN/m² de muro, no de planta; cada vano "
             "se descuenta una sola vez: el largo de muro ya no lo incluye) " + err_m + err_mo)
        D_planta = L_planta = 0.0
        if n < N:                                               # entrepiso
            losa = (c.get("niveles") or {}).get(str(n), (c.get("niveles") or {}).get(n, {})).get("losa") if c else None
            if pais == "PE":
                k = losa if isinstance(losa, str) and losa in M.E020_ALIGERADO else "0.20"
                if k != losa:
                    sup.append(f"entrepiso del piso {n}: aligerado de 0,20 m (el proyecto no declara la losa)")
                q = float(M.E020_ALIGERADO[k])
                fila(n, "muerta", f"losa aligerada h = {k} m (vigueta 0,10 @ 0,40)", q, ["E020-2006#Anexo1"], supuesto=k != losa)
            else:
                la = p.get("losa_aligerada") if isinstance(p.get("losa_aligerada"), dict) else None    # "no_aplica" = sin aligerada
                gc, pid_c, err_c = norma("gamma_concreto_armado")
                if la:
                    h_tot = 0.30
                    sep, bv, hp = la["separacion_mm"] / 1000, la["vigueta_mm"] / 1000, la["placa_mm"] / 1000
                    q = gc * (hp + bv * (h_tot - hp) / sep)
                    sup.append(f"entrepiso del piso {n}: altura total del aligerado {h_tot} m; el proyecto da placa, ancho y "
                               "separación de viguetas, no la altura; aligerante (casetón) sin peso")
                    fila(n, "muerta", f"losa aligerada: placa {la['placa_mm']} mm + vigueta {la['vigueta_mm']} mm @ "
                         f"{la['separacion_mm']} mm, h {h_tot} m, γ {_n(gc, 1)} kN/m³", q, [pid_c], err_c, supuesto=True)
                elif (p.get("declaraciones") or {}).get("E5") == "si":
                    q = gc * 0.12
                    sup.append(f"entrepiso del piso {n}: losa maciza de 0,12 m (el proyecto declara losa maciza, no su espesor)")
                    fila(n, "muerta", "losa maciza 0,12 m (espesor supuesto)", q, [pid_c], err_c, supuesto=True)
                else:                                           # losa por defecto en CO: PlacaFácil (decisión de Sergio, 3-dic)
                    q = lamina.PLACAFACIL["peso_kg_m2"] * correas.G
                    sup.append(f"entrepiso del piso {n}: PlacaFácil Santafé, la losa por defecto (el proyecto no declara la losa)")
                    fila(n, "muerta", f"losa PlacaFácil: {lamina.PLACAFACIL['peso_kg_m2']} kgf/m² sin vigas", q,
                         ["fabricante (Manual PlacaFácil Santafé, feb. 2026, p. 21)"],
                         "dato del fabricante, no norma", supuesto=True)
            D_planta += q
            acab = (((c.get("niveles") or {}).get(str(n)) or (c.get("niveles") or {}).get(n) or {}).get("acabado_kPa")
                    if c else None)
            if acab is None:
                acab = gmo * 0.05
                fila(n, "muerta", f"afinado y piso: mortero {_n(gmo, 1)} kN/m³ × 0,05 m (espesor supuesto)", acab,
                     [pid_mo], supuesto=True)
                sup.append(f"piso {n}: afinado y acabado de piso de 5 cm de mortero")
            else:
                acab = float(acab)
                fila(n, "muerta", "acabados (dato del proyecto)", acab, ["proyecto"])
            D_planta += acab
            v, pid, err = norma("viva_piso")
            fila(n, "viva", "vivienda (cuartos y corredores)", v, [pid], err)
            L_planta = v
        else:                                                   # cubierta
            if p.get("tipo_cubierta", "liviana") == "liviana" and cor:
                teja = cor["entradas"]["D_cubierta_kN_m2"]
                fila(n, "cubierta", "teja termoacústica + accesorios", teja, ["fabricante (supuesto)"],
                     correas.TEJA["origen"], supuesto=True)
                el = cor.get("elegido")
                if el:
                    qc = el["peso_kg_m"] * correas.G / cor["entradas"]["separacion_m"]
                    fila(n, "cubierta", f"correas {el['referencia']} @ {cor['entradas']['separacion_m']} m", qc,
                         ["TAB-ACESCO-Metaltub"])
                    D_planta += qc
                D_planta += teja
                pend = cor["entradas"]["pendiente_grados"]
                v, pid, err = norma("viva_cubierta_liviana_15" if pais == "CO" and pend > 15 else "viva_cubierta_liviana")
                fila(n, "viva cubierta", f"cubierta liviana (pendiente {_n(pend, 1)}°)", v, [pid], err)
                if cor["entradas"]["G_kN_m2"]:
                    fila(n, "granizo", "granizo (B.4.8.3)", cor["entradas"]["G_kN_m2"], ["NSR10-TituloB#B.4.8.3"])
                L_planta = v
            else:
                sup.append("cubierta de losa de concreto: su avalúo es el de un entrepiso; lo define el ingeniero")
                v, pid, err = norma("viva_techo_losa") if pais == "PE" else norma("viva_piso")
                fila(n, "viva cubierta", "techo de losa (azotea)", v, [pid], err)
                L_planta = v
        A = areas.get(n, 0.0)
        totales[n] = {"area_m2": A, "D_planta_kN": D_planta * A, "L_kN": L_planta * A, "muros_kN": W_muros}
    return filas, totales, sup


# --------------------------------------------------------------------------------------------- correas
def _cubierta(p, cubierta):
    """Geometría de la correa. La cumbrera va paralela al lado largo del último piso; las correas, paralelas a la
    cumbrera, se apoyan en los muros del último piso perpendiculares a ella (cuchillas). Luz = mayor tramo entre esos
    muros. Todo lo que no viene en `cubierta` es supuesto."""
    cub, sup = dict(cubierta or {}), []
    N = p["pisos"]
    ms = [m for m in p["muros"] if m["piso"] == N]
    xs = [float(m[k]) for m in ms for k in ("x0", "x1")]
    ys = [float(m[k]) for m in ms for k in ("y0", "y1")]
    largo_x = (max(xs) - min(xs)) >= (max(ys) - min(ys))
    if cub.get("cumbrera") in ("x", "y"):              # dirección elegida en el 3D («Girar cubierta»): la misma que dibuja modelo3d
        largo_x = cub["cumbrera"] == "x"
        sup.append(f"cumbrera paralela al eje {cub['cumbrera']}, elegida por el propietario en el 3D")
    if "luz_m" not in cub and (p.get("cubierta_contorno") or p.get("cubierta_aguas") == 1):
        # cubierta con mancha propia o de un agua: la luz es la mayor entre apoyos de las correas que dibuja el 3D
        import modelo3d as M3
        mod = M3.modelo3d(p, cubierta={"cumbrera": cub.get("cumbrera") or ("x" if largo_x else "y"), "correa": M3.CUBIERTA["correa"]})
        luces = [e["luz"] for e in mod["elementos"] if e["grupo"] == "correa" and e.get("luz")]
        if luces:
            cub["luz_m"] = round(max(luces), 2)
            sup.append(f"luz de la correa {cub['luz_m']} m = mayor luz entre apoyos de las correas de la cubierta del 3D, "
                       "recortada a la mancha del proyecto (cubierta_contorno)")
    if "luz_m" not in cub:
        # muros perpendiculares a la cumbrera: si la cumbrera va en x, son los muros en y (x0 == x1)
        pos = sorted({round(float(m["x0"]), 2) for m in ms if abs(float(m["x0"]) - float(m["x1"])) < 0.05} if largo_x
                     else {round(float(m["y0"]), 2) for m in ms if abs(float(m["y0"]) - float(m["y1"])) < 0.05})
        tramos = [b - a for a, b in zip(pos, pos[1:]) if b - a > 0.3]
        cub["luz_m"] = round(max(tramos), 2) if tramos else round(max(max(xs) - min(xs), max(ys) - min(ys)), 2)
        sup.append(f"luz de la correa {cub['luz_m']} m = mayor tramo entre muros del piso {N} perpendiculares a la "
                   f"cumbrera (cumbrera paralela al eje {'x' if largo_x else 'y'}); esos muros deben subir como cuchillas "
                   "o llevar viga de cierre")
    for k, v, txt in (("separacion_m", 1.0, "separación entre correas 1,0 m (sobre la pendiente)"),
                      ("pendiente_grados", round(math.degrees(math.atan(0.25)), 2),   # la misma del 3D (modelo3d: pendiente 25 %)
                       "pendiente de la cubierta 25 % (14,04°, dos aguas), la misma que dibuja el 3D"),
                      ("teja_kN_m2", correas.TEJA["kN_m2"], "peso de teja " + correas.TEJA["origen"]),
                      ("granizo_kN_m2", 0.0, "sin granizo (B.4.8.3: solo sobre 2 000 msnm o si el municipio lo exige); "
                       "confirmar la altitud del sitio"),
                      ("acabado", "negro", "tubo negro (sin galvanizar)")):
        if k not in cub:
            cub[k] = v
            if k != "granizo_kN_m2" or p["pais"] == "CO":
                sup.append(txt)
    return cub, sup


def _correa(p, cubierta):
    if p.get("tipo_cubierta", "liviana") != "liviana":
        return None, ["cubierta de losa: no lleva correas"]
    cub, sup = _cubierta(p, cubierta)
    C = CARGAS[p["pais"]]
    clave = "viva_cubierta_liviana_15" if p["pais"] == "CO" and cub["pendiente_grados"] > 15 else "viva_cubierta_liviana"
    Lr = C[clave][0]
    if p["pais"] == "CO" and cub.get("granizo") is True:     # el usuario declara sitio > 2000 msnm o exigencia municipal
        pct = math.tan(math.radians(cub["pendiente_grados"])) * 100
        cub["granizo_kN_m2"] = C["granizo_15pct" if pct > 15 else "granizo"][0]
    import modelo3d as M3                     # la misma geometría de los planos y el 3D (correa fija: evita la recursión)
    if (cubierta or {}).get("geo"):           # el 3D que pide el perfil ya trae su alero y su cumbrera
        mc = dict(zip(("z_alero", "z_cumbrera"), cubierta["geo"]))
    else:
        mc = M3.modelo3d(p, cubierta={"cumbrera": (cubierta or {}).get("cumbrera") or "auto",
                                      "correa": M3.CUBIERTA["correa"]})["meta"]["cubierta"]
    if "z_alero" in mc and "z_cumbrera" in mc:
        h_media = round((mc["z_alero"] + mc["z_cumbrera"]) / 2, 2)
        sup.append(f"altura media de la cubierta para el viento {_n(h_media)} m = promedio entre el alero "
                   f"({_n(mc['z_alero'])} m) y la cumbrera ({_n(mc['z_cumbrera'])} m) del modelo de los planos y el 3D, "
                   "medidas desde el piso terminado del 1.er piso")
    else:
        niv = [p["niveles"].get(str(n)) or p["niveles"][n] for n in range(1, p["pisos"] + 1)]
        h_media = round(sum(float(x["altura_libre"]) + 0.25 for x in niv) + 1.0, 2)
        sup.append(f"altura media de la cubierta para el viento {_n(h_media)} m = alturas libres + 0,25 m de losa o viga por "
                   "piso + 1,0 m hasta la mitad del techo")
    vi = {"h_media_m": h_media, "region": cub.get("region_viento"), "V_kmh": cub.get("V_viento_kmh")}
    r = correas.disenar(p["pais"], cub["luz_m"], cub["separacion_m"], cub["pendiente_grados"], cub["teja_kN_m2"], Lr,
                        cub["granizo_kN_m2"], acabado=cub["acabado"], viento=vi)
    sup += r["viento"]["supuestos"]
    return r, sup


def correa_elegida(p, cubierta=None):
    """Perfil de correa que elige este cálculo: el mismo en la memoria, los planos, el 3D y las cantidades.
    None si la cubierta no lleva correas o ningún perfil del catálogo cumple."""
    cor, _ = _correa(p, cubierta)
    el = (cor or {}).get("elegido")
    return el and {"h_mm": el["H_mm"], "b_mm": el["B_mm"], "e_mm": el["t_mm"], "de_memoria": True,
                   "nombre": "perfil tubular rectangular Metaltub"}


# --------------------------------------------------------------------------------------------- losa de entrepiso
LOSA_PAS = {"CO": {"comb": "NSR10-TituloB#B.2.4.2", "phi": "NSR10-TituloC#C.9.3.2.1-C.9.3.2.3",
                   "bloque": "NSR10-TituloC#C.10.2.7", "vc": "NSR10-TituloC#C.11.2.1.1", "nervada": "NSR10-TituloC#C.8.13.8"},
            "PE": {"comb": "E060-2009#9.2.1", "phi": "E060-2009#9.3.2.1-9.3.2.3", "bloque": "E060-2009#10.2.7",
                   "vc": "E060-2009#11.3.1.1", "nervada": "E060-2009#8.11.8"}}
LOSA_K = {"CO": {"D": 1.2, "L": 1.6, "phi_v": 0.75}, "PE": {"D": 1.4, "L": 1.7, "phi_v": 0.85}}   # B.2.4-2 / 9.2.1; C.9.3.2.3 / 9.3.2.3
BARRAS = {"CO": [("No. 3", 71), ("No. 4", 129), ("No. 5", 199)], "PE": [('3/8"', 71), ('1/2"', 129), ('5/8"', 199)]}


def losa_entrepiso(p, filas):
    """Losa del paño que gobierna (lamina.luz_losa), simplemente apoyada (lado seguro). Tipo por defecto (decisión de
    Sergio, 3-dic-2026): PlacaFácil en CO (se compara la carga viva con la tabla del fabricante) y aligerado en PE. Si el
    proyecto no trae el espesor se usa el del avalúo para ese tipo (no se sube a la tabla de la norma) y se avisa si queda
    bajo el mínimo. Maciza o aligerada de concreto: flexión (bloque de Whitney) y cortante (Vc, +10 % en nervaduras);
    en PE el armado lo define el ingeniero (no se propone barra). Supuestos: f'c 21 MPa, fy 420 MPa, d = h − 30 mm."""
    ol = lamina.opciones_losa(p)
    if not ol:
        return None
    pais, luz, n = p["pais"], ol["luz"], ol["nivel"]
    op = ol["opciones"]
    sup = [f"paño que gobierna P-{ol['pano']} del nivel {n}, luz corta a ejes {_n(luz)} m, simplemente apoyado (lado seguro)",
           "sin tabiquería repartida sobre la losa: los muros del piso de arriba se apoyan en los de abajo"]
    la = (p["losa_aligerada"] if isinstance(p.get("losa_aligerada"), dict) else {})
    otros = [f for f in filas if f["piso"] == n and f["tipo"] == "muerta"
             and not f["concepto"].startswith(("muros", "losa"))]
    acab = sum(f["valor"] for f in otros)
    if not otros:
        acab = CARGAS[pais]["gamma_mortero"][0] * 0.05
        sup.append("acabado de la losa de techo: 5 cm de mortero")
    viva = next((f["valor"] for f in filas if f["piso"] == n and f["tipo"].startswith("viva")), CARGAS[pais]["viva_piso"][0])
    if pais == "CO":
        e5 = (p.get("declaraciones") or {}).get("E5") == "si"
        tipo = "aligerada" if la else "maciza" if e5 else "placafacil"
        gc = CARGAS["CO"]["gamma_concreto_armado"][0]
    else:
        tipo = "aligerada"
        gc = float(M.E020_GAMMA["concreto_armado"])
    if tipo == "placafacil":
        pf, fila = lamina.PLACAFACIL, lamina.pf_carga(luz)
        adm = fila[2] if fila else None                          # acabado pesado, sin muros divisorios sobre la placa
        L_kgf = viva / correas.G
        sup.append("losa PlacaFácil Santafé, la de defecto en Colombia (el proyecto no declara la losa); acabado pesado "
                   "(mortero) y sin muros divisorios sobre la placa: columna «pesado, 0» de la tabla del fabricante")
        return {"tipo": tipo, "aplica": True, "luz": luz, "nivel": n, "pano": ol["pano"], "sup": sup,
                "luz_max": pf["luz_max"], "luz_ok": luz <= pf["luz_max"] + 1e-9, "puntal": luz > pf["luz_sin_puntal"] + 1e-9,
                "L": viva, "L_kgf": L_kgf, "adm_kgf": adm, "carga_ok": adm is not None and L_kgf <= adm,
                "errata": fila is lamina.PF_CARGA.get(2.7), "peso_kgf": pf["peso_kg_m2"], "torta_mm": pf["torta_mm"],
                "t_mm": round(float((p["niveles"].get("1") or p["niveles"][1])["t"]) * 1000),
                "pasajes": {"apoyo": "NSR10-TituloE#E.5.1.1-E.5.1.3"}}
    sup += ["f'c 21 MPa y fy 420 MPa en la losa", "d = h − 30 mm (recubrimiento 20 mm y media barra)"]
    o = op[tipo]
    h_min = o.get("h_mm")
    if pais == "PE":
        kc = (((p.get("cargas") or {}).get("niveles") or {}).get(str(n)) or {}).get("losa")
        hp = (p.get("losa") or {}).get("h_mm") or (float(kc) * 1000 if kc else None)
        h = float(hp or 200)
        if not hp:
            sup.append("aligerado de 200 mm, el del avalúo (el proyecto no declara el espesor)")
    else:
        h = 300.0 if tipo == "aligerada" else 120.0
        sup.append(f"espesor de la losa {h:.0f} mm, el del avalúo (el proyecto no lo declara)")
    if tipo == "aligerada":
        bw = float(la.get("vigueta_mm") or o.get("bv") or 100)
        sv = float(la.get("separacion_mm") or o.get("sv") or 400)
        hf = float(la.get("placa_mm") or 50)
        k = f"{h / 1000:.2f}"
        if pais == "PE" and k in M.E020_ALIGERADO:
            pp, pp_txt = float(M.E020_ALIGERADO[k]), f"aligerado de {k} m (E.020 Anexo 1)"
        else:
            pp = gc * (hf + bw * (h - hf) / sv) / 1000
            pp_txt = f"placa {hf:.0f} mm + vigueta {bw:.0f} × {h - hf:.0f} mm @ {sv:.0f} mm, γ {_n(gc, 1)} kN/m³ (aligerante sin peso)"
        b, ancho = sv, sv / 1000
    else:
        bw = b = 1000.0
        hf, sv, ancho = h, 1000.0, 1.0
        pp, pp_txt = gc * h / 1000, f"losa maciza {h:.0f} mm, γ {_n(gc, 1)} kN/m³"
    D = pp + acab
    K = LOSA_K[pais]
    qu = K["D"] * D + K["L"] * viva                               # kN/m²
    wu = qu * ancho                                               # kN/m por vigueta (o por metro de franja)
    Mu, Vu = wu * luz ** 2 / 8, wu * luz / 2                      # kN·m, kN
    fc, fy, d, phi = 21.0, 420.0, h - 30, 0.90
    disc = d * d - 2 * Mu * 1e6 / (phi * 0.85 * fc * b)
    As = 0.85 * fc * b / fy * (d - math.sqrt(disc)) if disc >= 0 else None
    a = As * fy / (0.85 * fc * b) if As else None
    phiVc = K["phi_v"] * (1.1 if tipo == "aligerada" else 1.0) * 0.17 * math.sqrt(fc) * bw * d / 1000
    barra = None
    if As and pais == "CO":                                       # en PE el armado lo define el ingeniero (Sergio, 3-dic)
        if tipo == "aligerada":
            barra = next((f"1 {nm} ({ar} mm²)" for nm, ar in BARRAS[pais] if ar >= As), None) or \
                next((f"2 {nm} ({2 * ar} mm²)" for nm, ar in BARRAS[pais] if 2 * ar >= As), None)
        else:
            nm, ar = BARRAS[pais][0]
            barra = f"{nm} cada {min(int(ar * 1000 / As // 10 * 10), 3 * int(h), 450)} mm"
    return {"tipo": tipo, "aplica": True, "luz": luz, "nivel": n, "pano": ol["pano"], "h": h, "h_min": h_min, "bw": bw,
            "sv": sv, "hf": hf, "b": b, "d": d, "pp": pp, "pp_txt": pp_txt, "D": D, "L": viva, "qu": qu, "wu": wu,
            "Mu": Mu, "Vu": Vu, "fc": fc, "fy": fy, "As": As, "a": a, "barra": barra, "phiVc": phiVc,
            "corte_ok": Vu <= phiVc, "sup": sup, "pasajes": LOSA_PAS[pais], "K": K}


def _s_placafacil(r):
    adm = r["adm_kgf"]
    filas = [
        ["Losa y paño", f"PlacaFácil Santafé (losa por defecto), nivel {r['nivel']}, paño P-{r['pano']}: luz corta "
                        f"{_n(r['luz'])} m (lamina.panos_losa)", "supuesto"],
        ["Luz", f"{_n(r['luz'])} m frente a {_n(r['luz_max'])} m del fabricante: " +
         ("<b>dentro</b>" if r["luz_ok"] else "<b>MAYOR: dividir el paño con una viga intermedia o cambiar de losa</b>") +
         ("; apuntalar (pasa de 2,30 m)" if r["puntal"] else ""), "fabricante p. 4, 6 y 28 (no norma)"],
        ["Carga viva", f"L = {_n(r['L'], 2)} kN/m² = {_n(r['L_kgf'], 0)} kgf/m² frente a la admisible del fabricante para esta luz "
                       "(acabado pesado, sin muros divisorios): " +
         (f"{_n(adm, 1)} kgf/m² → <b>{'alcanza' if r['carga_ok'] else 'NO ALCANZA'}</b>" if adm else
          "<b>la tabla no da valor para esta luz</b>") +
         (" (OJO: fila de 2,70 m con probable errata del fabricante, 466,2)" if r["errata"] else ""), "fabricante p. 12 (no norma)"],
        ["Peso propio", f"{r['peso_kgf']} kgf/m² sin vigas (en el avalúo)", "fabricante p. 21 (no norma)"],
        ["Apoyo y muro", f"apoyo de 20 a 25 mm en el muro; muro de 120 mm reales o más (proyecto: {r['t_mm']} mm" +
         ("" if r["t_mm"] >= 120 else "; MENOR") + ")", _pas_html(r["pasajes"]["apoyo"])],
    ]
    return ("<p class='alerta'>Losa por defecto en Colombia (decisión de Sergio, 3-dic-2026): PlacaFácil. Sus cifras son del "
            "fabricante (Manual PlacaFácil Santafé, feb. 2026), no de la norma; la losa se trata como placa prefabricada de "
            "E.5.1.2 (c).</p>" + _tabla(["Concepto", "Comprobación", "Fuente"], filas) +
            "<p class='nota'>No se calcula el perfil ni la torta: los respalda el fabricante. Si su casa lleva otra losa, "
            "declárela en «Datos de la casa».</p>")


def _s_losa(r, pais):
    if not r:
        return "<p>No aplica: la casa no tiene losa de entrepiso ni techo de losa.</p>"
    if not r["aplica"]:
        return f"<p>Losa {_e(r['tipo'])}, luz {_n(r['luz'])} m: {_e(r['motivo'])}.</p>"
    if r["tipo"] == "placafacil":
        return _s_placafacil(r)
    P_ = r["pasajes"]
    K = r["K"]
    el = "vigueta" if r["tipo"] == "aligerada" else "franja de 1 m"
    hmin = r["h_min"]
    esp = (f"h {r['h']:.0f} mm frente a mínimo {hmin:.0f} mm: " +
           ("<b>no menor</b>" if r["h"] >= hmin else "<b>BAJO EL MÍNIMO DE LA NORMA: subirlo o que el ingeniero calcule "
                                                    "deflexiones</b>")) if hmin else \
        "la luz pasa el rango de la tabla de espesores: lo define el ingeniero"
    if r["As"] and pais == "PE":
        flex = (f"As de referencia {_n(r['As'], 0)} mm² por vigueta (a = {_n(r['a'], 1)} mm). "
                "<b>El armado del aligerado lo define el ingeniero.</b>")
    elif r["As"]:
        flex = (f"As requerido {_n(r['As'], 0)} mm² (a = {_n(r['a'], 1)} mm" +
                (" dentro de la placa)" if r["a"] <= r["hf"] else ", MÁS QUE la placa: revisar como sección T)") +
                f" → <b>{_e(r['barra'] or 'más de dos barras: lo define el ingeniero')}</b>")
    else:
        flex = "<b>la sección no alcanza: aumentar h o que el ingeniero la diseñe</b>"
    filas = [
        ["Losa y paño", f"{'aligerada' if r['tipo'] == 'aligerada' else 'maciza'}, nivel {r['nivel']}, paño P-{r['pano']}: luz "
                        f"corta {_n(r['luz'])} m (lamina.panos_losa)", "—"],
        ["Sección", f"h = {r['h']:.0f} mm" + (f"; vigueta bw {r['bw']:.0f} mm @ {r['sv']:.0f} mm, placa {r['hf']:.0f} mm"
                                             if r["tipo"] == "aligerada" else "") + f"; d = {r['d']:.0f} mm", "supuesto"],
        ["Espesor mínimo (sin calcular deflexiones)", esp, "lamina.opciones_losa (pasajes aprobados)"],
        ["Cargas", f"D = peso propio {_n(r['pp'], 2)} ({_e(r['pp_txt'])}) + acabados = {_n(r['D'], 2)} kN/m²; L = {_n(r['L'], 2)} kN/m²",
         "avalúo (sección 4)"],
        ["Combinación", f"qu = {K['D']:g} D + {K['L']:g} L = {_n(r['qu'], 2)} kN/m²; por {el}: wu = {_n(r['wu'], 3)} kN/m",
         _pas_html(P_["comb"]) + _sa(P_["comb"])],
        ["Flexión", f"Mu = wu ℓ²/8 = {_n(r['Mu'], 3)} kN·m; bloque 0,85 f'c, φ 0,90, b = {r['b']:.0f} mm: " + flex,
         _pas_html(P_["phi"]) + "<br>" + _pas_html(P_["bloque"]) + _sa(P_["phi"], P_["bloque"])],
        ["Cortante", f"Vu = wu ℓ/2 = {_n(r['Vu'], 2)} kN (en el apoyo, lado seguro) frente a φVc = {K['phi_v']:g}" +
         (" × 1,1" if r["tipo"] == "aligerada" else "") + f" × 0,17 √f'c bw d = {_n(r['phiVc'], 2)} kN: " +
         ("<b>sin estribos de cálculo</b>" if r["corte_ok"] else "<b>NO ALCANZA: ensanchar la vigueta o subir h</b>"),
         _pas_html(P_["vc"]) + (("<br>" + _pas_html(P_["nervada"])) if r["tipo"] == "aligerada" else "") +
         _sa(P_["vc"], P_["nervada"], P_["phi"])],
    ]
    return ("<p class='alerta'>Cálculo con pasajes en borrador (decisión de Sergio, 3-dic-2026): cada cifra rotulada «pasaje "
            "sin aprobar» queda pendiente de su aprobación.</p>" + _tabla(["Concepto", "Cálculo", "Fuente"], filas) +
            "<p class='nota'>Una vigueta o franja simplemente apoyada en el paño de mayor luz corta. No revisa acero mínimo, "
            "momento negativo en apoyos continuos, deflexión calculada ni vibraciones: lo hace el ingeniero.</p>")


def _s_contrapiso(p, filas):
    c = CP.contrapiso(p["pais"])
    if "no_regulado" in c:                                         # Perú (decisión de Sergio, 3-dic-2026)
        x = c["no_regulado"]
        return (f"<p class='alerta'>{_e(x['texto'])}</p><p class='nota'>Fuente: {_e(x['fuente'])}. La app no da espesor, "
                "juntas ni verificación del contrapiso en Perú.</p>")
    viva = next((f["valor"] for f in filas if f["piso"] == 1 and f["tipo"] == "viva"), CARGAS[p["pais"]]["viva_piso"][0])
    v = CP.verificar(c, q_kN_m2=viva)
    hg = CP.espesor_que_pasa(pais=p["pais"])
    t = []
    for k, x in c.items():
        est = (_pas_html(x["pasaje"]) if x.get("pasaje") else f'<span class="pend">{_e(x.get("origen", "ilustrativo"))}, no norma</span>')
        t.append([_e(x["texto"]), _e(x["fuente"]), est])
    return ("<p class='alerta'>GUÍA ILUSTRATIVA, NO NORMA: ni el Título E ni la E.070 fijan espesor, concreto, juntas ni base "
            "del contrapiso. Los valores siguen guías del ACI (ACI 332-10 cap. 10 y otras del vault)" +
            (" salvo el aislamiento del sobrecimiento, que sí es norma (E.2.2.5)." if p["pais"] == "CO" else ".") + "</p>" +
            _tabla(["Recomendación", "Fuente", "Estado"], t) +
            f"<p>Comprobación ilustrativa (Westergaard, carga interior): rueda o gato de garaje {_n(v['P_kN'])} kN en 114 × 114 mm "
            f"sobre losa de {_n(c['espesor_mm']['valor'], 0)} mm: σ = {_n(v['sigma_MPa'], 3)} MPa frente a MOR/FS = "
            f"{_n(v['MOR_MPa'], 3)}/{_n(v['FS'], 1)} = {_n(v['admisible_MPa'], 3)} MPa → "
            f"{'pasa' if v['pasa'] else 'no pasa'}. Si hay cochera, el contrapiso pasa desde {hg or '—'} mm. "
            f"{_e(v.get('nota_q', ''))}</p><p class='nota'><small>{_e(v['fuente'])}; k = {_n(v['k_MPa_m'], 0)} MPa/m "
            "(subrasante media, supuesto).</small></p>")


def _s_motor(p, res):
    """Supuestos del proyecto y avisos de la validación, la conversión del dibujo y el motor (antes en el front)."""
    items = [("Supuesto del proyecto", s) for s in p.get("supuestos", [])]
    try:
        items += [("Validación del proyecto", a) for a in P.validar(p)[1]]
        items += [("Conversión del dibujo", a) for a in P.a_entrada(p).get("avisos_conversion", [])]
    except Exception as ex:  # la memoria no se bloquea
        items.append(("Validación del proyecto", f"no se pudo repetir la validación: {ex}"))
    items += [("Regla principal", a) for a in res.get("regla", {}).get("advertencias", [])]
    for c in res.get("chequeos", []):
        nom = c.get("criterio", c["metodo"])
        items += [(nom, f"supuesto: {s}") for s in c.get("supuestos", [])]
        items += [(nom, f"aviso: {s}") for s in c.get("avisos", [])]
    items += [("No evaluado", f"{x['metodo']}: {x['motivo']}") for x in res.get("no_evaluados", [])]
    items += [("Motor", f"pieza sin liberar: {x}") for x in res.get("piezas_sin_liberar", [])]
    vistos, filas = set(), []
    for a, b in items:
        if (a, b) not in vistos:
            vistos.add((a, b))
            filas.append([_e(a), _e(b)])
    if not filas:
        return "<p>El proyecto no trae supuestos y el motor no dio avisos.</p>"
    return _tabla(["Origen", "Supuesto o aviso"], filas)


# --------------------------------------------------------------------------------------------- secciones
def _s1(p, res):
    N, pais = p["pisos"], p["pais"]
    ub = ", ".join(str(v) for v in p["ubicacion"].values())
    nm = Counter(m["piso"] for m in p["muros"])
    filas = [["País", "Colombia (NSR-10)" if pais == "CO" else "Perú (RNE)"], ["Ubicación", _e(ub)],
             ["Uso", _e(p["uso"])], ["Sistema", "Mampostería confinada"], ["Pisos", N],
             ["Cubierta", _e(p.get("tipo_cubierta", "liviana"))],
             ["Muros dibujados", ", ".join(f"piso {k}: {v}" for k, v in sorted(nm.items()))],
             ["Columnas de confinamiento", len(p["columnas"])],
             ["Resultado global del motor", f"<b>{_e(GLOBAL_TXT.get(res['estado_global'], res['estado_global']))}</b>"],
             ["Proyecto confirmado", _e(f"{p['confirmado']['por']}, {p['confirmado']['fecha']}, huella {p['confirmado']['sha256'][:12]}…")]]
    for n in range(1, N + 1):
        nv = p["niveles"].get(str(n)) or p["niveles"][n]
        filas.append([f"Piso {n}", f"altura libre {_n(nv['altura_libre'])} m; espesor de muro {_n(nv['t'], 3)} m"])
    alc = ("Verificación de los requisitos empíricos del Título E de la NSR-10 (casas de 1 y 2 pisos)." if pais == "CO" else
           "Pre-chequeo de mínimos de la E.070 y la E.030 (E.070 art. 2.3: en Perú no hay vía empírica; el diseño lo "
           "hace y firma un ingeniero).")
    return (f"<p>{_e(alc)} {_e(res.get('nota', ''))}</p>" + _tabla(["Dato", "Valor"], filas) +
            "<p class='nota'>Esta memoria describe lo que la app comprobó con los datos confirmados por el propietario. "
            "No es un diseño estructural ni un plano para construir.</p>")


def _citados(res, extra):
    ids = set(extra)
    for c in res.get("chequeos", []):
        ids |= set(_pids(c.get("pasajes")))
    if res["pais"] == "CO":
        for r in _catalogo_co().values():
            ids |= {x.strip("`") for x in r["pasaje"].split() if "#" in x}
    return {i for i in ids if i in PAS}


def _s2(res, ids):
    inv = {d["doc_id"]: d for d in yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]}
    por_doc = defaultdict(Counter)
    for i in ids:
        por_doc[PAS[i]["doc_id"]][PAS[i].get("estado", "pendiente")] += 1
    filas = []
    for d, cnt in sorted(por_doc.items()):
        x = inv.get(d, {})
        filas.append([_e(x.get("titulo", d)), _e(x.get("version_id", "")), _e(x.get("estado_version", "no inventariado")),
                      ", ".join(f"{v} {_e(k)}" for k, v in sorted(cnt.items()))])
    return (_tabla(["Documento", "Versión", "Estado de la versión", "Pasajes citados"], filas) +
            "<p class='nota'>«verificada» = cotejada contra copia oficial o actas (solo en su alcance). Un pasaje "
            "«pendiente» aún no lo aprobó el ingeniero revisor: sus cifras se muestran rotuladas.</p>")


def _s3(p, cor):
    filas = []
    N = p["pisos"]
    try:
        if p["pais"] == "PE":
            nv = p["niveles"].get(str(N)) or p["niveles"][N]
            h = (p.get("losa") or {}).get("h_mm")
            e = ESP.especificacion_pe(N, nv["t"], (h or 200) / 1000)
        else:
            nv = p["niveles"].get("1") or p["niveles"][1]
            e = ESP.especificacion_co(N, float(nv["t"]) * 1000)
        for pieza, items in e["piezas"].items():
            for it in items:
                if any(k in it["campo"] for k in ("concreto", "f'c", "acero", "fy")):
                    filas.append([_e(pieza), _e(it["campo"]), _e(f"{_n(it['valor'], 2) if not isinstance(it['valor'], str) else it['valor']} {it['unidad']}"),
                                  _pas_html(it["pasaje"]) if it["pasaje"] else "—"])
    except Exception as ex:  # la especificación no bloquea la memoria
        filas.append(["—", "especificación", _e(f"no disponible: {ex}"), "—"])
    if cor:
        filas.append(["correas", "acero", f"ASTM A500 Grado C, Fy {_n(cor['entradas']['Fy_MPa'], 0)} MPa, "
                      f"E {_n(cor['entradas']['E_MPa'], 0)} MPa", "ficha Acesco Metaltub (2023) y " +
                      _pas_html(correas.ACERO[p['pais']]['pasajes'][0])])
    filas.append(["muros", "mampostería", "según la unidad declarada (ver avalúo)", "—"])
    return _tabla(["Elemento", "Material", "Valor", "Fuente"], filas)


def _s4(filas, totales, pais):
    t = []
    for f in filas:
        fu = ", ".join(_pas_html(x) if x in PAS else _e(x) for x in dict.fromkeys(f["fuente"]))
        t.append([f["piso"], _e(f["tipo"]), _e(f["concepto"]) + (" <b>(supuesto)</b>" if f["supuesto"] else ""),
                  _n(f["valor"], 3), fu + (f"<br><small>{_e(f['nota'])}</small>" if f["nota"] else "")])
    tot = [[n, _n(v["area_m2"]), _n(v["D_planta_kN"], 1), _n(v["muros_kN"], 1), _n(v["L_kN"], 1),
            _n(v["D_planta_kN"] + v["muros_kN"], 1)] for n, v in sorted(totales.items())]
    return (_tabla(["Piso", "Tipo", "Concepto", "kN/m²", "Fuente"], t) +
            "<p>Totales de servicio por piso (área bruta del contorno de losa):</p>" +
            _tabla(["Piso", "Área m²", "Muerta en planta kN", "Muros kN", "Viva kN", "Muerta total kN"], tot) +
            "<p class='nota'>Qué incluye cada columna. <b>Muerta en planta</b>: losa o cubierta (teja y correas) y acabados, "
            "por el área del piso; no incluye muros. <b>Muros</b>: los muros de ese piso a su altura libre, más el paño "
            "sobre y bajo cada vano; cada vano se descuenta una sola vez, porque los muros del plano ya terminan en sus "
            "bordes. No incluye vigas, columnas ni cuchillas. <b>Viva</b>: carga viva de piso o de cubierta por el área. "
            "<b>Muerta total</b> = muerta en planta + muros.</p>" +
            f"<p class='nota'>{'Combinaciones de servicio de la E.020 art. 19 (D, D + L).' if pais == 'PE' else 'Cargas de servicio; las combinaciones mayoradas del Título B se usan en las correas.'} "
            "El peso sísmico y las cargas sobre cada muro (área tributaria) los calcula el ingeniero.</p>")


def _catalogo_co():
    return {r["id"]: r for r in csv.DictReader(open(RAIZ / "04_reglas" / "CO" / "REQUISITOS_CO.csv", encoding="utf-8"))}


def _detalle_chequeos(chs):
    """Resumen de un método: filas con hallazgo completas; las que pasan, contadas."""
    out = []
    malos = [c for c in chs if c["estado"] not in ("cumple_requisito", "cumple")]
    for c in malos[:12]:
        out.append(f"{_e(c.get('ambito', ''))}: valor {_n(c.get('valor'), 3)}, límite {_n(c.get('limite'), 3)} — "
                   f"{_e(ESTADO_TXT.get(c['estado'], c['estado']))}. {_e(c.get('detalle', ''))}")
    if len(malos) > 12:
        out.append(f"… y {len(malos) - 12} filas más con el mismo estado")
    buenos = len(chs) - len(malos)
    if buenos:
        ej = next(c for c in chs if c["estado"] in ("cumple_requisito", "cumple"))
        out.append(f"{buenos} de {len(chs)} sin hallazgo (p. ej. {_e(ej.get('ambito', ''))}: valor {_n(ej.get('valor'), 3)}, "
                   f"límite {_n(ej.get('limite'), 3)})")
    return "<br>".join(out)


def _regla_html(res):
    r = res["regla"]
    if r.get("estado") == "no_evaluable":
        return f"No evaluable: {_e(r.get('motivo', ''))}"
    det = r.get("detalle", {})
    if res["pais"] == "CO":
        lineas = [f"{k}: ΣL = {_n(v[0])} m de muros que cuentan; Lmin = Mo·Ap/t = {_n(v[1])} m ({len(v[2])} muros)"
                  for k, v in det.items()]
        cab = f"Aa = {_e(r.get('Aa'))}, Mo = {_e(r.get('Mo'))}. "
    else:
        lineas = [f"{k}: ΣL·t/Ap = {_n(v[0], 4)} frente a Z·U·S·N/56 = {_n(r.get('requerido'), 4)} ({len(v[1])} muros)"
                  for k, v in det.items()]
        cab = f"Zona {_e(r.get('zona'))}, S = {_e(r.get('S'))}. "
    advs = r.get("advertencias", [])
    adv = "".join(f"<br><b>Advertencia:</b> {_e(a)}" for a in advs[:3])
    if len(advs) > 3:
        adv += f"<br>… y {len(advs) - 3} advertencias más (sección 7)"
    return cab + "<br>".join(_e(x) for x in lineas) + adv + f"<br>Estado: <b>{_e(ESTADO_TXT.get(r['estado'], r['estado']))}</b>"


def _s5(res):
    chs = defaultdict(list)
    for c in res.get("chequeos", []):
        chs[c["metodo"]].append(c)
    filas = []
    if res["pais"] == "CO":
        cat = _catalogo_co()
        for q in res["requisitos"]:
            r = cat[q["id"]]
            met = r["chequeo"]
            if met == "regla_E364" and q["id"] == "M7":
                calc = _regla_html(res)
            elif met == "regla_E364":
                calc = (f"Lo resuelve la regla principal E.3.6.4 (detalle en M7): "
                        f"{_e(ESTADO_TXT.get(res['regla'].get('estado'), res['regla'].get('estado')))}")
            elif met and chs.get(met):
                calc = _detalle_chequeos(chs[met])
            elif r["categoria"] == "especificado":
                calc = "Justificado normativamente: es un mínimo que la obra debe cumplir; la app lo especifica, no lo mide en la planta."
            elif r["categoria"] == "dato":
                calc = f"Pregunta al propietario: {_e(r['pregunta'])}"
            elif r["categoria"] == "ingeniero":
                calc = "No lo comprueba la app."
            else:
                calc = "—"
            filas.append([f"<b>{_e(q['id'])}</b> {_e(r['tema'])}", _e(r["numeral"]) + "<br><small>" + _e(r["pasaje"]) + "</small>",
                          _e(r["texto"]), calc, f"<b>{_e(ESTADO_TXT.get(q['estado'], q['estado']))}</b>" +
                          (f"<br><small>{_e(q['motivo'])}</small>" if q["motivo"] else "")])
        return _tabla(["Requisito", "Numeral / pasaje", "Qué dice la norma", "Dato de la casa y cálculo", "Resultado"], filas, "crit")
    # Perú: regla principal + un renglón por método
    filas.append(["Densidad de muros (E.070 19.2b)", _pas_html("E070-2006#19.2b") if "E070-2006#19.2b" in PAS else "—",
                  _regla_html(res), f"<b>{_e(ESTADO_TXT.get(res['regla'].get('estado'), res['regla'].get('estado')))}</b>"])
    for met, cs in chs.items():
        pas = sorted({k for c in cs for k in _pids(c.get("pasajes"))})
        peor = Counter(c["estado"] for c in cs).most_common()
        filas.append([_e(cs[0].get("criterio", met)), "<br>".join(_pas_html(x) for x in pas), _detalle_chequeos(cs),
                      "<br>".join(f"{v} × {_e(ESTADO_TXT.get(k, k))}" for k, v in peor)])
    for x in res.get("no_evaluados", []):
        filas.append([_e(x["metodo"]), "—", "No evaluado: " + _e(x["motivo"]), "No evaluado"])
    return _tabla(["Criterio", "Pasajes", "Dato de la casa y cálculo", "Resultado"], filas, "crit")


def _s6(cor, sup_cub):
    if not cor:
        return "<p>No aplica: la cubierta es de losa.</p>"
    e = cor["entradas"]
    rot = "" if cor["verificacion"] == "verificado" else f"<p class='alerta'>SIN VERIFICAR: {_e(cor['motivo_verificacion'])}.</p>"
    filas = [["Luz (simplemente apoyada)", f"{_n(e['luz_m'])} m"], ["Separación (ancho tributario sobre la pendiente)", f"{_n(e['separacion_m'])} m"],
             ["Pendiente", f"{_n(e['pendiente_grados'], 1)}°"], ["Teja + accesorios", f"{_n(e['D_cubierta_kN_m2'], 3)} kN/m² (supuesto, fabricante)"],
             ["Viva de cubierta", f"{_n(e['Lr_kN_m2'], 2)} kN/m² en proyección horizontal"], ["Granizo", f"{_n(e['G_kN_m2'], 2)} kN/m²"],
             ["Cargas por metro de correa", ", ".join(f"{k} {_n(v, 3)} kN/m" for k, v in cor["cargas_kN_m"].items())]]
    el = cor["elegido"]
    if el:
        filas += [["Perfil elegido (el más liviano que pasa)", f"<b>Metaltub {_e(el['referencia'])} mm</b> ({_n(el['peso_kg_m'])} kg/m)"],
                  ["Combinación que manda", f"{_e(el['combinacion'])}" + (
                      f": componente normal qn = {_n(el['qn_kN_m'], 3)} kN/m y paralela qt = {_n(el['qt_kN_m'], 3)} kN/m"
                      if "qn_kN_m" in el else f": wu = {_n(el['wu_kN_m'], 3)} kN/m")],
                  ["Flexión", f"Mux = |qn| L²/8 = {_n(el['Mux_kNm'], 3)} kN·m; Muy = qt L²/8 = {_n(el['Muy_kNm'], 3)} kN·m; "
                              f"φMnx = {_n(el['phiMnx_kNm'], 3)}, φMny = {_n(el['phiMny_kNm'], 3)} kN·m ({_e(el['clase_x'])}); "
                              f"interacción {_n(el['interaccion'], 3)} ≤ 1"],
                  ["Cortante", f"Vu = |qn| L/2 = {_n(el['Vu_kN'], 3)} kN frente a φVn = {_n(el['phiVn_kN'], 2)} kN (almas); "
                              f"paralela {_n(el['Vuy_kN'], 3)} kN frente a {_n(el['phiVny_kN'], 2)} kN"],
                  ["Deflexión", f"5wL⁴/384EI por viva = {_n(el['deflexion_viva_mm'], 1)} mm ≤ L/{cor['deflexion']['limite_L_sobre']} = "
                                f"{_n(el['deflexion_limite_mm'], 1)} mm (total D + Lr: {_n(el['deflexion_total_mm'], 1)} mm)"]]
    else:
        filas.append(["Perfil", "<b>Ningún perfil del catálogo cumple</b>: reducir la luz o la separación, o lo define el ingeniero"])
    v = cor.get("viento")
    if v:
        d = v["detalle"]
        vp = v["pasajes"] + [correas.ACERO[cor["pais"]]["pasajes"][-1 if cor["pais"] == "CO" else 1]]
        sa = _sa(*vp)
        if cor["pais"] == "CO":
            txt = (f"región {d['region']} (V {d['V_B24_m_s']} m/s para B.2.4); área efectiva A = L·max(s, L/3) = "
                   f"{_n(d['A_m2'])} m²; zona {d['zona']}, pendiente {d['banda']}°: pnet10 = +{_n(d['pnet10_pos'], 3)} / "
                   f"{_n(d['pnet10_neg'], 3)} kN/m² (columna {d['V_B23_m_s']} m/s × ({d['V_B24_m_s']}/{d['V_B23_m_s']})² = "
                   f"{_n(d['factor_V24_V23'], 3)}); λ = {_n(d['lambda'], 3)} (exposición {d['exposicion']}, h {_n(d['h_media_m'])} m), "
                   f"Kzt {d['Kzt']:g}, I {d['I']:g}: p = +{_n(d['p_calc_pos'], 3)} / {_n(d['p_calc_neg'], 3)} kN/m²")
            if d["rige_minimo_0_40"]:
                txt += "; rige el mínimo de ±0,40 kN/m²"
        else:
            txt = (f"V = {_n(d['V_kmh'], 0)} km/h; Vh = V (h/10)^0,22 = {_n(d['Vh_kmh'], 1)} km/h (h {_n(d['h_media_m'])} m, "
                   f"mínimo 10 m); q = 0,005 Vh² = {_n(d['q_kN_m2'], 3)} kN/m²; C neto = +{_n(d['C_pos'], 2)} / "
                   f"{_n(d['C_neg'], 2)} (exterior ± interior {_n(d['C_interior'], 1)})")
        filas.append(["Viento: presión neta normal a la cubierta",
                      f"{txt}. <b>Diseño: +{_n(v['p_pos'], 3)} / {_n(v['p_neg'], 3)} kN/m²</b>{sa}<br><small>" +
                      "<br>".join(_pas_html(x) for x in vp) + "</small>"])
        if el and "combinaciones" in el:
            filas.append(["Combinaciones con viento (qn, qt en kN/m)", "; ".join(
                f"{_e(k)}: {_n(a, 3)}, {_n(b, 3)}" for k, (a, b) in el["combinaciones"].items()) + sa])
            filas.append(["Levantamiento (succión) por apoyo de la correa",
                          f"<b>{_n(el['levantamiento_apoyo_kN'], 3)} kN</b> hacia arriba con la combinación de succión: "
                          f"lo resisten la conexión a la cuchilla y el anclaje de la cuchilla{sa}"])
    probados = [[_e(x["referencia"]), _n(x["peso_kg_m"]), _n(x.get("interaccion"), 3), _n(x.get("corte"), 3),
                 _n(x.get("deflexion_viva_mm"), 1), "pasa" if x["cumple"] else _e(x["motivo"])] for x in cor["probados"][-8:]]
    pas = "<br>".join(_pas_html(k) for k in cor["pasajes"])
    return (rot + _tabla(["Dato", "Valor"], filas) + "<p>Perfiles probados (del más liviano al elegido, últimos 8):</p>" +
            _tabla(["Perfil", "kg/m", "Interacción", "Vu/φVn", "Δ viva mm", "Resultado"], probados) +
            f"<p><small>Pasajes: {pas}<br>Límite de deflexión: {_e(cor['deflexion']['pasaje'])} ({_e(cor['deflexion']['decision'])}).</small></p>")


def _s7(p, res, sup_av, sup_cub, cor, losa=None):
    items = [("Avalúo", s) for s in dict.fromkeys(sup_av)] + [("Cubierta y viento", s) for s in sup_cub]
    items += [("Losa de entrepiso", s) for s in (losa or {}).get("sup", [])]
    adv = [("Correas", a) for a in (cor or {}).get("advertencias", [])]
    extra = list((cor or {}).get("pasajes", {})) + list((losa or {}).get("pasajes", {}).values())
    pend = sorted(i for i in _citados(res, extra) if _est(i) != "aprobado")
    if pend:
        adv.append(("Pasajes", f"{len(pend)} pasajes citados sin aprobar: " + ", ".join(pend)))
    if res["pais"] == "CO":
        faltan = [q for q in res["requisitos"] if q["estado"] in ("falta_dato", "sin_liberar")]
        if faltan:
            adv.append(("Datos", "faltan datos o chequeos en " + ", ".join(q["id"] for q in faltan)))
    return ("<h3>Supuestos</h3>" + _tabla(["Origen", "Supuesto"], [[_e(a), _e(b)] for a, b in items]) +
            "<h3>Advertencias</h3>" + _tabla(["Origen", "Advertencia"], [[_e(a), _e(b)] for a, b in adv]))


def _s8(p, res, cor):
    items = []
    if res["pais"] == "CO":
        cat = _catalogo_co()
        items += [f"{q['id']} ({cat[q['id']]['numeral']}): {cat[q['id']]['texto']}" for q in res["requisitos"]
                  if q["estado"] in ("ingeniero", "deriva")]
    for x in res.get("no_evaluados", []):
        items.append(f"{x['metodo']}: {x['motivo']}")
    for k, v in flujo.FUERA_DEL_FLUJO.items():
        if res["pais"] == "PE" and k.startswith("pe_") or res["pais"] == "CO" and k.startswith("co_"):
            items.append(f"{k}: {v}")
    if cor:
        items += ["Anclaje de correas y teja para el levantamiento por viento (capítulo de correas) y la presión en las esquinas "
                  "(zona 3 en Colombia)",
                  "Conexiones de las correas a cuchillas o vigas de cierre", "Diseño de las cuchillas o vigas de cierre"]
    items.append("Firma de planos y memoria ante la autoridad (Ley 400 / Título E en Colombia; Ley 29090 en Perú)")
    return "<ul>" + "".join(f"<li>{_e(i)}</li>" for i in dict.fromkeys(items)) + "</ul>"


CSS = """body{font:10pt/1.4 system-ui,Segoe UI,Arial,sans-serif;color:#111;max-width:1100px;margin:auto;padding:16px}
h1{font-size:16pt;margin:0}h2{font-size:12.5pt;border-bottom:2px solid #333;margin-top:22px;page-break-after:avoid}
h3{font-size:11pt}table{border-collapse:collapse;width:100%;margin:6px 0;page-break-inside:auto}
th,td{border:1px solid #999;padding:3px 5px;vertical-align:top;text-align:left}th{background:#eee}
tr{page-break-inside:avoid}.crit td:nth-child(3){max-width:280px}code{font-size:8.5pt}small{color:#444}
.ok{color:#0a6b2c;font-weight:600}.pend{color:#a35a00;font-weight:600}.nota{color:#444;font-size:9pt}
.alerta{background:#fff3cd;border:1px solid #c90;padding:6px;font-weight:600}
.sello{border:2px solid #a00;color:#a00;padding:6px;font-weight:700;margin:8px 0}
.portada{page-break-after:always}.indice li{margin:2px 0}.indice .pg{float:right}.indice .t{background:#fff;padding-right:4px}
.indice li{border-bottom:1px dotted #999;line-height:1.1}.mk{font-size:1px;color:#fff}
figure{margin:10px 0;page-break-inside:avoid}figcaption{font-size:9pt;color:#333;margin-top:4px}figure svg{max-width:100%;height:auto}
.res td:first-child{width:32%;font-weight:600}
@page{size:letter;margin:20mm 15mm 18mm 15mm;
@top-left{content:"Memoria de cálculo · vivienda de mampostería confinada";font:8pt system-ui,Arial,sans-serif;color:#555}
@top-right{content:"BORRADOR · lo revisa y firma un ingeniero";font:8pt system-ui,Arial,sans-serif;color:#a00}
@bottom-right{content:"Página " counter(page) " de " counter(pages);font:8pt system-ui,Arial,sans-serif;color:#555}}
@media print{body{max-width:none;padding:0}h2{page-break-before:auto}}"""


ESTADOS = {"con_hallazgos": "Con hallazgos: hay requisitos que no se cumplen en lo revisado",
           "sin_hallazgos_en_lo_automatico": "Sin hallazgos en lo que la app revisa sola (falta lo que revisa el ingeniero)",
           "sin_hallazgos_en_lo_revisado": "Sin hallazgos en lo revisado (pre-chequeo: nunca equivale a «cumple»)",
           "verificacion_incompleta": "Verificación incompleta: faltan datos o chequeos",
           "requiere_ingeniero": "Requiere ingeniero", "no_concluyente": "No concluyente: falta un dato para decidir",
           "no_evaluable": "No evaluable con los datos dados"}


def _resumen(p, res, cor, losa, totales, sismo=None, viento=None):
    """Primera página: lo esencial en una tabla, para el propietario y para el revisor."""
    u = p.get("ubicacion") or {}
    norma = "NSR-10 Título E (Colombia)" if p["pais"] == "CO" else "E.070-2006 y E.030 (Perú, pre-chequeo)"
    cuenta = defaultdict(int)
    for q in res.get("requisitos") or []:
        cuenta[q.get("estado", "?")] += 1
    reg = res.get("regla") or {}
    el = (cor or {}).get("elegido")
    filas = [["Ubicación", ", ".join(str(v) for v in u.values()) or "—"], ["Norma", norma],
             ["Pisos y área", f"{p['pisos']} piso(s); " + "; ".join(f"piso {n}: {_n(t['area_m2'])} m²" for n, t in sorted(totales.items()))],
             ["Resultado de la revisión", ESTADOS.get(res.get("estado_global"), res.get("estado_global", "—"))],
             ["Regla principal (muros por dirección)", str(reg.get("estado", "—")).replace("_", " ") + " — ver figuras 1 y 2 del capítulo 5"]]
    if cuenta:
        filas.append(["Requisitos por estado", ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in sorted(cuenta.items()))])
    if cor:
        filas.append(["Correas de cubierta", (f"{el['referencia']} a {_n(cor['entradas']['separacion_m'])} m, luz {_n(cor['entradas']['luz_m'])} m "
                                             f"({'verificado' if cor['verificacion'] == 'verificado' else 'sin verificar'}); el mismo perfil en planos y 3D")
                      if el else "Ningún perfil del catálogo cumple: lo define el ingeniero"])
    if losa and losa.get("tipo") not in (None, "—"):
        nom = {"placafacil": "PlacaFácil (la misma en planos, 3D y cantidades)", "aligerada": "aligerada", "maciza": "maciza"}
        filas.append(["Losa de entrepiso", nom.get(losa["tipo"], str(losa["tipo"])) + (f", luz {_n(losa['luz'])} m" if losa.get("luz") else "")])
    if sismo:
        filas.append(["Análisis sísmico aproximado", sismo])
    if viento:
        filas.append(["Viento sobre la casa", viento])
    filas.append(["Lo que sigue", "Un ingeniero revisa esta memoria y los planos, completa lo marcado «lo define el ingeniero» y firma."])
    return _tabla(["Concepto", "Valor"], filas, "res")


def _fx(v):
    """Coordenada del motor: número o fracción en texto («3/2»)."""
    from fractions import Fraction
    return float(Fraction(str(v)))


def _fig_muros(res, fig):
    """Figura: planta de cada piso con los muros que cuentan para la regla principal (verde) y los que no (gris)."""
    ms = res.get("muros_regla") or []
    if not ms:
        return ""
    xs = [_fx(m[k]) for m in ms for k in ("x0", "x1")]
    ys = [_fx(m[k]) for m in ms for k in ("y0", "y1")]
    x0, y0 = min(xs), min(ys)
    pisos = sorted({int(m["piso"]) for m in ms})
    W, pad = 280, 26
    s = W / max(max(xs) - x0, max(ys) - y0, 1)
    H = (max(ys) - y0) * s
    g = []
    for i, n in enumerate(pisos):
        ox, oy = pad + i * (W + 2 * pad), 30
        g.append(f"<text x='{ox}' y='18' font-size='13' font-weight='700'>Piso {n}</text>")
        for m in (m for m in ms if int(m["piso"]) == n):
            c, w, d = ("#0a6b2c", 5, "") if m["cuenta"] else ("#aaa", 2.5, " stroke-dasharray='5 3'")
            g.append(f"<line x1='{ox + (_fx(m['x0']) - x0) * s:.1f}' y1='{oy + (_fx(m['y0']) - y0) * s:.1f}' "
                     f"x2='{ox + (_fx(m['x1']) - x0) * s:.1f}' y2='{oy + (_fx(m['y1']) - y0) * s:.1f}' stroke='{c}' "
                     f"stroke-width='{w}'{d} stroke-linecap='round'><title>{_e(m['id'])}: "
                     f"{'cuenta' if m['cuenta'] else _e(m.get('motivo') or 'no cuenta')}</title></line>")
    ancho, alto = len(pisos) * (W + 2 * pad), H + 70
    g.append(f"<line x1='{pad}' y1='{alto - 18}' x2='{pad + 30}' y2='{alto - 18}' stroke='#0a6b2c' stroke-width='5'/>"
             f"<text x='{pad + 38}' y='{alto - 14}' font-size='12'>cuenta para la regla</text>"
             f"<line x1='{pad + 200}' y1='{alto - 18}' x2='{pad + 230}' y2='{alto - 18}' stroke='#aaa' stroke-width='2.5' stroke-dasharray='5 3'/>"
             f"<text x='{pad + 238}' y='{alto - 14}' font-size='12'>no cuenta (motivo en la tabla del capítulo)</text>")
    return (f"<figure><svg viewBox='0 0 {ancho:.0f} {alto:.0f}' width='{ancho:.0f}' xmlns='http://www.w3.org/2000/svg'>{''.join(g)}</svg>"
            f"<figcaption><b>Figura {next(fig)}.</b> Muros que cuentan para la regla principal, por piso (planta a ejes, sin escala). "
            "Un muro no cuenta si no está confinado, es corto o no continúa; el motivo de cada uno está en la tabla de este capítulo.</figcaption></figure>")


def _fig_regla(res, fig):
    """Figura: lo que hay contra lo que pide la regla, por piso y dirección (CO: metros de muro; PE: densidad)."""
    reg = res.get("regla") or {}
    det = reg.get("detalle") or {}
    co = res["pais"] == "CO"
    items = []
    for k, v in sorted(det.items()):
        if co and len(v) >= 2:
            items.append((k.replace("nivel", "Piso ").replace("X", " · X").replace("Y", " · Y"), float(v[0]), float(v[1])))
        elif not co and reg.get("requerido") is not None:
            items.append((k.replace("piso", "Piso ").replace("X", " · X").replace("Y", " · Y"), float(v[0]), float(reg["requerido"])))
    if not items:
        return ""
    top = max(max(a, b) for _, a, b in items) * 1.15
    W, x0, fila = 420, 110, 34
    g = []
    for i, (lab, tiene, pide) in enumerate(items):
        y = 10 + i * fila
        ok = tiene >= pide
        fmt = (lambda v: f"{_n(v)} m") if co else (lambda v: _n(v, 4))
        g += [f"<text x='{x0 - 8}' y='{y + 16}' font-size='12' text-anchor='end'>{_e(lab)}</text>",
              f"<rect x='{x0}' y='{y + 4}' width='{W * tiene / top:.1f}' height='16' fill='{'#4c9a6a' if ok else '#c0392b'}'/>",
              f"<line x1='{x0 + W * pide / top:.1f}' y1='{y}' x2='{x0 + W * pide / top:.1f}' y2='{y + 24}' stroke='#000' stroke-width='2.5'/>",
              f"<text x='{x0 + W * max(tiene, pide) / top + 6:.1f}' y='{y + 16}' font-size='11'>tiene {fmt(tiene)} · pide {fmt(pide)}</text>"]
    alto = 20 + len(items) * fila
    que = "longitud de muro que cuenta (m) contra la mínima de E.3.6.4" if co else \
        "densidad de muros (Σ L t / Ap) contra la mínima de E.070 19.2 b)"
    return (f"<figure><svg viewBox='0 0 {x0 + W + 170} {alto}' width='{x0 + W + 170}' xmlns='http://www.w3.org/2000/svg'>{''.join(g)}</svg>"
            f"<figcaption><b>Figura {next(fig)}.</b> Por piso y dirección: barra = lo que tiene la casa ({que}); raya negra = "
            "lo que pide la norma. Verde: alcanza; rojo: falta.</figcaption></figure>")


def _fig_correa(cor, fig):
    """Figura: esquema de la correa (simplemente apoyada), su carga mayorada y su diagrama de momento."""
    el = (cor or {}).get("elegido")
    if not el:
        return ""
    L, wu, Mu, Vu = cor["entradas"]["luz_m"], el["wu_kN_m"], el["Mux_kNm"], el["Vu_kN"]
    a, b, yv = 60, 540, 90
    flechas = "".join(f"<line x1='{x}' y1='42' x2='{x}' y2='{yv - 6}' stroke='#a00' stroke-width='1.5' marker-end='url(#fl)'/>"
                      for x in range(a, b + 1, 40))
    apoyo = lambda x: f"<path d='M{x} {yv} l-10 16 h20 z' fill='#fff' stroke='#000' stroke-width='1.5'/>"
    svg = (f"<svg viewBox='0 0 600 260' width='600' xmlns='http://www.w3.org/2000/svg'><defs><marker id='fl' markerWidth='8' "
           "markerHeight='8' refX='7' refY='4' orient='auto'><path d='M0 0 L7 4 L0 8 z' fill='#a00'/></marker></defs>"
           f"<line x1='{a}' y1='42' x2='{b}' y2='42' stroke='#a00' stroke-width='1.5'/>{flechas}"
           f"<text x='300' y='30' font-size='12' text-anchor='middle'>wu = {_n(wu, 3)} kN/m (combinación {_e(el['combinacion'])})</text>"
           f"<line x1='{a}' y1='{yv}' x2='{b}' y2='{yv}' stroke='#000' stroke-width='4'/>{apoyo(a)}{apoyo(b)}"
           f"<line x1='{a}' y1='134' x2='{b}' y2='134' stroke='#555'/><text x='300' y='148' font-size='12' text-anchor='middle'>L = {_n(L)} m</text>"
           f"<text x='{a}' y='122' font-size='11' text-anchor='start'>R = {_n(Vu, 2)} kN</text>"
           f"<text x='{b}' y='122' font-size='11' text-anchor='end'>R = {_n(Vu, 2)} kN</text>"
           f"<line x1='{a}' y1='165' x2='{b}' y2='165' stroke='#000'/><path d='M{a} 165 Q300 295 {b} 165' fill='#dfe8f3' stroke='#1f4e8c' stroke-width='2'/>"
           f"<text x='300' y='250' font-size='12' text-anchor='middle'>Mu = wu L² / 8 = {_n(Mu, 3)} kN·m</text></svg>")
    return (f"<figure>{svg}<figcaption><b>Figura {next(fig)}.</b> Correa {_e(el['referencia'])} simplemente apoyada sobre dos "
            "cuchillas o vigas de cierre: carga mayorada que gobierna, reacciones y diagrama de momento (flexión respecto al eje fuerte; "
            "la componente paralela a la cubierta se revisa aparte en la tabla).</figcaption></figure>")


def _uso_color(u):
    return "#c9cfd4" if u is None else "#d00000" if u > 1 else "#e0a526" if u > 0.75 else "#2f8a55"


def _fig_sismo(v, fig):
    """Figura: planta de cada piso y dirección con los paños confinados coloreados por Vu/φVn; centro de masas y de rigidez."""
    ps, nc = v["panos"], v.get("no_cuentan", [])
    xs = [q[k] for q in ps + nc for k in ("x0", "x1")]
    ys = [q[k] for q in ps + nc for k in ("y0", "y1")]
    x0, y0 = min(xs), min(ys)
    W, pad = 200, 24
    s = W / max(max(xs) - x0, max(ys) - y0, 1)
    H = (max(ys) - y0) * s
    g, celdas = [], [(P, d) for P in v["pisos"] for d in "XY"]
    for i, (P, d) in enumerate(celdas):
        ox, oy = pad + i * (W * (max(xs) - x0) / max(max(xs) - x0, max(ys) - y0, 1) + 2 * pad + 20), 30
        g.append(f"<text x='{ox}' y='18' font-size='12' font-weight='700'>Piso {P['piso']} · dirección {d}</text>")
        for q in (q for q in nc if q["piso"] == P["piso"]):           # da rigidez, no resistencia (decisión de Sergio, 4-dic)
            g.append(f"<line x1='{ox + (q['x0'] - x0) * s:.1f}' y1='{oy + (q['y0'] - y0) * s:.1f}' x2='{ox + (q['x1'] - x0) * s:.1f}' "
                     f"y2='{oy + (q['y1'] - y0) * s:.1f}' stroke='#7c858d' stroke-width='3' stroke-dasharray='4 3'>"
                     f"<title>{_e(q['muro'])}: no cuenta ({_e(q['motivo'])}); solo rigidez</title></line>")
        for q in (q for q in ps if q["piso"] == P["piso"]):
            u = q["uso"].get(d, {}).get("uso")
            g.append(f"<line x1='{ox + (q['x0'] - x0) * s:.1f}' y1='{oy + (q['y0'] - y0) * s:.1f}' x2='{ox + (q['x1'] - x0) * s:.1f}' "
                     f"y2='{oy + (q['y1'] - y0) * s:.1f}' stroke='{_uso_color(u)}' stroke-width='{5 if u is not None else 3}'>"
                     f"<title>{_e(q['muro'])}: {'no trabaja en ' + d if u is None else f'demanda/resistencia = {_n(u)}'}</title></line>")
        for c, col in ((P["cm"], "#1d2733"), (P["cr"], "#d00000")):
            g.append(f"<circle cx='{ox + (c[0] - x0) * s:.1f}' cy='{oy + (c[1] - y0) * s:.1f}' r='4.5' fill='{col}'/>")
    ancho = pad + len(celdas) * (W * (max(xs) - x0) / max(max(xs) - x0, max(ys) - y0, 1) + 2 * pad + 20)
    alto, ancho = H + 64, max(ancho, pad + 4 * 150 + 60)
    ley = [("#2f8a55", "hasta 75 %"), ("#e0a526", "75–100 %"), ("#d00000", "más de 100 %"), ("#c9cfd4", "no trabaja en esa dirección")]
    ley += [("#7c858d", "no cuenta: solo rigidez")] if nc else []
    ancho = max(ancho, pad + len(ley) * 150 + 60)
    for j, (c, t) in enumerate(ley):
        trazo = "3' stroke-dasharray='4 3" if j == 4 else "5"
        g.append(f"<line x1='{pad + j * 150}' y1='{alto - 14}' x2='{pad + j * 150 + 24}' y2='{alto - 14}' stroke='{c}' stroke-width='{trazo}'/>"
                 f"<text x='{pad + j * 150 + 30}' y='{alto - 10}' font-size='11'>{t}</text>")
    return (f"<figure><svg viewBox='0 0 {ancho:.0f} {alto:.0f}' width='{ancho:.0f}' xmlns='http://www.w3.org/2000/svg'>{''.join(g)}</svg>"
            f"<figcaption><b>Figura {next(fig)}.</b> Cuánto trabaja cada paño confinado con el sismo de diseño ({'Ve/Vm' if v.get('pais') == 'PE' else 'Vu/φVn'}), por piso y "
            "dirección (planta a ejes, sin escala). Punto negro: centro de masas supuesto; punto rojo: centro de rigidez calculado con "
            "todos los muros." + (" Gris a trazos: muros que no cuentan (sin confinar o sin apoyo): dan rigidez, pero su resistencia "
            "no se suma." if nc else "") + "</figcaption></figure>")


def _fig_espectro(est, fig):
    """Figura: espectro elástico de aceleraciones (en g contra T) con el de diseño (÷R) y el punto de la casa. CO: NSR-10
    A.2.6 (ec. A.2.6-3 y A.2.6-5, meseta hasta TC, TL = 2,4·Fv), las mismas cifras de sismo_co; PE: Z·U·C·S de la
    E.030 (C = 2,5 hasta TP, 2,5·TP/T hasta TL, 2,5·TP·TL/T²) con TP y TL de la Tabla N° 5."""
    import metodos as MET
    S, SP = est["sismo"], est["sismo_param"]
    if est.get("pais") == "PE":
        TP, TL = map(float, MET.TP_TL[SP["suelo"]])
        k = SP["Z"] * SP["U"] * SP["S"]
        Sa = lambda T: k * 2.5 * (1 if T <= TP else TP / T if T < TL else TP * TL / T ** 2)
        marcas, nom = [("TP", TP), ("TL", TL)], "Z·U·C·S"
        cita = "E.030-2026: factor C y Tabla N° 5 (TP y TL del suelo " + str(SP["suelo"]) + ")"
    else:
        Aa, Av, Fa, Fv, I = SP["Aa"], SP["Av"], SP["Fa"], SP["Fv"], SP["I"]
        TC, TL = S["TC"], 2.4 * Fv
        Sa = lambda T: 2.5 * Aa * Fa * I if T <= TC else (1.2 * Av * Fv * I / T if T <= TL else 1.2 * Av * Fv * TL * I / T ** 2)
        marcas, nom = [("TC", TC), ("TL", TL)], "Sa"
        cita = "NSR-10 A.2.6.1, ec. A.2.6-3 a A.2.6-5 (meseta desde T = 0, la que usa la fuerza horizontal equivalente)"
    R, T0 = S["R"], S["T"]
    Tmax = min(max(4.0, marcas[-1][1] * 1.15), 6.0)
    x0, x1, y0, y1 = 60, 580, 250, 30
    top = Sa(0)
    X = lambda T: x0 + (x1 - x0) * T / Tmax
    Y = lambda v: y0 - (y0 - y1) * v / (top * 1.15)
    ts = [Tmax * i / 300 for i in range(301)]
    curva = lambda f: " ".join(f"{X(t):.1f},{Y(f(t)):.1f}" for t in ts)
    ejes = (f"<line x1='{x0}' y1='{y0}' x2='{x1}' y2='{y0}' stroke='#000'/><line x1='{x0}' y1='{y0}' x2='{x0}' y2='{y1 - 10}' stroke='#000'/>"
            + "".join(f"<line x1='{X(t):.1f}' y1='{y0}' x2='{X(t):.1f}' y2='{y0 + 4}' stroke='#000'/><text x='{X(t):.1f}' y='{y0 + 16}' "
                      f"font-size='10' text-anchor='middle'>{_n(t, 1)}</text>" for t in [i * 0.5 for i in range(int(Tmax / 0.5) + 1)])
            + "".join(f"<line x1='{x0 - 4}' y1='{Y(v):.1f}' x2='{x0}' y2='{Y(v):.1f}' stroke='#000'/><text x='{x0 - 6}' y='{Y(v) + 3:.1f}' "
                      f"font-size='10' text-anchor='end'>{_n(v, 2)}</text>" for v in [top * i / 4 for i in range(5)])
            + f"<text x='{(x0 + x1) / 2}' y='{y0 + 34}' font-size='11' text-anchor='middle'>Período T (s)</text>"
            f"<text x='16' y='{(y0 + y1) / 2}' font-size='11' text-anchor='middle' transform='rotate(-90 16 {(y0 + y1) / 2})'>{nom} (g)</text>")
    mk = "".join(f"<line x1='{X(t):.1f}' y1='{y1}' x2='{X(t):.1f}' y2='{y0}' stroke='#999' stroke-dasharray='3 3'/>"
                 f"<text x='{X(t) + 3:.1f}' y='{y1 + 10}' font-size='10' fill='#555'>{n} = {_n(t, 2)} s</text>" for n, t in marcas if t <= Tmax)
    pt = (f"<circle cx='{X(T0):.1f}' cy='{Y(Sa(T0)):.1f}' r='5' fill='#c0392b'/>"
          f"<text x='{X(T0) + 8:.1f}' y='{Y(Sa(T0)) - 8:.1f}' font-size='11' fill='#c0392b'>casa: T = {_n(T0, 3)} s, {nom} = {_n(Sa(T0), 3)}</text>"
          f"<circle cx='{X(T0):.1f}' cy='{Y(Sa(T0) / R):.1f}' r='4' fill='#1f4e8c'/>"
          f"<text x='{X(T0) + 8:.1f}' y='{Y(Sa(T0) / R) - 6:.1f}' font-size='11' fill='#1f4e8c'>{nom}/R = {_n(Sa(T0) / R, 3)}</text>")
    svg = (f"<svg viewBox='0 0 600 300' width='600' xmlns='http://www.w3.org/2000/svg'>{ejes}{mk}"
           f"<polyline points='{curva(Sa)}' fill='none' stroke='#c0392b' stroke-width='2'/>"
           f"<polyline points='{curva(lambda t: Sa(t) / R)}' fill='none' stroke='#1f4e8c' stroke-width='2' stroke-dasharray='6 4'/>{pt}"
           f"<text x='{x1}' y='{Y(top) - 6:.1f}' font-size='10' text-anchor='end' fill='#c0392b'>elástico</text>"
           f"<text x='{x1}' y='{Y(top / R) - 6:.1f}' font-size='10' text-anchor='end' fill='#1f4e8c'>reducido ({nom}/R, R = {_n(R)})</text></svg>")
    return (f"<figure>{svg}<figcaption><b>Figura {next(fig)}.</b> Espectro de aceleraciones del sitio: elástico (línea llena) y "
            f"reducido por R (discontinua), con el punto de la casa en su período fundamental aproximado. {_e(cita)}.</figcaption></figure>")


def _s_sismo(p, fig):
    """Capítulo informativo (solo Colombia): fuerza horizontal equivalente del Título A, reparto por rigidez y cortante por
    paño de D.10.7-18 (app/analisis_sismico.py, el mismo de la tarjeta de Resultados y del 3D). No cambia el estado (D4).
    Devuelve (html, resumen de una línea o None)."""
    import analisis_sismico as A                      # import aquí: analisis_sismico importa este módulo
    try:
        est, _ = A.analizar(p)
    except ValueError as ex:
        return (f"<p class='alerta'>No se pudo hacer el análisis sísmico aproximado: {_e(ex)}.</p>", None)
    if est["pais"] == "PE":
        return _s_sismo_pe(A, est, fig)
    S, SP, F, v = est["sismo"], est["sismo_param"], est["sismo_fuente"], A.vista3d(est)
    h = ("<p class='alerta'>Capítulo informativo para el ingeniero. Una casa del Título E se revisa por el método empírico "
         "(E.3.6.4, capítulo 5): este cálculo no decide el cumplimiento ni cambia el resultado de la revisión (decisión D4). "
         "Sirve para ver dónde conviene reforzar.</p>"
         "<p>Método: fuerza horizontal equivalente del Título A; E = Fs/R (A.3.1.1); reparto entre paños confinados por rigidez "
         "(voladizos de la altura libre, diafragma rígido, excentricidad accidental ±0,05·B); resistencia de cada paño por "
         "D.10.7-18 con φ = 0,50 y Pu = 0,9D − PE (combinación B.2.4-7, PE = axial por volteo, cota superior).</p>")
    filas = [["Aa / Av", f"{_n(SP['Aa'])} / {_n(SP['Av'])}", "fila del Apéndice A-4 (TAB-CO-A4)"],
             ["Perfil de suelo", f"{A.PERFIL} (SUPUESTO, sin estudio de suelos)", _pas_html("NSR10-TituloA#A.2.4.1-A.2.4.2")],
             ["Fa / Fv", f"{_n(SP['Fa'])} / {_n(SP['Fv'])}", _pas_html(F["Fa"]) + " " + _pas_html(F["Fv"])],
             ["I (grupo I)", _n(SP["I"]), _pas_html(F["I"])],
             ["Ta = Ct·h^α", f"{_n(S['T'], 3)} s (TC = {_n(S['TC'], 3)} s)", _pas_html(F["Ta"])],
             ["Sa", _n(S["Sa"], 3), _pas_html(F["Sa"])],
             ["W (peso sísmico)", f"{_n(S['W'], 1)} kN", "avalúo del capítulo 4"],
             ["Vs = Sa·W", f"{_n(S['Vs'], 1)} kN", _pas_html(F["Vs"])],
             ["R = φa·φp·φr·R0", f"{_n(S['R'])} (R0 = 2,0; φp por la torsión calculada)", _pas_html(F["R"]) + " " + _pas_html(F["phi_p"])]]
    h += "<h3>Parámetros</h3>" + _tabla(["Parámetro", "Valor", "Fuente"], filas)
    h += "<h3>Espectro de respuesta</h3>" + _fig_espectro(est, fig)
    h += "<h3>Fuerzas por nivel</h3>" + _tabla(["Nivel", "h (m)", "W (kN)", "Fs (kN)", "E = Fs/R (kN)"],
                                               [[f["nivel"], _n(f["h"]), _n(f["W"], 1), _n(f["Fs"], 1), _n(f["E"], 1)] for f in S["fuerzas"]])
    h += "<p class='nota'>Fuente de la distribución: " + _pas_html(F["Fx"]) + "; de E = Fs/R: " + _pas_html("NSR10-TituloA#A.3.1.1") + ".</p>"
    pis = {P["piso"]: P for P in est["pisos"]}
    rf = []
    for r in est["resultado"]:
        P = pis[r["piso"]]
        rf.append([f"Piso {r['piso']} · {r['dir']}", _n(r["demanda_kN"], 1), _n(r["capacidad_kN"], 1),
                   f"<b style='color:{_uso_color(1 / r['relacion'] if r['relacion'] else None)}'>{round(100 * r['relacion'])} %</b>",
                   _e(r["muro"] or "—"), _n(r["delta"]), _e(r["torsion"] or "—"), _n(r["excentricidad_m"])])
    h += "<h3>Resultado por piso y dirección</h3>" + _tabla(
        ["Piso · dirección", "Cortante de diseño (kN)", "Cortante que agota el primer paño (kN)", "Resiste", "Paño que gobierna",
         "Δmáx/Δprom", "Irregularidad torsional", "Excentricidad CM–CR (m)"], rf)
    h += _fig_sismo(v, fig)
    ex = sorted(((q, d, u) for q in v["panos"] for d, u in q["uso"].items() if u["uso"] > 0.75), key=lambda x: -x[2]["uso"])
    if ex:
        h += "<h3>Paños más exigidos (más de 75 %)</h3>" + _tabla(
            ["Paño", "Piso", "Dirección", "Vu (kN)", "φVn (kN)", "Vu/φVn"],
            [[_e(q["muro"]), q["piso"], d, _n(u["Vu_kN"], 1), _n(u["phiVn_kN"], 1), f"<b style='color:{_uso_color(u['uso'])}'>{_n(u['uso'])}</b>"]
             for q, d, u in ex[:20]])
        if len(ex) > 20:
            h += f"<p class='nota'>Y {len(ex) - 20} {'paño' if len(ex) == 21 else 'paños'} más sobre 75 %.</p>"
    h += ("<h3>Validez y supuestos</h3><ul>"
          f"<li>f'm = {_n(est['fm_MPa'])} MPa SUPUESTO: no sale de ninguna tabla aprobada; lo da el ensayo de la mampostería.</li>"
          f"<li>{_e(S['nota'])}</li>"
          "<li>Centro de masas supuesto al centro del rectángulo de muros de cada piso; cargas del avalúo del capítulo 4 repartidas por longitud de muro.</li>"
          "<li>PE = M·A·c/I supone acople total de los muros por losa y vigas (cota superior de la axial).</li>"
          "<li>Comparado con modelos de elementos finitos de cáscara (03_diseno/estructural_3d/validacion_fem/INFORME.md): en 1 piso el "
          "reparto por muro es fiable; subestima machones cortos junto a esquinas (−7 a −14 %); en 2 pisos el reparto por paño solo "
          "orienta (−24 a +40 %) y el Δmáx/Δprom sí se confirma.</li>"
          "<li>Pasajes de los Títulos A, B y D: " + " ".join(_pas_html(i) for i in ("NSR10-TituloA#A.4.4", "NSR10-TituloB#B.2.4.2",
                                                                                      "NSR10-TituloD#D.10.2.1", "NSR10-TituloD#D.10.7.7")) + "</li></ul>")
    peor = min(est["resultado"], key=lambda r: r["relacion"])
    res1 = (f"informativo: el punto más débil es el piso {peor['piso']} en {peor['dir']} (resiste ≈ {round(100 * peor['relacion'])} % "
            f"del sismo de diseño, f'm supuesto) — capítulo 6")
    return h, res1



def _fuentes_pe(txt):
    """PE_FUENTE trae varias fuentes por cifra («a, b» o «tabla + texto»): pasaje con estado, el resto como texto."""
    return " ".join(_pas_html(t) if "#" in t and " " not in t else _e(t) for t in txt.split(", "))


def _s_sismo_pe(A, est, fig):
    """Capítulo informativo de Perú: cortante basal de la E.030-2026 con R = 3 (E.070 22 a), reparto por rigidez y Vm de
    E.070 26.3 por muro; 26.4 global y 26.2 con el sismo moderado. El mismo cálculo de la tarjeta y del 3D. No cambia
    el estado (pre-chequeo; D4)."""
    S, SP, F, v = est["sismo"], est["sismo_param"], est["sismo_fuente"], A.vista3d(est)
    supuesta = est["unidad"] == A.UNIDAD_PE
    h = ("<p class='alerta'>Capítulo informativo para el ingeniero. En el Perú la E.070 no tiene vía empírica (art. 2.3): "
         "este cálculo es un pre-chequeo, no decide el cumplimiento ni cambia el resultado de la revisión. Sirve para ver "
         "dónde conviene reforzar.</p>"
         "<p>Método: cortante basal de la E.030-2026 (V = Z·U·C·S/R·P) con R = 3 para el sismo severo (E.070 22 a) y "
         "fuerzas por nivel del art. 35; reparto entre muros confinados por rigidez (voladizos de la altura libre, "
         "diafragma rígido, excentricidad accidental ±0,05·B); resistencia de cada muro Vm = 0,5·v'm·α·t·L + 0,23·Pg "
         "(26.3, α = 1/3, Pg = CM + 25 % CV). Por piso y dirección se compara la suma de Vm con el cortante del sismo "
         "severo (26.4); un muro se agrietaría con el sismo moderado si su parte (la mitad del severo) pasa de 0,55·Vm (26.2).</p>")
    filas = [["Zona / Z", f"{SP['zona']} / {_n(SP['Z'])}", _fuentes_pe(F["Z"])],
             ["Suelo / S", f"{_e(SP['suelo'])} / {_n(SP['S'])}", _fuentes_pe(F["S"])],
             ["U (vivienda, categoría C)", _n(SP["U"]), _pas_html("E030-2026#Tabla7")],
             ["T = hn/60 · C", f"{_n(S['T'], 3)} s · {_n(S['C'])}", _fuentes_pe(F["C"])],
             ["R", f"{_n(S['R'])} (sismo severo, sin reducir por irregularidad)", _fuentes_pe(F["R"])],
             ["P (peso sísmico)", f"{_n(S['W'], 1)} kN (CM + 25 % CV)", _fuentes_pe(F["P"])],
             ["V = Z·U·C·S/R·P", f"{_n(S['Vs'], 1)} kN", _fuentes_pe(F["V"])],
             ["Unidad / v'm", f"{_e(est['unidad'])} / {_n(est['vm_MPa'])} MPa" + (" (SUPUESTO)" if supuesta else ""),
              _fuentes_pe(F["vm"])]]
    h += "<h3>Parámetros</h3>" + _tabla(["Parámetro", "Valor", "Fuente"], filas)
    h += "<h3>Espectro de respuesta</h3>" + _fig_espectro(est, fig)
    h += "<h3>Fuerzas por nivel</h3>" + _tabla(["Nivel", "h (m)", "P (kN)", "Fi (kN)"],
                                               [[f["nivel"], _n(f["h"]), _n(f["W"], 1), _n(f["E"], 1)] for f in S["fuerzas"]])
    h += "<p class='nota'>Fuente de la distribución: " + _fuentes_pe(F["Fi"]) + ".</p>"
    rf = []
    for r in est["resultado"]:
        rf.append([f"Piso {r['piso']} · {r['dir']}", _n(r["demanda_kN"], 1), _n(r["capacidad_kN"], 1),
                   f"<b style='color:{_uso_color(1 / r['relacion'] if r['relacion'] else None)}'>{round(100 * r['relacion'])} %</b>",
                   _e(r["muro"] or "—"), _e(", ".join(r.get("fisuran") or []) or "ninguno"), _n(r["delta"]),
                   "≥ 1,2: revisar" if r["torsion"] else "—", _n(r["excentricidad_m"])])
    h += "<h3>Resultado por piso y dirección</h3>" + _tabla(
        ["Piso · dirección", "Cortante del sismo severo VE (kN)", "Suma de Vm (kN)", "Resiste", "Muro más exigido",
         "Se agrietarían con el sismo moderado (26.2)", "Δmáx/Δprom", "Giro", "Excentricidad CM–CR (m)"], rf)
    h += "<p class='nota'>Fuentes: " + _fuentes_pe(F["global"]) + " (suma de Vm), " + _fuentes_pe(F["fisura"]) + \
         " (agrietamiento), " + _fuentes_pe(F["Vm"]) + " (Vm). Los muros inclinados suman Vm·cos²θ.</p>"
    h += _fig_sismo(v, fig)
    ex = sorted(((q, d, u) for q in v["panos"] for d, u in q["uso"].items() if u["uso"] > 0.75), key=lambda x: -x[2]["uso"])
    if ex:
        h += "<h3>Muros más exigidos (más de 75 %)</h3>" + _tabla(
            ["Muro", "Piso", "Dirección", "Ve sismo severo (kN)", "Vm (kN)", "Ve/Vm"],
            [[_e(q["muro"]), q["piso"], d, _n(u["Vu_kN"], 1), _n(u["phiVn_kN"], 1), f"<b style='color:{_uso_color(u['uso'])}'>{_n(u['uso'])}</b>"]
             for q, d, u in ex[:20]])
        if len(ex) > 20:
            h += f"<p class='nota'>Y {len(ex) - 20} {'muro' if len(ex) == 21 else 'muros'} más sobre 75 %.</p>"
    h += "<h3>Validez y supuestos</h3><ul>"
    if supuesta:
        h += (f"<li>Unidad {_e(est['unidad'])} (v'm = {_n(est['vm_MPa'])} MPa) SUPUESTA: es la más baja de la Tabla 9 para "
              "arcilla; con el ladrillo real (o el ensayo) cambia la resistencia.</li>")
    h += "".join(f"<li>{_e(a)}</li>" for a in est.get("advertencias") or [])
    h += (f"<li>{_e(est['sismo_nota'])}</li>"
          "<li>El giro (Δmáx/Δprom) se muestra con el umbral 1,2, pero R no se reduce por irregularidad: la Tabla N° 12 de "
          "la E.030 no está transcrita en el corpus. Lo revisa el ingeniero.</li>"
          "<li>Centro de masas supuesto al centro del rectángulo de muros de cada piso; cargas del avalúo del capítulo 4 "
          "(E.020) repartidas por longitud de muro.</li>"
          "<li>Comparado con modelos de elementos finitos de cáscara (03_diseno/estructural_3d/validacion_fem/INFORME.md): en "
          "1 piso el reparto por muro es fiable; subestima machones cortos junto a esquinas (−7 a −14 %); en 2 pisos el "
          "reparto por muro solo orienta (−24 a +40 %) y el Δmáx/Δprom sí se confirma.</li></ul>")
    peor = min(est["resultado"], key=lambda r: r["relacion"])
    fis = sorted({m for r in est["resultado"] for m in (r.get("fisuran") or [])})
    res1 = (f"informativo: el piso más exigido es el {peor['piso']} en {peor['dir']} (los muros suman ≈ {round(100 * peor['relacion'])} % "
            f"del cortante del sismo severo; {'ningún muro se agrietaría' if not fis else f'{len(fis)} muro(s) se agrietarían'} "
            f"con el sismo moderado{', ladrillo supuesto' if supuesta else ''}) — capítulo 6")
    return h, res1

def _s_viento(p, cubierta):
    """Capítulo informativo: viento sobre la casa entera (sistema principal, correas.viento_casa) comparado piso a piso con
    el cortante sísmico del capítulo anterior. Devuelve (html, resumen de una línea) o None si no hay análisis sísmico."""
    import analisis_sismico as A
    import modelo3d as M3
    try:
        est, arq = A.analizar(p)
    except ValueError as ex:                         # sin sismo (p. ej. sin columnas) el viento sale igual, sin comparar
        est, arq, sin_sismo = None, M3.modelo3d(p), str(ex)
    niv = arq["meta"]["niveles"]
    pisos = []
    for n in range(1, int(p["pisos"]) + 1):
        ms = [m for m in p["muros"] if int(m["piso"]) == n]
        xs = [float(m[k]) for m in ms for k in ("x0", "x1")]; ys = [float(m[k]) for m in ms for k in ("y0", "y1")]
        L = niv[n]
        pisos.append({"piso": n, "z0": float(L["z_base"]), "ztop": float(L["z_base"]) + float(L["H"]) + float(L["hv"]),
                      "dx": max(xs) - min(xs), "dy": max(ys) - min(ys)})
    mc, cub = arq["meta"].get("cubierta") or {}, dict(cubierta or {})
    c = None
    if p.get("tipo_cubierta", "liviana") == "liviana" and "z_alero" in mc and "z_cumbrera" in mc:
        c = {"eje": mc["cumbrera"], "theta": round(math.degrees(math.atan(mc["pendiente"])), 2), "z_alero": mc["z_alero"], "z_cumbrera": mc["z_cumbrera"]}
    v = correas.viento_casa(p["pais"], pisos, c, region=cub.get("region_viento"), V_kmh=cub.get("V_viento_kmh"))
    E = lambda n: sum(f["E"] for f in est["sismo"]["fuerzas"] if f["nivel"] >= n) if est else None
    sa, d = _sa(*v["pasajes"]), v["detalle"]
    co = p["pais"] == "CO"
    h = ("<p class='alerta'>Capítulo informativo para el ingeniero, como el análisis sísmico: no cambia el resultado de la "
         "revisión. Compara la fuerza horizontal del viento sobre toda la casa con el cortante sísmico de cada piso, para ver "
         "cuál de las dos manda en los muros." + ("" if not sa else " Los pasajes del viento sobre la casa están PENDIENTES de "
         "aprobar.") + "</p>")
    if co:
        h += ("<p>Método: procedimiento simplificado del sistema principal (Método 1, B.6.4.2.1): ps = λ·Kzt·I·ps10 (ec. B.6.4-1), "
              "con ps10 de la Fig. B.6.4-2 por zona (A: franja de 2a en el extremo del muro; C: resto del muro; B y D: lo mismo en "
              "la proyección del techo, no menos que 0 por la nota 7), interpolado en la pendiente. Viento perpendicular a la "
              "cumbrera con la pendiente real; paralelo a ella con θ = 0 y la culata cargada como muro (nota 3). Se toma el mayor "
              "entre ese caso y el mínimo de 0,40 kN/m² sobre toda la proyección vertical (B.6.4.2.1.1). Velocidad para B.2.4 "
              "(1.0W): el mismo nivel de la fuerza sísmica E = Fs/R.</p>")
        filas = [["Región de viento", f"{d['region']}: V {d['V_B23_m_s']} m/s (B.2.3) y {d['V_B24_m_s']} m/s (B.2.4); factor "
                                      f"({d['V_B24_m_s']}/{d['V_B23_m_s']})² = {_n(d['factor_V24_V23'], 3)}"],
                 ["λ (exposición " + d["exposicion"] + ")", f"{_n(d['lambda'], 3)} a h = {_n(d['h_lambda_m'])} m"],
                 ["Kzt · I", f"{d['Kzt']:g} · {d['I']:g}"], ["a (ancho de la franja de extremo es 2a)", f"{_n(d['a_m'])} m"]]
    else:
        h += ("<p>Método: E.020 12.4, Ph = 0,005·C·Vh² con C = 0,8 a barlovento + 0,6 a sotavento (Tabla 4, superficies "
              "verticales; 12.1: simultáneas) sobre toda la proyección vertical. Fuerza de SERVICIO: la E.030 da el sismo a "
              "nivel de resistencia, así que la comparación es solo orientativa.</p>")
        filas = [["Velocidad", f"V = {_n(d['V_kmh'], 0)} km/h; Vh = {_n(d['Vh_kmh'], 1)} km/h"],
                 ["Presión", f"q = 0,005·Vh² = {_n(d['q_kN_m2'], 3)} kN/m²; C = {_n(d['C'], 1)}"]]
    h += "<h3>Parámetros</h3>" + _tabla(["Dato", "Valor"], filas)
    rf, peor = [], None
    for f in v["filas"]:
        e = E(f["piso"]); r = f["F_kN"] / e if e else None
        if r is not None and (peor is None or r > peor[0]):
            peor = (r, f)
        rf.append([f"Piso {f['piso']} · {f['dir']}", _n(f["theta"], 1) + "°" if co else "—",
                   ", ".join(_n(x, 3) for x in f["ps_A_B_C_D"]) if co else "—", _n(f["area_m2"], 1),
                   _n(f["F_kN"], 1) + (" (mínimo 0,40)" if f["rige_minimo"] else "") + sa, _n(e, 1) if e is not None else "—",
                   f"<b>{'viento' if r and r > 1 else 'sismo'}</b> ({_n(r, 2)})" if r is not None else "—"])
    if not est:
        h += f"<p class='alerta'>Sin comparación con el sismo: el análisis sísmico no se pudo hacer ({_e(sin_sismo)}).</p>"
    h += "<h3>Viento y sismo por piso y dirección</h3>" + _tabla(
        ["Piso · dirección del viento", "θ usada", "ps A, B, C, D (kN/m²)" if co else "—", "Área proyectada (m²)",
         "Cortante por viento (kN)", "Cortante sísmico E (kN)", "Manda (viento/sismo)"], rf)
    h += ("<h3>Supuestos</h3><ul>" + "".join(f"<li>{_e(x)}</li>" for x in v["supuestos"]) +
          "<li>Cortante del piso = fuerza sobre todo lo que queda por encima de la mitad de su altura (la mitad de abajo "
          "pasa directo al nivel inferior); fachada = medida en planta del rectángulo de muros de cada piso, perpendicular al "
          "viento.</li><li>El reparto del viento entre los muros es el mismo del sismo (por rigidez), así que si el sismo "
          "manda en el cortante del piso, manda también en cada muro. El empuje del viento fuera del plano de cada muro y el "
          "levantamiento de la cubierta van aparte (capítulo de correas).</li>"
          "<li>Pasajes: " + " ".join(_pas_html(i) for i in v["pasajes"]) + "</li></ul>")
    res1 = (f"informativo: el viento llega como máximo al {round(100 * peor[0])} % del cortante sísmico (piso {peor[1]['piso']}, "
            f"{peor[1]['dir']}){': manda el sismo' if peor[0] <= 1 else ': MANDA EL VIENTO'} — capítulo 7" if peor else None)
    return h, res1


def memoria(proyecto, resultado, cubierta=None):
    p, res = proyecto, flujo.a_json(resultado)
    if not p.get("confirmado"):
        raise ValueError("la memoria exige el proyecto confirmado")
    if res.get("pais") != p["pais"]:
        raise ValueError("el resultado no corresponde al país del proyecto")
    cor, sup_cub = _correa(p, cubierta)
    filas, totales, sup_av = avaluo(p, cor)
    try:
        losa = losa_entrepiso(p, filas)
    except Exception as ex:  # la memoria no se bloquea
        losa = {"tipo": "—", "luz": 0, "nivel": "—", "aplica": False, "sup": [], "motivo": f"no se pudo calcular: {ex}"}
    ids = _citados(res, list((cor or {}).get("pasajes", {})) + [x for f in filas for x in f["fuente"] if x in PAS] +
                   list((losa or {}).get("pasajes", {}).values()))
    fig = iter(range(1, 10))
    f1, f2 = _fig_muros(res, fig), _fig_regla(res, fig)
    sis = _s_sismo(p, fig)
    vie = _s_viento(p, cubierta)
    f3 = _fig_correa(cor, fig)                       # después del sismo: las figuras quedan numeradas en el orden del texto
    secciones = [
        ("Descripción del proyecto y alcance", _s1(p, res)),
        ("Normas y documentos", _s2(res, ids)),
        ("Materiales", _s3(p, cor)),
        ("Avalúo de cargas", _s4(filas, totales, p["pais"])),
        ("Análisis de cada criterio", f1 + f2 + _s5(res)),
        *([("Análisis sísmico aproximado (informativo, " + ("E.030 y E.070)" if p["pais"] == "PE" else "Títulos A, B y D)"), sis[0])]
          if sis else []),
        *([("Viento sobre la casa y comparación con el sismo (informativo, " + ("E.020)" if p["pais"] == "PE" else "Título B)"), vie[0])]
          if vie else []),
        ("Correas de cubierta (con viento)", f3 + _s6(cor, sup_cub)),
        ("Losa de entrepiso: vigueta o franja", _s_losa(losa, p["pais"])),
        ("Losa de contrapiso (guía ilustrativa, no norma)", _s_contrapiso(p, filas)),
        ("Supuestos y avisos del motor", _s_motor(p, res)),
        ("Supuestos y advertencias de este cálculo", _s7(p, res, sup_av, sup_cub, cor, losa)),
        ("Lo que debe definir el ingeniero", _s8(p, res, cor)),
    ]
    secciones = [(f"{k}. {t}", x) for k, (t, x) in enumerate(secciones, 1)]
    cuerpo = "".join(f"<h2 id='sec-{k}'>{_e(t)}</h2>{h}" for k, (t, h) in enumerate(secciones, 1))
    titulo = "Memoria descriptiva y de cálculo — vivienda de mampostería confinada"
    indice = "<ol class='indice'>" + "".join(f"<li><span class='t'>{_e(t.split('. ', 1)[1])}</span><span class='pg' data-sec='{k}'></span></li>"
                                             for k, (t, _) in enumerate(secciones, 1)) + "</ol>"
    return (f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>{_e(titulo)}</title><style>{CSS}</style>"
            f"</head><body><div class='portada'><h1>{_e(titulo)}</h1><div class='sello'>BORRADOR generado por la app a partir de los datos "
            "confirmados. No es un plano ni un diseño para construir: lo revisa y firma un ingeniero.</div>"
            f"<h2>Resumen</h2>{_resumen(p, res, cor, losa, totales, sis and sis[1], vie and vie[1])}<h3>Contenido</h3>{indice}</div>"
            f"{cuerpo}<p class='nota'>Huella del proyecto {_e(p['confirmado']['sha256'])}. Las cifras salen del motor y de "
            "pasajes literales de las normas; las rotuladas «pendiente» o «supuesto» no están aprobadas.</p></body></html>")


def a_pdf(html):
    """PDF carta de la memoria con el número de página de cada sección en el índice. Chrome no numera un índice
    (no tiene target-counter), así que se imprime dos veces: la primera con una marca invisible en cada título para
    hallar su página, la segunda con los números puestos; si la paginación cambia, se repite (máx. 3 veces).
    Necesita playwright (Chromium) y PyMuPDF; sin ellos lanza ImportError."""
    import re
    import fitz
    from playwright.sync_api import sync_playwright
    marcado = re.sub(r"<h2 id='sec-(\d+)'>", lambda m: f"<h2 id='sec-{m.group(1)}'><span class='mk'>@@S{m.group(1)}@@</span>", html)
    pags, pdf = {}, b""
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        try:
            for _ in range(3):
                h = re.sub(r"<span class='pg' data-sec='(\d+)'>[^<]*</span>",
                           lambda m: f"<span class='pg' data-sec='{m.group(1)}'>{pags.get(m.group(1), '')}</span>", marcado)
                pg = nav.new_page()
                pg.set_content(h, wait_until="load")
                pdf = pg.pdf(prefer_css_page_size=True, print_background=True)
                pg.close()
                doc = fitz.open(stream=pdf, filetype="pdf")
                nuevas = {}
                for i, hoja in enumerate(doc):
                    for k in re.findall(r"@@S(\d+)@@", hoja.get_text()):
                        nuevas.setdefault(k, str(i + 1))
                if nuevas == pags:
                    break
                pags = nuevas
            pg = nav.new_page()                                    # la versión final, sin las marcas (no cambian la altura)
            pg.set_content(re.sub(r"<span class='pg' data-sec='(\d+)'>[^<]*</span>",
                                  lambda m: f"<span class='pg' data-sec='{m.group(1)}'>{pags.get(m.group(1), '')}</span>", html), wait_until="load")
            pdf = pg.pdf(prefer_css_page_size=True, print_background=True)
            pg.close()
        finally:
            nav.close()
    return pdf, pags


# --------------------------------------------------------------------------------------------- autoprueba
def _autoprueba():
    import proyecto as P
    base = json.load(open(RAIZ / "05_demo" / "plano_neiva" / "proyecto.json", encoding="utf-8"))
    salida = RAIZ / "app" / "evidencia"
    salida.mkdir(exist_ok=True)
    casos = {"CO": dict(base)}
    pe = {k: v for k, v in base.items() if k not in ("cimentacion", "vigas_cimentacion", "losa_aligerada", "confirmado")}
    pe.update(pais="PE", ubicacion={"departamento": "JUNÍN", "provincia": "HUANCAYO", "distrito": "HUANCAYO"}, perfil_suelo="S2")
    casos["PE"] = pe
    for pais, p in casos.items():
        p = P.confirmar({k: v for k, v in p.items() if k != "confirmado"}, "autoprueba", "2026-12-02")
        res = P.evaluar(p, fila_sin_verificar=True)
        h = memoria(p, res)
        ns = 13                                            # capítulos 6 y 7: sismo y viento (informativos), en los dos países
        for i in range(1, ns + 1):
            assert f"<h2 id='sec-{i}'>{i}. " in h, (pais, i)
        assert "Análisis sísmico aproximado" in h and "No se pudo hacer el análisis sísmico" not in h, pais
        if pais == "PE":
            assert "E.030 y E.070" in h and "Suma de Vm" in h and "E070-2006#26.3" in h and "Títulos A, B y D" not in h
        if pais == "CO":                                   # índice paginado: cada título está en la página que dice
            try:
                import fitz
                pdf, pags = a_pdf(h)
                doc = fitz.open(stream=pdf, filetype="pdf")
                assert len(pags) == ns and "@@S" not in "".join(x.get_text() for x in doc)
                assert all(f"{k}. " in doc[int(v) - 1].get_text() for k, v in pags.items()), pags
            except ImportError:
                print("sin playwright/PyMuPDF: no se prueba el índice paginado")
        assert "pasaje sin aprobar" in h and "Viento: presión neta" in h and "Levantamiento" in h, pais
        if pais == "CO":
            assert "ilustrativo, no norma" in h and "GUÍA ILUSTRATIVA" in h
        else:
            assert "La E.070 no regula la losa de contrapiso" in h and "GUÍA ILUSTRATIVA" not in h and "ACI 332" not in h
        lo = losa_entrepiso(p, avaluo(p, _correa(p, None)[0])[0])
        assert lo and lo["aplica"] and lo["As"] and lo["Mu"] > 0, lo
        assert (lo["barra"] is None) == (pais == "PE"), lo["barra"]                   # PE: armado lo define el ingeniero
        # sin losa declarada: CO va a PlacaFácil (tabla del fabricante); maciza solo con E5 = sí
        q = {k: v for k, v in p.items() if k != "losa_aligerada"}
        if pais == "CO":
            pf = losa_entrepiso(q, avaluo(q, None)[0])
            assert pf["tipo"] == "placafacil" and pf["adm_kgf"] and "PlacaFácil" in _s_losa(pf, "CO"), pf
            q2 = dict(q, declaraciones=dict(q.get("declaraciones") or {}, E5="si"))
            mz = losa_entrepiso(q2, avaluo(q2, None)[0])
            assert mz["tipo"] == "maciza" and mz["h"] == 120 and (mz["h"] < mz["h_min"]) == ("BAJO EL MÍNIMO" in _s_losa(mz, "CO"))
        # vigueta a mano: wu ℓ²/8 con la combinación del país
        assert abs(lo["Mu"] - lo["qu"] * (lo["sv"] / 1000 if lo["tipo"] == "aligerada" else 1) * lo["luz"] ** 2 / 8) < 1e-9
        assert all(s in h for s in p.get("supuestos", [])[:3])
        bajo = h.lower()
        assert "su casa cumple" not in bajo and "la casa cumple" not in bajo.replace("no significa que la casa cumpla", "")
        assert "BORRADOR" in h and "Correas de cubierta" in h
        if pais == "CO":
            assert all(f"<b>{q['id']}</b>" in h for q in res["requisitos"]), "falta un requisito"
            assert "HALLAZGO" in h
        else:
            assert "Densidad de muros" in h and "E020-2006#6.1-6.4-Tabla1" in h
        # las cifras de cargas de Perú vienen de pasajes aprobados y están en su texto
        if pais == "PE":
            for clave, (v, txt, pid) in CARGAS["PE"].items():
                assert _cifra(pid, txt), (clave, pid, txt)
        cor, _ = _correa(p, None)
        assert cor and cor["elegido"], "sin correa"
        (salida / f"memoria_{pais}.html").write_text(h, encoding="utf-8")
        print(f"memoria {pais}: {len(h)} caracteres, estado {res['estado_global']}, correa {cor['elegido']['referencia']} "
              f"({cor['verificacion']}, {cor['elegido']['combinacion']}, levantamiento "
              f"{cor['elegido'].get('levantamiento_apoyo_kN')} kN), viento {cor['viento']['p_pos']}/{cor['viento']['p_neg']} "
              f"kN/m²; losa {lo['tipo']} h {lo['h']:.0f} (mín. {lo['h_min']}) luz {lo['luz']} m: Mu {lo['Mu']:.2f} kN·m, As {lo['As']:.0f} mm² "
              f"({lo['barra']}), Vu {lo['Vu']:.2f} / φVc {lo['phiVc']:.2f} kN → app/evidencia/memoria_{pais}.html")
    # sin confirmar: error claro
    try:
        memoria({k: v for k, v in base.items() if k != "confirmado"}, {"pais": "CO"})
        raise AssertionError("debió exigir confirmación")
    except ValueError:
        pass
    print("memoria: autoprueba OK")


if __name__ == "__main__":
    _autoprueba()
