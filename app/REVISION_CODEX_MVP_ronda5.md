**(a) Cobertura de la visión**

**Persisten dos fallos altos que bloquean una demostración acompañada:** guardar medidas de una columna puede mejorar indebidamente su chequeo, e importar puede eliminar campos que deberían impedir la evaluación. Las correcciones de geometría de la ronda 4 sí funcionan en los nuevos casos probados.

Referencias abreviadas: **F** = [app/web/index.html](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html), **S** = [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py), **T** = [app/textos.json](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json).

| Punto | Estado | Evidencia actual |
|---|---|---|
| 1. Bosquejo → plano con IA; alternativa sin clave | **Parcial** | Conector y desactivación explicada, dibujo manual y ejemplos: S:1133, F:1251. Falta prueba con modelo real; admite imágenes, no PDF. |
| 2. Nudos compartidos, arrastre, diagonales y cotas | **Sí** | Creación por dos clics, división y movimiento de nudos: F:203, F:210, F:733. Las diagonales fuera de tolerancia bloquean el fijado: F:617. |
| 3. Puertas y ventanas insertables, editables y deslizables | **Sí** | F:228, F:726, F:747, F:770. Hay pulsación larga y edición numérica. La conservación del alféizar al guardar tiene una excepción: H4. |
| 4. Reparación determinista mostrada y aceptada | **Sí** | Propuesta sobre copia, vista previa, aceptación por revisión y deshacer: F:599, F:1203, F:1206. Los casos nuevos de reparación repetida y juntas pequeñas conservaron los datos esperados. |
| 5. Validación, columnetas con sección y chequeos | **Parcial** | Flujo conectado: F:828. Secciones propuestas por scripts para CO; PE sin propuesta y viguetas pendientes, expresamente declarados. H1 afecta la edición de secciones. |
| 6. Resultados por elemento y explicación gráfica de cada falla | **Parcial** | Tablero y gráficos con segmentos del motor: S:486, F:961. Algunas familias tienen únicamente texto; se declara en F:1003. |
| 7. Chat, Three.js y preguntas con «No sé» | **Parcial** | Implementados: F:1118 y siguientes. Chat restringido a pasajes por defecto; modelo real pendiente. Algunas respuestas «No sé» no sobreviven al guardado: H5. |
| 8. Alternativa evaluada antes de afirmar mejora | **Parcial** | Funciona para columnas CO, con revisión, huella y comparación: F:865, S:1047. Otras modificaciones requieren edición manual y nueva evaluación. Hay una excepción en la API para PE: H3. |

No modifiqué archivos. Ejecuté las funciones reales del front en Node, con DOM simulado, y evaluaciones reales mediante `TestClient`. Revisé código, revisiones anteriores y capturas existentes. **No repetí el E2E que escribe evidencias, ni probé un teléfono físico o un modelo real.**

**(b) Caminos más favorables que el motor o con datos no confirmados**

**Sí.** El principal problema sigue estando en la entrada que finalmente recibe el motor, aunque ahora aparece en columnas:

| Caso nuevo ejecutado | Resultado |
|---|---|
| Abrir medidas de columna y guardar sin cambiar campos | Sección `0,1496 × 0,1336 m` → `0,150 × 0,134 m`; `co_seccion_columnas`: **`hallazgo` → `cumple_requisito`**. Sin pendientes ni bloqueos. |
| Importar columnas con `material` y `continuo_cimentacion` | Original: **422**, campos desconocidos. Tras importar/exportar: **200**, campos eliminados sin aviso específico. |
| Solicitar alternativa PE directamente a la API | Añade una columna, pero conserva `cargas.columnas_m2` anterior. Evalúa un candidato con cargas desactualizadas. No está ofrecido por el front PE. |

No reproduje una aprobación global falsa.

En los controles de vigencia comprobados, editar invalidó tanto el resultado como la alternativa; «Ver por qué» no se abrió sobre el proyecto cambiado. El resultado anterior quedó identificado como vencido. El chat marca los mensajes asociados a otra revisión. **No encontré un resultado cacheado presentado como vigente después de terminar una edición en esos recorridos.**

También comprobé resultados favorables para la conservación:

