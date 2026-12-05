# Cotejo E.060-2009: pasajes aprobados (SENCICO 2020) contra la copia del portal del MVCS

Fecha: 30-nov-2026. Verificador: subagente Claude. No se editó `CONCRETO_E060.yaml`, `inventario.yaml`, CLAUDE.md ni `motor/`.
Complementa a `COTEJO_E060_MVCS.md`. Ese cotejo usó la compilación del RNE de 2006, que trae la E.060 de 1989, y no pudo verificar el texto.

## Fuentes

| Copia | Archivo | sha256 |
|---|---|---|
| Texto de trabajo: E.060 (DS 010-2009-VIVIENDA), edición digital SENCICO, dic-2020 | `02_corpus/27_E060-2009_Concreto-armado_SENCICO-2020.pdf` | `7c1210cbd2e94dee87940988dcc633c26de0729362c3fd00602e6d8b4286ebe9` |
| Copia oficial: E.060 del portal del MVCS (Word exportado a PDF, 227 págs.) | `02_corpus/_cotejo_E060/MVCS_E060_DS010-2009.pdf` | `d88983aff04777551fe4997efef1429c37fdf46226a54acd8fe0e08aa9246e24` |

Metadatos de la copia MVCS: título "CONCRETO", creador Microsoft Word 2013, creado el 30-dic-2015 y modificado el 21-ago-2017. El texto empieza directamente en "NORMA E.060 CONCRETO ARMADO – CAPÍTULO 1" y no tiene página de decreto.
Es el texto de 2009: usa unidades SI, cita las NTP, tiene la numeración 12.x y los factores Ψ y λ.

## Método

1. Cada numeral se ubicó en la copia MVCS con PyMuPDF (`python -I -X utf8`). La región se renderizó a zoom 2,5 (en 12.3.3 b, a zoom 8) y **se revisó sobre la imagen**: la capa de texto pierde √, ψ, λ, ℓ y algunos subíndices. En la Tabla 12.2, Ψ está en fuente Symbol (U+F059).
2. Se compararon a mano el `texto` y la `formula_lectura` de cada pasaje con la imagen: cifras, fórmulas, factores, filas de tabla y condiciones.
3. Control automático adicional: se buscó en el texto MVCS de las páginas correspondientes cada palabra del `texto` de los 13 pasajes. Las únicas palabras que no aparecieron son puntuación (puntos finales, "..."), los símbolos ℓ/ψ que la capa de texto pierde, las fracciones ℓ/20… de la Tabla 9.1, que en la MVCS están en formato de ecuación, y la marca editorial "[símbolo no impreso]". No falta ninguna cifra.

Evidencias en `04_reglas/pasajes/revision/E060-2009_MVCSportal_<numeral>_p<pág>.png` (pág. = página PDF de la copia MVCS).

## Tabla por pasaje

