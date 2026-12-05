---
id: NOTA-union-muro-columna
titulo: "Unión muro–columna: dentado, chicotes y por qué la columna se vacía contra el muro"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-30"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#11.2", "E070-2006#11.3", "E070-2006#20.6", "E070-2006#27.1", "E070-2006#11.7-11.8", "E070-2006#20.1", "E070-2006#8.1-8.2", "E070-2006#10.1-10.3", "E070-2006#2.8", "E070-2006#2.3", "NSR10-TituloE#E.4.1.1", "NSR10-TituloE#E.4.2.1", "NSR10-TituloE#E.4.3.1", "NSR10-TituloE#E.6.3.1-E.6.3.2", "NSR10-TituloE#E.6.3.4", "NSR10-TituloE#E.3.1.3", "NSR10-TituloE#E.6.4.2"]
fragmentos: ["PUCP-SENCICO-2004#p29", "Mosqueira-Tarque-2005#p106", "AcerosArequipa-Maestros#p15", "AcerosArequipa-Maestros#p20", "CMN-2018#p65", "CMN-2018#p67", "UNGRD-2021#p23"]
notas_relacionadas: [NOTA-muros-que-cuentan, NOTA-columnas-vigas-confinamiento, NOTA-traslapes-anclajes-y-proceso, NOTA-cimentacion-y-sobrecimiento, NOTA-cuando-consultar-ingeniero]
---
# Unión muro–columna: dentado, chicotes y por qué la columna se vacía contra el muro

## 1. Para qué sirve

Un muro confinado solo trabaja si la pared y sus columnas se comportan como una sola pieza. Esta nota explica cómo pide cada norma que se una el muro con la columna: borde dentado o a ras con chicotes en Perú, y contacto directo en Colombia. También cubre el refuerzo horizontal en las hiladas (escalerilla) y el orden de obra: primero el muro, después la columna.

## 2. Cómo se usa

El motor **no evalúa** la unión: no hay regla aprobada sobre ella. Solo entra a través de la casilla "confinado" de la tabla de muros (ver [[NOTA-muros-que-cuentan]]), que el propietario confirma. La app usa esta nota para explicar qué significa esa casilla y qué debe revisarse en obra.

## 3. Fórmulas y métodos clave

### Perú — E.070-2006

- **Por qué importa:** para que un muro sea confinado, los elementos de confinamiento deben funcionar integralmente con la albañilería, y la norma remite a 11.2 y 11.7 (`E070-2006#20.1`, literal e).
- **Dos formas de unión** (`E070-2006#11.2`):
  - **Dentada:** el ladrillo que sobresale no pasa de **5 cm** y se limpia de mortero y partículas sueltas antes de vaciar la columna.
  - **A ras:** lleva "chicotes" o "mechas" de **6 mm** que entran por lo menos **40 cm** en la albañilería y **12,5 cm** en la columna, más un doblez vertical a 90° de **10 cm**, con cuantía **0,001**. No hacen falta si hay refuerzo horizontal continuo.
- **Cuantía:** las cuantías de la norma suponen fy = 412 MPa (4200 kg/cm²); con otro acero se multiplican por 412/fy (`E070-2006#2.8`).
- **Refuerzo horizontal (escalerilla):** cuando se requiera, es continuo y se ancla **12,5 cm** en la columna con gancho vertical a 90° de **10 cm** (`E070-2006#11.3`, `E070-2006#20.6`). Es obligatorio si Vu ≥ Vm, si σm = Pm/(L·t) ≥ 0,05 f'm o, en el primer nivel, en edificios de más de tres pisos; su cuantía es ρ = As/(s·t) ≥ 0,001 (`E070-2006#27.1`). Solo se admiten barras lisas en estribos y en armaduras electrosoldadas usadas como refuerzo horizontal (`E070-2006#8.1-8.2`). Donde hay refuerzo horizontal, la junta mide como mínimo 6 mm más el diámetro de la barra (`E070-2006#10.1-10.3`).
- **Secuencia:** la columna se vacía **después** de construir el muro, desde el borde superior del cimiento y no del sobrecimiento; las juntas entre concretos son rugosas, húmedas y limpias (`E070-2006#11.7-11.8`).

