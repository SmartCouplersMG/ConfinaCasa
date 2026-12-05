# Propuesta de front — asistente de vivienda

Borrador de Claude (30-nov-2026), por aprobar. Prototipo navegable: `prototipo.html` (un archivo, sin backend).
Prueba: `python -X utf8 03_diseno/front/probar_prototipo.py` (Playwright a 375 px + `motor/proyecto.py validar`).

## 1. Principios que el front no puede romper

- El LLM lee y explica. Toda cifra, propuesta y dictamen llega del servidor (Python) y se pinta tal cual.
- El front nunca escribe "cumple". Solo muestra el texto fijo de `informe.GLOBAL` para el `estado_global` recibido.
- La única entrada al motor es el `proyecto` v1 confirmado. El front guarda el proyecto; el servidor no guarda estado.
- La huella (`sha256`) la calcula solo el servidor. El front no la calcula: al primer cambio borra `confirmado` y vuelve a pedir el fijado.

## 2. Pantallas y recorrido

| # | Pantalla | Qué hace el usuario | Qué llama |
|---|---|---|---|
| 0 | Inicio | Elige país (CO o PE, nunca los dos a la vez) y ubicación; sube foto o PDF | `POST /api/leer` |
| 1 | Editor | Corrige el plano que redibujó la IA: muros, puertas, ventanas; resuelve lo rojo | `POST /api/validar` (con retardo) |
| 2 | Fijar | Marca "están todos los vanos", escribe su nombre, pulsa Fijar | `POST /api/confirmar` |
| 3 | Propuestas | Ve las columnas propuestas (rojo hueco); las acepta, descarta o mueve | `POST /api/proponer` |
| 4 | Resultados | Lee dictamen, hallazgos, requisitos; responde preguntas | `POST /api/evaluar` |
| — | Asistente | Pregunta en un panel inferior, disponible desde el editor | `POST /api/preguntar` |

Recorrido con dos fijados (consecuencia de la regla "cualquier edición invalida"):

1. Fijar la geometría (muros y vanos; `columnas` puede ir vacía) → el servidor propone columnas.
2. El usuario acepta o mueve → eso cambia `columnas` → la huella cambia → **fija de nuevo** (un toque) → corre `evaluar`.
3. Responder una pregunta (`declaraciones`) o tocar el plano desde Resultados hace lo mismo: el resultado se atenúa,
   aparece "Los datos cambiaron después de fijar" y solo queda el botón para volver a fijar.

## 3. Editor: modelo de interacción

**Modelo interno.** El front no edita tramos sueltos: edita **paredes** (`{id, piso, dir X|Y, eje c, a, b, estructural, origen, vanos[]}`)
y cada vano vive dentro de su pared (`{id, tipo, s, w, alto, origen}`, con `s` = inicio sobre el eje). Así una puerta se
desliza sin romper el muro.

**Traducción a `proyecto`** (función `exportar()` del prototipo, probada): cada pared se recorre de `a` a `b`; los vanos,
ordenados, la parten en tramos. Cada tramo sale como un muro (`P1-S.1`, `P1-S.2`…; si no hay vanos conserva el id) y cada
vano como un vano con las mismas coordenadas de eje. Un tramo de muro menor de 0,10 m junto a un vano bloquea el fijado
(el validador lo rechazaría). `origen` se hereda de la pared; todo lo que el usuario toca pasa a `usuario`.

| Acción | Celular (táctil) | Escritorio |
|---|---|---|
| Seleccionar | Toque (zona de toque de 56 unidades ≈ 26 px a 375 px, aunque el muro mida 15 cm) | Clic |
| Mover muro | Arrastrar el muro | Igual |
| Alargar o acortar | Arrastrar el círculo de un extremo | Igual |
| Deslizar puerta o ventana | Arrastrarla; no sale del muro ni pisa otro vano | Igual |
| Editar con número | Panel bajo el plano: longitud, inicio, eje; ancho, distancia al inicio, alto | Panel a la derecha |
| Crear | "+ Muro" (aparece bajo el plano), "+ Puerta" / "+ Ventana" sobre el muro elegido | Igual |
| Borrar, girar | Botones del panel | Igual |
| Deshacer | Botón; guarda 60 pasos | Igual (falta Ctrl+Z) |
| Cambiar de piso | Pestañas Piso 1 / Piso 2 | Igual |

