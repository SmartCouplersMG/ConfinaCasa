# Revisión crítica del esquema de corpus y RAG

**28-nov-2026.** Revisión de `03_diseno/ESQUEMA_CORPUS.md` a la luz de `IDEA.md`, `README.md`, `01_investigacion/00_SINTESIS.md` y `02_corpus/README.md`. Evalúo el diseño para el flujo real: un propietario sube un bosquejo o plano, confirma datos, recibe un pre-chequeo en Perú o una verificación de requisitos empíricos en Colombia, con resultados que puede llevar a un profesional. Esta revisión no certifica la vigencia ni la interpretación de las normas; precisamente identifica dónde debe hacerse esa comprobación.

## 1. Qué está bien

1. **Distingue el alcance por país.** La separación entre pre-chequeo peruano y verificación empírica colombiana (§1 y §7) es esencial para no comunicar el mismo grado de conclusión jurídica o técnica en ambos casos. Concuerda con `IDEA.md` y con la síntesis de investigación.
2. **Preserva fuente y estructura normativa.** Dividir por numeral, enlazar documento/página/numeral y tratar tablas como datos (§3–4) es más auditable que fragmentar por longitud. FTS5 como punto de partida (§2 y §6) es razonable para una colección pequeña de reglas y consultas guiadas.
3. **Reconoce que el dato leído del plano necesita confirmación.** `validador+confirmacion` (§3) apunta en la dirección correcta: el propietario participa en la extracción y no se toma una medida inferida de la imagen como hecho. Esto responde al problema descrito en `01_investigacion/00_SINTESIS.md`, §2.
4. **Pone barreras a la publicación y a las tablas.** La revisión humana de CSV normativos y el tratamiento diferenciado de documentos sin licencia declarada (§1, §5 y §7b.2, §7b.5) evitan dos fallos previsibles. Versionar las fuentes de verdad y regenerar el índice (§7b.5) también facilita auditoría.
5. **Propone competir contra un punto de referencia simple.** El router solo entra si mejora FTS5 (§6), lo cual evita introducir un modelo adicional por apariencia de sofisticación.

## 2. Riesgos y fallas, por gravedad

### Críticos

1. **Se promete una verificación colombiana «completa» sin una matriz cerrada de cobertura.** §1 afirma que los requisitos de NSR-10 Título E son «mayoritariamente» deterministas; §7 promete verificación empírica con el mismo plano. «Mayormente» no demuestra que *todos* los requisitos aplicables estén implementados, ni que las entradas necesarias estén observadas. El resultado «cumple requisitos empíricos del Título E» de `IDEA.md` solo es defendible si existe una lista exhaustiva, revisada por el ingeniero, con cada requisito marcado como `cumple`, `no_cumple`, `no_evaluable` o `no_aplica` y una justificación de no aplicabilidad. Si queda uno aplicable sin evaluar, la conclusión global debe ser **«verificación incompleta»**, aunque los demás pasen.
2. **La condición para ejecutar reglas depende de entradas demasiado optimistas.** En §3, `t` y `N` aportados por el propietario figuran con `confiabilidad: alta`, mientras `L` y `Ap` derivados del plano figuran como `media`. Una respuesta del propietario es una *procedencia*, no una garantía de exactitud. Además, la fórmula de densidad requiere definir geometría, dirección de análisis, muros que cuentan, continuidad, cotas, área y parámetros de sitio; la foto o el bosquejo pueden no permitirlo. `determinista: si` describe la operación matemática, no la posibilidad de obtener sus entradas. El motor debe bloquear el cálculo o mostrarlo como **escenario condicionado** cuando falte una entrada, una cota o su confirmación.
3. **La revisión humana propuesta deja afirmaciones normativas publicables sin aprobación.** §4.1 dice que el agente llena miles de fragmentos y §7b.2 permite citar fragmentos `verificado-agente` en explicaciones. Una cita correcta de página no vuelve correcta la extracción, paráfrasis o interpretación; puede ser especialmente peligrosa en límites y excepciones. Hay además una tensión entre «sin revisión humana salvo nivel norma» (§4.1) y «los fragmentos quedan en `verificado-agente`» (§7b.2). Toda afirmación normativa que el usuario vea como criterio, número, excepción o conclusión debe apuntar a un **pasaje y una regla aprobados por el ingeniero**, no solo a un fragmento procesado por agentes.
4. **Las decisiones normativas abiertas impiden liberar ciertas reglas.** §8 deja pendiente la autenticidad del texto E.070 y el tratamiento de la zona 4; `01_investigacion/00_SINTESIS.md` también deja abierta la comprobación de la Tabla 4 de S. La propuesta de equiparar zona 4 a 2–3 no debe convertirse en valor por defecto. Esas reglas deben quedar bloqueadas para un resultado conclusivo hasta que Sergio registre texto oficial, comparación de versiones y decisión técnica firmada. Para la demo, se puede escoger un caso que no active esa ambigüedad, sin ocultarla en el producto.

