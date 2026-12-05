---
id: NOTA-densidad-longitud-muros
titulo: "Cuánto muro hay por dirección: densidad (Perú) y longitud mínima (Colombia)"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#19.2b", "E070-2006#19.2a", "E070-2006#17", "E070-2006#3.13", "E030-2026#Tabla1", "E030-2026#Tabla4", "E030-2026#Tabla7", "E030-2026#Tabla2", "NSR10-TituloE#E.3.6.4", "NSR10-TituloE#Tabla-E.3.6-1", "NSR10-TituloE#E.3.6.5", "NSR10-TituloA#A.2.2.3", NSR10-TituloE#E.3.6.3, E070-2006#2.3]
fragmentos: ["Mosqueira-Tarque-2005#p93", "PUCP-SENCICO-2004#p14", "NSR10-TituloE#E.3.6", "UNGRD-2021#p49"]
notas_relacionadas: [NOTA-muros-que-cuentan, NOTA-zona-y-suelo, NOTA-espesor-efectivo, NOTA-cuando-consultar-ingeniero, NOTA-errores-fachada-cochera]
---
# Cuánto muro hay por dirección: densidad (Perú) y longitud mínima (Colombia)

## 1. Para qué sirve

En una vivienda de albañilería/mampostería confinada los muros son los que resisten el sismo. Las dos normas piden una cantidad mínima de muro **en cada dirección** de la planta (X e Y), porque un sismo puede llegar por cualquier lado. Ambas miden lo mismo —cuánto muro hay por dirección—, pero con fórmulas y exigencias de distinta magnitud. Esta nota explica las dos reglas del motor; qué muros entran en la suma está en [[NOTA-muros-que-cuentan]].

## 2. Cómo se usa

El propietario confirma la tabla de muros (dirección, largo, espesor, piso/nivel, si es portante/confinado/continuo). El motor filtra los muros que cuentan, suma por piso y dirección y compara contra el mínimo. Perú y Colombia se evalúan por separado; nunca se mezcla la norma de un país con la del otro.

## 3. Fórmulas y métodos clave

### Perú — E.070-2006, art. 19.2b (regla `R-PE-E070-19.2b`)

- Expresión: ΣL·t / Ap ≥ Z·U·S·N / 56, en cada dirección (`E070-2006#19.2b`).
- L es la longitud total del muro **incluyendo columnas**; t es el espesor efectivo; N es el número de pisos del edificio (`E070-2006#19.2b`).
- Espesor efectivo = espesor sin tarrajeo ni revestimientos, descontando bruñas (`E070-2006#3.13`). Ver [[NOTA-espesor-efectivo]].
- Z: zona 4 = 0,45; zona 3 = 0,35; zona 2 = 0,25; zona 1 = 0,10 (`E030-2026#Tabla1`). U = 1,0 para viviendas (categoría C) (`E030-2026#Tabla7`). S según zona y perfil; sin Vs30 se toma el mayor valor del intervalo (`E030-2026#Tabla4`). Ver [[NOTA-zona-y-suelo]].
- Si no se cumple, la norma permite cambiar el espesor de algunos muros o agregar placas de concreto, amplificando su espesor por Ec/Em (`E070-2006#19.2b`). Las placas quedan fuera del alcance de la app (bloqueo `placas_de_concreto` → derivar).

Decisiones de interpretación de Sergio (29-nov-2026, en la regla):
- **P1:** la zona 4 no bloquea esta regla (la fórmula usa Z = 0,45 directamente). S4 en zona 4 sí bloquea.
- **P2:** cuentan solo muros portantes confinados, continuos hasta la cimentación y con L ≥ 1,20 m; los discontinuos no cuentan.
- **P3:** suelo desconocido → cuestionario y máximo del intervalo S3 de la zona, como resultado condicionado; señales de S5 derivan a estudio de suelos (`E030-2026#Tabla2`). Las preguntas son sugerencia de Claude pendiente de revisión.
- **P4:** el usuario da t; si no, cuestionario de ladrillo/aparejo (la tabla `TAB-PE-ladrillos-tipicos` aún no existe, así que hoy sin t → no evaluable).
- **P5:** con dos pisos se evalúan ambas plantas; en el 2.º piso solo cuentan muros con continuidad al 1.º, y N = 2 en ambas plantas (confirmado en las pruebas de Sergio).
- Comparación sin redondeo previo; la igualdad cumple.

