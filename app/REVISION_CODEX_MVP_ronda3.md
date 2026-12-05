**(a) Cobertura de los ocho puntos**

Las cuatro correcciones de la ronda 2 están presentes y pasan las reproducciones revisadas. Encontré **dos problemas altos nuevos de importación** y un fallo en la visualización 3D de alternativas.

| Punto | Estado | Evidencia y alcance |
|---|---|---|
| **1. Bosquejo → plano con IA y alternativa sin clave** | **Parcial** | Conector implementado, lector deshabilitado con explicación y alternativas manuales. Admite imágenes, no PDF; falta prueba con modelo real. [servidor.py:1133](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1133), [index.html:1145](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1145). |
| **2. Nudos compartidos, arrastre, diagonales y cotas** | **Sí** | Están implementados. Arrastre y edición numérica comparten la operación de mover nudos; las diagonales detectadas bloquean el fijado. [index.html:203](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:203), [index.html:519](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:519). |
| **3. Puertas y ventanas insertables, editables y deslizables** | **Sí** | Inserción sobre muro, desplazamiento restringido, editor contextual, pulsación larga y botón «Editar medidas». La fiabilidad táctil real sigue pendiente. [index.html:618](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:618). |
| **4. Reparación determinista presentada para aceptación** | **Sí** | Vista previa y aceptación explícita; conserva `sin_cota` y exige resolver duplicados con funciones contradictorias. La propuesta caducada se recalcula. [index.html:473](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:473), [index.html:1101](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1101). |
| **5. Validación, columnetas con sección y chequeos** | **Parcial** | Flujo conectado y propuestas con sección desde scripts para CO. PE declara que no dispone de propuesta; viguetas pendiente. [index.html:722](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:722), [servidor.py:1028](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1028). |
| **6. Resultados por elemento y explicación gráfica de cada falla** | **Parcial** | Tablero y gráficos sobre la casa, sin atribuirles predicciones físicas. Varias familias siguen solo con texto; está declarado. [index.html:883](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:883), [textos.json:101](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json:101). |
| **7. Chat, Three.js y preguntas con «No sé»** | **Parcial** | Existen los tres. El chat muestra pasajes y resultados deterministas; la prosa del modelo está desactivada por defecto. El 3D de la alternativa falla por una función inexistente. [index.html:1028](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1028), [index.html:1059](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1059). |
| **8. Alternativa evaluada antes de afirmar mejora** | **Parcial** | Funciona para añadir columnas, con revisión, huellas y evaluación separada del proyecto confirmado. Otras modificaciones geométricas requieren edición manual y nueva evaluación. [index.html:760](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:760), [index.html:963](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:963). |

**(b) Sí: todavía pueden desaparecer hallazgos al transformar la entrada**

Reproduje estos cambios con las funciones reales `importar`/`exportar` y los endpoints reales mediante `TestClient`:

| Caso | Proyecto original | Después de importar |
|---|---|---|
| Cimentación con ciclópeo | `co_cimentacion_medidas`: `hallazgo`, **5 faltas**; SC3: `hallazgo` | Chequeo: `cumple_requisito`, **0 faltas**; SC3: `falta_dato` |
| Vano ligeramente desviado | `co_aberturas`: `hallazgo`, **2 faltas** | Desaparece el vano; chequeo: `cumple_requisito`, **0 faltas** |

En ambos casos, tras marcar la revisión general de vanos, **`bloqueos()` devuelve `[]`** y fijar/evaluar responden **200/200**. El global permaneció `con_hallazgos` por otros problemas: **no reproduje una aprobación global**, pero sí la desaparición de incumplimientos concretos.

La firma protege lo enviado al servidor; no detecta información que el importador eliminó antes.

**(c) Celular: utilizable para una demo acompañada; autonomía no acreditada**

Hay adaptación a 375 px, edición numérica, controles visibles y preguntas guiadas. Las capturas muestran, sin embargo, resultados muy extensos y abundante terminología técnica. Sin zoom ni desplazamiento táctil del plano, corregir detalles resulta difícil.

La prueba existente dibuja mediante ratón e inyecta el evento de pulsación larga. Esto acredita parte del funcionamiento, pero no un recorrido autónomo con dedo, teclado y comprensión del resultado. Mantener el acompañamiento como límite declarado es aceptable para esta demo.

**(d) Hallazgos por gravedad**

