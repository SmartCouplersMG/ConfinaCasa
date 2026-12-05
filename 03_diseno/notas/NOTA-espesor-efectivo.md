---
id: NOTA-espesor-efectivo
titulo: "Espesor efectivo del muro (t): qué es, en qué unidad y de dónde sale"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#3.13", "E070-2006#19.2b", "NSR10-TituloE#E.3.6.4", E070-2006#19.1a, NSR10-TituloE#E.3.5]
fragmentos: ["E070-2006#19.1", "NSR10-TituloE#E.3.5", "AcerosArequipa-Maestros#p52", "PUCP-SENCICO-2005#p91", "Swisscontact-Construya-2025#p18"]
notas_relacionadas: [NOTA-densidad-longitud-muros, NOTA-muros-que-cuentan, NOTA-zona-y-suelo, NOTA-cuando-consultar-ingeniero]
---
# Espesor efectivo del muro (t): qué es, en qué unidad y de dónde sale

## 1. Para qué sirve

El espesor t entra en las dos reglas de cantidad de muros. En Perú multiplica a la longitud (ΣL·t); en Colombia divide (Lmin = Mo·Ap/t). Un t mal medido o en la unidad equivocada cambia el resultado por completo. Esta nota explica qué espesor se usa en cada país, en qué unidad lo espera cada regla y qué pasa si el usuario no lo sabe.

## 2. Cómo se usa

1. La app pide el espesor del ladrillo **sin tarrajeo / pañete**.
2. Lo valida contra la unidad y el rango de la regla del país (sección 3).
3. Si el usuario no lo da, aplica la decisión P4 (sección 4). Hoy eso lleva a `no_evaluable`, porque la tabla de ladrillos típicos no existe todavía.

## 3. Fórmulas y métodos clave

### Perú (E.070-2006)

- **Definición** (`E070-2006#3.13`): el espesor efectivo es el del muro sin tarrajeo ni otros revestimientos, descontando la profundidad de bruñas u otras indentaciones.
- **Uso en 19.2b** (`E070-2006#19.2b`): ΣL·t / Ap ≥ Z·U·S·N/56, con t = espesor efectivo. En la regla `R-PE-E070-19.2b`, **t va en metros** (contrato `{t: m, L: m, Ap_p: m2}`).
- **Si no alcanza la densidad**, 19.2b permite cambiar el espesor de algunos muros o agregar placas de concreto, amplificando el espesor de la placa por Ec/Em (`E070-2006#19.2b`). La app no calcula placas: bloqueo `placas_de_concreto` → derivar.
- **Espesor mínimo por altura (19.1a).** El artículo fija un espesor mínimo en función de la altura libre h: t ≥ h/20 en zonas 2 y 3, y t ≥ h/25 en zona 1 (`E070-2006#19.1a`, transcrito desde la imagen porque la capa de texto del PDF pierde las cifras). Ninguna regla aprobada lo evalúa hoy. 19.1a cita "zonas 2 y 3", así que depende de la decisión abierta sobre la zona 4.

### Colombia (NSR-10 Título E)

- **Uso en E.3.6.4** (`NSR10-TituloE#E.3.6.4`): t es el espesor efectivo de los muros estructurales del nivel considerado, **en mm**; Lmin en m y Ap en m². En la regla `R-CO-NSR10-E.3.6.4` hay un solo t por nivel (decisión C1); si llegan espesores distintos, se usa el menor con advertencia. Muro doble: L no se duplica y t es el doble (Acta 126/2015, citada en la regla; el acta no está en el inventario del corpus).
- **Espesor mínimo nominal, Tabla E.3.5-1.** E.3.5.3 dice que el espesor nominal de muros estructurales de carga no puede ser menor que el de la Tabla E.3.5-1, por zona de amenaza y número de pisos, sin contar pañetes ni acabados (`NSR10-TituloE#E.3.5`). Valores en mm (un piso | dos pisos, 1.er nivel | dos pisos, 2.º nivel): Alta 110 | 110 | 100; Intermedia 100 | 110 | 95; Baja 95 | 110 | 95. Ninguna regla aprobada lo evalúa todavía.
- **Límites de esbeltez** del mismo numeral: altura libre entre diafragmas ≤ 25 veces el espesor efectivo (E.3.5.1) y longitud libre horizontal ≤ 35 veces (E.3.5.2) (`NSR10-TituloE#E.3.5`). Ninguna regla aprobada los evalúa.

### Validación de unidades (ambas reglas, aprobada por Sergio el 29-nov)

| Regla | Unidad de t | Rango plausible | Si falla |
|---|---|---|---|
| R-PE-E070-19.2b | m | 0,08–0,30 m | `no_evaluable`: "13 cm = 0,13 m" |
| R-CO-NSR10-E.3.6.4 | mm | 80–300 mm | `no_evaluable`: "0,11 m = 110 mm" |

