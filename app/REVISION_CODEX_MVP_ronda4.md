**(a) Cobertura de los ocho puntos**

El MVP cubre buena parte del recorrido, pero encontré **dos fallos altos que bloquean incluso una demostración acompañada**: una edición puede reconstruir geometría ajena al cambio, y modificar columnas conserva cargas que ya no corresponden.

| Punto | Estado | Evidencia y alcance |
|---|---|---|
| 1. Bosquejo → plano mediante IA, con alternativa sin clave | **Parcial** | Conector y desactivación explicada implementados. Hay dibujo manual y ejemplos. Falta validación con modelo real; no admite PDF. [servidor.py:1133](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1133). |
| 2. Nudos compartidos, arrastre, diagonales y cotas | **Sí** | Implementados. Las diagonales fuera de tolerancia bloquean el fijado. Arrastre y cotas comparten `mueveNudo`. [index.html:203](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:203). |
| 3. Puertas y ventanas insertables, editables y deslizables | **Sí** | Inserción sobre muro, desplazamiento restringido, editor contextual, pulsación larga y botón de medidas. Fiabilidad táctil real pendiente. [index.html:709](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:709). |
| 4. Reparación determinista presentada para aceptación | **Parcial** | Vista previa y aceptación funcionan; conserva incertidumbres y detecta propuestas caducadas. Sin embargo, reparar y guardar puede cambiar otros tramos; `rechazos()` tampoco equivale siempre al validador. Véanse H1 y H3. |
| 5. Validar, proponer columnetas con sección y evaluar | **Parcial** | Flujo conectado. Propuestas con sección para CO; ausencia de propuesta PE y viguetas pendientes declaradas. [servidor.py:1028](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:1028). |
| 6. Resultados por elemento y gráfico de cada falla | **Parcial** | Hay tablero y explicaciones sobre segmentos del motor. Varias familias siguen solo con texto, explícitamente declarado. Las explicaciones examinadas no predicen daños físicos. [index.html:900](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:900). |
| 7. Chat, Three.js y preguntas con «No sé» | **Parcial** | Los tres existen. Chat restringido por defecto a pasajes; modelo real pendiente. `modeloAlt()` ya existe y conserva el modelo base. Las dimensiones ilustrativas del 3D se rotulan. [index.html:791](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:791). |
| 8. Alternativa evaluada antes de afirmar mejora | **Parcial** | Funciona para columnas, con revisión y huella de la base. Las demás alternativas geométricas requieren edición manual y nueva evaluación. [index.html:829](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:829). |

**(b) Resultados más favorables e ida y vuelta**

**La propiedad se sostiene en los casos comprobados sin edición; no se sostiene durante todo el recorrido de edición y reparación.**

Comparé nueve proyectos mediante las funciones reales de importación/exportación y los endpoints reales con `TestClient`: función distinta por tramo, A4 negativo, vacío de losa, ciclópeo, vano desviado, identificadores raros, campos opcionales, Neiva y espesores distintos por piso. Tras renovar la revisión de vanos, **los nueve conservaron los datos y los resultados del motor**. Identificadores repetidos y una clave desconocida siguieron rechazados con **422**, sin convertirse silenciosamente en un proyecto válido.

Los casos nuevos adversariales dieron:

| Caso | Resultado |
|---|---|
| Guardar las medidas de otro muro sin cambiarlas | Dos juntas de 2 cm desaparecen. La longitud computada pasa de **1,96 a 2,00 m**, frente a **1,98016 m** exigidos: la regla pasa de desfavorable a favorable. |
| Reparar un duplicado y guardar | La propuesta anuncia únicamente eliminar el duplicado, pero también rellena esas juntas en otro muro. |
| Aumentar una columna de 15 × 15 a 60 × 60 cm | `intacto()` sigue siendo `true`; no aparecen pendientes y se conservan las cargas calculadas con la sección anterior. |
| Editar y deshacer | Recupera los datos originales en la reproducción realizada. |
| Quitar datos, guardar y reabrir | Los datos se eliminan, pero desaparece la anotación de que fueron quitados. |

**No reproduje una aprobación global falsa.** En el primer caso el global mantiene otros hallazgos; en el segundo permanece `no_concluyente`. Sí reproduje una mejora indebida de un criterio y el uso de datos dependientes desactualizados.

La generación de resultados del front coincidió con la API en Neiva y en el caso adversarial: global, cantidad de hallazgos y etiqueta de la regla. **El problema principal ocurre antes de evaluar**, en la entrada que termina confirmándose.

Evidencia ejecutada, sin modificar archivos:

- `app/pruebas_servidor.py`: **17/17**, código 0.
- `motor/correr_pruebas.py`: **24/24**, código 0.
- `motor/puerta.py`: **2/6 reglas y 28/28 métodos liberados**; código 1 por cuatro borradores bloqueados.
- Auditor de notas: **11 notas, 0 problemas**.
- Set: **estructura y referencias OK; top3 40/46, top5 44/46**.