| Prueba nueva | Evidencia |
|---|---|
| Juntas de **15 mm**, editar otro muro y reimportar | Se conservaron `[0; 0,985]` y `[2,015; 3]`; no se rellenaron. |
| Borrar ese muro y volver a dibujarlo | Quedó pendiente la diferencia de tramos; no se normalizó silenciosamente. |
| Vano en el extremo del muro | Original y reimportado: **200/200**, misma regla y mismos chequeos. |
| Colisiones con `M1.1`, `M1.1n` y `M1.1nn` | El regenerado recibió `M1.1nnn`; sin duplicados y estable al reimportar. |
| Identificadores repetidos | Siguieron rechazados: **422/422**. |
| Reparar duplicado, reparar otra vez y deshacer | Primera reparación: un paso; segunda: ninguno; deshacer recuperó el proyecto exportado anterior. |
| Dos pisos con espesores de 12 y 8 cm; editar otro muro | Conservó ambos espesores; servidor: **200**. |
| Alturas distintas por piso | Se conservaron; servidor: **422 antes y después**, porque actualmente no las admite. |
| `regla`, `material` o `continuo_cimentacion` adicionales en **muros** | Se conservaron y mantuvieron el **422**. La eliminación silenciosa encontrada afecta a **columnas**. |
| Cambiar una columna en el editor con cargas importadas | Apareció exactamente el pendiente `["cargas"]`. |

Las verificaciones generales dieron:

- Servidor: **17/17**, código 0.
- Pruebas de reglas: **24/24**, código 0.
- Puerta: **2/6 reglas y 28/28 métodos liberados**, código 1 por cuatro borradores bloqueados; ninguna regla aprobada quedó fuera.
- Notas: **11 notas, 0 problemas**.
- Set: **estructura y referencias OK; top3 40/46, top5 44/46**.

No regeneré índice, grafo ni evidencias, para respetar el trabajo de solo lectura.

**(c) Usabilidad por una persona común en celular**

**La interfaz permite conducir una demo acompañada, pero no acredita uso autónomo.** Los bloqueos de integridad descritos abajo deben corregirse antes de considerarla adecuada.

Hay controles visibles, edición numérica, preguntas guiadas y adaptación a 375 px. Las capturas muestran resultados muy largos y, en Neiva, geometría densa con elementos próximos. Sin zoom ni desplazamiento táctil del plano, seleccionar detalles resulta difícil.

El E2E utiliza ratón para dibujar e inyecta la pulsación larga. Esto no demuestra el recorrido con dedo, teclado móvil y comprensión del resultado por una persona no técnica. Ese límite está declarado y **no bloquea por sí solo** una demo conducida por el ingeniero.

**(d) Hallazgos, ordenados por gravedad**

1. **ALTO — Guardar una columna sin editarla cambia su sección y puede eliminar un hallazgo. BLOQUEA un MVP de demostración acompañada.**

   **Dónde:** [F:790](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:790), [F:800](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:800).

   **Comprobación:** ejecuté `abrePop()` y `popOk()` reales, devolviendo al formulario exactamente los textos que mostró. La lectura del formulario recupera el valor preciso, pero después `r3(g.bx / 100)` y `r3(g.by / 100)` lo redondean igualmente.

   Con una columna de **0,1496 × 0,1336 m**, ambos proyectos fueron admitidos por la API:
   
   - Antes: área **19.986,56 mm²**, `co_seccion_columnas = hallazgo`.
   - Después: **0,150 × 0,134 m**, área **20.100 mm²**, `cumple_requisito`.
   
   `pendientes()` y `bloqueos()` devolvieron listas vacías. También cambió `origen: cota` a `usuario`.

   **Cambio propuesto:** conservar sección y origen cuando no cambian los campos. Si se decide imponer precisión milimétrica, mostrar la normalización y exigir su aceptación antes de aplicarla.

2. **ALTO — Importar elimina campos desconocidos de columnas y convierte una entrada rechazada en evaluable. BLOQUEA un MVP de demostración acompañada.**

   **Dónde:** [F:482](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:482), [F:391](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:391); contrato en [proyecto.py:44](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/proyecto.py:44).

   **Comprobación:** añadí a una columna `material: "madera"` y `continuo_cimentacion: false`. El original recibió **422**, con ambos campos identificados como desconocidos. Importar/exportar los eliminó; después de renovar la revisión de vanos, no hubo pendientes ni bloqueos y fijar/evaluar respondió **200**. La regla principal y los chequeos de columnas dieron resultados favorables.

   **Estos campos no están soportados por el contrato actual:** el fallo consiste en eliminar el motivo del rechazo, no en que el motor los interprete incorrectamente.

   **Cambio propuesto:** comprobar campos admitidos antes de convertir el archivo, o conservar íntegramente las columnas para que el servidor mantenga el rechazo. Mostrar la incompatibilidad concreta; no sanearla silenciosamente.

