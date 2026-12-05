# Cotejo de NSR-10 Título A (doc 09) y Decreto 945/2017 (doc 10)

**29-nov-2026.** El cotejo lo hizo Claude; **la decisión es de Sergio**. No se descargó nada: se usó el corpus de Sergio en `G:\My Drive\03_CORPUS\01_Normas\01-NSR-10\`. Mismo método que `COTEJO_NSR10_E.md`.

## 1. Qué se usa de cada documento

| Pasaje aprobado | Documento | Para qué |
|---|---|---|
| `NSR10-TituloA#A.2.2.3` | Título A (doc 09) | Definición de Aa (regla R-CO-NSR10-E.3.6.4) |
| `Decreto-945-2017#A.1.3.11` | D.945 (doc 10, pág. PDF 7) | Alcance: casas de 1 y 2 pisos que pueden usar el Título E |
| `Decreto-945-2017#E.1.1.1.1` | D.945 (doc 10, pág. PDF 34) | Alcance del Título E: "máximo 5 viviendas y menos de 2000 m²" |
| Apéndice A-4 (tabla, no pasaje) | Título A + D.092/2011 + D.945/2017 | Aa por municipio (`TAB-CO-A4.csv`, correcciones ya aplicadas) |

## 2. Copias disponibles

| Copia | sha256 (16) | ¿Independiente? |
|---|---|---|
| Local doc 09 (Título A) | f34bfd189e4df7a9 | — |
| Drive `01-Titulos/Titulo-A.pdf` | f34bfd189e4df7a9 | **No**: mismo archivo |
| Local doc 10 (D.945) | ceb82ea761eebe0d | — |
| Drive `02-Ley-y-Decretos/2017-06-05-Decreto-945….pdf` | ceb82ea761eebe0d | **No**: mismo archivo |
| Markdown de Drive (`.md`, `.notes.md`) | — | **No**: generados a partir de esos mismos PDF |
| minvivienda.gov.co `0945 - 2017.pdf` (en línea) | — | Sí; 19,5 MB; no se descargó |
| idrd.gov.co `titulo-a-nsr-100.pdf` (en línea) | — | Sí; 2,3 MB; no se descargó |

## 3. ¿Algún decreto posterior modifica los numerales usados?

Búsqueda de `A.1.3.11`, `E.1.1.1`, `A.2.2.3` y de cualquier `A.2.x` en los Markdown de todos los decretos del corpus de Sergio (`02-Ley-y-Decretos/`):

| Decreto | Toca A.1.3.11 / E.1.1.1.1 | Toca A.2.2.3 | Qué toca del Título A que importe aquí |
|---|---|---|---|
| 2525/2010 | No | No | — |
| 092/2011 | No | No | Figuras A.2.3-2 y A.2.3-3 (San Andrés: región 2, no 3); Apéndice A-2 (G0); **Apéndice A-4: 29 municipios** (ya aplicados en el CSV) |
| 340/2012 | No | No | — |
| 945/2017 | **Es el que los modifica** | No | A.1.3.11, A.1.3.12, A.1.4.1, A-6.3.4, E.1.1.1.1, E.7.2.2; **A-4: 6 municipios agregados** (ya en el CSV) |
| 2113/2019 | No | No | — |
| 1711/2021 | No | No | Las coincidencias "A.2.x" son del apéndice F.4.A (Título F), no del Título A |
| 1401/2023 y 1580/2023 | No | No | Solo citan "Capítulo A.2.2" para definir Aa (AIS 410-23) |

**Resultado:** ningún decreto posterior al D.945 modifica A.1.3.11 ni E.1.1.1.1, y ningún decreto modifica A.2.2.3. Los textos de los 3 pasajes aprobados siguen vigentes.

## 4. Lo que el cotejo NO cubre

- No hay copia independiente de ninguno de los dos PDF (§2). Un error de transcripción o una página faltante en la copia escaneada del D.945 no se puede descartar sin la copia oficial.
- El Título A de la copia local es el texto original de 2010 (sin las correcciones del D.092). Para A.2.2.3 da igual (no fue corregido), pero **no se debe citar ningún otro numeral del Título A** sin revisar antes el D.092.

## 4b. Cotejo con las actas de la Comisión (fuente independiente, 29-nov)

Sergio pidió usar su propio corpus. Todas las copias de los PDF que hay en él (Drive `03_CORPUS`, `00_DOCUMENTOS`, `00_APPS/normas`, `00_APPS/00_CimentacionesV02`) son el **mismo archivo** (mismo sha256), y `NSR-10 V0.pdf` está truncado (0 páginas legibles). Lo que sí es independiente son las **actas de la Comisión Asesora Permanente**, que reproducen el texto de la norma en imágenes. Se compararon las 8-gramas de cada pasaje aprobado contra las 221 actas y se revisaron las imágenes.

