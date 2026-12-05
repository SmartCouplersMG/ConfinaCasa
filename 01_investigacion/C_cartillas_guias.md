# C. Catálogo de cartillas, manuales y guías públicas para vivienda de mampostería/albañilería confinada (1–2 pisos)

> Investigación para ConstruThon AECODE 2026. Fecha: 2026-11-28.
> Método: lectura del texto de los PDF en memoria (sin guardarlos en el proyecto), búsqueda web y comprobación de cada enlace con una petición de 1 byte (HTTP 206 o 200 con `application/pdf`).
> **Convención de enlaces:** ✅ = verificado (el servidor devolvió un PDF; se indica el tamaño real) · ⚠️ = el enlace existe pero no se pudo descargar (bloqueo antibots, certificado o tiempo de espera) · ❓ = no verificado.
> Las licencias se transcriben **solo** cuando el documento las declara. Si no hay nota, es "no indicada".

---

## 1. Resumen del manual de confinedmasonry.org

**Título:** *Construyendo Viviendas de Mampostería Confinada de Uno y Dos Pisos: Guía para Constructores y Arquitectos*
**URL:** https://www.confinedmasonry.org/wp-content/uploads/2018/08/ConstruyendoViviendasdeMamposteriaManualdeunoydospisos-c.pdf ✅ (53,5 MB, 130 páginas, con texto extraíble)

| Campo | Dato |
|---|---|
| Autores | Tom Schacher (arquitecto, Suiza) y Tim Hart (ingeniero estructural, EE. UU.). Traducción de Jorge Moreno (México). |
| Organización | Confined Masonry Network, un proyecto de la World Housing Encyclopedia (EERI + IAEE). Financiado por Swiss Re y COSUDE (SDC). |
| Revisores | M. Blondet (PUCP), S. Brzev, A. Charleson, L. Flores (CENAPRED), J.J. Pérez Gavilán y R. Meli (UNAM), A. Mebarki, Q. Ali, F. Crisafulli, entre otros. |
| Año | Original en inglés de octubre de 2015 (EERI WHE-2015-01, ISBN 978-1-932884-65-4). PDF en español de 2018. |
| País / norma base | Internacional. **No sigue ninguna norma nacional.** Toma reglas comunes de varios códigos y de la *Seismic Design Guide for Low-Rise Confined Masonry Buildings* (Meli, Brzev et al., 2011). Usa concreto de diseño de 15 MPa (C12/15) para tolerar la mano de obra informal. |
| Licencia | **CC BY-NC-SA 4.0**, © 2015 EERI. Se puede compartir y adaptar citando la fuente, **sin fines comerciales** y con la misma licencia. Para la hackathon y un prototipo sirve. Si la app se comercializa, hay que revisar si cuenta como uso comercial; lo más seguro es parafrasear y citar en vez de redistribuir el texto. |
| Público | Contratistas pequeños, técnicos, arquitectos, ONG y funcionarios. Es para **máximo 2 niveles**; más altura exige un ingeniero. |

### Estructura de capítulos
- **Cap. I – Aspectos generales:** (1) por qué usar mampostería confinada frente a mampostería sin refuerzo y frente a pórticos con relleno; (2) reglas generales: sitio seguro, componentes, configuración, muros, cimentación, aberturas, losas, techos, qué hacer y qué no, materiales (ladrillo, bloque, cemento, cal, agregados, acero, agua, madera), concreto y mortero, herramientas.
- **Cap. II – Paso a paso:** (3) preparación del sitio; (4) cimentación; (5) refuerzo vertical y horizontal (columnas de amarre, vigas, traslapes, esquinas, uniones en T, encofrado, separadores, vaciado); (6) muros (espesor y altura, mojado de unidades, aparejo, dentado, jornada, instalaciones); (7) completar las columnas (encofrado, vaciado, curado); (8) refuerzo en aberturas (bandas verticales, bandas sísmicas, dinteles); (9) vigas de amarre; (10) vigas con luz libre (peraltadas y planas); (11) losas (maciza y de vigueta y bovedilla, varillas en espera); (12) escaleras; (13) ampliaciones verticales y horizontales.
- **Cap. III – Asuntos adicionales:** (14) el "problema de las ventanas de tienda" (piso blando); (15) muros de contención de piedra; (16) techos ligeros inclinados (huracán, conexiones); (17) **control de calidad con 7 listas de verificación**: sitio y suelo, diseño, materiales, concreto reforzado, cimentación, muros y losas.
- **Cap. IV – Apéndice:** (18) tabla de mezclas en cubetas; (19) **método para calcular la cantidad de muros de corte** (densidad por PGA y tipo de suelo, con un ejemplo resuelto); (20) bibliografía.

### Reglas prácticas que se pueden convertir en chequeos (con su página en el PDF)

**Configuración y planta**
- Máximo 2 niveles (p. 18). En el piso inferior, la altura de muro es ≤ 3 m (lista de verificación, p. 114).
- Relación largo/ancho ≤ 4 (p. 18). En ampliaciones recomienda ≤ 3 (p. 97). Las formas en L, U o E se dividen en bloques independientes.
- Cada fachada tiene al menos un paño de muro sólido sin vanos (p. 19).
- Un muro cuenta como **muro de corte** solo si está confinado, no tiene vanos y su **longitud es ≥ 2/3 de su altura** (p. 19). El cap. 8 aplica una relación altura/longitud ≤ 1,5.
- La suma de los muros de corte de cada fachada es ≥ 50 % de la longitud de esa fachada (pp. 19, 71).
- Al menos 2 líneas de muros de corte en X y 2 en Y, simétricas, lo más separadas posible y en el perímetro (lista, p. 114).
- Continuidad vertical: los muros del 2.º piso van sobre los del 1.º. No hay muros en voladizo, piso blando ni 2.º piso sobre pórtico (pp. 20, 100).
- Longitud de un paño entre muros transversales ≤ 4,5 m en sismicidad alta y ≤ 6 m en moderada. Con ladrillo de menos de 15 cm en una sola hoja, ≤ 4 m (p. 21).
- Junta sísmica entre edificios ≥ 10 cm (2 pisos). Lo preferible es 45–60 cm (p. 19). En ampliaciones, 15 cm; el valor teórico es H/100 (p. 96).
- **Densidad de muros de corte**, como % del área techada en cada dirección (p. 123):
  - Unidad sólida: 1,5 % en planta baja con riesgo bajo; 2,0 % con riesgo moderado y suelo B o C; 3,0 % con riesgo alto y suelo A; 4,5 % con riesgo alto y suelo B o C. En planta alta, 1,0–2,5 %.
  - Unidad hueca: 1,5 / 1,5 / 3,5 / 4,0 / 6,5 % en planta baja y 1,0–3,5 % en planta alta.
  - Niveles de riesgo por PGA: bajo < 0,08 g, moderado 0,08–0,25 g, alto 0,25–0,4 g.
  - Longitud requerida = (área techada × %) ÷ espesor. En una casa de un piso se usa el % de planta baja, para dejar prevista la ampliación.

