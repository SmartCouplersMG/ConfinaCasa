# Dudas de aplicación NSR-10 D.10 (N, Amv, Pu) — investigación web

Fecha: 4-dic-2026. Fuentes leídas de verdad (texto extraído con PyMuPDF de los PDF que guardó la herramienta de lectura). Las citas son cortas; lo marcado **[inferencia]** o **[propuesta]** es mío, no de la fuente.

Fuentes principales:
- **F1** Título D NSR-10, copia de la Comisión publicada por IDRD (texto original de 2010; no trae los decretos posteriores): https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/4titulo-d-nsr-100.pdf
- **F2** Decreto 092/2011 (Cancillería, normograma): https://cancilleria.gov.co/normograma/compilacion/docs/decreto_0092_2011.htm
- **F3** Tesis UIS (2004), metodología de diseño de mampostería con la NSR-98, con un ejemplo resuelto de muro confinado: https://noesis.uis.edu.co/bitstreams/627597e9-4e77-4823-9def-4bab9b61b563/download
- **F4** NTC Mampostería del D.F. (México), copia web, sin fecha en la portada. Por la numeración (5.4.2) y FR, es probablemente la edición de 2004: https://hightechsa.mx/articulos/articulo8/normas_para_contruccion_maposteria.pdf
- **F5** E.070 Perú 26.3: pasaje aprobado del proyecto (`04_reglas/pasajes/METODOS_PE.yaml`, cotejado con la compilación MVCS, p. 308). No se buscó en la web.
- **F6** Actas de la Comisión. No están en la web abierta indexada, así que se leyeron de las transcripciones .md del Drive de Sergio (`G:\My Drive\03_CORPUS\01_Normas\01-NSR-10\03-Actas-Reglamentarias`), no de la imagen.

---

## 1. N en la ecuación D.10.3-1

**Lo que dice la norma (F1)**
- D.10.3.4: «El área mínima de muros confinados por nivel en cada dirección principal» cumple Am ≥ N·Aa·Ap/20 (p. D-55).
- D.10.0 define:
  - N: «número de niveles por encima del nivel considerado»;
  - Ap: «área del piso en el nivel considerado, en m²»;
  - Am: área mínima de los muros del piso; «Dentro del área de los muros se incluyen las columnas de confinamiento».
- El D.092/2011 (F2) no modifica D.10.0, D.10.3 ni D.10.7. Se leyeron los tres tramos del texto: los únicos cambios al Título D en esa zona son D.1.3.1, D.2.3, D.4.9.1 y D.7.2.1.1.
- NSR-98: la tesis UIS (F3, ec. 5.3, p. ~110) transcribe la misma expresión Am ≥ N·Aa·Ap/20 para el D.10 de la NSR-98. La fórmula viene igual desde 1998.

**Lo que no se encontró**
- No hay errata, decreto, acta ni ejemplo resuelto que diga si N incluye el nivel considerado.
- En las 210 actas del Drive, ninguna cita D.10.3.4 ni D.10.3-1. Se buscaron «D.10.3», «área mínima de muros confinados» y «niveles por encima».
- La tesis UIS (F3) transcribe la fórmula, pero su ejemplo no la aplica.
- Una guía de nsr-10.com trae un ejemplo con cifras incoherentes, según el resumen del buscador; no se usó.

**[inferencia]**
- La palabra «nivel» se puede leer de dos maneras:
  - como el diafragma o entrepiso en la base de los muros estudiados: con esa lectura, en una casa de 2 pisos los muros del 1.er piso tienen N = 2 (entrepiso y cubierta encima) y los del 2.º piso tienen N = 1. N nunca es 0 en un piso que soporta algo;
  - como «el piso que contiene los muros»: al pie de la letra, el último piso da N = 0 y la exigencia desaparece. Eso contradice el propósito de la regla.
- El Título E (simplificación declarada del D.10; acta 142 recoge esa frase del tomo 1) cuenta el área de forma acumulada:
  - muros del 1.er piso de una casa de 2 pisos: cubierta + entrepiso;
  - muros del 2.º piso: cubierta.

  Es decir, el Título E cuenta los niveles que se apoyan sobre el muro, incluido el que este soporta directamente. Esa lectura equivale a N = 1 en el último piso.
- Orden de magnitud con Aa = 0,40 y la misma área A por piso:
  - Título E (Mo = 33): Am ≈ 0,033·ΣAp, es decir 0,066 A en el 1.er piso y 0,033 A en el 2.º;
  - D.10.3-1 con N = 2 y 1: 0,04 A y 0,02 A;
  - D.10.3-1 con N = 1 y 0: 0,02 A y 0.

  La lectura «niveles soportados» es la única que no deja el último piso en cero, y aun así queda por debajo del Título E.

**[propuesta]**
- Tomar N = número de niveles con masa (entrepisos y cubierta) que se apoyan en los muros del piso evaluado, contando el que descansa directamente sobre ellos: N = pisos − i + 1 para el piso i.
- Ap = área del piso evaluado.
- Rotularlo como lectura de la app, sin fuente que la confirme, y dejar la pregunta para que Sergio decida si se eleva a la Comisión.
- Como control, avisar si el resultado queda por debajo del Lmin del Título E, para las casas que caen en su alcance.

