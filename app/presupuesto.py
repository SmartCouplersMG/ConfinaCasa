# -*- coding: utf-8 -*-
"""Presupuesto del proyecto fijado: materiales + mano de obra, total y costo por m² construido.

    python -I -X utf8 app/presupuesto.py        # autoprueba con la casa de ejemplo

Todo sale de las mismas piezas que ya usan los planos: `app/cantidades.py` (del modelo 3D) para las
cantidades, `06_costos/superficies.py` para encofrado y tarrajeo, `06_costos/lista_compra.py` para los
materiales y `06_costos/mano_obra.py` para el APU de mano de obra. Aquí no se calcula ningún precio
nuevo: se suma y se divide por el área construida.

NO es un presupuesto de obra. No lleva A.I.U. (administración, imprevistos y utilidad), equipo,
herramienta, transporte, instalaciones, acabados, carpintería, licencias ni impuestos; los precios del
CSV están todos en estado `pendiente`. El contraste contra la lista oficial de Boyacá
(`06_costos/contraste_boyaca.py`) es verificación interna y no se muestra aquí.
"""
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "06_costos"), str(RAIZ / "app")]

COBERTURA_MINIMA = 0.80   # fracción de insumos con precio por debajo de la cual no se da un total

# Qué insumos cubre cada línea de "no incluye" de lista_compra: la línea se queda solo si alguno de ellos
# no tiene precio en el CSV. Un insumo que esta casa no lleva (relleno de una losa maciza, correas de un
# techo de losa) tampoco está sin precio, así que su línea también desaparece.
CUBRE = {"clavos en Colombia": ("clavos de 3 pulgadas",),
         "aligeramiento del entrepiso": ("ladrillo de techo", "bloquelon", "perfil entrepiso"),
         "teja, correas": ("teja de cubierta", "perfil tubular")}


def _area_construida(p, resultado):
    import memoria as mem
    areas, nota = mem._areas(p, resultado or {})
    return sum(areas.values()), areas, nota


def presupuesto(p, resultado=None):
    import lista_compra as LC, mano_obra as MO, superficies as SUP
    from app import cantidades as C
    pais = p["pais"]
    q = C.cantidades(p)
    sup = SUP.superficies(p)
    mat = LC.lista(p, pais, cant=q)
    # teja, correas y aligeramiento: no están en lista_compra (no son concreto, acero ni ladrillo de muro) y salen
    # del mismo modelo 3D. Entran al total de materiales con el mismo cruce de precios del CSV.
    tarifa = LC.precios(pais)
    extra = C.cubierta_entrepiso(p)
    for f in extra["filas"]:
        pr = tarifa.get(f["insumo"])
        mat["filas"].append({"insumo": f["insumo"], "cantidad": f["cantidad"], "unidad": f["unidad"],
                             "precio_unitario": pr[0] if pr else None, "moneda": mat["moneda"],
                             "subtotal": round(f["cantidad"] * pr[0]) if pr else None,
                             "fuentes": [f["fuente"]], "grupo_lista": "Techo y entrepiso"})
        if pr:
            mat["total_con_precio"] += round(f["cantidad"] * pr[0])
        else:
            mat["sin_precio"].append(f["insumo"])
    mat["filas"].sort(key=lambda f: f["insumo"])
    mat["avisos"] = list(mat["avisos"]) + extra["avisos"]
    # Una línea de "no incluye" se quita salvo que alguno de sus insumos haya quedado SIN precio: la casa de
    # losa aligerada en Colombia no tiene precio del relleno, y callarlo haría ver la lista como completa.
    sin = set(mat["sin_precio"])
    yacubierto = [linea for linea, claves in CUBRE.items()
                  if not any(any(k in s for k in claves) for s in sin)]
    mat["no_incluye"] = [x for x in mat["no_incluye"] if not any(y in x for y in yacubierto)]
    mo = MO.mano_obra(p, pais, cant=q, sup=sup)
    area, areas, nota_area = _area_construida(p, resultado)

    con_precio = [f for f in mat["filas"] if f["subtotal"] is not None]
    cobertura = len(con_precio) / len(mat["filas"]) if mat["filas"] else 0.0
    estimable = cobertura >= COBERTURA_MINIMA and area > 0
    total = mat["total_con_precio"] + mo["total"]

    faltan = list(mat["no_incluye"]) + ["A.I.U. (administración, imprevistos y utilidad)"] + \
        [f"mano de obra de: {x}" for x in mo["falta_por_no_tener_cantidad"]]
    avisos = list(mat["avisos"])
    if nota_area:
        avisos.append("área construida: " + nota_area)
    if not estimable:
        avisos.append(f"solo {len(con_precio)} de {len(mat['filas'])} insumos tienen precio en "
                      f"06_costos/precios_insumos.csv: no se da un total de materiales ni un costo por m².")
    inf = sorted({f["insumo"] for f in con_precio if (tarifa.get(f["insumo"]) or ("", "", "", ""))[3].startswith("INFERIDO")})
    if inf:
        avisos.append(f"{len(inf)} de los {len(con_precio)} precios usados están INFERIDOS del otro país con el "
                      f"factor del CSV (±25 %), no vienen de una lista de precios: {', '.join(inf)}.")

    area = round(area, 2)   # el por m2 se divide por el area que se publica, para que cuadre a la vista
    return {"pais": pais, "moneda": mat["moneda"], "area_construida_m2": area,
            "area_por_piso_m2": {int(k): round(v, 2) for k, v in areas.items()},
            "estimable": estimable, "cobertura_precios": round(cobertura, 3),
            "materiales_total": mat["total_con_precio"], "mano_obra_total": mo["total"],
            "mano_obra_por_grupo": mo["por_grupo"], "dias_cuadrilla": mo["dias_cuadrilla"],
            "total": total if estimable else None,
            "por_m2": round(total / area) if estimable else None,
            "materiales": mat, "mano_obra": mo, "superficies": sup,
            "no_incluye": faltan, "avisos": avisos,
            "advertencia": ("ESTIMACIÓN de referencia, sin aprobar y sin A.I.U. Sirve para saber el orden de "
                            "magnitud y para comparar alternativas del mismo plano, no para contratar ni para "
                            "pedir un crédito. Los precios del CSV están todos en estado 'pendiente'.")}