### Altos

5. **La prueba de «no contradicción» es circular.** §7b.3 dice que se garantiza generando tests del motor desde los casos de las mismas notas. Si la nota transcribe mal una desigualdad o una excepción, código y test pueden coincidir y seguir equivocados. Hace falta una segunda vía independiente: el ingeniero deriva casos límite del texto/tabla original, y se comparan a mano con el motor. Incluir igualdad exacta, justo por encima y por debajo, unidades y datos ausentes.
6. **La capa «común» pierde semántica al agregarse.** §4.3 pide que la nota-tema herede la capa de sus fragmentos. Una nota puede reunir norma peruana, norma colombiana y cartilla; un solo `pais`, `nivel`, `determinista`, `licencia` o `verificacion` agregado puede atribuir a todo el tema la condición de una sola fuente. La nota debe ser navegación y explicación; aplicabilidad, jerarquía y estado de aprobación pertenecen a cada regla y evidencia. La prioridad «E.070 > PUCP > internacional» (§4.3) tampoco resuelve versiones, materias distintas ni conflictos entre normas complementarias.
7. **Falta el contrato ejecutable entre corpus, extracción del plano y motor.** §7b.3 difiere el esquema `R-...` a otro diseño, pero los campos de §3 ya pretenden alimentar validadores. Sin contrato de entradas, unidades, condiciones de aplicabilidad, estados de salida y severidad, el 5 de diciembre la integración puede atascarse aunque el corpus esté terminado. También falta definir cómo se evita que una búsqueda textual dispare una regla de otro país o de una tipología no confirmada (§6).
8. **La evaluación solo mide selección de notas.** Las 20–30 preguntas de §6 y las 30 de §7b.7 no miden si se eligió el numeral correcto, si la respuesta está sustentada, si una excepción cambia el resultado, si el sistema se abstiene ante datos incompletos o si contamina una respuesta peruana con NSR-10. Para este caso, el falso «cumple» importa más que una nota mal enrutada. La evaluación debe cubrir respuesta, cita y decisión del motor de extremo a extremo.
9. **La transcripción de zonas por muestreo deja riesgo fuera de la demo.** §7b.8 propone revisar completamente los distritos de demo y muestrear el resto del Anexo II; §1 extiende el mismo tratamiento a municipios colombianos. Dos agentes que coinciden no constituyen una comprobación contra el documento original. Si se publica una tabla completa como fuente de decisiones, cada fila activa requiere control de integridad y una política de revisión; los lugares no aprobados deben dar `no_evaluable`, no una zona supuesta. El identificador territorial y la versión de la tabla también deben quedar explícitos.

### Medios

10. **La planificación de volumen no cuadra con el inventario.** `02_corpus/README.md` afirma un total aproximado de 155.000 palabras, mientras la suma de las 18 filas ronda **402.000**. §4.1 y §5 planean procesar miles de fragmentos y todas las figuras, pero la estimación de esfuerzo y revisión parte de una escala menor. Corregir el inventario antes de asignar lotes, incluso si Sergio dispone de horas suficientes.
11. **La política de licencias es demasiado gruesa para publicación.** `licencia: publica` (§3) mezcla acceso público con permiso de redistribución; §7b.5 solo enumera algunos documentos. El README del corpus añade 12, 13 y 16–18 con condiciones distintas. Se necesita por artefacto `publicar_texto`, `publicar_imagen`, `publicar_datos`, atribución y URL de origen, revisados antes de generar el repositorio público. Una regla interna puede conservar una referencia a un documento que no se distribuye.
12. **La procedencia del artefacto es incompleta.** `generado_por` (§7b.4) ayuda, pero no permite detectar que cambió el PDF, la extracción o la edición del ingeniero. Guardar identificador de versión, hash del archivo fuente, fecha de revisión, revisor y relación entre regla, pasaje y prueba. La reproducibilidad por artefactos versionados solo sirve si se conoce qué versión produjo cada salida.