**Aberturas**
- Un vano de más del 10 % del área del paño anula el paño como muro de corte (p. 21).
- En muros que no son de corte, el ancho del vano es < 1/2 de la longitud del muro (p. 22).
- Todos los vanos se confinan por sus 4 lados con bandas de 2 varillas. Las columnas de amarre de 4 varillas van en las intersecciones y a los lados de los muros de corte (pp. 22, 71).
- Los vanos se alinean verticalmente entre pisos, y no se ponen vanos cerca de las esquinas (p. 23).
- Banda sísmica de 7,5–10 cm de alto, 2 varillas Ø 8–10 mm y estribos @ 20 cm, anclada 30 cm dentro de la columna (pp. 73–76).
- Ventana de hasta 90 cm: basta la banda como dintel. De 90 a 150 cm: dintel de al menos 25 cm, estribos Ø 10 @ 15 cm y 3 Ø 12 mm abajo. **No hacer ventanas de más de 1,5 m** (p. 76).

**Cimentación**
- Cimentación continua (corrida). **Nunca zapatas aisladas bajo las columnas** (pp. 21, 46).
- Desplante ≥ 50 cm en suelo firme y altura total ≥ 80 cm. Sobresale ≥ 15 cm del terreno (p. 47).
- Ancho mínimo: 40 cm en suelo duro, 50 cm en arcilloso y 70 cm en arenoso (p. 48).
- Prueba de la botella para clasificar el suelo. Se desplanta en suelo original y nunca sobre relleno (pp. 43, 48).
- Solado de concreto pobre 1:10 de 5 cm (p. 47).
- En pendiente, cimentación escalonada con fondo horizontal (p. 49).
- El material excavado se deja a ≥ 60 cm de la zanja. El relleno se compacta en capas de ≤ 20 cm (pp. 43, 49).
- Las tuberías cruzan la cimentación, nunca la viga de cimentación, por un pase holgado hecho con un tubo mayor y no con bolsas de cemento (p. 50).
- Viga de cimentación: altura ≥ 25 cm y ancho igual al muro, con mínimo 15 cm y preferible 20 cm (p. 54).

**Columnas y vigas de amarre**
- Mínimo 4 varillas; 3 no se permiten (p. 51).
- Varilla longitudinal ≥ Ø 10 mm corrugada, o Ø 12 mm si es lisa. Estribos de Ø 6 mm, que pueden ser lisos. Acero grado 60 y dúctil (≥ 9 % de elongación) (pp. 31, 51).
- Estribos @ 20 cm, y @ 10 cm en H/6 de cada extremo. El primero y el último a 5 cm (p. 51).
- En la viga, los estribos se duplican en los primeros 60 cm junto a cada columna (p. 53). Para la viga de amarre propone otra secuencia: 1 @ 5 + 5 @ 10 + resto @ 25 cm, con 4 Ø 10 mm (p. 78).
- Gancho de 135° con 6 cm (10 Ø) de extensión, o estribo de 1¾ vuelta. **Los ganchos de 90° no se permiten.** Las aberturas de los estribos se alternan (p. 52).
- Sección mínima de 20 × 20 cm con estribo de 135°, o de 15 × 15 cm con estribo de 1¾ vuelta. Columna de 15 cm solo si la otra dimensión es ≥ 20 cm (pp. 52–53).
- Ancho de la viga de amarre ≥ 20 cm o L/20, donde L es la distancia entre muros transversales (p. 78).
- Traslape de 50 Ø: 50 cm para Ø 10, 60 cm para Ø 12 y 80 cm para Ø 16 (p. 54). En vigas con luz libre y en columnas que continúan al 2.º piso, 60 Ø, con estribos @ 10 cm en la zona de traslape (pp. 80, 96).
- En esquinas y uniones en T se aplica la regla "de interior a exterior", con conectores en L o en U. Nunca empalmar con varillas rectas ni con ganchos cortos (pp. 55–57).
- Recubrimiento de 3 cm con separadores de 3 cm cada 60–90 cm (de 2 cm en caras interiores, si no cabe más). **No usar separadores no es una opción** (p. 58).

**Muros**
- Unidad con resistencia ≥ 10 MPa. En ladrillo perforado, huecos verticales < 50 %; **nunca ladrillo de huecos horizontales** en muros portantes (pp. 25–27).
- Bloque de concreto de al menos 15 cm (preferible 20 cm), con paredes de ≥ 25 mm y vacíos < 50 %. Prueba de caída desde 1,5 m: se acepta si 4 de cada 5 bloques no se dañan (p. 27).
- Espesor mínimo de 11 cm en unidad maciza y 15 cm en bloque hueco (p. 59).
- Altura del muro ≤ 22 veces su espesor (hasta 25 con unidades de buena calidad), con un tope de 3 m (p. 64).
- Unidades mojadas 20 minutos antes de asentar. Traba de 1/3 a 1/2 de la unidad, sin juntas verticales continuas (pp. 64–65).
- Junta de 10–15 mm (el ancho de un meñique). La capa de mortero no espera más de 15 minutos sin unidades encima (p. 66).
- Dentado de 5–10 cm (hasta 12 cm). Se dejan 3,5 cm entre la unidad y la varilla de la columna. La alternativa al dentado son 2 Ø 6 mm cada 2 hiladas de bloque o 4 de ladrillo, anclados 50 cm (pp. 65–66).
- **Máximo 1,2 m de muro por jornada.** Curado 3 veces al día durante 7 días (p. 67).
- Nunca picar el muro terminado para pasar tuberías: se usan ductos visibles o cajas de servicio. Nunca poner desagües dentro de una columna (pp. 63, 67–68).

