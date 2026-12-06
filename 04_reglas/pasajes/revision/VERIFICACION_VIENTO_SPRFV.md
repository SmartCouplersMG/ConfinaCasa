# Verificación independiente — VIENTO_SPRFV.yaml (5-dic-2026)

Pasajes: `NSR10-TituloB#B.6.4.1.1-B.6.4.2.1`, `NSR10-TituloB#FiguraB.6.4-2-ps10` (y `E020-2006#12-muros`, que reutiliza
el texto ya aprobado de `E020-2006#12`).

Método: Claude transcribió la tabla desde las imágenes a 170 dpi (`NSR10-TituloB_p046/047/048.png`). Un subagente, sin
abrir el YAML ni el código, la transcribió de nuevo desde las mismas imágenes (ampliadas al 200 %) a un JSON. Un script
comparó las dos lecturas cifra por cifra.

Resultado:
- ps10, zonas A–D, caso 1, 5 velocidades × 6 filas de ángulo: 120 cifras, **0 diferencias**.
- λ, 10 alturas × 3 exposiciones: 30 cifras, **0 diferencias**.
- Caso 2: sin valores en A–D a 25° («----») e igual al caso 1 en A–D a 30–45°, en las dos lecturas.
- Texto de B.6.4.2.1.1, nota 7 y nota 10 (a): coinciden.

Para mirar al cotejar (no es una diferencia de lectura): en V = 33 m/s, 25°, caso 1, la tabla trae B = 0.08 y D = 0.09.
En las otras cuatro velocidades B = D en esa fila. Las dos lecturas ven lo mismo; se transcribe tal cual.

**Aprobados por Sergio el 6-dic-2026**, con las lecturas anotadas en `nota_lectura` de cada pasaje.
