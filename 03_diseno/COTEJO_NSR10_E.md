# Cotejo de la NSR-10 Título E (doc 08) — vigencia y modificaciones

**29-nov-2026.** El cotejo lo hizo Claude; **la decisión es de Sergio** (§5). No se descargó nada: se usó el corpus de Sergio en `G:\My Drive\03_CORPUS\01_Normas\01-NSR-10\` y consultas web en línea.

## 1. Pregunta

¿El texto de la copia local `02_corpus/08_NSR-10_Titulo-E_Casas-1y2-pisos.pdf` es el vigente para lo que usan las reglas (E.3.5, E.3.6, Tablas E.3.5-1 y E.3.6-1)?

## 2. Copias disponibles

| Copia | sha256 (16) | ¿Independiente? |
|---|---|---|
| Local doc 08 | ab56accc3c99f654 | — (Word "Portadas-NSR-10", PDF del 20-oct-2010) |
| Drive `01-Titulos/Titulo-E.pdf` | ab56accc3c99f654 | **No**: es el mismo archivo |
| Drive `04-Consolidado/NSR-10_Consolidado.md` | — | **No**: lo generó Sergio a partir del mismo `Titulo-E.pdf` (cita "Ref: Titulo-E.pdf, p.13") |
| Drive `00-Documento-Completo/NSR-10 V0.pdf` | 6bd02d3fd67990c6 | No se puede leer: PDF dañado (errores de XRef en pdfinfo) |
| IDRD `5titulo-e-nsr-100.pdf` (en línea, 495 KB) | — | Sí, pero no se descargó |

**No hay una copia independiente sin descargar.** El cotejo se apoya en la revisión de todos los decretos modificatorios (§3).

## 3. Decretos modificatorios: ¿qué tocan del Título E?

Fuentes: PDF y Markdown del corpus de Sergio (`02-Ley-y-Decretos/`). D.092 y D.340 también se revisaron en línea (Cancillería, CRA).

| Decreto | ¿Toca el Título E? | Qué cambia | ¿La copia local ya lo tiene? |
|---|---|---|---|
| 926/2010 | Adopta la NSR-10 | — | — |
| 2525/2010 | No | Sin numerales E | — |
| 092/2011 | Sí | E.1.3.4.3 (juntas, Tabla E.1.3-1, E.1.3.4.3.3 nuevo); Apéndice E-B (figuras de uniones de bahareque, E.8.3–E.8.5) | **Solo en parte** (corregido 30-nov): tiene la Tabla E.1.3-1 y E.1.3.4.3.3, pero conserva "Se requieren" / "debe tener"; el D.092 las volvió **sugeridas**. El pasaje E.1.3.4.3 se cita del D.092, pág. 37 |
| 340/2012 | No | Títulos A, B, C, D, G, H, J, K | — |
| 945/2017 | Sí | **E.1.1.1.1 y E.7.2.2** (alcance: programas de 5 o más viviendas o ≥ 2.000 m²) | **No**: la copia dice "máximo 15 viviendas / 3.000 m²" |
| 2113/2019 | No | Incorpora AIS-610-EP-2017 (adobe y tapia patrimoniales) | — |
| 1711/2021 | No | Títulos A, B, F, G | — |
| 1401 y 1580/2023 | No | Incorporan AIS 410-23; agregan A.10.9.2.7. Citan E.3.5-1 y E.3.6-2 sin modificarlos | — |

**Resultado:** ningún decreto modifica E.3.5, E.3.6, la Tabla E.3.5-1, la Tabla E.3.6-1 ni la ecuación E.3.6-1. Lo único desactualizado de la copia local es el alcance (E.1.1.1.1 y E.7.2.2), que se lee del D.945/2017 (doc 10).

## 4. Interpretaciones de la Comisión Asesora Permanente (actas del corpus de Sergio)

| Acta | Tema | Respuesta de la Comisión | Efecto en las reglas |
|---|---|---|---|
| 126 (03-ago-2015) | Longitud mínima de muros | Cuentan muros de carga y de rigidez. Muro doble: no se duplica la longitud; se usa el doble de ancho | Regla Mo: agregar |
| 133 (08-ago-2016) | E.3.6.4: ¿L con o sin columna? | "Para el cálculo de la longitud de los muros se incluyen los elementos de confinamiento vertical" | Regla Mo: L incluye columnas |
| 133 (08-ago-2016) | E.3.6.6: rectángulo menor | El menor rectángulo que contiene completamente la cubierta (o cada módulo) | Regla de simetría (futura) |
| 154 (11-abr-2019) | E.3.6.6 con 2.º piso parcial | "El rectángulo menor mencionado se refiere al área del primer piso" | Regla de simetría (futura) |
| 146 (2018) y 183 (2022) | Ap con terraza o cubierta liviana con aleros | La Comisión no respondió (casos particulares) | Sin efecto: sigue la decisión C3 |

Ninguna acta trata la continuidad hasta la cubierta (C4) ni Aa > 0,40 (C2).

## 5. Decisión de Sergio: **opción A (29-nov-2026)**

Aplicada en `02_corpus/inventario.yaml` (NSR10-TituloE `verificada`, alcance E.2–E.6) y en la regla `R-CO-NSR10-E.3.6.4` (bloqueo de versión levantado).

- **A (recomendada).** Doc 08 queda `verificada` para los capítulos E.2 a E.6, con la nota "sin modificaciones posteriores según la revisión de los decretos 2525/2010 a 1580/2023". El alcance (E.1.1.1.1 y E.7.2.2) se cita del D.945/2017. Se levanta el bloqueo de versión de la regla Mo.
- **B.** Además de A, descargar la copia del IDRD (495 KB) y compararla palabra por palabra, como se hizo con la E.070.
- **C.** Mantener el bloqueo.

Límite: sin una copia independiente, este cotejo prueba que **no hubo modificaciones**, pero no que la copia local esté libre de errores de transcripción. La Tabla E.3.6-1 se revisó a ojo contra la imagen de la página E-13 de la copia local.
