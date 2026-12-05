**La v2 mejora sustancialmente la v1, pero todavía no la conectaría al motor para uso de propietarios.** Reproduje un camino que muestra una mejora evaluada para una alternativa distinta de la que el usuario está aceptando.

No modifiqué archivos ni ejecuté `generar_muestra.py` o `probar_v2.py`. Hubo cambios externos durante la revisión: comprobé también la actualización que elimina el cálculo duplicado de secciones. Los hallazgos siguientes consideran esa corrección.

1. **CRÍTICO — Una respuesta atrasada valida visualmente otra alternativa.**  
   **Dónde:** [prototipo_v2.html:565](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:565), manejador de edición en línea 801.  
   **Problema y comprobación:** inicié la evaluación y cambié una columna de 17 × 12 a 8 × 8 cm mientras esperaba. La respuesta anterior terminó en `estado="ok"`, mostró «Resuelve (2)» y habilitó aceptar. La clave del resultado difería de la alternativa actual. Python, con 8 × 8 cm, devuelve **hallazgo en K4**.  
   **Cambio:** revisión propia para la alternativa, huellas de base y candidato, identificador de petición y comprobación nuevamente al aceptar.

2. **CRÍTICO — Las diagonales desaparecen de la evaluación; el límite de seguridad solo existe en el generador.**  
   **Dónde:** [prototipo_v2.html:290](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:290), `generar_muestra.py:138`, `motor/proyecto.py:531`.  
   **Problema y comprobación:** el exportador omite el muro y sus vanos y deja una descripción en `supuestos`; `a_entrada()` excluye esos supuestos. En memoria, un proyecto PE con esa declaración obtuvo `sin_hallazgos_en_lo_revisado`. Además, el generador cambia el global **después** de generar el informe; el chat vuelve a consultar el resultado original.  
   **Cambio:** para el evento, bloquear la evaluación con diagonales. Admitirlas después exige geometría estructurada y un estado de incompletitud común a pantalla, informe, propuestas y chat.

3. **ALTO — El contorno confirmado no coincide exactamente con el exportado y cambia automáticamente.**  
   **Dónde:** [prototipo_v2.html:252](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:252), líneas 302–306.  
   **Problema y comprobación:** la pregunta muestra 6 × 8 m; el JSON contiene un contorno de **6,12 × 8,12 m**. El entrepiso usa la envolvente de ambos pisos. Al mover un nudo se recalcula el contorno y permanece `contorno="si"`. El plano no lo dibuja para revisarlo.  
   **Cambio:** mostrar contorno, dimensiones exteriores y área por nivel; confirmar esa geometría concreta e invalidar su confirmación cuando cambie.

4. **ALTO — Borrar vanos conserva la declaración «están todos».**  
   **Dónde:** [prototipo_v2.html:547](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:547), también `cambia()` y copia de piso.  
   **Problema y comprobación:** borré una puerta mediante `borraSel()` y `vanosRev` siguió en `true`. El usuario puede volver a fijar sin revisar nuevamente el inventario; quitar un vano puede mejorar el resultado. Copiar paredes al segundo piso tampoco obliga a revisar sus vanos.  
   **Cambio:** invalidar la revisión de vanos al crear, borrar, copiar o reparar geometría que altere su inventario o ubicación.

5. **ALTO — Las explicaciones antiguas se dibujan sobre la casa modificada.**  
   **Dónde:** [prototipo_v2.html:604](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:604), líneas 704 y 787–788.  
   **Problema y comprobación:** el resultado vencido se atenúa, pero sus botones continúan activos. «Ver por qué» usa cifras de `UI.res` y dibuja el modelo actual `E`; el modal no identifica esa mezcla.  
   **Cambio:** deshabilitar acciones de resultados vencidos o mostrar exclusivamente una copia inmutable del proyecto evaluado, identificada como versión anterior.

