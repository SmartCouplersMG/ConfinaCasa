# Diseño — Esquema del corpus, las reglas y el RAG (ConstruThon 2026)

Estado: **v2, aprobada por Sergio el 28-nov-2026**, que incorpora la revisión crítica de Codex ([REVISION_CODEX.md](REVISION_CODEX.md)).
Responsable del corpus: Sergio Medina. Construcción guiada por Claude, **antes del 5-dic**.

## 1. Intención

El corpus es la biblioteca del asistente para propietarios autoconstructores de viviendas de mampostería confinada de 1 y 2 pisos. Su resultado depende del país:

- **Colombia:** verificación de los requisitos empíricos de la NSR-10, Título E.
- **Perú:** pre-chequeo contra la E.070-2006 y la E.030-2026. En Perú no existe vía empírica.

En la demo, el mismo plano se evalúa con ambos países.

**Principio rector:** el mayor riesgo es convertir datos inciertos o una cobertura parcial en un "cumple" falso. Todo lo que el usuario ve como criterio, número, excepción o conclusión sale de una **regla aprobada por el ingeniero** y de su **pasaje aprobado**. Los fragmentos procesados por agentes sirven para buscar, no como autoridad.

Objetivos:
- Reglas ejecutables, con un contrato explícito de entradas, aplicabilidad, bloqueos, salidas y pruebas.
- Una matriz de cobertura por país que separe tres cosas: lo implementado, lo evaluable con este plano y lo aprobado.
- Trazabilidad completa: regla, pasaje, documento, versión, hash, página y numeral.
- Una demo reproducible para ambos países.

No-objetivos: base vectorial (fase 2, si las pruebas lo piden), vivienda existente (fase 2, con la AIS 410-23) e integración con el vault personal.

Anti-objetivos, es decir, fracasos aunque la app funcione:
- Un falso "cumple".
- Un resultado sin regla aprobada y sin cita comprobable.
- Una regla de un país aplicada en el otro.
- Publicar texto, imagen o datos sin permiso.

## 2. Enfoques considerados

| Enfoque | Qué es | Decisión |
|---|---|---|
| **A. Reglas aprobadas, evidencia y búsqueda** | La regla (aprobable) enlaza a pasajes aprobados. Los fragmentos sirven para buscar con FTS5, y las notas-tema para navegar y explicar | **Elegido** |
| B. Solo fragmentos con base vectorial | Chunks de tamaño fijo con embeddings | Descartado: pierde los numerales, no tiene contrato de reglas y el vocabulario del propietario no coincide con el de la norma |
| C. Solo notas curadas | ~30 notas sin fragmentos | Descartado: no permite citas textuales ni una búsqueda amplia |

## 3. Entidades

### 3.1 Documento (inventario congelado)

```yaml
doc_id: E070-2006
archivo: 02_corpus/02_E070-2006_copia-UPN.pdf
sha256: <hash>
version_id: DS-011-2006-VIVIENDA
estado_version: pendiente_cotejo_oficial   # verificada | pendiente_cotejo_oficial | no_vigente
jurisdiccion: PE                           # PE | CO | INT
tipo: norma                                # norma | cartilla | manual | informe | tesis
permisos: {publicar_texto: si, publicar_imagen: si, publicar_datos: si,
           atribucion: "MVCS, NT E.070 (2006)", url_origen: <url>}
procesamiento: completo                    # completo | parcial:<secciones> | solo-busqueda | bibliografia
```

Antes de extraer en masa se congelan el inventario, los hashes, las versiones y los permisos. El nivel de `procesamiento` se asigna por documento (ver §6).

### 3.2 Regla (aprobable por separado, es lo que decide)

