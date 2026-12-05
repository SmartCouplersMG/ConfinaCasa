# Verificación independiente — `CARGAS_CUBIERTA_CO.yaml` (NSR-10 Título B) y `ACERO_CORREAS.yaml` (Título F, Tabla C.9.5(b), E.090)

Fecha: 2-dic-2026. Verificador: subagente Claude (no redactó los pasajes).
Método: lectura de todas las imágenes de `evidencia` de los 26 pasajes (`revision/NSR10-TituloB_p011…p024.png`,
`Decreto-092-2011_p011…p014_TituloB.png`, `Decreto-340-2012_p005_TituloB.png`, `NSR10-TituloF_p016…p154.png`,
`Decreto-092-2011_p041/p044/p045_TituloF.png`, `Decreto-945-2017_p034_TituloF.png`, `NSR10-TituloC_p132.png`,
`Decreto-092-2011_p027_TituloC.png`, `E090-2006_p01…p50.png` y sus ampliaciones); ampliación propia a 400 dpi de la pág. 48 de
`02_corpus/31_E090-2006_…pdf` (A-6.1-1) en `scratchpad/verif/E090_p48_A61.png`; comprobación con PyMuPDF del pie de página
impreso de cada página citada (Título B, F, C y E.090 pág. 37); búsqueda en la capa de texto del D.092/2011 de toda mención a
"9.5" y del Título F y la E.090 de "A500"; recálculo en Python de los ejemplos numéricos. No se modificó ningún archivo del
proyecto salvo este informe.

## Resumen

| Pasaje | Texto literal | Decretos / texto 2010 | formula_lectura | Ejemplos | Páginas | Resultado |
|---|---|---|---|---|---|---|
| NSR10-TituloB#B.3.2-TablaB.3.2-1 | OK | OK (ningún decreto) | OK | OK (23.52; 76.44) | OK (PDF 15 = B-9) | **OK** |
| NSR10-TituloB#B.3.4.1-Tablas | OK | OK | OK | — | OK (16-17 = B-10/11) | **OK** |
| NSR10-TituloB#B.3.4.2-Tablas | OK | OK | OK | OK (diferencia 0.50) | OK (18-19 = B-12/13) | **forma** (F1) |
| NSR10-TituloB#B.3.4.3-TablaB.3.4.3-1 | OK | OK | OK | — | OK (20 = B-14) | **OK** |
| NSR10-TituloB#B.4.2.1-Tablas | OK | OK (D.092 p. 13 = 10/97) | OK | OK (15° = 26.8 %) | OK (21-22 = B-15/16) | **OK** |
| NSR10-TituloB#B.4.8.3 | OK | OK (D.092 p. 14 = 11/97) | OK | OK (15 % = 8.53°) | OK (24 = B-18) | **forma** (F2) |
| NSR10-TituloB#B.2.4.2 | OK | OK (D.092 p. 11-13; D.340 p. 5) | OK | — | OK (12-13 = B-6/7) | **OK** |
| NSR10-TituloB#B.2.3.1 | OK | OK | OK | — | OK (11 = B-5) | **OK** |
| NSR10-TituloF#F.2.1.5.1.1-E | OK | OK (D.945 p. 34) | OK | — | OK | **OK** |
| NSR10-TituloF#F.2.2.4.1.2d-F.2.2.4.2 | OK | OK (D.092 p. 41) | OK | — | OK | **OK** |
| NSR10-TituloF#TablaF.2.2.4-1b-PTE | OK | OK (D.092 p. 41 = 38/97) | OK | OK | OK | **OK** |
| NSR10-TituloF#F.2.6.1-F.2.6.7 | OK | OK (D.092 p. 44 = 41/97) | OK | — | OK | **OK** |
| NSR10-TituloF#F.2.7.1-F.2.7.5 | OK | OK | OK | OK (59.22; 73.76) | OK | **OK** |
| NSR10-TituloF#F.2.8.1.1 | OK | OK (D.092 p. 45) | OK | — | OK | **OK** |
| NSR10-TituloF#F.2.12.3 | OK | OK | OK (sin cifra) | — | OK | **OK** |
| NSR10-TituloC#TablaC.9.5b | OK, sin Comentario | forma (F3) | OK | OK (16.7; 12.5) | OK (C-132) | **forma** (F3) |
| E090-2006#1.3.1a-E | OK | — | OK | — | OK (4/1/14 = 323/320/333) | **OK** |
| E090-2006#1.4-1.4.1 | OK | — | OK | — | OK (324) | **OK** |
| E090-2006#1.5.3-1.5.4 | OK | — | OK | — | OK (325) | **OK** |
| E090-2006#2.5.1-Tabla2.5.1-cajon | OK | — | OK | OK (26.9; 33.6; 90.4; 137.3) | OK (326-327) | **OK** |
| E090-2006#6.1-6.1.1.1 | OK | — | OK | — | OK (332) | **OK** |
| E090-2006#6.1.1.2-cajon | OK | — | OK | — | OK (332-333) | **OK** |
| E090-2006#A-6.1-TablaA-6.1.1-cajon | OK | — | OK | — | OK (367-369) | **forma** (F4) |
| E090-2006#6.2 | OK | — | OK (Aw = 2dt declarado como lectura) | OK (59.1; 73.9) | OK (335) | **OK** |
| E090-2006#8.1.1.1-8.1.1.2 | OK | — | OK | — | OK (337) | **OK** |
| E090-2006#12.3.1 | OK | — | OK (sin cifra) | — | OK (353) | **OK** |

