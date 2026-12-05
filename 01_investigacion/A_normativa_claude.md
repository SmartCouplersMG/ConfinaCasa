# Parte A — Normativa y reglas verificables (Perú y Colombia)

> Investigación hecha el 28-nov-2026 para ConstruThon AECODE 2026. Alcance: viviendas de 1 y 2 pisos en mampostería (albañilería) confinada.
> **Cómo se verificó:** cada regla marcada **VERIFICADO** se leyó en el texto del PDF de la norma (extraído con `pdftotext`; el texto se revisó a mano). Las citas textuales van entre comillas. Lo que no se pudo leer en fuente primaria está marcado como **NO VERIFICADO EN FUENTE PRIMARIA**.
> **Estados usados:** `VERIFICADO` (texto primario leído) · `VERIFICADO-copia` (texto oficial, pero leído en una copia que no está en el dominio del emisor) · `SECUNDARIO` (solo lo vi en un resumen o en metadatos) · `NO VERIFICADO EN FUENTE PRIMARIA`.

---

## 1. Resumen ejecutivo

1. **Perú. Versiones vigentes a nov-2026:**
   - **E.030 Diseño Sismorresistente:** rige el texto modificado por la **RM N° 183-2026-VIVIENDA**, firmada el 28-abr-2026 y publicada en El Peruano el 03-may-2026. La **RM N° 217-2026-VIVIENDA** (02-jun-2026) amplió su disposición transitoria: los proyectos con expediente o licencia en trámite pueden seguir usando la E.030 anterior. Es **VERIFICADO** contra el PDF de gob.pe y coincide con la nota del vault.
   - **E.070 Albañilería:** sigue vigente el texto de **2006**, aprobado por el **DS 011-2006-VIVIENDA**. La portada de la copia dice "RM 011-2006", pero la RM 183-2026 lo cita como DS. No encontré ninguna resolución posterior que modifique la E.070. Existe una **"Propuesta de Norma E.070" (SENCICO, 2019)**, pero **no está aprobada**. Esa propuesta trae un diseño simplificado y cambia el denominador de la densidad de 56 a 18. **No se debe usar como norma.**
   - **Consecuencia para la app:** la fórmula de densidad de la E.070 (ΣL·t/Ap ≥ Z·U·S·N/56) toma Z, U y S de la E.030. Hoy esos valores deben salir de la **E.030-2026**: nuevos perfiles S0–S5, tabla de S nueva y el perfil S4 en Z4 exige análisis de sitio.
   - **Desfase de zonas:** la E.070-2006 habla de "Zonas 2 y 3" y "Zona 1", porque se escribió cuando la E.030 tenía 3 zonas. La E.030 vigente tiene 4 zonas. La propuesta 2019 traduce "2 y 3" como "2, 3 y 4", pero esa equivalencia **no está oficializada** (ver dudas).
2. **Perú. No hay vía empírica oficial.** La E.070-2006 no tiene un procedimiento empírico o prescriptivo para vivienda. Su art. 2.3 dice que las dimensiones mínimas "no eximen de manera alguna del análisis, cálculo y diseño". Por eso, en Perú la app solo puede hacer **pre-chequeos de cumplimiento mínimo**, nunca "aprobar" un diseño.
3. **Colombia.** La **NSR-10 sigue vigente** (Decreto 926 de 2010 y sus modificaciones; la más reciente sobre el reglamento es el Decreto 1401 de 2023, corregido por el 1580 de 2023).
   - El **Título E** sí es un procedimiento **empírico** (lo dice E.4.1.1) para casas de 1 y 2 pisos del grupo de uso I, en programas de menos de 15 viviendas y menos de 3000 m².
   - La actualización está en curso: la AIS propuso el documento **AIS 100-24** y el MVCT entregó su informe de revisión a la CAP el 06-feb-2026. **No está adoptada.**
   - El **Decreto 1401 de 2023** adoptó el **AIS 410-23**, que sirve para evaluar y reducir la vulnerabilidad de viviendas **existentes** e informales de mampostería. No aplica a vivienda nueva.
4. **Reglas codificables directamente:**
   - Colombia: Lmin = Mo·Ap/t por dirección (Tabla E.3.6-1); simetría |Σ(L·b)/ΣL − B/2| ≤ 0,15·B; espesores de la Tabla E.3.5-1; columnas de amarre a ≤ min(35t; 1,5·h; 4 m); vanos ≤ 35 % del área del muro; distancia entre vanos > 500 mm; juntas cuando L/B > 3.
   - Perú: densidad ΣL·t/Ap ≥ ZUSN/56; t ≥ h/20 (h/25 en zona 1); muro que contribuye ≥ 1,20 m; columnas a ≤ 2·h y ≤ 5 m; Tabla 2 de unidades permitidas; irregularidades de la E.030-2026.
5. **Gran parte de la verificación depende de que el LLM identifique bien el muro "estructural/confinado".** Colombia exige muro confinado, continuo desde la cimentación y sin aberturas (E.3.1.2, E.3.6.5). Perú exige muro enmarcado en sus 4 lados (20.1a) y continuo hasta la cimentación (17b). Esto debe confirmarlo el usuario en la app.
6. **Guías y errores de autoconstrucción:** este tema pasó a `C_cartillas_guias.md` (otro agente). En la sección 4 solo dejo una lista breve y los errores que la norma prohíbe expresamente.

---

## 2. Tablas de reglas

### 2.0 Fuentes primarias usadas (claves para citar)

| Clave | Documento | URL | Estado |
|---|---|---|---|
| **[E070-06]** | NT E.070 Albañilería (2006), aprobada por DS 011-2006-VIVIENDA. Texto oficial en copia del repositorio institucional UPN (ficha: "Resolución Ministerial N° 011-2006 - Vivienda : Norma Técnica E.070 Albañilería"). Sus encabezados de página dicen "PROYECTO DE NTE E.070". | https://repositorio.upn.edu.pe/backend/api/core/bitstreams/7d579503-6352-44b6-a86b-561767f8b808/content (ficha: https://repositorio.upn.edu.pe/handle/11537/27938) | VERIFICADO-copia (no encontré PDF en gob.pe) |
| **[E030-26]** | NT E.030 Diseño Sismorresistente, texto modificado por RM 183-2026-VIVIENDA | https://cdn.www.gob.pe/uploads/document/file/9902957/8081915-nt-e-030-diseno-sismorresistente-2026.pdf | VERIFICADO |
| [RM183] | RM N° 183-2026-VIVIENDA (28-abr-2026) | https://cdn.www.gob.pe/uploads/document/file/9902956/8081915-rm-183-2026-vivienda-modifica-norma-tecnica-e-030.pdf | VERIFICADO |
| [RM217] | RM N° 217-2026-VIVIENDA (02-jun-2026), cambia la disposición transitoria de la RM 183 | https://busquedas.elperuano.pe/dispositivo/NL/2521423-1 | SECUNDARIO (lectura resumida de la página de El Peruano) |
| [E070-P19] | Propuesta de Norma E.070 (2019), **no vigente** | https://www.cip.org.pe/publicaciones/2021/enero/portal/e.070-alba-ileria-sencico.pdf | VERIFICADO (como proyecto) |
| Vault | Nota y texto completo de la E.030 RM 183-2026 | `C:\Sergio_Proyectos\00_VAULTS\00_CONOCIMIENTO\10_NORMAS\RNE-Peru\E.030-Peru-Diseno-Sismorresistente-RM183-2026 (texto completo).md` y `...\E.030 Diseño Sismorresistente (Perú) - RM 183-2026.md` | Coinciden con [E030-26] (Z4 = 0,45; publicación 03-may-2026) |
| **[NSR-E]** | NSR-10 Título E, Casas de uno y dos pisos | https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/5titulo-e-nsr-100.pdf (copia local idéntica en la tabla E.3.5-1: `C:\Sergio_Proyectos\00_APPS\normas\01-NSR-10\01-Titulos\Titulo-E.pdf`) | VERIFICADO-copia (IDRD es entidad pública; la edición es de la AIS y el MAVDT) |
| **[NSR-A]** | NSR-10 Título A | https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/titulo-a-nsr-100.pdf | VERIFICADO-copia |
| [L400] | Ley 400 de 1997 (copia de Función Pública EVA) | local: `C:\Sergio_Proyectos\00_APPS\normas\01-NSR-10\02-Ley-y-Decretos\Ley_400_de_1997.pdf` | VERIFICADO-copia |
| [MVCT-26] | Artículo MVCT "Actualización de la NSR-10…" (2026) | https://conocimiento.minvivienda.gov.co/sites/default/files/2026-07/Art%C3%ADculo%20NSR.%20Actualizaci%C3%B3n%2C%20Retos%2C%20Alcances%20y%20Transformaciones%20para%20el%20Territorio%20Colombiano.pdf | VERIFICADO |