```yaml
id: R-PE-E070-19.2b
jurisdiccion: PE
alcance: {sistema: mamposteria_confinada, pisos: [1, 2]}
naturaleza: requisito-prescriptivo   # requisito-prescriptivo | metodo-de-calculo | procedimiento-constructivo
                                     # | criterio-de-juicio | dato-tabulado
automatizacion: validador+confirmacion  # validador | validador+confirmacion | checklist | solo-explicar | derivar
fuente:
  doc_id: E070-2006
  version_id: DS-011-2006-VIVIENDA
  sha256_pdf: <hash>
  pagina_pdf: 23
  numeral: "19.2b"
  pasaje_id: E070-2006#19.2b
formula: "sum(L*t)/Ap >= Z*U*S*N/56"   # si aplica
aplicabilidad:
  condiciones: [tipologia_confirmada, ubicacion_resuelta, datos_geometricos_suficientes]
  bloqueos: [version_normativa_no_aprobada, entrada_sin_cota, parametro_suelo_desconocido, zona_no_aprobada]
entradas:
  - {id: area_planta,      unidad: m2, origen_permitido: [plano_acotado, usuario_confirmado], requerido: true}
  - {id: longitud_muros_x, unidad: m,  origen_permitido: [plano_acotado, usuario_confirmado], requerido: true}
  - {id: Z, unidad: "-", origen_permitido: [tabla:E030-AnexoII], requerido: true}
salidas: [cumple_requisito, no_cumple_requisito, no_evaluable, no_aplica]
severidad_si_no_cumple: alta          # alta (rojo) | media | derivar
texto_usuario: {cumple: "...", no_cumple: "...", no_evaluable: "..."}
evidencias: [E070-2006#19.2b, E070-2006#17]
pruebas_independientes: [TC-PE-19.2b-limite, TC-PE-19.2b-encima, TC-PE-19.2b-debajo, TC-PE-19.2b-dato-ausente]
revision: {estado: bloqueada, revisor: null, fecha: null, motivo: cotejo_oficial_pendiente}
  # borrador | en_revision | aprobada | bloqueada
publicacion: {afirmacion_normativa_permitida: false}
generado_por: {borrador: claude-opus, aprobado_por: null}
```

Reglas de liberación:
- La app **solo carga las reglas `aprobada`** que tengan cita y pruebas independientes. Si una regla activa no tiene aprobación, cita o pruebas, **el build falla**.
- Una regla bloqueada nunca produce cumple ni no cumple: produce `no_evaluable` con su motivo.
- Antes de ejecutarse, cada regla se filtra por `jurisdiccion` y `alcance`, así que no puede dispararse una regla de otro país.

### 3.3 Prueba independiente

```yaml
id: TC-PE-19.2b-limite
regla: R-PE-E070-19.2b
derivada_de: "texto original E.070 19.2b + Anexo II E.030"   # nunca de la nota
autor: Sergio
entradas: {...}
salida_esperada: cumple_requisito
tipo: limite        # limite | encima | debajo | dato-ausente | unidad | cambio-pais | fuera-alcance
```

Las pruebas las escribe o valida Sergio a partir del texto original, sin copiar la salida de la nota. Así se rompe la circularidad entre nota, código y test.

### 3.4 Pasaje (evidencia aprobada)

Es un fragmento que una regla usa como evidencia. Lleva el texto literal (o un resumen, si la licencia no permite el texto), el documento, la versión, la página y el numeral. Su estado es `candidato` o `aprobado`. Solo los pasajes aprobados se muestran como cita normativa.

### 3.5 Fragmento (búsqueda, automático)

- Unidad estructural: artículo o numeral en las normas, y sección o página en las cartillas. Cada tabla completa es un fragmento.
- **Metadatos mínimos:** `id`, `doc_id`, `jurisdiccion`, `paginas`, `numeral`, `titulo`, `texto`/`resumen`, `temas`, `estado: candidato`.
- La capa de análisis completa (naturaleza, determinismo, fórmulas) se exige **solo en reglas y en fichas de tablas decisorias**, no en los miles de fragmentos.
- Almacenamiento: `02_corpus/fragmentos/<doc>.jsonl`, de donde se genera `02_corpus/indice.sqlite` (FTS5).

### 3.6 Tabla decisoria (CSV)

Son las tablas que alimentan reglas: zonas del Anexo II de la E.030, Apéndice A-4 de la NSR-10, Tabla 2 de la E.070, Tabla N°4 de S, tablas de Mo y de espesores del Título E, entre otras.

```yaml
id: TAB-PE-E030-AnexoII
doc_id: E030-2026
version_fuente: RM-183-2026
clave_territorial: ubigeo        # ubigeo (PE) | divipola (CO)
columnas: [ubigeo, departamento, provincia, distrito, nombre_original, zona, fila_pagina]
estado_por_fila: si              # cada fila: pendiente | aprobada
revisado_por: null
```

- Hay dos transcripciones independientes, que se comparan celda por celda. **Además**, el humano revisa contra la imagen original cada fila que se habilita.
- Una fila no aprobada devuelve `no_evaluable`; nunca se supone una zona.

### 3.7 Ficha de figura (solo las necesarias)

Se hacen fichas solo para **las tablas decisorias** y para **5 a 10 imágenes de errores frecuentes** que use la demo. Campos:
- `decision_que_permite`;
- `consultar_cuando` / `no_consultar_cuando`;
- qué se puede concluir y qué no;
- permisos de imagen.

### 3.8 Nota-tema (navegación y explicación)

