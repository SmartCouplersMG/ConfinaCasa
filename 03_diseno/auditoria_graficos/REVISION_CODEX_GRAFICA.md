**1. Resumen en 10 líneas**

1. El conjunto sirve como borrador explicativo, pero todavía no constituye un juego de planos de obra coordinado.
2. Las plantas conservan ejes y dimensiones generales coherentes; las escalas comprobadas corresponden al tamaño del PDF.
3. La legibilidad impresa es insuficiente: predominan textos de 5,66 pt y tablas de aproximadamente 5,95 pt.
4. Sí existen elevaciones de los seis ejes con muros de carga, en E-07 a E-09.
5. Esas elevaciones no sustituyen el despiece: faltan barras extraídas, figuras acotadas y distribución explícita de estribos.
6. Los pesos por marca son aritméticamente razonables, pero los distintos totales impresos no coinciden.
7. E-16 representa una losa aligerada, mientras E-10, E-18 y la memoria trabajan con PlacaFácil.
8. E-19 dibuja correas distintas de las seleccionadas en la memoria.
9. E-18 representa el ancho de V11 con una convención diferente de la planta y del modelo.
10. La memoria necesita reorganización narrativa y gráfica, además de corregir el descuento de vanos en las cargas.

Revisé los [planos, 19 hojas](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/auditoria_graficos/lamina.pdf), la [memoria, 24 páginas](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/auditoria_graficos/memoria.pdf), sus HTML, las imágenes y las funciones relevantes de los seis módulos indicados. Contrasté las decisiones con [CLAUDE.md](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/CLAUDE.md).

No modifiqué archivos. Las comprobaciones fueron de lectura: dimensiones del PDF, tamaños tipográficos, geometría de representación, referencias, código y aritmética de las 125 marcas de acero. No ejecuté regeneradores ni atribuyo a esta auditoría una validación completa del motor estructural.

**2. Hallazgos de expresión gráfica**

Uso **crítico** cuando existe contradicción entre documentos o una representación que podría conducir a interpretar o ejecutar otra solución; **importante** cuando falta información necesaria para revisar o construir; **menor** para aspectos editoriales.

**Aspectos que están bien**

- Hay marco, cajetín, identificación del proyecto, fecha, huella de datos y advertencia de borrador en todas las hojas.
- La numeración E-01 a E-19 es consecutiva. Las referencias principales a E-03, E-04, E-06 y E-11 existen.
- La grilla mantiene 4 + 4 m y 3 + 3 m en las plantas revisadas.
- E-03 contabiliza 24 columnetas en el primer piso y 23 en el segundo: coincide con las 47 de la memoria y con los grupos CT de E-12.
- La regla de control mide aproximadamente **99,999 mm dentro del PDF**. La representación de 8 m ocupa aproximadamente 106,66 mm en E-01 y 160 mm en las plantas 1:50. No encontré un error global de escala.
- No detecté cajas de texto fuera de los límites de página. Esto no significa que todos los textos sean legibles o que no existan interferencias internas.

**Hallazgos generales**

| ID | Severidad | Qué se ve | Corrección y ubicación |
|---|---|---|---|
| **G-1** | Importante | Texto pequeño en casi todas las hojas, pese a extensas áreas vacías. `TMIN = 2` controla el tamaño nominal de fuente, no la altura real de las mayúsculas. Las tablas tienen otro mecanismo de escala y no quedan protegidas por ese mínimo. | Adoptar una pauta gráfica de aproximadamente 2,5–3 mm nominales para texto corriente, comprobada mediante impresión A3. Es una recomendación editorial, no una exigencia atribuida a la NSR-10. Ajustar `app/lamina.py`: `T()`, `Tn()`, `_fo()`, `CSS` y distribución de hojas. |
| **G-2** | Importante | Las plantas tienen cierta jerarquía, pero en cortes y elevaciones se confunden contorno, proyección, acero y llamadas. Las guías largas atraviesan otros elementos y rótulos. | Centralizar grosores por función: corte, proyección, acero, ejes, cotas y achurado. Reservar bandas de llamadas y dirigirlas sin atravesar textos. `app/lamina.py`: `L()`, `R()`, `_llamadas()`, `_corte_edificio()`, `_hoja_despiece()`. |
| **G-3** | Menor | Aparecen unidades convertidas a mayúsculas —«M», «MM», «MPA»—, nombres internos como `CASOS_APROBADOS` y títulos truncados con puntos suspensivos en el cajetín. El norte está advertido como pendiente, pero sigue pareciendo una orientación definida. | Preservar símbolos `m`, `mm`, `MPa`, `kN`; pasar a mayúsculas solo el texto descriptivo. Usar títulos completos en dos líneas y estado comprensible para el propietario. Rotular «Orientación no definida» sin una flecha geográfica concluyente. `app/lamina.py`: `T()`, `_rotulo()`, `_celda()`, `_norte_y_escala()`, `html()`. |

La jerarquía gráfica podría comenzar, como criterio de dibujo, con corte de 0,50–0,70 mm, proyección de 0,25–0,35 mm y auxiliares de 0,13–0,18 mm, afinándola mediante una prueba impresa.

**Revisión hoja por hoja**

En la columna de código, todas las funciones existen actualmente, salvo donde indico expresamente que habría que crear una.

