# Verificación independiente — `04_reglas/pasajes/SISMO_COMBINACIONES_CO.yaml` (4 pasajes)

Fecha: 4-dic-2026. Verificador: subagente de Claude (Opus), sin ver `motor/` ni `app/`.
Método: cada página fuente renderizada con PyMuPDF a 170 dpi y leída como imagen; recortes a 250 dpi de las ecuaciones
B.2.4-1 a B.2.4-7 (texto de 2010 y texto del D.092/2011). Comparación cifra por cifra, fórmula por fórmula y numeral
por numeral contra `texto`, `texto_original_2010` y `formula_lectura`. El YAML no se modificó.

Documentos (sha256 comprobado: las copias de `02_corpus/` son idénticas a las de `G:/My Drive/03_CORPUS/.../01-Titulos/`,
así que `fuente_trabajo` apunta al mismo archivo que se renderizó):
- `02_corpus/09_NSR-10_Titulo-A_...pdf` = `Titulo-A.pdf` (f34bfd18…); pág. impresa = pág. PDF.
- `02_corpus/29_NSR-10_Titulo-B_Cargas.pdf` = `Titulo-B.pdf` (a45d7e1e…); B-6 = PDF 12, B-7 = PDF 13 (confirmado).
- `02_corpus/35_NSR-10_Titulo-D_...pdf` = `Titulo-D.pdf` (471db340…); D-54 = PDF 54.
- `G:/My Drive/03_CORPUS/01_Normas/01-NSR-10/02-Ley-y-Decretos/Decreto-092-del-17_01_2011.pdf`, PDF 11–13 = 8/97–10/97.

Imágenes usadas: `revision/VERIF_COMB_*.png` (13 archivos).

## Resumen

| Pasaje | Resultado |
|---|---|
| NSR10-TituloA#A.3.1.1 | **OK** (las tres ubicaciones de E = Fs/R confirmadas) |
| NSR10-TituloA#A.4.4 | **OK** (A.4.4.1 a–g y A.4.4.2 a–d literales) |
| NSR10-TituloB#B.2.4.1-B.2.4.2 | **OK** (7 ecuaciones vigentes, 6 subnumerales, texto 2010 correcto; 2 observaciones de forma en `formula_lectura`/`nota_lectura`) |
| NSR10-TituloD#D.10.2.1 | **OK** |

**Diferencias decisorias: 0.**

## 1. NSR10-TituloA#A.3.1.1 — OK

Evidencia: `VERIF_COMB_A_p039.png` (A-39), `VERIF_COMB_A_p040.png` (A-40), `VERIF_COMB_A_p006.png` (A-6).

- A.3.0 (A-39): «E = fuerzas sísmicas reducidas de diseño (E = Fs/R)» ✓; «Fs = fuerzas sísmicas, véase A.3.1.1» ✓.
- A.3.1.1 párrafo inicial (A-39) ✓.
- (e) (A-40): «se reducen, dividiéndolas por el coeficiente de capacidad de disipación de energía, R … (E = Fs/R) que se
  emplean en las combinaciones de carga prescritas en el Título B» ✓ literal.
- (f) (A-40): «R = φa φp φr R0» ✓ (mismo producto en la nomenclatura de A-39).
- Tabla A.1.3-1, Paso 11, columna «Diseño de edificaciones nuevas» (A-6): literal, incluidos «determinadas en el paso 7»,
  «R (E = Fs/R)» y los literales (a)–(d) con «(DMI, DMO, o DES)» ✓.
- `formula_lectura` «E = Fs / R; R = φa·φp·φr·R0; Fx = Cvx·Vs» coincide con A.3.1.1 (e), (f) y A.4.3-2 (A-65) ✓.

Forma: ninguna. La afirmación de la `nota_lectura` «E = Fs/R NO está en A.4.4» es correcta (A-65/A-66 no usan R).

## 2. NSR10-TituloA#A.4.4 — OK

Evidencia: `VERIF_COMB_A_p065.png` (A-65), `VERIF_COMB_A_p066.png` (A-66).

