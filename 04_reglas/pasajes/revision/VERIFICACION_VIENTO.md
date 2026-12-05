# Verificación independiente — `04_reglas/pasajes/VIENTO_CUBIERTA.yaml` (6 pasajes)

Fecha: 3-dic-2026. Verificador: subagente de Claude (Opus), ciego respecto de `motor/` y `app/`.
Método: cada página fuente renderizada con PyMuPDF (170 dpi; recorte a 250 dpi para las zonas de la Fig. B.6.4-3) y
leída como imagen; comparación de cifra por cifra, fórmula por fórmula y numeral por numeral contra `texto` y `tabla`.
Para la tabla pnet10 se hizo además un cotejo mecánico de las 36 filas de cubierta contra la capa de texto de la pág. 50
(coinciden 36/36, salvo las dos erratas de impresión que el pasaje ya declara).
El YAML no se modificó. Imágenes usadas: `revision/VERIF_VIENTO_*.png` (19 archivos).

Documentos: `02_corpus/29_NSR-10_Titulo-B_Cargas.pdf` (pág. impresa B-n = pág. PDF n + 6, confirmado);
`G:/My Drive/03_CORPUS/01_Normas/01-NSR-10/02-Ley-y-Decretos/Decreto-340-del-13_02_2012.pdf` pág. 5 (impresa 2/12);
`02_corpus/25_E020-2006_Cargas.pdf` = `02_corpus/_cotejo_E020/MVCS_E020.pdf` (mismo sha256 94a80fbb…, confirmado);
`02_corpus/_cotejo_E070/MVCS_RNE.pdf` págs. PDF 210 y 212 (impresas 208 y 210).

## Resumen

| Pasaje | Resultado |
|---|---|
| NSR10-TituloB#B.6.1.3 | **OK** |
| NSR10-TituloB#B.6.4.1.2-B.6.4.2.2 | **OK** (1 observación sobre la `nota_lectura`) |
| NSR10-TituloB#FiguraB.6.4-1-D340 | **OK** |
| NSR10-TituloB#FiguraB.6.4-3-pnet10 | **OK** (180 pares +/− y 6 filas de λ idénticos) |
| NSR10-TituloB#TablaB.6.5-1 | **OK** |
| E020-2006#12 | **OK** (cotejado también con la compilación MVCS; diferencias solo de forma) |

**Diferencias decisorias: 0.**

## 1. NSR10-TituloB#B.6.1.3 — OK

Evidencia: `VERIF_VIENTO_NSR10-B_p027_B.6.1.3.png` (PDF 27, B-21).
B.6.1.3, B.6.1.3.1 (0.40 kN/m² × área proyectada en plano vertical normal al viento) y B.6.1.3.2 (presión neta
0.40 kN/m² "actuando en cualquier dirección normal a la superficie") coinciden literalmente. Cifra 0.40 kN/m² ✓.

## 2. NSR10-TituloB#B.6.4.1.2-B.6.4.2.2 — OK

Evidencia: `VERIF_VIENTO_NSR10-B_p028_area-efectiva.png` (B-22), `..._p032_B.6.4.1.2-B.6.4.2.2.png` (B-26),
`..._p033_pnet10-minimos-B.6.5.4.png` (B-27), `..._p049_FigB.6.4-3-notas.png` (B-43).

- «Área efectiva» (B-22): literal; "ancho efectivo que no debe ser menor que un tercio de la longitud del tramo" ✓.
- B.6.4.1.2 (a) h ≤ 18.0 m; (b) cerrado + B.6.5.9.3; (c) forma regular; (d) dos aguas θ ≤ 45°, cuatro aguas θ ≤ 27° ✓.
- B.6.4.2 (a)–(d) ✓ (V por B.6.5.4; I por B.6.5.5; exposición por B.6.5.6; λ por Fig. B.6.4-2).
- Ec. B.6.4-2: imagen `pnet = λ Kzt I Pnet10` ✓. Definiciones de λ, Kzt (evaluado a h) e I "como se define en la
  sección B.6.2" ✓ (la imagen dice B.6.2; la `nota_lectura` lo señala correctamente como errata de remisión: B.6.4.2 (b)
  y la variable de la ec. B.6.4-1 remiten a B.6.5.5).
- Pnet10 "para la categoría de exposición B a h = 10.0 m" (B-27) ✓.
- B.6.4.2.2.1: "+0.4 kN/m² y -0.4 kN/m², respectivamente" ✓ (signos correctos).
- Nota 5 de la Fig. B.6.4-3 (B-43): a = 10 % de la menor dimensión horizontal o 0.4h, la menor; no menos de 4 % ni
  0.9 m ✓.