6. **ALTO — Desaparecer de la lista de hallazgos equivale incorrectamente a «Resuelve».**  
   **Dónde:** [generar_muestra.py:300](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/generar_muestra.py:300).  
   **Problema y comprobación:** el comparador usa títulos como claves y considera resuelto todo título ausente después. Al generalizar las alternativas, un chequeo que pase a «sin datos» también desaparecería. Asimismo, todo hallazgo nuevo recibe la explicación fija «antes faltaban columnas».  
   **Cambio:** comparar requisito, ámbito y elementos mediante identificadores estables; distinguir **resuelto, persiste, empeora, nuevo y ya no evaluable**. Resolver exige un resultado favorable explícito y comparable.

7. **ALTO — Dos respuestas de cimentación diferentes producen exactamente el mismo proyecto.**  
   **Dónde:** [prototipo_v2.html:311](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:311).  
   **Problema y comprobación:** con las mismas cuatro medidas, «vigas corridas» y «zapatas aisladas» exportan JSON idéntico: ambas solo declaran `ciclopeo="no_aplica"`. El motor recibe medidas de una viga sin conservar la tipología elegida.  
   **Cambio:** conservar el tipo de cimentación y pedir las medidas del elemento correspondiente. Si esa tipología no está soportada, mostrarlo y derivar.

8. **ALTO — Se confunden causas distintas bajo «sin muro debajo» o «falta columna».**  
   **Dónde:** [generar_muestra.py:181](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/generar_muestra.py:181), líneas 225–229.  
   **Problema y comprobación:** cualquier hallazgo de continuidad se transforma en «sin apoyo». Sin embargo, `co_continuidad_E13411(4, 1.5)` falla por reducción de longitud, aunque exista muro debajo. En la captura de columnas faltantes, los círculos rodean columnas azules existentes que el motor excluye por falta de apoyo inferior.  
   **Cambio:** devolver códigos separados: ausencia geométrica, confinamiento no acreditado, reducción de longitud y columna superior sin continuidad. Cada uno necesita una explicación y acción distintas.

9. **ALTO — El verde no representa fielmente los muros que entraron al cálculo.**  
   **Dónde:** [prototipo_v2.html:680](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:680), líneas 686–687; `generar_muestra.py:142`.  
   **Problema y comprobación:** simetría y mismo plano colorean todos los muros de esa dirección, sin aplicar el filtro del motor. En el ejemplo, el motor suma **7,00 m** en X del segundo piso, mientras las paredes dibujadas de esa dirección suman **15,90 m**. En longitud, convertir tramos a un único ID de pared también puede colorear partes excluidas.  
   **Cambio:** enviar los segmentos exactos incluidos y excluidos, con motivo; pintarlos directamente.

10. **ALTO — Las animaciones atribuyen comportamientos físicos que estos chequeos no calculan.**  
    **Dónde:** [generar_muestra.py:38](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/generar_muestra.py:38), `prototipo_v2.html:682`.  
    **Problema y comprobación:** contrasté las imágenes aprobadas de E.3.6.3, E.3.6.6 y E.1.3.4.1.1. El centro ponderado por longitudes no es un centro de rigidez calculado ni un pivote demostrado; «ese lado se queda quieto» y «la losa […] se fisura» exceden el resultado. La advertencia de animación ilustrativa no corrige esas afirmaciones.  
    **Cambio:** animar la comparación geométrica y explicar su propósito. Sustituir predicciones por límites: «esta revisión no demuestra cómo se transferirán esas cargas». Presentar las modificaciones como alternativas por evaluar.

11. **ALTO — Las expresiones regulares y la agrupación pueden asociar cifras al tramo equivocado.**  
    **Dónde:** [generar_muestra.py:169](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/generar_muestra.py:169), líneas 230–235.  
    **Problema y comprobación:** se extraen coordenadas y centros de textos redondeados mediante regex. Separación guarda el mayor valor entre todos los casos, pero escoge el piso del primer segmento; la animación usa también el primer segmento. En otra vivienda, cifra, piso y tramo pueden diferir.  
    **Cambio:** resultados estructurados por ocurrencia: valor, límite, unidad, piso, coordenadas, elementos y pasajes. Si no hay ubicación fiable, conservar el hallazgo sin animación.

