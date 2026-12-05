---
id: NOTA-cuando-consultar-ingeniero
titulo: "Cuándo la app deriva al ingeniero o no puede evaluar"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#19.2b", "E070-2006#17", "E030-2026#Tabla2", "E030-2026#Tabla4", "E030-2026#Tabla7", "NSR10-TituloE#E.3.6.4", "NSR10-TituloE#Tabla-E.3.6-1", "NSR10-TituloE#E.3.6.5", "NSR10-TituloA#A.2.2.3", Decreto-945-2017#A.1.3.11, Decreto-945-2017#E.1.1.1.1, E070-2006#2.3]
fragmentos: ["E070-2006#2.3", "Decreto-945-2017#p7", "Decreto-945-2017#p34", "Mosqueira-Tarque-2005#p137"]
notas_relacionadas: [NOTA-densidad-longitud-muros, NOTA-muros-que-cuentan, NOTA-zona-y-suelo, NOTA-espesor-efectivo, NOTA-errores-fachada-cochera]
---
# Cuándo la app deriva al ingeniero o no puede evaluar

## 1. Para qué sirve

Reúne en un solo lugar todos los casos en que la app **no da un resultado** (no evaluable, no aplica) o **manda al propietario donde un ingeniero**. Explica también qué quiere decir cada estado de respuesta (esquema §5, `03_diseno/ESQUEMA_CORPUS.md`). Los motivos salen de los `bloqueos` y `condiciones` de cada regla y de `motor/motor.py`. Esta nota no decide nada.

## 2. Cómo se usa

Cuando el motor devuelve `no_evaluable` o `no_aplica`, la pantalla busca el `motivo` en la tabla de §3 y muestra el texto para el propietario de §6. En Perú, además, todo resultado lleva el aviso fijo de derivación (ver §5).

## 3. Fórmulas y métodos clave: motivos de derivación

No hay fórmulas. Esta es la lista de motivos, cada uno con su fuente.

**Perú: R-PE-E070-19.2b**

| Motivo (motor) | Estado del motor | Estado §5 | Fuente |
|---|---|---|---|
| `jurisdicción distinta de PE` | no_aplica | fuera_de_alcance | condición `pais_confirmado_PE` |
| `pisos fuera de alcance (1–2)` (3 pisos o más) | no_aplica | fuera_de_alcance → derivar | condición `pisos_en_alcance`; prueba TC-PE-19.2b-3-pisos |
| `uso fuera de categoría C` | no_aplica | fuera_de_alcance | `E030-2026#Tabla7` (U = 1,0 para vivienda) |
| `ubicacion_no_resuelta` / `zona_no_aprobada` | no_evaluable | fuera_de_alcance | el distrito no tiene fila aprobada en TAB-PE-E030-AnexoII |
| `perfil_S5` (por estudio o por cuestionario Q1–Q4) | no_evaluable | **derivar** (estudio de suelos) | `E030-2026#Tabla2`: se prohíbe construir sobre S5 salvo con un estudio específico del sitio |
| `perfil_S4_en_Z4` | no_evaluable | **derivar** | `E030-2026#Tabla4`: en zona 4 el S4 "requiere un análisis de respuesta de sitio" |
| `perfil_suelo_desconocido` / `EMS declarado sin perfil` | no_evaluable | dato_faltante | cuestionario P3 de la regla |
| `dato_faltante: …` / `falta Ap del piso p` | no_evaluable | dato_faltante | entradas de la regla |
| `muro_sin_direccion` | no_evaluable | dato_faltante | bloqueo `muro_sin_direccion` |
| `unidad_inconsistente` (t fuera de 0,08–0,30 m o L fuera de 0,10–30 m) | no_evaluable | dato_faltante | `validacion_unidades` |
| `placas_de_concreto` | no_evaluable | **derivar** | `E070-2006#19.2b`: si hay placas de concreto armado, su espesor se amplifica por Ec/Em, y esos módulos los da un ingeniero |
| `uso_mixto_otra_categoria` | no_evaluable | derivar | `E030-2026#Tabla7` (19.2: más del 15 % del área con otro uso) |

**Colombia: R-CO-NSR10-E.3.6.4**

