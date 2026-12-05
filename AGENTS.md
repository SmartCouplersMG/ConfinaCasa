# AGENTS.md — guía para cualquier agente que trabaje en este proyecto

**Última actualización:** 30-nov-2026. Responde siempre en español. Responsable del corpus y de toda aprobación: **Sergio Medina** (ingeniero estructural). Compañero de equipo: Miguel Angel Quisque Mamani.

Este archivo es el mapa corto. La historia completa, con cada decisión, está en `CLAUDE.md`; léelo después de este.

## 1. Qué es

App web (usable en celular) para **propietarios que autoconstruyen viviendas de albañilería / mampostería confinada de 1–2 pisos**. El propietario sube un bosquejo o plano y su ubicación; un modelo de visión lee el plano; el propietario confirma los muros en una tabla; un **motor de reglas en Python** evalúa y cita la norma; la app deriva a un ingeniero cuando corresponde.

- **Perú:** pre-chequeo con E.070-2006 + E.030-2026. **Nunca dice "cumple"** (E.070 2.3: no hay vía empírica).
- **Colombia:** requisitos empíricos de NSR-10 Título E (solo programas de menos de 5 viviendas y menos de 2000 m², A.1.3.11 del D.945/2017).
- **Hackathon ConstruThon (AECODE):** construcción, entrega y Demo Day el **sábado 5-dic-2026, 9:00–17:00, Lima**. Todo lo hecho antes se declara como **componente previo** (§6.6 de las bases).

## 2. Leer en este orden

1. `AGENTS.md` (este archivo).
2. `IDEA.md` — decisiones de producto.
3. `03_diseno/ESQUEMA_CORPUS.md` — diseño v2 aprobado: reglas, pruebas, matriz de cobertura, puerta de liberación. **Guía principal.**
4. `CLAUDE.md` — estado detallado y decisiones de Sergio, en orden cronológico.
5. Según la tarea: `03_diseno/COTEJO_*.md`, `03_diseno/NORMATIVA_APLICABLE_CO.md`, `03_diseno/DETALLES_CONSTRUCTIVOS.md`, `02_corpus/README.md`.

## 3. Mapa del proyecto

```
ConstruThon_AECODE_2026/
├── AGENTS.md · CLAUDE.md · IDEA.md · README.md
├── 00_bases/                  bases del hackathon (PDF, fuera de git)
├── 01_investigacion/          síntesis + A normativa, B estado del arte, C y D cartillas
├── 02_corpus/                 LO QUE SE CONSULTA
│   ├── 01_…pdf … 27_…pdf      27 documentos fuente (fuera de git); 25–27 = E.020, E.050 y E.060 de Perú
│   ├── inventario.yaml        ficha de cada doc: origen, licencia, sha256, estado_version, alcance verificado
│   ├── fragmentos/*.jsonl     2.189 fragmentos (normas por numeral, resto por página)
│   ├── indice.sqlite          búsqueda FTS5 (se regenera; fuera de git)
│   ├── _cotejo_E070/          compilación oficial MVCS (E.070 y también E.020) para cotejar (fuera de git)
│   ├── _cotejo_E030/          separata oficial de El Peruano de la E.030-2026 (fuera de git)
│   └── _scripts/              fragmentar.py · indexar.py · cobertura.py
├── 03_diseno/                 CÓMO SE USA EL CORPUS
│   ├── ESQUEMA_CORPUS.md      diseño v2 aprobado
│   ├── COTEJO_*.md            cotejos de versión: E.070, Título E, Título A + D.945
│   ├── NORMATIVA_APLICABLE_CO.md   decretos y actas que aplican en Colombia
│   ├── DETALLES_CONSTRUCTIVOS.md   comparación PE/CO de detalles (unión, columnas, vigas, juntas…)
│   ├── MATRIZ_COBERTURA_PE.csv / _CO.csv   requisitos y qué regla los cubre
│   ├── notas/                 11 notas-tema APROBADAS + instrucciones + auditor
│   ├── glosario/glosario.csv  palabra del propietario ↔ término de la norma
│   ├── evaluacion/            set de 60 casos APROBADOS + validadores
│   ├── grafo/                 corpus_3d.html (vista 3D del corpus)
│   ├── esquemas_3d/           detalles_3d.html: 7 esquemas 3D con acero y fichas (+ qa/ revisión)
│   └── hoja_detalles.py       genera REVISION_DETALLES.md
├── 04_reglas/                 LO QUE DECIDE
│   ├── PE/R-PE-E070-19.2b.yaml        densidad mínima de muros (APROBADA)
│   ├── PE/R-PE-E070-14.yaml           diafragma rígido y continuo (BORRADOR, sin motor)
│   ├── CO/R-CO-NSR10-E.3.6.4.yaml     longitud mínima de muros, coeficiente Mo (APROBADA)
│   ├── CO/R-CO-NSR10-E.4.4.3.yaml     vigas de amarre en anillos cerrados (BORRADOR, sin motor)
│   ├── pasajes/*.yaml         174 pasajes APROBADOS (texto literal de la norma)
│   │   └── revision/          imágenes de evidencia de cada pasaje (sí van a git)
│   ├── pruebas/TC-*.yaml      24 pruebas de Sergio para las 2 reglas aprobadas + 7 de diafragma (TC-DIAFRAGMA) + resultados
│   └── tablas/                Anexo II PE (1.892 distritos), A-4 CO (1.123 municipios), aprobaciones.csv (5 filas)
├── 05_demo/
│   ├── plano_prueba/          vivienda 6 × 10 m de prueba (tabla de muros, plano, cálculo de referencia)
│   └── plano_usuario_12x10/   revisión del esquema 12 × 10 m de Sergio + visor
└── motor/                     motor.py · puerta.py · correr_pruebas.py
```