**Concreto y mortero**
- Concreto 1:2:3 (cemento:arena:grava) ≈ 250 kg/m³ como mínimo; 1:2:4 ≈ 200 kg/m³; la mezcla ideal 1,5:2:3 ≈ 350 kg/m³. El volumen de agua nunca supera el de cemento. Grava de tamaño máximo 20 mm (pp. 32–33).
- Asentamiento en el cono de Abrams ≤ 12,5 cm (p. 34).
- El concreto se usa antes de 90 minutos (30 minutos si se mezcla a mano, según la lista de verificación). No se "refresca" con agua (pp. 35, 117).
- Curado 3 veces al día durante 7 días. Las losas se curan encharcadas durante 2 semanas (pp. 35, 92).
- Desencofrado: laterales de viga a los 2 días, de columna a los 3 días, fondos de losa a los 8–14 días con luz ≤ 3 m. Puntales de losa al menos 3 semanas (pp. 36, 92).
- Mortero 1:3. El 1:5 solo se admite con unidades de más de 15 cm (p. 36).
- Cemento: pierde el 20 % de su capacidad a los 3 meses y el 40 % al año. Se apila en ≤ 4 capas, separado del piso (p. 28).
- Arena: prueba de la botella con finos ≤ 12 mm. Nunca usar arena de mar (pp. 29–30).
- Columnas vaciadas en tramos de ≤ 1,2 m y capas de ≤ 60 cm. Vibrador 5–10 s por punto. Sin vibrador, chuzar 15–20 veces y golpear el encofrado (pp. 69–70).

**Losas y escaleras**
- Espesor ≥ luz/20 (luz/24 si es continua, pero el manual recomienda luz/20) (p. 81).
- Losa maciza: hasta 3,0 m de luz, 15 cm con Ø 10 @ 12 cm; de 3,0 a 3,6 m, 18 cm con Ø 12 @ 15; de 3,6 a 4,2 m, 20 cm; de 4,2 a 4,5 m, 22 cm. Repartición Ø 8 @ 15–20 cm. Las barras se doblan y anclan en la viga (p. 85).
- Losa aligerada de 20 cm con viguetas @ 40 cm: tabla de acero por luz (3–4,5 m) en la p. 87. Las tuberías no cruzan viguetas; si es inevitable, se usa vigueta doble. Las tuberías se prueban 4 horas a presión antes de vaciar (pp. 88–89).
- Junta fría en el primer tercio de la luz, nunca al centro (p. 92).
- Las varillas que quedan en espera se protegen con concreto pobre. **No ampliar sobre varillas oxidadas** (pp. 92, 96).
- Escaleras: A + 2H = 61–65 cm, contrahuella de 17–19 cm, altura libre de 1,8 m, Ø 12 @ 15 cm (pp. 94–95).

**Control de calidad (p. 119)**
- Si el acero queda visible o hay cangrejeras, se demuele y se vacía de nuevo.
- Grietas de más de 3 mm, o grietas diagonales o verticales en vigas, son señal de alarma.

---

## 2. Catálogo Perú (norma base E.070 / E.030)

