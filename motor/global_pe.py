"""Chequeo global de cortante por entrepiso y dirección, E.070 26.4: ΣVm ≥ VE (sismo severo). La puerta lo libera con los
casos de TC-GLOBAL264 (aprobados por Sergio) y flujo.evaluar lo corre si la entrada trae `cargas`. No es diseño: no reparte el cortante entre muros, no ve torsión ni irregularidad.

"Cumple" y "hallazgo" usan cotas opuestas, para que ninguno dependa de un supuesto favorable:
  cumple_requisito  ΣVm MÍNIMA ≥ VE ALTO.  Mínima: Pg = 0, α = 1/3 (decisión de Sergio) y solo los muros que cuentan.
  hallazgo          ΣVm MÁXIMA < VE BAJO.  Máxima: Pg = todo el peso alto sobre el entrepiso, α = 1 (tope de 26.3) y
                    TODOS los muros confinados listados.
  entre los dos     no_concluyente: hace falta el área tributaria y el análisis de cada muro.
Peso ALTO: cada nivel lleva su losa (área bruta) y TODO el muro y columnas de su piso. Peso BAJO: muros y columnas
mitad al nivel de abajo y mitad al de arriba (la mitad inferior del piso 1 va al suelo). Las dos cotas valen respecto de
las cargas que traiga la entrada: una carga no declarada (tanque, parapetos, escalera) puede invalidarlas.
LÍMITE: el "peso bajo" es nominal, no una cota demostrada: supone albañilería de 18 kN/m³ y tarrajeo en las dos caras.
Un hallazgo con poco margen puede caer con una unidad más liviana. Tampoco ve muros armados o de concreto no listados
(26.4 b). En un nivel, P_baja puede superar a P_alta si pesa más el muro de arriba.
Cortante: E.030 arts. 31, 33-36 con R = 3 (E.070 22 a), Ia = Ip = 1: si hubiera irregularidad, R baja y VE sube
(factor_VE_admisible dice cuánto margen queda).
Suman resistencia los mismos muros que cuentan en 19.2b: portante, confinado, continuo a cimentación y L ≥ 1,20 m
(26.4 b pide "muros reforzados"; 17 b-c) en la cota mínima. Todos los muros listados pesan.

e = {"N", "Z", "S", "suelo": S0..S4, "unidad": clave de metodos.TABLA9 (mortero 1:4),
     "muros": [{"piso", "direccion", "L", "t", "portante", "confinado", "continuo_a_cimentacion"}],
     "niveles": {n: {"area": m², "losa": "0.20" (aligerado) | {"maciza_m": h} | {"liviana_kPa": w}, "techo": bool,
                     "acabado_kPa": dato del proyecto, "otros_kN": tanque, parapetos... (opcional)}},
     "alturas": {n: {"entrepiso": m, "libre": m}}, "tarrajeo_m": espesor por cara (dato del proyecto),
     "columnas_m2": {n: área total de la sección de las columnas del piso}}

Uso: python -I -X utf8 motor/global_pe.py          # autoprueba
"""
import sys
from fractions import Fraction as F
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos as M

PASAJES = ["E070-2006#26.4", "E070-2006#26.3", "E070-2006#22-23.2", "E070-2006#13.8-13.9-Tabla9", "E070-2006#17",
           "E030-2026#31", "E030-2026#33", "E030-2026#34", "E030-2026#35", "E030-2026#36.1-36.3",
           "E020-2006#Anexo1", "E020-2006#6.1-6.4-Tabla1", "E020-2006#7"]