## 4. Cómo encajan las piezas

**PDF** (inventario, `estado_version: verificada`) → **pasaje** (texto literal + imagen, aprobado por Sergio) → **regla** (fórmula y comparación que citan pasajes; valores por ubicación desde las tablas) → **pruebas** (de Sergio) → **puerta** (`motor/puerta.py` libera solo reglas aprobadas, con pasajes aprobados, documento verificado y pruebas que pasan) → **motor** (evalúa la tabla de muros confirmada).

Las **notas-tema** y la **búsqueda** son el lado del asistente: explican y responden, pero nunca ponen una cifra propia. Las cifras salen de los pasajes.

## 4b. Scripts: qué resuelven y qué validan

| Script | Etapa de la metodología | Qué hace | Qué valida o produce |
|---|---|---|---|
| `02_corpus/_scripts/fragmentar.py` | Corpus | Parte los 24 PDF: normas por numeral, el resto por página; deja fuera bibliografía y tablas que van a CSV | `02_corpus/fragmentos/*.jsonl` (1.869 fragmentos) |
| `02_corpus/_scripts/indexar.py` | Búsqueda del asistente | Índice SQLite FTS5 por capas (notas y normas primero), glosario, `MODIFICADO_POR` (texto que un decreto reemplazó), título con peso 5 | `indice.sqlite`; `--buscar "…" --pais PE` |
| `02_corpus/_scripts/cobertura.py` | Corpus | Cruza temas de confinada × documentos y referencias a otras normas | `03_diseno/COBERTURA_CORPUS.md` |
| `04_reglas/tablas/_scripts/extraer_AnexoII.py` | Datos por ubicación (PE) | Doble transcripción (PyMuPDF + pdfplumber) del Anexo II de la E.030-2026 | `TAB-PE-E030-AnexoII.csv` (zona por distrito) + discrepancias; respeta `aprobaciones.csv` |
| `04_reglas/tablas/_scripts/extraer_A4.py` | Datos por ubicación (CO) | Doble transcripción del Apéndice A-4 + correcciones D.092/2011 y D.945/2017 | `TAB-CO-A4.csv` (Aa por municipio) + discrepancias |
| `motor/motor.py` | Evaluación | Aplica las reglas aprobadas con aritmética exacta (`Fraction`); `IMPLEMENTA` declara cada control cubierto | Resultado por dirección y nivel, advertencias, derivaciones |
| `motor/correr_pruebas.py` | Validación del motor | Corre las pruebas de Sergio sin tocar sus salidas esperadas | `coinciden 24/24` |
| `motor/metodos.py` | Métodos (14/14 liberados por la puerta) | Funciones deterministas (Fraction) para simetría E.3.6-2, un plano ≤ mitad, espesores, altura/longitud libre, separación de columnas, aberturas, continuidad, proporción 15.3, σm 19.1b, Vm 26.3, fisuración 26.2, ΣVm ≥ VE 26.4, refuerzo horizontal 27.1, cortante basal E.030, cargas sobre el muro con la E.020 (Pm, Pg) y, con la E.060, desarrollo ℓd/ℓdg/ℓdc, traslape clase A/B, recubrimiento, Ec/Em y espesor mínimo de losa; cada resultado cita su pasaje y su estado | Autoprueba (valores calculados a mano) + evaluación del plano 6 × 10 m; `04_reglas/pruebas/TC-METODOS-plantilla.yaml`: 15 pruebas aprobadas por Sergio (30-nov) que corre la puerta |
| `motor/puerta.py` | Liberación | Solo deja pasar reglas aprobadas, con pasajes aprobados, documento verificado, controles implementados y pruebas que pasan; lo mismo para los métodos de `metodos.py` con las pruebas de TC-METODOS (método sin pruebas = no liberado) | Código 1 si algo falta |
| `03_diseno/notas/_auditar_notas.py` | Asistente | Revisa las 10 secciones, que todo pasaje citado exista y esté aprobado, y que no haya copia literal de fuentes con licencia restringida | `0 problemas` |
| `03_diseno/evaluacion/validar_set.py` | Evaluación del sistema | Estructura del set de 60 casos, referencias, y aciertos de búsqueda top 3 / top 5 | `OK`; `40/46`, `44/46` |
| `03_diseno/evaluacion/evaluar_busqueda.py` | Evaluación | Semilla de 8 consultas de búsqueda | top 3 / top 5 (hoy 2/8 y 4/8) |
| `03_diseno/evaluacion/hoja_revision.py`, `03_diseno/hoja_detalles.py` | Revisión humana | Hojas legibles para que Sergio apruebe casos y pasajes | `REVISION_SET_v0.md`, `REVISION_DETALLES.md` |
| `03_diseno/grafo/construir_grafo.py` | Trazabilidad | Grafo 3D documento → fragmento → pasaje → regla → prueba → nota; lista pasajes sueltos | `corpus_3d.html` |
| `05_demo/plano_prueba/dibujar_plano.py` | Demo | Dibuja el plano 6 × 10 m de prueba desde `muros.csv` y `aberturas.csv` | `plano_prueba.pdf/.png` |
| `05_demo/plano_usuario_12x10/revisar.py` | Demo | Revisa el plano 12 × 10 m de Sergio: separación de columnetas (E.070 20.1b / E.4.3.3) y densidad con el motor; genera el visor | `revision.json`, `visor.html` |
| `03_diseno/esquemas_3d/detalles_3d.html` | Explicación al propietario | 7 esquemas 3D con acero y fichas citando pasajes (no es un script de Python; se prueba con Playwright, ver §7) | página publicada |