- A.4.4.1 (A-65): «debe tenerse en cuenta, como mínimo» ✓. Literales (a)–(g) (A-66) literales; remisiones A.3.6.7,
  A.3.6.3 y A.3.4.3 ✓. La errata «Deben consultarse lo requisitos de A.3.4.3» está así en la imagen ✓ (bien declarada).
- A.4.4.2 (a)–(d) ✓ literales («momentos flectores, fuerzas cortantes, fuerzas axiales y momentos de torsión»).
- Nota sobre A.4.5 (Vs en kN con M en Mg): coincide con A-66 ✓.

## 3. NSR10-TituloB#B.2.4.1-B.2.4.2 — OK

Evidencia: `VERIF_COMB_B_p012.png` (B-6), `VERIF_COMB_B_p013.png` (B-7), `VERIF_COMB_B_p012_ecuaciones2010_250dpi.png`,
`VERIF_COMB_D092_p011.png` (8/97), `VERIF_COMB_D092_p012.png` (9/97), `VERIF_COMB_D092_p012_ecuaciones_250dpi.png`,
`VERIF_COMB_D092_p013.png` (10/97).

Sustitución por el D.092/2011: la imagen 8/97 dice «El literal **B.2.4.2** debe quedar en su totalidad así:» ✓. El
`texto` vigente reemplaza el B.2.4.2 completo (ecuaciones y subnumerales) y conserva B.2.4.1 y la Nota Importante de 2010,
que el decreto no toca ✓.

Ecuaciones vigentes (recorte 250 dpi, cambios en rojo en el decreto):

| Ec. | Imagen D.092/2011 | Pasaje |
|---|---|---|
| B.2.4-1 | 1.4D | ✓ |
| B.2.4-2 | 1.2D + 1.6L + 0.5(Lr ó G ó Le) | ✓ |
| B.2.4-3 | 1.2D + 1.6(Lr ó G ó Le) + (1.0L ó 0.5W) | ✓ |
| B.2.4-4 | 1.2D + 1.0W + 1.0L + 0.5(Lr ó G ó Le) | ✓ |
| B.2.4-5 | 1.2D + 1.0E + 1.0L | ✓ |
| B.2.4-6 | 0.9D + 1.0W | ✓ |
| B.2.4-7 | 0.9D + 1.0E | ✓ |

Subnumerales vigentes (9/97–10/97): B.2.4.2.1 Carga viva («reducir a 0.5 … en las ecuaciones (B.2.4-3) a (B.2.4-5)
… L0 sea superior a 4.8 kN/m²») ✓; B.2.4.2.2 Efectos sísmicos (E = Fs/R, coeficiente 1.0, derivas con Fs sin dividir
por R) ✓; B.2.4.2.3 impacto en L ✓; B.2.4.2.4 T con factor ≥ 1.0 ✓; B.2.4.2.5 F con el factor de D en (B.2.4-1) a
(B.2.4-5) y (B.2.4-7) ✓; B.2.4.2.6 H: (a) 1.6, (b) 0.9, (c) no se incluye ✓.

B.2.4.1 y Nota Importante (B-6): literales, incluido «esfuerzos de trabajo. caso en el cual» con minúscula ✓. La Nota
está en el cuerpo del Reglamento (página a una columna, sin Comentario) ✓.

`texto_original_2010` (B-6/B-7): ecuaciones «1.4(D + F)», «1.2(D + F + T) + 1.6(L + H) + 0.5(Lr ó G ó Le)»,
«1.2D + 1.6(Lr ó G ó Le) + (L ó 0.8W)», «1.2D + 1.6W + 1.0L + 0.5(…)», «1.2D + 1.0E + 1.0L», «0.9D + 1.6W + 1.6H»,
«0.9D + 1.0E + 1.6H» ✓; B.2.4.2.1 (E), .2 (0.5L en -3, -4, -5), .3 (1.3W en lugar de 1.6W en -4 y -6), .4 (1.4E a
nivel de servicio) ✓; .5–.7 resumidos entre corchetes, contenido fiel ✓. Es el texto de 2010, no el del decreto ✓.