| ID / hoja | Severidad | Qué se ve y cómo corregirlo | Archivo y función |
|---|---|---|---|
| **G-4 · E-01** | Importante | Las dos plantas son reconocibles y sus cortes remiten correctamente a E-06. Faltan cotas de ubicación de vanos y columnetas intermedias, dimensiones de huecos y marcas de muros que permitan localizar los resultados M1.1, M1.2, etc., de la memoria. Agregar cadenas de cotas y un cuadro de vanos; distinguir expresamente dimensiones a ejes y libres. | `app/lamina.py`: `_planta()`, `_plantas()`, `_marcas_corte()`. |
| **G-5 · E-02** | Importante | La malla de cimentación se identifica, pero no sus vigas individuales. Para encontrar VC1-01 y siguientes hay que interpretar posteriormente la tabla de barras. No hay localización directa de secciones, encuentros ni nivel de fondo. | Rotular elementos de cimentación y sus tipos, sección, referencia al detalle y estado de profundidad. Vincular marcas de elemento con marcas de acero. `app/lamina.py`: `_planta(cimentacion=True)`, `html()`; `app/cantidades.py`: `marcar()`. |
| **G-6 · E-03** | Importante | Hay sección de columneta, sección de viga y arranque. Son detalles mínimos, no despieces longitudinales. El cuadro ofrece «4 No. 3 o 3 No. 4», mientras el dibujo muestra una disposición concreta de cuatro barras. No permite saber cuál corresponde al acero cuantificado. | Conservar las alternativas en el catálogo normativo, pero mostrar en el cuadro del proyecto la disposición efectivamente modelada. Añadir marcas de barras, recubrimiento acotado al estribo y referencias a los tipos CT. `app/lamina.py`: `_detalles()`, `_seccion()`, `_corte()`, `_cuadro_columnas()`; `motor/especificacion.py`: `especificacion_co()`. |
| **G-7 · E-04** | Importante | Hay una buena base de especificaciones con pasajes, pero mezcla mínimos, alternativas, decisiones de Sergio y datos pendientes. Faltan asignaciones inequívocas de material para todas las piezas, especialmente vigas, dinteles, losa y cubierta. | Separar «especificación del proyecto», «mínimo citado» y «pendiente de diseño». Incorporar materiales, proceso y control de calidad mediante una hoja de especificaciones generales. `app/lamina.py`: `_cuadro_especificacion()`; `motor/especificacion.py`: `especificacion_co()`. |
| **G-8 · E-05** | Importante | Las opciones dentada y con grafil están correctamente advertidas como no reguladas por el Título E. Sin embargo, ocupan una hoja del juego sin indicar cuál, si alguna, corresponde a esta vivienda. | Mantenerlas, conforme a la decisión de Sergio, como «alternativas informativas, no seleccionadas». Añadir el encuentro a ras que representa el procedimiento base y localizar la solución adoptada en los alzados. `app/lamina.py`: `_uniones()`, `_planta_union()`. |
| **G-9 · E-06** | Importante | Los cortes corresponden a las líneas A-A y B-B. Al mostrar únicamente lo atravesado, B-B parece tener tramos suspendidos; no se ve el contexto posterior. Hay niveles, pero faltan cadenas verticales, cotas de espesores y llamadas de detalle. | Mantener diferenciados corte y proyección, incorporando una proyección tenue de contexto o aclarando «sección estricta». Acotar altura libre, entrepiso, viga, cubierta y cimentación. Dar el nivel real de cubierta en cada sección, separado de la cota máxima global. `app/lamina.py`: `_corte_edificio()`, `_hoja_cortes()`. |
| **G-10 · E-07** | Importante | Sí hay alzados de los ejes A y B, con columnas, vanos, dinteles y acero. Faltan cotas, niveles, identificación de paños e hiladas; las llamadas agrupan numerosas marcas sin ubicar inequívocamente cada barra. | Convertirlos en alzados de muros identificados y acotados. Colocar llamadas locales y referencias a despieces tipo, evitando repetir el texto completo de la norma. `app/lamina.py`: `vistas_despiece()`, `_hoja_despiece()`, `_llamadas()`. |
| **G-11 · E-08** | Importante | Se representan los ejes C y 1. En el eje 1 las barras y estribos prácticamente ocupan todo el ancho gráfico de las columnetas. El gran espacio inferior no se aprovecha. | Ampliar la elevación o dedicar una hoja por eje; añadir secciones y una banda inferior de barras extraídas. Mostrar hiladas solo en una franja o detalle para no saturar el dibujo. `app/lamina.py`: `_escala_despiece()`, `_hoja_despiece()`. |
| **G-12 · E-09** | Importante | Se representan los ejes 2 y 3. Varias guías atraviesan burbujas y el título del eje 2. La nota de cuadre dice **1.088,3 kg de 1.088,2 kg**. Además, que una marca esté en el conjunto de elementos proyectados no garantiza que esté rotulada individualmente: el código recorta listas de llamadas y marcas. | Reubicar llamadas, mostrar todas las referencias mediante detalle o tabla asociada y distinguir cobertura geométrica de cobertura documental. Corregir el cuadre con una política única de redondeo. `app/lamina.py`: `_hoja_despiece()`, `cuadre_despiece()`; `app/cantidades.py`: `cantidades()`. |
| **G-13 · E-10** | Importante | La hoja está casi vacía: anuncia que PlacaFácil no tiene viguetas de concreto y presenta dos renglones de malla. Las notas inferiores todavía hablan de barras de vigueta y sus ganchos. | Dibujar la implantación de malla por paño, sentido, marcas L1-01/L1-02, bordes y sección de ubicación. Mostrar traslapos únicamente si están definidos; de lo contrario, señalarlos como pendientes. Suprimir notas de viguetas que no aplican. `app/lamina.py`: `_hoja_despiece_losa()`, `html()`; `app/modelo3d.py`: `_placafacil()`. |
| **G-14 · E-11** | Importante | Tiene marcas, diámetro, cantidad, longitud y peso, pero la columna «Forma» contiene texto, no croquis. Mezcla dimensiones de forma en centímetros, estribos en milímetros y longitud de corte en metros. La lectura exige demasiado descifrado. | Crear una columna FIGURA con dibujo vectorial y cotas. Declarar una convención única para las dimensiones de fabricación y separar cantidad por pieza, número de piezas y cantidad total cuando corresponda. `app/lamina.py`: `_cuadro_aceros()`, `paginas_aceros()`; `app/cantidades.py`: `_figura()`, `marcar()`. |
| **G-15 · E-12** | Importante | Continúa el cuadro y contiene el resumen por diámetro y los tipos CT. Las ubicaciones de los tipos son cadenas extensas de coordenadas, sin correspondencia visual inmediata en planta. Los totales presentan diferencias de redondeo. | Añadir mapa de tipos CT y subtotales por familia. Calcular totales desde valores sin redondeos intermedios, y declarar cómo se reproducen con las cifras impresas. `app/lamina.py`: `_tipos_acero()`, `_resumen_acero()`, `_cuadro_aceros()`; `app/cantidades.py`: `marcar()`, `cuadro()`, `cantidades()`. |
| **G-16 · E-13** | Importante | El rótulo «estimado, no es presupuesto» es adecuado. Sin embargo, «cantidades» parece abarcar toda la vivienda cuando se excluyen correas, teja y perfiles de entrepiso. Se cuantifica concreto de vigas de cierre, pero no aparece su refuerzo en el despiece. | Incorporar una tabla de cobertura: incluido, supuesto, pendiente y excluido. Separar acero de refuerzo, malla comercial y perfiles. Mantener el Bloque N.º 5 como escenario solicitado por Sergio, con su limitación visible junto al resultado. `app/cantidades.py`: `cantidades()`, `PIEZA`; `app/lamina.py`: `_cuadro_cantidades()`. |
| **G-17 · E-14** | Importante | Es una de las hojas más claras: diferencia terreno, relleno, concreto y contrapiso. Falta relacionar el corte con una viga concreta de E-02 y con las condiciones del lote. La falta de anclajes propios del sobrecimiento corresponde a una decisión explícita. | Añadir referencia de localización, niveles y procedencia de cada dimensión. Mantener visible el conflicto del sobrecimiento y su resolución pendiente, sin corregirlo silenciosamente. `app/lamina.py`: `_corte_cimentar()`, `_cuadro_cimentar()`; `app/modelo3d.py`: `modelo3d()`. |
| **G-18 · E-15** | Crítico | El detalle identifica la viga inclinada de cierre como cinta y prescribe barras, pero esas piezas no participan en el despiece de acero. `_hoja_despiece()` las excluye y `_acero()` no las trata como las vigas horizontales. La función resistente de soporte de correas queda poco diferenciada de la de amarre. | Identificar la pieza real, su función y su diseño pendiente. Cuando exista armado definido, incorporarlo a alzado, sección, marcas y cantidades. Mientras tanto, decir expresamente «refuerzo no cuantificado». `app/lamina.py`: `_elevacion_cuchilla()`, `_cinta_co()`, `_hoja_despiece()`; `app/modelo3d.py`: `_cubierta()`, `_acero()`. |
| **G-19 · E-16** | **Crítico** | Dibuja **10 viguetas por paño a 0,40 m** y notas de losa aligerada. E-10 dice que no hay viguetas de concreto; E-17/E-18 describen PlacaFácil con perfiles a 0,89 m; la memoria también utiliza PlacaFácil. | Generar esta planta desde el tipo efectivo y las piezas del mismo modelo. Si es PlacaFácil, dibujar sus perfiles y separación real; si es aligerada, sus viguetas. No basta cambiar el título. `app/lamina.py`: `_capa_losa()`, `_sep_viguetas()`, `_bloque_losa()`; `app/modelo3d.py`: `_tipo_losa()`, `_placafacil()`. |
| **G-20 · E-17** | Importante | Presenta tres alternativas de losa con apariencia similar de especificación ejecutable. No destaca suficientemente cuál utiliza este ejemplo. | Señalar «solución representada en este proyecto» y «alternativas no seleccionadas». Vincular el detalle seleccionado con E-10, E-16, E-18 y el capítulo de memoria. `app/lamina.py`: `opciones_losa()`, `_hoja_losas()`, `tipo_losa()`. |
| **G-21 · E-18** | **Crítico** | En V11 se acotan **1.200 mm entre caras dibujadas**. En E-01 las columnetas, de aproximadamente 170 mm en esa dirección, están centradas en los extremos separados 1.200 mm: dejan aproximadamente **1.030 mm libres**. El cuadro sitúa el dintel entre x ≈ 1,49 y 2,52 m, coherente con esa luz menor. | Resolver el detalle desde las caras efectivas del modelo y distinguir ancho a ejes, luz libre y longitud del dintel. `_dintel()` coloca las columnas fuera del vano, mientras `_planta()` las centra. Mantener aparte la decisión de mostrar solo el vano más ancho. `app/lamina.py`: `vano_dintel()`, `_dintel()`, `_planta()`. |
| **G-22 · E-19** | **Crítico** | El plano rotula correas **100 × 50 × 2 mm**; la memoria selecciona **76 × 38 × 2,5 mm**. Tampoco hay marcas individuales, detalle de conexión ni referencias de anclajes. | Utilizar un único resultado de cubierta para memoria, modelo, planta y cantidades. Si sigue sin verificación aprobada, mostrar la misma solución como provisional en todos los documentos. Añadir apoyos, orientación de sección y conexiones pendientes. `app/lamina.py`: `cubierta_planta()`, `_notas_cubierta()`, `html()`; `app/modelo3d.py`: `_cubierta()`; `app/memoria.py`: `_correa()`; `motor/correas.py`: `disenar()`. |

