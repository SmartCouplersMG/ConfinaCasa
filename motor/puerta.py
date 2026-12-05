"""Puerta de liberación (esquema §3.2): la app solo carga reglas `aprobada` con cita, pasajes aprobados,
documento fuente verificado y pruebas independientes que pasen. Si algo falta, termina con código 1.
Uso: python -I -X utf8 motor/puerta.py
"""
import sys
from fractions import Fraction
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor, correr_pruebas

RAIZ = Path(__file__).resolve().parent.parent
FN = {"R-PE-E070-19.2b": (motor.pe_19_2b, "TC-PE-19.2b.yaml", "E070-2006"),
      "R-CO-NSR10-E.3.6.4": (motor.co_e364, "TC-CO-E.3.6.4.yaml", "NSR10-TituloE")}


def revisa(ruta):
    r = yaml.safe_load(open(ruta, encoding="utf-8"))
    err = []
    if r["revision"]["estado"] != "aprobada" or not r["revision"].get("revisor"):
        err.append("regla no aprobada")
    f = r.get("fuente", {})
    if not all(f.get(k) for k in ("doc_id", "pagina_pdf", "numeral", "pasaje_id")):
        err.append("cita incompleta (doc_id, pagina_pdf, numeral, pasaje_id)")
    if not motor._inventario().get(f.get("doc_id")):
        err.append(f"documento fuente {f.get('doc_id')} no verificado en el inventario")
    faltan = set(r.get("evidencias", [])) - motor._pasajes_aprobados()
    if faltan:
        err.append(f"pasajes sin aprobar: {sorted(faltan)}")
    if r["id"] not in FN:
        err.append("sin implementación en el motor")
        return r["id"], err
    a = r.get("aplicabilidad", {})
    sin_implementar = set(a.get("condiciones", [])) | set(a.get("bloqueos", [])) - set()
    sin_implementar -= motor.IMPLEMENTA.get(r["id"], set())
    if sin_implementar:
        err.append(f"condiciones/bloqueos declarados sin implementar en el motor: {sorted(sin_implementar)}")
    fn, archivo, key = FN[r["id"]]
    res = {cid: (esp, out["estado"]) for cid, esp, out, _ in correr_pruebas.corre(RAIZ / "04_reglas" / "pruebas" / archivo, fn, key)}
    listadas = r.get("pruebas_independientes") or []
    if not listadas:
        err.append("sin pruebas independientes")
    for t in listadas:
        if t not in res:
            err.append(f"prueba listada inexistente: {t}")
        elif res[t][0] != res[t][1]:
            err.append(f"prueba falla: {t} (esperado {res[t][0]}, motor {res[t][1]})")
    return r["id"], err


# ---------------------------------------------------------------- métodos deterministas (motor/metodos.py)
# Un método se libera si TODAS sus pruebas (TC-METODOS; TC-GLOBAL264 para pe_global_264) están aprobadas por Sergio y pasan, y todos los pasajes que
# citan la prueba y el resultado del método están aprobados y vienen de un documento verificado en el inventario.
# Métodos sin pruebas quedan sin liberar (no hacen fallar la puerta: no están declarados como activos).
def _num(x):
    return float(Fraction(x)) if isinstance(x, str) else float(x)


def _muros(e):
    return [{"id": f"m{i}", "piso": 1, "dir": e["direccion"], "x0": 0, "x1": Fraction(str(m["L"])), "y0": Fraction(str(m["y"])),
             "y1": Fraction(str(m["y"])), "L": Fraction(str(m["L"])), "t": Fraction(1, 10), "portante": True, "confinado": True}
            for i, m in enumerate(e["muros"])]