> En la columna **URL** de las tablas siguientes pongo la clave; la URL completa está en esta tabla.

### 2.1 PERÚ — E.070 (2006) + E.030 (RM 183-2026)

#### 2.1.a Parámetros sísmicos (E.030-2026)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Factor de zona Z | Z4 = 0,45 · Z3 = 0,35 · Z2 = 0,25 · Z1 = 0,10 ("aceleración máxima horizontal en suelo rígido con una probabilidad de 10% de ser excedida en 50 años") | zona (de la ubicación) | E.030-2026 Art. 11, Tabla N° 1 | [E030-26] | VERIFICADO |
| Zona por ubicación | Lista por departamento, provincia y distrito (permite buscar por distrito) | departamento, provincia, distrito | E.030-2026 Art. 10.3, **Anexo II** (pp. 36–79) | [E030-26] | VERIFICADO (la tabla existe; no la extraje a CSV) |
| Factor de uso U | Vivienda = categoría **C** → **U = 1,0** | uso | Art. 19, Tabla N° 7 | [E030-26] | VERIFICADO |
| Perfil de suelo | S0 roca (Vs30 ≥ 800 m/s); S1 muy rígido (550–800; N60 > 50; Su > 100 kPa); S2 rígido (350–550; N60 30–50; Su 80–100 kPa); S3 intermedio (200–350; N60 15–30; Su 50–80 kPa); S4 blando (< 200; N60 < 15; Su < 50 kPa); **S5 excepcional** (licuable, colapsable, orgánico, etc.) → "Se prohíbe las construcciones apoyadas sobre estos perfiles, salvo que, se efectúe un estudio específico" | Vs30, N60 o Su (los da el EMS) | Art. 14, Tablas N° 2 y 3 | [E030-26] | VERIFICADO |
| Factor de suelo S | Columnas S0 / S1 / S2 / S3 / S4. **Z4:** 0,80 / 1,00 / 1,00–1,10 / 1,10–1,20 / "Requiere un análisis de respuesta de sitio". **Z3:** 0,80 / 1,00 / 1,00–1,15 / 1,15–1,20 / 1,30. **Z2:** 0,80 / 1,00 / 1,00–1,30 / 1,30–1,40 / 1,70. **Z1:** 0,80 / 1,00 / 1,00–1,30 / 1,30–1,60 / 2,40. Sin dato de Vs30 se toma "el mayor valor del intervalo" | zona, perfil | Art. 17, Tabla N° 4 (y nota (*)) | [E030-26] | VERIFICADO. Los valores salen de un texto con columnas mezcladas, que reordené con la cabecera de la tabla. **Revisar visualmente la página 9 del PDF antes de codificar.** |
| Estudio de suelos | "Todo proyecto de edificación debe contar con Estudio de Mecánica de Suelos (EMS) o Informe Técnico de Suelos (ITS)" según la E.050 | — | Art. 16.1 | [E030-26] | VERIFICADO (no leí cuándo la E.050 permite ITS en lugar de EMS) |
| Sistema permitido | Categoría C: "Cualquier sistema" en zonas 4, 3, 2 y 1 | categoría, zona | Art. 21, Tabla N° 9 | [E030-26] | VERIFICADO |
| R0 de albañilería | Albañilería armada o confinada **R0 = 3** | sistema | Art. 22, Tabla N° 10 | [E030-26] | VERIFICADO |
| Deriva máxima | Albañilería Δi/hei ≤ **0,005** | (requiere análisis) | Art. 51, Tabla N° 14 | [E030-26] | VERIFICADO |
| Separación entre edificios | s ≥ 2/3 de la suma de desplazamientos y s = 0,02·Z·S·h ≥ 0,03 m; respecto al límite de propiedad ≥ s/2 | Z, S, h | Art. 52 | [E030-26] | VERIFICADO |
| Redundancia | Si un muro toma ≥ 30 % del cortante de un entrepiso, se diseña para el 125 % de esa fuerza | — | Art. 53 | [E030-26] | VERIFICADO |

#### 2.1.b Regularidad (E.030-2026) — reglas que se pueden detectar desde el plano

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Restricción para categoría C | Zonas 4 y 3: "No se permiten irregularidades extremas". Zona 2: no se permiten "excepto en edificios de hasta 2 pisos u 8 m de altura total". Zona 1: sin restricciones | zona, n.º de pisos, altura | Art. 25, Tabla N° 13 | [E030-26] | VERIFICADO |
| Esquinas entrantes (planta) | Irregular si las esquinas entrantes miden en **ambas** direcciones más del **20 %** de la dimensión total en planta. Ip = 0,90 | dimensiones de la planta | Art. 24, Tabla N° 12 | [E030-26] | VERIFICADO (valor de Ip leído de la tabla; confirmar visualmente) |
| Discontinuidad del diafragma | Aberturas > 50 % del área bruta del diafragma, o una sección con área neta < 50 % de la sección total | huecos en la losa (escaleras, patios) | Tabla N° 12 | [E030-26] | VERIFICADO |
| Geometría vertical | Dimensión en planta del sistema resistente > 1,3 veces la del piso adyacente (no aplica a azoteas) | plantas de los pisos 1 y 2 | Tabla N° 11 | [E030-26] | VERIFICADO |
| Masa | Peso de un piso > 1,5 veces el del adyacente (no aplica a azoteas) | pesos de piso (estimación) | Tabla N° 11 | [E030-26] | VERIFICADO |
| Discontinuidad vertical de muros | Elemento que toma > 10 % del cortante con desalineamiento vertical > 25 % de su dimensión; es **extrema** si los elementos discontinuos toman > 25 % del cortante | muros del piso 1 frente a los del piso 2 | Tabla N° 11 | [E030-26] | VERIFICADO |
| Sistemas de transferencia | En zonas 4, 3 y 2 se prohíben si > 25 % de las cargas de cualquier nivel van a elementos verticales que no llegan a la cimentación (no aplica al último entrepiso) | continuidad vertical | Art. 25.2 | [E030-26] | VERIFICADO |
| Piso blando / torsión | Rigidez < 70 % de la del piso superior; torsión Δmax > 1,3·Δprom (extrema > 1,5) | **requiere análisis** | Tablas N° 11 y 12 | [E030-26] | VERIFICADO, pero no se puede calcular desde un bosquejo |
| Configuración (E.070) | Plantas simples, evitar formas en L y T "o, en todo caso, se dividirán en formas simples"; relación largo/ancho en planta entre 1 y 4; en elevación < 4; densidad similar en las dos direcciones | dimensiones de la planta y la elevación | E.070 Art. 15.1, 15.3, 15.5 | [E070-06] | VERIFICADO-copia |
| Diafragma rígido | Se considera rígido si la relación entre sus lados ≤ 4. Sin diafragma rígido: limitado a 1 piso | dimensiones de la losa | E.070 Art. 14.2 y 16.1 | [E070-06] | VERIFICADO-copia |

