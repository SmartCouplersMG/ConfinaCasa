# Revisión de viviendas de mampostería confinada (ConstruThon 2026, AECODE)

App web, usable en el celular, para **propietarios que autoconstruyen** viviendas de **mampostería confinada de 1 y 2
pisos** en **Colombia** (NSR-10, Título E) y **Perú** (E.070 y E.030). El propietario dibuja su casa o sube un bosquejo
(foto, PDF o DXF), confirma los muros en el editor y la app:

- revisa los requisitos de la norma de su país y **cita el numeral** de cada resultado;
- marca los problemas en el plano y en el 3D, y propone mejoras (columnetas, muros, aberturas) que el motor vuelve a revisar;
- genera planos de borrador (plantas, cimentación, despieces, cortes, cubierta, cantidades) y una memoria de cálculo;
- estima el costo (materiales y mano de obra) y arma la lista de compras desde el mismo modelo 3D;
- **deriva a un ingeniero** lo que la norma no resuelve o lo que la app no puede verificar.

En Colombia verifica los requisitos del Título E («verificación incompleta» si falta un dato). En Perú hace un
**pre-chequeo de mínimos**: la E.070 no tiene vía empírica (art. 2.3), así que la app nunca dice «cumple».

> Los planos que genera son **borradores**: no son planos para construir. La decisión final es de la persona y del
> ingeniero responsable (bases, §2.3).

Equipo: Sergio Medina (ingeniero estructural) y Miguel Angel Quisque Mamani.

## Cómo probarla

- **Enlace para el jurado:** se envía por los canales oficiales junto con el código de acceso (túnel de Cloudflare,
  ver [app/DESPLIEGUE.md](app/DESPLIEGUE.md)).
- **En local** (Python 3.12):

  ```powershell
  python -m pip install -r requirements.txt
  python -m playwright install chromium
  python -X utf8 app/arrancar.py --puerto 8770
  ```

  Abrir `http://127.0.0.1:8770`. Sin clave de API funciona todo menos la lectura de fotos y PDF, el chat y «Mejorar con
  IA»; el DXF lo lee un script sin IA. Para la IA, crear `.env` en la raíz a partir de [env.ejemplo](env.ejemplo).
- **Recorrido corto:** «Usar un ejemplo» → «Casa de 2 pisos, 8 × 6 m» → elegir un municipio → «Revisar mi casa» →
  Mejora → «Mejorar con IA» → aceptar → revisar de nuevo. El video [05_demo/video/recorrido_app_2pisos.mp4](05_demo/video/recorrido_app_2pisos.mp4)
  muestra el recorrido.

**Requisito para correrla:** el índice del corpus (`02_corpus/indice.sqlite`) no está en el repositorio. Se arma con
`02_corpus/_scripts/indexar.py` a partir de los fragmentos, y los fragmentos salen de los PDF fuente, que tampoco se
suben (ver «Datos y licencias»). La copia que se publica para el jurado lo trae.

## Qué IA se usa y qué corre en cada herramienta

Principio de diseño: **la IA solo extrae datos, elige entre opciones ya verificadas o redacta con fuente**. Toda cifra,
chequeo y veredicto sale de un script en Python, nunca de la memoria del modelo.

| Dónde | Qué hace | Herramienta |
|---|---|---|
| Motor de reglas (`motor/`) | Evalúa cada requisito con aritmética exacta (`Fraction`) a partir de reglas YAML aprobadas | Python, sin IA |
| Puerta de liberación (`motor/puerta.py`) | Solo deja correr reglas y métodos con pasajes aprobados, documento verificado y pruebas independientes que pasan | Python, sin IA |
| Lector de bosquejos (foto o PDF) | Lee muros, vanos y cotas y los devuelve en JSON; el propietario confirma todo en el editor | API de Anthropic, `claude-sonnet-5-5` |
| Preguntas antes de leer | La IA mira la foto y pregunta lo que no se ve (validado: no habla de normas) | API de Anthropic, `claude-sonnet-5-5` |
| Lector DXF | Saca muros y vanos de la geometría del CAD | Python (`ezdxf`), sin IA |
| «Mejorar con IA» | Propone hasta 3 opciones de muros, columnetas y aberturas; **el motor revisa cada una** y se descartan las que no mejoran o rompen reglas de arquitectura | API, `claude-sonnet-5-5` + motor |
| Chat del asistente | Responde preguntas citando pasajes aprobados; un verificador descarta frases con cifras sin respaldo o con veredictos | API, `claude-haiku-5-5` + verificador en Python |
| Planos, 3D, memoria, cantidades | Láminas SVG/PDF, visor Three.js, memoria de cálculo y cantidades desde el mismo modelo | Python y JavaScript, sin IA |
| Construcción del proyecto (antes del 5-dic) | Corpus, transcripción de pasajes, borradores de reglas y código, pruebas con cálculo ciego, prototipo del front | Claude Code (Opus, Sonnet, Haiku y Fable como subagentes) |
| Revisiones críticas (antes del 5-dic) | Revisión adversarial del motor, la app y los planos | Codex CLI (`gpt-6-astra`) |

Las decisiones normativas, la aprobación de cada pasaje, regla y caso de prueba las tomó Sergio Medina: la app no usa
nada que él no haya aprobado.

## Componentes previos (bases, §6.6)

Lo que se hizo **hasta el 4-dic-2026** se declara como componente previo propio del equipo:

