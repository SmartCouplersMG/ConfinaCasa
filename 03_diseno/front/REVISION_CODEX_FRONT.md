La propuesta sirve para discutir la interfaz, pero **todavía no basta con sustituir `simula()` por llamadas a Python**. Encontré problemas reproducibles que pueden presentar resultados favorables con datos incompletos. No modifiqué archivos.

1. **CRÍTICO — Se pueden proponer columnas de Colombia para Perú.**  
   **Dónde:** `motor/plano.py:95`, `motor/asistente.py:156`, `FRONT_PROPUESTA.md:103`.  
   **Problema y comprobación:** `propuestas_de()` llama directamente a `chequeos_co.proponer_columnas`, sin comprobar el país. Ejecuté `Sesion("PE", proyecto_confirmado).proponer_columnas()` y devolvió propuestas. Ocultar la tarjeta en el navegador no protege la API ni el asistente.  
   **Cambio:** bloquear esta operación para PE en Python y en las herramientas del asistente; devolver explícitamente «propuesta no disponible para este país».

2. **CRÍTICO — Un chequeo sin datos termina presentado como aprobado parcialmente.**  
   **Dónde:** `motor/flujo.py:297`, `motor/requisitos_co.py:123`.  
   **Problema y comprobación:** `_resumen_metodo()` reconoce hallazgos, pero no los estados `dato_faltante` de los chequeos ejecutados. Con `b_sin_columnas.json`, los ocho resultados de simetría y mismo plano fueron `dato_faltante`; los requisitos M9 y M10 terminaron en `cumple_parcial`.  
   **Cambio:** agregación exhaustiva de estados: un resultado indeterminado debe conservarse como falta de información. Añadir este caso antes de conectar las tarjetas reales.

3. **CRÍTICO — Se introducen supuestos ocultos que cambian favorablemente el cálculo.**  
   **Dónde:** `prototipo.html:201`.  
   **Problema y comprobación:** el exportador fija dos pisos, uso vivienda, tipología, ubicación, altura, espesor y cubierta liviana sin formularios para confirmarlos. En el JSON exportado, cambiar únicamente la cubierta a concreto elevó la longitud requerida del primer piso de **9,34472 a 14,01708 m**: sus 13,70 m en X dejaron de alcanzar. Son resultados del código, no una nueva interpretación normativa.  
   **Cambio:** confirmar explícitamente esos datos antes de fijar; admitir «No sé». Los valores de un ejemplo deben permanecer identificados como datos del ejemplo.

4. **ALTO — Aceptar puntos inventa secciones de columnas.**  
   **Dónde:** `prototipo.html:384`, `motor/chequeos_co.py:183`.  
   **Problema y comprobación:** el proponente entrega posiciones, no secciones. El navegador añade `bx=by=0.15` y `origen="usuario"`; el panel solo permite editar posiciones. Python aceptó el JSON y devolvió `cumple_requisito` en el chequeo de sección. El propietario nunca verificó esas dimensiones.  
   **Cambio:** distinguir «posición propuesta» de «columna definida». Pedir sección y orientación, o mantenerlas pendientes hasta disponer de una propuesta determinista aprobada.

5. **ALTO — El contorno calculado no es el contorno confirmado.**  
   **Dónde:** `prototipo.html:198`, `motor/proyecto.py:189`.  
   **Problema y comprobación:** la losa del nivel 1 se exporta como envolvente de ambos pisos; la cubierta, como envolvente del segundo. El lienzo no dibuja estos contornos. Inspeccioné el exportador y las capturas: la confirmación solo menciona puertas y ventanas. Un voladizo omitido puede reducir el área exigida; una planta irregular puede quedar sobredimensionada. El validador comprueba consistencia geométrica, no fidelidad al bosquejo.  
   **Cambio:** mostrar y confirmar el contorno por nivel. Para la demo, aceptar únicamente rectángulos medidos, con ancho, largo y desplazamiento explícitos; bloquear otros casos.