| # | Título | Organización / autor | Año | URL directa | Estado / tamaño | Licencia / uso | Temas | Utilidad MVP |
|---|---|---|---|---|---|---|---|---|
| P1 | **Construcción y mantenimiento de viviendas de albañilería – para albañiles y maestros de obra** (versión Costa) | PUCP + SENCICO (M. Blondet, editor; I. Bragagnini, G. Ottazzi) | 2004 (v2.1) | https://repositorio.pucp.edu.pe/server/api/core/bitstreams/d6b2ddc9-4408-4567-a841-9b77e727762c/content | ✅ 15,7 MB, 62 p., con texto | "Se permite la reproducción total o parcial… siempre que se mencione la fuente" | Peligros, ubicación, configuración, trazo, cimientos, columnas, muros, vigas, losa aligerada, escaleras, mantenimiento y reparación, planos tipo, **densidad de muros (1,0–1,4 %)**, dosificaciones en latas, metrado | **Alta.** Es la cartilla de referencia del Perú, escrita para el propietario y el maestro, con licencia abierta y texto extraíble. |
| P1b | Misma cartilla, versión **Sierra** | PUCP + SENCICO | 2006 | https://repositorio.pucp.edu.pe/server/api/core/bitstreams/bea99945-9716-4274-97f1-9a96811dafe3/content | ✅ 4,8 MB (tamaño de la API) | Probablemente la misma de P1 (no verificada) | Igual a P1, adaptada a la sierra | **Media.** Útil para variar por región. |
| P1c | Misma cartilla, copia de SENCICO en gob.pe | SENCICO | Escaneo de 2015 (según metadatos) | https://cdn.www.gob.pe/uploads/document/file/4768986/Construcci%C3%B3n%20y%20mantenimiento%20de%20viviendas%20de%20alba%C3%B1iler%C3%ADa.pdf?v=1687890048 | ✅ 2,3 MB, 108 p. | Igual a P1 | Igual a P1 | **Media.** Es la fuente oficial, pero está **escaneada sin texto** (requiere OCR). Para RAG conviene usar P1. |
| P2 | **Construcción antisísmica de viviendas de ladrillo** (6.ª ed., evolución de P1) | PUCP + SENCICO (Blondet; actualización de Á. Rubiños). Alojada por Gerdau | 2019 | https://stg-pe.gerdau.com/sites/pe_gerdau/files/PDF/Construcci%C3%B3n%20antis%C3%ADsmica%20de%20viviendas%206ta%20ed%202019.pdf | ⚠️ El certificado del host no coincide y la conexión agota el tiempo | No verificada | Edición más reciente de P1 | **Alta si se consigue.** Es la versión vigente de la cartilla; hay que obtenerla por la PUCP o SENCICO. |
| P3 | **Manual de Construcción para Maestros de Obra** | Corporación Aceros Arequipa S.A. | ~2020 (según la ruta del archivo) | https://acerosarequipa.com/pe/es/download/file/VF_AA-AUTOCONSTRUCCION-Manual%20de%20Construccion%20para%20Maestros%20de%20Obra_completo.pdf/manuales/archivos/2020-06 | ✅ 6,2 MB (obtenido con WebFetch). La variante en webdes.acerosarequipa.com da error 500. | No indicada (material corporativo) | Cap. 1 albañilería confinada; cap. 2 procesos constructivos; cap. 3 control de calidad del concreto; cap. 4 seguridad e higiene; anexos | **Alta.** Gráfico, actual, del contexto peruano y con material de seguridad en obra. Revisar los derechos antes de redistribuirlo. |
| P4 | **Manual para la Reducción del Riesgo Sísmico de Viviendas en el Perú** (enfocado en viviendas de "material noble" autoconstruidas en Lima) | MVCS; Ing. Julio Kuroiwa | 2016 (1.ª ed., marzo) | https://sigrid.cenepred.gob.pe/sigridv3/documento/1934/descargar | ✅ 5,5 MB, 112 p. | © MVCS (sin licencia abierta declarada) | Riesgo sísmico, patologías de la autoconstrucción, recomendaciones | **Alta.** Es oficial, trata exactamente el caso del propietario autoconstructor y está alojado en CENEPRED. |
| P5 | **Construyendo edificaciones de albañilería con tecnologías apropiadas** (Guía para la construcción con albañilería) | CISMID / FIC / UNI con un comité asesor japonés | 2004 (copia de Japón) / 2005 (copia del CISMID) | https://iisee.kenken.go.jp/net/saito/web_edes_b/construction_of_masonry_Spanish.pdf | ✅ 1,1 MB, 30 p. | No indicada | Materiales, control de calidad de la albañilería, procesos con ensayos a escala real de una casa de 2 pisos | **Media-alta.** Breve, técnica, centrada en el control de calidad. |
| P5b | La misma guía, sitio del CISMID | CISMID-UNI | 2005 | https://www.cismid.uni.edu.pe/wp-content/uploads/2019/12/ESPAnOL-FINAL-web.pdf | ⚠️ Certificado expirado y tiempo agotado | No indicada | Igual a P5 | Usar P5 |
| P6 | **Guías para la evaluación y refuerzo de viviendas informales de mampostería de ladrillo para reducir su vulnerabilidad sísmica** | SENCICO; D. Torrealva | s.f. (publicada en gob.pe) | https://cdn.www.gob.pe/uploads/document/file/4768977/4368911-guias-para-la-evaluacion-y-refuerzo-de-viviendas-informales-de-mamposteria-de-ladrillo-para-reducir-su-vulnerabilidad-sismica.pdf?v=1755099975 | ✅ 8,8 MB, 110 p. | No indicada | Evaluación y refuerzo de vivienda informal | **Media.** Para un módulo de "mi casa ya existe / quiero ampliar". |
| P7 | **Manual para el Desarrollo de Viviendas Sismorresistentes – Cap. IV: Viviendas de albañilería confinada** | Organización no identificada en el extracto ("Manual DVS"); comenta E.070 | 2008 | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Peru_BVCI0001006_2.pdf | ✅ 6,8 MB, 17 p. | No indicada | Comentario gráfico de E.070: cimiento, sobrecimiento, muro, columnas, losa, errores y buenas prácticas | **Media-alta.** Se enlaza directo a E.070. |
| P8 | **Comentarios a la Norma E.070 Albañilería – Cap. 4: Procedimiento de construcción** | SENCICO; Á. San Bartolomé | ~2008 | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Peru_C04-Construccion.pdf | ✅ 1,9 MB, 21 p. | No indicada | Artículo 10 de E.070 comentado: juntas de 10–15 mm, plomo, curado, secuencia constructiva | **Alta (para normativa).** Traduce los artículos de E.070 a la práctica de obra. |
| P9 | *Construcciones de albañilería – comportamiento sísmico y diseño estructural*, caps. 1–2 | PUCP; Á. San Bartolomé | 1994 (fondo editorial) | https://repositorio.pucp.edu.pe/server/api/core/bitstreams/b8e45fc4-f361-450c-9f0e-ed41ab191248/content (cap. 1) · …/11d778b6-5aca-45b1-80a6-43dd6a776519/content (cap. 2) | ✅ 0,9 MB y 1,2 MB | No indicada | Libro profesional: sistemas y procedimientos de construcción | **Baja-media.** Para el motor de reglas, no para el propietario. |
| P10 | *Construction and Maintenance of Masonry Houses* (versión en inglés de P1) | PUCP + SENCICO (Blondet) | 2005 | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Peru_Booklet-masonry-v03.pdf | ✅ 3,6 MB | No indicada en este PDF | Igual a P1 | **Baja.** Está en inglés. |
| P11 | *Tutorial de albañilería confinada* (Blondet) | WHE / EERI / PUCP | ~2005 | https://www.world-housing.net/wp-content/uploads/2011/05/Masonry_Tutorial_Spanish_Blondet.pdf | ⚠️ 403 (bloqueo antibots) | No indicada | Tutorial de construcción y mantenimiento | **Media.** Probablemente se solapa con P1. |
| P12 | *Muros de albañilería confinada* (ficha 04) | Maestro Perú / Sodimac, con respaldo de "Construye Bien" | s.f. | https://sodimac.com.pe/static/Taxonomia/cat10022-materiales-construccion/Albanileria.pdf | ✅ 1,0 MB, 8 p. | **"Prohibida cualquier utilización y/o reproducción… sin autorización de Maestro Perú S.A."** | Muros portantes y no portantes, asentado, mortero | **Baja.** Sirve como referencia de lenguaje, pero **no puede entrar al corpus** por su licencia. |
| P13 | Estudio JICA–MVCS de reconstrucción con viviendas sismorresistentes (Anexo 2, Manual del Instructor JICA–SENCICO) | JICA + MVCS + SENCICO | 2009 | https://openjicareport.jica.go.jp/pdf/11937117_02.pdf | ✅ 3,7 MB, 125 p. | No indicada | Currículo de capacitación, requerimientos mínimos y planos tipo | **Baja-media.** Ideas pedagógicas. Hay más volúmenes (por ejemplo, https://openjicareport.jica.go.jp/pdf/11937117_01.pdf ✅ 3,1 MB). |
| P14 | *Manual para la reparación y reforzamiento de viviendas de albañilería confinada dañadas por sismos* | PNUD / MVCS (Kuroiwa et al.) | 2009 | https://www.preventionweb.net/files/17352_manualreparacionalbanileria11.pdf | ⚠️ Devuelve HTML (protección antibots) | No indicada | Tipología de daños, reparación y reforzamiento | **Media.** Para el módulo de patología y reparación. |
| P15 | Listado oficial de publicaciones de investigación de SENCICO (incluye P1c, P6, *Mejores bloques para mejores viviendas* y el *Manual de albañilería armada con bloques de concreto vibrado*) | SENCICO, gob.pe | – | https://www.gob.pe/institucion/sencico/informes-publicaciones/4368911-publicaciones-realizadas-en-investigacion | ✅ Página HTML. Ejemplo: *Mejores bloques…* ✅ 6,9 MB en https://cdn.www.gob.pe/uploads/document/file/4768989/Mejores%20bloques%20para%20mejores%20viviendas.pdf?v=1687890048 | Publicación estatal | Índice de cartillas de SENCICO | **Media.** Es la puerta de entrada oficial. |