| pasaje_id | Pág. MVCS | Resultado | Detalle | PNG |
|---|---|---|---|---|
| E060-2009#3.5.1-3.5.3.2 | 22 | idéntico | NTP 341.031 y NTP 339.186, el 0,35 % para fy > 420 MPa y la "sección transversal completa" coinciden palabra por palabra. | E060-2009_MVCSportal_3.5_p22.png |
| E060-2009#7.1 | 46 | idéntico | 180° + 4 db, no menos de 65 mm; 90° + 12 db; estribos: 6 db (≤ 5/8"), 12 db (3/4"–1"), 135° + 6 db (≤ 1"); 7.1.4 remite a 21.1. La Fig. 7.1 repite las cifras. | E060-2009_MVCSportal_7.1-7.2_p46.png |
| E060-2009#7.2-Tabla7.1 | 46–47 | idéntico | 7.2.1 a 7.2.3 coinciden: estribos 4 db (≤ 5/8"); malla 4 db (> 7 mm) o 2 db; 8 db a menos de 4 db de una soldadura. Tabla 7.1: 1/4"–1" → 6 db; 1 1/8"–1 3/8" → 8 db; 1 11/16"–2 1/4" → 10 db. | E060-2009_MVCSportal_7.1-7.2_p46.png, E060-2009_MVCSportal_7.2.3-Tabla7.1_p47.png |
| E060-2009#7.7.1 | 49–50 | idéntico | 70 mm; 50 mm (≥ 3/4") y 40 mm (≤ 5/8" y mallas); 40 mm (1 11/16" y 2 1/4") y 20 mm (≤ 1 3/8") en losas, muros y viguetas; 40 mm en vigas y columnas; cáscaras 20/15/15 mm. | E060-2009_MVCSportal_7.7.1_p49.png, E060-2009_MVCSportal_7.7.1_p50.png |
| E060-2009#8.5.1-8.5.2 | 59 | idéntico | (8-2): Ec = (wc)^1,5 · 0,043 √f'c (MPa), con wc entre 1450 y 2500 kg/m³; el exponente afecta solo a wc. (8-3): Ec = 4700 √f'c (MPa), con wc ≈ 2300. No trae versión en kg/cm². | E060-2009_MVCSportal_8.5_p59.png |
| E060-2009#9.6.2.1-Tabla9.1 | 66 | solo forma | Tabla 9.1: ℓ/20, ℓ/24, ℓ/28, ℓ/10 y ℓ/16, ℓ/18,5, ℓ/21, ℓ/8. Notas: 2300 kg/m³ y fy = 420 MPa; (a) (1,65 − 0,0003 wc), "pero no menos de 1,09"; (b) (0,4 + fy/700). Todo coincide. Única diferencia: la MVCS subraya "espesores mínimos para no verificar deflexiones" y "no soporten". | E060-2009_MVCSportal_9.6.2.1-Tabla9.1_p66.png |
| E060-2009#12.2.1-12.2.2-Tabla12.1 | 114 | idéntico | 12.1.2: √f'c ≤ 8,3 MPa. 12.2.1: ℓd ≥ 300 mm. Tabla 12.1: (fy ψt ψe λ / 2,6 √f'c) db y (fy ψt ψe λ / 2,1 √f'c) db; mismas condiciones (db, 11.5.6, 2 db). La remisión "ver Fig. 12.1" también está en la MVCS, aunque la figura se titula "Fig. 12.2.2" (forma, en el propio original). | E060-2009_MVCSportal_12.1.2-12.2.2-Tabla12.1_p114.png |
| E060-2009#12.2.3 | 115 | idéntico | (12-1): ℓd = [fy / (1,1 √f'c) · Ψt Ψe Ψs λ / ((cb + Ktr)/db)] db. (cb + Ktr)/db ≤ 2,5. (12-2): Ktr = Atr fyt / (10 s n). Definiciones de n y cb y "Ktr = 0" permitido. | E060-2009_MVCSportal_12.2.3-12.2.4_p115.png |
| E060-2009#12.2.4-Tabla12.2 | 115–116 | idéntico | Ψt 1,3/1,0; Ψe 1,5/1,2/1,0; Ψs 0,8/1,0; λ 1,3/1,0; nota (*) de 300 mm. **El tope dice "El producto: Ψt Ψs no necesita considerarse mayor que 1,7", igual que en SENCICO** (ver abajo). | E060-2009_MVCSportal_12.2.3-12.2.4_p115.png, E060-2009_MVCSportal_Tabla12.2_p116.png |
| E060-2009#12.3 | 116–117 | idéntico | ℓdc ≥ 200 mm; máx(0,24 fy/√f'c · db ; 0,043 fy · db), con 0,043 en mm²/N; (a) As req ÷ As prop, salvo en elementos con responsabilidad sísmica; (b) 0,75. **12.3.3 b) tiene el mismo hueco antes de "1/2"** (ver abajo). | E060-2009_MVCSportal_12.3_p116.png, E060-2009_MVCSportal_12.3_p117.png, E060-2009_MVCSportal_12.3.3b-zoom_p117.png |
| E060-2009#12.5 | 117–119 | idéntico | Mínimo = el menor entre 8 db y 150 mm; ℓdg = (0,24 Ψe λ fy / √f'c) db, con Ψe 1,2 y λ 1,3; factores 0,7 (65 mm lateral, 50 mm en la extensión de 90°), 0,8 (b), "0.8" con punto en (c) (también en la MVCS) y As req/As prop en (d); primer estribo a ≤ 2 db; 12.5.4. | E060-2009_MVCSportal_12.5_p117.png, _p118.png, _p119.png |
| E060-2009#12.14.2-12.15.2-Tabla12.3 | 123–124 | idéntico | 12.14.1 (autoriza el ingeniero proyectista); > 1 3/8" sin traslape salvo 12.16.2; 1/5 de la longitud y 150 mm; Clase A 1,0 ℓd y Clase B 1,3 ℓd, con mínimo de 300 mm y sin el factor de 12.2.5. Tabla 12.3: ≥ 2 → A/B; < 2 → B/B. La errata "EMPLAMES" también está en la MVCS. | E060-2009_MVCSportal_12.14-12.15_p123.png, E060-2009_MVCSportal_12.15-Tabla12.3_p124.png |
| E060-2009#12.16.1-12.16.2 | 124–125 | idéntico | 0,071 fy db (fy ≤ 420 MPa) o (0,13 fy − 24) db (fy > 420 MPa), no menor de 300 mm. En párrafo aparte: "Para f'c menor que 21 MPa, la longitud del empalme por traslape debe multiplicarse por 1,3". 12.16.2 coincide. | E060-2009_MVCSportal_12.16_p124.png, E060-2009_MVCSportal_12.16_p125.png |

