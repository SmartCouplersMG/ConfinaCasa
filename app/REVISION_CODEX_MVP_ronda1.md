**El MVP cubre buena parte de la interacción prevista, pero todavía no es adecuado para entregarlo a un propietario sin acompañamiento.** Encontré un fallo crítico y tres altos: pueden cambiar qué muros cuenta el motor, eliminar una incertidumbre sin confirmarla u ocultar condiciones relevantes del resultado.

No modifiqué archivos. Ejecuté `python -B -X utf8 app/pruebas_servidor.py`: **16/16 grupos de pruebas pasan, código 0**. Además, reproduje casos específicos ejecutando las funciones del front en Node y las del servidor/motor en Python. Revisé las capturas y el registro E2E existentes; **no ejecuté nuevamente E2E ni probé un teléfono real**.

La cobertura de los ocho puntos es:

| Punto de la visión | Estado | Evidencia y alcance |
|---|---|---|
| **1. Bosquejo leído por IA, con alternativa sin clave** | **Parcial** | Existe el recorrido de lectura y la desactivación sin configuración, con dibujo manual y ejemplos. El conector solo se probó con SDK simulado, según [README:213](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/README.md:213). Una lectura tardía puede sustituir trabajo posterior. |
| **2. Editor por nudos, diagonales y cotas** | **Sí** | Hay muros con dos clics, nudos compartidos y arrastrables, edición de cotas y diagonales dibujables. Los bloqueos preceden al fijado: [index.html:702](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:702). No doy por acreditada su comodidad táctil. |
| **3. Puertas y ventanas, edición y desplazamiento** | **Sí** | Implementa inserción, desplazamiento, menú contextual y pulsación larga: [index.html:603](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:603). Las pruebas móviles existentes simulan eventos. |
| **4. Reparación determinista mostrada y aceptada** | **Parcial** | Existe propuesta previa y aceptación. La unión puede perder `sin_cota`; aceptar una propuesta antigua también puede restaurar datos anteriores: [index.html:484](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:484). |
| **5. Validar, proponer columnetas con sección y evaluar** | **Parcial** | El recorrido está conectado. La propuesta de columnas con sección funciona para CO; PE declara que no está disponible: [servidor.py:1012](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1012). Viguetas aparece pendiente. |
| **6. Resultados por elemento y explicación gráfica de cada falla** | **Parcial** | Hay tablero, resaltados y explicaciones gráficas para varias familias. Otros hallazgos carecen de ubicación; algunos requisitos desfavorables desaparecen de la lista principal: [servidor.py:457](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:457). |
| **7. Chat, Three.js y preguntas con “No sé”** | **Parcial** | Los tres componentes existen. El chat con modelo real no está validado y la prosa libre está desactivada. La vista 3D representa algunas dimensiones supuestas como sólidos: [index.html:1031](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1031). |
| **8. Alternativa evaluada antes de afirmar mejora** | **Parcial** | Las alternativas de columnas se evalúan y vinculan a la revisión y huella correctas: [index.html:738](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:738). Otras modificaciones geométricas están declaradas como “Sin conectar”. |

**Sí hay caminos que producen una impresión más favorable o utilizan información no confirmada.** El caso más importante ocurre antes de evaluar: la importación altera la función estructural de un tramo y el motor recibe otro proyecto. También comprobé pérdida de `sin_cota`, una lista “Hallazgos (0)” pese a existir un requisito desfavorable y una comprobación de simetría cuyo supuesto geométrico no se muestra.

Esto convive con controles acertados: confirmación del servidor, invalidación por cambios del proyecto, comprobación de vigencia de alternativas y bloqueo de diagonales. No encontré en estos recorridos una sustitución arbitraria del estado global por un resultado favorable.

Los hallazgos, ordenados por gravedad, son:

1. **CRÍTICO — Abrir un proyecto puede convertir un tramo divisorio en muro de carga. Corrección necesaria para el MVP.**  
   **Ubicación:** [index.html:391](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:391), especialmente la asignación de `est` en la línea 394. La importación reúne tramos separados por un vano y aplica a todos la función estructural del primero.  
   **Comprobación:** importé y exporté un proyecto válido con un tramo portante y otro divisorio junto a una puerta. La longitud computada en X pasó de **1,0 a 2,0 m**, frente al mismo mínimo calculado de **1,13568 m**. La regla pasó de `no_cumple_requisito` a `cumple_requisito`, sin aviso del cambio de función. El estado global conservó otros hallazgos.  
   **Cambio:** conservar la función por tramo; impedir la fusión de funciones diferentes o rechazar explícitamente esa importación.

2. **ALTO — La reparación puede borrar una cota desconocida. Corrección necesaria para el MVP.**  
   **Ubicación:** [index.html:484](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:484).  
   **Comprobación:** uní dos tramos colineales, el primero con origen `cota` y el segundo `sin_cota`. Antes, el validador exigía confirmar el segundo; después de reparar, no quedó ningún `sin_cota` y desapareció el error. La propuesta solo anunciaba la unión de muros.  
   **Cambio:** conservar la incertidumbre de cualquiera de los tramos y exigir una confirmación específica de la medida. Aceptar una reparación geométrica no acredita una cota.

3. **ALTO — La lista principal omite hallazgos provenientes de declaraciones. Corrección necesaria para el MVP.**  
   **Ubicación:** [servidor.py:457](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:457) y [index.html:876](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:876).  
   **Comprobación:** con la declaración M18 afirmativa obtuve `estado_global: con_hallazgos` y M18 en estado `hallazgo`, pero `hallazgos: []` y `explicaciones: []`. El front generó **“Hallazgos (0)” y “Ninguno en lo revisado”**. El problema permanece accesible dentro del elemento Muros, pero no en esa lista.  
   **Cambio:** incluir los requisitos desfavorables; deduplicar por correspondencia concreta con otros chequeos, sin excluir toda la categoría `requisito`.

