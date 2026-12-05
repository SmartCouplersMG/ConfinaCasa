# Cotejo de los 11 pasajes aprobados de la E.050 contra la separata oficial de El Peruano

Fecha: 30-nov-2026. Verificador: subagente de Claude (cotejo contra imagen renderizada, no solo capa de texto).
No se modificó `SUELOS_E050.yaml`, `inventario.yaml`, `CLAUDE.md` ni `motor/`.

## Documentos

| Rol | Archivo | sha256 |
|---|---|---|
| Texto de trabajo (edición SENCICO dic-2020) | `02_corpus/26_E050-2018_Suelos-cimentaciones_SENCICO-2020.pdf` | `883616ad21798f5eea6c49d8e42302fb7adf6efd4c75167599c5380625e3867b` |
| Copia oficial (Separata Especial de El Peruano) | `02_corpus/_cotejo_E050/MVCS_E050_RM406-2018.pdf` | `1877822c786a8747b9520934b97bdab5b3e505ab37ec9cbb28625442756160a3` |

**Datos de publicación confirmados en la imagen** (PNG `E050-2018_ElPeruano_cabecera_p1.png`, `_RM406_p22.png`, `_RM406-art1_p23.png`):
- Separata Especial, *Normas Legales*, **lunes 3 de diciembre de 2018** (firma digital Editora Perú 03/12/2018 04:29:25).
- Págs. 3–21: RM N° 400-2018-VIVIENDA (EM.020). Pág. 22: **RM N° 406-2018-VIVIENDA**, Lima, 30 de noviembre del 2018; art. 1: "Modifícase la Norma Técnica E.050 'Suelos y Cimentaciones' … que forma parte integrante de la presente Resolución Ministerial". Firma Javier Piqué del Pozo. Disposición complementaria transitoria única: proyectos con expediente aprobado o licencia solicitada antes de la vigencia se rigen por el texto del DS 011-2006-VIVIENDA.
- La E.050 ocupa las págs. 23–68 de la separata.

**Numeración:** la numeración de artículos y numerales de la separata coincide con la de los pasajes (arts. 4, 5, 6, 10, 24, 25, 26, 35, 37, 38), con **dos erratas de impresión en la separata** en el art. 35: imprime "35.34." donde corresponde 35.3.4 y "35.5.5." donde corresponde 35.3.5 (se ubican entre 35.3.3 y 35.4, así que es errata tipográfica). La edición SENCICO las corrige a 35.3.4 y 35.3.5, que es lo que citan los pasajes.

## Resultado por pasaje

Criterio: **idéntico** = mismas palabras y cifras; **solo forma** = diferencias de puntuación del numeral, mayúsculas de encabezados de tabla, subtítulos omitidos por selección, notación de fórmula o numeración impresa con errata, sin cambio de cifra, condición ni alcance; **DECISORIA** = cambia cifra, condición o alcance.

