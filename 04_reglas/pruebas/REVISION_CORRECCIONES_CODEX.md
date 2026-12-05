# Correcciones tras las revisiones de Codex (30-nov-2026): 7 casos APROBADOS por Sergio (30-nov)

Esperados calculados por el revisor que no ve el código; coinciden 7/7. Mientras no los apruebe, la puerta bloquea
`co_cimentacion_malla`, `pieza_geometria`, `pieza_estados` y `pieza_propuesta`, y los informes salen preliminares.

| Caso | Qué cambia | Esperado |
|---|---|---|
| TC-CH-cim-abierta | malla en U, sin ningún anillo | hallazgo, 1 falta (antes "cumple") |
| TC-CH-cim-cerrada-y-abierta | anillo cerrado más una viga en voladizo | hallazgo, 1 falta (zona abierta) |
| TC-TUB-geo-autocruzado | contorno que vuelve sobre su borde | error (antes daba un área falsa) |
| TC-TUB-geo-partes-solapadas | dos partes de losa que se pisan | error |
| TC-TUB-prop-secciones | sección propuesta, muros de 0,15 | 4 esquinas de 0,15 × 0,15 |
| TC-TUB-prop-secciones-delgado | sección propuesta, muros de 0,12 | 0,17 × 0,12 en X; 0,12 × 0,17 en Y |
| TC-TUB-est-ampliacion | "otro uso" (A4 = no) ahora deriva al ingeniero | A4 deriva; global requiere_ingeniero |

Lecturas que aprueba con ellos:
1. **Sección propuesta (su pedido):** espesor = el del muro; área ≥ 20 000 mm² (E.4.3.2); en una esquina se alarga a lo
   largo del muro X; redondeo hacia arriba a 5 mm. Con varios muros en una dirección se toma el más grueso (si son
   distintos, la columna queda más gruesa que el delgado: solo aviso, como ya decidió).
2. **Malla abierta:** cualquier zona de vigas que no cierre anillo es falta de E.2.1.4. Un voladizo legítimo de cimiento
   excéntrico (E.2.2.2) también saldría como falta: hoy no se distingue.

Corregido sin caso nuevo (solo autoprueba): la puerta ahora controla también las 2 reglas principales; un muro del
2.º piso sin apoyo ya no desaparece en Perú; el cortante 26.4 y la Tabla 9.1 salen "condicionado" (suponen regularidad
y ausencia de tabiques); sin datos del programa de viviendas, A1 es falta de dato; un chequeo con dato faltante ya no
da "cumple parcial"; las columnas de Colombia ya no se proponen para Perú ni se duplican; el verificador exige citar
las cifras textualmente y rechaza números en palabras y "apta"; viga de amarre ≥ 150 mm; el informe muestra valores y
supuestos; `correr_pruebas.py` y `chequeos_co.py` fallan con código 1 si algo no coincide; IDEA.md lista los
componentes previos.
