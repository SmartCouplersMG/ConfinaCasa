# Metodología de cimiento a cubierta: Perú y Colombia lado a lado (hoja de revisión)

**30-nov-2026.** Borrador de Claude para revisión de Sergio. Resume y compara `METODOLOGIA_PE.md` (85 requisitos) y `METODOLOGIA_CO.md` (81 requisitos), hechas por dos subagentes en paralelo. Cifras cotejadas por muestreo contra los pasajes aprobados (13 de 13 encontradas en `04_reglas/pasajes/`). El detalle de cada requisito, con `pasaje_id`, está en los dos documentos por país.

**Cómo revisar:** en la columna "Sergio" escribe `ok`, o la corrección. Las filas marcadas **D-n** son decisiones normativas que hoy bloquean algo.

**Diferencia de fondo:**
- **Perú.** No hay método empírico (E.070 art. 2.3). La app hace un pre-chequeo de mínimos, nunca dice "cumple" y siempre deriva al ingeniero.
- **Colombia.** El Título E sí es un método empírico. Si un requisito no se evalúa, el resultado es "verificación incompleta".

## 1. Estado de partida

| | Perú | Colombia |
|---|---|---|
| Requisitos auditados | 85 | 81 |
| Cubiertos (regla o método liberado) | 18 (6 corren hoy en `motor.py`: 19.2b y sus filtros) | 11 (E.3.6.4 + 4 métodos) |
| Parciales | 62 (más de 25 son ítems de obra con cifra fija) | 13 |
| Sin cubrir | 5 sin pasaje | 57 (50 tienen pasaje aprobado, falta código; 7 sin pasaje) |
| Reglas | 19.2b liberada; 20.1 (columnas) y 14 (diafragma) en borrador | E.3.6.4 liberada; E.4.3.3 (columnas) y E.4.4.3 (anillos) en borrador |
| Falla común | Los 14 métodos liberados **no están conectados al flujo**: la app solo corre una regla por país | Igual, y además **no existe el agregador** "verificación completa / incompleta" |

## 2. Elemento por elemento