Si la entrada declara una unidad distinta a la del contrato, también da `no_evaluable` (bloqueo `unidad_inconsistente`). Pruebas: `TC-PE-19.2b-unidad`, `TC-CO-E.3.6.4-unidad`.

## 4. Entradas necesarias

**Decisión P4 (Sergio, 29-nov), igual en ambos países:**

1. Lo mejor es que el usuario dé t: el espesor del ladrillo sin tarrajeo, o el plano acotado.
2. Si no lo da: cuestionario (tipo de ladrillo y aparejo, soga o cabeza) → ladrillo típico de ficha técnica. El valor lleva origen "defecto" y el resultado sale **condicionado** ("Si sus muros son de ladrillo {tipo} en {aparejo}, t = {t}…").
3. Las tablas `TAB-PE-ladrillos-tipicos` y `TAB-CO-ladrillos-tipicos` **aún no existen**. Hoy, sin t → `no_evaluable`.

**Candidatos para la tabla peruana (referencia no normativa; registrados en `R-PE-E070-19.2b`):**

- Manual de Aceros Arequipa: da las medidas del King Kong de 18 huecos (`AcerosArequipa-Maestros#p52`, pág. 52). `publicar_texto/datos: no`: solo resumen propio y uso interno; no mostrar sus cifras al propietario sin permiso.
- Cartilla PUCP/SENCICO 2005: usa un King Kong de medidas distintas para metrar materiales (`PUCP-SENCICO-2005#p91`, pág. 91). Permisos `por_confirmar`.
- Las dos fuentes no coinciden en la medida que sería t en soga. Hay que elegir una ficha de fabricante antes de crear la tabla.

## 5. Límites de aplicabilidad

- Solo mampostería confinada de 1–2 pisos. La definición de 3.13 para albañilería armada parcialmente rellena no aplica.
- El t de las reglas es por muro (Perú) o por nivel (Colombia). La app no infiere t a partir de fotos.

## 6. Explicación para el propietario

Mida el ladrillo, no el muro terminado. El tarrajeo (o pañete) es el acabado: cubre el muro pero no lo hace más fuerte ante un sismo. Por eso el muro terminado mide más que el ladrillo: el número que necesitamos es el del ladrillo solo. Si no lo sabe, díganos qué ladrillo usa y cómo lo asienta (de soga, mostrando el canto largo, o de cabeza, mostrando la punta), y haremos el cálculo con un ladrillo típico, avisándole del supuesto.

## 7. Errores comunes

- Medir el muro con tarrajeo o pañete.
- Dar t en centímetros: la regla peruana lo pide en metros y la colombiana en milímetros.
- Confundir soga y cabeza: con el mismo ladrillo, el muro de cabeza es mucho más grueso que el de soga.
- Usar en muros portantes ladrillos de baja resistencia: cartillas de capacitación a maestros de obra en Perú registran como mala práctica levantar muros portantes con unidades débiles: pandereta, ladrillo con muchos huecos o ladrillo macizo de mala calidad (resumen propio de `Swisscontact-Construya-2025#p18`, pág. 18; `publicar_texto: no`).

## 8. Cuándo consultar a un ingeniero

Siempre en Perú. Además: muros de espesores muy distintos en un mismo nivel, placas de concreto, muros altos o largos sin arriostre, espesor fuera del rango plausible o un resultado que depende de un ladrillo supuesto.

## 9. Conflictos entre fuentes

- **Unidad:** E.070-2006 (DS-011-2006-VIVIENDA) no impone unidad a t en 19.2b (es un cociente de áreas) y la regla lo fija en m. NSR-10 Título E (Decreto 926/2010) lo define en mm en E.3.6.4.
- **Efectivo y nominal:** E.070 3.13 habla de espesor efectivo. En la NSR-10, E.3.6.4 usa espesor efectivo, pero la Tabla E.3.5-1 da espesores nominales (`NSR10-TituloE#E.3.5`). Que coincidan para un ladrillo dado no está verificado.
- **Pendiente del proyecto:** el handoff del proyecto registra que una nota del vault de Sergio (caso Neiva) da un espesor mínimo en zona alta distinto del de la Tabla E.3.5-1. No se verificó aquí y la tabla no tiene pasaje.
- **Ladrillo King Kong:** Aceros Arequipa y PUCP/SENCICO 2005 dan medidas distintas (sección 4).

## 10. Reglas, pasajes y fichas enlazadas

- Reglas: `R-PE-E070-19.2b` (entrada `t`, `validacion_unidades`, P4), `R-CO-NSR10-E.3.6.4` (entrada `t_n`, `validacion_unidades`, C1).
- Pasajes aprobados: `E070-2006#3.13`, `E070-2006#19.2b`, `NSR10-TituloE#E.3.6.4`, `E070-2006#19.1a`, `NSR10-TituloE#E.3.5`.
- Fragmentos de búsqueda: `E070-2006#19.1`, `NSR10-TituloE#E.3.5`.
- Tablas por crear: `TAB-PE-ladrillos-tipicos`, `TAB-CO-ladrillos-tipicos`.
