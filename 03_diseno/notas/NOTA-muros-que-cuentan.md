---
id: NOTA-muros-que-cuentan
titulo: "Qué muros cuentan en el cómputo de muros por dirección"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#17", "E070-2006#19.2a", "E070-2006#19.2b", "NSR10-TituloE#E.3.6.5", "NSR10-TituloE#E.3.6.4", E070-2006#20.1, NSR10-TituloE#E.3.4.1, NSR10-TituloE#E.5.3.1]
fragmentos: ["E070-2006#20.1", "NSR10-TituloE#E.3.6", "NSR10-TituloE#E.3.4", "NSR10-TituloE#E.5.3", "UNGRD-2021#p54", "PUCP-SENCICO-2004#p13", "PUCP-SENCICO-2004#p14", "CMN-2018#p22", "CMN-2018#p73"]
notas_relacionadas: [NOTA-densidad-longitud-muros, NOTA-espesor-efectivo, NOTA-errores-fachada-cochera, NOTA-cuando-consultar-ingeniero]
---
# Qué muros cuentan en el cómputo de muros por dirección

## 1. Para qué sirve

Las reglas de cantidad de muros ([[NOTA-densidad-longitud-muros]]) no suman todas las paredes del plano: solo las que de verdad resisten el sismo. Esta nota explica el filtro que aplica el motor antes de sumar, en cada país. Es el paso donde más cambia el resultado: un tabique, un tramo corto o un muro sin muro debajo puede parecer pared en el plano y no contar.

## 2. Cómo se usa

En la tabla de confirmación cada muro lleva unas casillas (portante, confinado, continuidad, abertura). El motor marca cada muro como "cuenta" o "no cuenta" y muestra el motivo. El propietario puede corregir las casillas; la regla no cambia.

## 3. Fórmulas y métodos clave

### Perú — E.070-2006 (regla `R-PE-E070-19.2b`, campo `muro_cuenta_si`)

Un muro cuenta si cumple **todo** lo siguiente:

