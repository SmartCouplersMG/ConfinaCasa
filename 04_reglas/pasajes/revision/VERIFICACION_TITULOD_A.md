# Verificación contra imagen: TITULOD_A_ANALISIS.yaml (4-dic-2026)

Método: se releyó cada PNG de evidencia (200 dpi) y, para las tres ecuaciones, un recorte nuevo a 400 dpi
(D-55, D-60, A-47), y se comparó cifra por cifra y fórmula por fórmula contra `texto` y `formula_lectura`.
La verificación la hizo el mismo agente que redactó (no es ciega): conviene una segunda lectura de Sergio.

| Pasaje | Cifras y fórmulas revisadas | Diferencias | Corrección hecha |
|---|---|---|---|
| NSR10-TituloD#D.1.4.2 (D-2) | Sin cifras; texto completo | Ninguna | — |
| NSR10-TituloD#D.5.3.2 (D-35) | "6 veces el espesor" (T, I) y (L, Z, C); "La aleta no se deben" | Ninguna | — |
| NSR10-TituloD#D.5.4.1-D.5.4.5 (D-35 a D-37) | b = Ae/ℓw; Amv = Ae (perpendicular); Amv = bℓw (paralela); remisión D.4.5.10.1(b) | Ninguna | — |
| NSR10-TituloD#D.10.3.4 (D-55, D-53) | Am ≥ N·Aa·Ap/20; unidades m² de Am y Ap; definición de N | Ninguna | — |
| NSR10-TituloD#D.10.7.2 (D-57) | φ 0.65 / 0.85 / 0.85 / 0.50 | Ninguna | — |
| NSR10-TituloD#D.10.7.7 (D-60, D-53) | Vu ≤ φVn; Vn = (1/12 √f'm + Pu/(3Ae))·Amv ≤ (1/6)√f'm·Amv; unidades N, mm², MPa | Ninguna | — |
| NSR10-TituloA#A.3.6.7.1 (A-47, A-39) | 5 por ciento (0.05); Ax = [δmax/(1.2 δprom)]² ≤ 3.0 | La nota inicial decía "no se verificó si existe A.3.3.4.1" | Se buscó: A.3.3.4.1 no existe en el Título A (remisión del original); nota corregida |
| NSR10-TituloA#TablaA.3-6 (A-59; D.092 p. 6) | 1aP 1.2 < r ≤ 1.4, φp 0.9; 1bP r > 1.4, φp 0.8; 2P 15 %, 0.9; 3P 50 % y 50 %, 0.9; 4P 0.8; 5P 0.9; texto del D.092 "evaluada con Ax =1.0"; notas 1 y 2 | Ninguna | — |

Observaciones de la verificación (no son errores de transcripción):
- La página impresa del Título A coincide con la página PDF (A-47); el .md decía "impreso A-46".
- El Título D numera igual la ecuación D.10.3-1 (D-55) y la Tabla D.10.3-1 (D-54).
- `formula_lectura` de A.3.6.7.1 añade M_acc = Ax·Vx·e_acc, que es lectura de Claude (la norma no da esa fórmula);
  así está dicho en `nota_lectura`.
- Prueba numérica de la lectura de D.10.7-18 (f'm 4 MPa, Pu 50 kN, Ae = Amv = 360 000 mm²): Vn = 76 667 N; el
  tope (1/6)·2·360 000 = 120 000 N no rige. Solo comprueba que la expresión corre, no es un caso aprobado.