#### 2.1.c Muros portantes, densidad, unidades (E.070-2006)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| **Densidad mínima de muros reforzados** (por dirección) | **Σ L·t / Ap ≥ Z·U·S·N / 56**. L = longitud total del muro (incluye columnas); t = espesor efectivo; Ap = área de la planta típica; N = número de pisos. Si no cumple, se pueden cambiar espesores o agregar placas de concreto con t amplificado por Ec/Em | L y t de cada muro reforzado en X y en Y, Ap, N, Z, U, S | E.070 Art. 19.2.b, ec. (19.2b) | [E070-06] | VERIFICADO-copia |
| Muros a reforzar | Zonas 2 y 3: "cualquier muro portante … que lleve el 10% ó más de la fuerza sísmica, y a los muros perimetrales de cierre". Zona 1: como mínimo los perimetrales | zona, muros | Art. 19.2.a | [E070-06] | VERIFICADO-copia (hay que mapear a las 4 zonas actuales, ver dudas) |
| **Espesor efectivo mínimo** | **t ≥ h/20** (zonas 2 y 3); **t ≥ h/25** (zona 1). h = altura libre entre arriostres horizontales. t es el espesor sin tarrajeo (3.13) | h libre, t | Art. 19.1.a (19.1a), Art. 3.13 | [E070-06] | VERIFICADO-copia |
| Esfuerzo axial máximo | σm = Pm/(L·t) ≤ 0,2·f'm·[1 − (h/35t)²] ≤ 0,15·f'm | Pm (100 % de sobrecarga), f'm | Art. 19.1.b | [E070-06] | VERIFICADO-copia (exige estimar cargas) |
| Longitud mínima para contar un muro | "Una longitud mayor ó igual a 1,20 m para ser considerados como contribuyentes en la resistencia a las fuerzas horizontales" | L de cada muro | Art. 17.c | [E070-06] | VERIFICADO-copia |
| Continuidad vertical | Muros portantes con "Continuidad vertical hasta la cimentación" (también en la definición 3.17) | plantas de los pisos 1 y 2 | Art. 17.b, 3.17 | [E070-06] | VERIFICADO-copia |
| Juntas de control | Distancia máxima: 8 m con unidades de concreto y 25 m con unidades de arcilla | material, longitud del muro | Art. 17.f | [E070-06] | VERIFICADO-copia |
| **Unidades permitidas (Tabla 2)** | **Zonas 2 y 3, 1–3 pisos:** sólido artesanal "Sí, hasta dos pisos"; sólido industrial Sí; alveolar Sí con celdas parcialmente rellenas de grout; **hueca No; tubular (pandereta) No**. **Zona 1:** hueca Sí; tubular "Sí, hasta 2 pisos". 4 pisos o más en zonas 2 y 3: artesanal No; alveolar con celdas totalmente rellenas. Nota: estas limitaciones "pueden ser exceptuadas con el respaldo de un informe y memoria de cálculo sustentada por un ingeniero civil" | tipo de unidad, zona, n.º de pisos | Art. 5.3, Tabla 2 | [E070-06] | VERIFICADO-copia |
| Definiciones de unidad | Sólida: área neta ≥ 70 % del área bruta. Hueca: < 70 %. Tubular o pandereta: huecos **paralelos** a la superficie de asiento | foto o descripción del ladrillo | Art. 3.25, 3.26, 3.27 | [E070-06] | VERIFICADO-copia |
| Clase mínima de unidad | Tabla 1: f'b mínima de 4,9 MPa (ladrillo I) a 17,6 MPa (V); bloque P 4,9 MPa | clase de unidad | Art. 5, Tabla 1 | [E070-06] | VERIFICADO-copia (la Tabla 1 no asigna clase por zona en el texto leído) |
| Instalaciones en muros | Tubos secos solo con diámetro ≤ 55 mm, en recorridos verticales, "por ningún motivo se picará o se recortará el muro". Tubos sanitarios o > 55 mm fuera de los muros portantes | instalaciones | Art. 2.6 y 2.7 | [E070-06] | VERIFICADO-copia |

#### 2.1.d Confinamiento (E.070-2006)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Definición de muro confinado | Enmarcado en sus **4 lados** por columnas y vigas soleras de concreto armado (la cimentación cuenta como confinamiento del 1.er piso) | columnas y vigas alrededor de cada muro | Art. 20.1.a | [E070-06] | VERIFICADO-copia |
| **Espaciamiento máximo entre columnas** | Distancia centro a centro ≤ **2 × (distancia entre elementos horizontales de refuerzo)** y **≤ 5 m**. Si se cumple, junto con t mínimo, no hace falta diseñar el muro para cargas fuera de su plano | posición de columnas, altura de entrepiso | Art. 20.1.b | [E070-06] | VERIFICADO-copia |
| Concreto de confinamiento | f'c ≥ 17,15 MPa (175 kg/cm²) | — | Art. 20.1.f y 11.6 | [E070-06] | VERIFICADO-copia |
| Dimensiones de columna y solera | Espesor mínimo = t del muro (20.3). Peralte de la solera ≥ espesor de la losa (20.4). Peralte de la columna **≥ 15 cm** (20.5). Área de la columna ≥ **15·t (cm²)** (27.3.a.1) | t, dimensiones | Art. 20.3–20.5, 27.3 | [E070-06] | VERIFICADO-copia |
| Refuerzo mínimo de columna y solera | As ≥ 0,1·f'c·Ac/fy, mínimo **4 φ 8 mm**. Estribos mínimos "[] 6mm, 1 @ 5, 4@ 10, r @ 25 cm" más 2 estribos en la unión solera-columna y @ 10 cm en el sobrecimiento | Ac, f'c, fy | Art. 27.3.a.2, 27.3.a.3, 27.3.b, 27.4 | [E070-06] | VERIFICADO-copia |
| Diseño por resistencia | Ve ≤ 0,55·Vm (sismo moderado); ΣVmi ≥ VEi (sismo severo, R = 3); si ΣVmi ≥ 3·VEi, basta refuerzo mínimo | requiere v'm y análisis sísmico | Art. 26.2–26.4, 22 | [E070-06] | VERIFICADO-copia (**lo hace un ingeniero**, no la app) |
| Conexión columna-albañilería | Dentada con diente ≤ 5 cm, o a ras con "mechas" φ 6 mm que penetren 40 cm en el muro y 12,5 cm en la columna | detalle | Art. 11.2 | [E070-06] | VERIFICADO-copia |
| Secuencia constructiva | El concreto de las columnas se vacía después de levantar el muro, empezando "desde el borde superior del cimiento, no del sobrecimiento" | — | Art. 11.7 | [E070-06] | VERIFICADO-copia |
| Traslapes | 45·db; no se permite traslapar el refuerzo vertical en el primer entrepiso | — | Art. 11.5 | [E070-06] | VERIFICADO-copia |