### Colombia — NSR-10 Título E, E.3.6.4 (regla `R-CO-NSR10-E.3.6.4`)

- Ecuación E.3.6-1: Lmin = Mo·Ap / t, con Lmin en m, Ap en m² y **t en mm** (espesor efectivo del nivel considerado) (`NSR10-TituloE#E.3.6.4`).
- Ap: (a) un piso con losa: área de cubierta; (b) nivel 2 de casa de dos pisos: área de cubierta; (c) nivel 1 de casa de dos pisos: cubierta + entrepiso; (d) cubierta liviana: los valores anteriores pueden multiplicarse por 2/3 (`NSR10-TituloE#E.3.6.4`).
- Mo según Aa: 0,05 → 4,0; 0,10 → 8,0; 0,15 → 13,0; 0,20 → 17,0; 0,25 → 21,0; 0,30 → 25,0; 0,35 → 30,0; 0,40 → 33,0 (`NSR10-TituloE#Tabla-E.3.6-1`). Aa por municipio sale del Apéndice A-4 (`NSR10-TituloA#A.2.2.3`), en la tabla `TAB-CO-A4`.

Decisiones de Sergio (29-nov-2026, en la regla):
- **C1:** un solo t por nivel (mismo ladrillo); si llegan espesores distintos, se usa el menor con advertencia (propuesta de Claude, a confirmar).
- **C2 — Mo extrapolado:** la tabla llega a Aa = 0,40. Para Aa = 0,45 se usa Mo = 38,0 y para Aa = 0,50, Mo = 42,0, calculados por la app (regresión lineal sobre los 8 puntos, redondeada hacia arriba a 0,5). **No son valores de la norma**: el resultado sale condicionado y con advertencia. Aa > 0,50 bloquea. El valor 42,0 no tiene prueba propia.
- **C3:** el factor 2/3 se aplica solo cuando el usuario confirma cubierta liviana.
- **C4:** un muro del nivel 1 que no sigue hasta la cubierta cuenta para el nivel 1, con advertencia (ver [[NOTA-muros-que-cuentan]]).

### Validación de unidades (ambas reglas)

Antes de calcular, el motor revisa unidades y rangos plausibles; si fallan, el resultado es *no evaluable* y se pide corregir el dato:
- Perú: t en m, rango 0,08–0,30 m; L en m, 0,10–30,0 m.
- Colombia: t en mm, rango 80–300 mm; L en m, 0,10–30,0 m.
Es el error más fácil de cometer: la misma pared es "0,13" en la regla peruana y "130" en la colombiana.

## 4. Entradas necesarias

| Dato | Perú | Colombia |
|---|---|---|
| Pisos | N (1 o 2) | N (1 o 2) |
| Área | Ap de cada planta | área de cubierta, de entrepiso (si N = 2) y tipo de cubierta |
| Muros | L (m), t (m), dirección, piso, portante, confinado, continuidad | L (m), dirección, nivel, confinado, continuidad, abertura |
| Espesor | por muro | uno por nivel (mm) |
| Sismo | zona → Z; U; perfil de suelo → S | municipio → Aa → Mo |

## 5. Límites de aplicabilidad

- Vivienda confinada de 1–2 pisos. Perú: uso categoría C, ubicación con fila aprobada, sin S5 ni S4 en zona 4, sin placas. Colombia: alcance del Título E, municipio aprobado, Aa ≤ 0,50, tipo de cubierta conocido.
- Muros inclinados o sin dirección asignada, o medidas sin cota no confirmadas → no evaluable.
- En Perú el resultado es siempre un **pre-chequeo**: aunque cumpla, la vivienda requiere diseño de un ingeniero.

## 6. Explicación para el propietario