# --------------------------------------------------------------------------------------- memoria de presupuesto
CSS = """body{font:13px/1.5 system-ui,Segoe UI,Roboto,sans-serif;color:#17242c;margin:0;background:#eef2f4}
main{max-width:980px;margin:0 auto;background:#fff;padding:28px 34px 60px}h1{font-size:22px;margin:0 0 4px}
h2{font-size:16px;margin:26px 0 8px;border-bottom:2px solid #1f6f8b;padding-bottom:3px}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:12.5px}
th,td{border:1px solid #cfd8dd;padding:4px 7px;text-align:left}th{background:#eef2f4}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}tr.tot td{font-weight:700;background:#f6f9fa}
.av{background:#fff6e5;border-left:4px solid #d08a1d;padding:8px 12px;margin:10px 0;font-size:12.5px}
.gr{background:#eef2f4;border-radius:10px;padding:14px 18px;margin:12px 0;display:flex;gap:28px;flex-wrap:wrap}
.gr div{min-width:150px}.gr b{display:block;font-size:22px}.mut{color:#5b6b75;font-size:12px}
@media print{body{background:#fff}main{max-width:none;padding:0}}"""


def _mon(v, m):
    if v is None:
        return "—"
    n = f"{v:,.2f}" if 0 < v < 10 else f"{v:,.0f}"   # el ladrillo peruano sale a menos de 1 sol la pieza
    return n.replace(",", "@").replace(".", ",").replace("@", ".") + " " + m