`formula_lectura`: fL = 0.5 solo si L0 ≤ 4.8 y no estacionamiento ni reunión pública ✓ (la norma dice «superior a 4.8»
→ se reduce si ≤ 4.8 ✓); E = Fs/R ✓; 1.2D + 1.0E + fL·L y 0.9D + 1.0E ✓; 1.4D y 1.2D + 1.6L + 0.5·max(Lr, G, Le) ✓
(en B.2.4-2 la L no se reduce: correcto, B.2.4.2.1 solo alcanza -3 a -5).

Forma (no decisoria):
1. `formula_lectura` omite B.2.4-3, B.2.4-4 y B.2.4-6 (viento y cubierta). No es error, porque el pasaje se declara para
   sismo y gravedad, pero si este pasaje queda como el único de B.2.4.2, el motor de correas necesita la de cubierta
   (B.2.4-3) y la de succión (B.2.4-6), que sí están en el candidato de CARGAS_CUBIERTA_CO.yaml.
2. `nota_lectura` afirma «L0 = 1.8 kN/m² < 4.8» para vivienda: esa cifra es de la Tabla B.4.2.1-1, que no se verificó
   aquí (no forma parte del `texto`).

## 4. NSR10-TituloD#D.10.2.1 — OK

Evidencia: `VERIF_COMB_D_p054.png` (D-54).

D.10.1.1 (clasificación), D.10.1.2 (Capítulos D.1, D.2, D.3, D.4 y D.5) y D.10.2.1 («capacidad moderada de disipación
de energía en el rango inelástico (DMO)») literales ✓. `formula_lectura` `grado_disipacion = 'DMO'` ✓.

## 5. Comparación con el candidato `NSR10-TituloB#B.2.4.2` de CARGAS_CUBIERTA_CO.yaml

- `texto` de B.2.4.2 (ecuaciones y B.2.4.2.1–.6): **idéntico** palabra por palabra y cifra por cifra; solo cambia la
  maquetación (aquí el título de cada subnumeral va en la misma línea que su texto).
- El pasaje nuevo **agrega** B.2.4.1 y la Nota Importante; el candidato no los trae (solo los cita en la nota).
- `texto_original_2010`: mismas ecuaciones; el nuevo transcribe B.2.4.2.1–.4 de 2010 y el candidato los resume. Sin
  contradicciones.
- `formula_lectura`: el candidato evalúa las 7 combinaciones (con max y aviso de signo para la succión); el nuevo, solo
  B.2.4-1, -2, -5 y -7. Mismo fL y misma lectura de «Lr ó G ó Le».
- `version_id`: el candidato dice `NSR-10-Decreto-926-2010` aunque su texto es el del D.092/2011; el nuevo dice
  `NSR-10-Decreto-926-2010+Decreto-092-2011`, que es lo correcto. Diferencia de forma del candidato.
- Evidencias: el candidato cita además la pág. 5 del D.340/2012.

Conclusión: no difieren en el texto normativo; difieren en alcance (B.2.4.1), en la amplitud de `formula_lectura` y en
`version_id`.

## Dudas de aplicación (no se resuelven aquí)

1. ¿Cuál de los dos pasajes de B.2.4.2 queda? Si queda el nuevo, falta en su `formula_lectura` lo de viento y cubierta
   que el candidato sí tiene; si queda el candidato, conviene corregir su `version_id`.
2. «±E» (E en ambos sentidos y direcciones) es lectura de Claude, ya declarada; la norma no lo escribe en B.2.4.2.
3. Pu = 0.9·D (decisión del 4-dic para D.10.7-18) frente a B.2.4-5 para el tope de compresión de D.10.3.2.2: el pasaje
   lo plantea como DUDA 3; sigue abierto.
4. L0 de vivienda (1.8 kN/m²) para usar fL = 0.5: confirmar con el pasaje de la Tabla B.4.2.1-1.