**Comprobación de pesos**

El cálculo actual emplea:

\[
P=n\,L_{\mathrm{corte}}\left(7850\,\frac{\pi d^2}{4}\right)
\]

Es una estimación basada en densidad y diámetro, identificada así en el código; **no es una comprobación contra una tabla aprobada de masas nominales NTC 2289**.

Ejemplos reproducidos:

| Marca | Operación con el criterio actual | Resultado | Impreso |
|---|---|---:|---:|
| VC1-01, No. 2 | 39 × 0,87 m × 0,25253 kg/m | 8,568 kg | 8,6 kg |
| VC1-02, No. 4 | 4 × 5,39 m × 0,99440 kg/m | 21,440 kg | 21,4 kg |

En las **125 marcas únicas**, la mayor diferencia por fila fue aproximadamente **0,054 kg**, compatible con los redondeos sucesivos utilizados. El problema aparece al consolidar:

| Lectura | Acero |
|---|---:|
| Suma de los pesos impresos por fila | **1.089,3 kg** |
| Resumen de E-12 y E-13 | **1.088,2 kg** |
| Nota de cobertura del despiece en E-09 | **1.088,3 kg** |
| Recalculado desde cantidades, longitudes impresas y densidad adoptada | **1.088,36 kg** |

La diferencia es pequeña, pero un cuadro de aceros debe ser reproducible. Recomiendo conservar precisión interna, redondear al presentar y declarar la tolerancia de suma. La futura tabla NTC debe identificar edición, designación y masa por metro; no asignar automáticamente esa certificación al cálculo actual.