#### 2.1.e Vanos y aberturas (Perú)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Límite numérico de vanos | **La E.070-2006 no tiene un límite numérico de área de vanos** (busqué "vano", "abertura" y "ducto" en todo el texto). Efecto indirecto: un tramo con vano no está enmarcado en 4 lados, así que no cuenta como muro confinado (20.1.a) y debe medir ≥ 1,20 m para contar (17.c) | geometría de vanos | (no existe) | [E070-06] | VERIFICADO-copia (que no hay límite) |
| Alféizares y cercos | Deben aislarse de la estructura principal y diseñarse para acciones perpendiculares a su plano. Si no se aíslan, se consideran en el análisis | alféizares | Art. 15.7, 16.3 | [E070-06] | VERIFICADO-copia |
| Aberturas en la losa | Se debe evaluar su efecto en la rigidez del diafragma | huecos en la losa | Art. 14.2, 24.3 | [E070-06] | VERIFICADO-copia |

#### 2.1.f Diseño empírico/simplificado frente a ingeniero (Perú)

| Regla | Texto / umbral | Artículo | URL | Estado |
|---|---|---|---|---|
| No hay exención de cálculo | "Las dimensiones y requisitos que se estipulan en esta Norma tienen el carácter de mínimos y no eximen de manera alguna del análisis, cálculo y diseño correspondiente" | E.070 Art. 2.3 | [E070-06] | VERIFICADO-copia |
| Diseño racional | Las construcciones de albañilería "serán diseñadas por métodos racionales"; el análisis sísmico sigue la E.030 | E.070 Art. 2.1 | [E070-06] | VERIFICADO-copia |
| Alcance del capítulo de diseño de muros confinados | Edificaciones "hasta de cinco pisos o 15 m de altura" | E.070 Art. 27.a | [E070-06] | VERIFICADO-copia |
| Diseño simplificado (proyecto) | La propuesta E.070-2019, Cap. 11, propone análisis simplificado si la altura es ≤ 7,50 m o 3 pisos, Lp/Ap ≤ 2, He/Ap ≤ 1,5, excentricidad ≤ 10 %, y densidad **≥ ZUSN/18**. **NO VIGENTE** | E.070-P19 Arts. 35–44 | [E070-P19] | VERIFICADO como proyecto |
| Licencia Modalidad A | Vivienda unifamiliar de hasta 120 m² construidos, si es la única edificación del lote, con aprobación automática. No encontré qué profesional debe firmar los planos | Ley 29090 / DS 029-2019-VIVIENDA | https://www.congreso.gob.pe/Docs/DGP/DIDP/files/ley_29090.pdf | **NO VERIFICADO EN FUENTE PRIMARIA** |

### 2.2 COLOMBIA — NSR-10 Título E (y lo que remite al Título A)

#### 2.2.a Alcance y amenaza

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| **Alcance del Título E** | Viviendas de 1 y 2 pisos en mampostería confinada (o bahareque encementado), **grupo de uso I**, "construcciones de uno y dos pisos que formen parte de programas de máximo 15 viviendas y menos de 3000 m2 de área construida". También se puede diseñar con los Títulos A y D | n.º de pisos, sistema, uso, n.º de viviendas, área | E.1.1.1, E.1.1.1.1 | [NSR-E] | VERIFICADO-copia |
| Alcance según el Título A | Las casas de grupo I "que no formen parte de programas de quince o más unidades de vivienda ni tengan más de 3000 m²" pueden diseñarse con el Título E | ídem | A.1.3.11 | [NSR-A] | VERIFICADO-copia (choca con E.1.1.1.1 en el caso de 15 viviendas exactas; ver dudas) |
| Fuera de alcance | Otros sistemas estructurales, grupos de uso II, III y IV, bodegas y similares → Capítulos A.1 a A.12 | uso, sistema | E.1.1.1.2 | [NSR-E] | VERIFICADO-copia |
| Grupo de uso I | Ocupación normal (todo lo que no es grupo II, III ni IV) | uso | A.2.5.1.4 | [NSR-A] | VERIFICADO-copia |
| **Zona de amenaza** | Baja: Aa y Av ≤ 0,10. Intermedia: Aa o Av > 0,10 y ninguno > 0,20. Alta: Aa o Av > 0,20 | Aa, Av (por municipio) | A.2.3.1–A.2.3.3, Tabla A.2.3-1 | [NSR-A] | VERIFICADO-copia |
| Aa y Av por municipio | Tabla A.2.3-2 (capitales; p. ej. Bogotá 0,15, Cali 0,25, Cúcuta 0,35, Medellín 0,15, Barranquilla 0,10) y **Apéndice A-4** (todos los municipios) | municipio | A.2.2.3, Tabla A.2.3-2, Apéndice A-4 | [NSR-A] | VERIFICADO-copia (no extraje el Apéndice A-4 a CSV) |
| Supervisión técnica | No es obligatoria si se sigue el Título E y son menos de 15 viviendas | n.º de viviendas | Ley 400 art. 18 parágrafo 1; NSR A.1.3.9.2 | [L400], [NSR-A] | VERIFICADO-copia |
| Estudio de suelos para la licencia | Si el terreno es adecuado, basta la investigación mínima E.2.1.1 (Resolución 1025 de 2021, art. 5, parágrafo 2) | — | Resolución 1025/2021 (citada por el MVCT) | https://minvivienda.gov.co/node/46736 | SECUNDARIO (no leí la resolución) |

