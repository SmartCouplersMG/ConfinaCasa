El visor tiene una base útil, pero corregiría primero tres riesgos: **el panel invade la pantalla móvil, el 3D identifica incorrectamente las columnetas existentes y algunas presentaciones pueden comunicar un cumplimiento que los datos no respaldan**.

Revisión estática de [visor_plantilla.html](/C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/05_demo/plano_usuario_12x10/visor_plantilla.html), contrastada con `visor.html`, `revision.json` y `revisar.py`. Confirmé que ambos HTML coinciden al sustituir los datos. No modifiqué archivos ni ejecuté el generador. Las dimensiones y contrastes indicados son calculados; no constituyen una prueba visual en navegador.

**1. Las 10 mejoras de mayor impacto**

Los números indican **prioridad global**, aunque las mejoras están agrupadas por categoría. Todas pueden realizarse dentro del HTML, sin nuevas dependencias ni cambios al contenido de `NORMAS`.

**(a) Visual**

**Prioridad 1 — Reservar espacio real para el visor en móvil.**

- **Problema:** `#p` —líneas 28–29— utiliza ancho de contenido más 28 px de relleno. A 375 px, ocupa 371 px y empieza en x = 12: termina en **383 px**, fuera de pantalla. En escritorio termina en x = 420, mientras `#plan` empieza en 400. La media query de la línea 12 solo expande el SVG; el panel sigue encima.
- **Por qué importa:** en celular, leer resultados y explorar la vivienda compiten por prácticamente la misma superficie.
- **Cambio mínimo:** aplicar `box-sizing:border-box` al panel. Bajo 800 px, colocarlo como panel inferior, plegable, con una altura limitada; reservar la parte superior para `#c` y `#plan`. Adaptar `resize()` —línea 86— a las dimensiones de `#c`, porque actualmente siempre usa las de la ventana. Recentrar también la cámara móvil: el desplazamiento de la línea 83 está pensado para el panel lateral.

```css
#p { box-sizing: border-box; }
```

Esta regla corrige el desbordamiento del contenedor; la separación entre panel y dibujo requiere además el ajuste móvil descrito.

**Prioridad 2 — Corregir la identificación de columnetas originales en 3D.**

- **Problema:** la línea 108 guarda claves con cuatro componentes, `[x,y,bx,by]`; la línea 129 consulta claves con dos, `[x,y]`. Ninguna coincide: **todas las columnetas reciben el material de “nueva”**, incluso en Original.
- **Por qué importa:** invalida visualmente la comparación principal de la demo. El SVG sí compara por coordenadas —línea 325—, de modo que ambas vistas discrepan.
- **Cambio mínimo:** construir el conjunto con coordenadas:

```js
const orig = new Set(D.col_orig.map(([x, y]) => [x, y].join()));
```

Con los datos actuales, Original debería mostrar 17 existentes; Propuesto, esas 17 más 30 nuevas.

**Prioridad 6 — Hacer legibles las anotaciones sin mostrar todas simultáneamente.**

- **Problema:** `#plan .tr/.tp/.td/.tc` —líneas 24–26— se escalan con el `viewBox`. A 375 px, los nombres de habitaciones alcanzan como máximo **6,6 px**, las cotas **4,6 px** y “DINTEL” **3,3 px**. En 3D, `.lbl` usa `white-space:nowrap` y se generan juntos nombres, puertas y fallas —líneas 38, 122, 137–140—, sin resolver colisiones.
- **Por qué importa:** aumentar la cantidad de información reduce aquí la capacidad de leerla; las etiquetas largas pueden tapar el elemento que explican.
- **Cambio mínimo:** añadir controles independientes para nombres, cotas y detalles. Mantener las fallas visibles por defecto; ocultar las descripciones largas de puertas hasta seleccionarlas. Sacar el título largo del pie del SVG —líneas 337–338— a un texto HTML que pueda envolver líneas. Combinarlo con el zoom de prioridad 8: subir indiscriminadamente la fuente del SVG produciría más solapamientos.

**(b) Interacción**

**Prioridad 7 — Comunicar selección, foco y cambios a tecnologías de asistencia.**

- **Problema:** los botones de las líneas 57–58 expresan selección exclusivamente con `.on`; `panel()` y `ponVista()` solo cambian la clase —líneas 170 y 341—. El SVG no tiene nombre ni descripción accesible.
- **Por qué importa:** un lector de pantalla puede activar los botones, pero no conocer claramente cuál está seleccionado ni qué resultado cambió.
- **Cambio mínimo:** conservar los botones nativos y añadir `aria-pressed`, grupos con nombre y foco visible. Añadir una breve descripción accesible del dibujo y un resumen textual actualizado con `role="status"`. No convertir todo `#res` en una región viva: anunciaría tablas y párrafos completos.