1. **ALTO — Importar elimina las medidas del ciclópeo y sus incumplimientos. Corregir para el MVP.**

   **Dónde:** [index.html:384](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:384), exportación en [index.html:344](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:344).

   **Comprobación:** añadí a un proyecto válido una cimentación con las cuatro medidas generales y un objeto `ciclopeo` con cinco faltas calculadas por el motor. El importador conserva únicamente las cuatro medidas generales. No advierte que eliminó el objeto: `cimentacion` figura entre los campos conocidos.

   Después desaparecen las cinco faltas y SC3 cambia de hallazgo a dato faltante. El tipo «ciclópeo» permanece en los datos del editor, pero sus medidas ya no llegan al motor.

   **Cambio propuesto:** preservar el objeto completo o rechazar esta importación explicando la incompatibilidad. No convertir un incumplimiento conocido en información ausente. Añadir una regresión que compare también los campos anidados y sus resultados.

2. **ALTO — El importador descarta vanos que el motor admite y después evalúa como si no existieran. Corregir para el MVP.**

   **Dónde:** [index.html:392](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:392), aviso en [index.html:408](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:408); criterio del motor en [chequeos_co.py:39](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/chequeos_co.py:39).

   **Comprobación:** vano de 1,80 m, entre `x=0,60` y `x=2,40`, con `y0=0` y `y1=0,01`. El motor acepta esa desviación y detecta dos faltas de aberturas. El importador lo considera inclinado y lo elimina. Tras importar queda `vanos: []`; el chequeo pasa a favorable.

   **Sí existe un aviso**, pero no queda un vano pendiente ni un bloqueo específico. Marcar la casilla general permite evaluar la lista vacía.

   **Cambio propuesto:** conservar los vanos admitidos por el contrato geométrico o rechazar íntegramente el archivo incompatible. Un vano descartado debe bloquear el fijado hasta resolverse; no puede convertirse en ausencia confirmada de aberturas.

3. **MEDIO — Mostrar la alternativa en 3D produce `ReferenceError`. Corregir o deshabilitar explícitamente esa combinación para el MVP.**

   **Dónde:** [index.html:1059](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1059).

   **Comprobación:** con proyecto vigente, pestaña Mejora, alternativa y capa activas, `tres()` llama a `modeloAlt()`. Esa función no está definida. Ejecuté la función real en Node con las dependencias gráficas simuladas y obtuve:

   ```text
   ReferenceError: modeloAlt is not defined
   ```

   El E2E comprueba el 3D antes de recorrer las alternativas; no prueba esta combinación.

   **Cambio propuesto:** construir el modelo visual con las columnas seleccionadas, conservando intacto el proyecto base, o deshabilitar la vista de alternativa en 3D con mensaje claro. Probar específicamente «Mejora → mostrar capa → 3D».

4. **MEDIO — «Ver por qué» no cubre todas las fallas. Límite declarado, no bloqueante.**

   **Dónde:** [servidor.py:549](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:549), [index.html:897](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:897).

   **Comprobación:** los hallazgos sin datos estructurados de ubicación conservan explicación textual y carecen de gráfico. La pantalla declara la cobertura.

   **Cambio propuesto:** mantener este alcance explícito para la demo. Para ampliarlo, devolver ubicaciones estructuradas desde el motor.

5. **MEDIO — La evidencia móvil no demuestra uso autónomo. Límite declarado, no bloqueante para demo acompañada.**

   **Dónde:** [probar_e2e.py:70](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py:70), [index.html:33](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:33).

   **Comprobación:** ratón para dibujar, pulsación larga inyectada y plano sin navegación táctil; revisión de las capturas existentes a 375 px.

   **Cambio propuesto:** antes de ofrecer autonomía, probar el recorrido completo con una persona no técnica en teléfono real, incluyendo corrección de medidas y explicación del resultado con sus propias palabras.

No modifiqué archivos. Ejecuté `python -B -X utf8 app/pruebas_servidor.py`: **17/17, código 0**, y **11 comprobaciones adicionales de la ronda 2**, todas satisfactorias. Las reproducciones nuevas fueron en memoria. No repetí el E2E que sobrescribe evidencias, los generadores del §7, una prueba con modelo real ni una prueba en teléfono físico.

VEREDICTO: NO ADECUADO — la importación todavía elimina datos de ciclópeo y vanos, haciendo desaparecer hallazgos que el motor detecta en el proyecto original