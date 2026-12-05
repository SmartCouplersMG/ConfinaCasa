**No lo consideraría correcto ni listo para uso por propietarios.** Reproduje resultados favorables falsos, pérdida de problemas estructurales durante la conversión y ejecuciones que eluden parte de la puerta de liberación.

Las suites actuales pasan: **24/24** pruebas principales, **31/31** de tubería, **15/15** de chequeos CO y **66/66** comparaciones de cortante global. La puerta informa **2/6 reglas y 28/28 métodos liberados**, con código 1 por los borradores. Estos resultados no detectan los contraejemplos siguientes.

No modifiqué archivos ni abrí PDFs, `03_diseno/front/` o contenido restringido de `02_corpus/`. Las observaciones normativas contrastan el código con los **pasajes aprobados**, sin recotejar sus imágenes. Las sondas se ejecutaron por stdin con `python -I -B -X utf8 -`; indico sus llamadas y entradas relevantes. No ejecuté los evaluadores de búsqueda que requieren acceder al corpus excluido.

1. **CRÍTICO — Un contorno inválido convierte una insuficiencia de muros en resultado favorable. Comprobado.**  
   **Referencia:** `motor/geometria.py:16`, `motor/proyecto.py:182`; pasaje `NSR10-TituloE#E.3.6.4`.  
   **Problema:** el área algebraica de un polígono autocruzado se acepta como área física. Verificar que los extremos de los muros toquen el contorno no valida su topología.  
   **Prueba:** mediante `P.validar → P.confirmar → P.evaluar`, una planta de 12 × 12 m pasó de **144 m² y `no_cumple`** a **4,8 m² y `cumple`** en la regla al sustituir su contorno por uno que recorre parte del perímetro en sentido inverso. La longitud requerida bajó de **25,2 a 0,84 m**, sin cambiar los muros. Además, ocho paños idénticos de 1 m² pasan la comprobación de cobertura de una planta de 9 m².  
   **Cambio:** exigir polígonos simples válidos; calcular uniones, intersecciones y cobertura real, sin sumar áreas superpuestas.

2. **CRÍTICO — Un muro estructural sin apoyo desaparece del diagnóstico peruano. Comprobado de extremo a extremo.**  
   **Referencia:** `motor/proyecto.py:470`, `motor/proyecto.py:493`, `motor/flujo.py:178` y `:344`.  
   **Problema:** la conversión transforma un muro declarado estructural en `estructural=False` y `portante=False` cuando no tiene apoyo. Colombia recupera esa anomalía; Perú la pierde.  
   **Prueba:** dupliqué `P.ejemplo()` a dos pisos en Huancayo y añadí `VOLADO`, muro estructural de 3 m en el segundo piso sin muro inferior. Resultado: `validar=([],[])`, `estado_global=sin_hallazgos_en_lo_revisado`, regla favorable y **`VOLADO en informe: False`**.  
   **Cambio:** conservar por separado intención estructural, elegibilidad y motivo de exclusión. Todo muro estructural sin apoyo debe producir un hallazgo visible y derivación, aunque no cuente para la densidad.

3. **CRÍTICO — La puerta no gobierna la ejecución de las reglas principales. Comprobado.**  
   **Referencia:** `motor/flujo.py:68`, `:180`, `:312`; `motor/puerta.py:17`.  
   **Problema:** `liberados()` consulta métodos, pero las reglas principales se llaman directamente. Además, el resultado de liberación queda cacheado.  
   **Prueba:** retiré **solo en memoria** `NSR10-TituloE#E.3.6.4` del conjunto aprobado. `puerta.revisa(...)` informó «pasajes sin aprobar», mientras `P.evaluar(...)` siguió devolviendo **`cumple_requisito`** para la regla.  
   **Cambio:** resolver un manifiesto de liberación único —reglas, métodos, documentos, pasajes y versiones— antes de evaluar. Una dependencia revocada debe impedir cualquier resultado favorable correspondiente.

4. **CRÍTICO — Se inventa confinamiento horizontal a partir de la existencia de muros y columnas. Comprobado.**  
   **Referencia:** `motor/proyecto.py:433`, `:481`; `motor/chequeos_co.py:227`. Pasajes `E070-2006#20.1`, `NSR10-TituloE#E.1.2-amarres` y `#E.4.4`.  
   **Problema:** dos columnas bastan para marcar un muro como confinado; el chequeo de anillos acepta segmentos de muro como si acreditaran vigas.  
   **Prueba:** `co_anillos_amarre([[0,0,3,3]], cuatro_muros_perimetrales, [])` devuelve **`cumple_requisito`, sin faltas ni avisos**, aunque no existe ninguna viga declarada. El caso aprobado `TC-CH-anillo-viga` también presupone amarres perimetrales a partir de muros.  
   **Cambio:** representar vigas y cimentación explícitamente. Si se presupone su existencia para una propuesta, emitir un resultado condicionado; no acreditar confinamiento existente ni usarlo silenciosamente para contar muros.