**Conteo: 12 idénticos, 1 solo forma y 0 decisorios.**

## Puntos especiales

**Tabla 12.2, tope de 1,7.** La copia MVCS imprime **"El producto: Ψt Ψs no necesita considerarse mayor que 1,7"**: Ψ en fuente Symbol, seguida de *t* y de *s* en cursiva. Es el mismo texto que la edición SENCICO.
Por eso **no es una errata de la edición SENCICO 2020: el texto oficial publicado por el MVCS dice lo mismo**. La lectura Ψt·Ψe se sigue apoyando en NSR-10 C.12.2.4 b) y en ACI 318-25 Tabla 25.4.2.5 / R25.4.2.5 (ya en `cotejo_errata`), pero ahora es una interpretación que se aparta del texto oficial literal, y no la corrección de una errata editorial.
Hay que ajustar la frase del campo `cotejo_errata` ("errata de esta edición"); la decisión la toma Sergio.
En barras sin epóxico el resultado no cambia, porque Ψe = 1,0 y el producto queda en ≤ 1,3.

**12.3.3 b).** La MVCS dice "o dentro de estribos␣␣1/2" de acuerdo con 7.10.5". A zoom 8 hay un espacio en blanco, sin glifo, sin dibujo vectorial y sin imagen (PyMuPDF no encuentra *drawings* ni imágenes en la página). Es lo mismo que en SENCICO: **el símbolo tampoco está en la copia oficial**. Parece un carácter de fuente Symbol (probablemente "≥") que se perdió al exportar el Word.
La lectura "estribos de 1/2" o mayores" sigue dependiendo del ACI (en ACI 318-08 12.3.3 b dice "No. 4 ties … not more than 100 mm"); la fuente peruana no la resuelve.

**12.16.1: orden del ×1,3 y del mínimo de 300 mm.** La MVCS tiene la misma redacción: primero "pero no debe ser menor que 300 mm." y luego, en párrafo aparte, el ×1,3 para f'c < 21 MPa. **No resuelve el orden.** La lectura de la `formula_lectura` (el ×1,3 se aplica después del mínimo) sigue siendo una interpretación. Solo cambia el resultado cuando 0,071 fy db < 300 mm, es decir con db < 10 mm y fy = 420 MPa.

**Otros puntos pedidos, todos idénticos:** Tabla 9.1 y su nota (a); 7.7.1 (70/50/40/20 mm y cáscaras 20/15/15); 8.5 (4700 √f'c y la fórmula con wc); Tabla 7.1; 12.5 (0,24 Ψe λ fy/√f'c, mínimos 8 db y 150 mm); Tabla 12.1; Tabla 12.3; √f'c ≤ 8,3 MPa.

## Modificaciones posteriores a 2009

La copia MVCS no trae ninguna nota de modificación, ningún decreto ni ninguna fecha posterior a 2009 en estos numerales. Se buscaron en todo el PDF "D.S.", "Decreto", "Resolución Ministerial", "modificad…" y los años 2010–2026. Las únicas coincidencias son usos técnicos de "modificado" (págs. 9, 33, 135, 144 y 156). Los metadatos (creación 2015, modificación 2017) indican que el archivo se rehízo, pero el texto de estos 13 numerales coincide con la edición SENCICO 2020.
No se consultaron fuentes fuera del corpus (El Peruano) para descartar modificaciones que el portal no haya incorporado.

## Conclusión

Los 13 pasajes aprobados de `CONCRETO_E060.yaml` coinciden con la copia del portal del MVCS en todas las cifras, fórmulas, factores, filas de tabla y condiciones: 12 son idénticos y uno solo tiene diferencias de forma (subrayados de la Tabla 9.1). No hay diferencias decisorias.
Con esto, el texto SENCICO 2020 queda cotejado para estos numerales. Que el `estado_version` pase a `verificada` lo decide Sergio, igual que con la E.070 (opción A).
Lo único que cambia de fondo: "Ψt Ψs ≤ 1,7" y el símbolo ausente de 12.3.3 b) **están en el texto oficial**, no son defectos de la edición SENCICO. La nota `cotejo_errata` de la Tabla 12.2 debería decir "texto oficial (MVCS y SENCICO) dice Ψt Ψs; se aplica Ψt·Ψe por NSR-10 y ACI".