def _pesos(e, n):
    """(muros y columnas, losa con acabado y otros, CV) en kN del nivel n."""
    nv, alt = e["niveles"][n], e["alturas"][n]
    h, hl, A = M.fr(alt["entrepiso"]), M.fr(alt["libre"]), M.fr(nv["area"])
    g_alb, g_ca, g_tar = M.E020_GAMMA["solida"], M.E020_GAMMA["concreto_armado"], M.E020_GAMMA["mortero_cemento"]
    muros = F(0)
    for m in e["muros"]:
        if m["piso"] == n:
            L, t = M.fr(m["L"]), M.fr(m["t"])
            muros += (g_alb * t * h + (g_ca - g_alb) * t * (h - hl) + 2 * g_tar * M.fr(e["tarrajeo_m"]) * hl) * L
    columnas = (g_ca - g_alb) * M.fr(e["columnas_m2"][n]) * hl
    losa = nv["losa"]
    if isinstance(losa, str):
        w = M.E020_ALIGERADO[losa]
    elif "maciza_m" in losa:
        w = g_ca * M.fr(losa["maciza_m"])
    else:
        w = M.fr(losa["liviana_kPa"])
    liviana = isinstance(losa, dict) and "liviana_kPa" in losa
    cv = M.E020_CV["techo_liviano" if liviana else "techo_losa" if nv["techo"] else "vivienda"]
    return muros + columnas, (w + M.fr(nv["acabado_kPa"])) * A + M.fr(nv.get("otros_kN", 0)), cv * A


def global_264(e):
    N = e["N"]
    r9 = M.pe_resistencias_tabla9(e["unidad"])
    if r9["estado"] != "cumple_requisito":
        return {"estado": "no_evaluable", "motivo": r9["detalle"]}
    vm, silico = r9["valor"]["vm"], e["unidad"].startswith("silice")
    crudo = {n: _pesos(e, n) for n in range(1, N + 1)}
    P, P_baja, pesos = {}, {}, {}
    for n, (vert, resto, cv) in crudo.items():
        arriba = crudo[n + 1][0] if n < N else 0
        P[n] = vert + resto + F(1, 4) * cv                                 # E.030 31 b) y d)
        P_baja[n] = (vert + arriba) / 2 + resto + F(1, 4) * cv
        pesos[n] = {"CM_kN": vert + resto, "CV_kN": cv, "P_alta_kN": P[n], "P_baja_kN": P_baja[n]}
    h_ac, acumulada = [], F(0)
    for n in range(1, N + 1):
        acumulada += M.fr(e["alturas"][n]["entrepiso"]); h_ac.append(acumulada)

    def cortantes(W):
        basal = M.pe_cortante_basal_E030(e["Z"], e["S"], sum(W.values()) / 1000, acumulada, e["suelo"], Ip=e.get("Ip", "1"))["valor"]
        return basal, M.pe_fuerzas_altura_35([W[n] for n in W], h_ac, basal["V"], basal["T"])[1]     # MN, desde el piso 1

    basal, VE_alto = cortantes(P)
    _, VE_bajo = cortantes(P_baja)

    def suma_vm(alpha, ms):
        return sum((M.pe_vm_263(vm, alpha, m["t"], m["L"], 0, silico) for m in ms), F(0))

    filas = []
    for n in range(1, N + 1):
        sobre = sum(P[j] for j in range(n, N + 1)) / 1000                  # MN sobre el entrepiso n
        for d in ("X", "Y"):
            confinados = [m for m in e["muros"] if m["piso"] == n and m["direccion"] == d and m.get("confinado")]
            cuentan = [m for m in confinados if m.get("portante") and m.get("continuo_a_cimentacion")
                       and M.fr(m.get("L_total", m["L"])) >= F(6, 5)]          # L_total: muro inclinado (17 c sobre L real)
            piso = suma_vm(M.ALPHA_263, cuentan)
            techo = suma_vm(F(1), confinados) + F(23, 100) * sobre
            alto, bajo = VE_alto[n - 1], VE_bajo[n - 1]
            estado = "cumple_requisito" if piso >= alto else "hallazgo" if techo < bajo else "no_concluyente"
            filas.append({"piso": n, "dir": d, "estado": estado, "VE_alto_kN": alto * 1000, "VE_bajo_kN": bajo * 1000,
                          "sumVm_min_kN": piso * 1000, "sumVm_max_kN": techo * 1000,
                          "factor_VE_admisible": piso / alto, "muros": len(cuentan)})
    estados = {f["estado"] for f in filas}
    avisos = ["zona 4: la Tabla 7 de la E.070 solo trae zonas 1 a 3; usar la Tabla 9 es una decisión abierta"] \
        if M.fr(e["Z"]) == F(45, 100) else []
    return {"avisos": avisos, "estado": "hallazgo" if "hallazgo" in estados else "no_concluyente" if "no_concluyente" in estados
            else "cumple_requisito",
            "elastico": all(f["sumVm_min_kN"] >= 3 * f["VE_alto_kN"] for f in filas),     # 26.4 e); False = no demostrado
            "filas": filas, "pesos": pesos, "basal": basal, "vm_MPa": vm, "pasajes": PASAJES,
            "supuestos": ["cumple: Pg = 0 y α = 1/3; hallazgo: Pg = todo el peso, α = 1 y todos los confinados",
                          f"R = 3 × Ip = {float(M.fr(e.get('Ip', '1'))) * 3:g}, Ia = 1: demás irregularidades sin revisar", "sin torsión ni reparto por muro",
                          "peso alto (muro completo arriba) para cumple; peso bajo (mitad y mitad) para hallazgo",
                          "no cubre 26.2, 19.1 ni el confinamiento; una carga no declarada invalida las cotas",
                          "albañilería a 18 kN/m³ (unidad sólida)", "mortero 1:4 (Tabla 9); otro mortero exige ensayos"]}