Forma (no decisoria): la imagen escribe "Pnet10" y "pnet" con P mayúscula en unas líneas y minúscula en otras; el pasaje
unifica en minúscula.

Observación sobre la `nota_lectura` (no es el `texto`): dice que la zona 2 es una franja "en aleros, cumbrera y
culatas". En el dibujo de la Fig. B.6.4-3 (recorte `..._p049_zonas-dos-aguas.png`) la franja de cumbrera solo aparece en
"Cubierta a Dos Aguas (θ ≤ 7°)"; en "Cubierta a Dos Aguas (7° < θ ≤ 45°)" la cumbrera no lleva franja sombreada (solo
aleros y culatas, con esquinas negras en los aleros). Para la correa de alero no cambia nada; para una correa de
cumbrera con θ > 7°, la lectura del pasaje (zona 2) queda del lado seguro. Conviene ajustar la redacción.

## 3. NSR10-TituloB#FiguraB.6.4-1-D340 — OK

Evidencia: `VERIF_VIENTO_NSR10-B_p033_pnet10-minimos-B.6.5.4.png` (B.6.5.4, B-27),
`VERIF_VIENTO_NSR10-B_p045_FigB.6.4-1-2010.png` (B-39, texto 2010),
`VERIF_VIENTO_D340-2012_p005_FigB.6.4-1.png` (Decreto 340/2012, pág. 2/12).

- B.6.5.4: literal (incluida la omisión "de diseño edificios" del original) ✓.
- Tabla del D.340 (imagen): región 1: 17/60 y 22/75; 2: 22/80 y 28/100; 3: 28/100 y 35/125; 4: 33/120 y 42/150;
  5: 36/130 y 46/165 (m/s, km/h; B.2.3 y B.2.4). Coincide con `texto` y con `tabla.region` (10/10 cifras en m/s) ✓.
- Nota del D.340: "28 m/s (100 km/h) para las combinaciones de B.2.3 y de 35 m/s (125 km/h) para las combinaciones de
  B.2.4" ✓. Encabezado "La tabla y la nota de la figura B.6.4-1 deben quedar así:" ✓.
- `texto_original_2010` coincide con la tabla y la nota de B-39 (17/60, 22/80, 28/100, 33/120, 36/130; nota 28 m/s) ✓.

Forma: "calcularan" sin tilde está así en el original. La fórmula citada en la `nota_lectura`
(B.6.5-13: qz = 0.613 Kz Kzt Kd V² I) coincide con la imagen (B-32, recorte `..._p038_ec-B.6.5-13.png`); la imagen da
qz en N/m² con V en m/s. La regla (V24/V23)² es lectura de Claude, no texto normativo (bien rotulada).

## 4. NSR10-TituloB#FiguraB.6.4-3-pnet10 — OK

Evidencia: `VERIF_VIENTO_NSR10-B_p050_pnet10.png` (B-44), `..._p052_lambda.png` (B-46),
`..._p049_FigB.6.4-3-notas.png` (B-43).

- Encabezados: "Presión Neta de Viento de Diseño, pnet10 (kN/m²) (Exposición B a una altura h = 10.0 m, Kzt = 1.0, con
  I = 1.0)"; velocidades 17 (60), 22 (80), 28 (100), 33 (120), 36 (130) ✓; áreas 1, 2, 5, 10 m² ✓.
- Tabla: 3 bandas × 3 zonas × 4 áreas × 5 velocidades × (+/−) = 360 cifras, todas idénticas a la imagen (revisión
  visual fila por fila y cotejo mecánico contra la capa de texto: 36/36 filas).
- Erratas de impresión declaradas, confirmadas en la imagen: banda 0–7, zona 1, área 5, V = 22: "-020" (→ −0.20, que
  sigue la serie −0.21/−0.20/−0.19); banda 7–27, zona 1, área 2, V = 22: ".011" (→ 0.11, serie 0.12/0.11/0.10) ✓.
- Banda 27–45: la zona 3 repite exactamente la zona 2 en la imagen ✓.
- λ (B-46): 4.5: 1.00/1.21/1.47; 6.0: 1.00/1.29/1.55; 7.5: 1.00/1.35/1.61; 9.0: 1.00/1.40/1.66; 10.5: 1.05/1.45/1.70;
  12.0: 1.09/1.49/1.74; 18.0: 1.22/1.62/1.87 ✓ (las filas 13.5–16.5 se omiten con "[...]", correcto).
