"""Motor mínimo de reglas — implementa R-PE-E070-19.2b y R-CO-NSR10-E.3.6.4 tal como están escritas en
04_reglas/{PE,CO}/*.yaml (borradores). Escrito desde las reglas, sin mirar las salidas esperadas de las pruebas.

Aritmética exacta (fractions.Fraction a partir del texto decimal): la regla dice "sin redondeo previo".
Entradas canónicas = nombres de la regla. El adaptador de nombres de las pruebas está en correr_pruebas.py.
"""
import csv
from fractions import Fraction as F
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parent.parent
TABLAS = RAIZ / "04_reglas" / "tablas"


def fr(x):
    return F(str(x))


# --- datos normativos (transcritos en los pasajes candidatos; ver 04_reglas/pasajes/*.yaml) ---------------
Z = {1: fr("0.10"), 2: fr("0.25"), 3: fr("0.35"), 4: fr("0.45")}                    # E.030 Tabla N° 1
S_TAB = {  # E.030 Tabla N° 4: (S0, S1, (S2 min, max), (S3 min, max), S4 o None = análisis de sitio)
    4: ("0.80", "1.00", ("1.00", "1.10"), ("1.10", "1.20"), None),
    3: ("0.80", "1.00", ("1.00", "1.15"), ("1.15", "1.20"), "1.30"),
    2: ("0.80", "1.00", ("1.00", "1.30"), ("1.30", "1.40"), "1.70"),
    1: ("0.80", "1.00", ("1.00", "1.30"), ("1.30", "1.60"), "2.40"),
}
MO_TAB = {"0.05": "4.0", "0.10": "8.0", "0.15": "13.0", "0.20": "17.0", "0.25": "21.0", "0.30": "25.0",
          "0.35": "30.0", "0.40": "33.0"}                                                 # NSR-10 Tabla E.3.6-1
MO_EXTRAPOLADO = {"0.45": "38.0", "0.50": "42.0"}                                        # decisión C2


def _inventario():
    d = yaml.safe_load(open(RAIZ / "02_corpus" / "inventario.yaml", encoding="utf-8"))["documentos"]
    return {x["doc_id"]: x["estado_version"] == "verificada" for x in d}


def _pasajes_aprobados():
    ok = set()
    for p in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for x in yaml.safe_load(open(p, encoding="utf-8"))["pasajes"]:
            if x.get("estado") == "aprobado":
                ok.add(x["pasaje_id"])
    return ok


def _fila(tabla, pred):
    for r in csv.DictReader(open(TABLAS / f"{tabla}.csv", encoding="utf-8")):
        if pred(r):
            return r
    return None


def _n(s):
    return (s or "").strip().upper()


def R(estado, **kw):
    return {"estado": estado, **kw}


# Condiciones y bloqueos de cada regla que este motor implementa. motor/puerta.py exige que cubran
# TODO lo que la regla declara en aplicabilidad.condiciones y aplicabilidad.bloqueos.
IMPLEMENTA = {
    "R-PE-E070-19.2b": {"tipologia_confirmada", "pais_confirmado_PE", "pisos_en_alcance", "uso_categoria_C",
                        "ubicacion_resuelta", "datos_geometricos_suficientes", "version_normativa_no_aprobada",
                        "zona_no_aprobada", "tabla_S_no_aprobada", "perfil_S5", "perfil_S4_en_Z4", "entrada_sin_cota",
                        "muro_sin_direccion", "placas_de_concreto", "uso_mixto_otra_categoria", "unidad_inconsistente"},
    "R-CO-NSR10-E.3.6.4": {"tipologia_confirmada", "pais_confirmado_CO", "pisos_en_alcance", "alcance_titulo_E",
                           "municipio_resuelto", "datos_geometricos_suficientes", "version_normativa_no_aprobada",
                           "municipio_no_aprobado", "Aa_mayor_a_050", "entrada_sin_cota", "muro_sin_direccion",
                           "tipo_cubierta_desconocido", "unidad_inconsistente"},
}
ORIGENES_PERMITIDOS = ("plano_acotado", "usuario_confirmado")


def _tipologia(e):
    """tipologia_confirmada: el usuario confirma albañilería/mampostería confinada."""
    t = e.get("tipologia")
    if t is None:
        return R("no_evaluable", motivo="tipologia_no_confirmada")
    if t != "mamposteria_confinada":
        return R("no_aplica", motivo=f"tipología fuera de alcance: {t}")
    return None