**No encontrados como PDF público:** cartilla "Construye seguro" de UNACEM o Pacasmayo, cartillas de INDECI o GTZ sobre albañilería (las de GTZ y COSUDE en Perú son de **adobe**), cartilla de Cáritas y cartilla de Build Change Perú. La búsqueda no devolvió documentos verificables; si existen, es probable que solo estén impresos o detrás de un formulario.

---

## 3. Catálogo Colombia (NSR-10, Título E)

| # | Título | Organización / autor | Año | URL directa | Estado / tamaño | Licencia / uso | Temas | Utilidad MVP |
|---|---|---|---|---|---|---|---|---|
| C1 | **Manual de construcción, evaluación y rehabilitación sismo resistente de viviendas de mampostería** | AIS (Asociación Colombiana de Ingeniería Sísmica); edición de LA RED / FOREC | 2001 (basado en NSR-98, Título E) | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Colombia_mamposteria_lared1.pdf | ✅ 9,7 MB, 173 p., con texto | No indicada (impresión de divulgación de 1000 ejemplares) | Título E ilustrado y comentado, construcción paso a paso, evaluación de vulnerabilidad, daños y rehabilitación | **Alta.** Es la referencia en Colombia; P1 lo cita como fuente. Hay que **contrastarlo con NSR-10**, porque se basa en NSR-98. |
| C1b | El mismo manual de la AIS (versión FOREC "fraccionada") | AIS + FOREC | 2001 | https://www.pseau.org/outils/ouvrages/ais_mamposteria_fraccionado_es.pdf | ✅ 9,9 MB | No indicada | Igual a C1 | Copia alternativa |
| C2 | **NSR-10, Título E – Casas de uno y dos pisos** (texto normativo) | MAVDT / Comisión Asesora; copia en IDRD | 2010 | https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/5titulo-e-nsr-100.pdf | ✅ 0,5 MB | Norma pública | E.3 mampostería confinada: muros, columnas, vigas, cimentación, coeficiente de densidad | **Alta (motor de reglas para Colombia).** Es la fuente primaria. Conviene enlazarla al archivo A_normativa. |
| C3 | **Construcción de casas sismo resistentes de uno y dos pisos – Guía de estudio** | SENA (curso desescolarizado) | 2007 | https://www.confinedmasonry.org/wp-content/uploads/2009/09/SENA_Guia.pdf | ✅ 8,9 MB, 460 p. | **"Derechos reservados a favor del SENA"** | Módulos instruccionales de construcción | **Media.** Muy extensa y pedagógica. Revisar los derechos antes de indexarla. |
| C4 | **Cartilla de autoconstrucción para vivienda de uno y dos pisos – Guía básica** | Pontificia Universidad Javeriana, Facultad de Ingeniería, PROSOFI (comunidad de Usme) | Dic. 2013 | https://medicina.javeriana.edu.co/documents/664630/679421/CartillaProsofi1+Cartilla+de+Autoconstrucci%C3%B3n+para+la+vivienda+de+Uno+o+Dos+Pisos.pdf | ✅ 2,2 MB, 39 p. | **"Reservados todos los derechos"** | Sismo resistencia por zona de amenaza, elementos de confinamiento según el Título E de NSR-10, placas | **Alta (tono).** Está dirigida al autoconstructor y basada en NSR-10. Por la licencia, conviene citarla y resumirla. |
| C5 | **Manual de Evaluación y Reforzamiento Sísmico para Reducción de Vulnerabilidad en Viviendas** | Build Change + Swisscontact (con SENA) | 2015 | https://get.buildchange.org/wp-content/uploads/2016/04/15-11-05-BC_Manual-de-Evaluacion-y-Reforzamiento.pdf | ✅ 2,6 MB, 73 p. | Advierte que es "para ingenieros calificados"; no es una guía para contratistas | Evaluación y refuerzo de mampostería de hasta 3 pisos según NSR-10 | **Media.** Para el módulo de vivienda existente y ampliaciones. Base de AIS 410. |
| C6 | **Guía de construcción sostenible para vivienda rural en Colombia** (ficha MC-01 Mampostería confinada) | Minvivienda | 2026 | https://minvivienda.gov.co/sites/default/files/documentos/guia-construccion-vivienda-rural-2026_web-version.pdf | ✅ 3,3 MB, 92 p. | Publicación estatal | 6 sistemas estructurales incluida la mampostería confinada, clima, enfoque de género | **Media.** Es oficial y reciente, pero rural y más general. |
| C7 | *Manual de muros confinados – Título E NSR-10* | Universidad del Quindío (repositorio) | s.f. | https://bdigital.uniquindio.edu.co/bitstream/handle/001/4618/Manual%20de%20Muros%20confinados-Titulo%20E-NSR-10.pdf?sequence=1 | ❓ Devuelve HTML (DSpace); no verificado | No verificada | Título E aplicado a muros confinados | **Media**, pendiente de verificar. |
| C8 | *Caracterización del sistema constructivo de vivienda informal en Bogotá* (incluye información de FOPAE y del Distrito) | Swisscontact; S. Valbuena y M. Mena | 2011 | https://www.swisscontact.org/_Resources/Persistent/a/7/d/5/a7d5abb5d0a78b332944290f57a68eef68015770/Caracterizacion_del_sistema_constructivo_de_vivienda_informal_en_Bogota.pdf | ✅ 8,0 MB, 94 p. | No indicada | Diagnóstico de errores típicos de la autoconstrucción en Bogotá | **Media.** Sirve para sacar "errores frecuentes" y tips. |
| C9 | AIS 410-23, *Evaluación y reducción de vulnerabilidad sísmica de viviendas de mampostería* (proyecto de decreto de Minvivienda) | AIS + Build Change / Minvivienda | 2023 | https://www.minvivienda.gov.co/system/files/consultasp/proyecto_decreto_0.pdf | ❓ No verificado | Norma o proyecto | Vivienda informal existente | **Media** para la fase 2 (vivienda existente). |

