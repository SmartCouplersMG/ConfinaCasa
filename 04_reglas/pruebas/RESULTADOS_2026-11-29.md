# Resultado de las pruebas independientes de Sergio — 29-nov-2026

Motor: `motor/motor.py`, escrito por Claude desde las reglas (borradores), con aritmética exacta. Corredor: `motor/correr_pruebas.py` (`python -I -X utf8 motor/correr_pruebas.py`). **Las salidas esperadas de Sergio no se modificaron.**

## Actualización (misma fecha): validación de unidades agregada

Sergio aprobó agregar `unidad_inconsistente` a las dos reglas (`validacion_unidades`: t entre 0,08 y 0,30 m en PE y entre 80 y 300 mm en CO; L entre 0,10 y 30 m; unidad declarada distinta del contrato → `no_evaluable`). Implementado en el motor y corrido de nuevo:

| Modo | Coinciden |
|---|---|
| Estricto | 10 / 24 (sin cambio: bloquean los pasajes candidatos) |
| Tablas supuestas aprobadas | **22 / 24** (las dos de unidades ya coinciden, por la razón correcta) |

Comprobación extra (fuera de las pruebas de Sergio): t = 13 sin declarar unidad → `no_evaluable` por rango; 0,08 y 0,30 m pasan, 0,079 y 0,31 no; en CO 0,11 y 301 → `no_evaluable`, 80 y 300 mm pasan. Siguen abiertas las discrepancias S2-sin-Vs30 y Aa-045.

**Decisión de Sergio (29-nov): S2 sin Vs30 es normativo.** La regla queda como está (resultado normal; con estos datos, `no_cumple_requisito` con S = 1,15). La discrepancia se resuelve corrigiendo la `salida_esperada` de TC-PE-19.2b-suelo-S2-sin-Vs30, que es del autor de la prueba. **Corregida por Claude a pedido de Sergio** (`condicionado` → `no_cumple_requisito`, con nota en `calculo_a_mano`). Nueva corrida: **23 / 24** con tablas supuestas aprobadas. Solo queda Aa-045, que necesita un municipio real con Aa 0,45 y su fila aprobada.

## Actualización: pasajes de tablas aprobados

Sergio aprobó `E030-2026#Tabla4` y `NSR10-TituloE#Tabla-E.3.6-1` (evidencia en `04_reglas/pasajes/revision/`). Se comprobó por script que los valores de S y Mo del motor son los del texto de esos pasajes. **Modo estricto: 23 / 24**, igual que el modo supuesto. Única discrepancia: TC-CO-E.3.6.4-Aa-045 (necesita municipio real con Aa 0,45 y fila aprobada).

Sigue pendiente: los demás pasajes de las dos reglas (19.2b, 19.2a, 17, 3.13, Tablas N° 1, 2 y 7; E.3.6.4, E.3.6.5, A.2.3-2) están en `candidato`, y las dos reglas siguen en `borrador`. El motor de pruebas solo controla los pasajes de tablas; la app final debe cargar únicamente reglas `aprobada` (esquema §3.2).

## Actualización: caso Aa 0,45 con municipio real → 24 / 24

Sergio aprobó la fila de **Tumaco** (Nariño, 52835, Aa 0,45; evidencia `04_reglas/tablas/revision/CO_Tumaco_A4-2010_p169.png`) y autorizó cambiar en TC-CO-E.3.6.4-Aa-045 la entrada `Aa: 0.45` directa por esa ubicación (salida esperada sin cambio; nota en `calculo_a_mano`).

Resultado en **modo estricto: 24 / 24**. El caso da `condicionado` (base `no_cumple_requisito`: nivel 1 X e Y, Lmin = 38 × 44 / 110 = 15,2 m frente a 12,03 m y 12,00 m) con la advertencia "Mo = 38 extrapolado para Aa = 0.45: no es un valor de la norma".

## Actualización: todos los pasajes aprobados

Antes de aprobar, Claude verificó cada pasaje contra su página (4-gramas y chequeo de cortes al final) y corrigió tres: S4 de la Tabla N° 2 (resumen → texto literal), la referencia al A-4 (nota de Claude → A.2.2.3 literal) y el 19.2 de la Tabla N° 7 (faltaba "sin incluir sótanos"). Sergio aprobó los 10 restantes. **Los 12 pasajes de las dos reglas están aprobados**, cada uno con imagen de evidencia en `04_reglas/pasajes/revision/`. Pruebas en modo estricto: **24 / 24**.