5. **CRÍTICO — Una cimentación abierta pasa como malla válida. Comprobado.**  
   **Referencia:** `motor/chequeos_co.py:254`, `:294`; pasaje `NSR10-TituloE#E.2.1.4`.  
   **Problema:** el algoritmo comprueba los anillos que logra formar, pero puede aceptar una geometría que no forma ninguno.  
   **Prueba:** tres muros y sus tres vigas coincidentes formando una U de 3 × 3 m: `co_cimentacion_malla(...)` devuelve **`cumple_requisito`, `anillos: 0`, `faltas: []`, `avisos: []`**. El pasaje exige un sistema reticular de anillos y continuidad.  
   **Cambio:** comprobar ciclos cerrados, conectividad y cobertura de cada muro. Cero anillos no puede satisfacer un chequeo cuyo objeto es verificar anillos.

6. **CRÍTICO — El verificador del asistente deja pasar prescripciones falsas y permisos de construcción. Comprobado en el verificador, no con un modelo real.**  
   **Referencia:** `motor/asistente.py:272`.  
   **Problema:** encontrar una cifra en un pasaje no demuestra que la afirmación conserve su significado. Las cifras escritas con palabras y los sinónimos de autorización eluden los filtros.  
   **Prueba:** aislé el verificador, sin ejecutar búsqueda. Citando el pasaje aprobado de columnas, aceptó con **`problemas=[]`**: «Las columnas deben separarse mas de 4 m», «Las columnas pueden separarse veinte metros» y «La vivienda resulta apta para ejecutar la obra».  
   **Cambio:** para la demo, producir prescripciones y resultados mediante plantillas revisadas. Limitar el LLM a navegación y explicación acotada. No presentar este filtro como garantía de fidelidad normativa.

7. **ALTO — La falta de información se convierte en cumplimiento del alcance colombiano. Comprobado.**  
   **Referencia:** `motor/motor.py:220`, `motor/proyecto.py:41`; pasaje `Decreto-945-2017#A.1.3.11`.  
   **Problema:** se presume una vivienda y cero metros cuadrados de área conjunta cuando faltan esos campos.  
   **Prueba:** `P.ejemplo()` omite ambos y la evaluación marca **A1 y A3 como `cumple`**. La ausencia de datos sobre el programa no acredita los límites del Título E.  
   **Cambio:** hacerlos obligatorios y confirmados para CO; contrastar el área conjunta declarada con la geometría disponible. Sin información, `falta_dato`, nunca un valor favorable por defecto.

8. **ALTO — Un uso que necesita revisión de aplicabilidad no cambia el resultado global. Comprobado en el agregador.**  
   **Referencia:** `motor/requisitos_co.py:88`, `:156`; caso `TC-TUB-est-ampliacion`.  
   **Problema:** A4=`no` genera `ingeniero`, pero el agregador solo deriva por `deriva`. Mezcla asuntos ordinarios del ingeniero con dudas que afectan la aplicabilidad del procedimiento completo.  
   **Prueba:** con los demás resultados favorables y A4=`no`, `global_de(evaluar(...))` devuelve **`sin_hallazgos_en_lo_automatico`**. El caso aprobado combina A4 negativo con A8 negativo; A8 sí deriva y oculta el defecto aislado.  
   **Cambio:** distinguir “requiere intervención profesional” de “alcance no acreditado”. Probar cada causa de exclusión por separado y contrastar declaraciones con `usos_otros`.

9. **ALTO — Las supuestas cotas conservadoras de cortante no justifican un resultado incondicional. Comprobado numéricamente.**  
   **Referencia:** `motor/global_pe.py:4`, `:83`, `:102`; `motor/proyecto.py:225`. Pasajes E.030 citados por el método, especialmente `#25-Tabla13-26`.  
   **Problema:** se fija `Ia=Ip=1` sin verificar regularidad. El propio archivo reconoce que el “peso bajo” tampoco es una cota demostrada.  
   **Prueba:** con Z=0,35, S1, planta de 60 m² y 7 m de muro por dirección, `global_264` devuelve favorable: **ΣVm=121,33 kN ≥ VE=106,575 kN**. Manteniendo peso y geometría, `pe_cortante_basal_E030(..., Ia=.75)` da **142,1 kN**. Es sensibilidad, no diagnóstico de irregularidad de esa planta. Además, el validador acepta altura libre de 4 m con entrepiso de 2 m.  
   **Cambio:** exigir aplicabilidad y coherencia física; mientras falten, mostrar escenarios condicionados, no una supuesta cota garantizada.