12. **ALTO — El recorrido no permite completar entradas que el motor ya necesita.**  
    **Dónde:** [prototipo_v2.html:240](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:240), `PROPUESTA_V2.md:55`.  
    **Problema y comprobación:** las columnas solo entran mediante propuestas CO; en PE no se pueden crear ni importar. Por eso el ejemplo PE sigue mostrando densidad cero aun con suelo informado. Tampoco hay captura de viviendas/área del programa, paños, vigas o datos de losa: responder todas las tarjetas no completa esos chequeos.  
    **Cambio:** permitir columnas confirmadas también en PE y distinguir «preguntas contestadas» de «información suficiente». Para la demo, delimitar explícitamente los chequeos que podrán ejecutarse.

13. **MEDIO — El adaptador todavía no cubre todos los estados actuales.**  
    **Dónde:** [generar_muestra.py:81](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/generar_muestra.py:81), línea 249.  
    **Problema y comprobación:** faltan `no_evaluable` y `condicionado` en el orden y las etiquetas. La función de semáforo aislada devuelve gris para ambos; `ORDEN.index("condicionado")` falla. El motor PE ya produce resultados condicionados.  
    **Cambio:** catálogo exhaustivo compartido con Python; estados desconocidos o indeterminados nunca deben heredar una etiqueta favorable. Probar todas las variantes del contrato.

14. **MEDIO — La evidencia móvil demuestra disposición, no dibujo fiable con el dedo.**  
    **Dónde:** [probar_v2.py:243](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/probar_v2.py:243), `prototipo_v2.html:461`.  
    **Problema y comprobación:** la pulsación larga se prueba inyectando `pointerdown`; el dibujo y arrastre anteriores usan ratón. No hay zoom y el lienzo bloquea gestos de desplazamiento. Con el ejemplo a unos 315 px, la atracción a nudos ronda **39 cm del modelo**, frente a una grilla anunciada de 5 cm.  
    **Cambio:** seleccionar con un toque y editar mediante el botón visible; cotas numéricas como vía principal. Añadir cancelar dibujo accesible y probar un recorrido completo en teléfono real.

15. **MEDIO — Editar medidas y arrastrar no conservan las mismas conexiones.**  
    **Dónde:** [prototipo_v2.html:473](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:473), líneas 542–543.  
    **Problema y comprobación:** arrastrar un nudo lleva consigo la columna coincidente; editar longitud, ángulo o coordenadas mueve el nudo y deja esa columna atrás. La misma intención del usuario produce modelos distintos.  
    **Cambio:** una operación común para mover nudos y sus relaciones, con vista previa de columnas, vanos y paredes afectados.

16. **MEDIO — La interfaz pierde la precisión de las nuevas secciones del motor.**  
    **Dónde:** [prototipo_v2.html:528](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:528), líneas 639 y 645.  
    **Problema y comprobación:** el motor redondea a 5 mm, pero los campos muestran centímetros enteros. `15,5 cm` aparece como `16`; guardar el editor puede cambiar la dimensión sin que el usuario la haya modificado deliberadamente.  
    **Cambio:** mostrar al menos un decimal en centímetros y conservar el valor exacto recibido. El cálculo duplicado de secciones ya está corregido en la última versión.

17. **MEDIO — El 3D completa elementos desconocidos y puede parecer una solución constructiva.**  
    **Dónde:** [prototipo_v2.html:744](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/prototipo_v2.html:744), líneas 752–760.  
    **Problema y comprobación:** dibuja losa rectangular aunque el contorno sea «No» o «No sé», vigas sobre los muros y cimentación continua. Usa espesores ilustrativos; la advertencia no menciona todos, especialmente la losa.  
    **Cambio:** ocultar lo desconocido o representarlo con una capa diferenciada y etiqueta local «sin definir». La vista de la casa confirmada debe distinguirse de los esquemas explicativos.

