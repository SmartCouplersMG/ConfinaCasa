# Brief de investigación — ConstruThon 2026

## Contexto

App web (usable desde celular) para autoconstructores de viviendas de 1 y 2 pisos en **mampostería confinada**.
MVP = **planear antes de construir**: el usuario sube un bosquejo, foto o PDF de planos arquitectónicos + ubicación + número de pisos.
Un LLM con visión interpreta el plano; un motor de reglas verifica requisitos normativos; el agente explica cada resultado
citando la norma y deriva a un ingeniero responsable cuando el caso sale del alcance.
Países iniciales: **Perú** y **Colombia**. Solo fuentes públicas.

Toda afirmación normativa debe citar: norma, versión/año, artículo/numeral, y URL de la fuente oficial.
Si algo no se encuentra en fuente primaria, decirlo explícitamente. No inventar numerales.

## Parte A — Normativa y reglas verificables (Claude)

1. Perú — Norma E.070 Albañilería (versión vigente), E.030 Diseño Sismorresistente (zonificación, Z, U, S, N):
   - Densidad mínima de muros (fórmula, variables, tabla de valores).
   - Requisitos de muro portante: espesor efectivo mínimo, longitud mínima, unidades permitidas (sólidas vs huecas/pandereta) por zona.
   - Confinamiento: espaciamiento máximo entre columnas, columnas en extremos, intersecciones y bordes de vanos; dimensiones y refuerzo mínimo de columnas y vigas soleras.
   - Vanos/aberturas: límites y requisitos de confinamiento.
   - Regularidad en planta y elevación, continuidad vertical de muros.
   - Casos en que la norma permite diseño empírico/simplificado vs. cuando exige diseño por ingeniero.
2. Colombia — NSR-10 Título E (Casas de uno y dos pisos) y lo que remita al Título A (Aa, Av, zonas de amenaza):
   - Los mismos puntos anteriores (coeficiente mínimo de muros por dirección, longitudes, espesores, columnas y vigas de amarre, aberturas, cimentación).
   - Alcance y límites del Título E; cuándo aplica Título D o requiere ingeniero.
   - Verificar si hay actualización/proyecto de norma posterior a NSR-10 vigente en 2026.
3. Guías para autoconstrucción con fuente oficial: SENCICO, AIS ("Manual de construcción, evaluación y rehabilitación sismo resistente de viviendas de mampostería"), FONDO/Ministerio de Vivienda Perú, Minvivienda Colombia, PUCP/CISMID.
   - Errores de autoconstrucción más frecuentes y documentados (con estudio que lo respalde).
4. Lista de **disparadores "consultar ingeniero"** que se deriven de las normas (fuera de alcance de Título E / E.070 empírico: más de 2 pisos, voladizos, suelos blandos o rellenos, laderas, irregularidades, etc.).
5. Entregar en tablas: regla → fórmula/umbral → variables de entrada → artículo → URL. Separar Perú y Colombia.

## Parte B — Estado del arte y técnica (Codex)

1. Apps o herramientas existentes para autoconstrucción / verificación de viviendas de mampostería (Latinoamérica y mundo): qué hacen, qué no, modelo de negocio. Incluir iniciativas tipo Build Change, SENCICO, apps de bancos de materiales, etc.
2. Precisión actual de LLMs multimodales (Claude, GPT, Gemini) para leer planos arquitectónicos y bosquejos a mano: extraer muros, longitudes, cotas, vanos. Papers, benchmarks o experiencias documentadas. Técnicas para mejorar (pedir escala, cotas, confirmación del usuario, salida JSON estructurada).
3. Stack recomendado para una app web móvil construida en **un solo día (8 h, 2 personas)**: frontend, backend, LLM con visión, RAG sobre PDFs normativos, despliegue gratis/barato, manejo de PDF e imágenes. Comparar 2-3 opciones con pros/contras y costo por consulta.
4. Fuentes de datos públicos de zonificación sísmica consultables por ubicación (Perú E.030 por distrito; Colombia NSR-10 por municipio): ¿existen en formato tabla/CSV/API?
5. Entregar con URLs de cada fuente.

## Formato de salida

Markdown en español. Archivos:
- `01_investigacion/A_normativa_claude.md`
- `01_investigacion/B_estado_arte_codex.md`