10. **ALTO — La losa peruana se declara favorable sin comprobar las condiciones de la tabla. Comprobado.**  
    **Referencia:** `motor/metodos.py:421`, `motor/flujo.py:205`, `motor/proyecto.py:173`; pasaje `E060-2009#9.6.2.1-Tabla9.1`.  
    **Problema:** la tabla tiene condiciones sobre elementos susceptibles de dañarse, peso del concreto y acero. El contrato de entrada no permite acreditarlas todas.  
    **Prueba:** una losa maciza simplemente apoyada de 4.000 mm y 200 mm obtiene **`cumple_requisito`**. El método guarda la salvedad sobre tabiques, pero **esa salvedad no aparece en el informe**.  
    **Cambio:** verificar las condiciones o emitir `no_evaluable/condicionado`. Un espesor menor tampoco demuestra automáticamente incumplimiento si existe un cálculo admisible de deflexiones.

11. **ALTO — La continuidad CO se flexibiliza respecto del pasaje literal sin separar el resultado normativo. Discrepancia comprobada; interpretación pendiente.**  
    **Referencia:** `motor/motor.py:285`, `motor/proyecto.py:502`; pasaje `NSR10-TituloE#E.3.6.5`.  
    **Problema:** C4 permite contar muros del primer piso que no llegan a cubierta; además, “llega a cubierta” se aproxima con un 95 % de apoyo superior. El pasaje literal exige continuidad desde cimentación hasta cubierta.  
    **Comprobación:** lectura del filtro y de su advertencia: el muro cuenta y la discrepancia no impide un resultado favorable. Hay otros numerales que motivan la interpretación, pero no resuelven automáticamente esta tensión.  
    **Cambio:** mantener el criterio literal y la interpretación de Sergio como escenarios identificados. No atribuir a E.3.6.5 un resultado que depende de una excepción interpretativa.

12. **ALTO — Los 20 mm de recubrimiento CO carecen de justificación suficiente en el respaldo presentado. Discrepancia documental comprobada; no dictamen normativo definitivo.**  
    **Referencia:** `motor/especificacion.py:88`, `:118`, `:132`; `CLAUDE.md:121`; pasaje `NSR10-TituloC#C.7.7.1`.  
    **Problema:** se aplica el renglón de losas, muros y viguetas a columnas y vigas porque 40 mm no caben. **Que no quepa el armado no demuestra que corresponda otra clasificación.** CLAUDE reconoce además que el respaldo de Título D no está incorporado y no fue cotejado contra imagen.  
    **Comprobación:** contraste del literal, `decision_aplicacion` y código. El generador sigue en borrador; no afirmo que esté liberado.  
    **Cambio:** bloquear esa prescripción automática hasta justificar formalmente la aplicabilidad; revisar sección y disposición de armaduras.

13. **ALTO — Una interpretación de errata reduce la longitud de desarrollo y se devuelve como resultado normativo favorable. Comprobado.**  
    **Referencia:** `motor/metodos.py:341`; `04_reglas/pasajes/CONCRETO_E060.yaml:294`.  
    **Problema:** el pasaje imprime un límite para Ψt·Ψs; el método lo aplica a Ψt·Ψe por analogía con NSR/ACI y decisión técnica. Puede ser una interpretación razonable, pero reduce una exigencia respecto de la lectura literal y no queda identificada en el resultado.  
    **Prueba:** `e060_ld(420,21,19.05,psi_t=1.3,psi_e=1.5)` da **1.141,59 mm**; manteniendo el producto sin esa sustitución da **1.309,47 mm**.  
    **Cambio:** excluir este supuesto de la demo o devolver ambos escenarios con la interpretación explícita y revisión profesional. Una aprobación interna no debe confundirse con una corrección oficial del texto.

14. **ALTO — El generador CO permite vigas de amarre de 100 mm de altura. Comprobado; funcionalidad en borrador.**  
    **Referencia:** `motor/especificacion.py:122`; pasaje `NSR10-TituloE#E.1.2-amarres`.  
    **Problema:** calcula altura exclusivamente como área mínima dividida por ancho, omitiendo el mínimo general de 150 mm y su excepción específica para vigas embebidas.  
    **Prueba:** `especificacion_co(1,200)` produce **ancho 200 mm, altura mínima 100 mm**.  
    **Cambio:** aplicar conjuntamente las condiciones de área y altura; modelar explícitamente la excepción de entrepiso. Añadir casos con anchos superiores a los habituales de las pruebas.