## 4c. ¿Ya se puede aplicar toda la metodología empírica?

**No todavía.** El **corpus** ya respalda casi todos los criterios con pasajes aprobados (el asistente puede explicarlos y citarlos), pero el **motor** solo evalúa automáticamente el criterio central de cada país: densidad de muros (PE) y longitud mínima de muros con Mo (CO), más los controles de alcance y de datos. El resto hoy se explica, no se evalúa.

Leyenda: **Motor** = regla aprobada y evaluada · **Método** = función determinista en `motor/metodos.py`, aún no liberada (faltan aprobación de pasajes, pruebas de Sergio y regla) · **Borrador** = regla escrita, falta aprobación, pruebas o motor · **Pasaje** = criterio respaldado por pasaje aprobado, sin regla · **Falta** = sin pasaje aprobado · **Diseño** = no es empírico, deriva al ingeniero.

**Perú (E.070-2006 + E.030-2026)**

| Criterio | Estado | Del plano | Respaldo |
|---|---|---|---|
| Zona sísmica por distrito | Motor (tabla: 5 de 1.892 filas aprobadas) | sí | E030 Anexo II, Tabla1 |
| Densidad mínima de muros por dirección | **Motor** | sí | 19.2b |
| Qué muros cuentan (continuidad, L ≥ 1,20 m, confinado) | Motor (dentro de 19.2b) | parcial | 17, 20.1 |
| Espesor efectivo t ≥ h/20 (h/25 en zona 1) | Pasaje | sí | 19.1a |
| Separación entre columnas ≤ 5 m y ≤ 2 h | Pasaje (lo calcula `revisar.py` del 12 × 10, no el motor) | sí | 20.1 |
| Muros a reforzar (≥ 10 % de la fuerza, perimetrales) | Pasaje; zona 4 abierta | parcial | 19.2a |
| Unidad de albañilería permitida por zona | Pasaje | con dato del propietario | 5.3 Tabla 2 |
| Diafragma rígido (lados ≤ 4, bordes con solera) | Borrador | sí | 14.1-14.6, 16.1 |
| Junta sísmica con el vecino | Pasaje | sí (Z, S, h) | E030 art. 52 |
| Configuración en planta (15.3: proporción 1 a 4) | Método (pasaje aprobado) | sí | 15-15.5 |
| Esfuerzo axial σm ≤ 0,2 f'm [1 − (h/35t)²] ≤ 0,15 f'm | Método (pasaje aprobado); Pm necesita cargas de la E.020, que no está en el corpus | no | 19.1b |
| Refuerzo horizontal obligatorio; Vm, fisuración, ΣVm ≥ VE; cortante basal E.030 | Método (pasajes aprobados); necesita cargas (E.020) y el reparto por rigidez | no | 27.1, 26.2-26.4, Tabla 9, E.030 arts. 17-36 |
| Detalles: unión, columnas, soleras, traslapes, concreto, recubrimiento, mortero, tuberías | Pasaje (se explican; se verifican en obra) | no | 11.x, 20.3-20.6, 27.3-27.4, 10.x, 8-9, 2.6-2.8 |
| Muros no portantes, parapetos y alféizares | Pasaje · Diseño (w, Tabla 12) | no | 15.6-15.7, 29-31 |

