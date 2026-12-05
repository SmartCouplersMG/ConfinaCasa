---
id: NOTA-zona-y-suelo
titulo: "Zona sísmica y suelo: de la ubicación a los factores de la regla"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E030-2026#Tabla1", "E030-2026#Tabla7", "E030-2026#Tabla4", "E030-2026#Tabla2", "E070-2006#19.2b", "NSR10-TituloA#A.2.2.3", "NSR10-TituloE#E.3.6.4", "NSR10-TituloE#Tabla-E.3.6-1", E030-2026#10.3]
fragmentos: ["E030-2026#10.3"]
notas_relacionadas: [NOTA-densidad-longitud-muros, NOTA-espesor-efectivo, NOTA-cuando-consultar-ingeniero]
---
# Zona sísmica y suelo: de la ubicación a los factores de la regla

## 1. Para qué sirve

Explica cómo la app pasa de "dónde está el lote" a los números sísmicos que usan las reglas de cantidad de muros. En Perú la ubicación da Z y el suelo da S; en Colombia la ubicación da Aa y el suelo no interviene en la regla de longitud mínima. Las dos normas no se mezclan.

## 2. Cómo se usa

**Perú (R-PE-E070-19.2b).** Distrito → zona (tabla `04_reglas/tablas/TAB-PE-E030-AnexoII.csv`) → Z (Tabla N° 1). Uso vivienda → U. Perfil de suelo (estudio de suelos o cuestionario) → S (Tabla N° 4). Los tres entran en el lado derecho de 19.2b: Z·U·S·N/56 (`E070-2006#19.2b`).

**Colombia (R-CO-NSR10-E.3.6.4).** Municipio → Aa (tabla `04_reglas/tablas/TAB-CO-A4.csv`) → Mo (Tabla E.3.6-1) → Lmin = Mo·Ap/t.

**Puerta de aprobación (ambos países).** Una fila de tabla solo habilita un resultado si figura en `04_reglas/tablas/aprobaciones.csv` (revisada por Sergio contra la imagen de la página). Si la fila del distrito o municipio está `pendiente`, la regla devuelve `no_evaluable` (condiciones `ubicacion_resuelta` / `municipio_resuelto`; bloqueos `zona_no_aprobada` / `municipio_no_aprobado`). Hoy (29-nov-2026) hay cuatro filas aprobadas: Huancayo (Junín) zona 3 y San Juan de Lurigancho (Lima) zona 4; Villavicencio (50001) Aa 0,35 y Tumaco (52835) Aa 0,45.

## 3. Fórmulas y métodos clave

### Perú

- **Zona por distrito.** El Anexo II de la E.030 lista provincias y distritos por zona (`E030-2026#10.3`). La tabla de la app tiene 1.892 distritos, doble transcripción y la clave (departamento, provincia, distrito) con el nombre como está en la norma; no hay ubigeo (`04_reglas/tablas/README.md`).
- **Z, Tabla N° 1** (`E030-2026#Tabla1`): zona 4 = 0,45; zona 3 = 0,35; zona 2 = 0,25; zona 1 = 0,10.
- **U, Tabla N° 7** (`E030-2026#Tabla7`): vivienda es categoría C, U = 1,0. Si otro uso supera el 15 % del área, manda el mayor U (19.2) → bloqueo `uso_mixto_otra_categoria`.
- **S, Tabla N° 4** (`E030-2026#Tabla4`), por zona (S0 | S1 | S2 | S3 | S4):
  - Z4: 0,80 | 1,00 | 1,00–1,10 | 1,10–1,20 | requiere análisis de respuesta de sitio.
  - Z3: 0,80 | 1,00 | 1,00–1,15 | 1,15–1,20 | 1,30.
  - Z2: 0,80 | 1,00 | 1,00–1,30 | 1,30–1,40 | 1,70.
  - Z1: 0,80 | 1,00 | 1,00–1,30 | 1,30–1,60 | 2,40.
- **Nota (*) para S2 y S3.** Se interpola con Vs30; sin Vs30 se toma el mayor valor del intervalo (`E030-2026#Tabla4`). Decisión de Sergio (29-nov): ese mayor valor es lo que manda la norma, no un supuesto de la app, así que el resultado es normal (cumple / no cumple), **no condicionado**.
- **Perfiles S4 y S5, Tabla N° 2** (`E030-2026#Tabla2`). S4: suelos blandos, Vs30 < 200 m/s, arena media a fina con N60 < 15 o suelo cohesivo blando con resistencia no drenada < 50 kPa. S5: suelos excepcionales (licuables, colapsables, orgánicos, turba, finos saturados, sitios geológica o topográficamente desfavorables, amplificación local); la norma prohíbe construir sobre S5 sin estudio específico del sitio.

### Colombia