```css
button:focus-visible, summary:focus-visible {
  outline: 3px solid #005fcc;
  outline-offset: 3px;
}
.tabs button { min-height: 44px; }
```

Actualmente **no se elimina el foco nativo**; la mejora es hacerlo consistente. Los 44 px son una recomendación cómoda para táctil, no el mínimo general de WCAG 2.2 AA, que establece 24 px con excepciones. [Referencia W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum).

**Prioridad 8 — Incorporar “Acercar”, “Alejar” y “Restablecer vista”.**

- **Problema:** el 3D depende de `OrbitControls` —línea 83— sin instrucciones ni recuperación visible; el SVG tiene un `viewBox` fijo —línea 54— y carece de navegación propia.
- **Por qué importa:** en móvil el plano completo es ilegible, y una cámara desplazada durante la demo puede resultar difícil de recuperar. Los gestos tampoco son descubribles para todos.
- **Cambio mínimo:** tres botones nativos. En SVG, modificar/restaurar el `viewBox`; en 3D, ajustar la distancia y restaurar posición y objetivo. Mostrar una ayuda breve, específica para la vista. Los botones ofrecen también una alternativa de teclado al zoom gestual.

**Prioridad 9 — Conectar cada falla con su posición en el dibujo.**

- **Problema:** la tabla —líneas 154–157— muestra identificadores como `dorm1-der`, pero no permite localizar el tramo. Las fallas se dibujan en 3D —líneas 132–137—; `dibujarPlanta()` no representa esas mismas fallas de separación, aunque la leyenda general sigue anunciándolas.
- **Por qué importa:** el propietario no puede traducir fácilmente una fila técnica a un lugar de su vivienda. Cambiar de vista puede hacer desaparecer visualmente el problema.
- **Cambio mínimo:** añadir un botón “Ver tramo” por fila y un estado `tramoSeleccionado`. Reutilizar las coordenadas que ya calcula el 3D para resaltar el tramo en SVG y centrarlo. Mostrar un identificador corto común en tabla y dibujo; distinguir la selección y la falla mediante trazo o marcador, además de color.

**(c) Orden y jerarquía de la información en el panel**

**Prioridad 3 — Abrir con un resumen de alcance y resultados.**

- **Problema:** `#res` comienza con límites normativos —línea 153—; los supuestos y “Pre-chequeo: no reemplaza al ingeniero” aparecen al final —líneas 66 y 172–173—. “Todos los tramos cumplen” —línea 157— puede interpretarse como aprobación de la vivienda.
- **Por qué importa:** para una audiencia no técnica, el primer mensaje condiciona la interpretación del resto.
- **Cambio mínimo:** antes del detalle, mostrar esquema activo, resultados separados y alcance. Con los datos actuales:

  > **Propuesto · pre-chequeo**  
  > Separación: 0 de 51 tramos con falla.  
  > Densidad: cumple los requisitos evaluados en los escenarios mostrados.  
  > Pórtico pendiente de diseño por el ingeniero.

  En Original serían **6 de 23 tramos con falla**. Cambiar la frase general por “Sin fallas de separación en los tramos evaluados”. Mantener visibles los escenarios geográficos y dejar las fórmulas en el detalle.

**Prioridad 4 — Dejar de presentar desigualdades falsas en densidad.**

- **Problema:** las líneas 159 y 162 insertan siempre `≥`, independientemente del resultado. En Original, Colombia con losa termina mostrando valores equivalentes a **14,95 y 16,50 ≥ 30,00 m**, junto a “no cumple”.
- **Por qué importa:** el símbolo contradice los números. Además, una sola expresión para X e Y dificulta saber qué dirección falla.
- **Cambio mínimo:** sustituir esa expresión por columnas **Dirección / Disponible / Requerido / Estado**. Mostrar X e Y por separado y tomar el requerido correspondiente a cada dirección. Para Perú, identificar la magnitud como razón sin unidades; para Colombia, longitud en metros. No cambiar cálculos ni requisitos.

**Prioridad 5 — Identificar que la aplicación descrita en NORMAS corresponde a Propuesto.**

- **Problema:** `normasHTML()` se ejecuta una sola vez —línea 261— y siempre presenta `apl` como “En este plano” —línea 255—. Al seleccionar Original permanecen frases como “Ningún tramo la supera” y “Todo el perímetro queda confinado” —líneas 183, 194 y 215—.
- **Por qué importa:** el panel puede mostrar seis tramos con falla mientras la explicación contigua describe una propuesta corregida.
- **Cambio mínimo:** conservar íntegros los textos y numerales. Añadir un rótulo de presentación: **“Las aplicaciones descritas a continuación corresponden al esquema Propuesto”**. Cuando esté seleccionado Original, hacerlo especialmente visible y diferenciar visualmente el bloque de aplicación del texto normativo. No generar nuevas conclusiones dentro de `NORMAS`.