# ------------------------------------------------------------------------------------------ lista de compras
# A qué sirve cada insumo, para que el propietario lea la lista por viajes a la ferretería y no por insumo suelto.
GRUPOS = (
    ("Cemento, arena, grava y agua (concreto y mezclas)",
     ("cemento", "arena", "grava", "triturado", "hormigon", "piedra", "agua")),
    ("Acero y alambre", ("acero", "alambre")),
    ("Ladrillo o bloque", ("bloque", "ladrillo")),
    ("Encofrado (formaleta y clavos)", ("formaleta", "madera", "clavo")),
    ("Techo y entrepiso", ()),              # lo llena cubierta_entrepiso, no lista_compra
)
# Los nombres del CSV son claves de cruce: van sin tildes y con la unidad pegada. Aquí se escriben como los lee
# el propietario. El CSV no se toca, para no romper el cruce con 06_costos/lista_compra.py.
NOMBRES = {
    "cemento Portland bolsa de 42.5 kg": "Cemento Portland (bolsa de 42,5 kg)",
    "cemento gris bulto de 50 kg": "Cemento gris (bulto de 50 kg)",
    "arena de pena lavada": "Arena de peña lavada",
    "arena gruesa": "Arena gruesa", "arena fina": "Arena fina",
    "grava o triturado": "Grava o triturado",
    "piedra chancada de 1/2 pulgada": "Piedra chancada de ½\"",
    "piedra grande para cimiento": "Piedra grande para el cimiento",
    "piedra rajon o media zonga": "Piedra rajón (media zonga)",
    "hormigon": "Hormigón (arena y piedra ya mezcladas)",
    "agua": "Agua",
    "acero de refuerzo figurado": "Acero de refuerzo, figurado",
    "acero corrugado fy 4200": "Acero corrugado fy 4.200 kg/cm²",
    "alambre negro calibre 18": "Alambre negro calibre 18",
    "alambre negro numero 16": "Alambre negro n.º 16",
    "alambre negro numero 8": "Alambre negro n.º 8",
    "malla electrosoldada": "Malla electrosoldada",
    "bloque de arcilla numero 5 Santafe": "Bloque de arcilla n.º 5 (Santafé)",
    "ladrillo King Kong": "Ladrillo King Kong",
    "ladrillo para techo": "Ladrillo para techo",
    "formaleta o madera de encofrado": "Formaleta (alquiler de madera de encofrado)",
    "tabla otobo para formaleta": "Tabla de otobo para formaleta",
    "madera para encofrado": "Madera para encofrado",
    "clavos de 3 pulgadas": "Clavos de 3\"",
    "cal hidratada": "Cal hidratada",
    "teja de cubierta": "Teja de la cubierta",
    "ladrillo de techo": "Ladrillo de techo (relleno del entrepiso)",
    "perfil entrepiso placafacil": "Perfil entrepiso PlacaFácil de 90 mm",
    "bloquelon": "Bloquelón de 80 × 22,8 × 7,7 cm",
    "perfil tubular para correa": "Perfil tubular para las correas del techo",
    "concreto premezclado 21 MPa": "Concreto premezclado de 21 MPa",
}
# Para un insumo que todavía no esté en el mapa: al menos las palabras que el CSV escribe sin tilde.
TILDES = (("pena", "peña"), ("numero", "n.º"), ("hormigon", "hormigón"), ("Santafe", "Santafé"),
          ("rajon", "rajón"), ("peon", "peón"), ("pulgadas", "pulg."))


# Lo que la lista no cubre, dicho como se lo diría un maestro al dueño. El texto técnico queda en no_incluye_tecnico.
CLARO = {
    "mano de obra y equipo":
        "La mano de obra: el maestro y los ayudantes, y el alquiler de mezcladora y herramienta.",
    "clavos en Colombia (el IDU no los lista)":
        "El precio de los clavos: la cantidad sí está en la lista, pero no tenemos cuánto valen.",
    "aligeramiento del entrepiso (PlacaFácil, bloquelón o ladrillo de techo)":
        "El precio de las piezas que rellenan el entrepiso (ladrillo de techo, bloquelón o placa prefabricada): "
        "la cantidad sí está en la lista, pero no tenemos cuánto valen.",
    "malla del contrapiso": "La malla del piso de concreto que va sobre el terreno.",
    "teja, correas y cuchillas de la cubierta":
        "El techo: la teja, las correas que la sostienen y las cuchillas de los muros.",
    "transporte, instalaciones, acabados, carpintería":
        "El acarreo hasta la obra, el agua y la luz, los pisos y la pintura, y las puertas y ventanas.",
    "gastos generales, utilidad e impuestos (IVA/IGV)":
        "Lo que cobra quien construye (su administración y su ganancia) y los impuestos (IVA o IGV).",
}