- **Aa por municipio** (`NSR10-TituloA#A.2.2.3`): Aa se obtiene de la tabla A.2.2-1; para todos los municipios, del Apéndice A-4. El A-4 vigente es el de 2010 con las 29 correcciones del D.092/2011 y los 6 municipios agregados por el D.945/2017 (nota del pasaje; detalle en `04_reglas/tablas/README.md` y `fuentes/A4_modificaciones.csv`). Ejemplo: Villavicencio pasó de 0,25 a 0,35 con el D.092/2011.
- **Mo** (`NSR10-TituloE#Tabla-E.3.6-1`): de Aa 0,05 (Mo 4,0) a Aa 0,40 (Mo 33,0). Para Aa 0,45 y 0,50 la regla usa Mo extrapolado 38,0 y 42,0 (decisión C2 de Sergio; no es valor de la norma, el resultado sale condicionado y con advertencia). Aa > 0,50 → bloqueo `Aa_mayor_a_050`.
- **El suelo no entra.** La ecuación E.3.6-1 solo usa Mo, Ap y t (`NSR10-TituloE#E.3.6.4`), y Mo depende solo de Aa. Las columnas Av, Ae y Ad del A-4 no se usan en esta regla.

## 4. Entradas necesarias

- Perú: departamento, provincia y distrito; uso de la edificación; estudio de mecánica de suelos (EMS) si existe, o las 6 respuestas del cuestionario.
- Colombia: departamento y municipio (código DIVIPOLA).

## 5. Límites de aplicabilidad

**Cuestionario de suelo (Perú, decisión P3).** Si hay EMS, manda su perfil. Si no, seis preguntas (respuestas sí / no / no sé). Las preguntas las sugirió Claude y Sergio aún debe revisarlas.

- Q1–Q4 son señales de S5: relleno bajo los cimientos; agua a ~1 m o terreno pantanoso o cerca de río, laguna, humedal o mar; tierra negra con restos vegetales o turba; ladera, quebrada, talud o barranco.
- Q5–Q6 son señales de S4: arcilla blanda o arena fina suelta; casas vecinas con grietas por hundimiento.

Ramas:

1. Alguna S5 = sí → **derivar** a estudio de suelos.
2. Si no, alguna respuesta sí o no sé → S = valor S4 de la zona (Z3 1,30; Z2 1,70; Z1 2,40), resultado **condicionado**; en Z4 → `no_evaluable`.
3. Todas no → S = máximo de S3 de la zona (Z4 1,20; Z3 1,20; Z2 1,40; Z1 1,60), resultado **condicionado**.

**Caso S4 en zona 4.** La Tabla N° 4 no da un número: pide análisis de respuesta de sitio. La regla lo bloquea (`perfil_S4_en_Z4`) y deriva. La zona 4 por sí sola no bloquea 19.2b (decisión P1), porque la fórmula usa el valor numérico de Z.

## 6. Explicación para el propietario

Los terremotos no sacuden igual en todas partes. La norma divide el país en zonas: donde tiembla más fuerte, la casa necesita más muros. El tipo de terreno también importa: un suelo blando o con agua mueve más la casa que uno firme. Por eso le preguntamos dónde está su lote y cómo es el suelo. Si sus respuestas muestran señales de un terreno difícil, no le daremos un número: le diremos que necesita un estudio de suelos. Nuestras respuestas sobre el suelo son una suposición; solo un estudio de suelos lo confirma.

## 7. Errores comunes

- Usar la zona de la provincia o de la capital en lugar de la del distrito o municipio.
- En Colombia, usar el A-4 de 2010 sin las correcciones del D.092/2011.
- Tomar el menor S del intervalo S2/S3 cuando no hay Vs30 (la nota (*) pide el mayor).
- Tratar "no sé" como "no" en el cuestionario.
- Llevar el suelo a la regla colombiana de Mo, o Aa a la peruana.

## 8. Cuándo consultar a un ingeniero

Siempre en Perú (el resultado es un pre-chequeo). Además: señales de S5, S4 en zona 4, uso mixto, distrito o municipio sin fila aprobada, Aa 0,45–0,50 (Mo extrapolado) o mayor.

## 9. Conflictos entre fuentes

- Perú: E.030-2026 (RM-183-2026-VIVIENDA) introduce zona 4 y perfil S5; la E.070-2006 (DS-011-2006-VIVIENDA) habla de "zonas 2 y 3". Cómo tratar la zona 4 en reglas E.070 que citan esas zonas sigue abierto (propuesta: como 2–3). No afecta a 19.2b (P1).
- Colombia: el Título A de enero de 2010 del corpus no trae las correcciones del D.092/2011; la tabla de la app sí.

## 10. Reglas, pasajes y fichas enlazadas

- Reglas: `R-PE-E070-19.2b`, `R-CO-NSR10-E.3.6.4`.
- Pasajes: `E030-2026#Tabla1`, `#Tabla2`, `#Tabla4`, `#Tabla7`, `E070-2006#19.2b`, `NSR10-TituloA#A.2.2.3`, `NSR10-TituloE#E.3.6.4`, `NSR10-TituloE#Tabla-E.3.6-1`.
- Tablas: `TAB-PE-E030-AnexoII.csv`, `TAB-CO-A4.csv`, `aprobaciones.csv`, `04_reglas/tablas/README.md`.
- Pruebas: `TC-PE-19.2b-suelo-S2-sin-Vs30`, `-S4-Z4`, `-cuestionario-*`; `TC-CO-E.3.6.4-Aa-045`.
