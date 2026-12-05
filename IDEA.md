# Idea — definición

Se llena a medida que Sergio aporte información. Lo marcado *(propuesta)* es de Claude y está por confirmar.

## Equipo

- Integrantes (2 de 2 a 4): Sergio Medina, Miguel Angel Quisque Mamani
- ¿Inscrito antes del 30-nov 23:59? Pendiente

## Problema

- Situación real: autoconstrucción de baja calidad en edificaciones sencillas de 1 o 2 pisos.
- Tipología: mampostería confinada (la más usada en autoconstrucción en Latinoamérica).
- A quién le sirve: cualquier actor o interesado en construir. **Usuario principal del MVP: el propietario** (sin formación técnica): preguntas guiadas, lenguaje simple.
- Alcance MVP: **planear antes de construir** (revisión del plano/bosquejo). Seguimiento en obra = fase 2.
- **Enfoque: pre-chequeo que prepara la visita del ingeniero**, nunca "tu casa cumple". En Perú no hay vía empírica
  (E.070-2006 art. 2.3: los mínimos no eximen de análisis y diseño). La app detecta errores graves, los explica con cita,
  y entrega ficha + preguntas para el ingeniero/maestro de obra.
- Canal MVP: app web usable desde celular.
- Entrada del plano: **bosquejo a mano o plano arquitectónico** (foto o PDF). Mismo flujo para ambos: el LLM extrae lo que pueda,
  marca lo que no tiene cota/escala, y el propietario completa o corrige en una tabla guiada.
- Inscripción: hecha.
- **Corpus: responsable Sergio**, con las horas necesarias antes del 5-dic, guiado por Claude → alcance completo (ambos países, notas-tema, tablas de zonas revisadas).
- Normativa inicial: Perú y Colombia. **Demo del 5-dic: ambos países con el mismo plano** (decisión 28-nov):
  - Colombia → verificación empírica completa contra NSR-10 Título E ("cumple requisitos empíricos del Título E"; confirmar quién firma planos).
  - Perú → pre-chequeo contra E.070 + E.030 con alerta de ingeniero (no hay vía empírica).
    Texto E.070: copia UPN verificada contra la compilación MVCS dic-2006 (decisión 28-nov, opción A; ver `03_diseno/COTEJO_E070.md`).
    Se cita con la numeración del DS 011-2006 (p. ej. 19.2b), no con la de la reedición SENCICO 2020.
  - **Ubicaciones de la demo (decisión 29-nov):** Huancayo, Junín (E.030 zona 3, Z = 0,35) y Villavicencio, Meta
    (Aa = 0,35, Mo = 30). Mismo nivel de aceleración en ambos países; ninguna activa decisiones abiertas (zona 4, Mo extrapolado).
    Suelo de prueba: S1 (S = 1,00).
  - Reglas como datos por país; el motor es el mismo.
- Qué cambia con la solución:

## Solución

- Entradas: datos básicos, bosquejos, localización, alturas, fotos, video (frames + audio transcrito).
- Un agente con una biblioteca técnica / RAG guía la construcción: tips, detalles constructivos, asistencia,
  supervisión del proceso; ayuda a tomar decisiones o mejora las que ya existen.
- Canal: bot de WhatsApp o Telegram, o app web.
- Caso de uso principal (uno, demostrable en vivo): por definir
- Cómo explica y deja verificar sus resultados: por definir
- Datos (públicos o de prueba): por definir

## Enfoque técnico (pendiente — se decide después de la investigación)

- A. Todo Python + Streamlit (propuesta de Claude) · B. Next.js + FastAPI.

## Viabilidad

- Costo de operación:
- Límites:
- Qué falta para un piloto:

## Componentes previos a declarar

- Corpus, inventario, pasajes, reglas, tablas, casos de prueba y motor Python (`02_corpus/`, `03_diseno/`, `04_reglas/`,
  `motor/`), construidos entre el 27 y el 30-nov-2026, antes del evento.
- Prototipos de interfaz (`03_diseno/front/`) y esquemas 3D (`03_diseno/esquemas_3d/`).
- Durante el evento (5-dic) se construye la aplicación: servidor, interfaz conectada y lectura del bosquejo.
(Lista provisional: revisar contra las bases §6.6 antes de entregar.)