def _bonito(insumo):
    """Nombre del insumo como lo lee el propietario; si no está en el mapa, al menos con sus tildes."""
    if insumo in NOMBRES:
        return NOMBRES[insumo]
    n = insumo
    for a, b in TILDES:
        n = n.replace(a, b)
    return n[:1].upper() + n[1:]


ENTERAS = ("bulto", "bolsa", "unidad", "kg", "p2", "litro")   # se venden por pieza: la compra se redondea arriba


def _comprar(cantidad, unidad):
    """Cuánto hay que comprar: nadie vende 166,5 bultos. Siempre hacia arriba, nunca por debajo de lo que pide la casa."""
    if unidad in ENTERAS:
        return float(math.ceil(cantidad))
    return math.ceil(cantidad * 10) / 10          # m3, m2-mes: al decímetro, también hacia arriba


def lista_compras(p, pre=None, resultado=None):
    """Las mismas filas de materiales del presupuesto, agrupadas por viaje y con la cantidad que se compra."""
    pre = pre or presupuesto(p, resultado)
    grupos, vistos, total, falta = [], set(), 0, False
    for titulo, claves in GRUPOS + (("Otros", ()),):
        filas = []
        for f in pre["materiales"]["filas"]:
            n = f["insumo"].lower()
            if f["insumo"] in vistos:
                continue
            g = f.get("grupo_lista")                       # techo y entrepiso vienen marcados desde el presupuesto
            if g == titulo or (not g and (any(k in n for k in claves) or (not claves and titulo == "Otros"))):
                comprar = _comprar(f["cantidad"], f["unidad"])
                # el precio del CSV puede venir por otra unidad de venta (el ladrillo peruano, por millar):
                # el costo se escala desde el subtotal que ya calculó lista_compra, no del precio unitario.
                costo = precio = None
                if f["subtotal"] is not None and f["cantidad"] > 0:
                    costo = round(f["subtotal"] * comprar / f["cantidad"])
                    precio = f["subtotal"] / f["cantidad"]
                if costo is None:
                    falta = True
                else:
                    total += costo
                filas.append({**{k: f[k] for k in ("insumo", "cantidad", "unidad")},
                              "nombre": _bonito(f["insumo"]), "precio_unitario": precio,
                              "comprar": comprar, "costo": costo})
                vistos.add(f["insumo"])
        if filas:
            # el subtotal suma lo que sí tiene precio y dice si falta alguno: esconderlo entero tapa lo que sí se sabe
            grupos.append({"grupo": titulo, "filas": filas,
                           "subtotal": (sum(x["costo"] for x in filas if x["costo"] is not None)
                                        if any(x["costo"] is not None for x in filas) else None),
                           "faltan_precios": [x["insumo"] for x in filas if x["costo"] is None]})
    otro = "Perú" if pre["pais"] == "CO" else "Colombia"   # la lista de no_incluye es común a los dos países
    fuera = [x for x in pre["materiales"]["no_incluye"] if otro not in x]
    return {"pais": pre["pais"], "moneda": pre["moneda"], "grupos": grupos,
            "total_comprado": total, "incompleto": falta, "sin_precio": pre["materiales"]["sin_precio"],
            "no_incluye": [CLARO.get(x, x) for x in fuera], "no_incluye_tecnico": fuera,
            "extra_nota": "El concreto y el acero de la losa (torta o maciza, malla y viguetas) ya van en el "
                          "concreto y en el acero; aquí solo va lo que no es ninguno de los dos.", "avisos": pre["materiales"]["avisos"],
            "nota_redondeo": ("Las cantidades se redondean hacia arriba a la unidad de venta, así que este total "
                              "queda un poco por encima del de la memoria de presupuesto, que usa la cantidad exacta.")}