Las reproducciones del front fueron en Node, con DOM simulado; las evaluaciones, mediante `TestClient`. Revisé capturas existentes. **No repetí el E2E que escribe evidencias, los generadores de índice/grafo, una prueba con modelo real ni una prueba en teléfono físico.**

**(c) Usabilidad por una persona común en celular**

**Utilizable con acompañamiento, pero no acreditada para uso autónomo.**

Hay edición numérica, preguntas guiadas y adaptación a 375 px. Las capturas de Neiva muestran un plano denso, controles pequeños y bastante desplazamiento para recorrer resultados y referencias. La ausencia de zoom dificulta seleccionar elementos próximos.

El ensayo existente dibuja con ratón e inyecta la pulsación larga. No acredita el recorrido completo con dedo, teclado móvil y comprensión del resultado. Este límite está declarado y, por sí solo, **no bloquea una demo conducida por el equipo**.

**(d) Estado de cada hallazgo anterior**

Referencias abreviadas: **F** = [app/web/index.html](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html), **S** = [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py), **T** = [app/textos.json](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json).

«Corregido» se refiere al caso señalado entonces; no implica que toda la propiedad de conservación esté resuelta.

| Ronda / hallazgo | Estado | Evidencia actual |
|---|---|---|
| R1-1. Divisorio convertido en carga al abrir | **Corregido** | F:369 conserva los tramos originales; comparación de datos y motor idéntica. Véase H1 para otra transformación posterior. |
| R1-2. Unión borraba `sin_cota` | **Corregido** | F:561. Reproducción: el muro unido conserva `sin_cota`. |
| R1-3. Declaraciones desfavorables omitidas | **Corregido** | S:457 incorpora requisitos no cubiertos por otro hallazgo. La prueba M18 del servidor pasa. |
| R1-4. Simetría con contorno supuesto oculto | **Corregido en presentación** | S:467 y F:970 muestran condición y «No confirmado». El motor sigue calculando ese escenario. |
| R1-5. Lectura tardía reemplazaba otro plano | **Corregido** | F:493–497 comprueba identidad y revisión; ofrece la lectura aparte. Verificación de código. |
| R1-6. Reparación restauraba respuestas antiguas | **Corregido** | F:1172. Reproducción: mantiene altura 2,7 m y recalcula la propuesta sin aplicarla. |
| R1-7. PE explicaba longitud en vez de densidad | **Corregido** | S:513 selecciona `densidad`; T contiene su explicación específica. Prueba del servidor pasa. |
| R1-8. Gráfico ausente para algunas fallas | **Límite declarado** | F:963 y `T.cobertura_grafica`. |
| R1-9. Dimensiones ilustrativas sólidas en 3D | **Límite declarado** | F:1151–1152 identifica dimensiones supuestas, incluido espesor de losa. |
| R1-10. Evidencia móvil insuficiente | **Límite declarado** | `T.limites`; sigue sin prueba en teléfono real. |
| R2-1. Espesor de un piso sustituido | **Corregido** | F:369 conserva niveles completos; caso de segundo piso de 8 cm mantiene datos y resultados. |
| R2-2. A4 negativo sustituido por afirmativo | **Corregido** | F:378–380 conserva declaraciones del archivo; A4 sigue derivando. |
| R2-3. Vacíos eliminados | **Corregido** | F:371 y F:460–464 conservan geometría completa; comparación idéntica. |
| R2-4. Duplicados resueltos según orden | **Corregido** | F:533–536 exige resolver funciones contradictorias y conserva `sin_cota`; reproducciones satisfactorias. |
| R2-5. Cobertura gráfica parcial | **Límite declarado** | Mismo límite de R1-8. |
| R2-6. Autonomía móvil no demostrada | **Límite declarado** | Mismo límite de R1-10. |
| R3-1. Ciclópeo eliminado | **Corregido** | F:422 conserva el objeto; mantiene los cinco hallazgos y SC3 desfavorable. |
| R3-2. Vano desviado eliminado | **Corregido** | F:369 conserva sus coordenadas; el caso de 1 cm mantiene datos y resultado. |
| R3-3. `modeloAlt` inexistente | **Corregido** | F:791 define la función; reproducción devuelve columnas base más propuestas sin modificar la base. Evidencia gráfica existente disponible. |
| R3-4. Explicaciones gráficas incompletas | **Límite declarado** | Mismo límite de R1-8. |
| R3-5. Evidencia móvil insuficiente | **Límite declarado** | Mismo límite de R1-10. |

**(e) Hallazgos por gravedad**

1. **ALTO — Una edición o reparación reconstruye tramos ajenos al cambio. BLOQUEA MVP.**

   **Dónde:** [index.html:444](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:444), [index.html:369](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:369) y [index.html:763](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:763).

   **Reproducción:** partir de `proyecto.ejemplo()`; extender el recinto en Y de 3 a 5,32 m, incluidas columnas; marcar el muro norte como divisorio; dejar los tramos sur en `[0; 0,98]` y `[2,02; 3]`, con puerta `[1; 2]`. Contorno exterior: `[-0,06; -0,06]` a `[3,06; 5,38]`.

   Abrir y guardar las medidas del divisorio **sin cambiar ningún campo** ejecuta `m.origen = "usuario"`. Eso rompe la firma y reconstruye también el muro sur, rellenando ambas juntas. Reproduje `popOk()` real: **sin bloqueos**, y la API cambia de **1,96 < 1,98016** a **2,00 ≥ 1,98016**.

   También ocurre al reparar un duplicado de otro muro: la propuesta no anuncia el relleno.

   **Cambio propuesto:** conservar las piezas originales por elemento y modificar exclusivamente las afectadas. Una tolerancia para considerar piezas conectadas no autoriza aumentar su longitud. Mostrar y aceptar cualquier normalización geométrica antes de aplicarla.