| Componente | Carpeta | Qué es |
|---|---|---|
| Investigación y diseño | `01_investigacion/`, `03_diseno/` | Síntesis normativa, esquema del corpus, cotejos con copias oficiales, metodología, notas-tema, glosario, set de evaluación |
| Corpus | `02_corpus/` | Inventario de 35 documentos con licencia y estado de verificación, fragmentador e indexador (SQLite FTS5) |
| Reglas y pasajes | `04_reglas/` | Pasajes literales aprobados, reglas YAML, tablas de zonas sísmicas (E.030 Anexo II, NSR-10 A-4) y casos de prueba independientes |
| Motor | `motor/` | Reglas, métodos de cálculo, puerta de liberación, flujo por país, propuestas de columnas y muros |
| App | `app/` | Servidor FastAPI, front web, lector DXF, planos, 3D, memoria, cantidades y pruebas (servidor, seguridad, punta a punta) |
| Demos | `05_demo/` | Plano de prueba, plano de usuario, simulación de la API y video |

| Costos | `06_costos/` | Dosificaciones, rendimientos, precios de referencia, lista de compra y mano de obra (fuentes en `INVESTIGACION_COSTOS.md`) |

### Hecho el 5-dic-2026

- «Mejorar con IA» en dos vueltas: primero solo ajusta lo que ya existe (correr un muro interior, volver de carga un
  divisorio, mover o cerrar una abertura) y, si no alcanza, propone muros nuevos ordenados por lo poco que cambian
  los cuartos.
- El asistente entiende pedidos corteses de cambio («¿puedes modificar…?»).
- Presupuesto de Perú con precios de referencia y precios inferidos, cada uno rotulado.

Las bitácoras `CLAUDE.md` e `IDEA.md` registran cada decisión con su fecha.

## Librerías y servicios de terceros

- Python: `fastapi`, `uvicorn`, `anthropic`, `PyYAML`, `PyMuPDF`, `ezdxf`, `matplotlib`, `numpy`, `shapely`,
  `python-multipart` y `playwright` (versiones en [requirements.txt](requirements.txt)). Para tablas y validación se
  usaron además `pdfplumber` y `openseespy`, que la app no necesita.
- JavaScript: Three.js r128 y OrbitControls, desde cdnjs y jsdelivr.
- Servicios: API de Anthropic (con clave propia del equipo y límite de gasto) y túnel rápido de Cloudflare
  (`cloudflared`) para publicar.

## Datos y licencias

- **Solo datos públicos o de prueba.** Las casas de ejemplo son inventadas.
- **Normas:** texto oficial (NSR-10, decretos, RNE del Perú). Las ediciones con «derechos reservados» solo se usan para
  el texto y no para las imágenes.
- **No se suben:**
  - los PDF fuente, por licencia y tamaño;
  - los fragmentos de 15 documentos cuyo texto no se puede publicar (cartillas, manuales y fichas de fabricante);
  - las capturas de página usadas para verificar pasajes;
  - un juego de planos real usado en pruebas;
  - las claves (`.env`).

  La lista exacta está en [.gitignore](.gitignore).
- **Fichas de fabricante** (PlacaFácil, Bloquelón y Bloque N.º 5 de Santafé; Metaltub de Acesco): se usan como datos
  comerciales rotulados «del fabricante, no norma».

## Estructura

```
app/        servidor, front (app/web), planos, 3D, memoria, cantidades, pruebas, DESPLIEGUE.md
motor/      reglas, métodos, puerta, flujo, propuestas
04_reglas/  pasajes aprobados, reglas por país, tablas, pruebas
02_corpus/  inventario, scripts de fragmentación e índice, fragmentos publicables
03_diseno/  diseño, cotejos, metodología, notas, evaluación, esquemas 3D, auditorías
05_demo/    planos de prueba y video
06_costos/  costos: dosificaciones, rendimientos, precios, lista de compra, mano de obra
00_bases/   resumen de las bases del concurso
```

## Pruebas

```powershell
python -X utf8 app/pruebas_seguridad.py
python -X utf8 app/pruebas_servidor.py
python -X utf8 app/probar_e2e.py
python -X utf8 motor/puerta.py
```

Algunas autopruebas y casos de validación usan el juego de planos real excluido del repositorio. Esas pruebas no
corren en una copia del repositorio.

## Viabilidad

- **Costo de operación (medido con la API, dic-2026):** chat con Haiku, menos de US$0,03 por pregunta; lectura de un
  bosquejo con Sonnet, unos US$0,07 (un juego de planos en PDF con preguntas previas, unos US$0,11); «Mejorar con IA»,
  unos US$0,03 por vuelta, con una o dos vueltas. El motor, los planos, el 3D y la memoria no usan IA.
- **Protecciones para publicarla:** código de acceso, tope diario de llamadas a la IA y límite por minuto
  ([app/DESPLIEGUE.md](app/DESPLIEGUE.md)).
- **Datos que necesita:** el dibujo de la casa (o un bosquejo), la ubicación y unas pocas respuestas; lo que no se
  responde se supone y queda escrito.
- **Qué falta para un piloto:** aprobar fila por fila las tablas de zonas sísmicas (hoy solo hay 6 filas aprobadas; las
  demás se evalúan con aviso «sin verificar»), casos ciegos de un segundo revisor, precios locales (hoy son de Bogotá,
  Boyacá y Lima), pruebas con propietarios en un teléfono real y un ingeniero que firme lo que la app deriva.

## Límites conocidos

- Solo mampostería confinada de 1–2 pisos y vivienda unifamiliar. En Perú, solo pre-chequeo.
- Los planos y la memoria son borradores. Sus pendientes y exclusiones están en la hoja E-02.
- Los métodos marcados «borrador» (reparto por rigidez, «Reducir el giro») no tienen casos ciegos aprobados.
- No se ha probado en un teléfono real ni con un DXF real de AutoCAD.