def html_compras(p, pre=None, resultado=None):
    """Lista de compras imprimible: una fila por insumo, con casilla para marcar lo que ya se compró."""
    pre = pre or presupuesto(p, resultado)
    L = lista_compras(p, pre)
    m, e = L["moneda"], []
    a = e.append
    a(f"<!DOCTYPE html><html lang=es><meta charset=utf-8><title>Lista de compras de materiales</title>"
      f"<style>{CSS}td.c{{width:26px;text-align:center;font-size:15px}}</style><main>")
    a("<h1>Lista de compras de materiales</h1>")
    a(f"<p class=mut>{'Colombia' if L['pais'] == 'CO' else 'Perú'} · área construida "
      f"{pre['area_construida_m2']:,.2f} m² · solo la estructura que dibujan los planos</p>")
    a(f"<div class=av><b>Qué es esto.</b> {pre['advertencia']} No incluye la mano de obra. "
      "Lleve esta lista a su ferretería y pida que le coticen: los precios de aquí son de referencia.</div>")
    if not L["incompleto"]:
        a(f"<div class=gr><div>Materiales, comprando por unidad de venta<b>{_mon(L['total_comprado'], m)}</b></div></div>")
    else:
        a(f"<div class=gr><div>Lo que sí tiene precio<b>{_mon(L['total_comprado'], m)}</b></div>"
          f"<div class=mut>Faltan los precios de: {', '.join(_bonito(x) for x in L['sin_precio'])}. "
          "Pregúntelos en su ferretería y súmelos a mano.</div></div>")
    for g in L["grupos"]:
        a(f"<h2>{g['grupo']}</h2>")
        if g["grupo"] == "Techo y entrepiso":
            a(f"<p class=mut>{L['extra_nota']}</p>")
        a("<table><tr><th class=c>✓</th><th>Material</th><th class=n>Lo que pide la casa</th>"
          "<th class=n>Qué comprar</th><th class=n>Precio</th><th class=n>Costo</th></tr>")
        for f in g["filas"]:
            u = (f["unidad"].replace("m2-mes", "m² por mes").replace("m3", "m³")
                 .replace("m2", "m²").replace("p2", "pie tablar"))
            a(f"<tr><td class=c>☐</td><td>{f['nombre']}</td>"
              f"<td class=n>{f['cantidad']:,.2f} {u}</td>"
              f"<td class=n><b>{f['comprar']:,.1f} {u}</b></td>"
              f"<td class=n>{_mon(f['precio_unitario'], m)}</td>"
              f"<td class=n>{_mon(f['costo'], m)}</td></tr>")
        if not g["faltan_precios"]:
            falta_g = ""
        elif len(g["faltan_precios"]) == len(g["filas"]):
            falta_g = " · todavía no tenemos precios de este grupo"
        else:
            falta_g = " · sin el precio de " + ", ".join(_bonito(x) for x in g["faltan_precios"])
        a(f"<tr class=tot><td colspan=5>Subtotal{falta_g}</td><td class=n>{_mon(g['subtotal'], m)}</td></tr></table>")
    a(f"<p class=mut>{L['nota_redondeo']}</p>")
    for x in L["avisos"]:
        a(f"<div class=av>{x}</div>")
    a("<h2>Qué no está en esta lista</h2><ul>" + "".join(f"<li>{x}</li>" for x in L["no_incluye"]) + "</ul>")
    a("<p class=mut>Para ver de dónde sale cada cantidad y cada precio, abra la memoria de presupuesto.</p>")
    a("</main>")
    return chr(10).join(e)