3. **ALTO — La API de alternativas PE conserva cargas anteriores al añadir columnas. NO BLOQUEA: basta declararlo como límite visible de la demo y mantener esas alternativas fuera del recorrido ofrecido.**

   **Dónde:** [S:1047](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1047), especialmente la copia del candidato y la adición de columnas.

   **Comprobación:** `/api/alternativa` aceptó un proyecto PE firmado y añadió una columna de **0,30 × 0,30 m**, manteniendo `columnas_m2["1"] = 0,135`, aunque las secciones sumaban **0,225 m²**. En Huancayo, el límite devuelto por `pe_global_264` fue **46,969708 kN**; actualizando únicamente el área de columnas pasó a **47,347708 kN**. Ambos quedaron condicionados: no afirmo un cambio de dictamen en este caso.

   La corrección de la ronda 4 protege el **editor**, pero este endpoint construye su candidato por otra vía.

   **Cambio propuesto:** rechazar alternativas PE en el endpoint mientras no estén soportadas, o actualizar/invalidar sus cargas mediante el script correspondiente. El límite debe figurar en **Mejora y en el contrato de la API**; el front ya anuncia que no ofrece propuestas PE.

4. **MEDIO — El alféizar no sobrevive al guardado cuando el vano tiene un identificador renombrado. NO BLOQUEA: basta declararlo como límite visible.**

   **Dónde:** [F:417](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:417), [F:422](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:422), [F:476](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:476).

   **Comprobación:** ventana `VENTANA_SUR_LARGA`, identificador admitido por el motor, con alféizar **1,25 m**. El editor la renombra `V4`, guarda `extra.alfeizar.V4`, pero conserva el identificador original dentro de `proyecto.vanos`. Al reabrir busca el alféizar por el identificador original y vuelve a **0,90 m**.

   No cambia el cálculo estructural actual; sí cambia el dibujo y pierde un dato introducido.

   **Cambio propuesto:** guardar el alféizar con el identificador del vano efectivamente exportado. Mientras tanto, advertirlo junto a **Guardar** y en la **vista 3D al reabrir**.

5. **BAJO — Algunas respuestas «No sé» desaparecen al guardar y reabrir. NO BLOQUEA: basta declararlo como límite visible.**

   **Dónde:** [F:416](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:416), [F:424](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:424).

   **Comprobación:** respondí `no_se` en número de viviendas, área del conjunto y contorno. Tras `guardar()` e `importar()`, las tres respuestas quedaron ausentes. En cambio, `declaraciones.M18 = no_se` se conservó.

   El motor sigue viendo datos faltantes; no se vuelve más favorable, pero las preguntas contestadas vuelven a aparecer como pendientes.

   **Cambio propuesto:** persistir las respuestas que no caben en `proyecto` dentro de `extra`. Hasta corregirlo, indicar junto a **Guardar/Abrir** cuáles deben responderse nuevamente.

6. **MEDIO — La cobertura gráfica sigue sin alcanzar cada criterio desfavorable. NO BLOQUEA: basta declararlo como límite visible.**

   **Dónde:** [S:549](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:549), [F:1003](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1003).

   **Comprobación:** los hallazgos genéricos pueden carecer de `por_que` y de ubicación estructurada. La interfaz conserva su texto y declara las familias que tienen gráfico.

   **Cambio propuesto:** mantener esa declaración sobre **Hallazgos**. Ampliar gráficos cuando el motor entregue ubicaciones estructuradas.

7. **MEDIO — No está acreditado el uso autónomo en teléfono. NO BLOQUEA: basta declararlo como límite visible.**

   **Dónde:** [probar_e2e.py:70](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py:70), [F:33](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:33).

   **Comprobación:** código del E2E y capturas existentes: ratón, pulsación táctil simulada, plano sin zoom y resultados extensos.

   **Cambio propuesto:** conservar el acompañamiento explícito en **Inicio/Fijar**. Antes de ofrecer autonomía, probar selección, medidas, teclado y comprensión con una persona no técnica en un teléfono real.

**(e) Seguimiento de todos los hallazgos de las rondas 1–4**

«Corregido» se refiere al defecto concreto señalado entonces; no certifica todas las variantes de conservación de datos. Indico cuándo la comprobación es de código y cuándo incluye ejecución nueva.