def _autoprueba():
    muro = lambda p, d, L: {"piso": p, "direccion": d, "L": L, "t": "0.13", "portante": True, "confinado": True,
                            "continuo_a_cimentacion": True}
    base = {"N": 1, "Z": "0.35", "S": "1", "suelo": "S1", "unidad": "kk_industrial",
            "muros": [muro(1, "X", "4"), muro(1, "X", "1"), muro(1, "Y", "10")],
            "niveles": {1: {"area": 60, "losa": "0.20", "techo": True, "acabado_kPa": 1}},
            "alturas": {1: {"entrepiso": "2.6", "libre": "2.4"}}, "tarrajeo_m": "0.015", "columnas_m2": {1: "0.2"}}
    r = global_264(base)
    # muros: (18·0,13·2,6 + 6·0,13·0,2 + 2·20·0,015·2,4) · 15 m = (6,084 + 0,156 + 1,44) · 15 = 115,2 kN
    # columnas 6·0,2·2,4 = 2,88; losa (3 + 1)·60 = 240; CM = 358,08; CV = 1·60 = 60; P = 373,08 kN
    assert r["pesos"][1]["CM_kN"] == F(35808, 100) and r["pesos"][1]["P_alta_kN"] == F(37308, 100)
    assert r["pesos"][1]["P_baja_kN"] == F(31404, 100)                     # 240 + (115,2 + 2,88)/2 + 15
    ve = F(35, 100) * F(5, 2) / 3 * F(37308, 100)                             # T = 2,6/60 < TP → C = 2,5
    x, y = r["filas"]
    assert x["VE_alto_kN"] == ve and x["muros"] == 1                               # el muro de 1,00 m no suma (17 c)
    assert x["sumVm_min_kN"] == F(1, 2) * F(8, 10) * F(1, 3) * F(13, 100) * 4 * 1000     # 69,33 kN
    assert x["sumVm_max_kN"] == F(1, 2) * F(8, 10) * F(13, 100) * 5 * 1000 + F(23, 100) * F(37308, 100)  # α = 1, 5 m
    assert x["estado"] == "no_concluyente" and y["estado"] == "cumple_requisito" and r["estado"] == "no_concluyente"
    # sistemas no paralelos (4-dic-2026): R = 3 × 0,90 → C/R = 2,5/2,7 > 0,11, VE crece en 1/0,9
    assert global_264(dict(base, Ip="0.9"))["filas"][0]["VE_alto_kN"] == ve / F(9, 10)
    # muro inclinado: la parte X de 0,5 m cuenta porque su longitud real es 3 m (17 c sobre L_total)
    parte = dict(muro(1, "X", "0.5"), L_total="3")
    assert global_264(dict(base, muros=base["muros"] + [parte]))["filas"][0]["muros"] == 2
    # con 400 m²: máxima = 62,4 + 0,23·1788,9 = 473,9 kN < VE bajo = 0,2917·1744,4 = 508,8 kN
    corto = global_264(dict(base, muros=[muro(1, "X", "1.2"), muro(1, "Y", "10")],
                            niveles={1: dict(base["niveles"][1], area=400)}))
    assert corto["filas"][0]["estado"] == "hallazgo" and corto["estado"] == "hallazgo"
    assert global_264(dict(base, unidad="pandereta"))["estado"] == "no_evaluable"
    dos = dict(base, N=2, muros=[muro(p, d, "10") for p in (1, 2) for d in "XY"],
               niveles={1: dict(base["niveles"][1], techo=False), 2: base["niveles"][1]},
               alturas={n: base["alturas"][1] for n in (1, 2)}, columnas_m2={1: "0.2", 2: "0.2"})
    r = global_264(dos)
    p1, p2, V = r["pesos"][1]["P_alta_kN"], r["pesos"][2]["P_alta_kN"], r["basal"]["V"] * 1000
    assert r["filas"][0]["VE_alto_kN"] == V and r["filas"][2]["VE_alto_kN"] == V * 2 * p2 / (p1 + 2 * p2)     # art. 35, k = 1
    print("autoprueba de E.070 26.4: OK")