**Totales: 22 OK, 4 con diferencias de forma, 0 decisorias.** Los 26 tienen `estado: pendiente` y `revisado_por: null`.

**Diferencias DECISORIAS: ninguna.** Ninguna cifra, unidad, símbolo, signo, φ, √, subíndice, número de caso ni de ecuación
del `texto` difiere de la imagen. La Tabla C.9.5(b) se transcribe de la parte que ocupa el ancho de la página (Reglamento); no
contiene texto de la columna COMENTARIO.

## Diferencias de forma (corregir antes de aprobar)

- **F1 — B.3.4.2, `nota_lectura`:** dice que el pañete "solo aparece" en la fila "Mampostería de bloque de arcilla – Pañetado en
  ambas caras" y, para cielos, en "Pañete en yeso o concreto". También aparece en la Tabla B.3.4.2-2 (particiones livianas: "Poste
  en madera, 50 x 100, pañete por un lado" 0.60 y "por ambos lados" 2.00 kN/m²) y en la Tabla B.3.4.1-1 ("Pañete en entramado de
  madera" 0.80). Corrección: "el pañete no tiene fila propia como recubrimiento de muros; viene incorporado en …" y citar las tres
  tablas. No cambia ninguna cifra que use el cálculo.
- **F2 — B.4.8.3, `nota_lectura`:** "Villavicencio (~470 msnm)" no sale del corpus. Marcarlo como dato no verificado (o citar la
  fuente) antes de que una regla lo use para decidir G = 0.
- **F3 — Tabla C.9.5(b), `nota_lectura`, y encabezado de `ACERO_CORREAS.yaml`:** afirman que el D.092/2011 (pág. 27) "corrige
  C.9.5.3.2 y la Tabla C.9.5(c)". La imagen de la pág. 27 y la capa de texto del decreto completo solo muestran la corrección de
  alineación de C.9.5.3.2 (125 / 100 mm); la Tabla C.9.5(c) solo aparece citada dentro de ese texto, no corregida. Corrección:
  "solo corrige la alineación de C.9.5.3.2; no toca la Tabla C.9.5(b)". La conclusión (la (b) no cambia) se mantiene.
- **F4 — A-6.1, `texto`/`nota_lectura`:** en la imagen (ampliación a 400 dpi) la condición de A-6.1-1 está impresa "λ ≤ λb" (la
  p y la b superpuestas). El pasaje la transcribe "λ ≤ λp", que es la lectura correcta; agregarla a la lista de erratas de
  imprenta del punto (6) de la nota.

## Detalle por pasaje

### Colombia — Título B (CARGAS_CUBIERTA_CO.yaml)

1. **B.3.2 + Tabla B.3.2-1 — OK.** Texto y las 8 densidades extraídas (7 800; 2 300; 2 400; 2 150; 1 850; 2 200; 2 250; 2 100)
   idénticos; g = 9.8 m/s². La tabla no tiene fila de mampostería de arcilla hueca (confirmado).
2. **B.3.3 + B.3.4.1 + Tablas B.3.4.1-1 a -4 — OK.** Las filas extraídas y la Tabla B.3.4.1-4 completa coinciden (incluida la
  repetición 0.08 para tablero metálico cal. 20 y cal. 18). La Nota en cursiva entre corchetes es texto del Reglamento.
3. **B.3.4.2 + Tablas B.3.4.2-1, -4, -5 — forma (F1).** Todas las cifras de bloque de arcilla, bloque de concreto (celdas de 100 mm
  en blanco = "–"), maciza de arcilla y maciza de concreto coinciden. Pañetado − sin pañetar = 0.50 en los cinco espesores.
