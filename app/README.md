# app/ — MVP: servidor y front

Capa HTTP delgada sobre `motor/` (FastAPI, un proceso, sin base de datos, sin estado entre peticiones).
El servidor **no calcula**: toda cifra, estado y dictamen sale de `motor/`. El LLM solo lee (`/api/leer`) y explica
(`/api/preguntar`). Perú y Colombia nunca se mezclan. Nunca se responde «su casa cumple».

## Arrancar

```
python -X utf8 app/arrancar.py            # puerto 8000 si está libre; si no, uno libre. Imprime la URL
python -X utf8 app/arrancar.py --red      # también desde el celular en la misma red (0.0.0.0)
python -X utf8 app/arrancar.py --puerto 8010
```

Abrir la URL que imprime. Equivale a `python -X utf8 -m uvicorn servidor:app --app-dir app --port 8000`.
El front es `app/web/index.html` (un archivo; nació como copia de `03_diseno/front/v2/prototipo_v2.html`, que no se toca).
Three.js r128 llega por CDN: la vista 3D necesita internet.
Un solo proceso (sin `--workers`). Lo pesado (motor, puerta, búsqueda) corre fuera del bucle de eventos y de una en una
(un candado): `GET /` y `/api/catalogo` siguen respondiendo mientras se evalúa. Medido con uvicorn real y 4 `/api/salud`
en curso: el catálogo y la página responden en unos 2 s (antes 20 s); la segunda `/api/salud` tarda 0,01 s (antes 5 s).

Pruebas (sin clave): `python -X utf8 app/pruebas_servidor.py` (servidor, sin red) y `python -X utf8 app/probar_e2e.py`
(punta a punta con Playwright en 1300 px y 375 px: levanta el servidor en un puerto libre, recorre el front real y compara el
estado global y el número de hallazgos que se ven con la respuesta de `/api/evaluar`; capturas en `app/evidencia/`).
Las dos terminan con código 0 solo si todo pasa.

## Front (`app/web/index.html`)

Ninguna respuesta congelada: si el servidor no responde hay un error visible y ningún resultado.

| Paso | Llama a |
|---|---|
| Inicio: país, ejemplo, en blanco, abrir proyecto, subir bosquejo | `/api/salud`, `/api/catalogo/{pais}`, `/api/leer` |
| Fijar | `/api/validar` → `/api/fijar` (guarda `confirmado` tal cual) → `/api/evaluar` |
| Resultados, «Ver por qué», fuente | respuesta de `/api/evaluar` (`tablero`, `explicaciones`), `/api/fuente` |
| Mejora (solo CO) | `/api/proponer` (automático tras evaluar) y `/api/alternativa` |
| Chat | `/api/preguntar` (con el proyecto si está fijado) |

- **Bucle de columnas:** proponer → el usuario quita o edita → (opcional) «Evaluar esta alternativa» sin tocar el plano →
  «Aceptar» las añade al plano con `origen: "usuario"` y una línea en `supuestos` → hay que fijar de nuevo → evaluar. Tras
  ese fijado el front pide a `/api/alternativa` la comparación entre el plano fijado anterior y ese plano + las columnas, y
  solo la muestra si el candidato es exactamente el plano fijado ahora (sin contar `supuestos`).
- **Guardar / abrir:** «Guardar proyecto» baja `{formato, proyecto, extra}`; `extra` lleva lo que no cabe en el formato
  (ladrillo, aguas, tipo de cimentación, alféizar, nombre). «Abrir» acepta ese archivo, un `proyecto.json` del motor o una
  lectura con la forma de `/api/leer`. Al abrir nunca queda fijado ni «vanos revisados».
- **Datos nuevos (CO):** `viviendas_programa` y `area_construida_conjunto_m2`. Columnas a mano con «+ Columna» en los dos países.
- **Sin modelo** (`/api/salud` → `modelo.conectado: false`): «Subir bosquejo» está deshabilitado y dice por qué; el chat
  trabaja en modo pasajes (resultado del motor + extractos literales).
- **Lo que no se captura** se ve en la tarjeta «Falta dato» de Resultados, con el motivo del motor, más la lista
  `textos.no_capturado`.
- La reparación del dibujo sigue siendo un programa fijo del navegador (no hay `/api/reparar`).

## Variables de entorno

