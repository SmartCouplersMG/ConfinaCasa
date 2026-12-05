"""Corre las pruebas independientes de Sergio contra el motor, sin modificar sus salidas esperadas.

Las pruebas usan los nombres de campo de las reglas (unificados el 29-nov), así que no hay adaptador.
Único caso especial: el campo `inventario` de una prueba reemplaza el estado de ese documento en el inventario real.
Si una prueba trae `zona` o `Aa` directos, se avisa: la regla los toma de las tablas decisorias.
Uso: python -I -X utf8 motor/correr_pruebas.py
"""
import sys
from pathlib import Path
import yaml
sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor

RAIZ = Path(__file__).resolve().parent.parent
PRUEBAS = RAIZ / "04_reglas" / "pruebas"


def avisos(e):
    return [f"{k} directo ignorado: la regla lo toma de la tabla decisoria" for k in ("zona", "Aa") if k in e]


def corre(archivo, fn, inv_key):
    inv_real = motor._inventario()
    out = []
    for c in yaml.safe_load(open(archivo, encoding="utf-8"))["pruebas"]:
        e = c["entradas"]
        inv = dict(inv_real)
        if "inventario" in e:
            inv[inv_key] = bool(e["inventario"].get(inv_key, {}).get("verificada"))
        out.append((c["id"], c["salida_esperada"], fn(e, inventario=inv), avisos(e)))
    return out


def main():
    lineas = []
    for _ in (0,):   # un solo modo: estado real de aprobaciones
        lineas.append("\n===== MODO ESTRICTO (estado real de aprobaciones) =====")
        tot = ok = 0
        for archivo, fn, key in ((PRUEBAS / "TC-PE-19.2b.yaml", motor.pe_19_2b, "E070-2006"),
                                 (PRUEBAS / "TC-CO-E.3.6.4.yaml", motor.co_e364, "NSR10-TituloE")):
            for cid, esp, r, notas in corre(archivo, fn, key):
                tot += 1; ok += (r["estado"] == esp)
                marca = "OK " if r["estado"] == esp else "DIF"
                extra = r.get("motivo") or ""
                if "base" in r:
                    extra = f"base={r['base']} falla={r['falla']} " + (f"S={r['S']} req={r['requerido']:.6f}" if "S" in r else f"Aa={r['Aa']} Mo={r['Mo']}")
                lineas.append(f"{marca} {cid:38} esperado={esp:20} motor={r['estado']:20} {extra}")
                for a in r.get("advertencias", []) + notas:
                    lineas.append(f"      · {a}")
        lineas.append(f"--- coinciden {ok}/{tot}")
    texto = "\n".join(lineas)
    print(texto)
    return texto


if __name__ == "__main__":
    texto = main()
    linea = [l for l in texto.splitlines() if l.startswith("--- coinciden")]
    ok, tot = (int(x) for x in linea[-1].split()[-1].split("/"))
    sys.exit(0 if tot and ok == tot else 1)