**No encontrados como PDF público:** cartilla de IDIGER o FOPAE para construcción nueva (IDIGER solo tiene páginas web informativas en bogota.gov.co), cartillas de Argos, Cemex (Patrimonio Hoy es un programa, no un manual), Corona, Cámara Colombiana de la Construcción o UNGRD.

---

## 4. Catálogo internacional en español

| # | Título | Organización / autor | Año | URL directa | Estado / tamaño | Licencia / uso | Temas | Utilidad MVP |
|---|---|---|---|---|---|---|---|---|
| I1 | **Construyendo Viviendas de Mampostería Confinada de Uno y Dos Pisos** (resumido en la sección 1) | Confined Masonry Network, EERI / IAEE (Schacher y Hart) | 2015 / 2018 | https://www.confinedmasonry.org/wp-content/uploads/2018/08/ConstruyendoViviendasdeMamposteriaManualdeunoydospisos-c.pdf | ✅ 53,5 MB, 130 p. | **CC BY-NC-SA 4.0** | Todo el proceso más 7 listas de verificación y el cálculo de densidad de muros | **Alta.** Es la fuente más completa y estructurada para convertir en chequeos. |
| I2 | **Guía para la construcción de viviendas sismo-resistentes en mampostería confinada – Manual para constructores** (versión para Ecuador) | COSUDE, Ayuda Humanitaria (Carlevaro, Roux-Fouillet, Schacher); revisión de PUCE y EPN | 2017 | https://www.confinedmasonry.org/wp-content/uploads/2018/05/guia-albaniles-COSUDE-A5-Ecuador.compressed.pdf | ✅ 16,9 MB, 148 p. | No indicada | Formación de albañiles, armadores y carpinteros, paso a paso para 1 y 2 pisos | **Alta.** Muy gráfica y orientada al oficio. Comparte autores y reglas con I1. |
| I3 | **Construir mejor con Mampostería Confinada** ("Manuel y María presentan") | COSUDE Ecuador (presumible) | ~2017 | https://www.confinedmasonry.org/wp-content/uploads/2018/05/Construir-mejor-mamp-conf-Ecuador.pdf | ✅ 12,6 MB, 36 p. | No indicada | Cartilla ilustrada de "sí y no": ubicación, proporción 1:1 a 1:3, junta de ≥ 20 cm, paños de ≤ 4 m, máximo 2 pisos | **Alta (tips).** Tiene el tono ideal para la interfaz del propietario. |
| I4 | *Construction Guide for Low-Rise Confined Masonry Buildings* (original en inglés de I1) | EERI | 2015 | https://www.eeri.org/wp-content/uploads/Construction-Guide-for-Low-Rise-Confined-Masonry-Buildings.pdf | ✅ 9,9 MB | CC BY-NC-SA (como I1) | Igual a I1 | **Baja.** Mismo contenido en inglés; pesa menos y sirve para verificar la traducción. |
| I5 | *Cartilla de Autoconstrucción Sismorresistente* (resumen) | M. Lafuente y C. Genatios (Venezuela) | 2007 | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Venezuela_AutoconstruccionRESUMEN.pdf | ✅ 2,1 MB, 63 p. | No indicada | Partes de la vivienda, machones, vigas de corona, losas, fundaciones, transmisión de cargas | **Media.** Para autoconstrucción; buena explicación conceptual. |
| I6 | *Cartilla breve para refuerzo de la vivienda rural de autoconstrucción contra sismo y viento* | CENAPRED (México, presumible) | s.f. | https://www.confinedmasonry.org/wp-content/uploads/2009/09/Mexico_e31.pdf | ✅ 3,0 MB, 25 p. | No indicada | Refuerzo con malla, castillos y dalas, concreto y mortero, viento | **Baja-media.** Sobre todo refuerzo de vivienda existente. |
| I7 | *Guidelines for Earthquake Resistant Non-Engineered Construction*, cap. 4 | UNESCO / IAEE | 2014 | https://www.confinedmasonry.org/wp-content/uploads/2018/11/Chapter4_Guidelines-EarthquakeResistantNon-Engineered-Construction.pdf | ✅ 1,3 MB | No indicada | Mampostería de ladrillo no ingenieril | **Baja.** Está en inglés. |
| I8 | *Manual popular de construcción con bloque de concreto* | EERI Mitigation (probablemente de Centroamérica) | s.f. | https://mitigation.eeri.org/wp-content/uploads/Manual_Popular_Bloque_Concreto.pdf | ⚠️ 403 | No verificada | Bloque de concreto | **Media**, si se agrega soporte para bloque. |
| I9 | *Guía de Construcción Segura, Tomo 1* | COSUDE Nicaragua (en el sitio eda.admin.ch) | s.f. | https://www.eda.admin.ch/dam/countries/countries-content/nicaragua/es/Guia%20Construccion%20segura%20Tomo%201.pdf | ⚠️ 403 | No verificada | Construcción segura de vivienda | **Media**, pendiente de verificar. |
| I10 | Índice de guías de construcción de la Confined Masonry Network | CMN | – | https://confinedmasonry.org/construction-guidelines-page/ | ✅ Página HTML | – | Índice por país (incluye Perú, Colombia, Ecuador, México, Venezuela, Haití…) | **Alta como semilla** para ampliar el corpus. |

**Sin resultado verificable:** guías de vivienda de mampostería del BID y de Hábitat para la Humanidad en español.

---

## 5. Top 5 recomendados para el corpus del MVP (Perú primero)

1. **P1 – PUCP/SENCICO, *Construcción y mantenimiento de viviendas de albañilería* (Costa, 2004)**
   - Se dirige al propietario y al maestro de obra en el lenguaje peruano: soga, cabeza, mechas, latas, cangrejeras.
   - **Licencia abierta con cita**, texto extraíble y 62 páginas manejables.
   - Trae la **densidad de muros por tipo de suelo** (1,0 / 1,2 / 1,4 %), el armado mínimo de columnas y vigas y las dosificaciones en latas.
   - Es la base natural para la "voz" de la app. Si se consigue la 6.ª ed. de 2019 (P2), se sustituye por esa.