Las reglas siguen en `borrador` hasta la aprobación final de Sergio. Pendientes en las pruebas: Q6 en los casos con cuestionario y unificar nombres de campos.

## Actualización: Q6 y nombres de campos unificados

A pedido de Sergio, Claude agregó `Q6: 'no'` en los cuatro casos con cuestionario y unificó en las pruebas de Colombia los nombres de campos con los de la regla (con notas fechadas en los encabezados de ambos archivos; salidas esperadas sin cambio). El corredor ya no tiene adaptador ni modo "supuesto".

Resultado: **24 / 24**. TC-PE-19.2b-cuestionario-todo-no ahora usa S = 1,20 (rama S3 máx.), igual que el cálculo de Sergio.

**Hueco S4-en-Z4: cerrado.** Sergio aprobó la fila de San Juan de Lurigancho (Lima, zona 4; evidencia `04_reglas/tablas/revision/PE_SanJuanDeLurigancho_AnexoII_p73.png`) y autorizó reemplazar `zona: 4` directa por esa ubicación en TC-PE-19.2b-S4-Z4 (salida esperada sin cambio). Ahora el caso da `no_evaluable` con motivo `perfil_S4_en_Z4 (requiere análisis de respuesta de sitio)`. **24 / 24, todas por la razón que cada prueba busca**; ninguna prueba trae zona ni Aa directos.

## Cierre: reglas aprobadas y puerta de liberación

Sergio aprobó **R-PE-E070-19.2b** y **R-CO-NSR10-E.3.6.4** (`revision.estado: aprobada`, `pruebas_independientes` con sus 13 y 11 casos). Se agregó `motor/puerta.py` (esquema §3.2), que exige: regla aprobada, cita completa, documento fuente verificado en el inventario, todas las evidencias como pasajes aprobados y todas las pruebas listadas pasando. Resultado: **2/2 reglas liberadas** (código 0). Comprobación de la puerta: con una regla devuelta a `borrador` la bloquea y sale con código 1.

## Actualización: controles que faltaban en el motor

El motor no implementaba 8 condiciones/bloqueos que las reglas declaran (PE: `tipologia_confirmada`, `entrada_sin_cota`, `placas_de_concreto`, `uso_mixto_otra_categoria`; CO: `tipologia_confirmada`, `alcance_titulo_E`, `entrada_sin_cota`, `muro_sin_direccion`), y la puerta no lo detectaba. Se implementaron; `motor.IMPLEMENTA` declara la cobertura y `motor/puerta.py` ahora bloquea una regla si declara algo no implementado (comprobado quitando uno: queda BLOQUEADA y lo nombra).

Las pruebas de Sergio no traían `tipologia`; Claude agregó `tipologia: mamposteria_confinada` a las 24 entradas (nota fechada en cada archivo; salidas sin cambio). Resultado: **24 / 24** y **2/2 reglas liberadas**.

Verificación de Claude (no son pruebas independientes): sin tipología → no_evaluable; adobe → no_aplica; placa de concreto → no_evaluable (Ec/Em, derivar); uso categoría B 20 % → no_evaluable y 15 % → evalúa (E.030: "supere el 15 %"); oficina (categoría C) → evalúa; muro con origen sin cota o extraído → no_evaluable; muro sin dirección → no_evaluable; CO programa de 5 viviendas o 2.000 m² → no_aplica, 4 viviendas → evalúa.

**Pendiente de Sergio:** pruebas independientes para estos 8 controles; describir los campos nuevos (`tipologia`, `origen`, `material`/`placas_de_concreto`, `usos_otros`, `viviendas_programa`, `area_construida_conjunto_m2`) en las `entradas` de las reglas aprobadas; ~~confirmar "5 o más viviendas" frente a "máximo 5"~~ **decidido por Sergio (C5): 5 o más viviendas o ≥ 2.000 m² → no_aplica**, registrado en la regla.

## Resumen (corrida inicial)