---

## 2. Amv en muros confinados de perforación horizontal

**Lo que dice la norma (F1)**
- **D.5.4.5** (p. D-36): «El área efectiva para calcular esfuerzos cortantes en muros de mampostería construidos con unidades de perforación vertical…». El numeral solo nombra la perforación vertical.
- **D.5.4.5.2:**
  - solo el alma resiste el cortante en el plano: «Amv es el área neta del alma de la sección»;
  - en general Amv = b·ℓw;
  - si hay concentraciones de celdas inyectadas en los extremos, el ancho efectivo «debe calcularse en la zona central del alma».
- **D.5.4.4.2:** b = Ae/ℓw, el ancho sólido promedio.
- **D.5.4.1:** el área efectiva Ae es el contacto mínimo mortero-unidad más el área inyectada. «En la mampostería confinada incluye el área de los elementos de confinamiento».
- **D.10.7.3 (c):** los elementos de confinamiento se consideran «equivalentes a celdas inyectadas con mortero de relleno».
- **D.10.7.7:** el cortante lo resiste toda la mampostería: «no hay contribución… por parte de los elementos de confinamiento». φ = 0,50 (D.10.7.2 d).

**Perforación horizontal permitida en confinada estructural (F1): sí, con límites**
- D.10.3.2: las unidades «pueden ser de perforación vertical, de perforación horizontal o macizas».
- D.3.6.5: las unidades de perforación horizontal solo se usan en confinada, cavidad reforzada y reforzada externamente.
- Tabla D.10.3-1: bloque de perforación horizontal de arcilla con f′cu ≥ 3 MPa.
- D.10.3.2.2: el bloque de perforación horizontal de arcilla solo se permite en edificaciones de 1 y 2 pisos o en los 2 pisos superiores, y se limita a muros con Pu ≤ 0,15 f′m·Ae.
- Contraste con Perú: la E.070 Tabla 2 restringe la unidad tubular o pandereta en muros portantes (pasaje ya aprobado en el proyecto).

**Ejemplos y tesis**
- **F3 (NSR-98, bloque de perforación vertical, φ = 0,6):**
  - muro de ℓw = 8000 mm con 4 columnas de 190 × 190 y paños libres de 2240 + 3000 + 2000 mm;
  - Ae = 7240 × 190 = 1 375 600 mm²: solo los paños, a espesor bruto, **sin las columnas**;
  - Amv = 7240 × 60 × 2 = 434 400 mm²: solo las paredes exteriores de los paños, **sin las columnas**;
  - Vn = (√10/12 + 387,1 kN/(3·Ae))·Amv, que el tope √f′m/6·Amv limita a 228,95 kN (pp. 211–212).

  Es la única aplicación resuelta encontrada. Excluye las columnas de Amv y de Ae, aunque D.5.4.1 dice que en confinada Ae las incluye.
- **Acta 123 (16-dic-2014), comentario 10 de la Comisión** sobre el manual de Build Change (F6, transcripción): «El enfoque en NSR-10 es que se usa el área bruta de la pieza». También dice que el diseñador «nunca entra en el detalle de las paredes verticales» del bloque de perforación horizontal, y que el espesor nominal de 12 cm es en realidad 11 cm.
  - Lo dice a propósito del cálculo del área de muros del manual (área de muros por nivel, no el Amv del cortante).
  - Es la pista más directa: para el bloque de perforación horizontal la Comisión usa el área bruta (espesor real × longitud).
- No se encontró ninguna tesis ni ejemplo colombiano con bloque de perforación horizontal que calcule el Amv de D.10.7-18. La guía 2025 de la Cámara de Ladrilleros solo trata la confinada no estructural.

**[inferencia]**
- D.5.4.5 está escrito para perforación vertical. Para perforación horizontal la sección de pega es continua en todo el ancho (paredes y tabiques), así que «área neta del alma» se acerca al área bruta, como dice el Acta 123.
- Por D.5.4.5.2, el ancho para cortante se mide en la zona central del alma (la mampostería), no en las columnas. Eso coincide con D.10.7.7 (las columnas no aportan) y con el ejemplo F3.
- **Comparación con otras normas:**
  - E.070 26.3 (F5): L incluye las columnas («incluyendo a las columnas en el caso de muros confinados»);
  - NTC México (F4, 5.4.2): AT incluye los castillos «sin transformar el área transversal».

  Ambas normas usan coeficientes calibrados con muros completos. La NSR-10 D.10.7.7 los excluye de la resistencia.