| Hallazgo anterior | Estado | Evidencia en el código actual |
|---|---|---|
| **R1-1:** divisorio convertido en carga | **Corregido** | F:472 registra funciones distintas; F:384 conserva las piezas originales. |
| **R1-2:** unión borraba `sin_cota` | **Corregido** | F:593 y F:595 conservan la incertidumbre y la anuncian en la propuesta. |
| **R1-3:** declaraciones desfavorables omitidas | **Corregido** | S:457 incluye requisitos desfavorables sin otro hallazgo que los represente; prueba del servidor pasa. |
| **R1-4:** contorno supuesto oculto en simetría | **Corregido** | S:467 añade condicionamiento; F:276 y F:1006 lo muestran como no confirmado. El cálculo condicionado permanece. |
| **R1-5:** lectura tardía reemplazaba el plano | **Corregido** | F:526 comprueba identidad y revisión; F:529 conserva la lectura aparte. Verificación de código. |
| **R1-6:** reparación restauraba respuestas antiguas | **Corregido** | F:1207 exige la revisión vigente y recalcula sin aplicar si cambió. |
| **R1-7:** PE explicado como longitud | **Corregido** | S:513 selecciona `densidad`; T contiene explicación propia. Prueba del servidor pasa. |
| **R1-8:** faltaban gráficos | **Límite declarado** | T:`cobertura_grafica`, mostrado en F:1003. |
| **R1-9:** dimensiones supuestas sólidas en 3D | **Límite declarado** | F:1186–1187 identifica geometría y dimensiones ilustrativas, incluido espesor de losa. |
| **R1-10:** evidencia móvil insuficiente | **Límite declarado** | T:`limites`; no hay evidencia nueva de teléfono físico. |
| **R2-1:** espesor de otro piso sustituido | **Corregido** | F:393–394 conserva niveles. Ejecución nueva: 12/8 cm se mantienen después de editar otro muro. |
| **R2-2:** A4 negativo reemplazado | **Corregido** | F:443 conserva declaraciones; F:404 evita deducir A4/T3 en archivos importados. |
| **R2-3:** vacíos de losa eliminados | **Corregido** | F:485–489 conserva la losa como `archivo`; F:396 la exporta completa. |
| **R2-4:** duplicados resueltos según orden | **Corregido** | F:567–570 exige resolver funciones contradictorias y conserva `sin_cota`. |
| **R2-5:** cobertura gráfica parcial | **Límite declarado** | Igual que R1-8; H6 actual. |
| **R2-6:** autonomía móvil no demostrada | **Límite declarado** | Igual que R1-10; H7 actual. |
| **R3-1:** ciclópeo eliminado | **Corregido** | F:447 conserva el objeto completo; F:1211 conserva sus campos al guardar medidas generales. |
| **R3-2:** vano desviado eliminado | **Corregido** | F:459–462 conserva los admitidos y registra la diferencia visual; F:384 exporta el original. Desvíos mayores se rechazan completos. |
| **R3-3:** `modeloAlt()` inexistente | **Corregido** | F:826 define la función; F:1165 y F:1174 la utilizan para dibujar columnas propuestas. |
| **R3-4:** gráficos incompletos | **Límite declarado** | Igual que R1-8; H6 actual. |
| **R3-5:** evidencia móvil insuficiente | **Límite declarado** | Igual que R1-10; H7 actual. |
| **R4-1:** editar/reparar reconstruía otros muros | **Corregido** | F:338 y F:380–387 conservan por muro. Ejecuciones nuevas: juntas de 15 mm, reparación repetida, deshacer y colisiones de IDs satisfactorias. |
| **R4-2:** columnas no invalidaban cargas | **Parcialmente** | F:334–343 corrige el editor; ejecución devuelve `["cargas"]`. S:1055 mantiene la excepción del candidato construido por `/api/alternativa`: H3. |
| **R4-3:** reparación usaba espesor del primer piso | **Corregido** | F:542 obtiene el espesor del nivel conservado; F:548 lo usa en el solape. |
| **R4-4:** registro de exclusiones no persistía | **Corregido** | F:424 escribe `extra.quitados`; F:491–492 lo restaura; F:365 lo muestra. |
| **R4-5:** cobertura gráfica incompleta | **Límite declarado** | H6 actual. |
| **R4-6:** autonomía móvil sin acreditar | **Límite declarado** | H7 actual. |
| **R4-7:** descripciones contradictorias del importador | **Corregido** | T presenta la conservación vigente; README identifica la descripción posterior a ronda 4 y separa los comportamientos sustituidos en «Historial». |

VEREDICTO: NO ADECUADO — guardar medidas puede mejorar un chequeo sin una edición real, e importar columnas elimina campos que deberían mantener el rechazo del archivo