2. **ALTO — Cambiar columnas no invalida las cargas importadas dependientes de ellas. BLOQUEA MVP.**

   **Dónde:** [index.html:327](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:327), [index.html:331](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:331) y [global_pe.py:52](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/global_pe.py:52).

   **Reproducción:** ejemplo de un piso trasladado a Huancayo, S1, con seis columnas de 15 × 15 cm y `cargas.columnas_m2["1"]=0.135`. Cargas: `kk_industrial`, mortero `1:4`, tarrajeo 0,01 m, alturas libre/entrepiso 2,4/2,6 m, cubierta liviana 0,5 kPa, acabado 0 y `otros_kN=80`.

   Aumentar una columna a **60 × 60 cm** deja `intacto=true`, `pendientes=[]` y `bloqueos=[]`. Sigue enviando **0,135 m²**, aunque las secciones suman **0,4725 m²**.

   Con cargas antiguas, el chequeo X presenta **48 kN frente a 46,969708 kN**, condicionado. Actualizando únicamente ese campo, la demanda pasa a **48,387208 kN** y el resultado a **no_concluyente**.

   **Cambio propuesto:** incluir columnas y secciones en las dependencias de `cargas`; exigir actualización o reconfirmación específica. Si se deriva su área, hacerlo mediante un script del motor.

3. **MEDIO — `rechazos()` puede recomendar corregir geometría válida. LÍMITE DECLARABLE.**

   **Dónde:** [index.html:508](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:508).

   **Reproducción:** dos pisos con espesores de **12 y 8 cm**; en el segundo, muros paralelos en `y=3,00` y `y=3,10`. `proyecto.validar` devuelve **0 errores**, pero el front usa 12 cm para ambos pisos y anuncia solape, proponiendo «mueva, alargue o borre uno».

   El archivo intacto puede fijarse porque se consulta al servidor, pero el diagnóstico de reparación es incorrecto.

   **Cambio propuesto:** usar espesor por piso y las piezas efectivamente exportadas. Mientras tanto, deshabilitar esa reparación para geometrías importadas no representables y declarar esa restricción.

4. **MEDIO — La anotación de datos quitados no sobrevive al guardado. LÍMITE DECLARABLE.**

   **Dónde:** [index.html:335](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:335) y [index.html:398](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:398).

   **Reproducción:** abrir un proyecto con vigas de cimentación, cambiar altura, pulsar «Quitar esos datos», guardar y reabrir. `arch.quitados` contiene la anotación durante la sesión; no aparece en `proyecto`, `supuestos` ni `extra`. Al reabrir queda `[]`.

   **Cambio propuesto:** persistir el registro de exclusiones en el archivo y hacerlo visible al reabrir. Hasta entonces, aclarar que la anotación solo dura durante la sesión.

5. **MEDIO — La cobertura gráfica no alcanza cada criterio desfavorable. LÍMITE DECLARABLE.**

   **Dónde:** [index.html:900](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/web/index.html:900), [servidor.py:549](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:549).

   **Comprobación:** los hallazgos sin ubicación estructurada conservan texto y carecen de «Ver por qué». Está declarado.

   **Cambio propuesto:** mantener ese alcance visible para la demo; ampliar después las ubicaciones estructuradas que devuelve el motor.

6. **MEDIO — Uso autónomo en celular sin acreditar. LÍMITE DECLARABLE.**

   **Dónde:** [probar_e2e.py:70](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/probar_e2e.py:70).

   **Comprobación:** dibujo con ratón, pulsación larga inyectada y capturas a 375 px. No hay zoom ni desplazamiento táctil del plano.

   **Cambio propuesto:** mantener acompañamiento explícito; antes de entregar a propietarios, probar selección, medidas, teclado y comprensión con una persona no técnica en teléfono real.

7. **BAJO — La interfaz conserva límites que contradicen el importador actual. LÍMITE DECLARABLE.**

   **Dónde:** [textos.json:102](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/textos.json:102), [README.md:232](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/README.md:232).

   **Comprobación:** el catálogo todavía afirma que no se puede abrir carga y divisorio separados por un vano; el límite siguiente explica que ahora se conservan. El README mantiene instrucciones antiguas bajo una nota que las sustituye.

   **Cambio propuesto:** dejar una única descripción vigente y trasladar las anteriores a un historial claramente separado.

VEREDICTO: NO ADECUADO — editar o reparar puede aumentar silenciosamente la longitud evaluada, y cambiar columnas permite confirmar cargas desactualizadas