4. **B.3.4.3 + Tabla B.3.4.3-1 — OK.** Residencial 3.0/1.6 (300/160) y 2.0/1.4 (200/140); condición "menores a 3 m" literal.
5. **B.4.1.2, B.4.2.1, Tablas B.4.2.1-1 y -2 — OK.** Tabla B.4.2.1-2 transcrita del D.092 (casos A–F, Notas 1–4, 1.80/5.00/0.35/0.50)
   sin diferencias; `texto_original_2010` fiel a la pág. B-16 (4 filas y Nota-1 sin "del caso (B)"). Umbral de E/F en grados (15°).
6. **B.4.8.3 — forma (F2).** Texto vigente con "15%" coincide con el D.092 ("La pendiente de 15° debe cambiarse por 15%"); el de
   2010 dice 15°. 1.0 / 0.5 kN/m² y "más de 2 000 metros" literales.
7. **B.2.4.2 — OK.** Siete combinaciones y B.2.4.2.1–B.2.4.2.6 idénticos al D.092 (págs. 11-13 del PDF = 8/97 a 10/97), incluidos
   1.0W, 0.5W, (1.0L ó 0.5W), 4.8 kN/m², factores 1.6 / 0.9 de H. `texto_original_2010` fiel a B-6/B-7 (1.4(D+F), 1.6W, 0.8W,
   1.3W en lugar de 1.6W, 1.4E). D.340 p. 5: confirmado que solo cita B.2.3/B.2.4 en la tabla de la Figura B.6.4-1 y reescribe
   B.4.5-1. `formula_lectura` coherente (fL = 0.5 si L0 ≤ 4.8; la salvedad del max() con succión está declarada).
8. **B.2.3 + B.2.3.1 — OK.** Ecuaciones B.2.3-1 a -4 y los dos párrafos idénticos; el D.092 cambia B.2.3.2.2 (grupos III y IV),
   no B.2.3.1 (visto en la pág. 11).

### Colombia — Título F y Tabla C.9.5(b) (ACERO_CORREAS.yaml)

9. **F.2.1.5.1.1 (b), A500/A500M-07, E — OK.** "200.000 MPa" en la nomenclatura (F-16); lista (b) A500/A501/A618/A847 (F-28);
   referencia A500/A500M-07 (F-26). D.945 p. 34: solo "interventor" → "Supervisor Técnico Independiente" en F.2.1.5.1.2. Las
   menciones de "A500 Gr. C" (F.2.11, págs. 136-150) y de la Tabla de Ry (pág. 219) existen en la capa de texto. Los valores de
   Fy/Fu del A500-07 siguen declarados como dato de memoria no verificado (correcto).
10. **F.2.2.4.1, F.2.2.4.1.2 (d), F.2.2.4.2 — OK.** Texto idéntico (F-33, F-34, F-36); el párrafo en cursiva sobre ERW en A500 está.
    El D.092 (38/97) cambia solo el primer párrafo de F.2.2.4.1.1.
11. **Tabla F.2.2.4-1b casos 17 y 19 — OK.** 1.12/1.40 √(E/Fy) y 2.42/5.70 √(E/Fy); la imagen de 2010 dice "b/t" en el caso 19 y el
    D.092 lo corrige a "h/t" (además rótulos de 10–16 y nota (a) "casos 2 y 11"). Recalculado: Fy 345 → 26.97, 33.71, 58.27,
    137.24; Fy 317 → 28.13, 35.17, 60.79, 143.17.
12. **F.2.6.1 (1) + F.2.6.7 — OK.** φb = 0.90 con la errata "factor se reducción"; F.2.6.7-1 a -5 idénticas (3.57, 4.0, 1.92, 0.38,
    0.305, 0.738, Sx en -5); F.2.6.7-2 con b/tf del D.092 (41/97); `texto_original_2010` "b/t" confirmado en F-69.
13. **F.2.7.1, F.2.7.2.1 (b), kv, F.2.7.5 — OK.** φv = 0.90 salvo F.2.7.2.1a; F.2.7.2-1, -3, -4, -5 y kv = 5 (h/tw < 260); F.2.7.5
    con Aw = 2ht, tw = t, kv = 5 y la regla de 3 veces el espesor. Límites con Fy 345: 59.22 y 73.76. El D.092 (41/97) corrige
    F.2.7.3-4 (campo tensionado), no estos numerales.