#### 2.2.b Muros: cantidad, simetría, espesor (mampostería confinada)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| **Longitud mínima de muros confinados** (por dirección y por nivel) | **Lmin = Mo·Ap / t** (ec. E.3.6-1), con Lmin en m, **t en mm** y Ap en m². Ap: (a) área de cubierta (1 piso con losa); (b) área de cubierta para muros del 2.º nivel; (c) cubierta + entrepiso para muros del 1.er nivel en 2 pisos; (d) con **cubierta liviana**, Ap × 2/3 | Ap por nivel, t, tipo de cubierta, Aa | E.3.6.4 | [NSR-E] | VERIFICADO-copia |
| **Coeficiente Mo** | Aa → Mo: 0,40 → 33; 0,35 → 30; 0,30 → 25; 0,25 → 21 (zona alta); 0,20 → 17; 0,15 → 13 (intermedia); 0,10 → 8; 0,05 → 4 (baja) | Aa | Tabla E.3.6-1 | [NSR-E] | VERIFICADO-copia |
| Muros que cuentan | Solo los muros confinados, continuos desde la cimentación hasta la cubierta y **sin ninguna abertura entre columnas de confinamiento** | por muro: confinado, continuo, sin vanos | E.3.6.5 y E.3.1.2 | [NSR-E] | VERIFICADO-copia |
| Reparto por planos | Las longitudes de muros en un mismo plano vertical no pueden sumar más de la mitad del total de esa dirección | ejes de muros | E.3.6.3 | [NSR-E] | VERIFICADO-copia |
| **Simetría** | **\| Σ(Lmi·b)/ΣLmi − B/2 \| ≤ 0,15·B** (ec. E.3.6-2). b = distancia desde cada muro a un extremo del menor rectángulo que contiene la planta; B = lado de ese rectángulo, perpendicular a la dirección i | Lmi, b, B | E.3.6.6, Fig. E.3.6-1 | [NSR-E] | VERIFICADO-copia |
| Si no cumple | Aumentar la longitud de muros, o justificar con análisis según los Títulos A y D (E.3.6.7). Redistribuir y volver a verificar Lmin (E.3.6.8) | — | E.3.6.7–E.3.6.8 | [NSR-E] | VERIFICADO-copia |
| Longitudes similares | Muros en dos direcciones ortogonales, con longitud "aproximadamente igual" | ΣLx, ΣLy | E.1.3.2 | [NSR-E] | VERIFICADO-copia (no da un umbral numérico) |
| **Espesor mínimo nominal (mm)** | Zona alta: 1 piso 110; 2 pisos 110 (1.er nivel) y 100 (2.º nivel). Intermedia: 100; 110 y 95. Baja: 95; 110 y 95. Sin contar pañetes | zona, n.º de pisos, nivel | E.3.5.3, **Tabla E.3.5-1** | [NSR-E] (también la copia local) | VERIFICADO-copia |
| Esbeltez vertical | Altura libre entre diafragmas ≤ **25·t** | h, t | E.3.5.1 | [NSR-E] | VERIFICADO-copia |
| Esbeltez horizontal | Distancia libre horizontal (entre columnas o muros transversales trabados) ≤ **35·t** | L libre, t | E.3.5.2 | [NSR-E] | VERIFICADO-copia |
| Pérdida de sección | Si una bajante u otra instalación quita más del 50 % de la sección, el muro se considera dividido en dos muros, cada uno confinado | instalaciones | E.3.1.4 | [NSR-E] | VERIFICADO-copia |
| Unidades | De concreto, arcilla cocida o sílico-calcáreas; de perforación vertical, perforación horizontal o macizas, según las NTC correspondientes | tipo de unidad | E.3.2.1 | [NSR-E] | VERIFICADO-copia (a diferencia del Perú, la perforación horizontal **sí** se permite) |
| Mortero de pega | f ≥ 7,5 MPa a 28 días; cementante:arena ≥ 1:4 en volumen | — | E.3.3.1 | [NSR-E] | VERIFICADO-copia |

#### 2.2.c Aberturas

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Área de vanos | Área de vanos de un muro **≤ 35 %** del área total del muro. No pueden estar en las esquinas | área del muro y de los vanos, posición | E.3.4.1 | [NSR-E] | VERIFICADO-copia |
| Separación entre vanos | **> 500 mm**, y nunca menor que la mitad de la dimensión mínima de la abertura | posición de los vanos | E.3.4.2 | [NSR-E] | VERIFICADO-copia |
| Longitud de vanos | Vanos reforzados con vigas y columnas alrededor. La longitud total de vanos en planta debe ser **< 50 %** de la longitud del muro | longitudes | E.3.4.3 | [NSR-E] | VERIFICADO-copia |
| Columna corta | No dejar aberturas continuas en la parte superior del muro cerca de las columnas | vanos altos | E.3.4.3.1 | [NSR-E] | VERIFICADO-copia |

#### 2.2.d Elementos de confinamiento

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Materiales | f'c ≥ 17,5 MPa; fy ≥ 240 MPa (se admite barra lisa o corrugada) | — | E.4.2.1 | [NSR-E] | VERIFICADO-copia |
| Columna: sección | Área ≥ **20 000 mm²** (200 cm²), con espesor igual al del muro | t | E.4.3.2 | [NSR-E] | VERIFICADO-copia |
| **Columna: ubicación** | En los extremos de los muros estructurales, en las intersecciones, y en puntos intermedios a ≤ **min(35·t; 1,5·h entre elementos horizontales de confinamiento; 4 m)** | t, h, geometría | E.4.3.3 | [NSR-E] | VERIFICADO-copia |
| Columna: refuerzo | Longitudinal ≥ 4 N° 3 (10M) o 3 N° 4 (12M). Estribos N° 2 (6M) @ 200 mm; los 6 primeros @ 100 mm junto a los elementos horizontales | — | E.4.3.4 | [NSR-E] | VERIFICADO-copia |
| Viga de amarre: sección | Ancho = t; área ≥ 20 000 mm² | t | E.4.4.2 | [NSR-E] | VERIFICADO-copia |
| Viga de amarre: ubicación | Anillos cerrados en la cimentación, en el entrepiso (puede ir embebida en losa maciza ≥ 75 mm) y en el enrase de cubierta | — | E.4.4.3 | [NSR-E] | VERIFICADO-copia |
| Viga de amarre: refuerzo | 4 N° 3 en rectángulo si el ancho ≥ 110 mm; si el ancho es < 110 mm o hay losa maciza, 2 N° 4 con fy ≥ 420 MPa. Estribos N° 2 @ 100 mm en los primeros 500 mm y @ 200 mm en el resto | ancho | E.4.4.4 | [NSR-E] | VERIFICADO-copia |
| Cintas de amarre | h ≥ 100 mm con 2 N° 3, o pieza U con mortero de inyección ≥ 7,5 MPa (antepechos, culatas, parapetos) | — | E.4.5 | [NSR-E] | VERIFICADO-copia |
| Diseño empírico | Las disposiciones del Cap. E.4 "corresponden a un procedimiento de diseño empírico"; cualquier variación obliga a diseñar todo con el Título D | — | E.4.1.1 | [NSR-E] | VERIFICADO-copia |

