# Front v2 — propuesta

Borrador de Claude (30-nov-2026), por aprobar. Rehace el editor y los resultados de la v1 según el pedido de Sergio y las dos
revisiones de Codex (`../REVISION_CODEX_FRONT.md` y `REVISION_CODEX_V2.md`). La v1 (`../prototipo.html`) no se tocó.

- Prototipo: `prototipo_v2.html` (un archivo; se abre en el navegador; el 3D necesita internet para cargar Three.js).
- Respuestas del motor para el ejemplo: `python -X utf8 03_diseno/front/v2/generar_muestra.py` (las escribe dentro del HTML).
- Prueba: `python -X utf8 03_diseno/front/v2/probar_v2.py` → `evidencia/` (55 comprobaciones, capturas y JSON validados).

## 1. Principios

- El LLM lee, explica y propone. Toda cifra, estado, etiqueta, dictamen y comparación llega del servidor (Python).
- Nunca se dice «su casa cumple». Lo no comprobado se ve siempre. Un estado que el front o el generador no conocen da un error
  visible; nunca hereda una etiqueta o un color favorable.
- Nada se corrige ni se supone en silencio: la reparación se propone y se acepta; cada dato es una respuesta del usuario o «No sé».
- Editar después de fijar anula el fijado y deshabilita los resultados. Cada respuesta del servidor lleva la versión de lo
  evaluado; una respuesta atrasada se descarta y se avisa.
- El prototipo no calcula resultados: muestra **respuestas reales del motor congeladas** para la casa de ejemplo, buscadas por la clave
  del proyecto exportado. Si el plano ya no es el del ejemplo dice «no hay respuesta del motor» y no muestra nada.

## 2. Pantallas y recorrido

Una sola pantalla de trabajo: plano (o 3D) a la izquierda, pestañas a la derecha y chat siempre disponible.

| Paso | Pestaña | Qué hace el usuario | Llama a |
|---|---|---|---|
| 0 | Inicio | País (nunca los dos), ejemplo, en blanco o foto | `/api/leer` (pendiente) |
| 1 | Plano | Dibuja o corrige muros, puertas, ventanas y columnas; repara | `/api/reparar` |
| 2 | Datos | Responde tarjetas guiadas (con «No sé»); confirma el contorno de losa | `/api/catalogo` |
| 3 | Fijar | Marca «están todos los vanos», nombre, Fijar | `/api/validar`, `/api/confirmar` |
| 4 | Resultados | Dictamen, tablero por elemento, hallazgos, «Ver por qué», plano y 3D | `/api/evaluar` |
| 5 | Mejora | Ve la alternativa, la hace evaluar, acepta o rechaza | `/api/proponer` |
| — | Chat | Pregunta; el asistente pide lo que falta y puede invocar herramientas | `/api/preguntar` |

Tras cualquier edición, los botones de Resultados, «Ver por qué», «Ver en 3D» y la alternativa quedan deshabilitados; solo
queda «Fijar de nuevo». Un «Ver por qué» abierto se cierra.

## 3. Modelo de dibujo

- **Nudos y muros.** Un muro son dos clics. Los nudos se comparten: mover un nudo mueve sus muros **y la columna que esté en él**,
  igual si se arrastra que si se cambia por cota (coordenada del nudo, longitud o ángulo del muro): una sola operación, `mueveNudo`.
- **Ajuste**, en este orden: nudo existente → punto sobre un muro (lo parte ahí y lo avisa) → ángulo de 0°, 45° o 90° (±6°) con
  longitud a la grilla de 5 cm → grilla. Mientras se dibuja se ven longitud, ángulo y a qué se ajustó.
- **Cotas editables.** Clic en la cota o clic derecho: número completo validado («4/2» se rechaza). Un campo que no se toca
  conserva su valor exacto, no el redondeado que se muestra.
- **Puertas y ventanas.** Un clic sobre un muro la coloca y la asigna a ese muro. Se desliza sin salirse ni pisar otro vano. Clic
  derecho (celular: mantener pulsado) abre ancho, alto, alféizar y distancia. Un vano nuevo queda «sin confirmar» hasta guardar
  sus medidas.
