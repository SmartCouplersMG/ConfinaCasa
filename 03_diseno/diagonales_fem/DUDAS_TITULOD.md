# Dudas de aplicación del Título D (4-dic-2026)

Resumen de dos búsquedas independientes: corpus local (Drive de Sergio, 587 actas .md, 00_DOCUMENTOS, índice del
proyecto) en `DUDAS_TITULOD_corpus.md` y web en `DUDAS_TITULOD_web.md` (citas y URL en cada uno). Lo que sigue son
propuestas; **Sergio las adoptó las tres el 4-dic-2026** (campo decision_aplicacion de los pasajes). Ningún texto oficial zanja las tres primeras.

**Resultado común:** ninguna acta de la Comisión Asesora, ningún decreto (092/2011, 340/2012, 945/2017, 1580/2023…) ni
ejemplo resuelto colombiano aclara D.10.3-1 (N), Amv con perforación horizontal ni el Pu de D.10.7-18. No hay en el
corpus Título D de la NSR-98, ni comentario AIS del Título D, ni libros de San Bartolomé/Gallegos/Meli completos.

## 1. N en la ecuación D.10.3-1 (Am ≥ N·Aa·Ap/20)
- Texto: D.10.0 (p. D-53) "número de niveles por encima del nivel considerado"; igual en D.2.4. La NSR-98 tenía la
  misma fórmula (tesis UIS 2004, ec. 5.3).
- Al pie de la letra: N = 0 en el último piso y en casas de 1 piso (no exige muro).
- Inferencia de ambas búsquedas: "nivel" como el diafragma en la base de los muros del piso → N = n − i + 1. Es como
  cuenta el Título E (E.3.6.4: el 1.er piso lleva cubierta + entrepiso; el último, la cubierta).
- Orden de magnitud (inferencia): con esa lectura D.10.3-1 queda por debajo del Título E (≈ 0,04·Ap frente a
  ≈ 0,066·Ap en el 1.er piso con Aa = 0,40).
- **Propuesta:** N = pisos − piso + 1 (2 en el 1.º y 1 en el 2.º de una casa de 2 pisos), rotulado "lectura de la
  app"; para cerrarlo con autoridad, consulta a la Comisión.

## 2. Amv con unidad de perforación horizontal
- Se permite en confinada estructural: D.3.6.5 y D.10.3.2, con dos límites de D.10.3.2.2: solo edificaciones de 1–2
  pisos (o los 2 superiores) y **Pu/Ae ≤ 0,15 f'm**. Tabla D.10.3-1: f'cu ≥ 3 MPa.
- D.5.4.5 está escrito para perforación vertical; D.5.4.5.2: con celdas inyectadas en los extremos, el ancho efectivo
  "en la zona central del alma"; D.10.7.3 (c): confinamientos = celdas inyectadas; D.10.7.7: sin aporte de los
  confinamientos al cortante. → las columnas no aumentan el ancho.
- Divergencia en la longitud:
  - búsqueda del corpus: ℓw total (D.10.7.3 b trata el muro como homogéneo; E.070 26.3 usa L total);
  - búsqueda web: solo los paños sin columnas (ejemplo de la tesis UIS con NSR-98: Amv y Ae sin columnas).
- Acta 123 (2014, p. 51, sobre una guía de Build Change): "se usa el área bruta de la pieza"; espesor real 11 cm para
  la pieza de 12. Es una opinión sobre el área de muros, no una interpretación formal de Amv.
- **Propuesta:** Amv = t_real × longitud de los paños sin columnas (lado seguro), área bruta; mostrar ℓw total como
  sensibilidad. Agregar el control Pu/Ae ≤ 0,15 f'm de D.10.3.2.2.

## 3. Pu en D.10.7-18
- Texto: D.10.7.7 "carga axial mayorada que actúa simultáneamente con la máxima" Vu. Combinaciones de B.2.4.2:
  B.2.4-5 1,2D + 1,0E + 1,0L (L reducible a 0,5, B.2.4.2.2) y B.2.4-7 0,9D + 1,0E (Titulo-B.md, líneas 674–766;
  sin cotejar contra imagen).
- Pu aumenta Vn y ambas combinaciones dan la misma Vu → gobierna la de menor compresión (inferencia).
- Comparación: E.070 26.3 usa Pg de servicio (CM + 25 % CV) sin mayorar, con 0,23; NTC México 5.4.2 usa la combinación
  que da el menor valor y desprecia la tensión. TMS 402-11: solo "factored axial load" (OCR dañado, cotejar).
- **Propuesta:** Pu = 0,9·D por área tributaria, sin carga viva; 0 si sale tensión. Opcional: reportar el menor Vn
  entre 0,9D + 1,0E y 1,2D + 1,0E + 0,5L.

## 4. Figura A.3-1 (resuelto)
Revisada contra la imagen (A-61, `04_reglas/pasajes/revision/NSR10-TituloA_FiguraA.3-1_p61.png`): coincide con la
Tabla A.3-6. Para 5P (sistemas no paralelos) el NSR-10 no fija ángulo ni porcentaje de cortante, a diferencia de la
E.030 Tabla 12 (30° y 10 %). La figura es de 2010 y no lleva el "evaluada con Ax = 1.0" del D.092/2011.