**Especificaciones constructivas: presencia y faltantes**

Los pasajes citados a continuación están en [DETALLES_CO.yaml](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/04_reglas/pasajes/DETALLES_CO.yaml).

| Tema | Situación actual | Qué añadir y dónde |
|---|---|---|
| Concreto y acero | E-04 contiene resistencias y refuerzos mínimos, pero la asignación por elemento es incompleta. | Cuadro único por pieza: concreto, acero longitudinal, transversal, malla y perfil. E-04 o nueva hoja de especificaciones. Conservar explícitamente la distinción existente entre cimentación y confinamiento. |
| Mampostería y mortero | E-15 contiene requisitos; E-13 utiliza un producto comercial para estimar cantidades. | Identificar la unidad realmente adoptada, sus propiedades documentadas y su relación con el espesor del modelo. No confundir el bloque presupuestado con una selección estructural confirmada. |
| Recubrimientos | Están en E-03/E-04 y cimentación E-14. | Acotarlos hasta la superficie exterior del estribo y repetirlos en cada sección tipo; mantener identificada la decisión de Sergio. |
| Ganchos y traslapos | Hay textos y formas, pero faltan detalles completos de fabricación y ubicación. E-04 deriva el traslapo mientras el modelo calcula longitudes. | Llevar al PDF el estado de esas longitudes, sus hipótesis y las zonas de empalme. Funciones implicadas: `modelo3d._ls_co()`, `_acero()` y generadores de despiece. |
| Proceso de vaciado | Parcialmente explicado en E-05 y E-15. | Secuencia gráfica: levantar muro, preparar interfaz, vaciar columnetas y después entrepiso. Pasajes `NSR10-TituloE#E.4.3.1` y `#E.6.4.2`. |
| Curado y apuntalamiento | No hay una especificación operativa reunida en el plano. | Incluir procedimiento, responsable y criterio de retiro de apoyos. `#E.6.4.2` exige curado adecuado; `#E.5.1.1-E.5.1.3` respalda el apuntalamiento y trabajo conjunto. No inventar plazos que esos pasajes no fijan. |
| Control de calidad | No hay cuadro de recepción, ensayos, inspecciones y registros. | Crear checklist de unidades, concreto, mortero, acero, recubrimientos, anclajes y geometría; frecuencias y aceptación deben provenir de fuentes verificadas o quedar pendientes del ingeniero. |
| Supervisión y responsables | Cajetín sin responsables, adecuado para este borrador. | En la entrega definitiva: identificación y firma correspondiente, responsable de construcción y aplicabilidad de supervisión independiente. La alternativa del Título E no debe presentarse como ausencia de control de obra. |
| Cubierta metálica | Falta especificación de conexión y protección. | Añadir protección anticorrosiva, fijaciones y detalle de transferencia de cargas, una vez diseñados. E-19 y hoja nueva de cubierta. |

**Decisiones de Sergio que no reabro**

Mantengo como decisiones registradas: recubrimiento CO adoptado, PlacaFácil por defecto, sobrecimiento simple, detalle del vano más ancho, opciones dentada/grafil y escenario de cantidades con Bloque N.º 5.

**Observación técnica separada:** el sobrecimiento simple sin anclajes propios mantiene una discrepancia expresamente reconocida frente al pasaje aprobado `NSR10-TituloE#E.2.2.4`. La propuesta no es cambiarlo automáticamente: es conservar la discrepancia visible y evitar que se presente como detalle resuelto para ejecución. Asimismo, los 20 mm adoptados deben seguir identificados como interpretación de Sergio, no como una prescripción explícita del Título E.

**3. Propuesta de despiece y alzados**

**Alzados existentes**

No falta cubrir los ejes: están **A y B en E-07; C y 1 en E-08; 2 y 3 en E-09**. Falta convertir esas vistas de refuerzo en alzados documentales completos.

Cada uno debe contener:

- Ejes, niveles y cotas horizontales y verticales.
- Identificación de muros y paños, vinculada a la memoria.
- Columnetas y vigas con tipo, sección y referencia al despiece.
- Vanos con marca, luz libre, alféizar y dintel.
- Hiladas representativas y encuentro con el confinamiento.
- Refuerzo y empalmes localizados, con su estado de definición.
- Continuidad entre pisos y señalamiento del desalineamiento existente.
- Culatas y cierre superior donde correspondan.