Hay unas 30 notas, pero esa es una meta editorial: primero se hacen las que cubren el recorrido de la demo en ambos países. **No heredan campos normativos.** La aplicabilidad, la jerarquía y la aprobación viven en cada regla. Las secciones son:
1. para qué sirve;
2. cómo se usa;
3. fórmulas y métodos clave, con enlace a cada regla;
4. entradas necesarias;
5. límites de aplicabilidad;
6. explicación para el propietario;
7. errores comunes;
8. cuándo consultar a un ingeniero;
9. conflictos entre fuentes, con el país y la versión de cada una;
10. reglas, pasajes y fichas enlazadas.

## 4. Modelo de incertidumbre de la entrada (contrato con la app)

Cada dato de la vivienda lleva:

```yaml
valor: 3.20
unidad: m
origen: plano_acotado            # plano_acotado | plano_sin_cota | usuario | tabla | defecto
estado: confirmado               # extraido | corregido | confirmado | documentado | desconocido
evidencia_visual: {pagina: 1, bbox: [..]}   # si salió del plano
incertidumbre: "cota leída a mano alzada"
```

- La respuesta del propietario es una **procedencia, no una garantía**.
- Si falta una entrada requerida o la confirmación, la regla devuelve `no_evaluable`, o se muestra como **escenario condicionado** con el supuesto visible.
- Cuando dos datos no son consistentes entre sí, se marcan y se piden de nuevo.

## 5. Estados de respuesta al usuario

| Estado | Significado | Texto tipo |
|---|---|---|
| hallazgo | Una regla aprobada da no cumple | "Este requisito no se cumple con estos datos: …" |
| cumple_requisito | Una regla aprobada da cumple | "Se comprobó este requisito con estos datos" (nunca "su casa cumple") |
| condicionado | Se calculó con un supuesto | "Si X fuera …, entonces …" |
| dato_faltante | Falta una entrada | "Necesito …" |
| fuera_de_alcance | La regla no aplica o está bloqueada | "Esto no lo puedo evaluar porque …" |
| derivar | Requiere juicio profesional | "Consulte a un ingeniero porque …" |

**Conclusión global en Colombia:** "cumple los requisitos empíricos del Título E" **solo si** todos los requisitos aplicables de la matriz de cobertura están en `cumple`. Si queda alguno en `no_evaluable`, el resultado es "**verificación incompleta**".
**Conclusión global en Perú:** nunca hay "cumple". El resultado es "pre-chequeo: N hallazgos; requiere diseño por ingeniero".

## 6. Matriz de cobertura y alcance de procesamiento

`03_diseno/MATRIZ_COBERTURA_<PE|CO>.csv` tiene una fila por requisito aplicable con estas columnas:
- `requisito`, `fuente/version`, `entrada_observable` (sí, no o parcial);
- `regla_id`, `pruebas`, `estado_aprobacion`;
- `evaluable_con_plano`, `pantalla`, `texto_salida`.

| Nivel de procesamiento | Documentos |
|---|---|
| **completo** (reglas, pasajes, tablas decisorias) | E.070-2006, E.030-2026 (solo lo aplicable a 1 y 2 pisos), NSR-10 Título E y, del Título A, la parte que remite el Título E (A.2 y A-4), Decreto 945/2017 (cambios a A-4) |
| **parcial** (notas-tema, tips, errores frecuentes) | PUCP 2004/2005, CMN 2018, UNGRD 2021, Comentarios E.070 cap. 4, MVCS/Kuroiwa, Aceros Arequipa, Javeriana, Swisscontact (errores), tesis Mosqueira-Tarque |
| **solo búsqueda** (fragmentos con metadatos mínimos) | AIS 2001, COSUDE, Minvivienda rural, Ley 400 |
| **bibliografía** (fase 2) | AIS 410-23, Build Change 2015 |

## 7. Tubería

1. **Congelar:** inventario, hashes, versiones y permisos. Resolver o bloquear de forma explícita la E.070 "PROYECTO", la zona 4 y la Tabla 4 de S.
2. **Recorrido de demo primero:** pasaje original → regla → entradas confirmables → pruebas independientes → texto para el propietario → pantalla. Después se amplía la cobertura.
3. **Fragmentar:** texto por página (pdftotext/markitdown) → fragmentos.jsonl. Haiku llena los metadatos mínimos.
4. **Tablas decisorias:** se renderiza la página y dos agentes transcriben de forma independiente. Se comparan celda por celda, Sergio revisa cada fila que se habilita, y luego se exporta el CSV.
5. **Reglas:** Opus (perfil de ingeniero estructural) redacta un borrador desde el pasaje. Sergio interpreta, escribe las pruebas independientes y aprueba.
6. **Figuras:** solo las de §3.7, con `extract_figures.py` de graphify-enrich y Haiku visión.
7. **Notas-tema:** Opus las redacta enlazando reglas y pasajes. Sergio revisa las del recorrido de demo.
8. **Publicación:** se generan dos artefactos.
   - **Paquete de reglas aprobadas:** reglas, pasajes aprobados y CSV aprobados. Es lo único que la app usa para decidir.
   - **Corpus consultable:** fragmentos y notas, con su índice FTS5. Se publica filtrado por permisos.