14. **F.2.8.1.1 — OK.** Ecuaciones F.2.8.1-1a/-1b, 0.1 ≤ Iyc/Iy ≤ 0.9, φc = φb = 0.90 idénticos; el D.092 (42/97) corrige F.2.8.1.3.
15. **F.2.12.3 — OK.** Texto idéntico (F-154); no hay cifra de deflexión.
16. **Tabla C.9.5(b) — forma (F3).** Cuatro filas (ℓ/180*, ℓ/360, ℓ/480‡, ℓ/240§) y notas *, †, ‡, § idénticas; sin texto del
    Comentario (CR9.5.3 está en la columna derecha, fuera del pasaje). Ejemplo 3.0 m: 16.7 y 12.5 mm.

### Perú — E.090 (ACERO_CORREAS.yaml)

Paginación del extracto comprobada: página PDF n = página impresa n + 319 en todas las páginas citadas (incluida la 37 = 356).

17. **1.3.1a, Símbolos, E y G — OK.** Renglón A500 ("doblados en frío, soldados y sin costura"), párrafo de reportes de ensayo,
    "E = 200 000 MPa (5.2.1)", "Fy … usándose Mpa", "G … (77 200 MPa)" idénticos. A500-90a en 1.6 (325) confirmado; en la capa de
    texto solo aparecen A500 Grado A y B (págs. 26 y 37).
18. **1.4 y 1.4.1 — OK.** Seis combinaciones LRFD con 1,4 / 1,2 / 1,6 / 0,5 / 0,8W / 1,3W / ±1,0E / 0,2S / 0,9D idénticas;
    "4800 Pa" y párrafo ASD literales.
19. **1.5.3 y 1.5.4 — OK.** φ en la imagen; "Capitulo" sin tilde confirmado.
20. **2.5.1 + Tabla 2.5.1 — OK.** 500/√Fy, 625/√Fy, 1680/√Fy [c], 2550/√Fy [f]; "λc" en el texto y "λr" en la tabla (errata real);
    notas [a], [c], [f] literales. Recalculado con Fy 345: 26.92, 33.65, 90.45, 137.29 (el pasaje redondea 26.9, 33.6, 90.4, 137.3).
21. **Cap. 6, 6.1, 6.1.1, 6.1.1.1 — OK.** φb = 0,90; Mp = FyZ ≤ 1,5My; "FLEXIÒN" con acento grave confirmado.
22. **6.1.1.2 (cajón) — OK.** 6.1-2, 6.1-3 (12,5; 2,5; 3; 4; 3), 26000 (6.1-5), 400000 (6.1-10 y 6.1-14), Mr = Fyf Sx (6.1-11)
    idénticos; "Cb = 1,0 conservadoramente" literal.
23. **Apéndice 6.1 + Tabla A-6.1.1 (cajón) — forma (F4).** A-6.1-1 a -4, términos (Fr 70/115 MPa; h) y fila de cajón (PLT Fyf Seff,
    400 000Cb√(JA)/(λSx), λp 26 000√(JA)/Mp, λr 400 000√(JA)/Mr, "Aplicable si h/tw ≤ 2550/√Fyt"; PLP FL Seff, (Seff/Sx)Fy [i],
    500/√Fy, 625/√Fy; PLA "Igual como para perfiles I": Re Fyf Sx, 1680/√Fyf, "Sección B5.1") coinciden. Erratas "Sección G2",
    "cargadasen", "dedordel", "InelÆstico" confirmadas.
24. **6.2, 6.2.1, 6.2.2.1 — OK.** 1098, 1373, 260, 910000 y φv = 0,90 idénticos; Aw = d·tw (un alma) literal. Recalculado: 59.11 y
    73.92. Equivalencias AISC-LRFD 93 (418, 523, 132 000 ksi) correctas (1097.6; 1373.3; 910 108 MPa).
25. **Cap. 8, 8.1, 8.1.1.1, 8.1.1.2 — OK.** 8.1-1a/-1b, φ = φt, φc = 0,85, φb = 0,90 y "pn" en minúscula confirmados.
26. **Cap. 12 y 12.3.1 — OK.** Texto idéntico; no hay cifra de deflexión.

## Conclusión

Los 26 pasajes reproducen fielmente las imágenes; los textos vigentes de los decretos 092/2011 (B.2.4.2, Tabla B.4.2.1-2, 15 %,
caso 19 h/t, F.2.6.7-2 b/tf) y 945/2017 están bien aplicados, y los `texto_original_2010` son fieles. **No hay diferencias
decisorias.** Hay 4 de forma (F1–F4) en notas o en el encabezado, que conviene corregir antes de aprobar: sobre todo F3 (el D.092
no corrige la Tabla C.9.5(c)) y F2 (altitud de Villavicencio sin fuente).