| # | Elemento | Perú (lo que la norma fija · estado) | Colombia (lo que la norma fija · estado) | Sergio |
|---|---|---|---|---|
| 1 | **Suelo / estudio** | EMS o ITS obligatorio; ITS si < 500 m² techados, ≤ 3 pisos, sin sótano; sin estudio no hay licencia; sin relleno de desmonte (E.050 6, 10, 24). Pasajes aprobados, sin regla | E.2.1.1 (apique) y E.2.1.2 (cuándo hay estudio del Título H) **sin pasaje**: hoy solo se puede derivar | ok (30-nov) |
| 2 | **Cimiento** | **La E.070 no da dimensiones.** Solo: profundidad ≥ 0,80 m (E.050 26.2, alcance por decidir), recubrimiento de 70 mm si lleva acero (E.060 7.7.1), el concreto de la columna arranca en el cimiento (E.070 11.7). Se dibuja como "lo dimensiona el ingeniero" | **Prescriptivo**: viga de cimentación de 250 × 200 mm con 4 N.º 3 (1 piso) o de 300 × 300 mm con 4 N.º 4 (2 pisos), estribos N.º 2 a 200 mm (Tabla E.2.2-1); una viga por muro estructural en anillos; viga intermedia ≥ 200 × 200 mm si el anillo tiene relación > 2 o luz > 4 m (E.2.1.4–5). Pasajes aprobados, sin código | ok (30-nov) |
| 3 | **Sobrecimiento** | Sin cifras de sección. Estribos de columna a 10 cm dentro (27.3 a.3); superficie rugosa (10.5) | Fondo ≥ 500 mm bajo el piso; sobresale ≥ 80 mm; ciclópeo ≥ 300 × 200 mm si el suelo firme está a > 700 mm (E.2.2.4); escalonado si la pendiente es > 5 % | ok (30-nov) |
| 4 | **Unidad y mortero** | Tabla 2: hueca y tubular "No" en portantes (zonas 2–3); mortero P1/P2; juntas de 10–15 mm; ≤ 1,30 m por jornada. Sin regla | Unidades NTC; mortero 7,5 MPa, 1:4 (E.3.2–3.3). Notas de plano | ok (30-nov) |
| 5 | **Espesor de muro** | t ≥ h/20 (zonas 2–3) · **método liberado** | Tabla E.3.5-1 (alta 110/110/100 mm) · método escrito, **sin pruebas** | ok (30-nov) |
| 6 | **Cantidad de muro** | Densidad ΣLt/Ap ≥ ZUSN/56 · **regla liberada** | Lmin = Mo·Ap/t · **regla liberada** | ok (30-nov) |
| 7 | **Muros que cuentan / continuidad** | L ≥ 1,20 m; continuo a la cimentación (filtros de 19.2b) | Confinado, continuo y sin aberturas (filtro de E.3.6.4); continuidad L2 vs L1 **método liberado pero la regla no lo llama** | ok (30-nov) |
| 8 | **Distribución en planta** | Proporción 1:4 (orientación, método sin pruebas) | Simetría ≤ 0,15 y ≤ mitad en un plano · **métodos liberados, sin integrar** | ok (30-nov) |
| 9 | **Esfuerzo axial / corte** | 19.1b y Vm · métodos liberados; necesitan f'm/v'm (`pe_resistencias_tabla9` **sin pruebas**) y Ve (análisis) | No aplica (empírico) | ok (30-nov) |
| 10 | **Vanos** | La E.070 no fija tamaño ni distancia a esquinas; jambas confinadas (regla 20.1 en borrador) | Vanos ≤ 35 % del muro, no en esquinas, separados > 500 mm, suma < ½ de la longitud (E.3.4) · método sin pruebas y le falta el 35 % | ok (30-nov) |
| 11 | **Columnas: ubicación** | Extremos, encuentros y jambas · **regla en borrador** (P-C4 a P-C6) | Extremos e intersecciones de muros estructurales · **regla en borrador** (C-C2 a C-C6) | ok (30-nov) |
| 12 | **Columnas: separación** | ≤ 2 × distancia entre elementos horizontales y ≤ 5 m · método liberado | ≤ min(35 t; 1,5 h; 4 m) · método liberado | ok (30-nov) |
| 13 | **Columnas: sección y acero** | Ancho = t; peralte ≥ 15 cm; Ac ≥ 15 t cm²; mínimo 4 φ 8 mm; estribos [] 6 mm 1 @ 5, 4 @ 10, r @ 25 | Ancho = t; área ≥ 20 000 mm²; 4 N.º 3 o 3 N.º 4; estribos N.º 2 a 200, los 6 primeros a 100 | ok (30-nov) |
| 14 | **Unión muro-columna** | Dentada (saliente ≤ 5 cm) o a ras con chicotes φ 6 mm (40 + 12,5 cm + doblez de 10 cm) | A ras (Título E); dentado y grafil no regulados, cualquier variación va al Título D (E.4.1.1; Acta 137) | ok (30-nov) |
| 15 | **Anclajes y traslapes** | ℓd, ℓdg y traslape B · métodos liberados; traslape de 45 db, nunca en el 1.er entrepiso (11.5) | El Título E solo pide gancho de 90°: **longitudes en el Título C, sin pasaje** | ok (30-nov) |
| 16 | **Viga solera / de amarre** | Ancho ≥ t; peralte ≥ espesor de la losa; mínimo 4 φ 8 mm | Ancho = t; área ≥ 20 000 mm²; altura ≥ 150 mm; 4 N.º 3 (ancho ≥ 110 mm) o 2 N.º 4; estribos a 100 mm en los primeros 500 mm y a 200 mm en el resto | ok (30-nov) |
| 17 | **Anillos / diafragma** | Diafragma rígido, relación de lados ≤ 4 (14) · regla en borrador | Anillos en cimentación, entrepiso y enrase (E.4.4.3) · regla en borrador | ok (30-nov) |
| 18 | **Losa de entrepiso** | Aligerado h ≥ ℓ/21 … ℓ/16 (E.060 Tabla 9.1) · método liberado; viguetas (E.060 8.11) **sin pasaje** | Tablas E.5.1-2 (maciza ≤ 4 m) y E.5.1-3 (aligerada ≤ 5,5 m, viguetas ≥ 80 mm a ≤ 600 mm) · sin código | ok (30-nov) |
| 19 | **Cubierta** | Sin diafragma rígido, máximo 1 piso; se puede obviar en el último nivel (16.1) · sin regla | Cubierta liviana Ap × 2/3 (liberado); correas ancladas a la solera; culatas con cinta (E.5.2, E.3.5.1); secciones de correas (E.9.2) **sin pasaje** | ok (30-nov) |
| 20 | **Parapetos** | Exento si < 1,00 m y retirado 1,5 h (31.7); si no, por cálculo (C1 sin pasaje) | ≤ 1,5 m: cinta y columnas a ≤ 3 m (E.5.4) | ok (30-nov) |
| 21 | **Junta con el vecino** | s ≥ 0,02·Z·S·h ≥ 0,03 m (E.030 52) · sin método | 1–2 pisos: no requiere separación sísmica (A.6.5.2.3 c); junta **sugerida** j × h (0,010 o 0,015) | ok (30-nov) |