| Modo | Coinciden |
|---|---|
| Estricto (estado real de aprobaciones) | 10 / 24 |
| Suponiendo aprobadas las filas usadas de Tabla N° 4 (Z3/S1, Z3/S2, Z3/S3, Z3/S4) y Tabla E.3.6-1 (Aa 0,35) | **20 / 24** |

En modo estricto, todos los casos que llegan a calcular dan `no_evaluable`, porque los pasajes `E030-2026#Tabla4` y `NSR10-TituloE#Tabla-E.3.6-1` siguen en `candidato`. **Ojo:** los "OK" de ese modo que esperan `no_evaluable` coinciden por la razón equivocada.

## Las 4 discrepancias (modo con tablas supuestas aprobadas)

| Caso | Esperado | Motor | Causa | Quién decide |
|---|---|---|---|---|
| TC-PE-19.2b-unidad | no_evaluable | **cumple_requisito** | La regla no valida unidades: calcula con t = 13 m. **Falso "cumple"** (anti-objetivo §1) | Corregir la regla (propuesta abajo) |
| TC-CO-E.3.6.4-unidad | no_evaluable | no_cumple_requisito | Igual: calcula con t = 0,11 mm (falso hallazgo) | Corregir la regla |
| TC-PE-19.2b-suelo-S2-sin-Vs30 | condicionado | no_cumple_requisito (S = 1,15, req = 0,014375) | Mismo S (1,15) que tu cálculo. Difiere el estado: la regla trata el mayor valor del intervalo como valor normativo (nota (*)), no como supuesto | Sergio: ¿S2 sin Vs30 es condicionado o normativo? |
| TC-CO-E.3.6.4-Aa-045 | condicionado | no_evaluable | La prueba da Aa directo; la regla solo acepta Aa desde TAB-CO-A4 (fila aprobada) | Sergio: usar un municipio real con Aa 0,45 y aprobar su fila |

## Coincidencias que esconden algo

| Caso | Qué pasa |
|---|---|
| TC-PE-19.2b-cuestionario-todo-no | El estado coincide (condicionado), pero el motor usa **S = 1,30** (rama S4) y tu cálculo dice 1,20. La prueba trae Q1–Q5 y la regla tiene 6 preguntas: Q6 falta y se toma como "no sé". Con Q6 = "no" daría 1,20 |
| TC-PE-19.2b-S4-Z4 | Coincide (no_evaluable), pero porque la zona llega directa (sin ubicación), no por la combinación S4/Z4. El camino S4-en-Z4 queda sin probar: necesita un distrito de zona 4 con su fila aprobada |
| TC-CO-E.3.6.4-continuidad | Coincide gracias al adaptador: la prueba usa un solo campo `continuo_de_cimentacion_a_cubierta`, mientras la regla separa "desde la cimentación" y "hasta la cubierta". Para un muro del nivel 1, el `false` se leyó como "no llega a la cubierta" |
| TC-PE-19.2b-limite | Coincide. Con punto flotante también daría igual, pero por casualidad (ambos lados quedan en 0,012499999999999999); el motor usa fracciones exactas |

## Contrato de entrada: nombres distintos entre pruebas y reglas

| Prueba | Regla | Propuesta |
|---|---|---|
| `t_p` | `t_n` | Unificar |
| `abertura_entre_columnas` | `tiene_abertura` | Unificar |
| `continuo_de_cimentacion_a_cubierta` | `continuo_desde_cimentacion` + `continuo_hasta_cubierta` | Dos campos (C4 los necesita separados) |
| `losa_de_concreto` | `losa_concreto` | Unificar |
| `unidad_t` | (no existe) | Agregar a la regla junto con la validación de unidades |
| `zona` / `Aa` directos | Salen de las tablas decisorias | Las pruebas de ubicaciones especiales usan filas aprobadas |

## Propuesta de corrección de las reglas (pendiente de aprobación de Sergio)

Agregar a las dos reglas un bloqueo `unidad_inconsistente` que dé `no_evaluable` con un pedido de corrección:
- Si la entrada declara una unidad distinta de la del contrato (m en Perú, mm en Colombia).
- Si el valor cae fuera de un rango plausible: t entre 0,08 y 0,30 m en Perú; entre 80 y 300 mm en Colombia; L entre 0,10 y 30 m.

Los rangos son propuesta de Claude: los fija Sergio.