| Variable | Efecto |
|---|---|
| `ANTHROPIC_API_KEY` | Si existe **y** está instalado el paquete `anthropic`, conecta el modelo del chat y el lector de bosquejos. Sin ella: el chat se abstiene (devuelve las fuentes) y `/api/leer` responde 503. Va en `.env` o en el entorno, nunca en un archivo del repo. El servidor no la lee, no la registra y no la devuelve: la toma el SDK. |
| `CHAT_PROSA` | Por omisión el modelo del chat **solo elige pasajes** y su redacción nunca se muestra. Con `CHAT_PROSA=1` se muestra además su redacción, filtrada por listas de frases que **no** son un cierre (ver REVISION_CODEX_SERVIDOR.md, hallazgo 1). |
| `MODELO_ASISTENTE` | Modelo del chat y del lector. Por omisión `claude-sonnet-5-5`. |
| `SECRETO_CONFIRMACION` | Opcional. Secreto con que se firma la confirmación. Sin ella se genera uno al arrancar y **al reiniciar el servidor hay que fijar de nuevo** (los proyectos fijados antes dan 409). Va en el entorno, nunca en un archivo del repo. |

`pip install anthropic` no está hecho en esta máquina (30-nov): hoy el servidor corre siempre con el modelo nulo.

## Sobre de las peticiones

- Todo `POST` JSON exige `Content-Type: application/json` (415 si no) y, si el navegador manda `Origin`, que sea el del
  propio servidor (403 si no): otra página no puede disparar las rutas.
- Campos opcionales en cualquier `POST` JSON: `revision` y `peticion` (entero o texto de hasta 64 caracteres). El servidor
  **no los interpreta**: los devuelve tal cual en la respuesta, también en los errores, para que el front descarte
  respuestas atrasadas. Además, toda respuesta de evaluación lleva `huella_entrada` y `version_motor`.
- No se admite ningún otro campo (400). En particular **no viajan** `mapa` ni `esquema` (el mapa editor → proyecto es
  del front) ni `pais` suelto (va dentro de `proyecto`, salvo en `/api/preguntar`).
- Ningún texto ni clave del proyecto puede llevar `<` o `>` (422), ni el nombre de quien fija: van al informe y a los
  mensajes de error.

## Endpoints

| Ruta | Entrada | Salida |
|---|---|---|
| `GET /` | — | `app/web/index.html`, tal cual |
| `GET /api/salud` | — | `version_motor`, puerta (reglas y métodos liberados, con motivos; en caché por versión del motor) y si hay modelo conectado |
| `GET /api/catalogo` · `GET /api/catalogo/{PE\|CO}` | — | Ver «Catálogo» |
| `GET /api/fuente?id=&pais=` | id de un pasaje | Ficha de un pasaje aprobado y publicable: `titulo`, `nivel`, `nivel_etiqueta`, `doc_id`, `pais`, `extracto`. 404 si no existe, no es publicable o es de otro país |
| `POST /api/validar` | `{proyecto}` | `errores`, `avisos` (incluye «ubicación sin fila aprobada»), `se_puede_fijar`, `fijado`, `huella_entrada` |
| `POST /api/fijar` (alias `/api/confirmar`) | `{proyecto, por}` | `proyecto` con `confirmado` = `{por, fecha, sha256, firma}` (fecha y firma del servidor) |
| `POST /api/evaluar` | `{proyecto}` fijado | Ver «Respuesta de evaluación» |
| `POST /api/proponer` | `{proyecto}` fijado | CO: `columnas` (piso, x, y, bx, by, motivo, ronda), `rondas`, `agotada`, `mensaje`. PE: `disponible: false` con su mensaje |
| `POST /api/alternativa` | `{proyecto fijado, columnas}` | `huella_base`, `huella_candidato`, `escenario`, `columnas_anadidas` (con `origen_real`), `supuesto_sugerido`, `candidato` (sin `confirmado`), `base`, `resultado_candidato` y `comparacion`. **Solo Colombia:** con un proyecto de Perú responde 422 (sus `cargas` dependen de las columnas y ningún script las recalcula) |
| `POST /api/preguntar` | `{pais, pregunta, proyecto?}` | `texto` (motor + respuesta), `texto_respuesta` (solo la respuesta), `resultado_motor`, `ok`, `descartada`, `fuentes` (cada una con `elegida`), `modo` (`pasajes` o `prosa`), `niveles` `{código: etiqueta}`, `modelo` |
| `POST /api/leer` | cuerpo = la imagen, con su `Content-Type` | `lectura` en el modelo del editor (nudos, muros, vanos con `origen` cota / sin_cota) y `avisos` |

### Confirmación

`confirmado.sha256` es la huella del proyecto (la calcula cualquiera); lo que prueba que se pasó por `/api/fijar` es
`confirmado.firma` (HMAC con el secreto del proceso sobre huella, persona y fecha). `/api/evaluar`, `/api/proponer`,
`/api/alternativa` y `/api/preguntar` responden 409 si falta, no coincide o `confirmado` trae otra forma.
`/api/validar` calcula `fijado` con la misma función. El front debe guardar `confirmado` tal como lo recibe.

### Respuesta de evaluación (`/api/evaluar`, y `base` / `resultado_candidato` de `/api/alternativa`)

Es la salida de `proyecto.evaluar` con una sola forma para los dos países. El servidor solo cambia formato y añade rótulos:

- `muros_regla[].L, x0, y0, x1, y1` y `regla.Aa`: **número JSON** (el motor los da como texto: `"21/20"`, `"-0.0"`).
- `regla_por_direccion`: `[{clave, piso, direccion, tiene, necesita, unidad, falla, muros}]`, igual en PE y CO
  (derivado de `regla.detalle`, `regla.falla` y `regla.requerido`, que siguen llegando sin tocar).
- `regla.clase`, `regla.etiqueta`, `regla.motivo_texto` (texto para los motivos que llegan como código; `null` si no hay),
  `regla.pasajes` (los `evidencias` del archivo de la regla) y `regla.elementos`.
- `chequeos[].pasajes`: siempre lista de ids. `chequeos[].clase` (un chequeo `sin_liberar` es `pendiente`) y
  `chequeos[].elementos`. En simetría y un solo plano, `datos.piso`.
- `conteo` (solo CO): `{total, por_estado, no_comprueba_completos}`, los mismos números que imprime el informe.
- `tablero`: por elemento, `{id, titulo, por_clase, peor}`. CO: cuenta requisitos; PE: regla, chequeos y no evaluados.
- `hallazgos`: lo desfavorable de regla, chequeos, puntos/ejes de columnas **y los requisitos con hallazgo que no tienen
  otro hallazgo de su mismo chequeo** (p. ej. M18, que nace de una declaración; un requisito cuyo `chequeo` del catálogo ya
  está en la lista no se repite), con `titulo`, `detalle`, `valor`, `limite`,
  `pasajes`, `elementos` y `datos`. **Cimentación, losa y aberturas llegan con `datos: null`**: el motor todavía no da
  su ubicación; el front los muestra sin «Ver en el plano».
- `explicaciones`: los `hallazgos` agrupados para la pantalla, cada grupo con `n`, `tipo` (longitud en CO, densidad en PE, simetria, mismo_plano,
  separacion, columna_faltante, columna_sin_apoyo, sin_apoyo, reduccion, generico), `titulo`, `que_compara`, `para_que`,
  `que_hacer` (de `app/textos.json`, `borrador: true`), `ids` de los hallazgos que agrupa, `elementos`, `pasajes`, `detalles`,
  `ubicacion` `{piso, segs, pts}` y `por_que` (tramos y cifras que dio el motor para el dibujo). Ningún hallazgo se pierde al
  agrupar; uno sin datos estructurados queda `generico`, sin dibujo. El servidor solo junta, ubica y rotula.
- `supuestos_motor`: todos los supuestos que declararon la regla y los chequeos (la pantalla los lista).
- `condicionados`: chequeos que corrieron con un dato que el usuario no confirmó. Hoy uno: sin `diafragmas`, la simetría
  (`co_simetria_E362`) usa la envolvente de los ejes del 1.er piso (`flujo.SUPUESTO_SIN_RECT`). El mismo texto va primero en
  `avisos`, en `requisitos[].condicionado` y en la explicación de simetría; la pantalla lo muestra en una tarjeta aparte
  «Revisado con un dato supuesto · No confirmado». El estado que dio el motor no se cambia.
- `confirmado` (`true` / `false`) y `tipo` (`evaluacion_confirmada` / `escenario_del_sistema`): un resultado de
  escenario tiene la misma huella que tendrá el plano si se adopta; esta marca es lo que los distingue.
- `texto_global`, `avisos`, `informe_md` (Markdown: píntelo como texto o con un conversor que escape HTML).

### Catálogo

`estados` por familia (`requisito`, `chequeo`, `regla`, `global`) con `etiqueta` y `clase`; `regla_de_clase`;
`motivos_regla`; `orden_clases`; `comparacion`; `niveles`; `preguntas`; **`ubicaciones`** aprobadas por país (leídas de las
tablas: hoy Neiva, Villavicencio y Tumaco; Huancayo, San Juan de Lurigancho y Miraflores); `campos_no_admitidos` por país;
`elementos`; `requisitos_co` (cada uno con `elemento`, `chequeo` que lo alimenta, `pasaje` y `texto` sin marcas
Markdown); `elemento_por_chequeo` `{CO: {método: [elementos]}, PE: {…}}`; `limites`; `abstencion`; y **`textos`** (`app/textos.json`:
explicaciones, etiquetas por clase, notas por elemento y lo que no se captura; **borrador sin aprobar por el ingeniero**,
rotulado así en pantalla; `no_capturado` y `notas_elemento` salen ya filtrados por país).

Reparto por elemento, un solo criterio: en Colombia manda el elemento del requisito y un chequeo se muestra en los
elementos de los requisitos que alimenta (por eso es una lista); en Perú, el mapa `ELEMENTO_PE`. Sigue siendo borrador
(decisión 14.4 de `PROPUESTA_V2.md`), igual que las etiquetas de `chequeo` y `regla` y los textos de `motivos_regla`.

