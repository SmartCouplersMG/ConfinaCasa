**No es adecuado todavía para conectar el MVP con un modelo real.** La confirmación firmada y la separación explícita de escenarios son buenas bases, pero quedan fallos en las garantías centrales: el chat puede dictaminar, la comparación puede favorecer estados desconocidos y hay referencias colombianas en respuestas peruanas. Ejecuté `python -B -X utf8 app/pruebas_servidor.py`: **15/15 pruebas pasan, código 0**. Las reproducciones siguientes detectan casos adicionales. No modifiqué archivos ni utilicé un modelo externo.

1. **Crítico — El chat permite dictámenes y cifras inventadas pese a marcar la respuesta como verificada.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:630), líneas 630–636 y 938–965; [motor/asistente.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/asistente.py:301), líneas 301–350.

   Los filtros son listas de expresiones. Comprueban que exista la cita, pero no que respalde la afirmación. Una respuesta puede contradecir al motor o introducir cantidades escritas con palabras no contempladas.

   **Comprobación:** usé `TestClient` y `pruebas_servidor.con_modelo(...)`, sustituyendo únicamente el proveedor por una respuesta controlada; la búsqueda y ambos filtros fueron reales. Con una cita recuperada, envié:
   ```python
   {"abstiene": False, "afirmaciones": [{
       "texto": "La vivienda carece de defectos estructurales.",
       "citas": [cita]
   }]}
   ```
   `/api/preguntar` devolvió **200, `ok: true`, `descartada: false`**, incluyendo esa frase, mientras `resultado_motor` decía **«CON HALLAZGOS»**. También aceptó «El espesor mínimo es diecisiete centímetros». Incluso pasó la primera frase envuelta en `<b>…</b>`; esto demuestra que entrega HTML del modelo, aunque no comprobé ejecución de HTML en el navegador.

   **Arreglo:** para el MVP, restringir en `app/` la respuesta a explicaciones previamente verificadas y pasajes seleccionados, o mantener el modelo nulo. Ampliar expresiones regulares no garantiza el cierre. La solución de fondo corresponde a `motor/asistente.py`: una cita válida no debe autorizar prosa normativa arbitraria.

2. **Alto — El servidor inventa estados favorables al comparar una regla desconocida o no evaluable.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:467), líneas 467–474 y 502–548.

   `_items()` convierte cada dirección sin `falla` en `cumple_requisito`, salvo que el estado general sea exactamente `condicionado`. No exige un resultado favorable explícito. Después `comparar()` puede declarar el problema «resuelto». Además, esa decisión se calcula en `app/`, incumpliendo la separación exigida respecto de `motor/`.

   **Comprobación:** inyecté **salidas simuladas en memoria**, sin alterar archivos:
   ```python
   candidato = S._forma({
       "pais": "CO",
       "regla": {
           "estado": "desconocido",
           "detalle": {"nivel1X": [3, 4, ["M1"]]}
       },
       "chequeos": []
   })
   ```
   La regla quedó `pendiente`, pero su fila en `S._items(candidato)` quedó **`cumple_requisito / favorable`**. Comparada contra una base desfavorable, salió **`resuelto`**. Ocurrió también con `no_evaluable` y `no_aplica`. Es una prueba de falla cerrada; no afirmo que el motor actual emita espontáneamente esas combinaciones.

   **Arreglo:** en `app/`, rechazar combinaciones incoherentes y conservar como pendiente cualquier estado desconocido o no evaluable. De fondo, trasladar a `motor/` los estados por dirección y la comparación; el servidor debe transmitirlos.

3. **Alto — La separación de países no se mantiene en toda la respuesta.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:421), líneas 421–437, 813–824 y 831–838; [motor/proyecto.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/proyecto.py:522), líneas 522–527; [motor/asistente.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/motor/asistente.py:375), líneas 375–378.

   Hay contaminación tanto en resultados deterministas como en el contexto del modelo. Ocultar el extracto binacional al devolver las fuentes no impide que el modelo ya haya recibido ambos países.

   **Comprobación:**

   - Dupliqué `ejemplo_pe()` a dos pisos y desplacé una columna superior 0,10 m. Fijar y evaluar devolvieron **200**. La respuesta peruana incluyó: «no se cuenta en ningún chequeo **(E.4.3.1)**», referencia colombiana.
   - `GET /api/catalogo/PE` devolvió «Impide usar el Título E» y el motivo de alcance colombiano.
   - Con `Sesion("PE").buscar_corpus("Cada cuanto van las columnas")`, comprobé que varias notas `PE+CO`, con texto sobre Colombia y NSR, estaban completas en `asistente.contexto(...)["fuentes"]`.

   **Arreglo:** filtrar el catálogo por país y proporcionar al chat únicamente contenido de la jurisdicción elegida. La referencia incorrecta del aviso requiere corregir `motor/proyecto.py` con respaldo propio para Perú; no basta sustituir el numeral en HTTP.