| Motivo (motor) | Estado del motor | Estado §5 | Fuente |
|---|---|---|---|
| `jurisdicción distinta de CO` | no_aplica | fuera_de_alcance | condición `pais_confirmado_CO` |
| `pisos fuera de alcance (1–2)` | no_aplica | fuera_de_alcance → derivar | condición `pisos_en_alcance` |
| `uso fuera del Título E` | no_aplica | fuera_de_alcance → derivar | condición `alcance_titulo_E` (ver §5) |
| `municipio_no_resuelto` / `municipio_no_aprobado` | no_evaluable | fuera_de_alcance | TAB-CO-A4 (`NSR10-TituloA#A.2.2.3`) |
| `Aa_mayor_a_050` | no_evaluable | **derivar** | decisión C2: no se extrapola más allá de 0,50 |
| Mo extrapolado (Aa 0,45 → 38,0; Aa 0,50 → 42,0) | condicionado | condicionado + "confírmelo con un ingeniero" | `NSR10-TituloE#Tabla-E.3.6-1` llega a Aa 0,40; los valores extrapolados son de la app y no de la norma (C2) |
| advertencia de continuidad C4 | se suma al resultado | advertencia: "queda a interpretación del ingeniero" | `NSR10-TituloE#E.3.6.5` (continuos "desde la cimentación hasta la cubierta") |
| `tipo_cubierta_desconocido` | no_evaluable | dato_faltante | `NSR10-TituloE#E.3.6.4` (d): define Ap |
| `dato_faltante: …` / `unidad_inconsistente` (t fuera de 80–300 mm) | no_evaluable | dato_faltante | `validacion_unidades` |

## 4. Entradas necesarias

País, número de pisos, uso, ubicación (distrito en PE, municipio en CO), suelo (solo PE), tipo de cubierta (solo CO), áreas y tabla de muros confirmada. Si falta alguna, el motor responde `no_evaluable` con un motivo `dato_faltante`.

## 5. Límites de aplicabilidad

**Perú: no hay vía empírica.** La E.070 dice que sus requisitos son mínimos y "no eximen de manera alguna del análisis, cálculo y diseño correspondiente" (art. 2.3; `E070-2006#2.3`; no hay pasaje aprobado de 2.3). Por eso la matriz `MATRIZ_COBERTURA_PE.csv` marca 2.3 como "derivar" en todo resultado, y la conclusión global de Perú nunca es "cumple": es "pre-chequeo: N hallazgos; requiere diseño por ingeniero" (esquema §5). Aunque 19.2b dé `cumple_requisito`, el texto de la regla lo aclara: un ingeniero debe diseñar la casa.

**Colombia: alcance del Título E.** Según el texto que fija el Decreto 945/2017, el Título E sirve para casas de uno y dos pisos del grupo de uso I que no formen parte de programas de cinco o más viviendas ni lleguen a 2.000 m² construidos en conjunto. En esos casos la casa puede diseñarse con el Título E sin supervisión técnica independiente (A.1.3.11; `Decreto-945-2017#A.1.3.11`). E.1.1.1.1, en su nuevo texto, remite a A.1.3.11 (`Decreto-945-2017#E.1.1.1.1`). Fuera de esos límites, E.7.2.2 exige estudios completos de análisis y diseño estructural (mismo fragmento). Ver `03_diseno/COTEJO_NSR10_E.md` §3: la copia local del Título E trae el alcance anterior (15 viviendas / 3.000 m²) y no debe usarse para esto. El motor lo revisa como condición `alcance_titulo_E` de R-CO-NSR10-E.3.6.4: con 5 o más viviendas o ≥ 2.000 m² en conjunto el resultado es `no_aplica` (decisión C5).

**Estado de la implementación** (`motor/motor.py`, 29-nov): el motor revisa todas las condiciones y bloqueos que declaran las dos reglas (`motor.IMPLEMENTA`; la puerta de liberación bloquea una regla si falta alguno). Sin `t` no hay cálculo, porque TAB-PE/CO-ladrillos-tipicos no existe todavía.

## 6. Explicación para el propietario