La regla principal tiene familia propia: `no_aplica` es «Fuera del alcance de este método» (desfavorable) y una regla
`condicionado` cuya `base` es `no_cumple_requisito` llega con `clase: desfavorable`.

### Errores

Siempre `{"error": "mensaje en español", ...}`, nunca una traza. Las listas `errores` y `avisos` salen con tope:
50 mensajes de 200 caracteres como máximo (pueden citar lo que mandó el cliente; píntelos con `textContent`).

| Código | Cuándo |
|---|---|
| 400 | El cuerpo no es JSON, no es un objeto, o trae campos de más o de menos |
| 403 | La petición viene de otro origen |
| 404 | Ruta, país del catálogo o fuente que no existe |
| 409 | El proyecto no está fijado por este servidor o cambió después de fijarlo (trae `huella_actual`) |
| 413 | Supera un límite de tamaño |
| 415 | No es `application/json`; o en `/api/leer`, tipo de archivo no admitido o que no es lo que dice ser |
| 422 | El proyecto no es válido (trae `errores`), trae `<` o `>`, trae campos del otro país, o un campo no tiene la forma pedida |
| 502 | El lector devolvió algo que no pasa `validar_lectura` (no se muestra) |
| 503 | Lector no configurado; o falta el HTML del front |
| 500 | Error interno: sin resultado parcial; el detalle queda solo en el registro del servidor |

### Comparación de una alternativa

Se compara por identificador estable `tipo:requisito|ámbito` entre dos respuestas de evaluación. Tipos: `regla`
(`regla:regla_principal|nivel1X`), `chequeo` (`chequeo:co_separacion_columnas_E433|P1-Y02`), `punto` y `eje` (cada
columna que falta y cada tramo con columnas muy separadas de `co_columnas`) y `requisito` (`requisito:K5|`).

- **resuelto**: era desfavorable y el motor lo devuelve favorable. `parcial: true` («Resuelto en lo comprobado») si el
  motor solo lo comprueba en parte (`cumple_parcial`) o si el resultado favorable trae supuestos, avisos o advertencias;
  van en `salvedades`. Un punto o eje que ya no figura cuenta como resuelto solo si `co_columnas` corrió con la alternativa.
- **persiste** («Sigue con hallazgo»): sigue desfavorable; `antes` y `despues` traen `valor` y `limite` cuando son una medida.
- **empeora**: era favorable y ahora es desfavorable. **nuevo**: no tenía resultado y ahora es desfavorable.
- **ya_no_evaluable**: tenía resultado y deja de tenerlo sin pasar a favorable. Desaparecer nunca cuenta como resuelto;
  tampoco un chequeo `sin_liberar` ni uno repetido para el mismo ámbito.

`resumen` cuenta **hechos** (regla y chequeos) y separa `resuelto` de `resuelto_parcial`; `resumen_por_tipo` da además
puntos, ejes y requisitos, que repiten esos mismos hechos. Cada fila trae `titulo` y `etiqueta`.

El candidato se valida y se evalúa como **escenario del sistema**: no recibe `confirmado` y `/api/evaluar` lo rechaza (409).
Para adoptarlo, el front añade las columnas al plano, guarda `supuesto_sugerido` en `supuestos` y el usuario lo fija de nuevo.

### Chat

Por omisión (`modo: "pasajes"`) el modelo solo elige fuentes: de su respuesta se toman las citas y se tira la redacción.
El texto lo arma el servidor (`resultado_motor` + una frase fija) y el front muestra el `extracto` literal de las fuentes
con `elegida: true`. Si no elige ninguna, sale la abstención. Ninguna frase del modelo llega al usuario.

Con `CHAT_PROSA=1` (`modo: "prosa"`), lo que diga pasa por `asistente.verificar` y además por un filtro del servidor: si alguna
afirmación habla de la casa del usuario («su vivienda…», «usted…») o suena a resultado («pasa», «conforme»,
«satisface», «pendiente»…), se descarta toda la respuesta y sale el texto seguro (resultado del motor + abstención).
Los motivos del rechazo (`problemas`) citan texto del modelo: van al registro del servidor, no al cliente.
Las notas `PE+CO` traen texto de los dos países: `/api/preguntar` no las manda al modelo ni las devuelve.
`GET /api/catalogo/{pais}` solo trae estados y motivos de ese país; el front debe pedir el de su país, no el general.

### Errores

`revision` y `peticion` vuelven también en los errores (400 del sobre, 4xx del proyecto y 500).

## Límites