**Colombia (NSR-10 Título E)**

| Criterio | Estado | Del plano | Respaldo |
|---|---|---|---|
| Alcance (menos de 5 viviendas y menos de 2000 m², grupo I, 1–2 pisos) | **Motor** (control) | con datos del propietario | A.1.3.11 |
| Aa por municipio | Motor (tabla: 2 de 1.123 filas aprobadas) | sí | A-4, A.2.2.3 |
| Longitud mínima de muros (Mo · Ap / t) | **Motor** | sí | E.3.6.4, Tabla E.3.6-1 |
| Qué muros cuentan (confinados, continuos, sin aberturas) | Motor (dentro de E.3.6.4) | parcial | E.3.6.5, E.3.1.2 |
| Espesor nominal mínimo (Tabla E.3.5-1) | Pasaje | sí | E.3.5 |
| Altura libre ≤ 25 t y longitud libre ≤ 35 t | Pasaje | sí | E.3.5, E.3.5.1 |
| Muros en un mismo plano ≤ mitad de la longitud | Método | sí | E.3.6.3 |
| Simetría (ecuación E.3.6-2 ≤ 0,15) | Método (pasaje aprobado) | sí | E.3.6.6 |
| Continuidad vertical del 2.º piso (no perder más de la mitad) | Pasaje | sí | E.1.3.4.1.1 |
| Columnas: extremos, intersecciones y ≤ 35 t, 1,5 h, 4 m | Pasaje (lo calcula `revisar.py`, no el motor) | sí | E.4.3.3 |
| Vigas de amarre en anillos cerrados | Borrador | sí | E.4.4 |
| Aberturas (vanos < mitad del muro, separación > 500 mm, confinados) | Pasaje | sí | E.3.4 |
| Juntas (sugeridas; obligatorias con planta asimétrica) | Pasaje | parcial | E.1.3.3, E.1.3.4.3, A.6.5 |
| Cimentación (Tabla E.2.2-1), entrepiso (E.5), parapetos (E.5.4) | Pasaje | con datos del propietario | E.2.2, E.5 |
| Detalles: columnas, vigas, cintas, materiales, proceso | Pasaje (se verifican en obra) | no | E.4.x, E.6.x |
| Ap (área de cubierta o en planta) | Abierto: la Comisión no responde | — | actas 146 y 183 |

**Para cerrar la metodología** (en orden de impacto para la demo): convertir en reglas con motor los criterios "Pasaje + del plano: sí" (espesor, separación de columnas, aberturas, un plano ≤ 50 %, continuidad del 2.º piso, altura/longitud libre), aprobar y llevar al motor los dos borradores de diafragma, redactar los pasajes que faltan (simetría E.3.6.6; configuración E.070 15.1/15.3) y aprobar más filas de las tablas de ubicación. Cada regla nueva necesita las pruebas independientes de Sergio antes de pasar la puerta.