Ejecución: subagentes de Claude Code. Cada artefacto registra `generado_por`, el `sha256` de su fuente, la fecha, el revisor y el estado.

## 8. Consulta (RAG agéntico)

1. Se detecta o confirma el país. **Las consultas se filtran por jurisdicción.**
2. La pregunta se reescribe a lenguaje técnico con el glosario de sinónimos del propietario.
3. FTS5 busca sobre fragmentos y notas. Un router (Jev o Laya/Kev) entra **solo si supera a FTS5** en el set de evaluación.
4. El agente responde citando solo pasajes aprobados. Si la fuente es solo un fragmento candidato, lo indica como "referencia no verificada". Sin fuente → "no tengo fuente; consulte a un ingeniero".
5. Los resultados normativos salen siempre del motor de reglas, nunca del LLM.

## 9. Evaluación y puerta de liberación

**Set ciego** de al menos 60 casos, revisado por Sergio: 20 de Perú, 20 de Colombia y 20 ambiguos o trampa. Los ambiguos incluyen país omitido, lenguaje coloquial, cita falsa, conflicto entre fuentes, dato faltante y tipología fuera de alcance. Se agregan casos redactados por personas ajenas al corpus, por ejemplo Miguel Angel. Se construye por etapas: primero los casos de la demo.

Cada caso registra el pasaje y la regla esperados, el estado esperado y si el sistema debe abstenerse. Se mide:
- recuperación en el top 3;
- exactitud de país y versión;
- fidelidad a la cita;
- resultado de las reglas;
- abstención;
- falsos "cumple".

**Puerta de liberación:**
- **cero falsos "cumple"**;
- **cero resultados sin regla aprobada ni cita comprobable**;
- **100 % de los casos de demo reproducibles.**

## 10. Paquete de demo

- Uno o dos planos de prueba (sintéticos o públicos), válidos para ambos países.
- La tabla de entradas confirmadas, con ubicación y suelo de prueba elegidos para **no activar ambigüedades abiertas** (zona 4, Tabla 4 de S).
- Resultados esperados por país, con las citas visibles.
- Un camino alternativo si la lectura de la imagen falla: carga manual de la tabla de muros.

## 11. Licencias y publicación

- Cada documento lleva `publicar_texto`, `publicar_imagen` y `publicar_datos`.
- Docs 05, 07 y 13 (Javeriana): solo resúmenes propios con cita; no se publican texto, imágenes ni CSV.
- Doc 23 (UNGRD, CC BY-NC-ND): se permite la cita textual con atribución, pero no obras derivadas. Las notas son propias y citan, no adaptan su contenido.
- Doc 04 (CMN, CC BY-NC-SA): lo derivado de él se publica bajo CC BY-NC-SA 4.0, con atribución.
- Los PDFs no se suben al repo.

## 12. Decisiones abiertas (bloquean reglas hasta resolverse)

| Decisión | Responsable | Mientras tanto |
|---|---|---|
| ~~E.070: la copia UPN dice "PROYECTO"~~ **Resuelta 28-nov (opción A, [COTEJO_E070.md](COTEJO_E070.md))** | Sergio | Copia UPN verificada contra la compilación MVCS dic-2006; reglas E.070 en `borrador` |
| Tratamiento de la zona 4 en la E.070 | Sergio (+ Miguel Angel) | Zona 4 → `no_evaluable` en las reglas afectadas |
| Tabla N°4 de S (E.030-2026): revisión visual | Sergio | Reglas con S → `no_evaluable` si no está aprobada |
| ~~Mo para Aa 0,45–0,50 (Título E)~~ **Decidida 29-nov: extrapolar con advertencia** | Sergio | Mo = 38,0 / 42,0 (regresión, ver R-CO-NSR10-E.3.6.4); resultado condicionado |
| Quién firma los planos (Ley 29090 PE / Título E CO) | Investigación | Texto de salida sin afirmar requisitos de licencia |
| Elección de stack (Streamlit o Next.js) | Equipo | El contrato JSON/CSV no depende del stack |