- **«Están todas las puertas y ventanas»** se desmarca sola al crear o borrar un vano, copiar muros al otro piso o aplicar una reparación.
- **Columnas a mano** (los dos países): «+ Columna», un clic da la posición (se pega a los nudos) y el usuario escribe los dos
  lados. No se supone ninguna sección; sin sección la columna bloquea el fijado. Las secciones se muestran con un decimal en cm.
- **Reparación** (`planReparacion`, determinista; en el producto, Python con el mismo contrato): nudos casi coincidentes (≤ 8 cm) →
  muros nulos o repetidos → muro que pasa por un nudo sin unirse, que incluye solapes (≤ 5 cm) → cruces sin nudo → tramos en línea.
  Muestra la lista y el plano antes (rojo) / después (verde); aplica solo al aceptar. El chat la invoca como `reparar_geometria`.
- **Muros inclinados.** Se pueden dibujar y ver en 3D, pero **bloquean el fijado**: «el motor todavía no evalúa muros inclinados:
  enderécelo o quítelo para revisar». No se exportan ni se evalúan, y el botón de exportar se deshabilita. Evaluarlos exige una
  decisión normativa y geometría estructurada en el motor: queda fuera del evento.

Simplificaciones del prototipo: la reparación se acepta entera; no hay zum ni paneo; no se arrastra un muro completo.

## 4. Contorno de losa y techo

- El plano dibuja, por nivel, el rectángulo punteado de la losa que va sobre ese piso: **borde exterior** de los muros (ejes más
  medio espesor), con sus dimensiones y su área. Entrepiso: envolvente de los dos pisos; techo: envolvente del último.
- La tarjeta pregunta por **esas medidas concretas**. Al responder «Sí» se guarda la geometría confirmada.
- Si después se mueve un nudo o cambia el espesor, la confirmación se anula: el rectángulo pasa a «sin confirmar», el fijado se
  bloquea hasta confirmarlo de nuevo, y mientras tanto no se exporta.
- Lo que se exporta en `diafragmas` son exactamente los números dibujados (probado: 6,12 × 8,12 m en el ejemplo).
- Límite: solo rectángulos. Con «No» (voladizos, vacíos, planta en L) el contorno no se envía y el motor reporta el dato que falta.

## 5. Preguntas guiadas

| Tarjeta | Va al `proyecto` como | Si «No sé» |
|---|---|---|
| Sistema, uso, ubicación, pisos, altura libre, espesor | `tipologia`, `uso` (+ A4), `ubicacion`, `pisos`, `niveles` | Bloquea el fijado y explica por qué |
| Cubierta (liviana a un agua, a dos aguas, losa) | `tipo_cubierta` y T3 (CO); las aguas solo para el 3D | No se envía |
| Contorno (§4) | `diafragmas`, solo con la confirmación vigente | No se envía |
| Cimentación: tipo | Una línea en `supuestos` (sale en el informe) | No se envía |
| Cimentación: medidas de la viga | `cimentacion` (CO), solo con vigas corridas o ciclópeo | No se envía |
| Suelo | `perfil_suelo` (PE, si hay estudio) | PE: el motor devuelve «no evaluable» |
| Tipo de ladrillo | **No cabe en el formato** | — |
| Preguntas del catálogo CO (10 de 12; A4 y T3 se derivan) | `declaraciones` | `falta_dato` |

Con **zapatas aisladas** no se piden ni se envían medidas de viga: la tarjeta dice que esta revisión no cubre ese tipo y que
debe verlo un ingeniero, y queda anotado en el informe. Responder todas las tarjetas no garantiza que todos los chequeos
tengan sus datos (paños de losa, vigas, viviendas del programa no se capturan todavía); la pantalla de Fijar lo dice.

## 6. Resultados

1. **Resultado general:** texto fijo del servidor, nota del país, «De 81 requisitos, la app no comprueba completos N», quién fijó,
   huella y versión del motor.
2. **Tablero por elemento:** cimentación, muros, columnas, vigas, losa, cubierta y «alcance, ubicación y vecinos», con semáforo
   con texto. Al abrir una ficha: sus hallazgos y todos sus requisitos por estado.
3. **Hallazgos:** título, qué compara el chequeo, dato del motor, fuente, «qué hacer» y los botones Ver por qué, Ver en el plano, Ver en 3D.
4. Chequeos que no corrieron, avisos del motor, informe descargable. Viguetas: «pendiente del backend».

