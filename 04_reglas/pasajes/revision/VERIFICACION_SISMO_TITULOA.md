# Verificación independiente — `04_reglas/pasajes/SISMO_TITULOA_CO.yaml` (11 pasajes)

Fecha: 4-dic-2026. Verificador: subagente de Claude (Opus), ciego respecto de `motor/` y `app/`.
Método: cada página fuente renderizada con PyMuPDF a 170 dpi (recortes a 250 dpi de las Tablas A.2.4-3 y A.2.4-4) y
leída como imagen; comparación cifra por cifra, fórmula por fórmula y numeral por numeral contra `texto`,
`texto_original_2010` y `formula_lectura`. Las `formula_lectura` se ejecutaron en Python con el ejemplo de Neiva del
YAML y en los puntos de quiebre (TC, TL, extremos de la interpolación). El YAML no se modificó.

Documentos: `02_corpus/09_NSR-10_Titulo-A_Requisitos-sismo-resistencia.pdf` (copia local del Título A del Drive;
página impresa A-n = página PDF n, confirmado en A-20 a A-27, A-43, A-44, A-52, A-63 a A-65);
`G:/My Drive/03_CORPUS/01_Normas/01-NSR-10/02-Ley-y-Decretos/Decreto-092-del-17_01_2011.pdf` págs. PDF 5–7
(impresas 2/97–4/97); `.../2017-06-05-Decreto-945-del-05-de-junio-de-2017.pdf` pág. PDF 11 (impresa 8/44).

Evidencia (`04_reglas/pasajes/revision/`): `VERIF_SISMOA_TituloA_p020.png`, `_p022`, `_p023`, `_p024`, `_p025`,
`_p026`, `_p027`, `_p043`, `_p044`, `_p052`, `_p063`, `_p064`, `_p065`, `VERIF_SISMOA_TituloA_p023_TablaA.2.4-3_250dpi.png`,
`VERIF_SISMOA_TituloA_p024_TablaA.2.4-4_250dpi.png`, `VERIF_SISMOA_D092-2011_p005.png`, `_p006`, `_p007`,
`VERIF_SISMOA_D945-2017_p011.png`.

## Resumen

| Pasaje | Resultado |
|---|---|
| NSR10-TituloA#A.2.4.1-A.2.4.2 | **OK** (1 observación de forma) |
| NSR10-TituloA#TablaA.2.4-1 | **OK** |
| NSR10-TituloA#TablaA.2.4-3 | **OK** (30/30 cifras) |
| NSR10-TituloA#TablaA.2.4-4 | **OK** (30/30 cifras; modificación del D.092 bien aplicada) |
| NSR10-TituloA#A.2.5 | **OK** |
| NSR10-TituloA#A.2.6.1 | **OK** (7 ecuaciones; ramas de la `formula_lectura` correctas y continuas) |
| NSR10-TituloA#A.4.2 | **OK** (D.092 y D.945 bien aplicados; 1 observación sobre la duda de h) |
| NSR10-TituloA#A.4.3.1 | **OK** |
| NSR10-TituloA#A.4.3.2 | **OK** |
| NSR10-TituloA#A.3.3.3 | **OK** |
| NSR10-TituloA#TablaA.3-1-2g | **OK** |

**Diferencias decisorias (cifras, fórmulas, numerales): 0.** Diferencias de forma: 2 (no cambian ninguna cifra).

## 1. A.2.4.1-A.2.4.2 — OK