15. **ALTO — Las propuestas de columnas para Perú utilizan el algoritmo colombiano. Comprobado.**  
    **Referencia:** `motor/plano.py:95`, `motor/asistente.py:156`.  
    **Problema:** `propuestas_de()` llama incondicionalmente a `CH.proponer_columnas`, sin seleccionar por país.  
    **Prueba:** para PE, un muro de 4 m, altura 2,4 m y espesor 0,12 m recibe una columna intermedia por el límite colombiano de 3,6 m; `pe_separacion_columnas_201b(4,2.4)` acepta esa separación según su criterio peruano.  
    **Cambio:** separar propuestas por país y desactivar la propuesta PE hasta disponer de su implementación y pruebas. El exceso de columnas de este ejemplo no hace válida la mezcla normativa.

16. **ALTO — Los “cálculos ciegos” verifican aritmética compartida, no una interpretación independiente. Comprobado en el diseño de pruebas.**  
    **Referencia:** `TC-GLOBAL264-plantilla.yaml:4`, `motor/chequeos_co.py:433`, `motor/casos_tuberia.py:67`, `motor/puerta.py:39`.  
    **Problema:** la plantilla prescribe fórmulas y supuestos al calculista. Algunos comparadores revisan solo estado y número de faltas; las pruebas de estados parten de todos los chequeos simulados como favorables. Dos errores distintos pueden conservar esas salidas.  
    **Comprobación:** las suites pasan pese a los contraejemplos anteriores; el comparador CO no exige identidad de la falta, muro afectado ni valor normativo.  
    **Cambio:** separar revisión normativa independiente, pruebas numéricas y pruebas completas del proyecto al informe. Añadir mutaciones y propiedades: retirar una viga o un apoyo no puede mejorar el resultado; subdividir un muro no debe alterar su contribución.

17. **ALTO — La declaración de componentes previos es contradictoria. Comprobado documentalmente.**  
    **Referencia:** `IDEA.md:57` frente a `CLAUDE.md:10` y AGENTS §1.  
    **Problema:** IDEA dice «Ninguno; se construye desde cero», mientras el resto exige declarar lo anterior al 5-dic como componente previo.  
    **Comprobación:** contraste de documentos; no consulté el PDF de bases por tu restricción.  
    **Cambio:** preparar un inventario fechado y coherente de código, corpus, pruebas, recursos y servicios previos; separar las contribuciones realizadas durante el concurso. Corregirlo antes de entregar, no durante la exposición.

18. **MEDIO — Un ejecutor devuelve éxito al sistema operativo aunque fallen sus pruebas. Comprobado.**  
    **Referencia:** `motor/correr_pruebas.py:34`, `:57`; patrón similar en `motor/chequeos_co.py:499`.  
    **Problema:** imprimir diferencias no hace fallar una automatización.  
    **Prueba:** sustituí `corre` únicamente en memoria por dos resultados discrepantes. `main()` imprimió **`coinciden 0/2`** y el proceso terminó con **código 0**. La puerta tiene comprobaciones propias; el defecto afecta al ejecutor independiente.  
    **Cambio:** devolver código distinto de cero ante cualquier discrepancia, excepción o suite vacía; distinguir el bloqueo esperado de borradores de una regresión en componentes aprobados.

19. **MEDIO — El informe pierde valores calculados y condiciones de validez. Comprobado.**  
    **Referencia:** `motor/informe.py:75`, `:84`, `:89`.  
    **Problema:** acepta como numéricos únicamente `int/float`, aunque los métodos usan `Fraction`; recoge `avisos`, pero no todos los `supuestos`. También omite la lista de muros que fundamenta la regla principal.  
    **Prueba:** una fila de separación de columnas queda con **Detalle vacío** pese a disponer de valor y límite; la condición de tabiques del chequeo de losa desaparece.  
    **Cambio:** serializar tipos numéricos de manera uniforme y mostrar valor, unidad, límite, hipótesis y elementos incluidos/excluidos. La trazabilidad debe llegar al informe, no terminar en el objeto Python.

20. **MEDIO — Las métricas de búsqueda están contaminadas por ajuste al mismo set. Comprobado documentalmente; no demuestra por sí solo mala generalización.**  
    **Referencia:** `CLAUDE.md:58`, `:69`, `:147`; `03_diseno/evaluacion/evaluar_asistente.py:1`.  
    **Problema:** se cambian glosario, ponderaciones y respuestas aceptadas mirando el mismo conjunto. Parte de los cambios de esperados puede ser legítima, pero la puntuación resultante deja de ser una evaluación independiente.  
    **Comprobación:** el historial registra esas modificaciones. `evaluar_asistente.py` mide recuperación; explícitamente no evalúa respuestas redactadas ni su corrección.  
    **Cambio:** congelar un conjunto nuevo de Miguel Angel, no usarlo para ajustar, y separar recuperación, fidelidad de respuesta, abstención y falsos favorables.