**Prioridad 10 — Reducir el recorrido antes de llegar a la información relevante.**

- **Problema:** resultados, baño, secciones y seis puertas se concatenan en `#res` —líneas 153–167— antes de las normas y los supuestos. Los controles superiores desaparecen al desplazar el panel.
- **Por qué importa:** cambiar de esquema mientras se consulta una norma exige volver arriba; las decisiones arquitectónicas compiten con los hallazgos estructurales.
- **Cambio mínimo:** mantener visibles los selectores en una cabecera del panel y ordenar el contenido así: resumen → incidencias → detalle de comprobaciones → cambios propuestos → normas. Usar `<details>` para secciones, baño y puertas, conservando el contenido. Mostrar los supuestos esenciales arriba y su explicación completa en un desplegable.

**2. Otros problemas de funcionamiento y accesibilidad**

| Hallazgo | Evidencia e impacto | Ajuste pequeño |
|---|---|---|
| **Las líneas del vidrio quedan tapadas en planta** | Líneas 310–311: primero se dibujan las dos líneas `.vid` y después el rectángulo `.alf`, cuyo relleno es blanco. Con las dimensiones actuales, el rectángulo cubre ambas líneas. | Dibujar primero `.alf` y después `.vid`. |
| **El umbral visual parece un requisito normativo** | `LUZ_MAX = 4.50`, línea 274, está documentado como umbral visual; la leyenda de la línea 59 no explica esa condición. | Añadir “umbral visual de revisión” junto a la leyenda, conservando el valor. Diferenciarlo de los resultados normativos. |
| **Estados gráficos con poca diferenciación** | Naranja `#e08a00` sobre blanco: contraste aproximado **2,69:1**. Los rojos de columneta y falla son muy próximos; los fondos de paño normal y advertido tienen aproximadamente **1,11:1** entre sí. | Añadir borde oscuro a elementos nuevos y un marcador/trama a advertencias. Mantener texto explícito del estado. |
| **Trazos excesivamente finos en celular** | `.cota`, línea 22: `.01` unidades equivale como máximo a **0,25 px** a 375 px de ancho. | Para cotas y anotaciones, usar grosor en pantalla con `vector-effect:non-scaling-stroke`; no engrosar indiscriminadamente toda la geometría. |
| **Renderizado continuo aunque se muestre SVG** | La línea 348 sigue ejecutando ambos renderizadores; la línea 278 únicamente oculta sus elementos. | Al entrar en planta, detener el bucle y reactivarlo al volver a 3D. |
| **Coste elevado en pantallas de alta densidad** | `setPixelRatio(devicePixelRatio)`, línea 79, no tiene límite. A DPR 3 se procesan nueve veces los píxeles de DPR 1 para igual tamaño CSS. | Empezar con `ren.setPixelRatio(Math.min(devicePixelRatio, 2))`. |
| **Sin recuperación visible ante fallo de inicialización** | Las importaciones y `new THREE.WebGLRenderer()` —líneas 69–78— preceden a la construcción del panel. Si fallan, pueden quedar controles sin funcionalidad y resultados vacíos. | Incluir un mensaje HTML inicial y un error visible. Separar la inicialización de resultados/SVG de WebGL para conservar una alternativa cuando falle el 3D. |

Dos precisiones sobre accesibilidad:

- **El contraste del texto principal no exige rehacer la paleta.** Sobre blanco, `#666`, el rojo de error y el verde de éxito alcanzan aproximadamente **5,74:1**, **5,44:1** y **5,39:1**. Superan el umbral de 4,5:1 para texto normal; el problema más marcado está en tamaño, símbolos y elementos gráficos. [Referencia W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
- **Los solapamientos exactos y el rendimiento quedan pendientes de prueba visual.** El código no evita colisiones de etiquetas, pero su posición concreta depende de cámara y pantalla. Tampoco sería correcto afirmar una tasa de cuadros sin medirla.

**3. Qué NO cambiar**

- **La combinación 3D + SVG:** permite explicar espacialmente la propuesta y consultar una representación técnica precisa.
- **La comparación Original/Propuesto sobre los mismos datos:** es el hilo conductor más potente para la demo; necesita corregir la codificación visual.
- **La paleta clara y las fuentes del sistema:** favorecen la lectura y evitan dependencias innecesarias.
- **Los controles nativos `<button>` y `<details>`:** proporcionan una buena base de teclado y accesibilidad.
- **La distinción entre corte y elementos superiores discontinuos**, las cotas a ejes y las unidades explícitas.
- **Los numerales, textos, páginas y marcas de procedencia de NORMAS:** conservarlos íntegros; corregir únicamente su contexto y presentación.
- **El HTML con datos incrustados y three.js versionado:** adecuado para esta demo. No hace falta introducir un framework, una biblioteca de interfaz ni nuevos paquetes.