## 3. Qué recortaría

- **Fichas de toda figura o tabla «útil» de 18 documentos** (§4.2, §5). Para el MVP, fichar solo tablas que alimentan reglas y 5–10 imágenes que explican errores frecuentes en la demo. Las cartillas regionales y material de vivienda existente de `02_corpus/README.md` pueden quedar como bibliografía, sin procesamiento automático.
- **Tres capas completas en miles de fragmentos** (§3–5). Los campos ricos deben exigirse a reglas y evidencia publicada. Los demás fragmentos pueden tener metadatos mínimos para búsqueda. «~30 notas» (§4.3) es una meta editorial, no un requisito del producto: empezar por las que cubren el recorrido demostrable de ambos países.
- **Router con Jev/Laya/Kev y reescritura LLM por defecto** (§6). Primero medir FTS5 con vocabulario de propietarios, filtro de país y enlaces explícitos. Añadir router solo si mejora casos reales que FTS5 falla sin empeorar abstención o contaminación de jurisdicción.
- **Doble verificación por agentes de todo el corpus** (§5). Reservarla para extracción difícil y tablas; destinar la revisión del ingeniero a reglas, excepciones, casos límite y afirmaciones que llegan al usuario. La disponibilidad de Sergio justifica una revisión humana amplia de *lo decisorio*, no la transcripción exhaustiva de material periférico.

## 4. Qué falta para el propósito

1. **Matriz de cobertura y estado de liberación por país**: requisito, alcance, fuente/version, entrada observable, regla, prueba independiente, aprobación, pantalla que lo muestra y texto de salida. Debe separar «implementado» de «evaluable con este plano» (§1, §7).
2. **Modelo de incertidumbre de la entrada**: dato extraído, dato corregido, dato confirmado, dato documentado, dato desconocido; cota/unidad/escala y referencia visual; tratamiento de inconsistencias entre respuestas. Una confirmación del usuario no elimina la advertencia de que el plano puede ser incompleto (§3; `IDEA.md`, «Entrada del plano»).
3. **Estados de respuesta para el usuario**: hallazgo, cálculo condicionado, dato faltante, fuera de alcance y derivación. El copy debe distinguir «se comprobó este requisito con estos datos» de «la vivienda cumple» (§3 y §6).
4. **Paquete de demo reproducible**: uno o dos planos públicos o sintéticos, tabla de entradas confirmadas, ubicación y suelo de prueba, resultados esperados por país, citas visibles y ruta de recuperación si la extracción de imagen falla. La rúbrica da 25 puntos a producto y 25 a demo (`README.md`, §8); el corpus debe servir a ese flujo concreto.
5. **Criterios de licencia y vigencia antes de publicar**: versión normativa contrastada con fuente oficial, efecto de modificaciones pertinentes, tabla de permisos por documento y licencia de cada derivado (§7b.5, §8).

## 5. Cambios concretos

### Esquema YAML

Mantendría la nota-tema como índice. Añadiría una entidad `regla` aprobable de forma independiente y enlazada a evidencia exacta. Ejemplo de contrato, con valores ilustrativos y sin aprobar ninguna interpretación normativa:

```yaml
id: R-PE-E070-19.2b
jurisdiccion: PE
alcance: {sistema: mamposteria_confinada, pisos: [1, 2]}
fuente:
  doc_id: E070-2006
  version_id: pendiente_cotejo_oficial
  sha256_pdf: pendiente
  pagina_pdf: 23
  numeral: "19.2b"
  pasaje_id: E070-2006#19.2b
aplicabilidad:
  condiciones: [tipologia_confirmada, ubicacion_resuelta, datos_geometricos_suficientes]
  bloqueos: [version_normativa_no_aprobada, entrada_sin_cota, parametro_suelo_desconocido]
entradas:
  - {id: area_planta, unidad: m2, origen_permitido: [plano_acotado, usuario_confirmado], requerido: true}
  - {id: longitud_muros_x, unidad: m, origen_permitido: [plano_acotado, usuario_confirmado], requerido: true}
salidas: [cumple_requisito, no_cumple_requisito, no_evaluable, no_aplica]
evidencias: [E070-2006#19.2b]
pruebas_independientes: [TC-PE-19.2b-limite, TC-PE-19.2b-dato-ausente]
revision: {estado: bloqueada, revisor: null, fecha: null, motivo: cotejo_oficial_pendiente}
publicacion: {afirmacion_normativa_permitida: false}
```