1. **Portante.** La densidad se calcula con "muros portantes (ver Artículo 17) a reforzar" (`E070-2006#19.2b`).
2. **Continuidad vertical hasta la cimentación** (`E070-2006#17`, inciso b). En el 2.º piso, solo si está sobre un muro del 1.º que llega a la cimentación.
3. **Longitud L ≥ 1,20 m** para contribuir a resistir fuerzas horizontales (`E070-2006#17`, inciso c). L incluye las columnas (`E070-2006#19.2b`).
4. **Confinado** (art. 20.1). Según el art. 20.1, el muro confinado está enmarcado en sus cuatro lados por columnas y vigas soleras de concreto armado (en el 1.er piso la cimentación hace de elemento horizontal) y la distancia centro a centro entre columnas no pasa de dos veces la distancia entre elementos horizontales ni de 5 m (`E070-2006#20.1`; además pide concreto de confinamiento con f'c ≥ 17,15 MPa, 175 kg/cm²).

Sobre qué muros se refuerzan: en zonas 2 y 3, cualquier muro portante que lleve el 10 % o más de la fuerza sísmica y los perimetrales de cierre; en zona 1, como mínimo los perimetrales (`E070-2006#19.2a`).

Decisión **P2** de Sergio (29-nov-2026): en una vivienda confinada de 1–2 pisos se supone que todos los portantes están reforzados; cuentan solo los portantes confinados, continuos y con L ≥ 1,20 m; **los discontinuos no cuentan**. Los demás se listan con su motivo.

### Colombia — NSR-10 Título E (regla `R-CO-NSR10-E.3.6.4`)

Solo cuentan muros **confinados**, **continuos desde la cimentación hasta la cubierta** y **sin ninguna abertura entre columnas de confinamiento** (`NSR10-TituloE#E.3.6.5`). Un paño con puerta o ventana entre sus columnas no cuenta; los tramos ciegos a cada lado sí, si quedan confinados por sus propias columnas.

Interpretaciones de la Comisión Asesora Permanente (registradas en la regla; las actas **no están en el inventario del corpus**, faltan para citarlas al usuario):
- **Acta 126 (03-ago-2015):** cuentan muros de carga y muros de rigidez; en muro doble no se duplica la longitud: se usa el doble de espesor.
- **Acta 133 (08-ago-2016):** la longitud incluye los elementos de confinamiento vertical (columnas).

Decisión **C4** de Sergio (29-nov-2026): un muro del nivel 1 que **no continúa hasta la cubierta** cuenta para el nivel 1, **con advertencia**, porque la lectura literal de E.3.6.5 lo excluiría y queda a interpretación del ingeniero. Un muro del nivel 2 debe apoyarse en uno del nivel 1 (continuidad desde la cimentación); si no, no cuenta.

Colombia **no** tiene un largo mínimo por muro como el 1,20 m peruano en E.3.6.5.

### Tabiques no portantes (ambos países)

Los tabiques de ladrillo pandereta o muros divisorios no portantes **no cuentan**. En el motor peruano fallan la condición de portante y confinado. En Colombia, los muros divisorios no se consideran estructurales (`NSR10-TituloE#E.5.3.1`), y la guía UNGRD-2021 indica que no pueden incluirse en el cálculo de la longitud mínima (`UNGRD-2021#p54`, pág. 54; atribución: UNGRD, CC BY-NC-ND).

## 4. Entradas necesarias

| Casilla por muro | Perú | Colombia |
|---|---|---|
| Portante | sí | (cuentan de carga y de rigidez, acta 126) |
| Confinado | sí | sí |
| Continuidad | hasta la cimentación | desde la cimentación; y hasta la cubierta (C4: advertencia si falta) |
| Abertura entre columnas | — (se modela como muros separados) | sí (si la hay, no cuenta) |
| L (con columnas) | sí, ≥ 1,20 m | sí |

## 5. Límites de aplicabilidad

- El motor confía en las casillas que confirma el propietario; no verifica en obra que las columnas o vigas existan.
- No se evalúan hoy: distancia máxima entre columnas, proporción de vanos ni simetría. Son temas para el ingeniero.
- Muros inclinados o sin dirección → no evaluable.

## 6. Explicación para el propietario

No toda pared ayuda en un sismo. Cuenta la pared que carga el techo, que está amarrada con columnas y vigas de concreto, y que tiene pared debajo hasta el cimiento. Las paredes delgadas que solo dividen cuartos, como las de ladrillo pandereta, no cuentan. En Perú tampoco cuentan los pedazos de pared de menos de 1,20 m. En Colombia, si un tramo entre dos columnas tiene puerta o ventana, ese tramo no cuenta. Si una pared del segundo piso no tiene pared debajo, no cuenta.

## 7. Errores comunes

- **Muro del 2.º piso sin muro debajo.** Las cartillas piden construir siempre los muros del 2.º piso sobre los del 1.º (`PUCP-SENCICO-2004#p13`, pág. 13) y no apoyar un nivel superior sobre columnas sueltas (`CMN-2018#p22`, pág. 22; atribución: CMN, CC BY-NC-SA). En la *vivienda de prueba*, la fachada del 2.º piso se apoya sobre el portón y el muro entre dormitorios no tiene muro debajo: no cuentan en ningún país.
- **Contar tramos cortos junto al portón.** *Ejemplo de la vivienda de prueba:* el tramo de 1,00 m de fachada no cuenta en Perú (L < 1,20 m) y sí en Colombia. Ver [[NOTA-errores-fachada-cochera]].
- **Contar el muro con ventana como si fuera ciego.** Las cartillas recomiendan que las puertas y ventanas de un piso queden alineadas con las del piso de abajo y que no ocupen más de la mitad del muro (`PUCP-SENCICO-2004#p13` y `PUCP-SENCICO-2004#p14`, págs. 13–14). La NSR-10 limita aberturas (área de vanos y separación entre ellas) (`NSR10-TituloE#E.3.4.1`).
- **Contar tabiques como muros.**
- **Muro doble contado dos veces** (Colombia, acta 126): se cuenta una vez con el doble de espesor.
- La guía CMN-2018 (internacional, no normativa) sugiere considerar como muros de corte solo los confinados con relación altura/longitud de hasta 1,5 (`CMN-2018#p73`, pág. 73). No es requisito en ninguno de los dos países.

## 8. Cuándo consultar a un ingeniero

Cuando haya muros sin continuidad, advertencias C4, muros dobles, aberturas grandes o muros cuyo confinamiento no está claro. Ver [[NOTA-cuando-consultar-ingeniero]].

## 9. Conflictos entre fuentes

- **Continuidad:** E.070-2006 pide continuidad hasta la cimentación (`E070-2006#17`); NSR-10 pide desde la cimentación hasta la cubierta (`NSR10-TituloE#E.3.6.5`). Con C4, el motor colombiano se acerca al peruano en el nivel 1, pero con advertencia.
- **Largo mínimo:** 1,20 m en Perú (`E070-2006#17`); sin mínimo en E.3.6.5 (Colombia).
- **Columnas en L:** ambos las incluyen (`E070-2006#19.2b`; acta 133/2016 en Colombia).

## 10. Reglas, pasajes y fichas enlazadas

- Reglas: `R-PE-E070-19.2b` (prueba `TC-PE-19.2b-muro-corto`), `R-CO-NSR10-E.3.6.4` (pruebas `TC-CO-E.3.6.4-abertura`, `TC-CO-E.3.6.4-continuidad`).
- Pasajes: `04_reglas/pasajes/PE_E070_19.2b.yaml`, `04_reglas/pasajes/CO_TituloE_E.3.6.4.yaml`.
- Pendiente: pasaje aprobado del art. 20.1 (E.070) e incorporar las actas 126 y 133 al inventario.
- Demo: `05_demo/plano_prueba/muros.csv`.
