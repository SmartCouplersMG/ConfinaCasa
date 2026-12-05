**(a) La visión está implementada parcialmente, pero encontré cuatro defectos que bloquean la demostración acompañada.** Los cuatro afectan la conservación de los datos; tres pueden producir resultados más favorables.

Revisión de solo lectura: no modifiqué archivos. Para abreviar las referencias:

- **F** = [app/web/index.html](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html).
- **S** = [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py).
- **T** = [app/textos.json](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json).
- **E2E** = [app/probar_e2e.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py).

| Punto de la visión | Estado | Evidencia actual |
|---|---|---|
| 1. Bosquejo → plano mediante IA; alternativa sin clave | **Parcial** | Conector, desactivación explicada, dibujo manual y ejemplos implementados: S:1138, F:535, F:1268. Admite imágenes; falta acreditar la lectura con un modelo real. |
| 2. Nudos compartidos, arrastre, diagonales y cotas | **Sí** | Movimiento compartido y edición implementados: F:203, F:734, F:808. Las diagonales fuera de la tolerancia admitida bloquean el fijado. La conservación de medidas tiene la excepción H2. |
| 3. Puertas y ventanas insertables, editables y deslizables | **Sí** | Inserción sobre muro, desplazamiento restringido, edición contextual y pulsación larga: F:228, F:747, F:759, F:776. El alféizar renombrado ya sobrevive al guardado. |
| 4. Reparación determinista mostrada y aceptada | **Sí**, en los casos probados | Propuesta, aceptación ligada a la revisión y conservación de incertidumbres: F:551, F:578, F:604, F:1223. Superó casos nuevos con juntas pequeñas, edición de otro muro y reparación repetida. |
| 5. Validar, proponer columnetas con sección y ejecutar chequeos | **Parcial** | Flujo conectado: F:844, F:871. Propuesta para CO; PE y viguetas tienen límites visibles. H3 afecta las secciones editadas en la alternativa. |
| 6. Resultados por elemento y gráfico de cada falla | **Parcial** | Tablero y gráficos conectados al resultado. Varias familias siguen únicamente con texto: F:1019, T:101. Las explicaciones examinadas no afirman calcular daños sísmicos. |
| 7. Chat, Three.js y preguntas con «No sé» | **Parcial** | Implementados; chat restringido a pasajes por defecto: S:1110, F:1135. «No sé» ya se conserva al guardar. Falta acreditar modelo real y uso autónomo móvil. |
| 8. Alternativa evaluada antes de afirmar mejora | **Parcial** | Comparación de columnas CO con evaluación y control de la base: F:882, S:1047. No cubre una alternativa geométrica general. H3 permite evaluar medidas diferentes de las escritas. |

**(b) Sí hay caminos que producen resultados más favorables.**

Los encontré en la transformación de los datos del front antes de llegar al motor:

| Camino | Antes | Después |
|---|---|---|
| Abrir → exportar un área válida expresada como cadena | `fuera_de_alcance`; regla `no_aplica` | Desaparece el área; global `con_hallazgos`, regla `cumple_requisito` — H1. |
| Abrir → editar solamente altura | Espesor conservado: `co_espesor_altura = hallazgo` | Espesor redondeado involuntariamente: `cumple_requisito` — H2. |
| Editar sección en tabla de alternativas → evaluar | Sección escrita: `co_seccion_columnas = hallazgo` | Sección redondeada enviada: `cumple_requisito` — H3. |
| Abrir archivos con determinados campos inválidos → exportar | Servidor rechaza con **422** | Front elimina o sustituye el dato; servidor acepta con **200** — H4. |

Esto no significa que aparezca un dictamen global de vivienda segura. Sí desaparecen restricciones o hallazgos que debían permanecer.

En los caminos examinados, `/api/evaluar` y `/api/alternativa` reflejan lo que calcula el motor sobre **la entrada que reciben**. El problema es que esa entrada puede haber cambiado silenciosamente. Los controles de confirmación y de cambios posteriores al fijado siguen funcionando; la alternativa PE ahora devuelve 422. No reproduje otra mejora indebida independiente en chat, 3D o «Ver por qué». Esta conclusión sobre el chat corresponde a su configuración predeterminada, sin prosa libre.

**(c) Es utilizable para una demostración guiada, una vez corregidos los bloqueos; no está acreditado para uso autónomo de un propietario en celular.**