| Qué | Tope |
|---|---|
| Cuerpo JSON | 1 000 000 bytes |
| Imagen de `/api/leer` | 5 000 000 bytes; `image/png`, `image/jpeg`, `image/webp` (se comprueba la firma del archivo) |
| Muros / vanos / columnas | 400 / 400 / 600 |
| Columnas por añadir en una alternativa | 200 |
| Pregunta / nombre de quien fija | 500 / 80 caracteres, una línea |
| Rondas de propuesta | 6 |
| Espera al modelo | 30 s el chat, 90 s el lector; un reintento |
| Afirmaciones de una respuesta del modelo | 12 |
| Ids del lector | `N`, `M` o `V` seguido de 1 a 3 cifras |

## Límites declarados en la interfaz

Están en `textos.limites` del catálogo y se ven en Inicio («Límites de esta versión») y en la pestaña Fijar:

- **Lector de bosquejos**: deshabilitado sin clave de modelo, con su motivo; sin probar con un modelo real.
- **Muros inclinados**: se dibujan, no se evalúan y bloquean el fijado y el guardado.
- **Viguetas**: pendiente; el motor no las propone.
- **Celular**: la prueba usa toque simulado a 375 px. No hay zoom ni desplazamiento táctil del plano y los nudos son pequeños
  para el dedo. Apto para demo acompañada; **no acreditado para uso autónomo de un propietario** (falta prueba en teléfono real).
- **Vista 3D**: altura y grosor de muro de ejemplo si no se dieron; espesor de losa (15 cm) siempre ilustrativo, también con
  el contorno confirmado. La leyenda 3D lo dice.
- **«Ver por qué»** solo para: cantidad/densidad de muros, simetría, un solo plano, continuidad, columnas que faltan y
  separación de columnas (`textos.cobertura_grafica`, visible sobre la lista de hallazgos). Cimentación, losa, aberturas,
  espesores y declaraciones van con texto: el motor no da su ubicación.
- **Ida y vuelta sin pérdida (30-nov; descripción vigente tras la ronda 4 de Codex)**: abrir, guardar y reparar no cambian ni
  pierden en silencio un dato que el motor usa. El editor guarda el proyecto abierto (`E.arch.p`) y la conservación es **por
  muro**: cada muro del dibujo recuerda qué tramos y vanos del archivo lo forman (`arch.pz`) y su firma (`arch.fm`); mientras
  ESE muro no cambie se envían sus piezas originales, exactas (ids, coordenadas, función por tramo, juntas de hasta 2 cm).
  Solo el muro que la persona cambia se envía como está dibujado. Al abrir se compara, muro por muro, lo que el dibujo
  enviaría con lo que trae el archivo; si no coincide queda anotado con las dos longitudes («1,960 m en el archivo; 2,000 m
  como lo muestra el dibujo») y, si ese muro cambia, queda **pendiente a la vista**: bloquea fijar y guardar hasta deshacer o
  aceptarlo con «Quitar esos datos del archivo». «Guardar medidas» sin cambiar nada no cambia el muro. Altura y espesor por
  piso se conservan mientras no cambien altura, espesor ni número de pisos (`arch.fg`). Lo que el editor no tiene dónde editar
  (`vigas_cimentacion`, `losa_aligerada`, `panos`, `vigas`, `losa`, `cargas`, `usos_otros`…) se reenvía siempre y se ve en
  Datos («Datos del archivo que este editor no modifica»); lo que depende del dibujo queda pendiente si el dibujo cambia, y
  **`cargas` también si cambian las columnas o sus secciones** (`COL_DEP`, `arch.fc`: `cargas.columnas_m2` ya no
  correspondería). Lo quitado queda anotado en pantalla y en `extra.quitados` del archivo guardado, y se ve al reabrir.
  A4 y T3 no se deducen en un proyecto abierto de un archivo. Un archivo que `proyecto.validar` acepta se fija sin reparar
  (Neiva: 51 muros, pantalla = API). «Reparar dibujo» solo se ofrece para lo que el motor rechazaría (`rechazos()`: mismas
  tolerancias y **el espesor de cada piso**) y nunca tuerce un muro ni mueve un extremo más de 5 cm. Pruebas:
  `probar_e2e.ida_y_vuelta`, `probar_e2e.codex_mvp4` y el bloque «plano real de Neiva».
  Límites: las cargas de un archivo no se pueden actualizar en el editor (hay que quitarlas o corregir el archivo; derivar
  `columnas_m2` de las columnas pide un script del motor: decisión pendiente); un muro del archivo que la persona borra o
  cambia deja de ir con sus piezas exactas.
- **Alternativa en 3D**: con la capa de la alternativa visible (pestaña Mejora), el 3D dibuja las columnas propuestas en
  rojo translúcido sobre el plano fijado (`modeloAlt`); el plano base no cambia.
- **Reparar dos muros encimados**: si uno es de carga y el otro divisorio no se arregla solo (lo decide la persona, y
  bloquea el fijado); si uno está «sin cota», el que queda sigue sin confirmar. El resultado no depende del orden.

