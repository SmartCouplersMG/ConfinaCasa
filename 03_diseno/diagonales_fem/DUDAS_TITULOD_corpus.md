# Dudas de aplicación del NSR-10 Título D: qué dice el corpus local (4-dic-2026)

Trabajo de solo lectura: no se editó nada del proyecto. Las fuentes son las copias del Drive de Sergio (`G:\My Drive\03_CORPUS\...`), `C:\Sergio_Proyectos\00_DOCUMENTOS\10_NORMAS\03-ACI\ACI-530-Mamposteria\` y el corpus del proyecto. El texto del Título D sale de `Titulo-D.md`, una conversión del PDF; las páginas impresas se indican como D-nn. **[Texto]** es lo que dice una fuente. **[Inferencia]** es una lectura mía.

## Búsquedas sin resultado (valen para las tres dudas)

- **Actas de la Comisión Asesora** (`03-Actas-Reglamentarias`, 587 archivos .md): busqué "D.10.3", "niveles por encima", "D.10.7", "Amv" y "perforación horizontal".
  - Ninguna acta trata D.10.3.4, la N de D.10.0, Amv ni Pu en D.10.7.7.
  - Lo único sobre el Capítulo D.10 son consultas de alcance (actas 122, 134, 161, 186 y 197) y el Acta 123, que se cita en la duda 2.
- **Decretos** (`02-Ley-y-Decretos`): busqué "D.10." y "D.5.4". Solo el anexo del D.1580/2023 cita D.10.3.3 (h/t ≤ 25). **No hay errata oficial** de D.10.3.4, de D.5.4.5 ni de D.10.7.7. Esto coincide con la nota del propio YAML.
- **NSR-98:** no hay Título D de la NSR-98 en el Drive ni en 00_DOCUMENTOS. Tampoco hay comentario AIS del Título D: el Título D del corpus es el reglamento sin comentario (README del corpus, fila 35).
- **Libros y literatura:** no hay San Bartolomé, Gallegos ni Meli. El de San Bartolomé del proyecto (doc 05) es solo el capítulo 4, de construcción. No hay tesis.
  - Revisé `02_Libros/06-Mamposteria` y `03_Articulos/07-Mamposteria`: ningún texto trata la N de D.10.3-1.
  - El Manual AIS-FOREC solo reproduce el Mo del Título E de la NSR-98.
- **Consolidado NSR-10** (`04-Consolidado/NSR-10_Consolidado.md`, línea 48995): repite la misma definición, "N = número de niveles por encima del nivel considerado".

---

## Duda 1. ¿Qué vale N en la ecuación D.10.3-1?

### Qué dice el texto

- **D.10.3.4 (p. D-55):** "El área mínima de muros confinados por nivel en cada dirección principal, esta limitada por la siguiente expresión". La ecuación es Am ≥ N·Aa·Ap/20 (recorte de la imagen en `Titulo-D.vision.md`: "verificado a 4×").
- **D.10.0 (p. D-53):** "N = número de niveles por encima del nivel considerado". También dice "Ap = área del piso en el nivel considerado" y que dentro de Am "se incluyen las columnas de confinamiento".
- **Nomenclatura general D.2.4** (`Titulo-D.md` l. 510): repite "número de niveles por encima del nivel considerado, Capítulo D.10".
- **Título E, E.3.6.4 (pasaje aprobado en `04_reglas/pasajes/CO_TituloE_E.3.6.4.yaml`), que es el requisito equivalente para casas:**
  - Ap es "(a) Igual al área de la cubierta en construcciones de un piso".
  - Para el 2.º nivel es "(b) … área de cubierta".
  - Para el 1.er nivel es "(c) … área de cubierta más el área de entrepiso".
- **E.070, 19.2b (pasaje aprobado `PE_E070_19.2b.yaml`):** "N es el número de pisos del edificio". Es solo una analogía.

### Qué no se encontró

No hay acta, errata, comentario ni literatura que aclare si N cuenta el nivel considerado.

### [Inferencia]

1. Al pie de la letra, N = 0 en el último nivel, y entonces la ecuación no exige muro. Eso contradice el título del numeral ("área mínima de muros … por nivel", que vale para todo nivel) y deja sin requisito a una casa de un piso.
2. El Título E, para el mismo fin, carga cada nivel con las losas que soporta, contando la suya: cubierta en el último; cubierta más entrepiso en el 1.º. Si "nivel" se entiende como la losa que apoya el piso considerado, N = número de losas sobre los muros de ese piso, y eso incluye la suya. Con esta lectura: 1 piso → N = 1; casa de 2 pisos → N = 2 en el 1.º y N = 1 en el 2.º.
3. Comparación numérica de órdenes de magnitud, no de la norma:
   - Con N = 1, D.10.3-1 da L ≥ (Aa/20)·Ap/t; con t en mm queda L ≥ (50·Aa)·Ap/t (m).
   - Para Aa 0,20 eso es 10·Ap/t, y el Mo del Título E es 17. Para Aa 0,40 es 20·Ap/t, y Mo es 33.
   - El Título E queda unas 1,65 veces más exigente que D.10.3-1 con N = 1. Esto es coherente con que un método empírico sea más conservador. Con N = 0 la comparación no tendría sentido.

### Propuesta para que decida Sergio

Leer N como el número de niveles (losas) que cargan los muros del piso considerado, contando el suyo; es decir, N = pisos totales − piso considerado + 1. En la app, citar la definición literal y una nota: «se cuenta el nivel considerado; al pie de la letra daría N = 0 en el último piso, lo que anula el requisito; lectura análoga a E.3.6.4 (b) y (c)». Si se quiere cerrar la duda con autoridad, la vía es una consulta a la Comisión, porque en las actas no hay respuesta.

---

## Duda 2. ¿Qué Amv usar con unidad de perforación horizontal, y se incluyen las columnas?

### Qué dice el texto

- **D.3.6.5 (l. 957):** la unidad de perforación horizontal "sólo se pueden utilizar en … mampostería de muros confinados, mampostería de cavidad reforzada y mampostería reforzada externamente". **Sí se permite en mampostería confinada estructural.**
- **D.10.3.2 (p. D-54):** "Las unidades de mampostería pueden ser de perforación vertical, de perforación horizontal o macizas".
- **Tabla D.10.3-1:** pide f′cu ≥ 3 MPa al "Bloque de perforación horizontal de arcilla". Para el bloque de perforación vertical la tabla añade "(sobre área neta)"; para el de perforación horizontal no dice sobre qué área.
- **D.10.3.2.2 (pp. D-54 y D-55):** "Sólo se permite el uso del bloque de perforación horizontal de arcilla en edificaciones de uno y dos pisos y en los dos pisos superiores de edificaciones de más de dos pisos". En esos pisos superiores se limita a muros con Pu/Ae ≤ 0,15 f′m.
- **D.5.4.1 (p. D-36):** Ae es "la suma del área mínima de contacto entre el mortero de pega y la unidad de mampostería y el área inyectada … En la mampostería confinada incluye el área de los elementos de confinamiento."
- **D.5.4.5.2 (p. D-37):** "sólo el alma de la sección resiste esfuerzos cortantes y Amv es el área neta del alma … Generalmente Amv = b ℓw … No obstante, cuando hay concentraciones de celdas inyectadas con mortero de relleno en los extremos del muro, el ancho efectivo para este propósito debe calcularse en la zona central del alma."
- **D.10.7.3 (p. D-57):**
  - "(b) … el muro es un elemento homogéneo que incluye la porción de mampostería y los elementos de confinamiento".
  - "(c) … debe considerarse que los elementos de confinamiento son equivalentes a celdas inyectadas con mortero de relleno, a menos que … se indique explícitamente algo diferente."
- **D.10.7.7 (p. D-60):** "toda la fuerza cortante sobre el muro debe ser resistida por la mampostería, y se supone que no hay contribución a la resistencia a cortante por parte de los elementos de confinamiento."
- **D.3.7.2.3:** f′m se obtiene dividiendo "por el área neta de la mampostería que tiene el murete ensayado".
- **Acta 123 (16-dic-2014, p. 51)**, comentarios de la Comisión a un manual de Build Change, punto 10. Dice que el enfoque de la NSR-10 «es que se usa el área bruta de la pieza» y que «un diseñador nunca entra en el detalle de las paredes verticales de la pieza de bloque de perforación horizontal». Añade que «la pieza de 12 cm nominales en realidad tiene 11 cm» y que el error está también en «el cálculo del área de muros».
  - Ojo: la frase anterior del acta habla de «bloque de perforación vertical». El contexto es un manual de vivienda, no D.5.4.5.

### Qué no se encontró

Ningún numeral, acta ni texto dice expresamente qué Amv usar con unidad de perforación horizontal.

### [Inferencia]

1. Columnas: D.10.7.3 (c) dice que las columnas equivalen a celdas inyectadas, y están en los extremos. D.5.4.5.2 manda entonces calcular b en la zona central del alma. La Comisión, por su parte, dice que cortante lo resiste solo la mampostería. **Las columnas no aportan ancho a Amv**: b es el de la mampostería.
2. Lo que el texto no resuelve es si ℓw es la longitud total o solo la del paño de mampostería.
   - "Amv = b ℓw" usa ℓw, la longitud del muro, y el muro "incluye … los elementos de confinamiento" (D.10.7.3 b). Eso apunta a ℓw total.
   - La E.070 hace lo mismo en 26.3 (pasaje aprobado): "L = longitud total del muro (incluyendo a las columnas en el caso de muros confinados)".
3. Ancho b con perforación horizontal: el Acta 123 apoya usar el área bruta de la pieza (espesor real, 110 mm para la de 120 nominal) sin descontar paredes ni celdas. Es una opinión de la Comisión sobre una guía de vivienda; no es una interpretación formal de D.5.4.5.

### Propuesta para que decida Sergio

- Usar Amv = t_real × ℓw, con t_real el espesor real de la unidad (por ejemplo 110 mm, según el Acta 123), ℓw la longitud total entre bordes exteriores de columnas y b sin el ancho extra de las columnas.
- Variante conservadora para mostrar como sensibilidad: ℓw solo del paño de mampostería, entre caras de columnas.
- En cualquiera de las dos, citar D.5.4.5.2, D.10.7.3 (c), D.10.7.7 y el Acta 123 punto 10, y marcarlo como lectura de la app.

---

## Duda 3. ¿Qué Pu usar en la ecuación D.10.7-18 bajo sismo?

### Qué dice el texto

- **D.10.7.7 (p. D-60):** "Pu, en este caso, es la carga axial mayorada que actúa simultáneamente con la máxima fuerza cortante mayorada solicitada, Vu".
- **D.10.0:** "Pu = fuerza axial de diseño solicitada en compresión sobre el muro, en N".
- **B.2.4.2 (`Titulo-B.md`, pp. B-6 y B-7):** las combinaciones con sismo son (B.2.4-5) 1.2D + 1.0E + 1.0L y (B.2.4-7) 0.9D + 1.0E + 1.6H.
  - B.2.4.2.2 permite "reducir a 0.5 el factor de carga de carga viva, L, en las combinaciones B.2.4-3, B.2.4-4 y B.2.4-5" (salvo estacionamientos, lugares de reunión pública y L0 > 4,8 kN/m²).
  - B.2.4.1 avisa que no deben mezclarse las combinaciones NSR-10 con los φ de la NSR-98.
- **TMS 402-11 / ACI 530-11** (`TMS-402-11_ACI-530-11_ASCE-5-11_Code.md`):
  - La notación (p. 25 del PDF) define "Pu factored axial load".
  - En la Ec. 3-23, Vnm = 0,083[4,0 − 1,75(Mu/(Vu dv))]An√f′m + 0,25Pu (conversión SI, p. 219 del PDF). El OCR de esa ecuación está dañado; conviene verificarla con la imagen.
  - En lo legible de la copia no hay comentario que diga qué combinación usar para Pu.
- **NSR-10 D.5.8.4.2 (Tabla D.5.8-2):** usa también "+ 0.25Pu" en Vm, sin más precisión.
- **E.070 26.3 (pasaje aprobado `E070-2006#26.3`, METODOS_PE.yaml):** Vm = 0,5 v′m·α·t·L + 0,23 Pg, con "Pg = carga gravitacional de servicio, con sobrecarga reducida (NTE E.030)". Es una carga **sin mayorar**, con el porcentaje de carga viva de la E.030, y entra con un coeficiente menor (0,23).