Hay pulsación larga, formularios y adaptación a 375 px. Sin embargo, los nudos siguen siendo pequeños y el plano carece de zoom y desplazamiento táctil. El acompañamiento está expresamente indicado en T:106.

Comprobé lo ocurrido con el aviso truncado del resumen: `.chip` permite ajustarse al ancho disponible en **F:55**, y **E2E:637** incorpora la comprobación de que el aviso largo no ensanche la página. Revisé también la evidencia móvil guardada. No ejecuté nuevamente el E2E, porque escribe archivos, ni hice una prueba con una persona en un teléfono real.

**(d) Hallazgos actuales, ordenados por gravedad**

**H1. ALTO — BLOQUEA: abrir elimina un área válida y puede retirar la exclusión por alcance.**

- **Ubicación:** [F:456](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:456), F:414; [motor/proyecto.py:159](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/proyecto.py:159).
- **Reproducción:** sobre `proyecto.ejemplo()`, establecer `area_construida_conjunto_m2: "2500"`. El validador admite esa representación numérica. Fijar y evaluar directamente devuelve `fuera_de_alcance`, con regla `no_aplica`. Ejecutar las funciones reales `importar()` y `exportar()` elimina el campo, sin pendiente específico; fijar y evaluar ese resultado devuelve `con_hallazgos`, con regla `cumple_requisito`.
- **Causa:** el importador conserva el área solamente si JavaScript la considera `number`, aunque el contrato del motor admite cadenas numéricas.
- **Cambio propuesto:** conservar el valor original o convertirlo mediante una validación compatible con el motor, sin perder su significado. Añadir pruebas de ida y vuelta con representaciones numéricas admitidas y valores fuera del alcance.

**H2. ALTO — BLOQUEA: cambiar la altura redondea también un espesor que el usuario no editó.**

- **Ubicación:** [F:382](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:382), F:340, F:395, F:400, F:441.
- **Reproducción:** ejemplo CO sin diafragma, con `t = 0.1096 m` y altura `2.4 m`. Abrir y cambiar solamente la altura a `2.45 m`. Exportar produce `t = 0.11 m`, sin pendiente. Evalué ambas entradas: con la altura nueva y el espesor original, `co_espesor_altura` da `hallazgo`; con la exportación del front da `cumple_requisito`.
- **Causa:** altura y espesor comparten una firma de conservación. Cambiar cualquiera reconstruye ambos, aplicando redondeo al espesor.
- **Cambio propuesto:** conservar cada campo independientemente; modificar la altura no debe reconstruir el espesor. Probar cambios aislados por campo y por piso con medidas próximas a un umbral.

**H3. ALTO — BLOQUEA: la tabla de alternativas todavía redondea las secciones escritas.**

- **Ubicación:** [F:1253](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1253), F:843, F:882.
- **Reproducción:** en una columna de la alternativa, introducir **14,96 cm × 13,36 cm**. Ejecuté el manejador real de cambios: guarda y envía **0,150 × 0,134 m**, en lugar de **0,1496 × 0,1336 m**. Sobre la misma base fijada, `/api/alternativa` devuelve `co_seccion_columnas = hallazgo` con las medidas escritas y `cumple_requisito` con las que envía el front.
- **Causa:** esta ruta mantiene `r3(v / 100)`, aunque el formulario contextual fue corregido.
- **Cambio propuesto:** aplicar la conservación de precisión a todos los formularios de secciones, incluida la alternativa. Mostrar y enviar la misma medida; probar el resultado del motor para ambos lados del umbral.

**H4. ALTO — BLOQUEA: abrir normaliza o elimina campos generales inválidos y convierte rechazos en proyectos aceptados.**

- **Ubicación:** [F:396](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:396), F:445, F:449, F:455, F:457, F:491.
- **Reproducción:** probé variantes independientes del ejemplo. Todas devolvían **422** antes de importar y **200** después de importar/exportar, sin un pendiente que identificara la transformación:

| Entrada | Transformación |
|---|---|
| `version: 2` | Se convierte en `version: 1`. |
| `declaraciones: []` | Desaparece. |
| `tipo_cubierta: "pesada_no_admitida"` | Desaparece. |
| `cimentacion: "no_se"` | Desaparece. |
| `viviendas_programa: "5"` | Desaparece. |
| `supuestos: [42, "Conservar"]` | Queda solamente `["Conservar"]`. |
| PE: `perfil_suelo: "roca"` | Desaparece. |

