# Hoja de revisión — `04_reglas/pasajes/SISMO_COMBINACIONES_CO.yaml` (4 pasajes, 4-dic-2026)

Transcritos desde la imagen. Verificación independiente: `VERIFICACION_SISMO_COMBINACIONES.md`, **4/4 sin diferencias
decisorias**. Las 2 observaciones de forma ya están corregidas: la formula_lectura trae ahora las 7 combinaciones, y la
nota aclara que el valor L0 = 1,8 kN/m² sale de B.4.2.1, que no está aprobado.

| # | Pasaje | Qué fija | Modificado por |
|---|---|---|---|
| 1 | A.3.1.1 (y A.3.0, Tabla A.1.3-1 paso 11) | E = Fs/R. Las fuerzas sísmicas de resistencia se obtienen dividiendo por R; las derivas se calculan con Fs, sin R. | — |
| 2 | A.4.4 | A.4.4.1 (a)–(g) y A.4.4.2 (a)–(d): análisis elástico con las Fs y cómo se usan sus resultados. | — |
| 3 | B.2.4.2 (id; numeral B.2.4.1-B.2.4.2) | 7 combinaciones. Las que llevan sismo son **1,2D + 1,0E + 1,0L** (B.2.4-5; en vivienda se permite **0,5L**, B.2.4.2.1) y **0,9D + 1,0E** (B.2.4-7). | **D.092/2011** reescribe B.2.4.2 completo: quita el +1,6H, la opción 1,4E a nivel de servicio y el 1,3W. El viento pasa a 1,0W / 0,5W. |
| 4 | D.10.2.1 | La mampostería confinada es **DMO**. Con esto queda confirmado el φr del literal A.3.3.8.2 (decisión D6). | — |

## Decisiones

- **C1 Pasaje duplicado.** `NSR10-TituloB#B.2.4.2`, de `CARGAS_CUBIERTA_CO.yaml` (memoria de correas, pendiente), tiene
  el mismo texto normativo. (Propuesta: aprobar este y dejar aquel como duplicado. Ese archivo es de otra sesión y no lo
  toco sin tu OK.)
- **C2 ±E.** La norma no escribe «±E». (Propuesta: evaluar cada combinación con el sismo en los dos sentidos y en las dos
  direcciones, A.3.6.3.)
- **C3 Pu del tope de compresión D.10.3.2.2 (Pu/Ae ≤ 0,15 f'm).** (Propuesta: usar la combinación de mayor compresión,
  B.2.4-5 con 0,5L. Para el cortante D.10.7-18 se mantiene 0,9·D, que es la decisión adoptada.)
