# Revisión de los casos del chequeo global E.070 26.4

**APROBADOS por Sergio (30-nov-2026).** La aprobación no libera el método.

Fuente: `TC-GLOBAL264-plantilla.yaml`. Esperados calculados por un subagente que no vio el código; coinciden 63/63.
Fuerzas en kN. En los tres casos C = 2,5, R = 3, U = 1 y α según la columna.

**Cómo se decide cada fila**
- ΣVm mín: α = 1/3, Pg = 0, solo muros portantes, confinados, continuos y de 1,20 m o más.
- ΣVm máx: α = 1, todos los muros confinados, más 0,23 × el peso alto sobre el entrepiso.
- Alcanza si ΣVm mín ≥ VE alto. Hallazgo si ΣVm máx < VE bajo. Si no, no concluyente.
- Vm de un muro = c · v'm · α · t · L, con c = 0,5 (arcilla) o 0,35 (sílico-calcárea).

## Caso 1 — un piso, ladrillo artesanal → **no concluyente**

Z = 0,25 · S = 1,30 (S2) · v'm = 0,5 MPa · área 48 m² · aligerado 0,20 m · acabado 1,0 kPa · altura 2,60 m (libre 2,40) ·
tarrajeo 0,015 m · columnas 0,18 m². Todos los muros de 0,13 m, portantes, confinados y continuos.
Muros X: 3,00 + 2,50 + 1,10 m. Muros Y: 7,00 + 7,00 m.

Peso: alto 364,8; bajo 284,4.

| Fila | VE alto | VE bajo | ΣVm mín | ΣVm máx | Resultado |
|---|---|---|---|---|---|
| 1 X | 98,80 | 77,03 | 59,58 | 298,4 | no concluyente |
| 1 Y | 98,80 | 77,03 | 151,7 | 538,9 | alcanza |

Comprobación a mano de 1 X:
- VE alto = 0,25 × 2,5 / 3 × 1,30 × 364,8 = 98,80.
- Mín = 0,5 × 500 × 1/3 × 0,13 × (3,00 + 2,50) = 59,58. El muro de 1,10 m no suma (17 c).
- Máx = 0,5 × 500 × 1 × 0,13 × 6,60 + 0,23 × 364,8 = 298,4.

## Caso 2 — dos pisos, ladrillo industrial → **no concluyente**

Z = 0,35 · S = 1,15 (S2) · v'm = 0,8 MPa · 60 m² por nivel · aligerado 0,20 m · acabado 1,0 kPa · alturas 2,70/2,50 y
2,60/2,40 m · tarrajeo 0,015 m · columnas 0,40 m² por piso.
Piso 1: X = 4,00 y 4,00 (t = 0,23) + 3,00 (t = 0,13); Y = 9,00 + 9,00. Piso 2: X = 4,00 + **3,00 no continuo**;
Y = 9,00 + 9,00. Salvo los dos primeros, todos de 0,13 m.

Peso: nivel 1 alto 547,1 / bajo 507,4; nivel 2 alto 452,8 / bajo 353,9.

| Fila | VE alto | VE bajo | ΣVm mín | ΣVm máx | Resultado |
|---|---|---|---|---|---|
| 1 X | 335,4 | 288,9 | 297,3 | 1122 | no concluyente |
| 1 Y | 335,4 | 288,9 | 312,0 | 1166 | no concluyente |
| 2 X | 207,6 | 166,9 | 69,33 | 468,1 | no concluyente |
| 2 Y | 207,6 | 166,9 | 312,0 | 1040 | alcanza |

Comprobación a mano de 2 X:
- Mín = 0,5 × 800 × 1/3 × 0,13 × 4,00 = 69,33. El muro no continuo no suma.
- Máx = 0,5 × 800 × 1 × 0,13 × 7,00 + 0,23 × 452,8 = 468,1.

## Caso 3 — dos pisos, sílico-calcárea, techo liviano → **hallazgo**

Z = 0,45 · S = 1,10 (S2) · v'm = 1,0 MPa · 50 m² por nivel · nivel 1: losa maciza 0,12 m, acabado 1,0 kPa, otros 5 kN ·
nivel 2: cubierta de 0,40 kPa sin acabado · alturas 2,60/2,40 m · tarrajeo 0,01 m · columnas 0,15 m² por piso.
Todos los muros de 0,12 m. Piso 1: X = 1,30; Y = 8,00 + 8,00. Piso 2: X = 1,25 + **2,00 no portante**; Y = 8,00 + 8,00.

Peso: nivel 1 alto 342,4 / bajo 349,0; nivel 2 alto 155,3 / bajo 89,51.

| Fila | VE alto | VE bajo | ΣVm mín | ΣVm máx | Resultado |
|---|---|---|---|---|---|
| 1 X | 205,3 | 180,9 | 18,20 | 169,1 | **hallazgo** |
| 1 Y | 205,3 | 180,9 | 224,0 | 786,5 | alcanza |
| 2 X | 97,64 | 61,33 | 17,50 | 172,2 | no concluyente |
| 2 Y | 97,64 | 61,33 | 224,0 | 707,7 | alcanza |

Comprobación a mano de 1 X:
- Mín = 0,35 × 1000 × 1/3 × 0,12 × 1,30 = 18,20.
- Máx = 0,35 × 1000 × 1 × 0,12 × 1,30 + 0,23 × (342,4 + 155,3) = 169,1, menor que 180,9.

## Qué aprueba usted al aprobar, y qué conviene mirar antes

1. **El hallazgo del caso 3 es frágil.** El margen es de 7 %. El subagente probó 13,5 kN/m³ en lugar de 18: VE bajo
   queda en unos 166, menor que 169,1, y la fila pasa a no concluyente. El Anexo 1 no tiene peso para sílico-calcárea
   (13,5 es el de unidad cocida hueca). El caso verifica la aritmética del método, no que ese edificio falle.
2. **El caso 3 usa Z = 0,45.** La Tabla 7 de la E.070 solo trae zonas 1 a 3; aplicar la Tabla 9 en zona 4 sigue abierto.
3. **El peso no es una cota demostrada:** albañilería a 18 kN/m³ y tarrajeo en ambas caras.
4. **Todos los casos usan S2**, así que no prueban TP y TL de otros suelos.
5. **No hay un caso con las cuatro filas que alcancen**, ni de `no_evaluable`. La autoprueba del código cubre el
   `no_evaluable`, pero no es independiente.
6. Aprobar los casos **no libera el método** ni lo conecta al flujo: la puerta todavía no lee este archivo.