- **Ajuste:** rejilla de 5 cm. Antes de la rejilla, si el eje o el extremo queda a ≤ 12 cm del eje o extremo de otro muro
  del piso, se pega a él (evita el error "ejes casi alineados" de `proyecto.validar`).
- **Cotas:** cada tramo de muro y cada vano lleva su medida; arriba y a la izquierda, las cotas generales del piso.
  Las cotas se editan en el panel, no sobre el dibujo (en celular el teclado tapa el plano).
- **Sin cota:** rojo, discontinuo y con "?". Arrastrarlo **no** lo resuelve (un toque accidental no puede validar un dato);
  se resuelve escribiendo la medida o con el botón "La medida es correcta".
- El lienzo no hace zum en el prototipo; el plano se encaja al soltar.

## 4. Botón Fijar: estados

| Estado | Se ve | Motivo |
|---|---|---|
| Bloqueado | Botón atenuado con el número de pendientes; primer motivo siempre visible sobre el botón; lista completa en la tarjeta | Datos sin cota · vanos sin revisar · falta el nombre · piso sin muros · muros solapados o casi alineados · tramo < 0,10 m · errores de `POST /api/validar` |
| Listo | "Fijar geometría y revisar" | 0 errores del servidor |
| Fijado | Paso 4 activo; plano de solo lectura | `confirmado` vigente |
| Caducado | Resultado atenuado + aviso + "Volver al plano y fijar de nuevo" | Cualquier cambio en el proyecto |

La lista definitiva es la de `proyecto.validar` (errores = bloquean; avisos = se muestran sin bloquear). El navegador
solo adelanta los motivos que ve sin servidor.

## 5. Resultados, por niveles

1. **Dictamen:** texto de `informe.GLOBAL[estado_global]` + `nota` del país + quién fijó y la huella corta.
   CO: `con_hallazgos`, `verificacion_incompleta`, `sin_hallazgos_en_lo_automatico`, `requiere_ingeniero`, `fuera_de_alcance`.
   PE: `con_hallazgos`, `no_concluyente`, `sin_hallazgos_en_lo_revisado` (y `no_evaluable`, `fuera_de_alcance`).
   Debajo, siempre, la frase "De N requisitos, la app no comprueba completos M". Si llega `piezas_sin_liberar`, aviso de preliminar.
2. **Plano con hallazgos:** columnas propuestas en rojo hueco, columnas del plano en azul, muro con hallazgo resaltado y numerado.
   Cada hallazgo de la lista tiene "Ver en el plano".
3. **Requisitos por estado** (CO), en el orden de `informe.SECCIONES`; abiertos los que impiden, hallazgos, derivan y faltan.
   En PE no hay catálogo: se muestra la lista `no_evaluados` con su motivo.
4. **Preguntas al propietario:** los requisitos `falta_dato` de categoría `dato`, con Sí / No / No sé. La respuesta va a
   `declaraciones` y obliga a fijar de nuevo; el efecto lo decide `requisitos_co.EFECTOS`, no el front.
5. **Para llevar al ingeniero:** estados `ingeniero`, `deriva` y `especificado`, más el informe de `informe.generar` para descargar.
6. **Viguetas: pendiente del backend.** El motor no tiene función que las proponga (solo comprueba datos ya dados:
   `co_losa_aligerada`, `e060_espesor_minimo`). La tarjeta lo dice y queda vacía.

## 6. Chat del asistente

Panel inferior. Cada respuesta se arma en el servidor con `asistente.responder`: primero el bloque "Resultado del motor"
(sin tocar), luego las afirmaciones con sus citas y el pie fijo. Si el verificador rechaza, sale `FALLBACK`; si el modelo
se abstiene, `ABSTENCION`. El front solo pinta `texto` y hace clicables las citas. Estado real: **el modelo no está conectado**.