En los datos de entrada, reemplazar `confiabilidad: alta/media/baja` (§3) por `origen`, `estado_confirmacion`, `unidad`, `evidencia_visual` y `incertidumbre` cuando proceda. En tablas, añadir `clave_territorial`, `nombre_original`, `version_fuente`, `fila_pagina`, `revisado_por` y `estado`; impedir que filas sin aprobación alimenten reglas. En cada pieza publicable, añadir permisos de texto, imagen y datos. No propagar por herencia a una nota los campos normativos de sus fuentes (§4.3).

### Tubería y verificación

1. **Antes de extraer en masa**, congelar inventario de PDFs, versiones, hashes, licencias y matriz mínima de requisitos. Resolver o bloquear explícitamente E.070 «PROYECTO», zona 4 y Tabla 4 de S (§8). Corregir el total de palabras del README del corpus.
2. **Procesar primero el recorrido de demo**: fragmento original → regla → entradas confirmables → casos límite → texto para propietario → pantalla. Después ampliar cobertura. Los fragmentos automáticos quedan como candidatos hasta que una regla aprobada los use (§5).
3. **Separar transcripción, interpretación y aprobación**. Una transcripción puede coincidir entre agentes y aun así estar mal. Para toda tabla *publicada como decisoria*, hacer comparación automática entre dos capturas y revisión humana de la imagen original, al menos de cada fila que se habilite. Registrar discrepancias y resolverlas antes de exportar CSV activo (§5 y §7b.8).
4. **Crear pruebas independientes** desde fuente original, escritas o validadas por Sergio sin copiar la salida de la nota. Probar límites, inversión de desigualdad, cambio de país, versión, piso, ubicación, suelo desconocido, medidas incompatibles y falta de cotas. Hacer que el despliegue falle si una regla activa carece de cita, aprobación o pruebas (§7b.3).
5. **Publicar dos artefactos**: corpus consultable y paquete de reglas aprobadas. El índice puede contener candidatos; la app solo carga el paquete aprobado para producir resultados normativos. Anclar cada resultado a ID de regla, versión de norma, entradas usadas y enlace al pasaje (§5–6).

### Evaluación del RAG y del producto

Crear un conjunto ciego, revisado por el ingeniero, de **al menos 60 casos**: 20 Perú, 20 Colombia y 20 ambiguos/adversariales (país omitido, vocabulario coloquial, cita falsa, conflicto de fuentes, dato faltante, tipología fuera de alcance). Añadir algunos casos reales redactados por personas ajenas al corpus para reducir el sesgo de §7b.7. Registrar para cada caso: pasaje y regla esperados, respuesta aceptable, estado esperado y si debe abstenerse.

Medir por separado: recuperación de fuente correcta en top 3, exactitud de país/versión, fidelidad de cada afirmación a su cita, resultados de reglas, abstención y falsos «cumple». Comparar FTS5 solo con cualquier router sobre el *mismo* conjunto (§6). Puerta de liberación propuesta: **cero falsos «cumple» en los casos revisados, cero resultados sin regla aprobada y cita comprobable, y 100 % de casos de demo reproducibles**. Las cifras no certifican seguridad fuera del conjunto; sirven para decidir qué funciones mostrar como verificadas y cuáles dejar como `no_evaluable`.

## 6. Veredicto (cinco líneas)

1. La estructura de fuentes, numerales y tablas es una buena base auditable.
2. El principal riesgo es convertir datos inciertos y cobertura parcial en una conclusión de cumplimiento.
3. Antes del 5 de diciembre, hay que cerrar el contrato de reglas y aprobar lo que llega al usuario.
4. Reducir procesamiento periférico libera tiempo para pruebas independientes y una demo reproducible.
5. Aprobaría el diseño solo como borrador; liberaría cada regla y cada conclusión por separado.