## Revisión de Codex del MVP (ronda 1, `REVISION_CODEX_MVP_ronda1.md`)

| # | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| 1 crítico | Abrir un proyecto volvía de carga un tramo divisorio | Corregido: `importar` rechaza la unión de funciones distintas | `probar_e2e.py` `codex_mvp` |
| 2 alto | La reparación borraba un «sin cota» al unir tramos | Corregido: el muro unido queda `sin_cota` y el paso lo dice | `codex_mvp` |
| 3 alto | Hallazgos de declaraciones fuera de la lista principal | Corregido en `_respuesta_evaluacion` | `prueba_revision_codex_mvp`, `contrasta` |
| 4 alto | Simetría con rectángulo supuesto sin decirlo | Corregido en la presentación (tarjeta «No confirmado», aviso, texto de la pregunta). **Pendiente del ingeniero:** que el motor devuelva `dato_faltante` cambia un resultado del motor | `prueba_revision_codex_mvp`, e2e «a mano» |
| 5 medio | Lectura tardía sustituía el plano | Corregido: se ofrece aparte («Cargar la lectura» / «Descartarla») | `codex_mvp` |
| 6 medio | Aceptar una reparación deshacía respuestas posteriores | Corregido: la propuesta vale para su revisión; si cambió, se recalcula y no se aplica | e2e «a mano» |
| 7 medio | La explicación de Perú hablaba de metros | Corregido: tipo `densidad` con su texto (borrador sin aprobar) | `prueba_revision_codex_mvp` |
| 8 medio | No todo hallazgo tiene dibujo | Límite declarado en pantalla. Ampliarlo pide ubicaciones estructuradas del motor | `contrasta` |
| 9 medio | Medidas supuestas sólidas en 3D | Límite declarado en la leyenda 3D | e2e 3D |
| 10 medio | La evidencia móvil no acredita uso autónomo | Límite declarado; pendiente prueba en teléfono real | catálogo |

## Revisión de Codex del MVP (ronda 3, `REVISION_CODEX_MVP_ronda3.md`)

| # | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| 1 alto | Abrir un archivo quitaba `cimentacion.ciclopeo` y sus 5 faltas (SC3 pasaba a dato faltante) | Corregido: `importar` conserva el objeto completo; «Guardar medidas» tampoco lo borra | `probar_e2e.py` `codex_mvp3` (compara el campo anidado y el resultado del motor antes y después) |
| 2 alto | Abrir descartaba un vano con 1 cm de desvío que el motor sí revisa | Corregido: el archivo se rechaza completo con mensaje; ningún vano se descarta | `codex_mvp3` |
| 3 medio | Alternativa en 3D: `ReferenceError: modeloAlt` | Corregido: `modeloAlt` (columnas base + propuestas, solo para dibujar) | e2e «Mejora → capa → 3D» |
| 4 medio | «Ver por qué» no cubre todas las fallas | Límite declarado (`textos.cobertura_grafica`). Ampliarlo pide que el motor devuelva ubicaciones: decisión del ingeniero | `contrasta` |
| 5 medio | La evidencia móvil no acredita uso autónomo | Límite declarado; pendiente prueba con una persona no técnica en teléfono real | e2e inicio |

## Revisión de Codex del MVP (ronda 4, `REVISION_CODEX_MVP_ronda4.md`)

| # | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| 1 alto | Editar o reparar un muro reconstruía los demás y rellenaba juntas de 2 cm (1,96 → 2,00 m) | Corregido: conservación por muro; lo que el dibujo no reproduce queda pendiente a la vista con sus longitudes | `probar_e2e.py` `codex_mvp4` (1a–1d) e `ida_y_vuelta` |
| 2 alto | Cambiar columnas no invalidaba `cargas.columnas_m2` | Corregido: `cargas` depende también de las columnas; queda pendiente y bloquea. **Pendiente del ingeniero:** derivar el área con un script del motor | `codex_mvp4` (2) |
| 3 medio | `rechazos()` usaba el espesor del piso 1 para todos | Corregido: espesor de cada piso que se envía | `codex_mvp4` (3) |
| 4 medio | La anotación de lo quitado no sobrevivía al guardado | Corregido: `extra.quitados` | `codex_mvp4` (4) |
| 5 medio | «Ver por qué» no cubre todas las fallas | Límite declarado (`textos.cobertura_grafica`); ampliarlo pide ubicaciones del motor | `contrasta` |
| 6 medio | Uso autónomo en celular sin acreditar | Límite declarado; pendiente prueba con una persona en teléfono real | catálogo |
| 7 bajo | Límites que contradecían el importador | Corregido: una sola descripción vigente; lo anterior, en «Historial» | — |

## Revisión de Codex del MVP (ronda 5, `REVISION_CODEX_MVP_ronda5.md`)

| # | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| 1 alto | «Guardar medidas» de una columna sin tocarla redondeaba la sección (0,1496 × 0,1336 → 0,150 × 0,134 m) y borraba un hallazgo | Corregido: un campo sin tocar conserva su valor exacto y su origen; lo escrito no se redondea; el formulario muestra la medida exacta (14,96 cm). Igual para vanos | `codex_mvp5` (1) |
| 2 alto | Abrir quitaba los campos que el contrato no admite en columnas (422 → 200) | Corregido: columnas, muros y vanos conservan esos campos; se avisan al abrir, se ven en Datos y bloquean en Fijar con su nombre; el servidor mantiene el 422. Cambiar el muro los deja pendientes a la vista | `codex_mvp5` (2) |
| 3 alto | `/api/alternativa` evaluaba un candidato de Perú con `cargas.columnas_m2` viejas | Corregido en el servidor: 422 para Perú (como `/api/proponer`); límite en el catálogo. **Pendiente del ingeniero:** un script que derive el área de columnas | `prueba_revision_codex_mvp5` |
| 4 medio | El alféizar de un vano renombrado se perdía al guardar | Corregido: `extra.alfeizar` lleva también el id del archivo | `codex_mvp5` (4) |
| 5 bajo | Los «No sé» de viviendas, área y contorno se perdían al guardar | Corregido: todo «No sé» que no cabe en `proyecto` va en `extra.datos` y vuelve al abrir | `codex_mvp5` (5) |
| 6 medio | «Ver por qué» no cubre todas las fallas | Límite declarado (`textos.cobertura_grafica`) | `contrasta` |
| 7 medio | Uso autónomo en celular sin acreditar | Límite declarado; de paso se corrigió un aviso largo que ensanchaba la página en 375 px | catálogo, `codex_mvp5` |

## Revisión de Codex del MVP (ronda 6, `REVISION_CODEX_MVP_ronda6.md`)

Causa común: el editor traducía cada campo general del archivo a una respuesta suya y lo volvía a escribir desde ella, así que todo lo que no cabía en esa respuesta se normalizaba o se perdía. Ahora la conservación es **por campo** (`VISTA` en `index.html`): mientras la persona no cambie esa respuesta, el campo va al motor tal como vino en el archivo (o no va, si no venía).

| # | Hallazgo | Estado | Comprobación |
|---|---|---|---|
| H1 alto | Abrir quitaba `area_construida_conjunto_m2: "2500"` (texto numérico que el motor admite): «fuera de alcance» pasaba a «con hallazgos» | Corregido: se muestra en su tarjeta y se envía tal como vino, sin cambiar ni el tipo | `codex_mvp6` (6 representaciones, a ambos lados del límite) |
| H2 alto | Cambiar solo la altura redondeaba el espesor (0,1096 → 0,11 m) y borraba el hallazgo de espesor | Corregido: altura y espesor se conservan por separado y por piso (`nivelesOut`); además el paso cm ↔ m ya no redondea a milímetros | `codex_mvp6` |
| H3 alto | La tabla de la alternativa enviaba 0,150 × 0,134 m al escribir 14,96 × 13,36 cm | Corregido: se envía y se muestra lo escrito; un valor fuera de 8–60 cm no cambia nada y se avisa | `recorrido` (H3, contra `/api/alternativa`) |
| H4 alto | Abrir normalizaba o quitaba campos generales que el servidor rechaza (422 → 200) | Corregido: `declaraciones`, `tipo_cubierta`, `cimentacion`, `viviendas_programa`, área, `uso`, `pisos`, `perfil_suelo` se conservan, se avisan al abrir y se ven en Datos («no representa igual»); el servidor mantiene su rechazo. `version` ≠ 1, `supuestos` que no son textos y `niveles`/listas mal formadas no se abren, con su motivo | `codex_mvp6` |
| H5 medio | «Ver por qué» no cubre todas las fallas | Límite declarado (sin cambio) | `contrasta` |
| H6 medio | Uso autónomo en celular sin acreditar | Límite declarado (sin cambio) | catálogo |

## Limitaciones conocidas