Catálogo de estados (en `generar_muestra.py`; el generador se detiene con uno desconocido):
rojo = hallazgo, bloquea, no_cumple_requisito · ámbar = deriva, falta_dato, dato_faltante, sin_liberar, no_concluyente, no_evaluado,
**condicionado**, **no_evaluable** · gris = cumple_parcial, ingeniero, especificado, declarado · verde = cumple, cumple_requisito, no_aplica.
Estados globales: con_hallazgos y fuera_de_alcance en rojo; verificacion_incompleta, requiere_ingeniero, no_concluyente y
no_evaluable en ámbar; sin_hallazgos_en_lo_automatico y sin_hallazgos_en_lo_revisado en gris (nunca en verde).

Causas que se muestran por separado, cada una con su explicación y su acción:

| Causa | De dónde sale |
|---|---|
| Muro del 2.º piso sin muro confinado debajo | `co_continuidad_E13411.datos.causa = sin_muro_confinado_debajo` |
| Muro del 2.º piso que se reduce más de la mitad | `…causa = reduccion_mayor_a_la_mitad` |
| Columna que falta | `co_columnas.datos.faltan`, punto donde el proyecto no tiene columna |
| Columna del 2.º piso sin columna debajo | `co_columnas.datos.faltan`, punto donde el proyecto sí tiene columna (el motor la excluyó) |

### «Ver por qué»: la comparación que hace el chequeo, sobre la casa del usuario

Cada explicación dice **qué compara** el chequeo y **para qué sirve**, dibuja esa comparación con los tramos y cifras que dio
el motor, y aclara que es un dibujo ilustrativo y que la revisión no calcula cómo se comportará la casa en un sismo. No hay
casa moviéndose, giros ni deformaciones. Los textos son un **borrador sin aprobar** (`TEXTOS`).

| Hallazgo | Qué se dibuja | Datos del motor que usa |
|---|---|---|
| Longitud (CO) o densidad (PE) por dirección | En verde los tramos que el motor sumó; en gris punteado los excluidos, con su motivo; barra cuentan / mínimo | `res.muros_regla` (`cuenta`, `motivo`, coordenadas) y `regla.detalle` |
| Simetría | Rectángulo de la planta, sus muros en verde, centro del rectángulo y centro de las longitudes; barra distancia / máximo | `co_simetria_E362.datos`: `muros`, `centro_longitudes`, `centro_rectangulo`, `B`, `rect` |
| Un solo plano | Muros que cuentan en verde y los de la línea más cargada en rojo; barra línea / mitad del total | `co_mismo_plano_E363.datos`: `muros`, `muros_plano`, `eje_plano`, `suma_plano`, `total` |
| Separación de columnas | El tramo que más se pasa, con sus extremos y **sus** cifras; lista de todos los tramos con su piso | `co_separacion_columnas_E433.datos` / `pe_separacion_columnas_201b.datos` y `co_columnas.datos.separaciones` |
| Columna faltante | Aros en los puntos sin columna | `co_columnas.datos.faltan` |
| Columna del 2.º piso sin columna debajo | Aros en esas columnas, con el piso 1 de fondo | `co_columnas.datos.faltan` + columnas del proyecto |
| Muro sin muro confinado debajo / reducción | Tramos en rojo sobre el piso 1 de fondo | `co_continuidad_E13411.datos.causa` y el tramo `muro~n` de `muros_regla` |

Ya no se extrae nada de los textos del motor con expresiones regulares. El generador comprueba que lo que pinta coincide con
lo que el motor sumó (longitud en verde = `tiene`; centros coherentes con `valor`). Un chequeo sin `datos` (por ejemplo
`co_aberturas` o `pe_continuidad_17b`) conserva su hallazgo, pero sin animación o con la causa por omisión, y se dice.

## 7. Chat

Panel lateral en escritorio (fijo desde 1280 px), hoja inferior en celular. Sin modelo conectado: respuestas de muestra rotuladas,
pasadas por el `asistente.verificar` real, con cita que abre la ficha de la fuente; `ABSTENCION` y `FALLBACK` son los textos reales.
«¿Mi casa está bien?» pega el bloque «Resultado del motor» tal como sale de `Sesion.evaluar_vivienda` y después la abstención.
Los mensajes con resultados de una versión anterior quedan marcados.

## 8. Vista 3D