**[propuesta]**
- Amv = t_real × (ℓw − Σ anchos de columnas), es decir, solo los paños de mampostería, con el espesor real de la pieza y no el nominal (Acta 123).
- Para el bloque de perforación horizontal, área bruta del paño.
- Ae (para Pu/(3Ae)) con la misma área, por coherencia con F3 y del lado seguro: un Ae menor sube Pu/(3Ae), pero ese término está acotado por el tope.
- Marcar como lectura pendiente: D.5.4.1 incluye los elementos de confinamiento en Ae. Si Sergio prefiere esa lectura, Ae = t·ℓw y Amv sigue sin columnas.
- Exigir además Pu ≤ 0,15 f′m·Ae con bloque de perforación horizontal de arcilla (D.10.3.2.2).

---

## 3. Pu en D.10.7-18 bajo sismo

**Lo que dice la norma (F1)**
- D.10.7.7: Pu es «la carga axial mayorada que actúa simultáneamente con la máxima fuerza cortante mayorada».
- D.1.1.6 y D.5.3.1.1: diseño por resistencia con las combinaciones de B.2.4, con E = Fs/R.
- En B.2.4 las combinaciones con sismo son 1,2D + 1,0E + 1,0L y 0,9D + 1,0E (de memoria; no se releyó B.2.4 en esta sesión).
- El Título D no dice cuál de las dos usar en Vn: hay que revisar cada combinación con su propio Pu y Vu.

**Ejemplos**
- F3 usa un Pu dado (387,1 kN) sin decir de qué combinación sale.
- No se encontró ninguna tesis ni acta colombiana que fije 0,9D para el cortante de confinada.

**Comparación**
- **E.070 26.3 (F5):** Vm = 0,5 v′m·α·t·L + 0,23 Pg, donde Pg es la «carga gravitacional de servicio, con sobrecarga reducida»: CM + 25 % CV en vivienda (E.030). Sin factores de carga.
- **NTC Mampostería México (F4, 5.4.2, ec. 5.7):** VmR = FR(0,5 v*m·AT + 0,3P) ≤ 1,5 FR v*m·AT.
  - P debe considerar las acciones permanentes, variables instantáneas y accidentales «que conduzcan al menor valor y sin multiplicar por el factor de carga»;
  - si P es tensión, se desprecia VmR;
  - es decir, la menor carga axial probable, sin mayorar.
- **TMS 402:**
  - según fuentes secundarias (calculadora calcs.com; LA County en esfuerzos admisibles), el término es +0,25Pu, con Pu de la combinación de diseño;
  - no se encontró el texto ni el comentario de TMS 402 que diga si debe usarse 0,9D, así que no queda verificado;
  - la práctica habitual de tomar la combinación con menor axial no se confirmó con fuente primaria.

**[inferencia]** El término axial aumenta la resistencia. Tanto la NTC mexicana como el espíritu de «actúa simultáneamente» llevan a usar la carga axial mínima compatible con el sismo. En la NSR-10 eso es la combinación 0,9D + 1,0E, que suele gobernar el cortante. La E.070 usa una carga de servicio sin mayorar (D + 0,25L), que es mayor que 0,9D.

**[propuesta]**
- Evaluar Vn con el Pu de cada combinación sísmica de B.2.4 y reportar la menor razón φVn/Vu. En la práctica gobierna 0,9D + 1,0E.
- Si no hay análisis (casas de 1–2 pisos en la app), usar Pu = 0,9·D por áreas tributarias, sin carga viva, como cota inferior de lado seguro.
- Si el término sale en tensión, tomar Pu = 0.
- Documentar que es lectura de la app, equivalente a la NTC México, y distinta del Pg de la E.070.

---

## Resumen por duda

| Duda | Encontrado con fuente | No encontrado | Propuesta |
|---|---|---|---|
| 1. N | Texto D.10.0/D.10.3.4 (F1); sin cambios en D.092/2011 (F2); la misma fórmula en NSR-98 (F3) | Errata, acta, consulta o ejemplo que aclare N | N = niveles que se apoyan en los muros del piso, incluido el inmediato (N = pisos − i + 1); control contra el Título E |
| 2. Amv | D.5.4.5 (solo perforación vertical), D.5.4.1, D.10.7.3 c, D.10.7.7 (F1); perforación horizontal permitida con límites (D.10.3.2, D.3.6.5, D.10.3.2.2); ejemplo NSR-98 sin columnas en Amv ni en Ae (F3); Acta 123: área bruta de la pieza y espesor real (F6) | Ejemplo o tesis con bloque de perforación horizontal y D.10.7-18 | Amv = t_real × longitud de paños sin columnas (área bruta); Ae igual (lectura pendiente frente a D.5.4.1); Pu ≤ 0,15 f′m·Ae |
| 3. Pu | Definición D.10.7.7 y B.2.4 (F1); E.070 Pg = D + 0,25L sin mayorar (F5); NTC México: P mínima sin factor (F4) | Texto primario de TMS 402 sobre Pu; acta o tesis colombiana con 0,9D | Pu de cada combinación sísmica; sin análisis, 0,9D tributaria y 0 si sale tensión |

Advertencias:
- F1 es el texto de 2010 publicado por IDRD, no el compilado oficial con decretos.
- Las actas se leyeron de transcripciones .md, no de la imagen.
- F4 es una copia no oficial de las NTC (probablemente 2004); la edición vigente (2017/2023) no se verificó.