La hoja E-15 puede seguir explicando el aparejo y la cuchilla tipo; no reemplaza los alzados particulares.

**Qué existe y qué falta del despiece solicitado**

| Componente | Existe | Falta |
|---|---|---|
| Elevaciones generales | E-07 a E-09 | Cotas, niveles y asignación local de marcas. |
| Secciones | E-03, E-15, E-17 y E-18 | Relación inequívoca con cada tipo y armado realmente cuantificado. |
| Barras extraídas | No | Forma dibujada, dimensiones de tramos, ángulos, longitud de corte y ubicación. |
| Cuadro de aceros | E-11/E-12 | Croquis en FIGURA, subtotales consistentes y masa nominal documentada. |
| Estribos por zonas | Descritos mediante texto | Elevación con cantidad, separación, origen de medición y límites de cada zona. |
| Notas de fabricación | Parciales | Convención de cotas, dobleces, empalmes, tolerancias y estado de aprobación. |

**Hojas nuevas propuestas**

Numeración provisional para anexarlas al juego actual; al reorganizarlo, las referencias deben salir de un registro único.

```text
E-20 · COLUMNETAS TIPO
┌─────────────────────────────────────────────────────────┐
│ Localizador CT1-1…CT2-2 · número de piezas · ubicaciones  │
│ Elevación: cimentación → piso 1 → piso 2 → remate         │
│ Niveles / zonas de estribos / empalmes / anclajes         │
├───────────────────────────────────┬─────────────────────┤
│ Barras extraídas: marca, forma,    │ Secciones de cada   │
│ patas, ángulos y longitud de corte│ tipo y recubrimiento│
├───────────────────────────────────┴─────────────────────┤
│ Cuadro de acero por tipo + notas de fabricación         │
└─────────────────────────────────────────────────────────┘
```

Los seis tipos CT actuales deben mantenerse diferenciados cuando cambian longitud, continuidad o distribución de estribos. Si no caben con texto legible, se pagina; no se reduce indefinidamente la fuente.

```text
E-21 · VIGAS DE AMARRE
┌─────────────────────────────────────────────────────────┐
│ Planta localizadora: elemento, eje, nivel y extremos     │
│ Elevación con columnas de apoyo, luces y zonas de E     │
├───────────────────────────────────┬─────────────────────┤
│ Barras superiores e inferiores   │ Secciones en apoyo  │
│ extraídas, separadas y acotadas   │ y tramo             │
│ Estribo extraído con su gancho    │ Encuentros L / T    │
├───────────────────────────────────┴─────────────────────┤
│ Cuadro de marcas · cuantía por pieza · estado de diseño  │
└─────────────────────────────────────────────────────────┘
```

Debe distinguirse la viga que únicamente amarra de la que recibe losa o actúa como dintel. Esta última requiere el tratamiento adicional recogido en el pasaje aprobado `NSR10-TituloE#E.4.4`, numeral E.4.4.4.1.

```text
E-22 · VIGAS DE CIMENTACIÓN Y ARRANQUES
┌─────────────────────────────────────────────────────────┐
│ Localizador y elevación de cada familia VC              │
│ Niveles · encuentros · continuidad · arranques           │
├───────────────────────────────────┬─────────────────────┤
│ Barras extraídas y estribos       │ Sección de viga     │
│ con marcas y cotas                │ Encuentros L / T / +│
├───────────────────────────────────┴─────────────────────┤
│ Cuadro de acero · vínculo a E-02 y E-14                  │
└─────────────────────────────────────────────────────────┘
```

```text
E-23 · DETALLE DEL VANO MÁS ANCHO
┌─────────────────────────────────────────────────────────┐
│ V11: ubicación, luz libre, ejes de jambas y niveles      │
│ Elevación coordinada del dintel y viga superior         │
├───────────────────────────────────┬─────────────────────┤
│ Barras extraídas y estribos       │ Secciones y anclaje │
│ asociados a las marcas D/VA       │ en las jambas       │
├───────────────────────────────────┴─────────────────────┤
│ Cuadro + alcance: solo este vano; otros pendientes      │
└─────────────────────────────────────────────────────────┘
```

Esta hoja conserva la decisión de Sergio de detallar únicamente el vano más ancho. Para un juego definitivo habrá que justificar qué otros vanos quedan cubiertos por ese tipo y cuáles necesitan un detalle distinto.

```text
E-24 · CUBIERTA: CIERRES, CORREAS Y CONEXIONES
┌─────────────────────────────────────────────────────────┐
│ Alzado completo de culata + localizador de correas      │
│ Luces, pendiente, niveles y orientación del perfil      │
├───────────────────────────┬─────────────────────────────┤
│ Cierre inclinado: sección │ Correa: apoyo, unión y      │
│ y barras, si están       │ fijación de cubierta,       │
│ definidas                │ cuando estén diseñados      │
├───────────────────────────┴─────────────────────────────┤
│ Cuadros separados: refuerzo / perfiles / fijaciones     │
└─────────────────────────────────────────────────────────┘
```

E-10 puede aprovecharse para la implantación y despiece de la malla, sin crear otra hoja casi vacía.

**Formato del cuadro de aceros**

`MARCA · FIGURA ACOTADA · DIÁMETRO · CANTIDAD · LONGITUD DE CORTE · MASA POR METRO · PESO`

Para tipos repetidos: agregar **barras por pieza × número de piezas**, evitando que una cantidad total se interprete como cantidad de una columneta.

La figura debe distinguir cotas al eje de la barra, dimensiones exteriores del estribo y longitud desarrollada. No se debe obtener la longitud de corte sumando únicamente los tramos rectos si el modelo incluye arcos de doblez.