4. **ALTO — Rechazar o desconocer el contorno no evita una evaluación de simetría con geometría supuesta. Corrección necesaria para el MVP.**  
   **Ubicación:** [index.html:274](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:274), [flujo.py:354](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/flujo.py:354) y [servidor.py:443](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:443).  
   **Comprobación:** sin diafragmas, el motor calculó simetría con la envolvente de los ejes del primer piso y produjo resultados favorables. Registró esa decisión en `supuestos`, pero la interfaz no la incorporó al motivo visible del requisito ni a los avisos. La pregunta promete que quedará como dato faltante.  
   **Cambio:** devolver dato faltante para el chequeo dependiente del contorno o presentar expresamente un escenario condicionado, separado de lo confirmado.

5. **MEDIO — Una lectura de imagen tardía sustituye el proyecto actual. Corregir antes de habilitar el lector.**  
   **Ubicación:** [index.html:433](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:433).  
   **Comprobación:** diferí la respuesta de lectura, cargué otro ejemplo y cambié su altura; al resolver la respuesta pendiente, sus **17 muros fueron sustituidos por uno**, la altura quedó vacía y el historial se reinició.  
   **Cambio:** asociar la lectura a la sesión y revisión de origen; si cambiaron, ofrecer el resultado por separado. Es un límite tolerable únicamente mientras el lector permanezca deshabilitado.

6. **MEDIO — Aceptar una reparación puede deshacer respuestas posteriores. Corrección necesaria para el MVP.**  
   **Ubicación:** [index.html:489](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:489) y [index.html:1075](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1075).  
   **Comprobación:** generé una propuesta, cambié la altura de **2,4 a 3,0 m** y acepté la reparación. Volvió a **2,4 m** porque se reemplaza el modelo completo por la copia antigua.  
   **Cambio:** invalidar la propuesta al cambiar la revisión o aplicar exclusivamente sus cambios geométricos sobre los datos vigentes.

7. **MEDIO — La explicación peruana describe longitud cuando el resultado es densidad. Corregir para presentar PE en el MVP.**  
   **Ubicación:** [textos.json:7](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json:7) y [servidor.py:499](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:499).  
   **Comprobación:** seguimiento estático del resultado PE hasta la plantilla compartida: explica que compara “metros de muro”, aunque el valor representado es densidad e intervienen espesor y área.  
   **Cambio:** separar las explicaciones por país y representar las magnitudes que realmente calcula cada regla, con sus unidades.

8. **MEDIO — No existe explicación gráfica para cada criterio desfavorable. Límite declarable.**  
   **Ubicación:** [servidor.py:530](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:530) y [index.html:813](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:813).  
   **Comprobación:** código y evidencia existente muestran hallazgos genéricos sin `por_que` o ubicación; el propio README reconoce el caso de cimentación, losa y aberturas.  
   **Cambio:** declarar qué familias tienen explicación gráfica. Para ampliarlas, devolver identificadores y coordenadas estructuradas desde el motor, sin deducir ubicaciones de texto libre.

9. **MEDIO — Algunas dimensiones supuestas aparecen como geometría sólida en 3D. Límite declarable si se rotula claramente.**  
   **Ubicación:** [index.html:1031](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:1031), líneas 1047 y 1055.  
   **Comprobación:** lectura del constructor 3D: emplea altura y espesor de muro por defecto si faltan y un espesor fijo de losa. Confirmar el contorno vuelve sólida la losa aunque no se haya confirmado ese espesor. La leyenda identifica la malla como lo no definido.  
   **Cambio:** señalar también estas dimensiones como ilustrativas; confirmar un contorno no debe presentar toda la pieza como definida.

10. **MEDIO — La evidencia móvil no acredita el uso autónomo previsto. Límite para demo asistida; pendiente para entrega a propietarios.**  
    **Ubicación:** [probar_e2e.py:70](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py:70) y [index.html:568](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:568).  
    **Comprobación:** las capturas a 375 px muestran adaptación, pero resultados extensos y numerosas referencias técnicas. La prueba dibuja con ratón y simula la pulsación táctil; no demuestra arrastre con dedo, convivencia con desplazamiento de página o teclado móvil. Los objetivos de selección de nudos son pequeños.  
    **Cambio:** probar esas tareas en un teléfono real con una persona sin formación técnica; ampliar selección, incorporar zoom/desplazamiento del plano y anteponer acciones concretas a los detalles normativos.

**Sobre la usabilidad:** hay una base aprovechable —preguntas guiadas, “No sé”, ejemplos y separación por elementos—, pero hoy la considero apta para una **demostración acompañada**, no acreditada para uso autónomo. El principal obstáculo no es solo visual: el propietario necesita que reparar, abrir y confirmar preserven exactamente lo que declaró.

Pueden mantenerse como límites visibles la ausencia de propuestas PE, las viguetas pendientes, las alternativas restringidas a columnas, el lector deshabilitado y la cobertura gráfica parcial. Los hallazgos 1–4 requieren corrección: una advertencia general de “verificación incompleta” no compensa cambios silenciosos de datos ni condiciones omitidas.

VEREDICTO: NO ADECUADO — la importación y reparación pueden alterar datos relevantes sin confirmación, y la presentación omite hallazgos y supuestos del motor