| pasaje_id | pág. separata | resultado | detalle | PNG (en `04_reglas/pasajes/revision/`) |
|---|---|---|---|---|
| E050-2018#5.33-5.36 | 25 | idéntico | 5.33 y 5.36 palabra por palabra; "no menos de 3 puntos", "a 3 m", "no mayor a 3", "menor a 500 m²", "Platea o Solado". Solo el punto tras el numeral ("5.33." en la separata). La lista de 5.35 citada en la nota también coincide. | `E050-2018_ElPeruano_5.33-5.36_p25.png` |
| E050-2018#5.51 | 26 | idéntico | Igual; 5.52 (PRS con experiencia en sostenimiento) también coincide con la nota. | `E050-2018_ElPeruano_5.51_p26.png` |
| E050-2018#6 | 26–27 | solo forma | Cifras iguales: 1.50 m, "más de 500 m²", cuatro pisos, 0,20 m, 2.00 m, "menores que 500 m²", 3 puntos, 3 m, arts. 15 y 16, 16.2.1. Mismo uso de punto y coma decimal. Forma: el pasaje escribe "6.1", "6.2", "6.3" sin punto final y agrega un punto tras "elaborar un ITS". | `E050-2018_ElPeruano_6_a_p26.png`, `_6_b_p27.png` |
| E050-2018#10 | 27 | idéntico | Igual palabra por palabra (también el art. 11 citado en la nota de 5.51). | `E050-2018_ElPeruano_6_c-10_p27.png` |
| E050-2018#24 | 41 | idéntico | Lista de suelos no permitidos y remisión a 25.4 iguales. | `E050-2018_ElPeruano_24-25_p41.png` |
| E050-2018#25 | 41 | idéntico | 7,5 cm (3"), 30 %, ¾", malla 200, 50 %, IP 6, 12 %, 90 %, 95 %, NTP 339.141, 250 m², tres controles, 25 m², 0,30 m; remisiones a 25.4.1 iguales (incluida la remisión de 25.5 a 25.4.1). | `E050-2018_ElPeruano_24-25_p41.png`, `_25-26.1_p41.png` |
| E050-2018#26.1-26.2 | 41–42 | idéntico | 26.1, 26.2 (0,80 m dos veces, igual redacción "portantes o no portantes no arriostrados lateralmente") y 26.5 iguales. 26.3 (0,40 m, vivienda de interés social de hasta dos pisos) coincide con la nota. | `E050-2018_ElPeruano_25-26.1_p41.png`, `_26.2-26.5_p42.png` |
| E050-2018#35 | 47–48 | solo forma | Tabla 10 fila por fila igual (0; 0,1 a 2,0; 2,1 a 6,0; 6,1 a 10,0; > 10,0), umbral Ic > 6, Ic ≤ 6, NTP 339.129:1999, 339.139:1999, 339.127:1998, 339.163, 35.5 igual. Forma: (a) la separata imprime **"35.34."** y **"35.5.5."**, el pasaje "35.3.4" y "35.3.5" (errata de la separata, ver arriba); (b) símbolo "I<sub>c</sub>" en la separata, "IC" en el pasaje; la fórmula tampoco tiene ×100 en la separata (igual que la nota de lectura); (c) subtítulos 35.2 y 35.3 y los numerales 35.2.2 y 35.3.2 omitidos por selección. | `E050-2018_ElPeruano_35_a_p47.png`, `_35_b_p47.png`, `_35_c_p48.png` |
| E050-2018#37 | 48–49 | solo forma | LL ≥ 50, NTP 339.129, 339.128, 339.170, "Mib", Tabla 11 completa igual (7 kPa (0,07 kgf/cm2); > 30/> 32/> 37; 20–30/23–45/18–37; 10–20/12–34/12–27; < 10/< 20/< 17; ref. Earth Manual 1998), 37.4.1–37.4.3 y 37.5 iguales. La fórmula "Actividad (A) = IP / %<2 μm" está bajo la Figura 8 (pág. 49). Forma: la separata escribe "2μ m"; subtítulos 37.2, 37.4 y el numeral 37.2.2 omitidos por selección. | `E050-2018_ElPeruano_37_a_p48.png`, `_37_actividad_p49.png`, `_37_b_p49.png` |
| E050-2018#38 | 49–51 | solo forma | 15 m (dos veces), SPT NTP 339.133 cada 1 m, Tabla 13 (> 50 %; 10 % < PL ≤ 50 %; 5 % < PL ≤ 10 %; < 5 %; Iwasaki 1984), FS<sub>L</sub> = CRR<sub>M</sub> / CSR, Tabla 13A (A 1.25, B 1.15, C 1.00, con punto decimal), PL > 10 % y ≤ 10 %, 38.6.1–38.6.4 iguales. Forma: la tabla se titula "TABLA 13A" (el pasaje escribe "13.A", como el texto de 38.5.8); el pasaje quita el punto final de algunos numerales; 38.4.2 y 38.5.1–38.5.7 omitidos con "[...]". | `E050-2018_ElPeruano_38_a_p49.png`, `_38_b_p50.png`, `_38_c_p50.png`, `_38_d_p51.png` |
| E050-2018#4.4 | 24 | idéntico | 4.3 y 4.4 iguales palabra por palabra. | `E050-2018_ElPeruano_4.3-4.4_p24.png` |

Método: cada región se renderizó con PyMuPDF (zoom 2,4–3) y se leyó la imagen; además, se hizo un diff por palabras de cada `texto` contra la capa de texto de la separata (que es buena, con ligaduras "ﬁ " partidas) para no pasar por alto palabras sueltas. El diff solo marcó las diferencias de forma listadas.

## Conclusión

- **6 idénticos, 5 solo forma, 0 decisorios.** Ninguna cifra, condición ni alcance de los 11 pasajes difiere de la separata oficial.
- La edición SENCICO 2020 reproduce fielmente el texto de la RM 406-2018-VIVIENDA (El Peruano, 3-dic-2018) en los numerales cotejados, y corrige dos erratas de numeración de la separata (35.34 → 35.3.4; 35.5.5 → 35.3.5).
- Sugerencia (decide Sergio): los 11 pasajes pueden pasar de `pendiente_cotejo_oficial` a `verificada` para estos numerales, citando la página de la separata (como se hizo con la E.070 y la compilación MVCS). Al citar 35.3.4 y 35.3.5 conviene anotar que la separata los imprime como "35.34" y "35.5.5".
- No se revisó el resto de la norma (solo los numerales de los 11 pasajes y los citados en sus notas: 5.35, 5.52, 11, 26.3).