## 5. Reglas que no se negocian

1. **Solo Sergio aprueba.** Pasajes, reglas, notas, filas de tabla, pruebas y casos del set: tú los dejas en `estado: candidato` / `borrador` / `revisado_por: null`. Nunca cambies una aprobación ni una salida esperada sin su OK explícito.
2. **Cifras normativas solo desde un pasaje aprobado** con su `pasaje_id`. Si no está verificado, dilo. Toda cifra nueva se lee de la **imagen** de la página, no de la capa de texto (la copia UPN de la E.070 pierde números en las fórmulas).
3. **Lo que la norma no fija, se dice:** "la norma no lo fija". No rellenes con valores de cartillas presentados como normativos.
4. **Separa Perú y Colombia.** Nunca apliques la norma de un país al otro.
5. **Perú nunca dice "cumple"**; el resultado global es un pre-chequeo que deriva al ingeniero.
6. **No descargues nada sin permiso** (di nombre, origen y tamaño). Antes, revisa el corpus de Sergio: `G:\My Drive\03_CORPUS\01_Normas\` (decretos y 221 actas NSR-10).
7. **Actas:** lee solo los `ACTA_*.md`, nunca los `.notes.md`. No registres nombres de consultantes.
8. **Licencias:** respeta `publicar_texto` del inventario (si `no` o `por_confirmar`: solo resumen propio con cita).
9. **Secretos** (tokens, claves): nunca en git ni en el chat; van en `.env`.
10. **Verifica y muestra evidencia antes de decir "listo"** (salida de los comandos de §7). Si algo falla o se saltó un paso, dilo.

## 6. Trabajar en una rama

El proyecto **todavía no es un repositorio git**. Cuando Sergio lo inicialice (rama principal `main`), el flujo es:

```powershell
git switch main
git pull
git switch -c <tipo>/<tema-corto>     # p. ej. regla/pe-e070-19.1a, nota/aberturas, app/tabla-muros
```

- **Un tema por rama.** Prefijos: `regla/`, `pasaje/`, `nota/`, `tabla/`, `eval/`, `app/`, `esquema3d/`, `docs/`.
- **No subas:** PDFs del corpus y de las bases, `02_corpus/indice.sqlite` (se regenera), `_cotejo_E070/`, `__pycache__/`, `.playwright-mcp/`, capturas de `03_diseno/esquemas_3d/qa/`, `.env`, `.claude/settings.local.json`. Ya están en `.gitignore`.
- **Sí sube:** YAML, CSV, MD, scripts y las imágenes de evidencia de `04_reglas/pasajes/revision/` (son la prueba de cada aprobación).
- **Antes de pedir merge:** corre §7 y pega la salida en la descripción. Si tocaste un pasaje, una regla o una tabla, la aprobación de Sergio va en el propio archivo (`revisado_por`), no en el mensaje.
- **No hagas merge tú** ni reescribas `main`.
- Si tu rama toca `CLAUDE.md`, agrega tu avance al final de la sección que corresponda; no reescribas lo que hay.

## 7. Comandos de verificación (todos deben pasar)

Requisitos: Python 3.12 y `python -m pip install -r requirements.txt` (PyMuPDF, PyYAML, matplotlib). Ejecuta desde la raíz, con `python -I -X utf8`:

| Comando | Qué comprueba | Resultado esperado hoy |
|---|---|---|
| `python -I -X utf8 motor/puerta.py` | reglas liberables | `2/4 reglas liberadas` y **código 1**: las 2 aprobadas pasan; los 2 borradores de diafragma no tienen aprobación ni motor. El código 1 es esperado mientras existan borradores; lo que no puede pasar es que una regla aprobada quede fuera. Además `14/14 métodos liberados` (E.020, E.050 y E.060 cotejadas contra copias oficiales el 30-nov) |
| `python -I -X utf8 motor/correr_pruebas.py` | pruebas de Sergio contra el motor | `coinciden 24/24` |
| `python -I -X utf8 02_corpus/_scripts/indexar.py` | reconstruye `indice.sqlite` | `2189 fragmentos + 11 notas` |
| `python -I -X utf8 03_diseno/notas/_auditar_notas.py` | estructura, enlaces y licencias de notas | `11 notas, 0 problemas` |
| `python -I -X utf8 03_diseno/evaluacion/validar_set.py` | set de 60 casos + búsqueda | `estructura y referencias: OK`; `top3 40/46  top5 44/46` |
| `python -I -X utf8 03_diseno/grafo/construir_grafo.py` | grafo 3D del corpus | genera `corpus_3d.html` |

Búsqueda manual: `python -I -X utf8 02_corpus/_scripts/indexar.py --buscar "densidad de muros" --pais PE`.

**Esquemas 3D:** servir con `.claude/launch.json` → `esquemas-3d` (puerto 8767) y abrir `detalles_3d.html#qa`; con `#qa` la página expone la escena (`window.__qa`) para medir solapes con Playwright. El chequeo que debe dar 0 es "puntos de acero dentro de ladrillos". Publicado como página privada: https://claude.ai/artifact/9t6is5iTPhq9ymKTd575ta (solo la abre quien Sergio haya invitado).