21. **MEDIO — La confirmación visual no cubre todos los datos que determinan el resultado. Comprobado en el backend; integración completa no demostrada.**  
    **Referencia:** `motor/plano.py:63`, `motor/proyecto.py:214`; `INSTRUCTIVO_PRUEBA_PLANO.md:9`.  
    **Problema:** el SVG muestra muros, vanos, columnas y contornos, pero no representa todos los vacíos, vigas, cimentación, paños ni hipótesis de cargas. Confirmar una huella acredita que los datos no cambiaron, no que el usuario los entendió o verificó.  
    **Comprobación:** lectura del generador y contrato. Los documentos siguen dejando pendiente la selección de visión; no inspeccioné el frontend y no afirmo que su equipo carezca de avances.  
    **Cambio:** demostrar una única secuencia completa con imagen superpuesta, corrección y confirmación de campos decisivos. Mantener entrada manual como respaldo; aplazar ampliaciones de alcance.

22. **MEDIO — La política de entrega puede publicar evidencias sin permiso y no cubre suficientemente los derivados de planos privados. Riesgo documental comprobado; no constaté una publicación indebida.**  
    **Referencia:** `AGENTS.md:166`; `02_corpus/inventario.yaml:198`, `:509`, `:536`; `CLAUDE.md:123`.  
    **Problema:** se ordena subir todas las imágenes de evidencia, aunque el inventario marca `publicar_imagen: no` para Título C, E.050 y E.060. El plano real se excluye por dirección y firma de terceros, pero eso no determina por sí solo qué derivados pueden divulgarse.  
    **Comprobación:** contraste de instrucciones, inventario y referencias de evidencia en YAML; no inspeccioné despliegues ni el PDF privado.  
    **Cambio:** crear una lista explícita de archivos publicables. Usar para la demo un caso sintético o autorizado, y definir qué imágenes/datos pueden enviarse al proveedor de visión y conservarse.

23. **BAJO — Los documentos operativos describen estados y rutas incompatibles. Comprobado.**  
    **Referencia:** `03_diseno/METODOLOGIA_PE_CO.md:20`, `INSTRUCTIVO_PRUEBA_PLANO.md:31`, AGENTS §7, `motor/proyecto.py:536`.  
    **Problema:** hay instrucciones que dicen que los métodos no están conectados, otras conducen directamente a `flujo`, y cifras esperadas de liberación que ya no corresponden. La ruta supuestamente única con confirmación aparece en un módulo distinto.  
    **Comprobación:** contraste documental y ejecución: actualmente son 28 métodos y seis reglas, no los totales antiguos.  
    **Cambio:** mantener un instructivo operativo vigente, con una sola entrada pública, estados generados desde código y salida esperada fechada. Conservar la historia en CLAUDE sin convertirla en instrucciones ejecutables.

Mi veredicto, en cinco líneas:

**No: hoy existen falsos favorables reproducibles y problemas que desaparecen del informe.**  
La separación LLM/Python ayuda, pero Python también incorpora supuestos normativos y errores de conversión.  
La puerta y los casos aprobados acreditan una parte de la implementación; no garantizan seguridad ni corrección integral.  
La demo del 5-dic es viable si se limita el alcance y se demuestra una ruta completa con datos confirmados.  
No liberaría recomendaciones constructivas abiertas ni presentaría esta versión como revisión suficiente de una vivienda.

Las cinco acciones más importantes antes del 5-dic:

1. **Cerrar los falsos favorables:** geometría válida, conservación de muros sin apoyo, vigas explícitas y cimentaciones realmente cerradas.
2. **Hacer obligatoria la puerta en ejecución:** bloquear dependencias no aprobadas y datos de alcance ausentes; corregir la derivación por aplicabilidad.
3. **Congelar el alcance normativo:** retirar de la demo las prescripciones discutidas y los resultados que dependen de hipótesis no verificadas.
4. **Probar una ruta completa independiente:** casos nuevos desde proyecto confirmado hasta informe, pruebas adversariales y ejecutores que fallen correctamente.
5. **Ensayar y preparar la entrega:** visión acotada con respaldo manual, explicaciones por plantillas, declaración de componentes previos y paquete autorizado y anonimizado.