6. **ALTO — Corregir una coordenada confirma medidas que siguen desconocidas.**  
   **Dónde:** `prototipo.html:340`.  
   **Problema y comprobación:** ejecutando el JS en memoria, cambiar solo el eje de P1-M2 convirtió su `origen` de `sin_cota` a `usuario`, aunque su longitud seguía sin comprobar. Además, escribir `4/2` guardó `4`: `parseFloat()` acepta prefijos numéricos.  
   **Cambio:** registrar qué medida está pendiente, separadamente del origen del elemento; resolverla solo al editar o confirmar esa medida. Validar la cadena numérica completa y mostrar el valor interpretado.

7. **ALTO — El bucle real de aceptación puede terminar en columnas duplicadas.**  
   **Dónde:** `motor/plano.py:97`, `motor/proyecto.py:451`, `prototipo.html:384`.  
   **Problema y comprobación:** desde `b_sin_columnas.json`, Python propuso primero **22 columnas del piso 1**, después **21 del piso 2** y después volvió a proponer **4 columnas del piso 2**. Al añadirlas, el validador detectó cuatro duplicados. Las columnas sin apoyo se excluyen de la conversión y vuelven a aparecer como faltantes.  
   **Cambio:** identificar propuestas de forma estable y distinguir «falta columna» de «columna existente sin apoyo». El bucle debe ser: **seleccionar → completar dimensiones/apoyo → aplicar cambios → validar → confirmar nueva versión → reproponer y evaluar**. Si persiste un impedimento, explicarlo; no añadirlo repetidamente.

8. **ALTO — La simulación enseña una mejora que el motor no confirma.**  
   **Dónde:** `prototipo.html:447`, `probar_prototipo.py:106`.  
   **Problema y comprobación:** el JS omite columnas intermedias por separación y considera K6 aprobado cuando existe cualquier columna. En la ejecución en memoria pasó a cero propuestas tras aceptarlas. El archivo de evidencia con 28 columnas todavía produjo **19 propuestas reales** y hallazgos de separación.  
   **Cambio:** eliminar toda lógica de propuestas y resultados simulados del recorrido conectado. Para enseñar pantallas sin servidor, usar respuestas reales congeladas y rotuladas; nunca alimentar el proyecto evaluable con propuestas de muestra.

9. **ALTO — Falta la adaptación de entrada al editor.**  
   **Dónde:** `FRONT_PROPUESTA.md:33`, `FRONT_PROPUESTA.md:100`, `prototipo.html:189`.  
   **Problema y comprobación:** `/leer` devolvería `proyecto`, pero el editor trabaja con paredes completas y vanos anidados. Solo encontré el exportador; no un importador. `proyecto` contiene tramos separados y no conserva la pertenencia explícita del vano a una pared. Además, los identificadores de tramos cambian al modificar los vanos.  
   **Cambio:** definir y probar la ida y vuelta antes del lector. Mantener un mapa estable pared–vano–tramo como metadatos del editor, fuera del JSON estricto del motor, y conservar los campos del proyecto que el editor no modifica.

10. **ALTO — La invalidación funciona localmente, pero falta asegurar la versión de cada respuesta.**  
    **Dónde:** `prototipo.html:296`, `prototipo.html:335`, `FRONT_PROPUESTA.md:101`.  
    **Problema y comprobación:** las ediciones anulan `UI.fijado`, y Python rechazó correctamente un proyecto confirmado cuya columna moví. Sin embargo, el contrato no vincula cada respuesta asíncrona con una revisión: una evaluación antigua podría llegar después de editar. El historial del chat tampoco se invalida; borrar un vano mantiene `vanosRev=true`.  
    **Cambio:** numerar revisiones, devolver huella de entrada y versión del motor, descartar respuestas atrasadas y marcar mensajes antiguos. Volver a pedir revisión de vanos cuando cambie su inventario.

11. **ALTO — El recorrido de Perú no demuestra la evaluación prometida.**  
    **Dónde:** `prototipo.html:208`, `prototipo.html:458`, `probar_prototipo.py:141`.  
    **Problema y comprobación:** la prueba exige ver «NO CONCLUYENTE» porque lo fuerza el simulador. Al evaluar `d_peru.json`, Python devolvió **`no_evaluable: perfil_suelo_desconocido`**. Tampoco hay columnas ni forma directa de crearlas en el editor de PE.  
    **Cambio:** preparar un caso PE con datos de suelo documentados y columnas confirmadas, mostrando sus límites. Si faltan, presentar exactamente «no evaluable» y la información necesaria, sin inventar valores.