2. **I1 – Confined Masonry Network/EERI, *Construyendo Viviendas de Mampostería Confinada* (2015/2018)**
   - Es la fuente más completa y estructurada. Ya trae **7 checklists** de sitio, diseño, materiales, concreto, cimentación, muros y losas que se pueden convertir directamente en flujos de la app.
   - Incluye un algoritmo explícito de **densidad de muros por PGA y suelo**.
   - Licencia CC BY-NC-SA, compatible con la hackathon.
   - Hay que marcar en la app qué reglas son "buena práctica internacional" y cuáles son E.070.
3. **P8 – SENCICO/San Bartolomé, *Comentarios a la E.070*, cap. 4 (procedimiento constructivo)**
   - Es el puente entre la norma peruana y la obra.
   - Permite citar el artículo exacto de E.070 en cada tip (juntas, plomo, secuencia, curado), que es lo que da credibilidad normativa al MVP.
4. **P4 – MVCS/Kuroiwa, *Manual para la Reducción del Riesgo Sísmico de Viviendas en el Perú* (2016)**
   - Es documento oficial del Ministerio y su foco es exactamente la vivienda autoconstruida de "material noble" en la periferia de Lima.
   - Aporta errores típicos, riesgos de ubicación y lenguaje de política pública, útil para el pitch.