### Qué no se encontró

- Ningún acta ni comentario del Título D aclara qué combinación usar para Pu.
- Las fórmulas ACI o TMS se citan solo como analogía: la copia OCR de TMS no trae un comentario sobre este punto.

### [Inferencia]

1. Las dos combinaciones con sismo (B.2.4-5 y B.2.4-7) llevan la misma E, así que las dos producen la "máxima Vu". "Simultáneamente" obliga a revisar ambas.
2. Como Pu aumenta Vn, gobierna la de menor compresión: **0,9D** (más el efecto axial propio de E sobre el muro, si el análisis lo da; en un muro aislado suele ser pequeño). Usar 1.2D + L quedaría del lado inseguro.
3. Comparación con la E.070: en D.10.7-18, si Amv ≈ Ae, el término vale Pu·Amv/(3Ae) ≈ 0,33 Pu. Con Pu = 0,9D eso es ≈ 0,30 D. La E.070 da 0,23·(D + 25 % L). Son del mismo orden. Comparación propia, no normativa.

### Propuesta para que decida Sergio

- Pu = compresión mayorada de la combinación 0.9D + 1.0E (B.2.4-7), con D solo de carga muerta (peso propio del muro y losas tributarias) y sin carga viva.
- Opcional: calcular también Vn con 1.2D + 1.0E + 0.5L y reportar el menor.
- Citar D.10.7.7 ("simultáneamente con la máxima … Vu") y B.2.4.2, y marcarlo como lectura de la app.
- Para Perú no cambia nada: se mantiene Pg de servicio de 26.3, como ya está aprobado.

---

## Resumen

| Duda | ¿Lo resuelve una fuente? | Propuesta (decide Sergio) |
|---|---|---|
| 1. N en D.10.3-1 | No: no hay acta ni errata; la definición literal da N = 0 en el último nivel | N cuenta el nivel considerado (análogo a E.3.6.4 b/c) |
| 2. Amv con perforación horizontal | En parte: D.10.3.2 y D.3.6.5 la permiten; D.5.4.5.2 + D.10.7.3 (c) excluyen las columnas del ancho; el Acta 123 dice «área bruta de la pieza» | Amv = t_real × ℓw total, sin aporte de columnas al ancho; ℓw solo del paño como sensibilidad |
| 3. Pu en D.10.7-18 | En parte: "simultáneamente con la máxima Vu" (D.10.7.7) + combinaciones B.2.4 | Pu de 0.9D + 1.0E (la que da menor Vn) |