def _corre_metodo(nombre, e):
    """Llama el método con las entradas de la prueba y devuelve ({clave del esperado: valor}, [resultados R])."""
    import metodos as M
    est = lambda r, *k: ({"estado": r["estado"], **{x: (r["valor"] if x == "valor" else r["limite"]) for x in k}}, [r])
    if nombre == "co_simetria_E362":
        return est(M.co_simetria_E362(_muros(e), e["rect"], e["direccion"]), "valor")
    if nombre == "co_mismo_plano_E363":
        return est(M.co_mismo_plano_E363(_muros(e), e["direccion"]), "valor")
    if nombre == "co_separacion_columnas_E433":
        return est(M.co_separacion_columnas_E433(e["s"], e["t"], e["h"]), "limite")
    if nombre == "co_continuidad_E13411":
        return est(M.co_continuidad_E13411(e["L1"], e["L2"], e.get("llega_a_cubierta", True)), "valor")
    if nombre == "pe_espesor_191a":
        return est(M.pe_espesor_191a(e["t"], e["h"], e["zona"]), "limite")
    if nombre == "pe_separacion_columnas_201b":
        return est(M.pe_separacion_columnas_201b(e["s"], e["h_entre_horizontales"]), "limite")
    if nombre == "pe_esfuerzo_axial_191b":
        return est(M.pe_esfuerzo_axial_191b(e["Pm_MN"], e["L"], e["t"], e["h"], e["fm_MPa"]), "valor", "limite")
    if nombre == "pe_vm_263":
        return {"Vm_MN": M.pe_vm_263(e["vm_MPa"], Fraction(str(e["alpha"])), e["t"], e["L"], e["Pg_MN"], e["unidad"] == "silico")}, []
    if nombre == "pe_refuerzo_horizontal_271":
        return est(M.pe_refuerzo_horizontal_271(e["Vu"], e["Vm"], e["sigma_m_MPa"], e["fm_MPa"], e["pisos"]))
    if nombre == "pe_cortante_basal_E030":
        r = M.pe_cortante_basal_E030(e["Z"], e["S"], e["P_MN"], e["hn"], e["suelo"]); v = r["valor"]
        return {"T": v["T"], "C": v["C"], "R": v["R"], "V_MN": v["V"]}, [r]
    if nombre == "pe_cargas_muro":
        r = M.pe_cargas_muro(e["niveles"], e["L"], e["t"], e["h"], e["unidad"])
        return {k: r["valor"][k] for k in ("CM_kN", "CV_kN", "Pm_kN", "Pg_kN")}, [r]
    if nombre == "e060_ld, e060_ldg, e060_traslape":
        a = M.e060_ld(e["fy_MPa"], e["fc_MPa"], e["db_mm"], tabla=e["condiciones_tabla_12_1"])
        g = M.e060_ldg(e["fy_MPa"], e["fc_MPa"], e["db_mm"]); t = M.e060_traslape(a["valor"])
        return {"ld_mm": a["valor"], "ldg_mm": g["valor"], "traslape_clase_B_mm": t["valor"]}, [a, g, t]
    if nombre == "pe_relacion_Ec_Em":
        r = M.pe_relacion_Ec_Em(e["fc_MPa"], e["fm_MPa"], e["unidad"])
        return dict(r["valor"]), [r]
    if nombre == "e060_espesor_minimo":
        r = M.e060_espesor_minimo(e["luz_mm"], e["tipo"], e["apoyo"], e["fy_MPa"])
        return {"h_min_mm": r["valor"]}, [r]
    if nombre == "co_cortante_D10718":
        r = M.co_cortante_D10718(e["Vu_N"], e["Pu_N"], e["fm_MPa"], e["t_mm"], e["L_libre_mm"], e["L_total_mm"])
        return {"estado": r["estado"], "phiVn_N": r["limite"], "Vn_N": r["detalle"]["Vn_N"],
                "phiVn_con_L_total_N": r["detalle"]["phiVn_con_L_total_N"]}, [r]
    if nombre == "co_axial_bloque_ph_D10322":
        r = M.co_axial_bloque_ph_D10322(e["Pu_N"], e["fm_MPa"], e["t_mm"], e["L_total_mm"], e["pisos"], e["piso"])
        return {"estado": r["estado"], "Pu_sobre_Ae_MPa": r["valor"]}, [r]
    raise KeyError(nombre)


def _igual(esp, obt, c):
    """Estados: iguales. Números: tolerancia de la prueba; si no trae, relativa 5e-4 (esperados redondeados a 4 cifras)."""
    if isinstance(esp, str) and not any(ch.isdigit() for ch in esp):
        return esp == obt
    a, b = _num(esp), float(obt)
    if "tolerancia_mm" in c:
        return abs(a - b) <= c["tolerancia_mm"]
    return abs(a - b) <= max(c.get("tolerancia_relativa", 5e-4) * abs(a), 1e-9)