- **"Se comprobó este requisito con estos datos"**: ese punto concreto salió bien con lo que usted confirmó. No quiere decir que su casa esté bien en todo.
- **"Este requisito no se cumple con estos datos"** (hallazgo): encontramos un problema. Lleve este resultado al ingeniero.
- **"Si … fuera …, entonces …"** (condicionado): tuvimos que suponer algo, por ejemplo su tipo de suelo. Solo un estudio o un ingeniero lo confirma.
- **"Necesito …"** (dato faltante): falta un dato o hay uno que parece mal escrito, por ejemplo 13 en vez de 0,13 m. Corríjalo y vuelva a intentar.
- **"Esto no lo puedo evaluar porque …"** (fuera de alcance): su caso está fuera de lo que la app sabe revisar, por ejemplo 3 pisos o un lugar que aún no tenemos.
- **"Consulte a un ingeniero porque …"** (derivar): su caso necesita el criterio de un profesional, por ejemplo un suelo de relleno o pantanoso, placas de concreto o una zona de sismo muy alta.

**En Perú**, la app siempre termina diciendo que la casa necesita diseño de un ingeniero: así lo pide la norma peruana. **En Colombia**, si quedó algún punto sin revisar, el resultado es "verificación incompleta".

## 7. Errores comunes

- Tomar `cumple_requisito` como permiso para construir sin ingeniero. En Perú nunca lo es.
- Leer un resultado `condicionado` como definitivo y olvidar el supuesto que lleva.
- Dar las medidas en otra unidad (cm en vez de m en PE, m en vez de mm en CO). La app bloquea en lugar de adivinar.
- Pensar que "no aplica" quiere decir "no hace falta". Quiere decir que la app no cubre ese caso.

## 8. Cuándo consultar a un ingeniero

Siempre en Perú (2.3). En ambos países, además: con 3 pisos o más; con suelo de relleno, agua cerca, turba, ladera o suelo blando en zona 4 (PE); con placas de concreto; con usos mezclados (PE); con Aa mayor que 0,40 (CO; por encima de 0,50 la app no evalúa); con cualquier advertencia de continuidad; y siempre que haya un hallazgo. La tesis de Mosqueira y Tarque también recomienda al poblador consultar a un ingeniero civil ante cualquier problema particular de su vivienda, antes de actuar (resumen propio; `Mosqueira-Tarque-2005#p137`, pág. 137).

## 9. Conflictos entre fuentes

- **D.945/2017 (CO) se contradice:** A.1.3.11 excluye los programas de "cinco o más" viviendas, mientras que E.1.1.1.1 habla de "máximo 5 viviendas" (`Decreto-945-2017#A.1.3.11` y `Decreto-945-2017#E.1.1.1.1`). Con exactamente 5 viviendas, una lectura incluye la casa y la otra la excluye. **Decisión C5 de Sergio (29-nov): se aplica A.1.3.11; con 5 o más viviendas o ≥ 2.000 m² no se usa el Título E.** Cotejo posterior (29-nov, `03_diseno/COTEJO_NSR10_A_D945.md`): las actas 161, 171, 182, 185 y 197 de la Comisión reproducen E.1.1.1.1 como "máximo 4 viviendas", en línea con A.1.3.11; la app cita A.1.3.11 y no muestra sola la frase "máximo 5".
- **E.070-2006 (PE) frente a NSR-10 Título E (CO):** en Perú no hay vía empírica (2.3), mientras que en Colombia el Título E permite diseñar sin cálculo dentro de su alcance. No se aplica la lógica de un país al otro.
- **Continuidad (CO):** la decisión C4 cuenta para el nivel 1 un muro que no sigue hasta la cubierta, pero `NSR10-TituloE#E.3.6.5` pide continuidad hasta la cubierta. Por eso la app muestra la advertencia.
- **Quién firma los planos** (Ley 29090 en PE; Título E en CO): es una decisión abierta de Sergio. Esta nota no la afirma.

## 10. Reglas, pasajes y fichas enlazadas

Reglas: `04_reglas/PE/R-PE-E070-19.2b.yaml`, `04_reglas/CO/R-CO-NSR10-E.3.6.4.yaml`. Motor: `motor/motor.py` (`pe_19_2b`, `co_e364`). Pruebas: `04_reglas/pruebas/TC-PE-19.2b.yaml` (`-S4-Z4`, `-cuestionario-S5`, `-3-pisos`, `-unidad`, `-dato-ausente`), `TC-CO-E.3.6.4.yaml` (`-Aa-045`, `-continuidad`, `-unidad`, `-version`). Matrices: `03_diseno/MATRIZ_COBERTURA_PE.csv`, `_CO.csv`. Cotejo: `03_diseno/COTEJO_NSR10_E.md`.