- **Textos sin aprobar**: `app/textos.json`, las etiquetas de `chequeo` y `regla` y el reparto por elemento son borrador.
- **`/api/leer` sin probar con un modelo real**: el importador lectura → editor se prueba abriendo un archivo con la misma forma.
- **Solo alternativas de columnas**: otras ideas de geometría se hacen a mano en el plano, se fija y se evalúa.
- **El editor usa una altura y un espesor para todos los pisos** y contornos de losa rectangulares; al abrir un proyecto que traiga otra cosa, se avisa.
- **Guardar está deshabilitado con muros inclinados** (no se exportan).
- **Modelo real sin probar**: el paquete `anthropic` no está instalado; el conector del chat y el lector solo corrieron contra un SDK de mentira. Al instalarlo, repetir con una clave inválida para confirmar que el mensaje de error del SDK no se filtra.
- **`/api/leer`** recibe la imagen como cuerpo crudo (no `multipart`), una sola imagen, sin PDF. La lectura sale en el modelo del editor; el importador `lectura → editor → proyecto` está en el front.
- **Origen de las columnas del escenario**: el formato `proyecto` solo admite `cota`, `vector`, `usuario` y `sin_cota`. Dentro de `candidato` las columnas añadidas llevan `origen: "usuario"`; que nadie las midió consta en `columnas_anadidas[].origen_real` y en `supuesto_sugerido`. Tras fijar, solo queda el supuesto: hace falta un origen propio en `motor/proyecto.py`.
- **`supuestos` es texto libre del usuario** y el informe lo copia: no puede llevar HTML, pero sí Markdown o una frase como «su casa cumple». El informe lo rotula «Supuesto declarado»; cambiarlo es de `motor/informe.py`.
- **Sin `/api/reparar`** (la reparación de geometría sigue en el navegador) y sin `/estatico` (el prototipo es un solo archivo).
- **Muros inclinados**: `proyecto.validar` los rechaza; si el front los manda en `supuestos`, el motor no los ve: el front debe bloquear el fijado.
- **Hallazgos sin ubicación**: cimentación, losa y aberturas no traen `datos`; sus anillos y coordenadas están solo en el texto de `faltas`.
- **Campos que el motor de un país ignora**: se rechazan los de `campos_no_admitidos`. `panos` y `vigas` en un proyecto de Perú todavía pasan sin aviso.
- **Chat en modo prosa** (`CHAT_PROSA=1`): el filtro es una lista de frases; deja pasar «La vivienda carece de defectos estructurales» o una cifra escrita con palabras. Por eso está apagado. Para encenderlo hace falta que `motor/asistente.py` compruebe que la cita respalda la afirmación.
- **Cita colombiana en un aviso de Perú**: `motor/proyecto.py` escribe «(E.4.3.1)» en el aviso de columna sin apoyo también para Perú. El servidor quita esa cita de las respuestas de Perú; falta el respaldo propio de Perú en el motor.
- **Comparación calculada en `app/`** (`comparar`, estado por dirección de la regla): debería salir del motor. Hoy falla cerrada: una dirección solo es favorable si la regla salió `cumple_requisito` o `no_cumple_requisito`.
- **Contrato con PROPUESTA_V2 §11 sin reconciliar**: el servidor rechaza `pais`, `esquema` y `mapa` en el sobre y compara con `/api/alternativa`, no con `/api/proponer`.
- **Cola sin tope**: cada petición ocupa un hilo mientras espera el candado; con 40 en espera, `GET /` también espera. Falta un tope de cola con 503.
- **Una evaluación a la vez**; sin autenticación y sin límite de frecuencia: es para la demo en red local.
- `version_motor` se calcula desde los archivos en cada respuesta; si alguien edita `motor/` con el servidor encendido, la versión cambia pero el código cargado no: hay que reiniciar.

## Historial: comportamientos anteriores, ya sustituidos

Lo que sigue describe las rondas 2 y 3 tal como quedaron entonces. **No es el comportamiento vigente**: lo sustituye
«Ida y vuelta sin pérdida» (arriba). Se conserva solo como registro.

- **Abrir un archivo no cambia lo que el motor evalúa** (revisión Codex ronda 2, `probar_e2e.codex_mvp2`):
  - pisos con distinta altura libre o espesor → **se rechaza** (antes se tomaba el piso 1 y un piso delgado dejaba de salir);
  - `declaraciones.A4` / `T3` que no coinciden con lo que el editor deduce de «uso» y «cubierta» → **se conservan**, se
    avisa y aparece su tarjeta en Datos; con `uso: vivienda` sin A4 no se supone un «sí»: la pregunta queda sin responder;
  - losa con `vacios`, con más de un paño por piso o que no es un rectángulo → el contorno **no se carga** y queda sin
    confirmar. Losas con vacíos no se pueden dibujar ni enviar desde el editor.
- **Abrir un archivo no borra datos que el motor evalúa** (revisión Codex ronda 3, `probar_e2e.codex_mvp3`):
  - `cimentacion.ciclopeo` (medidas del ciclópeo) → **se conserva completo** y vuelve al motor igual; la tarjeta de medidas
    de cimentación lo muestra (solo lectura). El editor **no tiene campos** para capturarlo: dibujando desde cero, SC3 sale
    como dato que falta. Si la persona cambia el tipo de cimentación o responde «No sé», deja de enviarse y la tarjeta lo dice;
  - una puerta o ventana que no está exactamente en horizontal o vertical (aunque el motor admita hasta 5 cm de desvío) →
    **se rechaza el archivo completo** con el id y las coordenadas del vano. Ya no existe ningún camino que quite un vano al abrir.