## 8. Cómo agregar cada cosa

- **Pasaje:** copia el formato de `04_reglas/pasajes/SET_complementarios.yaml` (`pasaje_id`, `doc_id`, `version_id`, `numeral`, `fuente_trabajo`, `fuente_cita` si es E.070, `texto` literal, `evidencia`, `estado: candidato`, `revisado_por: null`). Renderiza la página con PyMuPDF (170–200 dpi) a `04_reglas/pasajes/revision/<doc>_<numeral>_p<NN>.png`. Revisa si un decreto lo modifica (`modificado_por`) y si hay actas (`actas`). Después pide una verificación independiente contra la imagen.
- **Regla:** sigue `03_diseno/ESQUEMA_CORPUS.md` y copia la estructura de una regla aprobada. Sin pruebas de Sergio, la puerta no la libera.
- **Nota-tema:** sigue `03_diseno/notas/_INSTRUCCIONES_NOTAS.md` (10 secciones fijas) y pasa el auditor.
- **Fila de tabla:** no edites los CSV a mano; las aprobaciones van en `04_reglas/tablas/aprobaciones.csv` (sobreviven a la regeneración con `04_reglas/tablas/_scripts/`).
- **Caso de evaluación:** en `03_diseno/evaluacion/SET_EVALUACION_v0.yaml`, con `revision: pendiente`.

## 9. Pendiente (lo más útil para el 5-dic)

- **Decidir el stack** de la app (Python + Streamlit vs Next.js + Vercel). El contrato JSON/CSV del motor no depende de esto.
- **Probar 2–3 modelos con visión** sobre `05_demo/plano_prueba` antes de elegir el que lee el plano.
- **Bosquejo a mano alzada** del plano de prueba.
- **Casos ciegos de Miguel Angel** para el set de evaluación.
- **Pruebas independientes de Sergio** para los controles nuevos del motor (tipología, entrada sin cota, uso mixto C6, etc.) y describir sus campos en las `entradas` de las reglas.
- **Más reglas:** las matrices de cobertura tienen 23 requisitos y solo 2 tienen regla.
- **Abiertos:** Ap (área de cubierta o en planta) sin respuesta de la Comisión; E.1.3.3 (junta obligatoria con planta asimétrica) frente a juntas sugeridas; pasajes de E.1 fuera del alcance verificado del Título E; tablas de ladrillos típicos inexistentes; zona 4 en reglas E.070 que citan "zonas 2 y 3".

## 10. Herramientas disponibles

- **Codex CLI** para revisiones críticas. El modelo por defecto de la configuración (`gpt-6.2-astra`) no está disponible para la cuenta; usa `-m gpt-6-astra`. Pasa el prompt por stdin (como argumento en PowerShell se rompe):
  `$p | codex exec --skip-git-repo-check -C <carpeta> -s read-only -m gpt-6-astra -o <salida> -`
- **Servidores locales** en `.claude/launch.json`: `grafo-corpus` (8765), `visor-12x10` (8766), `esquemas-3d` (8767).
- **Corpus de Sergio:** `G:\My Drive\03_CORPUS\01_Normas\01-NSR-10\` (`02-Ley-y-Decretos/`, `03-Actas-Reglamentarias/`). Sus notas personales están en el vault `C:\Sergio_Proyectos\00_VAULTS\00_CONOCIMIENTO` (no es parte de este proyecto).