| Pasaje aprobado | Acta que lo reproduce | Resultado |
|---|---|---|
| `Decreto-945-2017#A.1.3.11` | Acta 185 (23-sep-2022), pág. 14, imagen | **Idéntico** palabra por palabra ("cinco o más unidades de vivienda… dos mil metros cuadrados") — `revision/Acta185_p14_A.1.3.11.png` |
| `NSR10-TituloA#A.2.2.3` | Acta 193 (20-oct-2023) | **Idéntico** salvo formato de subíndices ("Aa" escrito "A a") |
| `Decreto-945-2017#E.1.1.1.1` | Actas 161, 171, 182, 185 (2020–2022) | **Difiere en una cifra:** las actas reproducen "programas de **máximo 4** viviendas y menos de 2000 m²"; nuestra copia del D.945 (pág. 34, PDF de Minvivienda creado el 07-jun-2017) dice "**máximo 5**". El Acta 171 (pág. 26) muestra el Título E con barra de cambio y "máximo 4" — `revision/Acta171_p26_E.1.1.1.1-maximo4.png` frente a `revision/Decreto-945-2017_E.1.1.1.1_p34_detalle.png` |

**Lectura:** el texto del decreto dice 5; el texto que la Comisión reproduce desde 2020 dice 4, lo que coincide con A.1.3.11 ("cinco o más" quedan fuera, o sea máximo 4). **La decisión C5 de Sergio ("5 o más viviendas → no_aplica") ya da el mismo resultado que "máximo 4"**: el motor no cambia. Lo que cambia es cómo se cita: el pasaje E.1.1.1.1 tal como está aprobado ("máximo 5") no debe mostrarse solo al propietario; debe ir con A.1.3.11 y con la nota de esta discrepancia.

## 4c. Supervisión técnica: A.1.3.9, A.1.3.9.2 y A.1.3.12 (30-nov)

Se cotejó la página 7 del PDF del D.945 (imagen `revision/Decreto-945-2017_A.1.3.9-A.1.3.12_p07.png`) contra su Markdown y contra las actas.

| Numeral | Imagen del D.945 (pág. 7) | Actas que lo reproducen | Resultado |
|---|---|---|---|
| A.1.3.9 | "tengan o superen los dos mil metros cuadrados (2000 m²) de área construida, independientemente de su uso" | 165 (2020) y 209 (2025), entre comillas | **Idéntico** |
| A.1.3.9.2 | Exclusión del Título E "siempre y cuando se trate de menos de 5 unidades de vivienda y tengan menos de dos mil metros cuadrados (2000 m²)" | 162 (2020) y 209 (2025) | **Idéntico**. El Acta 162 cita también I.1.2.1.1: "salvo aquellas que formen parte de programas de cinco o más unidades" (mismo resultado) |
| A.1.3.11 | Ya cotejado (§4b) | 185 y 200 | Idéntico |
| A.1.3.12 | "programas de cinco o más unidades de vivienda o tenga o supere los dos mil metros cuadrados (2000 m²)" | Ninguna lo reproduce | Solo imagen = Markdown; sin fuente independiente |

A.1.3.9 y A.1.3.9.2 son coherentes con A.1.3.11 (menos de 5 viviendas): la cifra "máximo 5" aparece solo en el E.1.1.1.1 del D.945. La Ley 1796 de 2016, que da origen a estos textos, no está en el corpus.

## 4d. Separación sísmica: A.6.5.2.3 (c) y Tabla A.6.5-1 (30-nov)

El D.092/2011 apoya en estos dos textos el cambio de E.1.3.4.3 a juntas "sugeridas".

| Texto | Copia local del Título A | Decreto que lo modifica | Actas | Resultado |
|---|---|---|---|---|
| A.6.5.2.3 (c) | Pág. A-78: solo "Las edificaciones con uno o dos pisos aéreos en la colindancia no requieren separación sísmica (véase también la Tabla A.6.5-1)" | **D.340/2012** (anexo, pág. 4): agrega el caso de plataforma y torre y reemplaza la Figura A.6.5-1 | 121 y 125 lo reproducen idéntico al D.340; 112, 121 y 203 lo interpretan | Primera frase igual en las tres fuentes. **Citar el texto del D.340** |
| Tabla A.6.5-1 | Pág. A-79 | Ninguno (092, 340, 945, 2113, 1711) | 186 (2023) la reproduce con sus 2 notas | **Idéntica** |

Para la app: con 1 o 2 pisos aéreos en la colindancia no se requiere separación sísmica en ningún tipo de colindancia (fila "1 y 2 pisos"), lo que confirma la lectura de E.1.3.4.3 (juntas sugeridas). El Acta 203 aclara que siguen aplicando los demás literales (a)–(h) de A.6.5.2.3. Pasajes **APROBADOS por Sergio (30-nov)** en `SET_complementarios.yaml`; evidencias `revision/NSR10-TituloA_A.6.5.2.3_p78.png`, `revision/NSR10-TituloA_Tabla-A.6.5-1_p79.png`, `revision/Decreto-340-2012_A.6.5.2.3c_p04.png`. El D.340/2012 no está en `inventario.yaml` (se usó la copia del corpus de Sergio).

## 5. Decisión de Sergio

**29-nov: opción A ampliada con el cotejo contra las actas (§4b).** Título A y D.945 quedan `verificada` solo para A.2.2.3, A.1.3.11 y el A-4. Para el alcance se cita A.1.3.11 y el Acta 197. Ver `NORMATIVA_APLICABLE_CO.md`.

Opciones que se plantearon:

- **Opción A (sin descargar):** dar por verificados solo los 3 pasajes y el A-4 corregido (`estado_version: verificada`, con `alcance_verificacion` limitado a esos numerales).
- **Opción B (con copia oficial):** descargar D.945 (minvivienda, 19,5 MB) y Título A (IDRD, 2,3 MB), cotejar las 3 páginas contra la copia local y entonces marcar `verificada`.