- **Cambio propuesto:** validar el proyecto original antes de convertirlo al editor. Rechazar explícitamente versiones o formas incompatibles, o conservarlas para que sigan bloqueando. No eliminar datos inválidos para obtener una entrada aceptable. Extender las pruebas de campos no admitidos más allá de muros, vanos y columnas.

**H5. MEDIO — LÍMITE VISIBLE: no todos los hallazgos tienen explicación gráfica.**

- **Ubicación:** [T:101](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json:101), F:1019, S:549.
- **Comprobación:** el catálogo y la construcción de explicaciones mantienen familias sin localización gráfica, entre ellas cimentación, losa y espesores. Está declarado en pantalla y README.
- **Cambio propuesto:** mantener esa declaración. Para ampliar la cobertura, el motor debe devolver ubicaciones estructuradas por hallazgo. No bloquea una demostración acompañada.

**H6. MEDIO — LÍMITE VISIBLE: no hay evidencia de autonomía en teléfono real.**

- **Ubicación:** [T:106](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json:106), E2E:71, E2E:76, F:33.
- **Comprobación:** la evidencia corresponde a navegador estrecho e interacción simulada. Permanecen las limitaciones de selección de nudos y navegación del plano.
- **Cambio propuesto:** mantener la indicación de acompañamiento. Antes de ofrecer uso autónomo, probar selección, edición con teclado móvil, recuperación de errores y comprensión de resultados con una persona no técnica.

Además de los fallos, comprobé estos casos nuevos que **sí conservaron los datos**: dos pisos con espesores distintos; alturas distintas manteniendo el mismo rechazo; vanos y columnas con muchos decimales; identificadores renombrados; campos desconocidos en geometría manteniendo 422; vacíos de diafragma; cimentación ciclópea; cargas y losa PE; guardado y reapertura; reparación repetida y reparación después de editar otro muro.

Las verificaciones ejecutadas dieron:

| Verificación | Resultado |
|---|---|
| `app/pruebas_servidor.py` | **18/18** |
| `motor/correr_pruebas.py` | **24/24** |
| `motor/puerta.py` | **2/6 reglas**, **28/28 métodos**; código **1** por cuatro borradores. Las dos reglas aprobadas pasan. |
| Auditor de notas | **11 notas, 0 problemas** |
| Validación del set | **Estructura y referencias OK; top3 40/46, top5 44/46** |

Usé ejecución sin generación de bytecode. Las reproducciones adicionales ejecutaron JavaScript real en memoria y peticiones locales con `TestClient`. No ejecuté reconstrucción del índice, generación del grafo ni E2E con escritura de evidencia.

**(e) Estado de cada hallazgo de las rondas 1–5**

“Corregido” se refiere al defecto concreto de aquella ronda. Los nuevos H1–H4 muestran que la garantía general de conservación todavía no se sostiene.