**Objetivo (Sergio, 30-nov):** el usuario solo entrega un bosquejo (y confirma lo leído); la app deriva el resto de la metodología. En Perú, resolver de forma general todo lo que la norma permita, sin presentarlo como vía empírica (E.070 art. 2.3).

**Lectura del bosquejo (Sergio, 30-nov):** el LLM solo lee y entrega datos que terminan en un plano redibujado que el usuario confirma; los chequeos, cifras y propuestas salen de scripts.

## Fase 2: riesgos del sitio (idea de Sergio, 1-dic-2026)

Con la ubicación exacta del lote y fotos, el asistente buscaría en la web mapas de riesgo (inundación, remoción en masa, etc.) y estudios de suelos de la zona, para alertar al propietario. No entra en el MVP. El formulario del MVP se mantiene corto: pocas preguntas, con esquema de ayuda, y lo que la norma ya fija (medidas mínimas) lo propone la app en vez de preguntarlo.

**Entrepiso típico en Colombia (Sergio, 3-dic-2026):** la losa más usada en estas viviendas es la PlacaFácil (perfil metálico, bloquelón y torta de concreto). La lámina la muestra como opción de Colombia junto a la maciza y la aligerada del Título E, con los datos del fabricante rotulados como tales y cruzados con NSR-10 E.5.1.2 (c).

**Resultados para el propietario (Sergio, 3-dic-2026):** la ventana de resultados muestra solo ✓ cumple / ✗ no cumple, un filtro por elemento (como el tablero) con «Solo lo que no cumple», y al final los datos que faltan. Los supuestos y avisos del motor van a la memoria de cálculo, no a esa ventana. Cambiar una respuesta abre una ventana flotante. Mientras la IA trabaja se ve una animación.

**Viento y contrapiso (Sergio, 3-dic-2026):** las correas se verifican con succión y presión mínima de viento, calculadas ya y rotuladas «pasaje sin aprobar» hasta que Sergio apruebe los pasajes. La losa de contrapiso usa valores ilustrativos de guías ACI (332-10, 360R-10, 302.1R-15, 224.3R-95) del vault, rotulados como no norma; en Colombia solo el aislamiento del sobrecimiento (E.2.2.5) es norma.

- **3-dic (noche):** el bosquejo se lee en dos pasos: primero la IA mira la foto y pregunta lo que no entiende (qué piso es cada dibujo, medidas, escalera, calle); después lee con esas respuestas. Una foto puede traer los dos pisos; el piso 2 también se puede subir aparte y se junta con el piso 1. La cubierta podrá tener una mancha distinta de los muros (en curso).