## 7. Contrato API (sin estado; JSON)

| Método y ruta | Entrada | Salida 200 | Función existente |
|---|---|---|---|
| `POST /api/leer` | archivo (foto o PDF), `pais`, `ubicacion` | `{proyecto}` sin `confirmado`, con `origen` por dato | **Pendiente:** lector LLM |
| `POST /api/validar` | `{proyecto}` | `{errores[], avisos[]}` | `proyecto.validar` |
| `POST /api/confirmar` | `{proyecto, por}` | `{proyecto}` con `confirmado` (la fecha la pone el servidor) | `proyecto.confirmar` |
| `POST /api/proponer` | `{proyecto}` confirmado | `{columnas: [{piso, x, y, motivo}], preliminar, viguetas: "pendiente_backend"}` | `proyecto.exigir_confirmado` + `plano.propuestas_de` |
| `POST /api/evaluar` | `{proyecto}` confirmado | `flujo.a_json(resultado)` + `informe_md` | `proyecto.evaluar`, `informe.generar` |
| `POST /api/preguntar` | `{pais, pregunta, proyecto?}` | `{ok, texto, problemas, fuentes}` | `asistente.Sesion` + `asistente.responder` |
| `GET /api/catalogo/{pais}` | — | preguntas (`id`, `pregunta`) y ubicaciones aprobadas | `requisitos_co.catalogo`, tablas CSV |

Errores: `422 {errores[]}` si `validar` falla · `409 {error}` si el proyecto no está confirmado o cambió después
(`exigir_confirmado`) · `400` país no válido · `503` lector o modelo no disponible · `500` con texto seguro, nunca un resultado parcial.

Pendientes del backend que este contrato deja a la vista:
- `proponer_columnas` no devuelve la sección (`bx`, `by`), y `proyecto.columnas` la exige. El servidor debe darla; el prototipo usa 0,15 × 0,15 m.
- No hay propuesta de columnas liberada para Perú ni función de viguetas.
- El contorno de losa (`diafragmas`) debe leerlo la IA y confirmarlo el usuario; el prototipo exporta la envolvente y lo declara en `supuestos`.
- La huella sobrevive al paso por el navegador solo si `confirmar` se calcula sobre el JSON que envió el front (probado así).

## 8. Stack recomendado para un día

| Opción | A favor | En contra | Veredicto |
|---|---|---|---|
| Streamlit | Todo Python; ya instalado (1.57) | No tiene arrastre táctil sobre un plano: el editor exigiría un componente propio en JS, y cada toque relanza el script | Solo como respaldo para ver resultados |
| **Una página JS + FastAPI** | El editor ya existe (`prototipo.html`, SVG y eventos de puntero, sin compilación); FastAPI (0.136, instalado) envuelve las 6 funciones en un archivo; un solo proceso sirve la página y la API | El JS a mano crece mal después de la demo | **Recomendada** |
| Next.js + Vercel | Mejor base a largo plazo | Dos entornos (Node y Python), compilación y despliegue doble; nada del motor corre en Vercel sin otro servidor | No para el 5-dic |

Plan del día: `app.py` con FastAPI (`StaticFiles` + rutas de §7), `prototipo.html` como `index.html` cambiando `simula()` por
`fetch`. Despliegue: un `uvicorn` detrás de un túnel o un servicio con Python.

## 9. Fuera de la demo

- Dibujar muros con el dedo, zum y paneo, muros inclinados (el motor no los admite), plantas no rectangulares de losa y vacíos.
- Editar niveles (altura libre y espesor por piso), cimentación, losa, cargas: en la demo van con valores fijos o sin enviar.
- Viguetas, columnas en Perú, lector LLM real y modelo del chat (pendientes del backend).
- Cuentas, guardado en servidor, PDF, modo oscuro, Ctrl+Z, accesibilidad por teclado del lienzo.