Evidencia: `VERIF_SISMOA_TituloA_p020.png` (A-20).
Párrafo inicial de A.2.4 ("debe ser determinado por el ingeniero geotecnista a partir de unos datos geotécnicos
debidamente sustentados"), A.2.4.1, A.2.4.1.1 y el comienzo de A.2.4.2 ("seis tipos de perfil … 30 m superiores del
perfil para los perfiles tipo A a E") literales.

Forma: entre A.2.4.1.1 y A.2.4.2 la imagen trae A.2.4.1.2 (*Procedimientos alternos*, remite a A.2.1.2); el pasaje lo
omite sin marca "[...]". El campo `numeral` no lo incluye, así que no es error, pero conviene marcar la omisión.

## 2. Tabla A.2.4-1 — OK

Evidencia: `VERIF_SISMOA_TituloA_p022.png` (A-22).
A.2.4.4 literal. Tabla: A v̄s ≥ 1500; B 1500 > v̄s ≥ 760; C 760 > v̄s ≥ 360 o N̄ ≥ 50 o s̄u ≥ 100 kPa; D 360 > v̄s ≥ 180
o 50 > N̄ ≥ 15 o 100 > s̄u ≥ 50 kPa; E 180 > v̄s o H > 3 m con IP > 20, w ≥ 40 %, s̄u < 50 kPa; F1–F4 (H > 3 m; H > 7.5 m
con IP > 75; H > 36 m) ✓. A.2.4.5.1 y A.2.4.5.2 literales ✓. Las dos incoherencias del original que declara la
`nota_lectura` ("mayor de 3 m" vs "de 3 m o más"; "w ≥ 40%" vs "mayor del 40%") están en la imagen ✓.
`perfil_por_vs` implementa bien los umbrales (igualdad hacia el perfil más rígido, como la tabla).

## 3. Tabla A.2.4-3 (Fa) — OK

Evidencia: `VERIF_SISMOA_TituloA_p023_TablaA.2.4-3_250dpi.png`, `..._p023.png`; Figura A.2.4-1 en `..._p024.png`.
A.2.4.5.5 literal ("Para valores intermedios de Aa se permite interpolar linealmente…"). Filas A 0.8×5; B 1.0×5;
C 1.2/1.2/1.1/1.0/1.0; D 1.6/1.4/1.2/1.1/1.0; E 2.5/1.7/1.2/0.9/0.9; F "véase nota" (con "Véase" en mayúscula en la
columna 0.4, así en el original) ✓. Nota de F literal ✓. La Figura A.2.4-1 (A-24) coincide.
`numpy.interp` deja constantes los extremos (probado: Aa = 0.05 → 1.6, Aa = 0.6 → 1.0 en perfil D), que coincide con
los encabezados "Aa ≤ 0.1" y "Aa ≥ 0.5". La mención del A.2.10.1.4 del D.092/2011 en la `nota_lectura` está confirmada
en `VERIF_SISMOA_D092-2011_p005.png`: "(a) Proyectos diseñados de acuerdo con lo dispuesto en el Título E".

## 4. Tabla A.2.4-4 (Fv) — OK

Evidencia: `VERIF_SISMOA_TituloA_p024_TablaA.2.4-4_250dpi.png`, `..._p023.png` (A.2.4.5.6 original),
`VERIF_SISMOA_D092-2011_p005.png` (D.092, 2/97); Figura A.2.4-2 en `..._p025.png`.
Filas A 0.8×5; B 1.0×5; C 1.7/1.6/1.5/1.4/1.3; D 2.4/2.0/1.8/1.6/1.5; E 3.5/3.2/2.8/2.4/2.4 ✓; encabezados en Av ✓.
Original 2010 (A-23): "Para valores intermedios de Aa se permite interpolar…" = `texto_original_2010` ✓.
D.092: "En la última frase de A.2.4.5.6, la referencia a Aa debe ser a Av" → `texto` vigente ✓.

## 5. A.2.5 — OK

Evidencia: `VERIF_SISMOA_TituloA_p025.png`, `..._p026.png`.
A.2.5.1 y A.2.5.1.4 literales ("Todas la edificaciones" está así) ✓. A.2.5.1.3 (a)–(f): 200 personas, 2000 personas,
500 m² por piso, 3000 personas ✓. A.2.5.1.2 (d)–(f) literales ✓. Resúmenes entre corchetes de IV y III fieles.
A.2.5.2 literal ✓. Tabla A.2.5-1: IV 1.50, III 1.25, II 1.10, I 1.00 ✓.

## 6. A.2.6.1 — OK

Evidencia: `..._p026.png` (A.2.6-1, A.2.6-2), `..._p027.png` (A.2.6-3 a A.2.6-7 y Figura A.2.6-1).
Imagen: Sa = 1.2AvFvI/T; TC = 0.48 AvFv/(AaFa); Sa = 2.5AaFaI; TL = 2.4Fv; Sa = 1.2AvFvTLI/T²;
T0 = 0.1 AvFv/(AaFa); Sa = 2.5AaFaI(0.4 + 0.6 T/T0) ✓ (7/7). Textos de A.2.6.1 a A.2.6.1.3 literales ("puede
limitarse", "no puede ser menor", "diferentes del fundamental") ✓.
`formula_lectura`: meseta si T ≤ TC, 1/T si TC < T ≤ TL, 1/T² si T > TL. Probado: continua en TC (0.8125 = 0.8125) y
en TL; excluir la rama T0 en la FHE es correcto (la figura la rotula "En análisis dinámico, solo para modos diferentes
al fundamental"). Ejemplo del YAML reproducido: Fa 1.30, Fv 1.90, Ta 0.176 s, TC 0.702 s, TL 4.56 s, Cu 1.2,
Sa 0.8125 ✓.

## 7. A.4.2 — OK

Evidencia: `..._p063.png` (A.4.0), `..._p064.png`, `..._p065.png`, `VERIF_SISMOA_D092-2011_p006.png` (3/97),
`VERIF_SISMOA_D092-2011_p007.png` (4/97), `VERIF_SISMOA_D945-2017_p011.png` (8/44).
- A.4.2-1 (T = 2π√(Σmiδi²/Σfiδi)) y párrafo de fi/δi literales ✓.
- Tercer párrafo de A.4.2.1: el D.092 inserta ", calculado a partir de las propiedades del sistema de resistencia
  sísmica, de acuerdo con los principios de la dinámica estructural utilizando un modelo matemático linealmente
  elástico o mediante la ecuación A.4.2-1," → `texto` vigente ✓; original 2010 ("El valor de T no puede exceder CuTa…")
  ✓.
- Cu = 1.75 − 1.2AvFv, "pero Cu no debe ser menor de 1.2" ✓.
- Ta = Cth^α ✓. Tabla A.4.2-1: 0.047/0.9; 0.072/0.8; 0.073/0.75; 0.049/0.75 ✓; última fila original
  0.0062/√Cw | 1.00 ✓; D.092 la corrige a "para sistemas de muros…" ✓; D.945: "En la Tabla A.4.2-1 se suprime su última
  línea" y "Se suprime la ecuación A.4.2-4" ✓. Cw original (A-65) = `texto_original_2010` ✓.
- Última frase de A.4.2.2: texto del D.092 ("por encima de la base", "el promedio de", "menor o igual a", "donde N es
  el número de pisos…") ✓; original 2010 ✓. Ta = 0.1N ✓. A.4.2.3 literal (10 %) ✓.
- `formula_lectura`: fila 0.049/0.75, Cu con mínimo 1.2, T = Ta o min(T_modelo, CuTa) ✓.

Observación (no decisoria, sobre la duda de h de la `nota_lectura`): en el A.4.0 original la línea de hn dice
"altura en metros, medida desde la base, del piso más alto del edificio. **Véase A.4.2.2**", es decir, el texto de 2010
remitía hn a la sección del Ta. El D.945 suprime esa línea (porque la usaba también Cw), y la h de A.4.2-3 queda sin
definición. La remisión original apoya la lectura "h = altura del piso más alto desde la base"; no resuelve si con
cubierta liviana el "piso más alto" es el último diafragma o la cubierta.

## 8. A.4.3.1 — OK

Evidencia: `..._p063.png`, `..._p065.png`, `VERIF_SISMOA_D092-2011_p006.png`.
A.4.3.1 y Vs = Sa g M literales ("como fracción de la de la gravedad" así en el original) ✓. A.4.0: g = 9.8 m/s²; M
(incluido el 25 % de carga viva solo en depósitos o bodegas, "en kg"); mi, mx ✓. N: original "número de pisos de la
edificación"; D.092: "… por encima de la base" ✓ (el pasaje da la vigente y la rotula). `Vs = Sa * W` es equivalente.

## 9. A.4.3.2 — OK

Evidencia: `..._p065.png`, `..._p063.png`.
Fx = CvxVs; Cvx = mx hx^k / Σ(mi hi^k); (a) T ≤ 0.5 → k = 1.0; (b) entre 0.5 y 2.5 → k = 0.75 + 0.5T; (c) > 2.5 → k = 2.0
✓. hi, hx "altura en metros, medida desde la base" ✓. La `formula_lectura` es continua en 0.5 (1.0) y 2.5 (2.0) ✓.

## 10. A.3.3.3 — OK

Evidencia: `..._p043.png`, `..._p044.png`.
A.3.3.3 y R = φa φp φr R0 (A.3.3-1) literales, con la regla del menor φp y φa ✓. A.3.3.5.1 ("menor de 1.3 veces",
"φa = 1", "dos pisos superiores") ✓; lo omitido con "[...]" (derivas sin torsión, estructura flexible sobre rígida) no
cambia el sentido. A.3.3.8.1 (φr = 1.0) ✓. A.3.3.8.2: "más del 35 por ciento del corte basal", literales (a)–(e),
"33 por ciento", "Tipo 1bP", φr = 0.75, excepción con "al menos dos vanos … en la periferia a ambos lados de la
planta" y "longitud horizontal del muro dividida por la altura del piso" ✓.

## 11. Tabla A.3-1, fila 2.g — OK

Evidencia: `..._p052.png`, `VERIF_SISMOA_D092-2011_p006.png`.
Fila "g. Muros de mampostería confinada | el mismo | 2.0 | 2.5 | Grupo I | 2 pisos | Grupo I | 12 m | Grupo I | 18 m" ✓.
Notas 1, 2 y 4 literales (nota 4: restar 0.5 con diafragma flexible, "no debe ser menos de 2.0") ✓. El NSR-10 no tiene
columna Cd en la tabla ✓. El D.092 solo inserta la fila 2.j (R0 1.5, Ω0 2.0) después de la 2.i ✓.
`formula_lectura` ✓.

## Revisión de decretos para A.3.3.3 y la fila 2.g

- Imágenes de D.092 págs. 2/97–4/97 y D.945 pág. 8/44: confirmadas las modificaciones declaradas en el YAML.
- Búsqueda en los `.md` de `02-Ley-y-Decretos` (A.3.3.3/5/8, Tabla A.3-1, A.2.4.5, A.2.5, A.2.6.1, A.4.2, A.4.3, φr):
  ningún decreto modifica A.3.3.3, A.3.3.5.1, A.3.3.8 ni la fila 2.g. El D.945 menciona la Tabla A.3-1 solo para citar
  las filas 2.d y 2.e (R0 3.5 y 2.5, mampostería reforzada); el D.1711/2021 solo cita "F.4.A.3.3.1". Limitación: la
  búsqueda se hizo en los `.md` (algunos OCR); los `.md` del D.2525/2010 (6 kB) y del D.1580/2023 (1 kB) son muy cortos
  y no se pudieron descartar por texto (sus páginas no se leyeron como imagen).
- Relacionado, fuera de este archivo: el D.092 (3/97) cambia las celdas 1aP y 1bP de la Tabla A.3-6 ("evaluada con
  Ax = 1.0"), que fijan φp; esa tabla ya está en `TITULOD_A_ANALISIS.yaml`.

## Dudas de aplicación (no se resuelven aquí)

1. Perfil de suelo sin estudio: el Título A no da perfil por defecto (A.2.4 exige al geotecnista); suponer D o E es
   decisión de Sergio. Además A.2.4.5.7 (A-25) dice que Fa y Fv no incluyen efectos de ladera, y A.2.4.1.1 descarta
   las definiciones en ladera o suelos licuables: el YAML cita lo segundo pero no A.2.4.5.7.
2. h de Ta (A.4.2-3): sin definición tras el D.945; la remisión original de hn a A.4.2.2 apunta al piso más alto
   desde la base; falta decidir diafragma, remate o cumbrera con cubierta liviana.
3. φr para mampostería confinada: literal (e) "No hay requisitos especiales" frente al párrafo que asigna 0.75 a
   quien no cumpla (a)–(d). Y la clasificación DMO de la mampostería confinada (D.10.2.1) no se verificó contra imagen.
4. Si una casa del Título E necesita Vs (el método empírico E.3.6.4 no lo pide) y cuál es la "base" para hi.
5. Masa del remate con cubierta liviana: nivel propio o repartida (A.4.3.2).
6. A.4.2.3 (reiterar T hasta 10 %): irrelevante en la meseta, pero el motor debería comprobar T ≤ TC antes de omitirlo.
7. El valor Aa = Av = 0.25 de Neiva del ejemplo no se cotejó aquí (está en el A-4 aprobado, fuera de este archivo).