def casos():
    ruta = Path(__file__).resolve().parent.parent / "04_reglas" / "pruebas" / "TC-GLOBAL264-plantilla.yaml"
    return yaml.safe_load(open(ruta, encoding="utf-8"))["pruebas"]


def compara(c):
    """(comparaciones, fallas) de un caso contra su esperado (cálculo ciego a 4 cifras). Lo usa también la puerta."""
    claves = ("piso", "direccion", "L", "t", "portante", "confinado", "continuo_a_cimentacion")
    r = global_264(dict(c["entradas"], muros=[dict(zip(claves, m)) for m in c["entradas"]["muros"]]))
    esp = c["esperado"]
    filas = {f"{f['piso']}{f['dir']}": f for f in r["filas"]}
    pares = [("estado global", esp["estado"], r["estado"]), ("filas", len(esp["filas"]), len(filas))]
    pares += [(f"P nivel {n}", v, float(r["pesos"][n][k])) for n, vs in esp["pesos_alta_baja"].items()
              for k, v in zip(("P_alta_kN", "P_baja_kN"), vs)]
    pares += [(f"{d} {k}", v, filas[d][k] if k == "estado" else float(filas[d][k])) for d, vs in esp["filas"].items()
              for k, v in zip(("VE_alto_kN", "VE_bajo_kN", "sumVm_min_kN", "sumVm_max_kN", "estado"), vs)]
    fallas = [f"{c['id']}: {nombre} esperado {a}, método {b}" for nombre, a, b in pares
              if ((a != b) if isinstance(a, str) else abs(a - b) > 1e-3 * abs(a))]
    return len(pares), fallas


def _casos():
    todos = casos()
    res = [compara(c) for c in todos]
    n, fallas = sum(r[0] for r in res), [f for r in res for f in r[1]]
    for f in fallas:
        print("   ✗", f)
    aprobadas = sum(c["revision"] == "aprobada" for c in todos)
    print(f"casos del cálculo ciego: {n - len(fallas)}/{n} comparaciones coinciden; aprobados por Sergio: {aprobadas}/{len(todos)}")
    assert not fallas


if __name__ == "__main__":
    _autoprueba()
    _casos()
