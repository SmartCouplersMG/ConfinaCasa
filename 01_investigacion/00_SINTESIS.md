# Síntesis de la investigación (28-nov-2026)

Fuentes: [A_normativa_claude.md](A_normativa_claude.md) · [B_estado_arte_codex.md](B_estado_arte_codex.md) · [C_cartillas_guias.md](C_cartillas_guias.md)

## Conclusiones que fijan el diseño

1. **Pre-chequeo, no aprobación.** E.070-2006 art. 2.3: los mínimos no eximen de análisis y diseño. En Perú no hay vía empírica (en Colombia sí: NSR-10 Título E).
2. **La lectura del plano por LLM no es confiable sola.** AECV-Bench: 42–51 % de exactitud en conteos, 16–39 % en puertas/ventanas. La tabla de confirmación del propietario es el centro de la app; nunca convertir píxeles a metros sin cota.
3. **Sin base vectorial.** Las tres investigaciones coinciden: JSON versionado con pasajes verificados (norma, numeral, página, URL), recuperado por regla. RAG amplio con cartillas = fase 2.
4. **Espacio libre.** No hay pre-chequeo E.070 para propietarios. Más cercano: Build Change (BCtap, Tara), institucional.
5. **Zona sísmica por distrito solo en PDF** (E.030-2026 Anexo II). Hay que transcribir a CSV antes del 5-dic (componente previo declarado). El suelo del lote se pregunta aparte.

## Reglas candidatas para el motor (Perú)

Verificadas en A con numeral. Cruzar siempre con A antes de codificar; los valores de C marcados "E.070 (verif.)" se escribieron de memoria.

- Densidad de muros por dirección ΣL·t/Ap ≥ ZUSN/56 (E.070 19.2b)
- Espesor efectivo t ≥ h/20 (zona 1: h/25) (19.1a)
- Muro que cuenta: L ≥ 1,20 m y continuo hasta la cimentación (17)
- Columnas de confinamiento a ≤ 2h y ≤ 5 m; mín. 4φ8 mm; f'c ≥ 175 kg/cm² (20, 27)
- Ladrillo hueco/pandereta prohibido en muros portantes en zonas sísmicas altas (Tabla 2)
- Densidad práctica por suelo 1,0 / 1,2 / 1,4 % (cartilla PUCP, buena práctica — no E.070)

## Decisiones abiertas (Sergio + Miguel Angel)

- Zona 4 en E.070 (la norma solo distingue 1 y 2–3). Propuesta: tratar Z4 como 2–3.
- Revisar visualmente Tabla N°4 de S (E.030-2026, p. 9) antes de codificar.
- La copia de E.070 que se encontró (repositorio UPN) dice en sus encabezados "PROYECTO DE NTE E.070": confirmar contra un texto oficial (El Peruano / SENCICO) que no haya diferencias.
- Conflictos entre cartillas (estribos, sección mínima de columna, mortero, densidad): regla con país + cita; en Perú manda E.070, luego PUCP.
- Stack: Python + Streamlit (Claude) vs Next.js + Vercel + Gemini Flash (Codex).

## Sin verificar

Estadísticas de errores de autoconstrucción (Mosqueira y Tarque 2005, PUCP bloqueado) — necesarias para el pitch (criterio A).
Quién firma planos (Ley 29090 Modalidad A).

## Corpus propuesto (pendiente de aprobar descarga)

| # | Documento | Origen | Tamaño | Licencia / uso |
|---|---|---|---|---|
| 1 | NT E.030-2026 (RM 183-2026) | cdn.www.gob.pe | por confirmar | Norma pública |
| 2 | NT E.070-2006 | repositorio.upn.edu.pe | por confirmar | Norma pública (ver duda "PROYECTO") |
| 3 | PUCP/SENCICO, Construcción y mantenimiento de viviendas de albañilería (Costa, 2004) | repositorio.pucp.edu.pe | 15,7 MB | Reproducible citando fuente |
| 4 | Confined Masonry Network, Construyendo Viviendas de Mampostería Confinada (2018) | confinedmasonry.org | 53,5 MB | CC BY-NC-SA 4.0 |
| 5 | SENCICO/San Bartolomé, Comentarios E.070 cap. 4 | confinedmasonry.org | 1,9 MB | No indicada — solo resúmenes propios con cita |
| 6 | MVCS/Kuroiwa, Manual reducción riesgo sísmico de viviendas (2016) | sigrid.cenepred.gob.pe | 5,5 MB | Documento oficial |
| 7 | Aceros Arequipa, Manual de Construcción para Maestros de Obra (~2020) | acerosarequipa.com | 6,2 MB | No declarada — solo resúmenes propios con cita, no redistribuir |

URLs exactas en A (§ fuentes) y C (§2, §4).
