**El MVP ha mejorado, pero todavía quedan cuatro hallazgos altos que impiden considerarlo adecuado.** Están en la importación y reparación: pueden cambiar datos que después el motor evalúa correctamente, pero que ya no representan el proyecto original.

No modifiqué archivos. Ejecuté `python -B -X utf8 app/pruebas_servidor.py`: **17/17 grupos pasan, código 0**. Además, ejecuté reproducciones en memoria con las funciones reales del front en Node y del motor/servidor en Python. Revisé las capturas existentes; **no repetí el E2E que escribe evidencias ni probé un teléfono real**.

Las siete correcciones puntuales de la ronda 1 están presentes y sus reproducciones revisadas pasan. Los problemas siguientes incluyen caminos diferentes que esas pruebas no cubren.

**(a) Cobertura de los ocho puntos**

| Punto | Estado | Evidencia y alcance actual |
|---|---|---|
| **1. Bosquejo → plano con IA y alternativa sin clave** | **Parcial** | Lectura conectada, bloqueo sin configuración y alternativas manuales. La lectura tardía ya se ofrece aparte. Solo admite PNG/JPG/WEBP; **no PDF**, y falta validación con un modelo real. [index.html:436](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:436), [README:252](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/README.md:252). |
| **2. Editor por nudos, diagonales y cotas** | **Sí** | Dos clics, nudos compartidos, arrastre y edición numérica. Las diagonales bloquean el fijado. Mover por cotas y arrastrar usan ahora la misma operación para trasladar columnas coincidentes. [index.html:203](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:203), [index.html:505](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:505). |
| **3. Puertas y ventanas editables y deslizables** | **Sí** | Inserción sobre muro, desplazamiento limitado a él, editor contextual, pulsación larga y botón «Editar medidas». La comodidad táctil sigue sin acreditarse. [index.html:604](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:604). |
| **4. Reparación determinista mostrada y aceptada** | **Parcial** | Existe vista previa y se invalida una propuesta antigua. La unión conserva `sin_cota`, pero la eliminación de duplicados todavía resuelve silenciosamente conflictos de función y procedencia. [index.html:462](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:462). |
| **5. Validación, columnetas con sección y chequeos** | **Parcial** | Validar → fijar → evaluar está conectado. CO propone posiciones y secciones desde scripts; PE declara que no dispone de propuesta. Viguetas está marcado como pendiente. [index.html:708](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:708), [servidor.py:1027](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1027). |
| **6. Resultados por elemento y gráfico de cada falla** | **Parcial** | Tablero y explicaciones sobre segmentos del motor. M18 ya aparece y PE tiene explicación de densidad. Varias familias siguen únicamente con texto, ahora declarado. Las explicaciones revisadas no predicen daños físicos. [servidor.py:486](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:486), [index.html:883](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:883). |
| **7. Chat, Three.js y preguntas con «No sé»** | **Parcial** | Los tres componentes existen. El chat funciona como buscador de pasajes y muestra el resumen determinista; la prosa del modelo está desactivada. El 3D declara ahora sus dimensiones ilustrativas. [index.html:998](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:998), [index.html:1066](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1066). |
| **8. Alternativa evaluada antes de afirmar mejora** | **Parcial** | Funciona para columnas, con control de revisión y huella. Las demás alternativas geométricas siguen «Sin conectar» y requieren editar y fijar nuevamente. [index.html:744](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:744), [index.html:949](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:949). |

**(b) Sí existen caminos que vuelven más favorable el resultado o presentan datos alterados como confirmados.** Reproduje desaparición de faltas de espesor/altura, eliminación de una derivación y pérdida de un vacío de losa. No encontré una sustitución arbitraria del estado global en los recorridos revisados: el problema principal ocurre **antes del cálculo**, al transformar la entrada.

**(c) En celular lo considero utilizable para una demostración acompañada, no acreditado para uso autónomo.** Hay adaptación a 375 px, edición numérica y preguntas guiadas. Persisten la falta de zoom/desplazamiento del plano y pantallas de resultados extensas. La prueba móvil dibuja con ratón y simula la pulsación larga; no demuestra interacción real con dedo y teclado.

**(d) Hallazgos por gravedad**

1. **ALTO — Importar cambia el espesor de un piso y puede eliminar incumplimientos. Corregir para el MVP.**

   **Dónde:** [index.html:371](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:371), exportación en [index.html:332](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:332).

   **Comprobación:** proyecto válido de dos pisos, con espesores de **12 y 8 cm**. Tras importar/exportar quedaron **12 y 12 cm**. El motor original produjo dos faltas de espesor/altura del segundo piso; con la entrada transformada, `co_espesor_altura` pasó de `hallazgo` a `cumple_requisito`. Ambos proyectos pasaron la validación. El global conservó otros hallazgos.

   Hay un aviso de que se tomó el piso 1, pero la sustitución ya está hecha y no exige resolver específicamente esa diferencia.

   **Cambio:** conservar espesores por piso o rechazar la importación incompatible. Usar un único espesor es un límite aceptable; convertir automáticamente otro proyecto a ese límite no lo es.