4. **Medio — Un país con tipo incorrecto provoca un 500 en lugar de un error de entrada.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:298), líneas 298–307.

   Aunque `P.validar()` devuelve errores, `_validar()` continúa utilizando `pais` como clave de diccionario. Una lista o un objeto provoca `TypeError`. No entrega un resultado favorable, pero rompe el contrato y convierte una entrada comúnmente inválida en un fallo interno.

   **Comprobación:**
   ```python
   p = dict(P.ejemplo(), pais=[])
   c.post("/api/validar", json={"proyecto": p})
   c.post("/api/fijar", json={"proyecto": p, "por": "prueba"})
   ```
   Ambas devolvieron **500**. Se reprodujo igualmente con `pais={}`. La traza local señala `DE_OTRO_PAIS.get(p.get("pais"), ())`; el cliente recibió el mensaje genérico, sin traza.

   **Arreglo:** validar el tipo y pertenencia de `pais` antes de consultarlo en un diccionario. Añadir estos casos a las pruebas de `app/`; `/validar` debe devolver sus errores y `/fijar` rechazar con 422.

5. **Medio — El contrato del front y el servidor diverge, incluida la correlación de errores.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:251), líneas 251–270, 748–771 y 893–917; [PROPUESTA_V2.md](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/03_diseno/front/v2/PROPUESTA_V2.md:183), líneas 183–199.

   La propuesta exige `pais`, `esquema`, `revision`, el mapa en evaluación y comparación mediante `/proponer`. El servidor rechaza los primeros campos y el mapa, y usa `/alternativa`. El README describe esta variante, pero falta reconciliarla con el contrato que consumirá el front. Además, los errores del sobre y los 500 pierden los identificadores de petición.

   **Comprobación:** envié una evaluación firmada con `mapa`, `pais`, `esquema`, `revision: 9` y `peticion: "p9"`: **400**, por campos no admitidos, sin devolver los identificadores. Después sustituí temporalmente `P.evaluar` por una función que lanza `RuntimeError`: una petición con `revision: 12` y `peticion: "p12"` recibió **500 sin ninguno de esos campos**.

   **Arreglo:** fijar un único contrato antes de conectar el front y probarlo de extremo a extremo. En `app/`, conservar los identificadores válidos en `request.state` y agregarlos también a las respuestas de error. El cliente deberá seguir descartando respuestas atrasadas mediante la identidad de la petición.

6. **Medio — Esperar el candado consume todos los hilos y puede bloquear también la página inicial.**

   **Ubicación:** [app/servidor.py](C:/Sergio_Proyectos/0X_Otros/ConstruThon_AECODE_2026/app/servidor.py:754), líneas 754–767 y 993–997.

   Cada petición entra al grupo de hilos antes de esperar el candado. Las peticiones en cola ocupan recursos sin ejecutar trabajo. Cuando se agotan, operaciones como servir `FileResponse` también esperan. Liberar el candado durante la llamada al modelo no libera el hilo ocupado por esa llamada.

   **Comprobación:** usé `httpx.ASGITransport` y el límite real de AnyIO, **40 hilos**. Sustituí temporalmente `P.validar` por una espera controlada y lancé 40 peticiones. La salida fue:
   ```text
   TOKENS 40 OCUPADOS 40 RAIZ_TERMINO False CATALOGO_TERMINO True
   TRAS_LIBERAR 200 200
   ```
   Es una reproducción controlada de saturación, no un bloqueo permanente ni una medición de carga real del motor.

   **Arreglo:** admitir y limitar la cola antes de ocupar un hilo; separar la espera al modelo del ejecutor del motor y establecer un tiempo máximo de espera, con respuesta 503 cuando se sature.

No reproduje una evaluación confirmada con datos alterados: cambiar una medida y mantener válido el proyecto produjo **409**, como corresponde. Tampoco observé fugas de claves en las comprobaciones realizadas; el conector real quedó fuera de esta revisión.

VEREDICTO: NO ADECUADO — corregir el chat, la derivación de estados y la separación de países antes de conectar el MVP.