La implementación puede reutilizar `app/cantidades.py::marcar()` para las marcas, pero debe conservar la geometría de fabricación. Conviene crear en `app/lamina.py` funciones como `dibujar_barra_extraida()` y `dibujar_estribos_por_zonas()`. No reconstruir figuras interpretando cadenas como «L (11,4 · 90° · …)».

**4. Memoria de cálculo**

**Diagnóstico del documento actual**

La memoria tiene contenido útil: identificación, normas, avalúo, matriz de requisitos, cálculo de correas, losa y advertencias. Su principal problema editorial es que **la matriz ocupa aproximadamente las páginas 3–16 y desplaza la explicación del comportamiento estructural**.

No contiene figuras del proyecto, esquemas resistentes ni gráficos de resultados. Tampoco índice, numeración de páginas, encabezado recurrente o identificación profesional completa. Los encabezados de las tablas sí se repiten y, en las páginas inspeccionadas, no observé texto cortado por el límite de la hoja.

Hay además problemas de contenido que deben resolverse antes de mejorar únicamente la diagramación:

| ID | Severidad | Hallazgo y propuesta |
|---|---|---|
| **M-1** | **Crítico** | **Descuento de vanos sobre longitudes que ya los excluyen.** La memoria usa `34,80 × 2,40 − 11,88` en el primer piso. `piezas()` del editor exporta los muros como tramos separados por vanos; `avaluo()` vuelve a restar el área de las aberturas. Reconstruir superficies de mampostería, incluyendo alféizares y franjas sobre vanos, y descontar cada hueco una sola vez. Cambio principal: `app/memoria.py::avaluo()`, coordinado con la geometría de `app/modelo3d.py`. |
| **M-2** | Importante | El avalúo no demuestra por separado el peso de columnetas, vigas, dinteles y culatas. La carga de PlacaFácil se declara «sin vigas». No basta denominar «muerta total» al agregado actual sin aclarar su cobertura. Incorporar inventario de componentes y reconciliación con geometría y cantidades, evitando también duplicidades. `avaluo()` y `_s4()`. |
| **M-3** | Importante | En varios criterios se imprime «valor 0,000, límite 0,000». Eso comunica una comparación sin significado físico. Mostrar la condición realmente comprobada: anillo cerrado, sección, longitud o estado lógico. No reemplazar datos ausentes o indicadores booleanos por números aparentes. `_detalle_chequeos()` y `_s5()`. |
| **M-4** | Importante | Se resumen chequeos satisfactorios mediante un ejemplo y se limitan los desfavorables a doce. Para un revisor falta el desarrollo completo por muro, dirección y nivel. Mantener resumen en el cuerpo y exportar todas las filas al anexo. `_detalle_chequeos()`, `_regla_html()`, `_s5()`. |
| **M-5** | **Crítico** | Cubierta y planos usan perfiles distintos. Además, el viento usa una altura media supuesta de **6,30 m**, mientras el corte rotula una cota máxima global de **6,15 m**. Hay modelos geométricos diferentes. Derivar perfil, apoyos y altura de una misma geometría y explicitar cualquier idealización del cálculo. `_cubierta()`, `_correa()`, `modelo3d._cubierta()`. |
| **M-6** | Importante | En la sección de supuestos aparece «placas prefabricadas → no», aunque la solución usada es PlacaFácil. La matriz deja E3 pendiente, pero el documento no explica claramente esa contradicción de entradas. Normalizar el tipo efectivo, conservar la respuesta original y advertir la incompatibilidad. `memoria()`, `_s_motor()`, `losa_entrepiso()`. |
| **M-7** | Importante | El contrapiso incluye una expresión atribuida a la E.060 dentro de una memoria colombiana, aunque el bloque se presenta como guía ilustrativa. Evitar introducir una norma peruana como respaldo del proyecto CO; identificar la referencia técnica correspondiente o mantener el parámetro como hipótesis sin verificar. `_s_contrapiso()` y su fuente en `motor/contrapiso.py`. |
| **M-8** | Menor | El CSS declara A4, pero el archivo entregado mide **215,9 × 279,4 mm: carta**. El texto de 10 pt del HTML aparece aproximadamente a 9,41 pt en el PDF. Es compatible con un ajuste de impresión. Unificar tamaño de página y exportación a escala 1. `CSS` y nueva función de exportación PDF. |

**Índice propuesto y figuras por capítulo**

La matriz completa debe conservarse, pero como anexo verificable. El cuerpo debe explicar primero qué se modeló, qué se calculó y qué se concluye.