#### 2.2.e Regularidad, continuidad, juntas

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Continuidad vertical | El muro del 2.º piso es estructural solo si es continuo hasta la cimentación y su longitud no se reduce **más de la mitad** respecto al 1.er nivel. Si es más largo en el 2.º piso, solo cuenta la longitud que tiene en el 1.º | plantas de los pisos 1 y 2 | E.1.3.4.1.1 | [NSR-E] | VERIFICADO-copia |
| Regularidad en planta | Cumplir la Fig. A.3-1 para las irregularidades **2P** (retroceso excesivo: proyecciones a ambos lados > 15 % de la dimensión en esa dirección; A > 0,15B y C > 0,15D) y **3P** (aberturas > 50 % del área del diafragma). Evitar cualquier otra irregularidad | dimensiones de la planta | E.1.3.4.1.2; Tabla A.3-6 | [NSR-E], [NSR-A] | VERIFICADO-copia |
| Regularidad en altura | **3A**: dimensión horizontal del sistema en un piso > 1,3 veces la del piso adyacente (excepto altillos de un piso) | plantas de los pisos 1 y 2 | E.1.3.4.1.3; Tabla A.3-7 | [NSR-E], [NSR-A] | VERIFICADO-copia |
| Juntas sísmicas (sugeridas desde el D.092/2011, no obligatorias) | (a) relación largo/ancho en planta **> 3:1**; (b) pendiente **> 30 %**; (c) casas medianeras de bahareque junto a otros materiales; (d) casas construidas de forma independiente | L, B, pendiente | E.1.3.4.3.1 | [NSR-E] | VERIFICADO-copia |
| Ancho de junta | j × altura hasta el caballete. Mampostería: j = 0,015 (aberturas > 25 % de la fachada) o 0,010 (< 25 %) | altura, % de aberturas | E.1.3.4.3.2, Tabla E.1.3-1 | [NSR-E] | VERIFICADO-copia (asigné columnas según el orden del texto; confirmar visualmente) |
| Peso en cubierta | Evitar elementos muy pesados, como tanques de agua de **1 m³ o más** | tanque | E.1.3.5 | [NSR-E] | VERIFICADO-copia |
| Adiciones | Evitar o aislar adiciones en materiales o sistemas distintos | — | E.1.3.4.2 | [NSR-E] | VERIFICADO-copia |

#### 2.2.f Cimentación (Título E, Cap. E.2)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Investigación mínima | Revisar casas vecinas y la zona (remoción en masa, minería, erosión, cuerpos de agua). **Un apique por cada 3 viviendas o por cada 300 m², de 2,0 m de profundidad mínima.** Se consigna en un memorial firmado por el profesional | lote | E.2.1.1 | [NSR-E] | VERIFICADO-copia |
| **Estudio geotécnico obligatorio (Título H)** | Inestabilidad lateral, **pendiente > 30 %**, compresibilidad excesiva, expansividad media a alta, colapsabilidad, remoción en masa, minería, erosión, cuerpos de agua | condiciones del suelo y del entorno | E.2.1.2 | [NSR-E] | VERIFICADO-copia |
| Sistema | Retícula de vigas en anillos cerrados; una viga por cada muro estructural; "Ningún elemento de cimentación puede ser discontinuo" | — | E.2.1.4 | [NSR-E] | VERIFICADO-copia |
| Viga intermedia | Si un anillo tiene relación > 2 o dimensión interior > 4,0 m, poner una viga intermedia (mínimo 200 × 200 mm) | dimensiones de los anillos | E.2.1.5 | [NSR-E] | VERIFICADO-copia |
| Dimensiones mínimas | Tabla E.2.2-1, mampostería: 1 piso 250 × 200 mm con 4 N° 3 y estribos N° 2 @ 200; 2 pisos 300 × 300 mm con 4 N° 4 y estribos N° 2 @ 200. f'c 17 MPa; fy 420 / 240 MPa | n.º de pisos | Tabla E.2.2-1 | [NSR-E] | VERIFICADO-copia (texto con columnas mezcladas; **confirmar visualmente la página E-8**) |
| Terreno inclinado | Pendiente > 20 %: pilares circulares en las esquinas inferiores a ≤ 5 m entre centros, anclados ≥ 1 m. Cortes o contención → Título H. Pendiente > 5 %: sobrecimiento escalonado | pendiente | E.2.2.3, E.2.2.3.1, E.2.2.4.1 | [NSR-E] | VERIFICADO-copia |
| Profundidad | Fondo de la viga de cimentación ≥ 500 mm bajo el nivel de piso acabado; sobrecimiento ≥ 80 mm | — | E.2.2.4 | [NSR-E] | VERIFICADO-copia |
| Juntas de cimentación | Cada ≤ 30 m | longitud | E.2.4.1 | [NSR-E] | VERIFICADO-copia |
| Tuberías | Nunca embebidas en las vigas de cimentación | — | E.2.3.1 | [NSR-E] | VERIFICADO-copia |

#### 2.2.g Losas, parapetos (Cap. E.5)

| Regla | Fórmula / umbral | Variables de entrada | Artículo | URL | Estado |
|---|---|---|---|---|---|
| Diafragma | Si el entrepiso no funciona como diafragma, "no se puede utilizar el presente Título" | tipo de entrepiso | E.5.1.1 | [NSR-E] | VERIFICADO-copia |
| Espesor de losa | Maciza: L/20 simplemente apoyada, L/24 con un apoyo continuo, **L/10 con voladizo**. Aligerada: L/16, L/18,5 y L/8 | luces, voladizo | Tabla E.5.1-1 | [NSR-E] | VERIFICADO-copia |
| Luces máximas de la tabla | Maciza hasta 4,0 m (Tabla E.5.1-2); aligerada hasta 5,5 m (Tabla E.5.1-3), con carga muerta ≤ 1 kN/m² y carga viva ≤ 1,8 kN/m². Por encima → Título C | luz, cargas | E.5.1.4.2, E.5.1.5.2.1 | [NSR-E] | VERIFICADO-copia |
| Parapetos | Altura ≤ 1,5 m: cinta de remate y columnas a ≤ 3 m. Más altos → Título D | altura | E.5.4.1.1 | [NSR-E] | VERIFICADO-copia |
| Antepechos de balcón | Columnas en las esquinas, en los extremos y a ≤ 1,5 m | — | E.5.4.1.2 | [NSR-E] | VERIFICADO-copia |

#### 2.2.h Actualización normativa (Colombia)

| Tema | Hallazgo | Fuente | Estado |
|---|---|---|---|
| NSR-10 vigente | El MVCT dice en 2026 que la NSR-10 "se encuentra vigente a la fecha". Modificaciones: Decretos 2525/2010, 092/2011, 340/2012, 945/2017, 2113/2019, 1711/2021, 1401/2023 y 1580/2023 | [MVCT-26] | VERIFICADO |
| Proyecto de actualización | La AIS entregó el **AIS 100-24** a la CAP. El MVCT hizo 11 observaciones al Título E (entre otras, que la propuesta quita la mención a los arquitectos en el alcance) y presentó su informe a la CAP el **06-feb-2026**. No está adoptado | [MVCT-26] | VERIFICADO |
| AIS 410-23 | Adoptado por el **Decreto 1401 de 2023** (corregido por el Decreto 1580 de 2023, que ajustó las ecuaciones 7.8-2 y 7.8-3). Sirve para evaluar y reducir la vulnerabilidad de viviendas **informales existentes** de mampostería: confinada hasta 2 pisos en zona alta y 3 en zonas intermedia y baja; no reforzada hasta 2 pisos. "Este documento no aplica para viviendas nuevas" | Proyecto de decreto con anexo AIS 410-23: https://www.minvivienda.gov.co/system/files/consultasp/proyecto_decreto_0.pdf · copias locales: `C:\Sergio_Proyectos\00_APPS\normas\01-NSR-10\02-Ley-y-Decretos\1401-2023.pdf` y `anexo-tecnico-dec.-1401_2023.pdf` | VERIFICADO sobre el **proyecto** de decreto (Tabla 1.2-1 y 1.2.3). La versión firmada no la contrasté numeral por numeral |
| Decreto 1166 de 2025 | Adiciona el Decreto 1077/2015 con condiciones para subsidios de mejoramiento, vivienda progresiva y **autoconstrucción** ("Carta de Responsabilidad"). No modifica títulos de la NSR-10 | https://normas.cra.gov.co/Gestor/Docs/decreto_1166_2025.htm | SECUNDARIO (lectura resumida) |