12. **ALTO — El renderizador no cubre todos los estados del servidor.**  
    **Dónde:** `prototipo.html:434`, `motor/informe.py:18`.  
    **Problema y comprobación:** el mapa JS carece de `no_evaluable`, `sin_hallazgos_en_lo_automatico` y `sin_hallazgos_en_lo_revisado`; comprobé que producen `undefined`. Sus secciones también omiten `sin_liberar`, `especificado` y `no_aplica`. El contador «65» es fijo.  
    **Cambio:** servir etiquetas y estados desde Python; renderizar todos los requisitos y calcular el resumen allí. Un estado desconocido debe producir un error visible. Se respeta la prohibición de afirmar «su casa cumple» en las pantallas observadas, pero eso no basta si desaparece lo no comprobado.

13. **ALTO — El alcance excluye la capacidad central solicitada.**  
    **Dónde:** `FRONT_PROPUESTA.md:125`, `FRONT_PROPUESTA.md:132`, `prototipo.html:102`.  
    **Problema y comprobación:** la carga está deshabilitada y lector y modelo del chat figuran fuera de la demo. Así se demostraría un editor con datos preparados, no el recorrido bosquejo → lectura → corrección. La integración incluye adaptación de datos, incertidumbre, errores y versiones; no es solo cambiar una función por `fetch`.  
    **Cambio:** reservar tiempo para una lectura real acotada: una imagen, plano ortogonal y cotas visibles. Priorizarla sobre arrastre, PDF multipágina y chat abierto. Mantener importación manual como respaldo explícito.

14. **MEDIO — La edición con el dedo es demasiado exigente para este MVP.**  
    **Dónde:** pantallas `1_editor_375.png`, `3_columnas_aceptadas_375.png`; `prototipo.html:34`.  
    **Problema y comprobación:** cotas pequeñas, objetivos próximos, panel bajo el dibujo y botón flotante sobre contenido. El lienzo bloquea gestos de desplazamiento y carece de zoom. «Posición y del eje» y «fundido monolíticamente y trabaja como diafragma» presuponen conocimientos técnicos. No se ha demostrado usabilidad con propietarios.  
    **Cambio:** selección en el dibujo y edición mediante tarjetas: longitud, distancia desde una esquina identificada, ancho de puerta/ventana. Crear y borrar por botones; arrastre opcional. Traducir preguntas con ejemplos visuales y «No sé».

15. **MEDIO — Alinear automáticamente puede cambiar la arquitectura sin hacerlo evidente.**  
    **Dónde:** `prototipo.html:297`, `prototipo.html:316`.  
    **Problema y comprobación:** el ajuste atrae elementos a referencias cercanas del mismo piso; no coordina ambos niveles. Mover una pared desplaza sus vanos, pero deja las columnas atrás. Lo comprobé siguiendo los manejadores y las estructuras modificadas. Puede producir alineaciones favorables o discontinuidades involuntarias.  
    **Cambio:** previsualizar desplazamientos y conexiones afectados; mostrar la planta inferior como referencia. Para el evento, modificar cotas explícitas y pedir aceptación antes de alinear.

16. **MEDIO — «Ver en el plano» no localiza el hallazgo real.**  
    **Dónde:** `prototipo.html:261`, `prototipo.html:388`, `motor/flujo.py:259`.  
    **Problema y comprobación:** el botón solo cambia de piso; el dibujo resalta el primer hallazgo que tenga `pared`. El motor devuelve ámbitos heterogéneos y faltas en texto, con identificadores derivados como `P2-S.2~2`. No existe la correspondencia necesaria para marcar todos los casos.  
    **Cambio:** añadir referencias estructuradas a elementos, piso y coordenadas, conservando el mapa de conversión. Los resultados globales o no localizables deben decirlo expresamente.