def html(p, pre=None, resultado=None):
    """Memoria de presupuesto: de dónde sale cada cifra, insumo por insumo y partida por partida."""
    import lista_compra as LC
    pre = pre or presupuesto(p, resultado)
    m, e = pre["moneda"], []
    a = e.append
    a(f"<!DOCTYPE html><html lang=es><meta charset=utf-8><title>Memoria de presupuesto</title>"
      f"<style>{CSS}</style><main>")
    a("<h1>Memoria de presupuesto</h1>")
    a(f"<p class=mut>{'Colombia' if pre['pais'] == 'CO' else 'Perú'} · área construida "
      f"{pre['area_construida_m2']:,.2f} m² ("
      + ", ".join(f"piso {k}: {v:,.2f} m²" for k, v in sorted(pre["area_por_piso_m2"].items())) + ")</p>")
    a(f"<div class=av><b>Qué es esto.</b> {pre['advertencia']}</div>")
    a("<div class=gr>"
      f"<div>Materiales<b>{_mon(pre['materiales_total'], m)}</b></div>"
      f"<div>Mano de obra<b>{_mon(pre['mano_obra_total'], m)}</b></div>"
      f"<div>Total<b>{_mon(pre['total'], m)}</b></div>"
      f"<div>Por m² construido<b>{_mon(pre['por_m2'], m)}</b></div></div>")

    a("<h2>1. De dónde salen las cantidades</h2><p>Las mismas que dibujan los planos: el despiece del "
      "modelo 3D (<code>app/cantidades.py</code>) para concreto, acero, ladrillo y mortero, y las "
      "superficies de las mismas piezas (<code>06_costos/superficies.py</code>) para encofrado y "
      "tarrajeo. Ninguna se mide aparte.</p>")
    s = pre["superficies"]
    a("<table><tr><th>Concepto</th><th class=n>Cantidad</th><th>Regla</th></tr>")
    for k, v, u, r in (("Encofrado", s["encofrado_total_m2"], "m²", s["reglas"]["columna"]),
                       ("Muro por tarrajear", s["muro_interior_m2"] + s["muro_exterior_m2"], "m²", s["reglas"]["tarrajeo"]),
                       ("Cielo raso", s["cielo_raso_m2"], "m²", s["reglas"]["cielo_raso"]),
                       ("Derrames", s["derrames_ml"], "ml", s["reglas"]["derrames"])):
        a(f"<tr><td>{k}</td><td class=n>{v:,.2f} {u}</td><td class=mut>{r}</td></tr>")
    a("</table>")

    a("<h2>2. Materiales</h2>")
    a("<table><tr><th>Insumo</th><th class=n>Cantidad</th><th>Unidad</th><th class=n>Precio</th>"
      "<th class=n>Subtotal</th><th>Fuente del factor</th></tr>")
    for f in pre["materiales"]["filas"]:
        a(f"<tr><td>{f['insumo']}</td><td class=n>{f['cantidad']:,.2f}</td><td>{f['unidad']}</td>"
          f"<td class=n>{'sin precio' if f['precio_unitario'] is None else format(f['precio_unitario'], ',.0f')}</td>"
          f"<td class=n>{'—' if f['subtotal'] is None else format(f['subtotal'], ',.0f')}</td>"
          f"<td class=mut>{'; '.join(f['fuentes'])[:150]}</td></tr>")
    a(f"<tr class=tot><td colspan=4>Materiales con precio</td><td class=n>"
      f"{pre['materiales_total']:,.0f}</td><td></td></tr></table>")

    a("<h2>3. Mano de obra</h2><p>Por partida: "
      "<code>(Σ obreros × costo día-hombre) ÷ rendimiento × cantidad</code>. "
      + ("El jornal es el del IDU, que ya trae el factor prestacional, escalado 8/7 porque su jornal es "
         "de 7 h y los rendimientos de 8 h." if pre["pais"] == "CO" else
         "El costo día-hombre se arma con la estructura de CAPECO: básica + BUC + leyes y beneficios "
         "sociales + movilidad + overol.") +
      " Los rendimientos son de CAPECO (Lima y Callao), de cuadrilla de edificio"
      + (", también en Colombia: no hay fuente colombiana de rendimientos de vivienda (el visor del IDU solo "
         "trae análisis de obra vial y la lista de Boyacá publica precios, no rendimientos). Decidido por "
         "Sergio el 5-dic-2026." if pre["pais"] == "CO" else ".") + "</p>")
    a("<table><tr><th>Partida</th><th>Grupo</th><th class=n>Cantidad</th><th>u</th><th class=n>Rend./día</th>"
      "<th class=n>Días</th><th class=n>Costo unitario</th><th class=n>Subtotal</th></tr>")
    for f in pre["mano_obra"]["filas"]:
        a(f"<tr><td>{f['partida']}</td><td>{f['grupo']}</td><td class=n>{f['cantidad']:,.2f}</td>"
          f"<td>{f['unidad']}</td><td class=n>{f['rendimiento']:,.0f}</td><td class=n>{f['dias_cuadrilla']:,.2f}</td>"
          f"<td class=n>{f['costo_unitario']:,.0f}</td><td class=n>{f['subtotal']:,.0f}</td></tr>")
    g = pre["mano_obra_por_grupo"]
    for k in sorted(g):
        a(f"<tr><td colspan=7>Subtotal {k}</td><td class=n>{g[k]:,.0f}</td></tr>")
    a(f"<tr class=tot><td colspan=5>Total mano de obra</td><td class=n>{pre['dias_cuadrilla']:,.1f}</td>"
      f"<td></td><td class=n>{pre['mano_obra_total']:,.0f}</td></tr></table>")

    a("<h2>4. Qué NO incluye</h2><ul>")
    for x in pre["no_incluye"]:
        a(f"<li>{x}</li>")
    a("</ul>")
    if pre["avisos"]:
        a("<h2>5. Avisos</h2>")
        for x in pre["avisos"]:
            a(f"<div class=av>{x}</div>")
    a("<h2>6. Base de los factores</h2><ul>")
    for k, v in LC.DECISIONES.items():
        a(f"<li><b>{k}:</b> {v} <span class=mut>(decidido por Sergio el 4-dic-2026)</span></li>")
    for k, v in pre["mano_obra"].get("decisiones", {}).items():
        a(f"<li><b>{k}:</b> {v} <span class=mut>(decidido por Sergio el 5-dic-2026)</span></li>")
    a("</ul><p class=mut>Precios: ver <code>06_costos/precios_insumos.csv</code>, todos en estado "
      "«pendiente». Rendimientos: <code>06_costos/rendimientos_PE.yaml</code>. El detalle de las fuentes "
      "y sus límites está en <code>06_costos/INVESTIGACION_COSTOS.md</code>.</p>")
    a("</main></html>")
    return "".join(e)