2. **ALTO — Importar reemplaza una declaración de alcance que exigía derivación. Corregir para el MVP.**

   **Dónde:** [index.html:367](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:367), línea 377 y [index.html:341](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:341).

   **Comprobación:** un proyecto válido con `uso: vivienda` y `A4: no` se importa como «Sí, solo vivienda»; se borra A4 y después se exporta como `A4: si`. Mediante `/api/fijar` y `/api/evaluar`, ambos con respuesta **200**, comprobé que A4 cambia de **`deriva` a `declarado`**, desapareciendo su motivo.

   `uso: vivienda` no contiene toda la información sobre vivienda unifamiliar que pregunta A4.

   **Cambio:** preservar la declaración y mostrar cualquier contradicción para resolverla. No deducir una respuesta afirmativa de un campo menos específico.

3. **ALTO — Los vacíos de losa desaparecen al importar, conservando el contorno como confirmado. Corregir para el MVP.**

   **Dónde:** [index.html:405](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:405), [index.html:336](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:336).

   **Comprobación:** importé un diafragma rectangular válido con un vacío interior de **1 m²**. `contOK()` devolvió `true`; al exportar desapareció `vacios`, sin aviso específico. El motor recibió un área neta de **9,7344 m²**, frente a **8,7344 m²** en el original.

   Esto no demuestra por sí solo una mejora de la regla principal —que usa área bruta—, pero sí una geometría alterada presentada como confirmada. Además, comprobar únicamente que hay cuatro vértices no demuestra que el contorno sea rectangular.

   **Cambio:** aceptar solo rectángulos verificados sin vacíos, o conservar la geometría completa. Ante incompatibilidad, rechazar o dejar el contorno pendiente; nunca eliminar los huecos silenciosamente.

4. **ALTO — Reparar duplicados decide función estructural y confirmación según el orden de los muros. Corregir para el MVP.**

   **Dónde:** [index.html:462](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:462).

   **Comprobación:** dos muros coincidentes: uno de carga con `cota`, otro divisorio con `sin_cota`. La reparación conservó **carga/cota**; invirtiendo su orden conservó **divisorio/sin_cota**. La propuesta solo anuncia qué identificador elimina, sin explicar el conflicto. En el primer orden desaparece la medida pendiente.

   La corrección anterior cubre la **unión de tramos**, pero no esta rama de eliminación.

   **Cambio:** detectar conflictos de función y procedencia antes de deduplicar. Exigir elegir la función y conservar la incertidumbre hasta confirmar la medida.

5. **MEDIO — La cobertura gráfica sigue siendo parcial. Límite declarado, no bloqueante para una demo acotada.**

   **Dónde:** [servidor.py:549](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:549), [index.html:820](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:820).

   **Comprobación:** el código conserva hallazgos genéricos sin `por_que`; la pantalla declara las familias con dibujo y explica cuándo falta ubicación. No satisface literalmente «cada criterio que falla», pero ya no oculta esa limitación.

   **Cambio:** mantener el alcance explícito. Para ampliarlo, devolver ubicaciones estructuradas desde el motor.

6. **MEDIO — La prueba móvil no acredita autonomía del propietario. Límite declarado para la demo.**

   **Dónde:** [probar_e2e.py:70](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py:70), [index.html:593](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:593).

   **Comprobación:** dibujo mediante `pg.mouse.click`, pulsación larga mediante evento inyectado, ausencia de zoom y resultados extensos en las capturas existentes. La propia interfaz recomienda acompañamiento.

   **Cambio:** antes de ofrecer uso autónomo, probar dibujo, corrección numérica, desplazamiento, teclado y comprensión del resultado con una persona no técnica en teléfono real.

Los límites del lector sin modelo real, PDF no admitido, propuestas solo para CO, alternativas solo de columnas, viguetas pendientes y dimensiones ilustrativas del 3D pueden mantenerse explícitos. **No hace falta ampliar todo ese alcance para cerrar el MVP:** los cuatro altos pueden abordarse conservando los datos o rechazando claramente las entradas que el editor todavía no representa.

VEREDICTO: NO ADECUADO — la importación y la reparación todavía alteran datos relevantes y pueden eliminar hallazgos, derivaciones o incertidumbres sin resolverlos explícitamente