| Ronda / hallazgo | Estado | Evidencia actual |
|---|---|---|
| **1.1** Tramo divisorio convertido en portante | **Corregido** | Conservación por muro en F:385–400 y tratamiento de funciones distintas en F:478. |
| **1.2** Reparación elimina «sin cota» | **Corregido** | Duplicados y uniones conservan la incertidumbre: F:578–581, F:604–606. |
| **1.3** Declaraciones fuera de la lista principal | **Corregido** | Incorporación en S:457–463; prueba de servidor correspondiente pasa. |
| **1.4** Simetría con contorno supuesto sin advertencia suficiente | **Corregido en presentación** | S:465–473 y F:1022 muestran los resultados condicionados. El motor todavía calcula con el rectángulo supuesto; no se presenta como confirmado. |
| **1.5** Lectura tardía sustituye el plano | **Corregido** | F:537–540 compara objeto y revisión; ofrece cargar o descartar. |
| **1.6** Reparación deshace respuestas posteriores | **Corregido** | F:1223 comprueba la revisión. Reproducción nueva: una altura posterior de 2,7 m permanece y la propuesta se recalcula. |
| **1.7** Explicación PE habla de longitud | **Corregido** | S:515 distingue `densidad`; pruebas de servidor pasan. |
| **1.8** Gráficos incompletos | **No corregido; LÍMITE VISIBLE** | H5; T:101 y F:1019. |
| **1.9** Dimensiones supuestas sólidas en 3D | **Corregido mediante rotulación** | F:1202–1203 declara la representación ilustrativa. No acredita esas dimensiones. |
| **1.10** Autonomía móvil sin demostrar | **No corregido; LÍMITE VISIBLE** | H6; T:106. |
| **2.1** Importar cambia espesores entre pisos | **Corregido para aquel caso** | F:399–400 conserva niveles originales; prueba nueva con espesores distintos pasa. H2 corresponde a editar después la altura. |
| **2.2** Importar sustituye declaración de alcance | **Corregido** | F:449 y F:409–411 conservan la declaración; comprobado con respuesta negativa. |
| **2.3** Desaparecen vacíos de losa | **Corregido** | F:402 y conservación del diafragma importado; ida y vuelta nueva mantiene los vacíos. |
| **2.4** Duplicados dependen del orden para función/confirmación | **Corregido** | F:578–581 conserva función e incertidumbre al decidir la reparación. |
| **2.5** Cobertura gráfica parcial | **No corregido; LÍMITE VISIBLE** | H5. |
| **2.6** Autonomía móvil sin demostrar | **No corregido; LÍMITE VISIBLE** | H6. |
| **3.1** Se pierde cimentación ciclópea | **Corregido** | F:452–454 y F:412; prueba nueva conserva objeto y resultados. |
| **3.2** Se descartan vanos desviados | **Corregido** | Conservación original en F:399 y mapeo de vanos. Probé un desvío de 0,01023456 m: permanece. |
| **3.3** `modeloAlt` inexistente | **Corregido** | Función presente en F:842 y utilizada por la vista 3D. Verificación de código; no nueva ejecución gráfica. |
| **3.4** Cobertura gráfica parcial | **No corregido; LÍMITE VISIBLE** | H5. |
| **3.5** Autonomía móvil sin demostrar | **No corregido; LÍMITE VISIBLE** | H6. |
| **4.1** Editar/reparar reconstruye muros ajenos | **Corregido** | F:343 y F:385–400. Juntas pequeñas conservadas al reparar, editar otro muro y reparar nuevamente. |
| **4.2** Columnas no invalidan cargas dependientes | **Corregido** | F:339, F:342 y F:348 vinculan las cargas a la firma de columnas. |
| **4.3** Reparación usa espesor del primer piso | **Corregido** | F:553 obtiene el espesor del piso correspondiente. |
| **4.4** No persiste la anotación de datos quitados | **Corregido** | Guardado F:430 y recuperación F:500–501. |
| **4.5** Cobertura gráfica parcial | **No corregido; LÍMITE VISIBLE** | H5. |
| **4.6** Autonomía móvil sin demostrar | **No corregido; LÍMITE VISIBLE** | H6. |
| **4.7** Límites documentados contradictorios | **Corregido para las contradicciones señaladas** | README:231 contiene la descripción vigente y README:328 separa el historial. Su afirmación general de conservación queda ahora refutada por H1–H4. |
| **5.1** Guardar columna sin tocarla redondea | **Corregido para aquel caso** | F:802 y F:814–816. Ejecuté abrir/guardar sin cambios: conserva 0,1496 × 0,1336 y su origen. H3 está en otro formulario. |
| **5.2** Desaparecen campos desconocidos de columnas | **Corregido** | F:338, F:488–490 y F:642. Ida y vuelta conserva los campos y el 422. H4 afecta campos generales. |
| **5.3** Alternativa PE conserva cargas antiguas | **Corregido** | S:1052 rechaza alternativas PE con 422; prueba de servidor pasa. |
| **5.4** Alféizar perdido con identificador renombrado | **Corregido** | F:428 y F:486. Guardar/reabrir un vano renombrado conserva 0,33 m. |
| **5.5** Se pierde «No sé» | **Corregido** | F:430 y F:498. Guardar/reabrir conserva viviendas, área y contorno como `no_se`. |
| **5.6** Cobertura gráfica parcial | **No corregido; LÍMITE VISIBLE** | H5. |
| **5.7** Autonomía móvil sin demostrar | **No corregido; LÍMITE VISIBLE** | H6. El desborde adicional tiene corrección en F:55 y comprobación en E2E:637. |

No reproduje una regresión de los casos concretos anteriores. Encontré nuevas variantes que las pruebas existentes no cubren y que impiden afirmar que abrir, guardar y editar preservan todos los datos usados por el motor.

VEREDICTO: NO ADECUADO — persisten transformaciones silenciosas de datos que eliminan restricciones o hallazgos y permiten evaluar medidas distintas de las introducidas.