- Notas 1, 2 y 4 de B-43 ✓ (la nota 1 remite a "la Ecuación B.6.4.2", así en el original; la nota 3 se omite con
  "[...]": "Para cubiertas a cuatro aguas con θ ≤ 25°, en la zona 3 se debe tratar como Zona 2", no aplica a dos aguas).

Forma: el título de B-46 dice "Factor de Ajuste por Altura del Edificio y Exposición, λ" ✓. La tabla de alero (B-46,
arriba) no se transcribe; el pasaje lo dice. Interpolar λ en h es lectura de Claude (bien rotulada).

## 5. NSR10-TituloB#TablaB.6.5-1 — OK

Evidencia: `VERIF_VIENTO_NSR10-B_p034_B.6.5.5.png` (B-28), `..._p085_TablaB.6.5-1.png` (B-79).

- B.6.5.5 literal (incluido "tabla B.6.5-1. de acuerdo con los grupos de uso presentados en la sección A.2.5") ✓.
- Tabla: I 0.87/0.77; II 1.00/1.00; III 1.15/1.15; IV 1.15/1.15 ✓. Encabezados "V = 40-45 m/s" y "V > 45 m/s" ✓.
  Nota 1 ✓. `formula_lectura` usa la primera columna ✓.

Sin diferencias. La elección I = 1.00 frente a 0.87 para vivienda (Grupo I de A.2.5) es decisión pendiente de Sergio, no
asunto de transcripción.

## 6. E020-2006#12 — OK

Evidencia, copia de trabajo (portal MVCS): `VERIF_VIENTO_E020-portal_p11_12.1-12.2.png`, `..._p12_12.3-12.4-Tabla.png`,
`..._p13_Tabla-12.5-Tabla5.png`, `..._p21_Anexo2.png`. Cotejo: `VERIF_VIENTO_E020-MVCS-RNE_pdf210_impresa208_art12.png`,
`VERIF_VIENTO_E020-MVCS-RNE_pdf212_impresa210_Anexo2.png`.

- 12.1 y 12.2 (Tipo 1 → 12.3 y 12.4) ✓.
- 12.3: "no menos de 75 Km/h"; `Vh = V (h/10)^0.22` ✓ en ambas copias (la compilación escribe 0,22).
- 12.4: `Ph = 0.005 C Vh²`, Ph en Kg/m² (compilación: Kgf/m²), Vh en Km/h ✓.
- Tabla de factores de forma: inclinadas ≤ 15°: barlovento +0.3 y −0.7, sotavento −0.6; 15°–60°: +0.7 y −0.3, −0.6;
  60°–vertical: +0.8, −0.6; verticales +0.8/−0.6; paralelas −0,7/−0,7 ✓. En la copia del portal el "−0.7" de la fila
  "≤ 15°" cae en una fila suelta al pasar a la pág. 13 (sin texto en la columna Construcción); la compilación MVCS
  (impresa 208) lo confirma en la misma celda: "+0,3 ; −0,7". La transcripción del pasaje es correcta.
- Rótulo: el portal dice "TABLA 5.4"; la compilación MVCS dice "TABLA 4". Confirma la lectura (3) de la `nota_lectura`
  (errata de rotulado de la copia del portal).
- 12.5 y Tabla 5: ±0,3 / +0,8 / −0,6 ✓ en ambas copias.
- Anexo 2 ✓ (la compilación añade "sin embargo," antes de "se debe tener en cuenta"); rótulo del mapa: "velocidades de
  viento (km/h a 10 m sobre el suelo), período de retorno: 50 años" ✓.

Forma (no decisoria): 12.1 en el portal dice "presiones y/o succiones" (dos veces); la compilación dice "presiones y
succiones". El pasaje sigue al portal. Decimales con punto (portal) o coma (compilación).

No verificable aquí: la referencia de la `nota_lectura` a la E.090 1.4 (1,3W y 0,8W) no está en estas páginas ni en el
art. 12; queda como afirmación sin cotejar. La conversión 1 kgf/m² = 0,00980665 kN/m² es exacta (definición de kgf).

## Lecturas de Claude que siguen pendientes de Sergio (no son errores de transcripción)

1. (V24/V23)² para usar pnet10 con las combinaciones de B.2.4 (pasaje 3).
2. Interpolación de λ entre alturas (pasaje 4).
3. I = 1.00 frente a 0.87 para vivienda (pasaje 5).
4. E.020: V hasta 10 m sin reducir; carga interior ±0,3; 75 km/h por defecto; mayoración por E.090 (pasaje 6).
5. Redacción de la zona 2 "en cumbrera" para 7° < θ ≤ 45° (pasaje 2, ver arriba).