18. **ALTO — El contrato API describe rutas, pero todavía no asegura un recorrido completo.**  
    **Dónde:** [PROPUESTA_V2.md:168](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/PROPUESTA_V2.md:168), `motor/asistente.py:381`.  
    **Problema y comprobación:** no encontré implementación FastAPI. Faltan el importador al editor, el formato de cambios de alternativas, la evaluación de escenarios sin atribuirles confirmación humana y la orquestación de herramientas del chat. `responder()` busca y verifica texto; no ejecuta automáticamente las herramientas anunciadas.  
    **Cambio:** cerrar primero esquemas de petición/respuesta con país, versión de esquema, revisión, huella completa y versión del motor; añadir huellas de base/candidato para alternativas. Mantener un documento del editor que conserve lo que `proyecto` no admite y generar pantalla, informe y chat desde una misma evaluación.

La evidencia ejecutada fue:

- Los **seis JSON** de `evidencia/`: `0 errores, 0 avisos`.
- `motor/correr_pruebas.py`: **24/24 coinciden**.
- `motor/puerta.py`: **2/6 reglas y 28/28 métodos liberados**; código 1 por cuatro reglas bloqueadas.
- Reproducciones adicionales en memoria de Python y JavaScript, sin escritura. Revisé capturas existentes e imágenes normativas; no hice una prueba en teléfono real ni regeneré índice, grafo o evidencias.

De la v1 se corrigió lo siguiente:

- **Aislamiento PE/CO y datos faltantes:** bloqueo real de propuestas PE y conservación de `falta_dato` para simetría/mismo plano.
- **Secciones y duplicados:** la actualización usa `seccion_propuesta`; `propuestas_de()` considera las columnas dibujadas para no repetir las excluidas por falta de apoyo. Sigue pendiente resolver el apoyo inferior.
- **Entrada y simulación:** preguntas explícitas, «No sé», validación numérica completa, vanos nuevos pendientes de confirmar y respuestas reales congeladas. El suelo desconocido en PE ahora muestra el estado real.
- **Interacción:** reparación con vista previa y aceptación, planta inferior visible, botón «Editar medidas», localización de hallazgos y mensajes antiguos identificados.
- **Parcial o pendiente:** versión de alternativas, revisión de vanos, contornos, precisión de lo resaltado, catálogo completo de estados, importador/lector y uso táctil real. Las 34 comprobaciones guardadas no acreditan esos puntos.

Mi veredicto en cinco líneas:  
La v2 es una base útil de interfaz, todavía no una revisión fiable para propietarios.  
El bloqueo principal es la correspondencia entre datos confirmados, alternativa evaluada y resultado mostrado.  
«Ver por qué» necesita segmentos exactos y explicaciones limitadas a lo que demuestra cada chequeo.  
La última corrección de secciones es válida; conviene actualizar también la propuesta y sus rótulos obsoletos.  
Una demo acotada cabe en ocho horas; el alcance completo descrito no.

Para el **5-dic**, recortaría así:

- **Conservar:** un plano ortogonal, ambos países, edición por cotas, vanos, contornos rectangulares confirmados, columnas conocidas, evaluación real e informe.
- **Prioridad de construcción:** primeras 3 horas para contrato, confirmación, versiones y resultados; siguientes 2 para edición y una lectura de imagen acotada; 1 para una alternativa CO; últimas 2 para teléfono real, errores y ensayo.
- **Explicaciones:** dos vistas verificadas —longitud/densidad y una separación concreta— con resaltado y barras. Posponer giros, deformaciones y predicciones de daño.
- **Posponer:** diagonales evaluables, chat abierto, múltiples alternativas, reparación compleja en servidor, propuestas PE y viguetas. Mantener el 3D solo si distingue claramente lo desconocido.
- **No recortar:** recuperación básica del proyecto, comprobación de respuestas atrasadas, prueba móvil y declaración de motor, corpus y prototipos como componentes previos.