**Muros inclinados y reparto por rigidez (Sergio, 4-dic-2026; detalle en `03_diseno/diagonales_fem/PROPUESTA.md`):**
- Un muro inclinado suma L·cos²θ en X y L·sin²θ en Y en 19.2b, E.3.6.4 y 26.4 (supuesto de método: proyección de la rigidez; ninguna norma del corpus lo fija). Con menos de 5° respecto de un eje se trata como alineado.
- Perú: el ángulo de 30° de la E.030 Tabla N° 12 se mide contra la dirección de análisis más próxima; si se activa «sistemas no paralelos», el 26.4 usa R = 3 × 0,90.
- Colombia: un inclinado estructural de 5° o más da una advertencia (E.1.3.2) que no bloquea: la revisión sigue.
- Mientras Sergio no apruebe los casos de `pieza_inclinados_suma`, la app solo avisa cuánto sumaría.
- Perú tendrá reparto del cortante por rigidez (E.070 24.5: voladizo, diafragma rígido, torsión 0,05·B), con los supuestos S1–S4 aprobados; queda en borrador hasta aprobar sus casos.
- Se traen como borrador los pasajes de los Títulos D y A de la NSR-10 para el análisis (D.1.4.2, D.5.3.2, D.10.3.4, D.10.7.7, A.3.6.7.1, Tabla A.3-6).
**4-dic (Sergio):** aprobados los 10 casos de `pieza_inclinados_suma` (TC-TUBERIA) y los 4 de TC-REPARTO con las lecturas (a) muro perpendicular cargado por torsión entra en el 10 % de 19.2 a y (b) las fracciones pueden sumar más de 1. Puerta 31/31: la suma L·cos²θ / L·sin²θ y R = 3 × 0,90 ya se aplican. `reparto_pe` sigue sin conectarse al flujo. Título D al inventario (doc 35, `pendiente_cotejo_oficial`, solo pasajes). Dudas N / Amv / Pu: propuestas en `03_diseno/diagonales_fem/DUDAS_TITULOD.md`, sin decidir.
**4-dic (Sergio): adoptadas las tres propuestas del Título D** (campo `decision_aplicacion` en TITULOD_A_ANALISIS.yaml): N = pisos − piso + 1 en D.10.3-1; Amv = t real × paños sin columnas (ℓw total como sensibilidad) y control Pu/Ae ≤ 0,15 f'm de D.10.3.2.2; Pu = 0,9·D sin viva, 0 si tensión. 
**4-dic (Sergio): los 8 pasajes del Título D y A APROBADOS** (TITULOD_A_ANALISIS.yaml). Título D (doc 35) pasa a `verificada` solo para esos numerales, y el Título A amplía su alcance a A.3.6.7.1, Tabla A.3-6 y Figura A.3-1. Fuente: el corpus de Sergio en G:/My Drive/03_CORPUS; por decisión de Sergio no se buscan ni descargan otras copias. El motor todavía no tiene ningún método del Título D.
**Cortante por muro D.10.7-18 (4-dic, pedido de Sergio):** `metodos.co_cortante_D10718(Vu_N, Pu_N, fm_MPa, t_mm, L_libre_mm, L_total_mm)`: φ = 0,50; Vn = (√f'm/12 + Pu/(3Ae))·Amv ≤ √f'm/6·Amv; Amv = t × paño sin columnas, Ae = t × longitud total, Pu < 0 → 0; da también φVn con la longitud total (sensibilidad). Además `co_axial_bloque_ph_D10322` (bloque de perforación horizontal: solo 1–2 pisos o los 2 superiores, y Pu/Ae ≤ 0,15 f'm) con el pasaje `NSR10-TituloD#D.10.3.1-D.10.3.2` (D-54/D-55, transcrito por Claude, aprobado por Sergio 4-dic). 7 casos en TC-METODOS con cálculo ciego (7/7 coinciden), **APROBADOS por Sergio (4-dic)** junto con el pasaje D.10.3.1-D.10.3.2; puerta 33/33. Ninguno se conecta al flujo: Vu por muro necesita el reparto por rigidez en Colombia y Pu = 0,9·D por área tributaria. Duda: en D.10.3.2.2 (tope de compresión) el lado seguro sería la combinación de MAYOR compresión, no 0,9·D.
**Prueba 3D estructural (4-dic, pedido de Sergio; no conectada al flujo):** `03_diseno/estructural_3d/generar.py` (autoprueba) arma desde un proyecto (por defecto Neiva) el modelo de la app (`modelo3d`) y un modelo analítico: paños en voladizo, diafragma rígido por piso, centro de masas supuesto y centro de rigidez (de K⁻¹), reparto con ±0,05·B (`reparto_pe`) y φVn de D.10.7-18 con Pu = 0. `comparativa.html` (launch «estructural-3d», puerto 8774) los muestra lado a lado, con dirección, piso, f'm supuesto y ficha por muro. Neiva: piso 1 X Δmáx/Δprom = 1,51 (1bP, irregularidad torsional extrema) y CR 2,4 m del CM; el piso 1 X se agota con 120 kN de cortante de piso con f'm = 4 MPa. Sin demanda sísmica (falta el espectro del Título A aprobado).

**Demanda sísmica y casos de carga en la prueba 3D (4-dic, pedido de Sergio):** `generar.py` calcula cargas por nivel con `memoria.avaluo` (D en planta, L, peso de muros; W = D + 50 % de los muros de abajo y de arriba) y la fuerza horizontal equivalente del Título A: Fa/Fv de las Tablas A.2.4-3/-4 con perfil **D supuesto**, I = 1,0, Sa (A.2.6.1), Ta = 0,049·h^0,75 (A.4.2), Vs = Sa·W, Fx con k = 1, R = φp·R0 con R0 = 2,0 (Tabla A.3-1, 2.g) y φp de la irregularidad calculada (Neiva: Δmáx/Δprom 1,51 → 1bP → φp 0,8, R = 1,6). Neiva (Aa = Av = 0,25): T 0,17 s, Sa 0,81, W 695 kN, Vs 565 kN, E = Fs/R 253 kN (entrepiso) y 100 kN (cubierta). `comparativa.html` muestra con flechas los casos D y L (repartidas en planta y peso de muros a lo largo de cada muro), E (en el centro de masas y a ±0,05·B) y demanda/capacidad por muro; Pu 0 o 0,9·D. Neiva piso 1 X: cortante de diseño 353 kN contra 120 kN que agota el primer muro (f'm 4 MPa supuesto, Pu 0). 11 pasajes del Título A en `04_reglas/pasajes/SISMO_TITULOA_CO.yaml` (aprobados después, ver abajo). Dudas: perfil de suelo por defecto, φr, h tras el D.945, si una casa del Título E necesita este cálculo, M sin viva, E = Fs/R (A.4.4 sin transcribir), Pu de D.10.3.2.2 (lado seguro = mayor compresión).
**Validación FEM del reparto (4-dic):** `03_diseno/estructural_3d/validacion_fem/INFORME.md` (OpenSees ShellMITC4/DKGQ, mallas hasta 28.416 elementos). Contra su espejo (paños sueltos) error 0,2–0,8 % en un piso (Neiva X 1,8 %): el método está bien implementado. Con muros unidos en esquinas sobrestima paños grandes (lado seguro) pero subestima machones cortos junto a esquina (−7 a −14 %; −39 % en un caso de 2 pisos). Δmáx/Δprom: Neiva piso 1 X 1,51 confirmado (FEM 1,50–1,55). En 2 pisos el reparto piso por piso da −24 a +40 % por paño: solo sirve como indicador de torsión. Criterio ±10 % frente al modelo unido: propuesto, pendiente de Sergio. Resumen en la sección «Modelo analítico» de `comparativa.html`.
**Título A sísmico APROBADO (4-dic, Sergio: «Aprobar todo»):** los 11 pasajes de `SISMO_TITULOA_CO.yaml` (verificación independiente 11/11 sin diferencias decisorias, `revision/VERIFICACION_SISMO_TITULOA.md`; hoja `REVISION_SISMO_TITULOA.md`) con las decisiones D1 perfil D supuesto y rotulado sin estudio de suelos; D2 h = altura del piso más alto desde la base; D3 M sin carga viva en vivienda; D4 Vs no entra en el flujo del propietario del Título E, solo en la vía de análisis del Título D (prueba 3D, ingeniero); D5 un nivel por diafragma, remate liviano sumado al último, base = cara superior de la cimentación; D6 φr = 1,0 por A.3.3.8.2 (e). Título A `verificada` amplía su alcance a esos numerales. Falta transcribir A.4.4 (E = Fs/R) y B.2.4.2; DMO de la confinada (D.10.2.1) leído solo del .md.
**E = Fs/R, combinaciones y DMO APROBADOS (4-dic, Sergio: «Aprobar todo»):** `04_reglas/pasajes/SISMO_COMBINACIONES_CO.yaml`, 4 pasajes transcritos de la imagen y verificados 4/4 sin diferencias decisorias (`revision/VERIFICACION_SISMO_COMBINACIONES.md`): A.3.1.1 (E = Fs/R; también en A.3.0 y Tabla A.1.3-1 paso 11; derivas con Fs sin R), A.4.4, `NSR10-TituloB#B.2.4.2` (numeral B.2.4.1-B.2.4.2, texto del D.092/2011: con sismo 1,2D + 1,0E + 1,0L, 0,5L en vivienda, y 0,9D + 1,0E) y D.10.2.1 (confinada = DMO). Decisiones: C1 este pasaje reemplaza el candidato de `CARGAS_CUBIERTA_CO.yaml`, renombrado `…B.2.4.2~duplicado-cubierta` con `estado: duplicado` (memoria y correas ya citaban el id B.2.4.2; `correas._pasajes_todos` ahora lee también SISMO_COMBINACIONES_CO.yaml); C2 sismo en los dos sentidos y las dos direcciones (A.3.6.3); C3 Pu del tope D.10.3.2.2 = combinación de mayor compresión B.2.4-5 (el cortante D.10.7-18 sigue con 0,9·D). Inventario: alcance de los Títulos A y D ampliado; el Título B sigue `pendiente_cotejo_oficial`.
**Combinaciones B.2.4 en la prueba 3D (4-dic, pedido de Sergio):** `generar.py` guarda D y L de cada paño (cargas de los niveles que soporta, repartidas por longitud de muro: aproximación) y `comparativa.html`, con «Pu: B.2.4-5 y B.2.4-7», calcula φVn de D.10.7-18 con Pu = 1,2D + 0,5L y con 0,9D, y gobierna el menor (en la práctica B.2.4-7); Vu = 1,0E en ambas, E con ± en X y en Y (C2). El tope D.10.3.2.2 se revisa con B.2.4-5 (C3), solo si el bloque es de perforación horizontal. No incluye la axial por volteo sísmico. Neiva piso 1 X: capacidad 140 kN (120 con Pu = 0) frente a 353 kN de diseño; P1-X05 Vu/φVn = 2,53; ningún paño pasa 0,15 f'm con f'm 4 MPa.
**Axial por volteo sísmico en la prueba 3D (4-dic, pedido de Sergio):** opción «B.2.4 con volteo» de `comparativa.html`: PE = M·A·c/I por piso y dirección, con M = Σ E_j·(h_j − h_base del piso) (E = Fs/R), sección plana sobre todos los paños del piso (A = t·L) y c al centroide de muros; Pu = 1,2D + 0,5L + PE (compresión, tope D.10.3.2.2) y 0,9D − PE (cortante; tensión → 0). Es una **cota superior** (acople total por losa y vigas); el modelo de muros en voladizo da PE = 0. Neiva piso 1 X: M = 1224 kN·m, P1-X05 PE = 14,4 kN (revisado a mano), φVn 33,5 kN, Vu/φVn 2,68; capacidad del piso 131 kN (140 sin volteo); ningún paño queda en tensión ni pasa 0,15 f'm (f'm 4); PE máximo 43 kN.
**Tarjeta sísmica en Resultados (4-dic, pedido de Sergio tras el boceto; solo X / Y):** el cálculo pasó de `03_diseno/estructural_3d/generar.py` a `app/analisis_sismico.py` (autoprueba: caja simétrica, volteo, Neiva 1 X 352,9 / 131,5 kN); generar.py ahora solo escribe los JSON de la prueba. `POST /api/analisis_sismico` (solo CO, exige fijado; un piso sin muros confinados devuelve `aviso`, no error) y tarjeta «¿Cómo se comportaría su casa en un sismo?» en Resultados (`sismo()` tras evaluar, `sismoHTML()`): barra por piso y dirección (resiste ≈ % de lo que pide), giro por torsión 1aP/1bP, aviso de que no reemplaza el Título E, botones 3D y memoria, supuestos plegados. Informativa: no cambia el estado (D4). Capacidad con 0,9D − volteo (lado seguro) y f'm 4 MPa supuesto. Corregido en comparativa.html: las filas Y del resumen usaban el volteo de la dirección seleccionada (Neiva 1 Y: 358 kN, no 329). Servidor 27/27 (`prueba_analisis_sismico`), e2e 66 con la tarjeta contrastada contra la API (evidencia `app/evidencia/1300_sismo.png`, `375_sismo.png`). Capa «Sismo» del 3D y capítulo de la memoria: ver la entrada siguiente.
**Sismo en el 3D y en la memoria (4-dic, pedido de Sergio: «primero sismo en el 3D, puedes incluso animarlo? Y después la memoria»).** `analisis_sismico.usos()` da por paño y dirección Vu (cortante de diseño del piso × fracción), φVn (D.10.7-18, Pu = 0,9D − PE) y Vu/φVn; `resultado()` la reutiliza y `vista3d()` arma los datos de la capa (pisos con CM, CR, Δmáx/Δprom y E del nivel; paños con su uso). `/api/analisis_sismico` devuelve `vista3d`. Visor (`app/web/visor3d.html`): botón «Sismo» (solo si la app envía `opciones.sismo`, es decir, con análisis vigente de Colombia), casa en fantasma, paños confinados coloreados por uso (verde ≤ 75 %, ámbar 75–100 %, rojo > 100 %, gris si no trabaja en esa dirección), losa por nivel, centro de masas (negro), centro de rigidez (rojo) y flecha E del nivel; **animación**: cada nivel se traslada con forma lineal en altura (como Fx con k = 1) y gira de modo que el borde lejos del CR se mueve Δmáx/Δprom veces el promedio; amplitud exagerada (4 % del largo en la cubierta), rotulada como forma, no desplazamiento calculado. Panel con X / Y y pausa; clic en un paño = ficha con Vu, φVn y uso por dirección y sus pasajes. En Resultados, el botón de la tarjeta pasó a «Ver el sismo en 3D» (abre con la capa activa). Memoria (`app/memoria.py`): en Colombia, capítulo nuevo **6. Análisis sísmico aproximado (informativo, Títulos A, B y D)** (los siguientes se renumeran; Perú sigue con 11): parámetros con pasaje, fuerzas por nivel, resultado por piso y dirección, figura de planta por piso y dirección con los paños coloreados, tabla de paños sobre 75 %, validez (FEM) y supuestos; fila en el resumen de la portada. Si `analizar` falla (piso sin muros confinados), el capítulo lo dice. Evidencia: `app/evidencia/memoria_sismo.png`, `{1300,375}_sismo3d.png`.

**Reducir el giro por torsión (4-dic, «Sí, sigue»).** `analisis_sismico.proponer_torsion(p)` (borrador, sin casos ciegos; la puerta no lo carga): en cada piso y dirección con Δmáx/Δprom > 1,2 (1aP de la Tabla A.3-6) prueba los candidatos de `propuesta_muros` (volver de carga un divisorio, muro nuevo sobre una línea del dibujo, cerrar una ventana; con `_cuidando`, que respeta pasos y espacios), solo con el reparto por rigidez (`torsiones()`, rápido), y elige voraz: primero el que deja Δ ≤ 1,2 con menos intrusión, si no el que más lo baja; hasta 3 cambios, ninguno puede hacer girar otro piso o dirección. Descarta tramos que dejan el plano inválido (como defensa; desde el 4-dic `propuesta_muros.candidatos` ya no propone líneas a más de 5 cm y a menos del grosor del muro, o de 0,15 m, de un muro o vano paralelo, que era el error de Neiva: línea en y = −0,08 junto a la fachada en y = 0; caso en su autoprueba) y tramos a menos de 0,90 m de un muro paralelo. `/api/mejorar_ia` (solo CO) añade `torsion`: los muros, las columnas del programa (`_proponer`), la evaluación del motor (`_cierra_muros`, la misma forma que las otras opciones) y el análisis antes y después (el Δ que se informa es el del plano final con sus columnas). Front: pestaña «Reducir el giro» en Mejora junto a «Del programa» y las de la IA; el aviso de giro de la tarjeta sísmica trae «Ver cómo reducir el giro», que abre Mejora en esa opción. Neiva: 3 muros nuevos en el piso 1 (y = 2,33, 1,04 x 0–2,05 y 1,04 x 3,2–4,85 con paso) bajan Δmáx/Δprom de 1,51 a 1,24 (de 1bP a 1aP) y ese piso pasa de resistir ≈ 37 % a ≈ 70 % del sismo de diseño; el motor: 9 resueltos, 1 parcial, 2 persisten, 0 empeoran. Es informativa (D4) y no sabe el uso de los espacios. Prueba del servidor `prueba_mejorar_torsion`.