### Colombia — NSR-10 Título E

- **Secuencia y contacto:** las columnas se vacían después de alzar los muros estructurales y **directamente contra ellos** (`NSR10-TituloE#E.4.3.1`). Al construir el muro se dejan los espacios para las columnas; la formaleta (testeros) permite que el concreto toque el extremo del muro, que debe estar libre de rebabas y de materiales que impidan la adherencia (`NSR10-TituloE#E.6.3.1-E.6.3.2`).
- **Conectores:** solo se exigen "conectores flexibles" en las intersecciones con muros **no estructurales**, anclados en las juntas de pega (`NSR10-TituloE#E.6.3.1-E.6.3.2`, `NSR10-TituloE#E.6.3.4`). Los muros no estructurales se amarran o traban con los muros perpendiculares y los diafragmas (`NSR10-TituloE#E.3.1.3`).
- **Lo que no regula:** el Título E **no fija** dentado, chicotes ni refuerzo horizontal en las juntas entre la columna y el muro estructural. Su procedimiento es empírico; si se quiere variar lo requerido, todo el diseño pasa al Título D (`NSR10-TituloE#E.4.1.1`).
- **Grafil:** según el acta 137 (2017) registrada en `NSR10-TituloE#E.4.2.1`, no se aceptan barras de grafil de malla electrosoldada en reemplazo de las barras exigidas, aunque se iguale la cuantía.
- **Después:** deben pasar por lo menos 24 horas entre el vaciado de las columnas y el de la losa de entrepiso (`NSR10-TituloE#E.6.4.2`).

## 4. Entradas necesarias

| Dato | Perú | Colombia |
|---|---|---|
| Muro confinado (casilla) | sí | sí |
| Tipo de unión (dentada / a ras) | informativo | no aplica |
| Refuerzo horizontal | informativo; obligatorio solo por 27.1 | no aplica |

Ninguno de estos datos cambia hoy el resultado del motor.

## 5. Límites de aplicabilidad

- La app no verifica la unión en obra; confía en la casilla "confinado".
- **Perú:** los criterios de 27.1 a) (Vu, Vm, σm) salen del análisis sísmico y el propietario no los tiene; en 1–2 pisos la app no puede decidir si la escalerilla es obligatoria. La norma da la cuantía 0,001 de los chicotes, pero no dice cada cuántas hiladas van: eso lo define el ingeniero. Las cifras son mínimos y no reemplazan el diseño (`E070-2006#2.3`).
- **Colombia:** la norma no fija dentado, conectores entre muro estructural y columna ni escalerilla; la app no debe presentarlos como requisitos.

## 6. Explicación para el propietario

En un sismo, la pared y sus columnas tienen que moverse juntas, como una sola pieza. Si quedan sueltas, la pared se separa de la columna y se puede caer. Por eso primero se levanta la pared y después se llena la columna con concreto pegado a la pared: el concreto fresco entra en los huecos del borde y se agarra al ladrillo.

**En Perú** hay dos maneras: dejar el borde de la pared con dientes (ladrillos que salen como máximo 5 cm) o dejarlo liso y poner varillas delgadas que entren en la pared y en la columna. **En Colombia** la norma pide que la columna se llene contra la pared limpia, sin pedir dientes ni varillas.

## 7. Errores comunes