## 3. Decisiones normativas pendientes

| D | País | Pregunta | Qué bloquea | Sergio |
|---|---|---|---|---|
| D-1 | PE | Recubrimiento de columnas y soleras: E.070 11.10 (2 o 3 cm) frente a E.060 7.7.1 (40 mm). Lectura de Claude: rige la E.070, que es la norma específica | Detalle de columna y de solera | aceptado: rige E.070 11.10 (30-nov) |
| D-2 | PE | Traslape: E.070 11.5 (45 db) frente a E.060 12.15 (clase B) | Detalle de anclajes | |
| D-3 | PE | Alcance del 0,80 m de E.050 26.2 (¿solo elementos "no arriostrados lateralmente"?) | Corte del cimiento | |
| D-4 | PE | Zona 4 en la Tabla 2, 19.1a y 19.2a | Lima (Huancayo no se bloquea) | |
| D-5 | PE | Columnas P-C4 a P-C6 y diafragma P-D1 a P-D3 | Reglas 20.1 y 14 | |
| D-6 | CO | Tabla E.5.1-1 (L/20) frente a E.5.1-2 (maciza de 3,0 m: 150 frente a 120 mm). ¿Cuál rige? | Losa | |
| D-7 | CO | E.2.2.2 se remite a sí mismo; lectura obvia: E.2.2.1 | Cimiento en medianería | aceptado: se lee E.2.2.1 (30-nov) |
| D-8 | CO | Tabla E.2.2-1: "fy 412" y f'c 17 MPa frente a 17,5 MPa de E.4.2.1 (literal, no corregido) | Especificación del cimiento | |
| D-9 | CO | Nivel de amenaza para Aa 0,45–0,50 (fuera de la agrupación de la Tabla E.3.6-1) | Espesor E.3.5 en Tumaco | |
| D-10 | CO | E.4.4.4.1: casi toda viga de amarre que es dintel o recibe losa sale al Título C. ¿La app lo advierte siempre? | Viga de amarre | aceptado: la app advierte siempre (30-nov) |
| D-11 | CO | Columnas C-C2 a C-C6 y anillos C-D1 a C-D4 | Reglas E.4.3.3 y E.4.4.3 | |
| D-12 | CO | ¿Traemos al corpus los recubrimientos, ganchos y traslapos del Título C (está en el Drive)? | Cotas de todos los detalles CO | aceptado: traer Título C (30-nov) |

## 4. Presentación para planos y detalles constructivos (propuesta)

**Límite que debe decir cada lámina:**
- **Perú:** "Pre-chequeo de mínimos. No es un plano de obra ni de licencia; lo diseña y firma un ingeniero civil colegiado".
- **Colombia:** "Especificación empírica del Título E: verificación completa o incompleta".
- Lo que la norma no fija se dibuja **en gris y con la etiqueta "ilustrativo"**.

**Cadena propuesta (una sola fuente de cifras):**

1. **Especificación mínima (JSON por vivienda).** Un generador lee `N`, `t`, la zona o Aa, las luces y el tipo de techo, y saca de los pasajes las secciones y el acero de cada pieza, cada una con su `pasaje_id`. En Colombia casi todo está aprobado; en Perú faltan el cimiento y el sobrecimiento (sin norma). Necesita pruebas de Sergio, como cualquier método.
2. **Lámina A3 en PDF (SVG → PDF).**
   - Planta estructural con ejes, muros que cuentan y no cuentan, columnas, vigas y anillos, cotas y hallazgos.
   - Cuadro de densidad o de Lmin por dirección.
   - Cortes típicos: cimiento, columna, solera o viga de amarre, unión muro-columna y losa.
   - Cuadro de columnas y vigas, notas generales con su numeral, y leyenda.
   - Se parte del visor del plano 12 × 10, que ya dibuja la planta y las vigas.
3. **Detalles en 3D** (`detalles_3d.html`, ya existe) como apoyo para el propietario y el maestro, con las cifras del mismo JSON.
4. **DXF para el ingeniero (opcional).** Las mismas capas de la lámina, para que el profesional las tome y las complete. Se puede dejar para después de la hackathon.
5. **Lista de chequeo de obra.** Los más de 25 ítems de obra de Perú y las notas OBRA de Colombia, cada uno con su numeral, para usar en la visita.

**Orden sugerido para la demo:** (1) conectar los métodos liberados al flujo y crear el agregador de Colombia, (2) el generador de especificaciones, (3) la lámina PDF. Así el plano que me pases se puede verificar de punta a punta.