def _autoprueba():
    import modelo3d as M, mano_obra as MO
    for pais in ("CO", "PE"):
        p = M.ejemplo(pais)
        r = presupuesto(p)
        assert r["area_construida_m2"] > 0
        # 1. el total es materiales + mano de obra, y el por m2 es ese total sobre el area
        if r["estimable"]:
            assert r["total"] == r["materiales_total"] + r["mano_obra_total"]
            assert abs(r["por_m2"] - r["total"] / r["area_construida_m2"]) <= 1
        else:
            assert r["total"] is None and r["por_m2"] is None
        h = html(p, r)
        assert h.startswith("<!DOCTYPE html>") and "Memoria de presupuesto" in h
        # la memoria dice de donde salen los rendimientos; la pantalla del 3D no (decision de Sergio 5-dic)
        assert "CAPECO (Lima y Callao)" in h, "la memoria no declara el origen de los rendimientos"
        if pais == "CO":
            assert "no hay fuente colombiana de rendimientos" in h, "falta el motivo en Colombia"
        for k in MO.DECISIONES if pais == "CO" else {}:
            assert k in h, k
        # 2. toda fila de mano de obra y de material aparece en la memoria
        for f in r["mano_obra"]["filas"]:
            assert f["partida"] in h, f["partida"]
        for f in r["materiales"]["filas"]:
            assert f["insumo"] in h, f["insumo"]
        # 3. lista de compras: cada insumo una sola vez, nunca se compra menos de lo que pide la casa
        L = lista_compras(p, r)
        filas = [f for g in L["grupos"] for f in g["filas"]]
        # todo material del presupuesto está en la lista, y además lo del techo y el entrepiso
        tech = [f["insumo"] for x in L["grupos"] if x["grupo"] == "Techo y entrepiso" for f in x["filas"]]
        assert sorted(f["insumo"] for f in filas) == sorted(f["insumo"] for f in r["materiales"]["filas"])
        assert tech and any("teja" in x for x in tech)
        for f in filas:
            assert f["comprar"] >= f["cantidad"] - 1e-9, f["insumo"]
            assert (f["costo"] is None) == (f["precio_unitario"] is None)
        assert L["incompleto"] == bool(r["materiales"]["sin_precio"])
        # redondear hacia arriba nunca puede dar menos que la cantidad exacta del presupuesto
        if not L["incompleto"]:
            assert L["total_comprado"] >= r["materiales_total"]
        hc = html_compras(p, r)
        assert "Lista de compras" in hc and all(f["nombre"] in hc for f in filas)
        # lo que no cubre la lista se dice en lenguaje de propietario, una línea por línea técnica
        assert len(L["no_incluye"]) == len(L["no_incluye_tecnico"])
        assert all(x in CLARO.values() for x in L["no_incluye"]), L["no_incluye"]
        feo = ("pena ", "numero", "hormigon", "Santafe", "rajon")      # el CSV los escribe sin tilde
        assert not any(x in f["nombre"] for f in filas for x in feo), [f["nombre"] for f in filas]
        print(f"{pais}: lista de compras · {len(L['grupos'])} grupos, {len(filas)} insumos, "
              f"comprado {L['total_comprado']:,.0f} {L['moneda']}, incompleto={L['incompleto']}")
        print(f"{pais}: {r['area_construida_m2']:,.2f} m² · materiales {r['materiales_total']:,.0f} + "
              f"mano de obra {r['mano_obra_total']:,.0f} = {r['total'] and format(r['total'], ',.0f')} "
              f"{r['moneda']} · por m² {r['por_m2'] and format(r['por_m2'], ',.0f')} · "
              f"estimable={r['estimable']} (cobertura {r['cobertura_precios']:.0%})")
    # 4. no es solo para la casa de ejemplo: corre con cualquier planta, y lo que "no incluye" sigue a la casa
    import copy, proyecto as PRO

    def _1piso(pais):
        q = copy.deepcopy(M.ejemplo(pais))
        q["pisos"] = 1
        for k in ("muros", "vanos", "columnas"):
            q[k] = [x for x in q[k] if x["piso"] == 1]
        q["niveles"] = {"1": q["niveles"]["1"]}
        return q

    incl = _1piso("CO")
    incl["muros_inclinados"] = [{"id": "I1", "piso": 1, "x0": 0.0, "y0": 4.0, "x1": 3.0, "y1": 8.0,
                                 "estructural": True, "origen": "cota"}]
    variados = [
        ("1 piso", _1piso("CO")), ("1 piso", _1piso("PE")),
        ("techo de losa", dict(M.ejemplo("CO"), tipo_cubierta="losa_concreto")),
        ("losa maciza", dict(M.ejemplo("CO"), losa={"tipo": "maciza", "h_mm": 120, "luz_mm": 4000, "apoyo": "simple"})),
        ("losa aligerada", dict(M.ejemplo("CO"), losa_aligerada={"placa_mm": 50, "vigueta_mm": 100, "separacion_mm": 400})),
        ("muro inclinado", incl),
        ("cubierta en L", dict(M.ejemplo("CO"), cubierta_contorno=[[0, 0], [6, 0], [6, 6], [3, 6], [3, 8], [0, 8]])),
    ]
    for nombre, q in variados:
        err, _ = PRO.validar(q)
        assert not err, (nombre, err[:3])
        r = presupuesto(q)
        assert r["area_construida_m2"] > 0 and r["materiales_total"] > 0 and r["mano_obra_total"] > 0, nombre
        falta = " · ".join(r["no_incluye"])
        hay_losa = q["pisos"] > 1 or q.get("tipo_cubierta") == "losa_concreto"
        aligera = hay_losa and M._tipo_losa(q)[0] != "maciza"
        # no se le nombra al dueño lo que su casa no lleva
        assert ("cuchillas" in falta) == (q.get("tipo_cubierta", "liviana") == "liviana"), nombre
        assert ("mano de obra de: aligeramiento" in falta) == aligera, nombre
        # la línea del relleno del entrepiso se queda SOLO si ese insumo no tiene precio
        sinp = r["materiales"]["sin_precio"]
        assert ("aligeramiento del entrepiso (PlacaF" in falta) == any(
            k in s for s in sinp for k in ("ladrillo de techo", "bloquelon", "perfil entrepiso")), (nombre, sinp)
        print(f"  {nombre:16} {q['pais']} · {r['area_construida_m2']:6.2f} m² · "
              f"{r['total'] and format(r['total'], ',.0f') or 'sin total'} {r['moneda']}"
              f"{' · por m² ' + format(r['por_m2'], ',.0f') if r['por_m2'] else ''}")
    print("autoprueba de presupuesto: OK")


if __name__ == "__main__":
    _autoprueba()