def revisa_metodos():
    """Devuelve {método: [errores]}; lista vacía = liberado."""
    casos = yaml.safe_load(open(RAIZ / "04_reglas" / "pruebas" / "TC-METODOS-plantilla.yaml", encoding="utf-8"))["pruebas"]
    aprob, inv = motor._pasajes_aprobados(), motor._inventario()
    doc = {}
    for f in (RAIZ / "04_reglas" / "pasajes").glob("*.yaml"):
        for p in yaml.safe_load(open(f, encoding="utf-8"))["pasajes"]:
            doc[p["pasaje_id"]] = p["doc_id"]
    out = {}
    for c in casos:
        err = out.setdefault(c["metodo"], [])
        if c.get("revision") != "aprobada":
            err.append(f"{c['id']}: prueba sin aprobar")
        try:
            obt, rs = _corre_metodo(c["metodo"], c["entradas"])
        except Exception as ex:
            err.append(f"{c['id']}: error al correr ({ex})"); continue
        for k, v in c["esperado"].items():
            if k not in obt:
                err.append(f"{c['id']}: el método no da '{k}'")
            elif not _igual(v, obt[k], c):
                err.append(f"{c['id']}: {k} esperado {v}, método {obt[k]}")
        citados = set(c["pasajes"]) | {p for r in rs for p in r["pasajes"]}
        for p in sorted(citados - aprob):
            err.append(f"{c['id']}: pasaje sin aprobar o inexistente {p}")
        for d in sorted({doc[p] for p in citados if p in doc and not inv.get(doc[p])}):
            err.append(f"{c['id']}: documento {d} no verificado en el inventario")
    # E.070 26.4 (motor/global_pe.py): sus casos viven en TC-GLOBAL264; mismas condiciones que los demás métodos
    import global_pe
    err = out.setdefault("pe_global_264", [])
    todos = global_pe.casos()
    if not todos:
        err.append("sin pruebas")
    for c in todos:
        if c.get("revision") != "aprobada":
            err.append(f"{c['id']}: prueba sin aprobar")
        try:
            err.extend(global_pe.compara(c)[1])
        except Exception as ex:
            err.append(f"{c['id']}: error al correr ({ex})")
    docs = {x.split("#")[0] for x in global_pe.PASAJES}
    err.extend(f"pasaje sin aprobar o inexistente {x}" for x in sorted(set(global_pe.PASAJES) - aprob))
    err.extend(f"documento {d} no verificado en el inventario" for d in sorted(docs) if not inv.get(d))
    # chequeos de planta de Colombia (motor/chequeos_co.py), con sus casos en TC-CHEQUEOS-CO
    import chequeos_co
    todos = chequeos_co.casos()
    for nombre in chequeos_co.CHEQUEOS:
        err = out.setdefault(nombre, [])
        mios = [c for c in todos if c["metodo"] == nombre]
        if not mios:
            err.append("sin pruebas")
        for c in mios:
            if c.get("revision") != "aprobada":
                err.append(f"{c['id']}: prueba sin aprobar")
            if not c.get("esperado"):
                err.append(f"{c['id']}: sin esperado")
                continue
            try:
                fallas, r = chequeos_co.compara(c)
            except Exception as ex:
                err.append(f"{c['id']}: error al correr ({ex})"); continue
            err.extend(fallas)
            err.extend(f"{c['id']}: pasaje sin aprobar o inexistente {x}" for x in sorted(set(r["pasajes"]) - aprob))
            docs = {x.split("#")[0] for x in r["pasajes"]}
            err.extend(f"{c['id']}: documento {d} no verificado en el inventario" for d in sorted(docs) if not inv.get(d))
    # piezas que preparan y resumen datos (motor/casos_tuberia.py), con sus casos en TC-TUBERIA
    import casos_tuberia
    todos = casos_tuberia.casos()
    for pieza, citados in casos_tuberia.PIEZAS.items():
        err = out.setdefault(f"pieza_{pieza}", [])
        mios = [c for c in todos if c["pieza"] == pieza]
        if not mios:
            err.append("sin pruebas")
        for c in mios:
            if c.get("revision") != "aprobada":
                err.append(f"{c['id']}: prueba sin aprobar")
            if not c.get("esperado"):
                err.append(f"{c['id']}: sin esperado")
                continue
            try:
                err.extend(casos_tuberia.compara(c))
            except Exception as ex:
                err.append(f"{c['id']}: error al correr ({ex})")
        err.extend(f"pasaje sin aprobar o inexistente {x}" for x in sorted(set(citados) - aprob))
    return {m: sorted(set(e)) for m, e in out.items()}


def main():
    reglas = sorted((RAIZ / "04_reglas").glob("[A-Z][A-Z]/R-*.yaml"))
    fallas = 0
    for ruta in reglas:
        rid, err = revisa(ruta)
        print(("LIBERADA " if not err else "BLOQUEADA ") + rid)
        for e in err:
            print("   ✗", e)
        fallas += bool(err)
    print(f"--- {len(reglas) - fallas}/{len(reglas)} reglas liberadas")
    met = revisa_metodos()
    for m, err in met.items():
        print(("LIBERADO método " if not err else "BLOQUEADO método ") + m)
        for e in err:
            print("   ✗", e)
    print(f"--- {sum(not e for e in met.values())}/{len(met)} métodos liberados")
    sys.exit(1 if fallas or any(met.values()) else 0)


if __name__ == "__main__":
    main()
