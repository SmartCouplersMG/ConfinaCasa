# Normativa aplicable — Colombia (decretos y actas de la Comisión)

**29-nov-2026.** Lo reunió Claude a partir del corpus de Sergio (`G:\My Drive\03_CORPUS\01_Normas\01-NSR-10\`): los decretos en `02-Ley-y-Decretos/` y las 221 actas en `03-Actas-Reglamentarias/` (se leyó solo el `.md` completo de cada acta, nunca los `.notes.md`). Un subagente revisó 32 actas. Claude verificó las afirmaciones decisivas contra el texto o la imagen del acta: el umbral de viviendas (actas 171, 185 y 197), el uso mixto (124 y 171) y Fa/Fv (195). Los nombres de los consultantes no se registran.

## 1. Decretos

| Decreto | ¿Aplica a la app? | Qué toma la app |
|---|---|---|
| 926/2010 | **Sí** | Adopta la NSR-10: Títulos A y E (docs 09 y 08) |
| 2525/2010 | No | — |
| 092/2011 | **Sí** | Apéndice A-4 (29 municipios corregidos; ya en `TAB-CO-A4.csv`); E.1.3.4.3 juntas: **sugeridas**, no obligatorias, para casas de 1–2 pisos (el pasaje se cita del D.092, pág. 37; la copia del Título E conserva "Se requieren"); figuras A.2.3-2/3 (San Andrés: región 2) |
| 340/2012 | No | Títulos A–K, pero no toca nada de lo que usa la app |
| 945/2017 | **Sí** | Alcance: A.1.3.11 y E.1.1.1.1 (programas de menos de 5 viviendas y menos de 2000 m²); A-4 (6 municipios agregados; ya en el CSV) |
| 2113/2019 | No | Adobe y tapia patrimoniales (fuera de alcance) |
| 1711/2021 | No | Títulos A, B, F y G, pero no los numerales que usa la app (las coincidencias "A.2.x" son de F.4.A) |
| 1401/2023 y 1580/2023 | Solo fase 2 | AIS 410-23 (vivienda existente); A.10.9.2.7 |

## 2. Actas que precisan lo que usa la app

| Acta | Tema | Criterio de la Comisión | Efecto |
|---|---|---|---|
| 133 (2016) | E.3.6.4 | La longitud del muro **incluye las columnas** de confinamiento (también para Lmi) | Ya en la regla CO |
| 126 (2015) | E.3.6.4/E.3.6.5 | Solo cuentan muros estructurales confinados y continuos de cubierta a cimentación; muro doble: L no se duplica, t sí | Ya en la regla CO |
| 161, 166 (2020), 182, 185 (2022), **197 (2024, en el texto de la respuesta)** | Alcance E.1.1.1.1 | "programas de **máximo 4** viviendas y menos de 2000 m²" | Confirma la decisión C5 (ver §3) |
| 162 (2020), **209 (2025, en texto)** | A.1.3.9.2 | Sin supervisión técnica: Título E con "menos de 5 unidades… y menos de 2000 m²" | Igual |
| **200 (2024, en texto)** | A.1.3.11, alcance | "cinco o más… ni tengan o superen 2000 m²"; el Título E "solamente permite el diseño de casas de uno o dos pisos"; las ampliaciones van por A.10 | Alcance: solo obra nueva |
| 124 (2015), **171 (2021)** | Grupo de uso I | "para que una edificación pueda ser diseñada siguiendo… el Título E, esta debe ser del grupo de uso I"; no se puede usar para el uso mixto vivienda-comercial | **La regla CO no lo controla** (ver §3) |
| 193 (2023) | Multifamiliar | "la definición de multifamiliar se sale del alcance del Título E" | Alcance |
| 182 (2022) | "Programas" | Los programas de la norma no son los programas de vivienda estatales | Nota |
| 151, 181, 193, 203 | A-4 | El Aa del A-4 es un **mínimo** en el centroide del municipio; un valor mayor queda a criterio del profesional; no distingue lo urbano de lo rural | Nota: "la app usa el mínimo legal" |
| 166, 209 | A-4 | Supía 0,15 y San Andrés Isla 0,10: coinciden con el CSV; ningún acta cambia un Aa | — |
| 142 (2017) | Zona alta | El Título E está permitido en todas las zonas de amenaza | Nota |
| 154 (2019) | E.3.6.6 | El rectángulo menor se refiere al área del primer piso | Nota (el motor no evalúa simetría) |
| 146, 183 | Ap | ¿Ap es el área de cubierta o el área en planta? La Comisión **declina** responder | Queda abierto |
| 157 → 161, 163, 166, 177, 186, 197, 200 | Quién diseña/firma | Ingenieros civiles y arquitectos pueden diseñar por Título E, con los requisitos de la Ley 400 (161); un tecnólogo no (186) | Nota; la app no lo afirma (criterio: derivar) |
| 177, 195, 197, 200, 186 | E.2.1.1 apique | Al menos 1 apique de 2,0 m; 2 si son más de 3 unidades o más de 300 m² construidos; no se reduce; rural y urbano; Título H en los casos de E.2.1.2 | Nota (hoy: derivar) |
| 195 (2024) | Fa/Fv (análogo) | Con Aa = 0,05 "no aplica la interpolación"; se usan los valores de 0,10 | **Revisar C2** (ver §3) |

No hay actas sobre E.3.4.1, E.5.3.1, E.1.3.4.3, la Tabla E.3.6-1 (Mo) ni la Tabla E.3.5-1.

## 3. Hallazgos que requieren decisión de Sergio

1. **E.1.1.1.1: "máximo 5" en nuestra copia del D.945 y "máximo 4" en las actas.** Desde 2020 la Comisión reproduce "máximo 4" (Acta 197 en su propia respuesta, y Acta 171 en una imagen con barra de cambio), en línea con A.1.3.11 ("cinco o más"). El motor no cambia, porque C5 ya excluye 5 o más. Lo que hay que decidir es **la cita**: mostrar A.1.3.11 (verificado contra el Acta 185) y no mostrar sola la frase "máximo 5" de E.1.1.1.1.
2. **Grupo de uso I / uso mixto en Colombia.** Las actas 124 y 171 excluyen el uso mixto vivienda-comercial. La regla CO aprobada no tiene ese control: hoy una casa con local comercial obtendría un resultado.
3. **Mo extrapolado (C2).** Para Fa/Fv, el Acta 195 no extrapola y usa el valor tabulado. No es el mismo caso que Mo, pero contradice el espíritu de la extrapolación a 38 y 42.
4. **Error en `TAB-CO-A4.csv` (de Claude):** el código 88001 (San Andrés Isla) dice departamento "Arauca". El valor Aa 0,10 es correcto (Acta 209).

## 4. Decisiones de Sergio (29-nov)

1. Título A y D.945 pasan a `verificada`, pero solo para A.2.2.3, A.1.3.11 y el A-4. Para el alcance, la app cita A.1.3.11 y el Acta 197, y nunca muestra sola la frase "máximo 5" de E.1.1.1.1. El motor no cambia.
2. Uso mixto o multifamiliar: **solo advertencia** (`uso_fuera_grupo_I`, interpretación C6 en la regla CO; probado con la entrada de `TC-CO-E.3.6.4-encima`). El resultado no cambia.
3. C2 se mantiene: Mo se extrapola con advertencia, pese al criterio del Acta 195 para Fa/Fv.
4. 88001 y 88564 quedan en el departamento "Archipiélago de San Andrés". El extractor no reconocía ese encabezado (`extraer_A4.py`); al regenerar la tabla solo cambiaron esas 2 filas.