17. **MEDIO — El contrato del chat no garantiza el resultado ni las citas navegables.**  
    **Dónde:** `FRONT_PROPUESTA.md:92`, `motor/asistente.py:348`.  
    **Problema y comprobación:** `responder()` busca y verifica texto, pero no ejecuta automáticamente `evaluar_vivienda()`. Crear una sesión con proyecto no llena `sesion.motor`. La respuesta devuelve identificadores de fuentes; falta cómo abrir sus fichas. El propio verificador reconoce que no comprueba fidelidad semántica.  
    **Cambio:** orquestación explícita del servidor, evaluación vinculada a la versión vigente y fichas de fuentes permitidas. Para la demo, preguntas acotadas y respuestas verificadas; el fallo del modelo no debe impedir consultar el informe.

18. **MEDIO — Las pruebas actuales no acreditan equivalencia ni uso táctil.**  
    **Dónde:** `probar_prototipo.py:44`, `probar_prototipo.py:124`.  
    **Problema y comprobación:** los arrastres usan ratón aunque se configure `has_touch`; el recorrido real imprime propuestas y resultados sin compararlos con la simulación. Que el JSON valide demuestra estructura, no que reproduzca el bosquejo ni que sus supuestos sean correctos.  
    **Cambio:** probar equivalencia de datos mostrados/exportados, estados incompletos, aislamiento PE/CO, aceptación repetida, respuestas atrasadas y recuperación tras recarga. Añadir un recorrido en teléfono real con una persona que no conozca el proyecto.

La evidencia ejecutada fue:

- `motor/proyecto.py validar …/proyecto_exportado.json`: **0 errores, 0 avisos**.
- `motor/correr_pruebas.py`: **coinciden 24/24**.
- `motor/puerta.py`: **2/6 reglas y 28/28 métodos liberados**, código 1 por cuatro reglas bloqueadas. El resumen de AGENTS.md está desactualizado.
- Pruebas adicionales en memoria de Python y JS: reprodujeron los problemas descritos.
- No ejecuté la suite original, que sobrescribe evidencia. El intento de navegador sin guardar capturas tampoco arrancó por la restricción de temporales. Revisé las cuatro capturas existentes; no regeneré índice ni grafo.

Mi veredicto, en cinco líneas:  
No aprobaría todavía la conexión directa de este prototipo al motor.  
Conservaría JS + FastAPI, con edición por tarjetas y cotas como interacción principal.  
Corregiría primero aislamiento por país, estados incompletos y datos supuestos.  
Una demo acotada con lectura real es viable; el alcance completo no cabe razonablemente en ocho horas.  
Streamlit con formularios y SVG es un respaldo válido si se abandona el arrastre; viguetas y propuestas PE quedan pendientes explícitos.

Plan de construcción para el **5 de diciembre, 9:00–17:00, hora de Lima**:

| Hora | Trabajo y criterio de salida |
|---|---|
| **9:00–10:00** | Congelar alcance y casos PE/CO. Corregir aislamiento de propuestas y agregación de estados. Sergio revisa los casos nuevos necesarios. Declarar motor, corpus y prototipo como componentes previos. |
| **10:00–11:00** | FastAPI sirve página y operaciones reales. Confirmación, evaluación y propuestas vinculadas a revisión/huella. Errores visibles; ninguna simulación en el recorrido conectado. |
| **11:00–12:00** | Editor por tarjetas: muros, vanos, dimensiones de columnas y contornos rectangulares. Adaptación de ida y vuelta y conservación de datos. |
| **12:00–13:00** | Conectar un lector de imágenes. Mostrar original y plano reconstruido; señalar medidas desconocidas. Si falla, habilitar carga manual claramente identificada. |
| **13:00–14:00** | Integrar el bucle de columnas CO: seleccionar, completar, validar, confirmar y recalcular. Resolver duplicados y apoyos pendientes sin ocultarlos. |
| **14:00–15:00** | Resultados reales, catálogo completo, no comprobado e informe descargable. Asistente acotado con fuentes; sin modelo disponible, consulta de fichas verificadas. |
| **15:00–16:00** | Ensayo en celular: ambos países, dato faltante, edición posterior, rechazo de propuesta y fallo del lector. Verificar restauración del proyecto y despliegue. |
| **16:00–17:00** | Congelar cambios, ejecutar verificaciones y ensayar la presentación. Preparar respaldo local reproducible y explicar claramente qué funciona, qué falta y qué es previo al evento. |