Three.js r128 (cdnjs) + OrbitControls (jsdelivr). En sólido: muros con sus vanos, columnas con sección, losas con el contorno
confirmado, cimentación con medidas dadas, hallazgos y columnas propuestas. En **malla gris, con la etiqueta «sin definir /
ilustrativo»** y un botón para ocultarlo: vigas de amarre, cimentación sin medidas, techo liviano (pendiente y alero), losa sin
contorno confirmado y columnas sin sección. La etiqueta dice que no es una solución constructiva.

## 9. Propuesta de mejora y su bucle con el motor

1. Tras evaluar, el servidor devuelve la alternativa: columnas con posición (`proponer_columnas`) y sección
   (`chequeos_co.seccion_propuesta`, redondeo a 5 mm). Con muro de 12 cm salen 17 × 12 y 12 × 17 cm.
2. El usuario la ve como capa sobre el plano y en 3D, puede quitar columnas o editar secciones.
3. «Evaluar esta alternativa»: la petición lleva la **revisión de la alternativa**, la **clave de la base** y la **clave del
   candidato**. La respuesta solo se muestra si las tres siguen siendo las vigentes; si el usuario editó mientras esperaba,
   se descarta. Toda edición de la alternativa borra el resultado anterior.
4. La comparación la hace el servidor por identificador estable (chequeo + ámbito: piso y dirección, muro del editor, punto o eje),
   con cinco estados: **resuelto** (solo si el motor lo evaluó y pasó), **persiste**, **empeora**, **nuevo** y **ya no evaluable**.
   Cada fila muestra el antes y el después que dio el motor.
5. **Aceptar** vuelve a comprobar que el resultado en pantalla corresponde a la alternativa actual; si no, se rechaza y se pide
   evaluar de nuevo. Al aceptar, columnas y secciones pasan a ser datos confirmados por el usuario y hay que fijar de nuevo.
6. Ideas del LLM (alargar un muro, achicar una ventana): mismo paso 3; mientras no se evalúen llevan «sin evaluar por el motor».
7. **Perú:** «Propuesta de columnas no disponible para Perú»; las columnas se añaden a mano.

Resultado real con el ejemplo (42 columnas): 6 resueltos (longitud en Y de los dos pisos y cuatro muros con continuidad), 5 persisten
(longitud en X: 13,70 de 16,56 m y 7,00 de 8,28 m; tres muros sin muro confinado debajo) y 8 nuevos, que antes no se podían
evaluar (simetría, un solo plano, una separación de 3,90 m y cuatro columnas del 2.º piso sin columna debajo).

## 10. Modelo de datos del editor y traducción a `proyecto`

```
editor = {pais, rev, datos{…tarjetas, contorno: {nivel: [x0, y0, x1, y1]}}, decl{…}, vanosRev,
  nudos:    [{id:"N3", piso, x, y}],
  muros:    [{id:"M7", piso, a:"N3", b:"N4", est, origen}],
  vanos:    [{id:"V2", muro:"M7", tipo, d, w, alto, alf, origen, conf}],   # d = distancia desde el nudo a
  columnas: [{id:"C1", piso, x, y, bx, by, origen}]}
```

**Editor → `proyecto`** (`exportar()`, probado contra `proyecto.py validar`): cada muro recto sale partido por sus vanos
(`M7.1`, `M7.2`…); un vano sin confirmar sale `sin_cota` y el validador lo rechaza; los inclinados no se exportan (bloquean
antes). Junto al proyecto viaja el **mapa** `{id del proyecto → id del editor}` (los tramos `muro~n` del motor se resuelven
quitando el sufijo), y el editor conserva lo que no cabe en el formato (alféizar, ladrillo, aguas, tipo de cimentación).

**`proyecto` → editor** (lector o proyecto guardado): **falta**; no está en el prototipo ni probado.

## 11. Contrato API (sin estado; JSON)

Toda petición lleva `{pais, esquema, revision}` y toda respuesta `{peticion, revision, huella_entrada, version_motor}`.
El front descarta la que no corresponde a la versión vigente.