def _muros_basicos(muros):
    """muro_sin_direccion y entrada_sin_cota. Un muro sin campo `origen` se toma como confirmado en la tabla
    de la app (la app debe enviar siempre el origen; ponytail: si no lo envía, no se bloquea)."""
    for m in muros:
        if m.get("direccion") not in ("X", "Y"):
            return R("no_evaluable", motivo=f"muro_sin_direccion: {m.get('id')}")
        if m.get("origen") and m["origen"] not in ORIGENES_PERMITIDOS:
            return R("no_evaluable", motivo=f"entrada_sin_cota: muro {m.get('id')} con origen '{m['origen']}' (confirme la medida)")
    return None


# ======================================================================================================
def pe_19_2b(e, *, inventario=None, pasajes=None, suponer_tablas_aprobadas=False):
    inventario = inventario if inventario is not None else _inventario()
    pasajes = pasajes if pasajes is not None else _pasajes_aprobados()
    adv = []
    # jurisdicción y alcance
    if e.get("pais") != "PE":
        return R("no_aplica", motivo="jurisdicción distinta de PE")
    if e.get("N") not in (1, 2):
        return R("no_aplica", motivo="pisos fuera de alcance (1–2)")
    if e.get("uso") != "vivienda":
        return R("no_aplica", motivo="uso fuera de categoría C")
    if (r := _tipologia(e)):
        return r
    # bloqueos
    if e.get("placas_de_concreto") or any(m.get("material") == "concreto" for m in e.get("muros") or []):
        return R("no_evaluable", motivo="placas_de_concreto: la fórmula exige amplificar t por Ec/Em (19.2b); derivar a ingeniero")
    area_total = sum((fr(v) for v in (e.get("Ap_p") or {}).values()), F(0))
    for uo in e.get("usos_otros") or []:     # E.030 19.2: otro uso de categoría A o B en más del 15 % del área
        if uo.get("categoria") in ("A", "B") and area_total and fr(uo.get("area_m2", 0)) / area_total > fr("0.15"):
            return R("no_evaluable", motivo=f"uso_mixto_otra_categoria: uso de categoría {uo['categoria']} en más del 15 % del área (E.030 19.2)")
    if not inventario.get("E070-2006"):
        return R("no_evaluable", motivo="version_normativa_no_aprobada")
    if not suponer_tablas_aprobadas and "E030-2026#Tabla4" not in pasajes:
        return R("no_evaluable", motivo="tabla_S_no_aprobada (pasaje E030-2026#Tabla4 en estado candidato)")
    u = e.get("ubicacion")
    if not u:
        return R("no_evaluable", motivo="zona sin origen permitido (debe salir de TAB-PE-E030-AnexoII)")
    fila = _fila("TAB-PE-E030-AnexoII", lambda r: _n(r["provincia"]) == _n(u.get("provincia"))
                 and _n(r["distrito"]) == _n(u.get("distrito"))
                 and (not u.get("departamento") or _n(r["departamento"]) == _n(u.get("departamento"))))
    if not fila:
        return R("no_evaluable", motivo="ubicacion_no_resuelta")
    if fila["estado"] != "aprobada":
        if not e.get("permitir_fila_sin_verificar"):
            return R("no_evaluable", motivo="zona_no_aprobada")
        # decisión de Sergio (1-dic-2026), solo si quien llama lo pide: evaluar con el dato de la tabla y decirlo
        adv.append("ubicacion_sin_verificar: el dato sísmico sale de la tabla transcrita, sin revisión fila por fila del ingeniero")
    zona = int(fila["zona"])
    # suelo (Tabla N° 4 + decisión P3)
    condicionado = False
    perfil = e.get("perfil_suelo")
    if not perfil:
        if e.get("tiene_EMS"):
            return R("no_evaluable", motivo="EMS declarado sin perfil")
        q = e.get("cuestionario_suelo")
        if not q:
            return R("no_evaluable", motivo="perfil_suelo_desconocido")
        resp = {k: (q.get(k) or "no_se") for k in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6")}
        faltan = [k for k in resp if k not in q]
        if faltan:
            adv.append(f"cuestionario incompleto: {faltan} se toman como 'no sé'")
        si = lambda v: _n(v) in ("SI", "SÍ")
        if any(si(resp[k]) for k in ("Q1", "Q2", "Q3", "Q4")):
            return R("no_evaluable", motivo="perfil_S5 (derivar a estudio de suelos)", advertencias=adv)
        perfil = "S3max" if all(_n(v) == "NO" for v in resp.values()) else "S4"
        condicionado = True
    if perfil == "S5":
        return R("no_evaluable", motivo="perfil_S5 (derivar)")
    s0, s1, s2, s3, s4 = S_TAB[zona]
    if perfil == "S0":
        S = fr(s0)
    elif perfil == "S1":
        S = fr(s1)
    elif perfil in ("S2", "S3"):
        S = fr((s2 if perfil == "S2" else s3)[1])     # sin Vs30: mayor valor del intervalo (nota (*))
        adv.append(f"{perfil} sin Vs30: S = {S} (mayor valor del intervalo, nota (*) Tabla N° 4)")
    elif perfil == "S3max":
        S = fr(s3[1])
    elif perfil == "S4":
        if s4 is None:
            return R("no_evaluable", motivo="perfil_S4_en_Z4 (requiere análisis de respuesta de sitio)", advertencias=adv)
        S = fr(s4)
    else:
        return R("no_evaluable", motivo=f"perfil de suelo no reconocido: {perfil}")
    U = fr("1.0")
    N = e["N"]
    req = Z[zona] * U * S * N / 56
    # entradas geométricas
    Ap = e.get("Ap_p") or {}
    muros = e.get("muros") or []
    for p in range(1, N + 1):
        if p not in Ap:
            return R("no_evaluable", motivo=f"falta Ap del piso {p}")
    if (r := _muros_basicos(muros)):
        return r
    for m in muros:
        for k in ("L", "t", "direccion", "piso"):
            if m.get(k) in (None, ""):
                return R("no_evaluable", motivo=f"dato_faltante: {k} del muro {m.get('id')}")
        # validacion_unidades (contrato: t y L en m)
        for k, (a, b) in (("t", ("0.08", "0.30")), ("L", ("0.10", "30.0"))):
            if m.get(f"unidad_{k}", "m") != "m":
                return R("no_evaluable", motivo=f"unidad_inconsistente: {k} del muro {m['id']} declarado en {m[f'unidad_{k}']}, se espera m")
            if not fr(a) <= fr(m[k]) <= fr(b):
                return R("no_evaluable", motivo=f"unidad_inconsistente: {k} = {m[k]} del muro {m['id']} fuera de [{a}, {b}] m")
    detalle, falla = {}, []
    for p in range(1, N + 1):
        for d in ("X", "Y"):
            cuentan = [m for m in muros if m["piso"] == p and m["direccion"] == d and m.get("portante")
                       and m.get("confinado") and m.get("continuo_a_cimentacion") and fr(m["L"]) >= fr("1.20")]
            dens = sum((fr(m["L"]) * fr(m["t"]) for m in cuentan), F(0)) / fr(Ap[p])
            detalle[f"piso{p}{d}"] = (float(dens), [m["id"] for m in cuentan])
            if dens < req:
                falla.append(f"piso {p} {d}")
    base = "cumple_requisito" if not falla else "no_cumple_requisito"
    return R("condicionado" if condicionado else base, base=base, zona=zona, S=float(S), requerido=float(req),
             falla=falla, detalle=detalle, advertencias=adv)


# ======================================================================================================
def co_e364(e, *, inventario=None, pasajes=None, suponer_tablas_aprobadas=False):
    inventario = inventario if inventario is not None else _inventario()
    pasajes = pasajes if pasajes is not None else _pasajes_aprobados()
    adv = []
    if e.get("pais") != "CO":
        return R("no_aplica", motivo="jurisdicción distinta de CO")
    if e.get("N") not in (1, 2):
        return R("no_aplica", motivo="pisos fuera de alcance (1–2)")
    if e.get("uso") != "vivienda":
        return R("no_aplica", motivo="uso fuera del Título E")
    if (r := _tipologia(e)):
        return r
    # alcance_titulo_E (A.1.3.11 y E.7.2.2 del D.945/2017): programas de 5 o más viviendas o ≥ 2.000 m² en conjunto
    # requieren diseño estructural completo. "5 o más" (más conservador que "máximo 5" de E.1.1.1.1): decisión C5 de Sergio.
    if int(e.get("viviendas_programa", 1)) >= 5 or fr(e.get("area_construida_conjunto_m2", 0)) >= 2000:
        return R("no_aplica", motivo="alcance_titulo_E: programa de 5 o más viviendas o ≥ 2.000 m²; requiere diseño estructural (A.1.3.11)")
    # C6 (Sergio 29-nov): solo advertencia. Actas 124/171: el Título E es solo para grupo de uso I (no uso mixto
    # vivienda-comercial); Acta 193: el multifamiliar queda fuera del Título E.
    if e.get("usos_otros") or e.get("multifamiliar"):
        adv.append("uso_fuera_grupo_I: con otro uso (p. ej. local comercial) o vivienda multifamiliar, la Comisión Asesora "
                   "indica que el Título E no aplica (actas 124, 171 y 193); el diseño debe hacerse por A.1–A.12 con un ingeniero")
    if not inventario.get("NSR10-TituloE"):
        return R("no_evaluable", motivo="version_normativa_no_aprobada")
    if not suponer_tablas_aprobadas and "NSR10-TituloE#Tabla-E.3.6-1" not in pasajes:
        return R("no_evaluable", motivo="tabla Mo no aprobada (pasaje NSR10-TituloE#Tabla-E.3.6-1 en estado candidato)")
    u = e.get("ubicacion")
    if not u:
        return R("no_evaluable", motivo="Aa sin origen permitido (debe salir de TAB-CO-A4)")
    fila = _fila("TAB-CO-A4", lambda r: _n(r["municipio"]) == _n(u.get("municipio"))
                 and (not u.get("departamento") or _n(r["departamento"]) == _n(u.get("departamento"))))
    if not fila:
        return R("no_evaluable", motivo="municipio_no_resuelto")
    if fila["estado"] != "aprobada":
        if not e.get("permitir_fila_sin_verificar"):
            return R("no_evaluable", motivo="municipio_no_aprobado")
        # decisión de Sergio (1-dic-2026), solo si quien llama lo pide: evaluar con el dato de la tabla y decirlo
        adv.append("ubicacion_sin_verificar: el dato sísmico sale de la tabla transcrita, sin revisión fila por fila del ingeniero")
    Aa = fila["Aa"]
    condicionado = False
    if Aa in MO_TAB:
        Mo = fr(MO_TAB[Aa])
    elif Aa in MO_EXTRAPOLADO:
        Mo = fr(MO_EXTRAPOLADO[Aa]); condicionado = True
        adv.append(f"Mo = {Mo} extrapolado para Aa = {Aa}: no es un valor de la norma")
    else:
        return R("no_evaluable", motivo=f"Aa_mayor_a_050 ({Aa})")
    N = e["N"]
    cub = e.get("tipo_cubierta")
    if cub not in ("losa_concreto", "liviana"):
        return R("no_evaluable", motivo="tipo_cubierta_desconocido")
    if e.get("area_cubierta") in (None, ""):
        return R("no_evaluable", motivo="dato_faltante: area_cubierta")
    if N == 2 and e.get("area_entrepiso") in (None, ""):
        return R("no_evaluable", motivo="dato_faltante: area_entrepiso")
    Ac = fr(e["area_cubierta"])
    Ap = {1: Ac} if N == 1 else {1: Ac + fr(e["area_entrepiso"]), 2: Ac}       # E.3.6.4 (a)(b)(c)
    if cub == "liviana":
        Ap = {k: v * F(2, 3) for k, v in Ap.items()}                              # (d), decisión C3
    t = e.get("t_n") or {}
    if e.get("unidad_t", "mm") != "mm":
        return R("no_evaluable", motivo=f"unidad_inconsistente: t declarado en {e['unidad_t']}, se espera mm")
    for n in range(1, N + 1):
        if t.get(n) in (None, ""):
            return R("no_evaluable", motivo=f"dato_faltante: t del nivel {n}")
        if not fr(80) <= fr(t[n]) <= fr(300):        # validacion_unidades: t en mm
            return R("no_evaluable", motivo=f"unidad_inconsistente: t del nivel {n} = {t[n]} fuera de [80, 300] mm")
    muros = e.get("muros") or []
    if (r := _muros_basicos(muros)):
        return r
    for m in muros:
        if m.get("unidad_L", "m") != "m" or not fr("0.10") <= fr(m["L"]) <= fr("30.0"):
            return R("no_evaluable", motivo=f"unidad_inconsistente: L del muro {m['id']} = {m['L']}")
    detalle, falla = {}, []
    for n in range(1, N + 1):
        Lmin = Mo * Ap[n] / fr(t[n])
        for d in ("X", "Y"):
            cuentan = []
            for m in muros:
                if m["piso"] != n or m["direccion"] != d:
                    continue
                if not (m.get("confinado") and m.get("continuo_desde_cimentacion") and not m.get("tiene_abertura")):
                    continue
                if N == 2 and n == 1 and not m.get("continuo_hasta_cubierta", True):
                    adv.append(f"{m['id']} cuenta en el nivel 1 pero no continúa hasta la cubierta (E.3.6.5; decisión C4)")
                cuentan.append(m)
            L = sum((fr(m["L"]) for m in cuentan), F(0))
            detalle[f"nivel{n}{d}"] = (float(L), float(Lmin), [m["id"] for m in cuentan])
            if L < Lmin:
                falla.append(f"nivel {n} {d}")
    base = "cumple_requisito" if not falla else "no_cumple_requisito"
    return R("condicionado" if condicionado else base, base=base, Aa=Aa, Mo=float(Mo), falla=falla,
             detalle=detalle, advertencias=adv)
