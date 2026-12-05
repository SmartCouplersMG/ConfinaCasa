# Plano de prueba — vivienda de 2 pisos (datos ficticios)

Creado por Claude el 29-nov-2026 a pedido de Sergio, **solo para probar la app**. Paquete de demo del esquema §10.

## Archivos

| Archivo | Qué es |
|---|---|
| `plano_prueba.png` / `.pdf` | Las dos plantas acotadas: lo que el propietario subiría |
| `muros.csv` | Tabla de muros que el propietario confirmaría (fuente única del dibujo) |
| `aberturas.csv` | Puertas, ventanas, portón y vano |
| `datos_generales.yaml` | Pisos, áreas, entrepiso, cubierta, espesor, ubicaciones (Huancayo / Villavicencio) y suelo de prueba |
| `dibujar_plano.py` | Regenera el plano: `python -I dibujar_plano.py` |

## La vivienda

Lote medianero de 6,00 × 10,00 m a ejes. Muros portantes de ladrillo macizo en soga, t = 0,13 m. Entrepiso de losa aligerada y cubierta liviana.

- **1.er piso:** cochera con portón de 2,60 m, sala-comedor, cocina con tabique de pandereta y vano de 3,00 m al patio.
- **Escalera:** recta, pegada a la medianera derecha (ancho 0,93 m). Tiene 15 contrapasos de 0,173 m (2,60 m) y 14 pasos de 0,25 m (3,50 m de recorrido). Arranca en la sala-comedor (y = 5,50) y llega al estar del 2.º piso (y = 9,00).
- **2.º piso:** el dormitorio 1 da a la fachada; el estar, con el hueco de escalera y su baranda, reparte al dormitorio 2 y al baño, ambos separados con tabiques de pandereta. Ventanas de 1,50 m (fachada) y 3,00 m (fondo).

Errores típicos que trae a propósito:
1. **Fachada con poco muro** por el portón de la cochera. El tramo de 1,00 m no cuenta en Perú (E.070 art. 17c: L < 1,20 m).
2. **Muros del 2.º piso sin continuidad**: la fachada se apoya sobre el portón, y el muro entre dormitorios no tiene muro debajo.
3. **Dirección X (fachada) débil**, frente a la dirección Y fuerte (medianeras ciegas de 10 m).

## Cálculo de referencia (Claude, NO es prueba independiente)

Hecho con las filas aprobadas (Huancayo zona 3; Villavicencio Aa 0,35 → Mo 30), suelo S1 y las decisiones P1–P5 y C1–C4. Sirve para comprobar que el plano produce el hallazgo buscado. **Las salidas esperadas las calcula Sergio a mano** en `04_reglas/pruebas/`.

**Perú (E.070 19.2b):** ZUSN/56 = 0,35 × 1,0 × 1,00 × 2 / 56 = 0,0125.

| Piso | Dir. | Muros que cuentan | ΣL·t / Ap | Resultado |
|---|---|---|---|---|
| 1 | X | fach-b, fondo-a, fondo-b (4,50 m) | 0,00975 | No cumple: faltan 0,165 m² (≈ 1,27 m de muro) |
| 1 | Y | medianeras (20,0 m) | 0,0433 | Cumple |
| 2 | X | fondo-a, fondo-b (3,00 m) | 0,0065 | No cumple: faltan 0,360 m² (≈ 2,77 m) |
| 2 | Y | medianeras (20,0 m) | 0,0433 | Cumple |

**Colombia (NSR-10 E.3.6.4):** Mo = 30, t = 130 mm, cubierta liviana (× 2/3): Ap nivel 1 = 80 m², nivel 2 = 40 m².

| Nivel | Dir. | Lmin | ΣL que cuenta | Resultado |
|---|---|---|---|---|
| 1 | X | 18,46 m | 5,50 m (incluye el tramo de 1,00 m) | No cumple: faltan 12,96 m |
| 1 | Y | 18,46 m | 20,00 m | Cumple (con poca holgura) |
| 2 | X | 9,23 m | 3,00 m | No cumple: faltan 6,23 m |
| 2 | Y | 9,23 m | 20,00 m | Cumple |

**Mensaje de la demo:** la misma casa tiene el mismo defecto en los dos países (poco muro en la dirección de la fachada y muros sin continuidad). Lo que cambia es la magnitud: el Título E pide mucho más muro que la densidad mínima de la E.070. Perú sigue diciendo "pre-chequeo, requiere ingeniero" aunque cumpliera.

## Pendientes

- Sergio confirma la lectura N = 2 también en la planta del 2.º piso (19.2b).
- Falta un bosquejo a mano alzada (foto) del mismo plano, para probar la lectura por LLM con una entrada informal.