---

## 3. Disparadores "consultar ingeniero"

Cada disparador indica su origen. Los marcados **(N)** salen directamente de la norma. Los marcados **(P)** son criterio de prudencia que propongo para la app y no son texto normativo.

### Perú
| # | Disparador | Fuente |
|---|---|---|
| P1 | **Siempre, para el diseño definitivo:** la E.070 no tiene diseño empírico y sus mínimos "no eximen … del análisis, cálculo y diseño" | E.070 Art. 2.1, 2.3 (N) |
| P2 | El suelo es **S5** (licuable, colapsable, orgánico, relleno, condiciones topográficas desfavorables) | E.030-2026 Tabla N° 2 (N) |
| P3 | El suelo es **S4 en zona 4**: la tabla de S dice "Requiere un análisis de respuesta de sitio" | E.030-2026 Tabla N° 4 (N) |
| P4 | No hay EMS ni ITS (todo proyecto debe tenerlo) | E.030-2026 Art. 16.1 (N) |
| P5 | No cumple la densidad ΣLt/Ap ≥ ZUSN/56 en alguna dirección | E.070 Art. 19.2.b (N) |
| P6 | Usa ladrillo **hueco o pandereta** en muros portantes en zonas 2, 3 o 4, o artesanal en más de 2 pisos (excepción solo con informe de ingeniero civil) | E.070 Tabla 2 (N) |
| P7 | Irregularidad extrema en zonas 4 y 3 (o en zona 2 con más de 2 pisos u 8 m): esquinas entrantes > 20 %, aberturas de losa > 50 %, muros del 2.º piso que no llegan a la cimentación, transferencia > 25 % | E.030-2026 Art. 25, Tablas N° 11–13 (N) |
| P8 | Formas en L o T sin junta, relación de planta > 4, diafragma sin relación de lados ≤ 4 | E.070 Art. 14.2, 15.1, 15.3 (N) |
| P9 | Losa sin diafragma rígido con más de 1 piso | E.070 Art. 16.1 (N) |
| P10 | Muros portantes que no son continuos hasta la cimentación, o muros < 1,20 m que se quieren contar | E.070 Art. 17.b, 17.c (N) |
| P11 | Columnas a más de 5 m o a más de 2·h; muros sin confinar en los 4 lados | E.070 Art. 20.1 (N) |
| P12 | Tuberías sanitarias o > 55 mm dentro de muros portantes, o muros picados | E.070 Art. 2.6, 2.7 (N) |
| P13 | Más de 2 pisos, voladizos, ampliación vertical sobre una vivienda existente, ladera o relleno | (P), en línea con E.030 Tabla N° 2 y E.070 2.3 |

### Colombia
| # | Disparador | Fuente |
|---|---|---|
| C1 | **Más de 2 pisos**, otro sistema estructural, uso distinto del grupo I, programa de 15 viviendas o más o de 3000 m² o más | E.1.1.1.1, E.1.1.1.2, A.1.3.11 (N) |
| C2 | Cualquier variación respecto a los elementos de confinamiento empíricos del Cap. E.4 → el diseño completo va por el Título D | E.4.1.1 (N) |
| C3 | No cumple Lmin (E.3.6-1) y se quiere justificar con análisis (Títulos A y D) | E.3.6.7 (N) |
| C4 | Espesores menores a los de la Tabla E.3.5-1 | E.3.5.3 (N) |
| C5 | Suelo con inestabilidad, **pendiente > 30 %**, compresibilidad o expansividad, colapsabilidad, remoción en masa, minería, erosión o cuerpos de agua → estudio geotécnico (Título H) | E.2.1.2 (N) |
| C6 | La investigación mínima indica condiciones inadecuadas | E.2.1.1 (N) |
| C7 | Cortes o muros de contención en terreno inclinado → Título H | E.2.2.3 (N) |
| C8 | Entrepiso que no funciona como diafragma → no aplica el Título E | E.5.1.1 (N) |
| C9 | Losas con luces mayores a las de las Tablas E.5.1-2 y E.5.1-3 o con cargas mayores → Título C | E.5.1.4.2, E.5.1.5.2.1 (N) |
| C10 | Viga de amarre que hace de dintel o apoyo de losa → Título C | E.4.4.4.1 (N) |
| C11 | Parapetos > 1,5 m → Título D | E.5.4.1.1 (N) |
| C12 | Irregularidades 2P, 3P o 3A, o cualquier otra irregularidad no resuelta con juntas | E.1.3.4.1.2, E.1.3.4.1.3 (N) |
| C13 | Relación largo/ancho > 3, pendiente > 30 % o casas independientes sin junta sísmica | E.1.3.4.3.1 (N) |
| C14 | Muro estructural que pierde más del 50 % de su sección por instalaciones | E.3.1.4 (N) |
| C15 | Vivienda **existente** o informal que se quiere ampliar o reforzar → AIS 410-23 (Decreto 1401/2023) con profesional | Dec. 1401/2023 (N) |
| C16 | Voladizos (el Título E solo trae espesor de losa con voladizo, L/10 o L/8, y ningún límite de longitud), tanques ≥ 1 m³ en cubierta, aberturas de fachada > 25 % | (P), en línea con E.1.3.5 y la Tabla E.5.1-1 |

---

## 4. Guías de autoconstrucción y errores frecuentes (versión breve)

> Este punto lo desarrolla otro agente en `01_investigacion/C_cartillas_guias.md`. Aquí solo dejo lo que encontré durante la revisión normativa.

**Guías encontradas** (no las leí a fondo):
- AIS y FOREC (2001), *Manual de construcción, evaluación y rehabilitación sismo resistente de viviendas de mampostería*, basado en la NSR-98: https://www.pseau.org/outils/ouvrages/ais_mamposteria_fraccionado_es.pdf (leí la portada y el índice).
- AIS 410-23, adoptado por el Decreto 1401 de 2023, para **viviendas existentes**: ver 2.2.h.
- MAVDT, Guía de Asistencia Técnica VIS N° 3: https://www.minvivienda.gov.co/sites/default/files/2020-07/guia_asis_tec_vis_3.pdf
- MVCT (2026), Guía de vivienda rural: https://minvivienda.gov.co/sites/default/files/documentos/guia-construccion-vivienda-rural-2026_web-version.pdf
- Blondet, PUCP y SENCICO, *Construcción y mantenimiento de viviendas de albañilería*: listada en https://www.gob.pe/institucion/sencico/informes-publicaciones/4368911-publicaciones-realizadas-en-investigacion. NO VERIFICADO: el acceso devolvió 403.
- Estudio de errores: Mosqueira y Tarque (PUCP, 2005), 270 viviendas en 5 ciudades de la costa: https://repositorio.pucp.edu.pe/index/handle/123456789/145882. SECUNDARIO: sin porcentajes, porque el texto está bloqueado.

