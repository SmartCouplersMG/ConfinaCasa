"""Aplica cada opción de mejora de muros que propuso el agente (respuesta_mejora_muros.json) al proyecto fijado y la
revisa con el motor (mismas columnas que propone el programa para el candidato). Imprime cuántos problemas quedan."""
import copy, json, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(RAIZ / "app"))
import servidor as S
D = Path(__file__).parent / "pedidos"
t = json.loads((D / "proyecto_fijado.json").read_text(encoding="utf-8").strip()); t = json.loads(t) if isinstance(t, str) else t
base = t["proyecto"]
ops = json.loads((D / "respuesta_mejora_muros.json").read_text(encoding="utf-8-sig"))["opciones"]

def aplica(p, cambios):
    p = copy.deepcopy(p); p.pop("confirmado", None); n = 0
    for c in cambios:
        a = c["accion"]
        if a == "muro_nuevo":
            n += 1; p["muros"].append({"id": f"MN{n}", "piso": c["piso"], **{k: c[k] for k in ("x0", "y0", "x1", "y1")}, "estructural": True, "origen": "usuario"})
        elif a == "quitar_muro":
            p["muros"] = [m for m in p["muros"] if m["id"] != c["muro"]]
        elif a in ("mover_vano", "cambiar_vano"):
            v = next(v for v in p["vanos"] if v["id"] == c["vano"])
            if a == "mover_vano": v.update({k: c[k] for k in ("x0", "y0", "x1", "y1")})
            else:
                horiz = v["y0"] == v["y1"]; k0, k1 = ("x0", "x1") if horiz else ("y0", "y1"); v[k1] = round(v[k0] + c["ancho"], 3)
    return p

def evalua(p):
    err = S._validar(p)[0]
    if err: return f"no válido: {err[:2]}"
    cols, *_ = S._proponer(p)
    h = S._hallazgos_con(p, cols)
    return None if h is None else (len(h), len(cols), sorted({k[0] for k in h}))

print("base:", evalua(base))
for o in ops:
    print(f"\n{o['nombre']}: {o['explicacion']}\n  cambios: {len(o['cambios'])}  ->", evalua(aplica(base, o["cambios"])))