| Ruta | Entrada | Salida | Con qué se cubre | Qué falta |
|---|---|---|---|---|
| `POST /api/reparar` | editor | pasos (texto, antes, después, manual) y editor reparado | — | Portar `planReparacion` a Python con casos; `proyecto → editor` |
| `POST /api/validar` | proyecto | errores, avisos | `proyecto.validar` | — |
| `POST /api/confirmar` | proyecto, por | proyecto confirmado | `proyecto.confirmar` | — |
| `POST /api/evaluar` | proyecto confirmado + mapa | estado, textos, conteo, tablero, hallazgos con ubicación y datos de «por qué», informe | `proyecto.evaluar`, `flujo.a_json` (con `muros_regla`, `datos` por chequeo y `avisos_conversion`), `informe.generar`, `requisitos_co` | Mover a `motor/` el tablero, los hallazgos y el catálogo de estados; textos aprobados; `datos` en `co_aberturas` y `pe_continuidad_17b` |
| `POST /api/proponer` | proyecto confirmado; opcional: cambios, revisión de la alternativa | columnas con sección; si se pide, evaluación del candidato y comparación, con huella de base y de candidato | `plano.propuestas_de`, `seccion_propuesta` | Evaluar una copia sin atribuirle confirmación humana; mover `comparar()` a `motor/`; proponer la columna de abajo |
| `POST /api/preguntar` | país, pregunta, proyecto | texto, fuentes, herramientas usadas | `asistente.Sesion`, `responder`, `verificar` | Modelo conectado; orquestar las herramientas; fichas de fuentes |
| `GET /api/catalogo/{pais}` | — | preguntas, ubicaciones aprobadas, etiquetas y estados | `requisitos_co.catalogo`, tablas | Juntarlo en una función |
| `POST /api/leer` | foto o PDF | editor con origen por dato | — | Lector LLM |

Errores: 422 (validación), 409 (sin confirmar o cambiado), 400, 503, 500 sin resultado parcial.

## 12. Hallazgos del backend que salieron al construir esto

- Tras aceptar las 42 columnas quedan 4 columnas del 2.º piso (bordes de vanos) sin columna alineada debajo; `proponer_columnas`
  no propone la de abajo.
- `muros_regla` trae `L` y las coordenadas como texto de fracción ("5/2"); el front los convierte.
- `pe_continuidad_17b` y `co_aberturas` no traen `datos`.
- El formato `proyecto` no guarda alféizar, tipo de ladrillo, número de aguas ni tipo de cimentación (hoy va como texto en `supuestos`).
- Viguetas: sin función en el motor.

## 13. Recorte para el día del evento (5-dic), según la revisión de Codex

- **Conservar:** un plano ortogonal, los dos países, edición por cotas, vanos, contornos rectangulares confirmados, columnas
  conocidas (propuestas en CO, a mano en PE), evaluación real e informe.
- **Orden:** 3 horas para contrato, confirmación, versiones y resultados; 2 para edición y una lectura de imagen acotada;
  1 para una alternativa en Colombia; 2 para teléfono real, errores y ensayo.
- **Explicaciones:** dos vistas verificadas —longitud o densidad, y una separación concreta— con resaltado y barras. El resto
  de «Ver por qué» queda en el prototipo.
- **Posponer:** muros inclinados evaluables, chat abierto, varias alternativas, reparación en servidor, propuestas en Perú y
  viguetas. El 3D se mantiene solo con la capa «sin definir».
- **No recortar:** recuperación básica del proyecto, descarte de respuestas atrasadas, prueba en teléfono real y declarar
  motor, corpus y prototipos como componentes previos.

## 14. Decisiones que necesita Sergio

1. Textos de «qué compara», «para qué sirve» y «qué hacer» (`TEXTOS` en `generar_muestra.py`): revisarlos y aprobarlos.
2. Semáforo por elemento y reparto de requisitos (K1–K8 a columnas, K9–K14 a vigas; alcance y juntas en «general»).
3. Contorno de losa: ¿basta el rectángulo del borde exterior de los muros? Con «No» hoy no hay forma de dibujarlo.
4. Datos obligatorios: con «No sé» en ubicación, pisos, altura o espesor no se puede fijar. ¿De acuerdo?
5. Tolerancias de la reparación (8 cm entre nudos, 5 cm a un muro) y si debe aceptarse paso a paso.
6. Tipo de cimentación, ladrillo, alféizar y aguas: ¿se agregan al formato `proyecto`?
7. Muros inclinados: hoy bloquean. Admitirlos después exige decidir con respaldo normativo cómo cuentan.