Imagine que el sismo empuja la casa primero de frente y luego de lado. En cada sentido, lo que la sostiene son las paredes que van en ese sentido. Si una dirección tiene pocas paredes (por ejemplo, la fachada con el portón de la cochera), la casa queda débil hacia ese lado. La app suma el largo de las paredes que sí trabajan y lo compara con lo mínimo que pide la norma de su país. Que este punto salga bien no quiere decir que la casa esté bien: es una sola revisión, y la casa la debe diseñar un ingeniero.

## 7. Errores comunes

- **Pocos muros en la dirección de la fachada.** *Ejemplo de la vivienda de prueba* (`05_demo/plano_prueba/README.md`, datos ficticios, cálculo de referencia de Claude): lote de 6 × 10 m, t = 0,13 m, dos pisos.
  - Perú (Huancayo, zona 3, S1): ZUSN/56 = 0,0125; con Ap = 60 m² hacen falta 0,75 m² de muro (≈ 5,8 m de largo con t = 0,13 m). El 1.er piso en X da 0,00975: faltan 0,165 m² (≈ 1,27 m).
  - Colombia (Villavicencio, Aa 0,35 → Mo 30, cubierta liviana): nivel 1 en X pide Lmin = 18,46 m y hay 5,50 m.
  - La misma casa tiene el mismo defecto en los dos países, pero el Título E pide mucho más muro que la E.070. Ver [[NOTA-errores-fachada-cochera]].
- **Revisar una sola dirección.** Las dos normas piden el mínimo en cada dirección.
- **Usar el espesor con tarrajeo** (`E070-2006#3.13`).
- **Unidades de t cambiadas** entre metros y milímetros (sección 3).
- Las cartillas insisten en tener cantidad similar de muros en las dos direcciones (referencia no verificada: `PUCP-SENCICO-2004#p14`, pág. 14). La NSR-10 además pide longitudes similares en cada dirección y que los muros de un mismo plano no pasen de la mitad del total (`NSR10-TituloE#E.3.6.3`); el motor no evalúa esto todavía.
- Dato de contexto: en un estudio de viviendas informales en Perú, la proporción con densidad de muros inadecuada en al menos una dirección varió por zona, desde 20 % (Ate) hasta 87 % (Puente Piedra) (`Mosqueira-Tarque-2005#p93`, pág. 93, Tabla 6.06; resumen propio).

## 8. Cuándo consultar a un ingeniero

Siempre en Perú: en Perú no hay vía empírica (E.070 2.3, `E070-2006#2.3`). Además, en ambos países: si no cumple, si se usó un supuesto (suelo por cuestionario, Mo extrapolado), si hay placas de concreto, suelo blando o excepcional, o plantas muy distintas entre pisos. Ver [[NOTA-cuando-consultar-ingeniero]].

## 9. Conflictos entre fuentes

- **E.070-2006 (PE) vs NSR-10 Título E (CO):** Perú mide área de corte (L·t) por área de planta, con factores sísmicos y de suelo; Colombia mide solo longitud, con Mo según Aa y sin factor de suelo. No son intercambiables.
- **Ap:** Perú usa el área de cada planta (P5); Colombia usa cubierta, o cubierta + entrepiso en el nivel 1, con reducción por cubierta liviana. La guía UNGRD-2021 reproduce este criterio en sus ejemplos (referencia no verificada: `UNGRD-2021#p49`, pág. 49).
- **Mo para Aa 0,45–0,50:** la NSR-10 no lo da; la app lo extrapola (C2).

## 10. Reglas, pasajes y fichas enlazadas

- Reglas: `R-PE-E070-19.2b` (13 pruebas, `TC-PE-19.2b`), `R-CO-NSR10-E.3.6.4` (11 pruebas, `TC-CO-E.3.6.4`).
- Pasajes: los listados en el encabezado (`04_reglas/pasajes/PE_E070_19.2b.yaml`, `04_reglas/pasajes/CO_TituloE_E.3.6.4.yaml`).
- Tablas: `TAB-PE-E030-AnexoII`, `TAB-CO-A4`; por crear: `TAB-PE-ladrillos-tipicos`, `TAB-CO-ladrillos-tipicos`.
- Demo: `05_demo/plano_prueba/README.md`.