| Capítulo | Contenido | Figura, esquema o tabla |
|---|---|---|
| **Portada y control documental** | Proyecto, ubicación, propietario, responsable, revisión, fecha, estado, huellas del proyecto y motor. Índice con páginas. | Miniatura del proyecto y tabla de revisiones. |
| **1. Objeto, alcance y resultado** | Vivienda nueva de dos pisos; alcance de la app; hallazgos, datos faltantes y diseño profesional pendiente. | Resumen gráfico por componente, con texto y símbolos comprensibles en blanco y negro. |
| **2. Datos y geometría** | Ejes, niveles, espesores, vanos, columnetas, contornos y procedencia de cada dato. Distinguir dimensiones a ejes, caras y áreas. | Plantas y corte general; tabla «confirmado / supuesto / pendiente». |
| **3. Marco normativo y ruta de diseño** | Aplicabilidad del Título E, documentos, versiones, pasajes y límites. Explicar cuándo se requiere otra ruta de diseño. | Diagrama de decisión: Título E aplicable / dato faltante / diseño adicional. |
| **4. Materiales y especificaciones adoptadas** | Concreto por elemento, acero, unidad de mampostería, mortero, malla y perfiles. | Secciones con materiales identificados y cuadro de propiedades/fuentes. |
| **5. Sistema resistente y modelo** | Camino de cargas, continuidad, diafragmas, confinamiento, hipótesis y límites del modelo digital. | Axonometría sencilla con recorrido cubierta → muros → cimentación → suelo. |
| **6. Cargas y combinaciones** | Pesos propios, acabados, uso, cubierta, viento y cargas tributarias; cobertura de cada subtotal. | Despiece de capas, áreas tributarias y barras apiladas de cargas por nivel. |
| **7. Amenaza sísmica y tratamiento del sismo** | Ubicación y parámetros que utiliza la ruta adoptada; relación entre amenaza y verificación empírica. | Cuadro de ubicación y esquema explicativo de direcciones. Espectro únicamente cuando exista análisis aplicable y parámetros suficientes. |
| **8. Verificación empírica del Título E** | Desarrollo de todos los requisitos aplicables, organizado por familias y con conclusión específica. | Figuras y cuadros descritos debajo. |
| **9. Suelo y cimentación** | Investigación disponible, condiciones pendientes, malla, anillos, secciones, profundidad, sobrecimiento y juntas. | Planta de anillos identificados y corte localizado; separar mínimo prescriptivo de capacidad del suelo no comprobada. |
| **10. Entrepiso y diafragma** | Sistema adoptado, paños, luces, cargas, apoyo, conexiones, armado y datos del fabricante. | Planta real de perfiles/viguetas, sección y detalle del apoyo. |
| **11. Cubierta, culatas y correas** | Geometría, acciones, perfil provisional o aprobado, comprobaciones y conexiones pendientes. | Esquema de correa con apoyos; cargas normal/paralela; diagramas de momento, cortante y deformada; levantamiento en apoyos. |
| **12. Detalles y proceso constructivo** | Vaciado, juntas, curado, apuntalamiento, recepción de materiales y controles de obra. | Secuencia constructiva ilustrada y checklist. |
| **13. Conclusiones y acciones del ingeniero** | Hallazgos localizados, decisiones pendientes, alcance efectivamente demostrado y documentación faltante. | Tabla de acciones con responsable y referencia a plano. |
| **Anexos** | Entradas completas, resultados por elemento, matriz de requisitos, pasajes y versiones, fichas, aceros, cantidades y registro de comprobaciones del software. | Tablas completas, numeradas y enlazadas al cuerpo. |

El capítulo 8 debe desarrollar, como mínimo, estos bloques:

1. **Alcance y configuración:** pisos, uso, programa, continuidad y regularidad.
2. **Muros que cuentan:** planta por nivel y dirección, con identificación de incluidos y excluidos y el motivo.
3. **Longitud mínima:** cuatro comparaciones —piso 1 X/Y, piso 2 X/Y— mostrando `Mo`, `Ap`, espesor y unidades.
4. **Distribución y simetría:** longitudes por plano, posición de muros y desarrollo de la expresión utilizada.
5. **Espesor, altura y longitud libre:** tabla por tipo y señalamiento de los casos gobernantes.
6. **Columnetas:** ubicación, separación, sección y partes del refuerzo que la app solo especifica.
7. **Vanos:** porcentaje, separación, alineación y confinamiento alrededor.
8. **Amarres y diafragma:** anillos y bordes, diferenciando geometría comprobada de sección/refuerzo pendiente.
9. **Cubierta, culatas, divisorios y juntas:** requisitos aplicables y derivaciones.

En Colombia el gráfico principal debe llamarse **longitud de muros disponible y requerida**, evitando trasladar sin explicación la denominación peruana de densidad.

**A.1.5: qué falta realmente**

Leí A.1.5 en las páginas PDF 9–10 del [Título A local](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/02_corpus/09_NSR-10_Titulo-A_Requisitos-sismo-resistencia.pdf), incluida la imagen de A-10, y la modificación del primer párrafo de A.1.5.2.1 en la página PDF 8 del [Decreto 945 local](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/02_corpus/10_Decreto-945-2017_modifica-NSR-10.pdf).

**Límite de esta referencia:** A.1.5 no tiene pasaje aprobado localizado y está fuera del alcance de verificación declarado para el Título A en el inventario. Es lectura documental para esta auditoría; no equivale a liberarlo como fuente decisoria de la app.

| Referencia comprobada localmente | Evaluación del documento |
|---|---|
| **A.1.5.3**: descripción de los procedimientos de diseño y cálculo. | Parcial. Hay resultados y algunas ecuaciones, pero falta explicar de forma continua el procedimiento completo y cómo conduce a los elementos dibujados. |
| **A.1.5.3.1**: memoria justificativa y firma del ingeniero que realizó el diseño estructural. | El borrador no identifica ni incorpora esa firma. Es una condición pendiente de la entrega definitiva, no algo que deba simular el generador. |
| **A.1.5.3.1**: sistema estructural y cargas verticales. | El sistema se nombra, pero falta describir su funcionamiento; las cargas requieren las correcciones M-1/M-2. |
| **A.1.5.3.1**: capacidad de disipación, fuerza sísmica, análisis y derivas. | No desarrollados. Debe explicarse su tratamiento conforme a la ruta adoptada; no inventar un análisis convencional para completar casillas. |
| **A.1.5.3.1**: principios del modelo digital y entradas identificadas. | Insuficiente. Hay huella y supuestos, pero falta descripción del modelo, idealizaciones, entradas completas y correspondencia con los resultados. |
| **A.1.5.3.1**: las salidas automáticas no constituyen por sí solas la memoria. | Es la carencia principal: la extensa matriz necesita una memoria explicativa que interprete sus resultados y limitaciones. |
| **A.1.5.2.1, literales a, b y e**: materiales, dimensiones/refuerzo y conexiones/empalmes. | Parcial en planos: faltan especificaciones seleccionadas, despieces y conexiones; existen las contradicciones G-19, G-21 y G-22. |
| **A.1.5.2.1, literales g y h**: cargas vivas/acabados y grupo de uso. | Deben aparecer expresamente en las especificaciones del juego de planos, además de la memoria. |