**Errores de obra que la norma prohíbe expresamente** (sirven como lista de chequeo con cita para el motor de reglas):
- pandereta u otra unidad hueca en muros portantes (E.070 Tabla 2);
- picar muros para tuberías (E.070 2.6);
- traslapar el refuerzo vertical en el 1.er piso (E.070 11.5);
- vaciar columnas desde el sobrecimiento o antes de levantar el muro (E.070 11.7; NSR E.4.3.1);
- tuberías dentro de vigas de cimentación (NSR E.2.3.1);
- vanos en esquinas o de más del 35 % del muro (NSR E.3.4.1);
- columna corta (NSR E.3.4.3.1);
- tanques de 1 m³ o más en cubierta (NSR E.1.3.5);
- muros del 2.º piso sin continuidad vertical (NSR E.1.3.4.1.1; E.070 17.b).

---

## 5. Corpus RAG: URLs y PDFs descargables

**Normativos (prioridad alta)**
1. E.030-2026 (gob.pe): https://cdn.www.gob.pe/uploads/document/file/9902957/8081915-nt-e-030-diseno-sismorresistente-2026.pdf. Ya está en el vault como .md completo (ver 2.0).
2. RM 183-2026-VIVIENDA: https://cdn.www.gob.pe/uploads/document/file/9902956/8081915-rm-183-2026-vivienda-modifica-norma-tecnica-e-030.pdf
3. E.070-2006 (copia UPN, texto oficial): https://repositorio.upn.edu.pe/backend/api/core/bitstreams/7d579503-6352-44b6-a86b-561767f8b808/content. El vault solo tiene un stub de la E.070 (`90_APUNTES_TECNICOS\_ingesta\E.070 Albañilería.md`): **conviene ingestarla**.
4. NSR-10 Título E: https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/5titulo-e-nsr-100.pdf (copia local: `C:\Sergio_Proyectos\00_APPS\normas\01-NSR-10\01-Titulos\Titulo-E.pdf`)
5. NSR-10 Título A (incluye el Apéndice A-4 de municipios): https://www.idrd.gov.co/sites/default/files/documentos/Construcciones/titulo-a-nsr-100.pdf
6. Decreto 1401/2023 con su anexo AIS 410-23, y el Decreto 1580/2023: copias locales en `C:\Sergio_Proyectos\00_APPS\normas\01-NSR-10\02-Ley-y-Decretos\`; en línea: https://minvivienda.gov.co/sites/default/files/normativa/1580_2023.pdf
7. Ley 400 de 1997: `...\02-Ley-y-Decretos\Ley_400_de_1997.pdf`

**Datos para buscar por ubicación**
- Perú: Anexo II de la E.030-2026 (departamento, provincia, distrito y zona; pp. 36–79 del PDF del punto 1). Conviene extraerlo a CSV con `pdftotext -layout`.
- Colombia: Apéndice A-4 de la NSR-10 Título A (municipio, Aa, Av y zona).

**Contexto y proyectos (marcar "no vigente" en el RAG)**
- Propuesta E.070 (2019): https://www.cip.org.pe/publicaciones/2021/enero/portal/e.070-alba-ileria-sencico.pdf
- Artículo MVCT 2026 sobre la actualización de la NSR-10 (ver [MVCT-26]).
- Caso de ejemplo en el vault: `C:\Sergio_Proyectos\00_VAULTS\00_CONOCIMIENTO\30_DISEÑO\Tipologias\Mamposteria-Confinada\Casos\Caso - Vivienda 1 piso Titulo E - Neiva (memoria de calculo).md`. Trae la verificación E.3.6-1 y E.3.6-2 con números reales y sirve como caso de prueba del motor de reglas.

**Guías:** las de la sección 4 (AIS 2001, guía VIS 3, guía rural 2026); el detalle está en `C_cartillas_guias.md`.

---

## 6. Dudas abiertas

1. **Mapeo de zonas en Perú.** La E.070-2006 distingue "Zonas 2 y 3" y "Zona 1", pero la E.030 vigente tiene 4 zonas. Lo lógico es tratar la zona 4 como "2 y 3", que es lo que hace la propuesta 2019. No hay texto oficial vigente que lo diga. **Decisión que necesito de Sergio:** ¿la app trata Z4 como zona "2 y 3"?
2. **Tabla N° 4 de S (E.030-2026).** La reconstruí desde texto con columnas mezcladas. Hay que revisar visualmente la página 9 del PDF antes de codificarla. También falta decidir qué valor de S usar si el usuario no tiene EMS. Propuesta: el mayor del intervalo, como dice la nota (*), y marcar el resultado como "preliminar".
3. **¿La densidad /56 sigue siendo coherente con la E.030-2026?** La fórmula se calibró con la E.030 de 2003. La E.030-2026 cambia los valores de S. Es una cuestión técnica abierta, no normativa: la norma sigue mandando usar la E.030 vigente.
4. **Estado de la copia de la E.070-2006.** El PDF de la UPN tiene en sus encabezados "PROYECTO DE NTE E.070" y en la portada "RM 011-2006". Conviene contrastarlo con la separata de El Peruano de 2006 (DS 011-2006-VIVIENDA). Tampoco encontré en gob.pe un PDF oficial de la E.070.
5. **¿Hay una E.070 nueva en trámite (2025–2026)?** No encontré ninguna resolución, aunque SENCICO tiene "proyectos elevados al MVCS" (su página respondió HTTP 418 y no la pude leer).
6. **Rango de Aa en Colombia.** La Tabla E.3.6-1 llega hasta Aa = 0,40, pero la Tabla A.2.3-1 admite Aa hasta 0,50. No sé qué Mo usar en municipios con Aa de 0,45 o 0,50; hay que revisar el Apéndice A-4 para ver si existen esos municipios.
7. **"Máximo 15 viviendas" (E.1.1.1.1) frente a "no … quince o más" (A.1.3.11 y Ley 400 art. 18).** No está claro si el caso de 15 viviendas exactas queda dentro del Título E.
8. **Umbral de supervisión técnica.** La Ley 400 art. 18 (copia local) y la A.1.3.9 dicen 3000 m². Creo que la Ley 1796 de 2016 lo cambió, pero no lo verifiqué. Para casas aisladas del Título E no afecta.
9. **Posible error en el vault.** El caso Neiva dice "≥ 100 mm mínimo de tabla E.3.5.3 para zona alta, 1 piso", pero la Tabla E.3.5-1 da **110 mm** (lo comprobé en la copia IDRD y en la copia local). Con t = 120 mm el caso cumple igual, pero la nota del vault debería corregirse.
10. **Requisitos de profesional y licencia** (Ley 29090 Modalidad A en Perú; firma de planos del Título E en Colombia): no los verifiqué en fuente primaria.
11. **Estadísticas de errores de autoconstrucción:** este tema lo cubre `C_cartillas_guias.md`. El estudio de Mosqueira y Tarque (2005) sigue sin leerse en texto completo.
12. **Voladizos:** ninguna de las dos normas fija una longitud máxima de voladizo para estas viviendas. El disparador C16/P13 es criterio propio.