5. **P3 – Aceros Arequipa, *Manual de Construcción para Maestros de Obra* (~2020)**
   - Es actual, muy gráfico y del mercado peruano (acero grado 60, 1/2"-60).
   - Agrega control de calidad del concreto y seguridad en obra, temas que las cartillas académicas tratan poco.
   - Licencia no declarada: usarlo para extraer tips citando la fuente, sin redistribuir el PDF.

**Para la fase Colombia:** C2 (texto del Título E), C1 (manual de la AIS, a contrastar con NSR-10) y C4 (cartilla Javeriana) como referencia de tono.
**Con buena relación costo/beneficio:** I3 (cartilla ilustrada de COSUDE Ecuador) como fuente de "tips de una línea".

---

## 6. Reglas prácticas recurrentes entre cartillas → chequeos o tips

Fuentes: I1 = CMN/EERI · P1 = PUCP/SENCICO · I3 = COSUDE Ecuador · P8 = comentarios a E.070. Un valor marcado "E.070 (verif.)" lo recuerdo de la norma pero **no lo verifiqué en el texto oficial en esta investigación**; hay que cruzarlo con el archivo A_normativa_claude.md antes de codificarlo.

| # | Regla | Valores encontrados | Tipo en la app |
|---|---|---|---|
| R1 | Forma en planta regular y compacta | Largo ≤ 4 × ancho (I1); ≤ 3 × ancho (P1, e I1 en ampliaciones); ideal 1:1 y máximo 1:3 (I3). Las formas en L, U o T se separan en bloques. | **Chequeo** sobre el plano o el croquis: largo/ancho. Advertencia si es > 3. |
| R2 | Máximo 2 pisos en el alcance de la cartilla | I1, I3, P1. Para más pisos, ingeniero. | **Bloqueo**: si son 3 pisos o más, derivar a un profesional. |
| R3 | Muros del 2.º piso sobre muros del 1.º; sin voladizos ni piso blando (cochera o tienda abierta) | I1, P1, I3 | **Chequeo** de continuidad vertical comparando las plantas. |
| R4 | Densidad de muros confinados en cada dirección | P1: 1,0 % suelo duro / 1,2 % intermedio / 1,4 % blando sobre el área techada acumulada. I1: 1,5–6,5 % según PGA, suelo y tipo de unidad. E.070 (verif.): Σ(L·t)/Ap ≥ Z·U·S·N/56. | **Chequeo cuantitativo principal**: Σ(L·t) por dirección contra el área requerida. Solo cuentan muros confinados de ladrillo macizo con L ≥ 1 m (P1) o L ≥ 2/3 h (I1). |
| R5 | Muros resistentes en las dos direcciones, simétricos (contra la torsión) | Todas | **Chequeo**: razón entre direcciones y excentricidad aproximada. |
| R6 | Vano < 1/2 de la longitud del muro; vanos alineados entre pisos y llegando a la viga solera | P1, I1 | **Chequeo** en la entrada de vanos. |
| R7 | Todo vano confinado; vano > 1,5 m necesita dintel o refuerzo adicional | I1: dintel especial de 0,9–1,5 m y nada mayor a 1,5 m. P1: si la luz es > 1,5 m, 2 Ø 1/2" adicionales. | **Chequeo** con el ancho de vano y **tip** con detalle gráfico. |
| R8 | Longitud máxima de muro sin arriostrar o separación entre columnas | I1: 4,5 m (sismicidad alta), 6 m (moderada), 4 m (ladrillo < 15 cm). I3: 4 m. E.070 (verif.): columnas a ≤ 2 h. | **Chequeo** de separación entre columnas. |
| R9 | Columnas en esquinas, encuentros en T, extremos de muro y bordes de vanos grandes | I1 (lista 5), P1 | **Chequeo** de ubicación de columnas sobre el croquis. |
| R10 | Cimentación corrida, nunca zapatas aisladas; sobre suelo natural firme, nunca sobre relleno | I1, P1, I3 | **Tip y bloqueo** si el usuario propone zapatas aisladas. |
| R11 | Ancho mínimo de cimiento según el suelo, con la prueba de la botella | I1 y P1: 40 cm (roca o grava) / 50 cm (arcilloso) / 70 cm (arenoso). Desplante ≥ 50 cm en suelo firme (I1). | **Calculadora** a partir del tipo de suelo; asistente para la prueba de la botella. |
| R12 | Solado de concreto pobre 1:10 en el fondo de la zanja | I1 (5 cm), P1 | **Tip de proceso.** |
| R13 | Armado mínimo de columna y viga | 4 varillas de 3/8" (10 mm) corrugadas, grado 60; estribos de 1/4" (6 mm) (I1, P1). Sección: I1 20 × 20 cm (o 15 × 20); P1 25 cm × espesor del muro. | **Checklist de inspección** con foto del armado. |
| R14 | Distribución de estribos | P1: 1 @ 5 + 4 @ 10 + resto @ 25 cm en cada extremo. I1: @ 10 en H/6 y @ 20 en el resto, con el primero a 5 cm. | **Checklist** (elegir la regla del país: Perú usa P1/E.070). |
| R15 | Gancho de estribo a 135° (no a 90°), con aberturas alternadas | I1 (6 cm = 10 Ø), P1 | **Tip con foto "sí/no"**: es un error muy frecuente. |
| R16 | Traslapes | I1: 50 Ø (Ø 10 → 50 cm) y 60 Ø en vigas y columnas que continúan. P1 (viguetas y columnas): 3/8" → 40 cm, 1/2" → 50 cm, 5/8" → 60 cm. Nunca traslapar el 100 % en una misma sección; en columnas, en el tercio central. | **Calculadora** de longitud de traslape según el diámetro. |
| R17 | Recubrimiento con separadores ("dados" de mortero) | I1: 3 cm cada 60–90 cm. P1: cubos de 3 cm (vigas) y 2,5 cm (viguetas). | **Checklist** antes de vaciar. |
| R18 | Mojar las unidades antes de asentar | I1 y P1: 20 minutos (P1: el día anterior) | **Recordatorio programado** la víspera del asentado. |
| R19 | Juntas de mortero de 10–15 mm, llenas en horizontal y vertical | I1, P1, P8 (E.070, art. 10) | **Tip y checklist** (el meñique como escala). |
| R20 | **Máximo ~1,2 m de muro por jornada** | I1 1,2 m · P1 1,20 m · E.070 (verif.) 1,30 m | **Planificador**: limita el avance diario en el cronograma. |
| R21 | Muro dentado en la unión con la columna, o mechas de alambre | Dentado de 5–10 cm (I1) · P1: si no hay dentado, 2 alambres #8 cada 2 hiladas, anclados 50 cm. Holgura de 3,5 cm entre la unidad y la varilla (I1). | **Checklist con foto.** |
| R22 | Primero el muro y después el vaciado de la columna (secuencia de la albañilería confinada) | Todas | **Paso obligatorio** en el flujo de obra. |
| R23 | Nunca picar muros ni pasar tuberías por columnas, vigas o viguetas; usar falsa columna, ducto o vigueta doble | I1, P1 | **Tip y bloqueo** en el módulo de instalaciones. |
| R24 | Unidades portantes: ladrillo macizo o con perforación < 50 %; nunca pandereta ni hueco horizontal en muros portantes | I1, P1 (la pandereta solo para tabiques) | **Chequeo de materiales** con un selector de ladrillo. |
| R25 | Dosificaciones | Concreto de columnas, vigas y losas 1:2:4 en latas (P1) o 1:2:3 (I1). Mortero 1:5 (P1) o 1:3 (I1). Cimiento ciclópeo 1:12 + 30 % de piedra de ≤ 10" (P1). Sobrecimiento 1:10 + 25 % de piedra (P1). | **Calculadora de materiales** (P1 trae metrado por m³ y m²). |
| R26 | Usar el concreto antes de 90 minutos sin "refrescarlo" con agua; no más de 3 minutos en la mezcladora; probar con el cono o con la bolita | I1, P1 | **Tips de proceso y temporizador.** |
| R27 | Curado 7 días (3 veces al día); losas encharcadas 14 días | I1, P1 | **Recordatorios automáticos** después de cada vaciado. |
| R28 | Desencofrado y puntales | Columnas a las 24 horas (P1) o 3 días (I1). Puntales de losa ≥ 14 días (P1) o ≥ 3 semanas (I1). No trabajar sobre la losa 2 días. | **Recordatorios en el cronograma.** |
| R29 | Losa aligerada | 20 cm hasta ~5 m de luz (P1), viguetas @ 40 cm, ladrillo de techo de 30 × 30 × 15, losa superior de 5 cm, temperatura 1/4" @ 25 cm. Junta de vaciado en el tercio extremo, nunca al centro. Tabla de acero por luz. | **Chequeo** de luz contra espesor; tabla de acero por luz. |
| R30 | Prueba de las tuberías durante 4 horas antes de vaciar la losa | I1, P1 | **Checklist** previo al vaciado de la losa. |
| R31 | Dejar mechas o varillas en espera protegidas con concreto pobre si se ampliará después; nunca ampliar sobre varillas oxidadas | I1, P1 | **Tip de previsión** al cerrar el 1.º piso. |
| R32 | Ubicación segura: no en ladera pronunciada, relleno, cauce, zona inundable ni nivel freático alto | Todas | **Cuestionario de sitio** con semáforo. |
| R33 | Junta de separación con el vecino | I1: ≥ 10 cm (2 pisos) y preferible 45–60 cm; en ampliaciones, 15 cm. I3: ≥ 20 cm. | **Chequeo y tip.** |
| R34 | Cangrejeras, acero expuesto o grietas mayores a 3 mm: demoler o reparar; grieta diagonal de hasta 1,5 mm reparable con mortero 1:4 | I1 (lista 9), P1 (mantenimiento) | **Módulo de inspección por foto** (después, con visión artificial). |
| R35 | Acero: corrugado, grado 60, sin óxido ni varillas recicladas o enderezadas; nunca soldar | I1, P1 | **Checklist de compra** de materiales. |

### Notas para el diseño del motor de reglas
- **Discrepancias entre fuentes:** estribos (P1 @ 25 contra I1 @ 20), sección mínima de columna (25 × t contra 20 × 20), mortero (1:5 contra 1:3), puntales (14 días contra 3 semanas) y densidad de muros (1–1,4 % contra 1,5–6,5 %). **Para Perú, debe ganar E.070 / P1.** I1 se puede mostrar como "recomendación conservadora". Conviene parametrizar cada regla por país (`pais: PE|CO`) con su cita.
- **Licencias:** P1 (cita obligatoria) e I1 (CC BY-NC-SA) se pueden indexar y citar. P12 (Sodimac) **no** debe entrar. C3, C4 y P3 tienen "derechos reservados" o licencia no declarada: para ellos conviene guardar solo resúmenes propios con su cita, sin trozos literales.
- **OCR:** P1c (la copia de SENCICO en gob.pe) está escaneada sin texto. Si se usa, hay que pasarla por OCR. P1 (repositorio de la PUCP) tiene texto, aunque con ruido de OCR en algunos rótulos.
