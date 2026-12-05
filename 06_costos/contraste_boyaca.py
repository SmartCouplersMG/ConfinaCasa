# -*- coding: utf-8 -*-
"""Contraste de nuestros costos unitarios contra una lista oficial colombiana.

    python -I -X utf8 06_costos/contraste_boyaca.py

Fuente: Gobernación de Boyacá, «Lista oficial de precios unitarios fijos de Obra Pública y de
consultoría», Resolución 092 del 3-ago-2022 (modifica la 053 de 2020), publicada en datos.gov.co
(ae7u-y7m2, CC BY-SA 4.0). Copia: 06_costos/_fuentes/boyaca/ (1.255 filas; 635 de EDIFICACIONES).
Las filas que se usan están en 06_costos/boyaca_referencia.csv. NO incluye A.I.U.

**Alcance (decisión de Sergio, 4-dic): VERIFICACIÓN INTERNA.** Este contraste no entra al flujo de la
app, no se le muestra al propietario y no dispara avisos. Se corre a mano cuando cambien los precios,
las dosificaciones o los rendimientos, y lo que se vigila es que las razones sigan donde están hoy:
muro de bloque N.º 5 ≈ 1,00 en material y ≈ 1,2 en mano de obra, concretos y morteros entre 0,8 y 1,0,
acero por encima de 1,0. Un salto fuera de ahí señala una rotura en la cadena cantidades → dosificación
→ precio.

Es de **2022**, así que:
  · su MANO DE OBRA se trae a 2026 con la razón del salario mínimo (1.750.905 / 1.000.000 = 1,751),
    que es la única escalera defendible que tenemos (el jornal colombiano se mueve con el mínimo);
  · su MATERIAL **no se escala**: no tenemos el índice. Por eso un precio nuestro que quede POR DEBAJO
    del material de Boyacá de 2022 es una señal de que lo estamos subestimando, no de que es barato.
"""
import sys, csv, io
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "06_costos"), str(RAIZ / "app")]

SMMLV = {2022: 1_000_000.0, 2026: 1_750_905.0}       # D.1724/2021 y D.1469/2025
ESC = SMMLV[2026] / SMMLV[2022]


def boyaca():
    p = RAIZ / "06_costos" / "boyaca_referencia.csv"
    return {r["item"]: r for r in csv.DictReader(io.open(p, encoding="utf-8"))}


def nuestros():
    """Costos unitarios nuestros, armados con las mismas piezas que usa la app."""
    import lista_compra as LC, mano_obra as MO
    pz = LC.precios("CO")
    dia = MO.costo_dia_co()

    def mat(filas):
        return sum(n * pz[i][0] for i, n, _u, _nv in filas if i in pz)

    def mo(clave):
        for c, _d, _u, (cap, op, of, pe), rend, _r in MO.PARTIDAS:
            if c == clave:
                return (cap * dia["capataz"] + op * dia["operario"] + of * dia["oficial"]
                        + pe * dia["peon"]) / rend
        raise KeyError(clave)

    out = {}
    out["MORTERO 1:4"] = (mat([(LC.MORTERO["CO"][4], LC.MORTERO["CO"][1] * LC.MORTERO["CO"][6], "", ""),
                               ("arena de pena lavada", LC.MORTERO["CO"][2], "", ""),
                               ("agua", LC.MORTERO["CO"][3], "", "")]), None)
    out["CONCRETO 1:2:2 24.5 MPa (3500 PSI)"] = (mat(LC.MEZCLAS[("CO", "1:2:2")][0]), None)
    out["CONCRETO CLASE D 21 MPa (3000 PSI)"] = (mat(LC.MEZCLAS[("CO", "1:2:3")][0]), None)
    out["SUMINISTRO FIGURADA Y AMARRE DE ACERO 60000 PSI 420 MPa"] = (
        pz["acero de refuerzo figurado"][0], mo("acero_hab") + mo("acero_col"))
    bls, ar, _f = LC.REVOQUE["tarrajeo"]
    out["PAÑETE LISO MUROS  1:5"] = (bls * (42.5 / 50) * pz["cemento gris bulto de 50 kg"][0]
                                     + ar * pz["arena de pena lavada"][0],
                                     mo("tar_int_p") + mo("tar_int_t"))
    out["PAÑETE LISO CULATAS  1:5"] = (out["PAÑETE LISO MUROS  1:5"][0],
                                       mo("tar_ext_p") + mo("tar_ext_t"))
    mor_m3 = 0.0206   # mortero de pega por m2 de muro de 0,12 m (cantidades.py, Bloque N.º 5)
    out["MURO EN BLOQUE No.5 E=0.12 MTS"] = (
        12.25 * pz["bloque de arcilla numero 5 Santafe"][0]
        + mor_m3 * (LC.MORTERO["CO"][1] * LC.MORTERO["CO"][6] * pz["cemento gris bulto de 50 kg"][0]
                    + LC.MORTERO["CO"][2] * pz["arena de pena lavada"][0]),
        mo("muro"))
    return out


def comparar():
    b, n = boyaca(), nuestros()
    print(f"Escalera de mano de obra 2022 → 2026: × {ESC:.3f} (salario mínimo). Material de Boyacá SIN escalar.\n")
    print(f"{'partida':46} {'u':3} {'MAT nuestro':>12} {'MAT Boy.2022':>12} {'rel':>6} "
          f"{'MO nuestra':>11} {'MO Boy.×1,75':>12} {'rel':>6}")
    filas = []
    for item, (mat, mo) in n.items():
        r = b[item]
        t, mb = float(r["total_2022_COP"]), float(r["mano_obra_2022_COP"])
        mat_b = t - mb
        mo_b = mb * ESC
        filas.append({"partida": item, "unidad": r["unidad"], "material_nuestro": round(mat),
                      "material_boyaca_2022": round(mat_b), "mano_obra_nuestra": None if mo is None else round(mo),
                      "mano_obra_boyaca_2026": round(mo_b)})
        print(f"{item[:46]:46} {r['unidad']:3} {mat:>12,.0f} {mat_b:>12,.0f} {mat / mat_b:>6.2f} "
              f"{'—' if mo is None else f'{mo:,.0f}':>11} {mo_b:>12,.0f} "
              f"{'—' if mo is None else f'{mo / mo_b:6.2f}':>6}")
    return filas


def _autoprueba():
    b = boyaca()
    assert len(b) >= 10, b
    # 1. en toda fila el valor de mano de obra es parte del total
    for r in b.values():
        assert 0 <= float(r["mano_obra_2022_COP"]) <= float(r["total_2022_COP"]), r
    filas = comparar()
    # 2. el acero: nuestro total (material + mano de obra) debe quedar por encima del de 2022
    ac = next(f for f in filas if f["partida"].startswith("SUMINISTRO"))
    assert ac["material_nuestro"] + ac["mano_obra_nuestra"] > ac["material_boyaca_2022"] + ac["mano_obra_boyaca_2026"] * 0.8
    print("\nautoprueba de contraste_boyaca: OK")


if __name__ == "__main__":
    _autoprueba()