- **Dientes demasiado largos.** Las cartillas explican que un diente largo se rompe con el golpe del concreto o deja huecos sin llenar (cangrejeras) (`AcerosArequipa-Maestros#p15`, pág. 15, resumen propio). La CMN-2018 muestra dentados muy profundos donde el concreto no penetra (`CMN-2018#p65`, pág. 65; atribución: CMN, CC BY-NC-SA).
- **Borde sucio.** Mortero o rebabas en el borde impiden el agarre (`E070-2006#11.2`, `NSR10-TituloE#E.6.3.1-E.6.3.2`).
- **Columna vaciada antes que el muro** y después rellenar la pared contra ella: va contra `E070-2006#11.7-11.8` y `NSR10-TituloE#E.4.3.1`.
- **Unión a ras sin chicotes** (Perú) cuando no hay refuerzo horizontal continuo.
- **Usar recetas de cartilla como si fueran norma.** Ver §9.

La UNGRD resume la idea para Colombia: los elementos de confinamiento se vacían después del muro y trabajan monolíticamente con él (`UNGRD-2021#p23`, pág. 23; atribución: UNGRD, CC BY-NC-ND).

## 8. Cuándo consultar a un ingeniero

Si la columna ya se vació antes que el muro, si hay muros a ras sin chicotes ni escalerilla (Perú), si el maestro propone grafil, varillas más delgadas o un detalle distinto (en Colombia esto lleva el diseño al Título D), o si hay fisuras entre muro y columna. Ver [[NOTA-cuando-consultar-ingeniero]].

## 9. Conflictos entre fuentes

- **Perú vs. Colombia:** E.070-2006 regula dentado (≤ 5 cm) y chicotes (`E070-2006#11.2`); NSR-10 Título E solo pide contacto directo (`NSR10-TituloE#E.4.3.1`).
- **Cartillas peruanas vs. E.070-2006:** PUCP-SENCICO-2004 (`PUCP-SENCICO-2004#p29`, pág. 29) y Mosqueira-Tarque-2005 (`Mosqueira-Tarque-2005#p106`, pág. 106, resumen propio) proponen, en la unión a ras, 2 alambres n.º 8 cada dos hiladas con 50 cm dentro del muro. Aceros Arequipa (`AcerosArequipa-Maestros#p20`, pág. 20, resumen propio) dibuja 2 corrugados de 4,7 mm cada 3 hiladas. La norma pide varillas de 6 mm, 40 cm en el muro, 12,5 cm en la columna, doblez de 10 cm y cuantía 0,001 (`E070-2006#11.2`). Además, 8.2 solo admite barras lisas en estribos y mallas electrosoldadas (`E070-2006#8.1-8.2`). Manda la norma.
- **CMN-2018 vs. E.070-2006:** la guía internacional recomienda dentados de 5–10 cm (`CMN-2018#p67`, pág. 67); en Perú el máximo es 5 cm. No es normativa en ningún país.
- **Observaciones de lectura:**
  - 11.2 b) remite a la cuantía con "(ver el Artículo 2 (2.8)", con un paréntesis sin cerrar, tal como está impreso.
  - E.6.3.2 dice "refuerzo horizontal de las columnas" sin definirlo; se lee como estribos, pero el texto no lo aclara.
  - El acta 137 trata de reemplazar las barras de los elementos de confinamiento por grafil. Extenderla a una escalerilla en las juntas es lectura de Claude.

## 10. Reglas, pasajes y fichas enlazadas

- Reglas (solo la casilla "confinado"): `R-PE-E070-19.2b`, `R-CO-NSR10-E.3.6.4`.
- Pasajes: `04_reglas/pasajes/DETALLES_PE.yaml` (11.2, 11.3, 20.6, 27.1, 11.7–11.8, 8.1–8.2, 10.1–10.3, 2.8), `NOTAS_complementarios.yaml` (2.3, 20.1), `DETALLES_CO.yaml` (E.4.1.1, E.4.2.1, E.4.3.1, E.6.3.1–E.6.3.2, E.6.3.4, E.3.1.3, E.6.4.2).
- Comparación: `03_diseno/DETALLES_CONSTRUCTIVOS.md` §1.
- Notas: [[NOTA-columnas-vigas-confinamiento]], [[NOTA-traslapes-anclajes-y-proceso]], [[NOTA-cimentacion-y-sobrecimiento]].