**No exigiría automáticamente espectro y derivas a toda vivienda acogida correctamente al Título E.** El pasaje aprobado `Decreto-945-2017#A.1.3.11` admite esa ruta alternativa. La memoria debe justificarla y documentar sus comprobaciones; cuando el proyecto requiera análisis adicional, debe incorporarlo el ingeniero con su alcance completo. Fuente: [NOTAS_complementarios.yaml](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/04_reglas/pasajes/NOTAS_complementarios.yaml).

Tampoco atribuyo a A.1.5 una obligación literal de portada, índice ilustrado o cierto tamaño tipográfico: son propuestas editoriales para lograr un documento identificable y revisable.

Respecto al Título E, siguen sin quedar demostrados integralmente:

- El diafragma y las conexiones de la solución PlacaFácil: `NSR10-TituloE#E.5.1.1-E.5.1.3`.
- Las funciones adicionales de las vigas que soportan losa o sirven de dintel: `NSR10-TituloE#E.4.4`.
- La estabilidad y conexión de la cubierta: `NSR10-TituloE#E.5.2`.
- La solución completa del sobrecimiento: `NSR10-TituloE#E.2.2.4`.

**No he utilizado numerales propios del Título D.** Su intervención se menciona porque el pasaje aprobado `NSR10-TituloE#E.4.1.1` remite a él cuando se varía el procedimiento; desarrollar sus requisitos requiere incorporar y verificar ese título.

**Cómo producir el PDF desde `app/memoria.py`**

El módulo actualmente construye HTML en `memoria()`. Propongo conservarlo y añadir una función de exportación que devuelva bytes PDF:

1. **Preparar un único paquete de resultados:** proyecto, geometría, materiales, cargas, verificaciones, cubierta, cantidades y estado de cada resultado. Planos y memoria consumen ese mismo paquete.
2. **Separar el contenido del formato:** sustituir la lista rígida de secciones por capítulos con identificador, texto, figuras, tablas y anexos.
3. **Generar figuras SVG deterministas:** usar la geometría y resultados existentes; no reconstruirlos manualmente ni mediante IA.
4. **Numerar figuras y tablas automáticamente:** identificadores estables, por ejemplo `fig-muros-p1-x`, y rótulos visibles «Figura 8-1».
5. **Fijar carta en toda la cadena**, si se mantiene el formato solicitado, con márgenes suficientes para encabezado y pie.
6. **Exportar con Chromium/Playwright:** `prefer_css_page_size=True`, `scale=1`, `print_background=True` y encabezado/pie con proyecto, revisión, «Borrador» y «Página X de Y». Estas opciones están documentadas en la [API oficial de Playwright](https://playwright.dev/python/docs/api/class-page#page-pdf).
7. **Construir el índice en dos pasadas:** primera exportación para localizar los títulos en las páginas; completar el índice y volver a exportar. Reservar su espacio y comprobar que la paginación se estabilizó.
8. **Verificar el PDF resultante:** tamaño físico, fuentes, tablas completas, referencias, figuras, correspondencia de cantidades y coincidencia de huellas.

Para mañana basta un encabezado fijo y pie paginado; el índice automático puede hacerse después si introduce demasiado riesgo. La matriz extensa debe poder continuar entre páginas, con encabezado repetido, mientras cada figura conserva su título y explicación juntos.

**5. Prioridades para el 5-dic y después**

**Antes de la demo**

| Prioridad | Acción | Criterio de aceptación |
|---|---|---|
| **1** | Unificar la losa de E-10/E-16/E-17/E-18 y memoria. | Un solo sistema efectivo, mismas piezas y separación; alternativas claramente identificadas. |
| **2** | Unificar la cubierta y sus datos geométricos. | Mismo perfil en plano y memoria; altura de viento trazable al modelo o idealización explícita. |
| **3** | Corregir el avalúo de muros. | Cada vano se descuenta una sola vez y se declara qué componentes incluye cada subtotal. Si no se resuelve, retirar esos totales como cálculo confiable y marcarlos pendientes. |
| **4** | Corregir la convención del vano V11. | Planta, detalle y despiece distinguen y reproducen ejes, luz libre y longitud del dintel. |
| **5** | Hacer visibles los refuerzos y conexiones pendientes. | La viga de cierre no aparece implícitamente cubierta por el total de acero. |
| **6** | Mejorar legibilidad y limpiar notas que no aplican. | Prueba A3 al 100 % de una planta, un detalle y el cuadro de aceros; sin notas de viguetas en PlacaFácil. |
| **7** | Corregir totales y añadir resumen inicial a la memoria. | Un total de acero reproducible; primera página con hallazgos, supuestos decisivos y pendientes. |
| **8** | Añadir paginado y tres figuras a la memoria. | Planta con muros que cuentan, comparación disponible/requerido y esquema de correa con apoyos y cargas. |

No intentaría completar precipitadamente todos los despieces para mañana. Priorizaría **coherencia del ejemplo, lectura impresa y exposición honesta de lo pendiente**.

**Después de la demo**

- Completar los alzados acotados y las hojas de barras extraídas.
- Implantar croquis de fabricación y una tabla verificada de masas nominales.
- Resolver los diseños de apoyos, dinteles, cierres y conexiones que hoy se derivan.
- Reorganizar la memoria según el índice propuesto y conservar la matriz completa como anexo.
- Incorporar al corpus el alcance normativo necesario para A.1.5 y, cuando proceda, el Título D.
- Añadir controles automáticos de correspondencia: elemento → plano → detalle → barra → cantidad → memoria.
- Revisar una impresión física completa antes de considerar el conjunto apto para una entrega profesional.