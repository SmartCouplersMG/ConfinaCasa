# Revisión de TC-METODOS (borrador de Claude)

Para cada caso: revisa el cálculo contra el texto de la norma y responde `aprobar <id>` o la corrección.
Los esperados los calculó un subagente que solo leyó los pasajes; `metodos.py` coincide en los 15.

## 1. TC-M-CO-E362-simetrico

- **Método:** `co_simetria_E362`
- **Entradas:** `{'rect': [0, 0, 6, 6], 'direccion': 'X', 'muros': [{'y': 0, 'L': 6}, {'y': 6, 'L': 6}]}`
- **Esperado:** `{'estado': 'cumple_requisito', 'valor': 0}`
- **Cálculo:** Σ(L·b)/ΣL = (6·0 + 6·6)/12 = 3 m; |(3 − 6/2)/6| = 0 ≤ 0,15
- **Supuestos:**
  - b al eje (decisión de Sergio)
  - Lmi = todos los muros estructurales (Acta 133)

<details><summary>NSR10-TituloE#E.3.6.6 · E.3.6.6, ecuación E.3.6-2 y Figura E.3.6-1 · aprobado</summary>

```text
E.3.6.6 — DISTRIBUCIÓN SIMÉTRICA DE MUROS — Los muros deben estar distribuidos de manera aproximadamente simétrica. Por lo tanto, debe cumplirse con la ecuación E.3.6-2, tomada en su valor absoluto: | [ Σ(Lmi b) / ΣLmi − B/2 ] / B | ≤ 0.15   (E.3.6-2) En donde: Lmi = longitud de cada muro (en m) en la dirección i . b = la distancia perpendicular (en m) desde cada muro en la dirección i, hasta un extremo del rectángulo menor que contiene el área de la cubierta o entrepiso (véase figura E.3.6-1). B = longitud del lado (en m), perpendicular a la dirección i , del rectángulo menor que contiene el área de la cubierta o entrepiso. Figura E.3.6-1 — Descripción del rectángulo menor que contiene el área de la cubierta o entrepiso
```

Fórmula: `abs((sum(Lmi[k]*b[k] for k in muros_dir_i) / sum(Lmi[k] for k in muros_dir_i) - B/2) / B) <= 0.15`

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.3.6.6-E.3.6.8_p14.png`

</details>

## 2. TC-M-CO-E362-asimetrico

- **Método:** `co_simetria_E362`
- **Entradas:** `{'rect': [0, 0, 6, 6], 'direccion': 'X', 'muros': [{'y': 0, 'L': 6}, {'y': 6, 'L': 3}]}`
- **Esperado:** `{'estado': 'hallazgo', 'valor': '1/6'}`
- **Cálculo:** Σ(L·b)/ΣL = 18/9 = 2 m; |(2 − 3)/6| = 1/6 = 0,1667 > 0,15. E.3.6.8: redistribuir muros

<details><summary>NSR10-TituloE#E.3.6.6 · E.3.6.6, ecuación E.3.6-2 y Figura E.3.6-1 · aprobado</summary>

```text
E.3.6.6 — DISTRIBUCIÓN SIMÉTRICA DE MUROS — Los muros deben estar distribuidos de manera aproximadamente simétrica. Por lo tanto, debe cumplirse con la ecuación E.3.6-2, tomada en su valor absoluto: | [ Σ(Lmi b) / ΣLmi − B/2 ] / B | ≤ 0.15   (E.3.6-2) En donde: Lmi = longitud de cada muro (en m) en la dirección i . b = la distancia perpendicular (en m) desde cada muro en la dirección i, hasta un extremo del rectángulo menor que contiene el área de la cubierta o entrepiso (véase figura E.3.6-1). B = longitud del lado (en m), perpendicular a la dirección i , del rectángulo menor que contiene el área de la cubierta o entrepiso. Figura E.3.6-1 — Descripción del rectángulo menor que contiene el área de la cubierta o entrepiso
```

Fórmula: `abs((sum(Lmi[k]*b[k] for k in muros_dir_i) / sum(Lmi[k] for k in muros_dir_i) - B/2) / B) <= 0.15`

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.3.6.6-E.3.6.8_p14.png`

</details>

## 3. TC-M-CO-E363-un-plano

- **Método:** `co_mismo_plano_E363`
- **Entradas:** `{'direccion': 'X', 'muros': [{'y': 0, 'L': 4}, {'y': 6, 'L': 2}]}`
- **Esperado:** `{'estado': 'hallazgo', 'valor': '2/3'}`
- **Cálculo:** ΣL = 6 m; plano y = 0 suma 4 m > 6/2 = 3 m (4/6 = 2/3 > 1/2)
- **Dudas:**
  - 'longitudes similares' (1.ª frase de E.3.6.3) no tiene tolerancia: solo se evalúa la regla de la mitad
  - tolerancia para considerar dos muros casi alineados en el mismo plano (el método usa 0,05 m)

<details><summary>NSR10-TituloE#E.3.6.3 · E.3.6.3 · aprobado</summary>

```text
E.3.6.3 — CANTIDAD DE MUROS EN CADA DIRECCIÓN — Para proveer un reparto uniforme de la responsabilidad de resistir las fuerzas sísmicas en el rango inelástico, los muros confinados que se dispongan en cada una de las direcciones principales deben tener longitudes similares. Las longitudes de aquellos muros confinados que estén en un mismo plano vertical, no deben sumar más de la mitad de la longitud total de muros confinados en esa dirección.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.3.6.4-E.3.6.5_p13.png`

</details>

## 4. TC-M-CO-E433-columnas

- **Método:** `co_separacion_columnas_E433`
- **Entradas:** `{'s': 3.0, 't': 0.11, 'h': 2.4}`
- **Esperado:** `{'estado': 'cumple_requisito', 'limite': 3.6}`
- **Cálculo:** min(35·0,11 = 3,85; 1,5·2,40 = 3,60; 4,00) = 3,60 m; s = 3,00 ≤ 3,60
- **Supuestos:**
  - t = espesor efectivo
  - h = distancia vertical entre elementos horizontales de confinamiento

<details><summary>NSR10-TituloE#E.4.3.2-E.4.3.4 · E.4.3.2, E.4.3.3 y E.4.3.4 · aprobado</summary>

```text
E.4.3.2 — DIMENSIONES — La sección transversal de las columnas de amarre debe tener un área no inferior a 20 000 mm² (200 cm²), con espesor igual al del muro que confina. E.4.3.3 — UBICACIÓN — Deben colocarse columnas de amarre en los extremos de los muros estructurales seleccionados, en las intersecciones con otros muros estructurales y en lugares intermedios a distancias no mayores de 35 veces el espesor efectivo del muro, 1.5 veces la distancia vertical entre elementos horizontales de confinamiento ó 4 m. E.4.3.4 - REFUERZO MÍNIMO - El refuerzo mínimo de la columna de confinamiento debe ser el siguiente: (a) Refuerzo longitudinal — No debe ser menor de 4 barras N° 3 (3/8") ó 10M (10 mm) ó 3 barras N° 4 (1/2") ó 12M (12 mm). (b) Refuerzo transversal — Debe utilizarse refuerzo transversal consistente en estribos cerrados mínimo de diámetro N° 2 (1/4") ó 6M (6 mm), espaciados a 200 mm. Los primeros seis estribos se deben espaciar a 100 mm en las zonas adyacentes a los elementos horizontales de amarre.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.4.1-E.4.4.2_p15.png`

</details>

## 5. TC-M-CO-E1341-continuidad

- **Método:** `co_continuidad_E13411`
- **Entradas:** `{'L1': 4.0, 'L2': 1.9}`
- **Esperado:** `{'estado': 'hallazgo'}`
- **Cálculo:** L2 ≥ L1/2 = 2,0 m; 1,9 < 2,0: el muro no cuenta como estructural en el 2.º nivel
- **Dudas:**
  - ¿la app lo reporta como 'muro no estructural' (y recalcula E.3.6 del 2.º nivel sin él) o como incumplimiento?

<details><summary>NSR10-TituloE#E.1.3.4.1.1 · E.1.3.4.1 y E.1.3.4.1.1 · aprobado</summary>

```text
E.1.3.4.1 — General — Tanto la efectividad de los amarres en los diafragmas como el trabajo en conjunto de muros dependen de la continuidad vertical de los muros estructurales y de la regularidad de la estructura, tanto en planta como en altura. Por esta razón se debe tener en cuenta: E.1.3.4.1.1 — La continuidad vertical — Para considerar un muro como muro estructural, éste debe estar anclado a la cimentación. Cada muro estructural debe ser continuo entre la cimentación y el diafragma inmediatamente superior, sea el entrepiso o la cubierta. En casas de dos pisos, los muros estructurales que continúen a través del entrepiso deben, a su vez, ser continuos hasta la cubierta para poder considerarse estructurales en el segundo nivel, siempre y cuando no se reduzca su longitud en más de la mitad de la longitud que posee en el primer nivel y siempre y cuando se cumpla en cada nivel con los requerimientos de E.3.6 o E.7.8, según los muros sean construidos en mampostería confinada o en bahareque encementado, respectivamente. Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales. Si un muro anclado a la cimentación continúa a través del entrepiso y es continuo hasta la cubierta, siendo su longitud mayor en el segundo piso que en el primero, será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.1.3.1-E.1.3.4.1.3_p04.png`

</details>

## 6. TC-M-CO-E1341-termina-entrepiso

- **Método:** `co_continuidad_E13411`
- **Entradas:** `{'L1': 4.0, 'L2': 0}`
- **Esperado:** `{'estado': 'cumple_requisito', 'valor': 0}`
- **Cálculo:** muro solo del 1.er piso: cuenta en el 1.er nivel; aporta 0 m al 2.º

<details><summary>NSR10-TituloE#E.1.3.4.1.1 · E.1.3.4.1 y E.1.3.4.1.1 · aprobado</summary>

```text
E.1.3.4.1 — General — Tanto la efectividad de los amarres en los diafragmas como el trabajo en conjunto de muros dependen de la continuidad vertical de los muros estructurales y de la regularidad de la estructura, tanto en planta como en altura. Por esta razón se debe tener en cuenta: E.1.3.4.1.1 — La continuidad vertical — Para considerar un muro como muro estructural, éste debe estar anclado a la cimentación. Cada muro estructural debe ser continuo entre la cimentación y el diafragma inmediatamente superior, sea el entrepiso o la cubierta. En casas de dos pisos, los muros estructurales que continúen a través del entrepiso deben, a su vez, ser continuos hasta la cubierta para poder considerarse estructurales en el segundo nivel, siempre y cuando no se reduzca su longitud en más de la mitad de la longitud que posee en el primer nivel y siempre y cuando se cumpla en cada nivel con los requerimientos de E.3.6 o E.7.8, según los muros sean construidos en mampostería confinada o en bahareque encementado, respectivamente. Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales. Si un muro anclado a la cimentación continúa a través del entrepiso y es continuo hasta la cubierta, siendo su longitud mayor en el segundo piso que en el primero, será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.1.3.1-E.1.3.4.1.3_p04.png`

</details>

## 7. TC-M-CO-E1341-sin-muro-debajo

- **Método:** `co_continuidad_E13411`
- **Entradas:** `{'L1': 0, 'L2': 3.0}`
- **Esperado:** `{'estado': 'hallazgo', 'valor': 0}`
- **Cálculo:** 'Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales'

<details><summary>NSR10-TituloE#E.1.3.4.1.1 · E.1.3.4.1 y E.1.3.4.1.1 · aprobado</summary>

```text
E.1.3.4.1 — General — Tanto la efectividad de los amarres en los diafragmas como el trabajo en conjunto de muros dependen de la continuidad vertical de los muros estructurales y de la regularidad de la estructura, tanto en planta como en altura. Por esta razón se debe tener en cuenta: E.1.3.4.1.1 — La continuidad vertical — Para considerar un muro como muro estructural, éste debe estar anclado a la cimentación. Cada muro estructural debe ser continuo entre la cimentación y el diafragma inmediatamente superior, sea el entrepiso o la cubierta. En casas de dos pisos, los muros estructurales que continúen a través del entrepiso deben, a su vez, ser continuos hasta la cubierta para poder considerarse estructurales en el segundo nivel, siempre y cuando no se reduzca su longitud en más de la mitad de la longitud que posee en el primer nivel y siempre y cuando se cumpla en cada nivel con los requerimientos de E.3.6 o E.7.8, según los muros sean construidos en mampostería confinada o en bahareque encementado, respectivamente. Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales. Si un muro anclado a la cimentación continúa a través del entrepiso y es continuo hasta la cubierta, siendo su longitud mayor en el segundo piso que en el primero, será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.1.3.1-E.1.3.4.1.3_p04.png`

</details>

## 8. TC-M-CO-E1341-no-llega-cubierta

- **Método:** `co_continuidad_E13411`
- **Entradas:** `{'L1': 4.0, 'L2': 4.0, 'llega_a_cubierta': False}`
- **Esperado:** `{'estado': 'hallazgo', 'valor': 0}`
- **Cálculo:** debe ser continuo hasta la cubierta para considerarse estructural en el 2.º nivel

<details><summary>NSR10-TituloE#E.1.3.4.1.1 · E.1.3.4.1 y E.1.3.4.1.1 · aprobado</summary>

```text
E.1.3.4.1 — General — Tanto la efectividad de los amarres en los diafragmas como el trabajo en conjunto de muros dependen de la continuidad vertical de los muros estructurales y de la regularidad de la estructura, tanto en planta como en altura. Por esta razón se debe tener en cuenta: E.1.3.4.1.1 — La continuidad vertical — Para considerar un muro como muro estructural, éste debe estar anclado a la cimentación. Cada muro estructural debe ser continuo entre la cimentación y el diafragma inmediatamente superior, sea el entrepiso o la cubierta. En casas de dos pisos, los muros estructurales que continúen a través del entrepiso deben, a su vez, ser continuos hasta la cubierta para poder considerarse estructurales en el segundo nivel, siempre y cuando no se reduzca su longitud en más de la mitad de la longitud que posee en el primer nivel y siempre y cuando se cumpla en cada nivel con los requerimientos de E.3.6 o E.7.8, según los muros sean construidos en mampostería confinada o en bahareque encementado, respectivamente. Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales. Si un muro anclado a la cimentación continúa a través del entrepiso y es continuo hasta la cubierta, siendo su longitud mayor en el segundo piso que en el primero, será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.1.3.1-E.1.3.4.1.3_p04.png`

</details>

## 9. TC-M-CO-E1341-mas-largo-arriba

- **Método:** `co_continuidad_E13411`
- **Entradas:** `{'L1': 3.0, 'L2': 4.5}`
- **Esperado:** `{'estado': 'cumple_requisito', 'valor': 3.0}`
- **Cálculo:** L2 > L1: 'será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso' = 3,0 m

<details><summary>NSR10-TituloE#E.1.3.4.1.1 · E.1.3.4.1 y E.1.3.4.1.1 · aprobado</summary>

```text
E.1.3.4.1 — General — Tanto la efectividad de los amarres en los diafragmas como el trabajo en conjunto de muros dependen de la continuidad vertical de los muros estructurales y de la regularidad de la estructura, tanto en planta como en altura. Por esta razón se debe tener en cuenta: E.1.3.4.1.1 — La continuidad vertical — Para considerar un muro como muro estructural, éste debe estar anclado a la cimentación. Cada muro estructural debe ser continuo entre la cimentación y el diafragma inmediatamente superior, sea el entrepiso o la cubierta. En casas de dos pisos, los muros estructurales que continúen a través del entrepiso deben, a su vez, ser continuos hasta la cubierta para poder considerarse estructurales en el segundo nivel, siempre y cuando no se reduzca su longitud en más de la mitad de la longitud que posee en el primer nivel y siempre y cuando se cumpla en cada nivel con los requerimientos de E.3.6 o E.7.8, según los muros sean construidos en mampostería confinada o en bahareque encementado, respectivamente. Muros del segundo piso que no tengan continuidad hasta la cimentación no podrán considerarse como muros estructurales. Si un muro anclado a la cimentación continúa a través del entrepiso y es continuo hasta la cubierta, siendo su longitud mayor en el segundo piso que en el primero, será considerado como muro estructural del segundo piso, sólo en la longitud que tiene en el primer piso.
```

Evidencia: `04_reglas/pasajes/revision/NSR10-TituloE_E.1.3.1-E.1.3.4.1.3_p04.png`

</details>

## 10. TC-M-PE-191a-espesor

- **Método:** `pe_espesor_191a`
- **Entradas:** `{'t': 0.13, 'h': 2.4, 'zona': 3}`
- **Esperado:** `{'estado': 'cumple_requisito', 'limite': 0.12}`
- **Cálculo:** zona 3: t ≥ h/20 = 2,40/20 = 0,12 m; 0,13 ≥ 0,12

<details><summary>E070-2006#19.1a · 19.1 a) · aprobado</summary>

```text
a) Espesor Efectivo "t". El espesor efectivo (ver Artículo 3 (3.13)) mínimo será: t ≥ h/20  Para las Zonas Sísmicas 2 y 3  (19.1a) t ≥ h/25  Para la Zona Sísmica 1 Donde "h" es la altura libre entre los elementos de arriostre horizontales o la altura efectiva de pandeo (ver Artículo 3 (3.6)).
```

Evidencia: `04_reglas/pasajes/revision/E070-2006_19.1_p32.png`

</details>

## 11. TC-M-PE-201b-columnas

- **Método:** `pe_separacion_columnas_201b`
- **Entradas:** `{'s': 5.2, 'h_entre_horizontales': 2.6}`
- **Esperado:** `{'estado': 'hallazgo', 'limite': 5.0}`
- **Cálculo:** min(2·2,6 = 5,2; 5,0) = 5,0 m; s = 5,2 > 5,0

<details><summary>E070-2006#20.1 · 20.1 · aprobado</summary>

```text
20.1 Se considerará como muro portante confinado, aquél que cumpla las siguientes condiciones: a) Que quede enmarcado en sus cuatro lados por elementos de concreto armado verticales (columnas) y horizontales (vigas soleras), aceptándose la cimentación de concreto como elemento de confinamiento horizontal para el caso de los muros ubicados en el primer piso. b) Que la distancia máxima centro a centro entre las columnas de confinamiento sea dos veces la distancia entre los elementos horizontales de refuerzo y no mayor que 5 m. De cumplirse esta condición, así como de emplearse el espesor mínimo especificado en el Artículo 19.1.a, la albañilería no necesitará ser diseñada ante acciones sísmicas ortogonales a su plano, excepto cuando exista excentricidad de la carga vertical (ver el Capítulo 10). c) Que se utilice unidades de acuerdo a lo especificado en el Artículo 5 (5.3). d) Que todos los empalmes y anclajes de la armadura desarrollen plena capacidad a la tracción. Ver NTE E.060 Concreto Armado y Artículo 11 (11.5). e) Que los elementos de confinamiento funcionen integralmente con la albañilería. Ver Artículo 11 (11.2 y 11.7). f) Que se utilice en los elementos de confinamiento, concreto con f'c ≥ 17,15 MPa (175 kg/cm2).
```

Evidencia: `04_reglas/pasajes/revision/E070-2006_20.1_p34.png; 04_reglas/pasajes/revision/E070-2006_19.2a-19.2b_p33.png`

</details>

## 12. TC-M-PE-191b-axial

- **Método:** `pe_esfuerzo_axial_191b`
- **Entradas:** `{'Pm_MN': 0.15, 'L': 3.0, 't': 0.13, 'h': 2.4, 'fm_MPa': 6.4}`
- **Esperado:** `{'estado': 'cumple_requisito', 'valor': '5/13', 'limite': 0.9239}`
- **Cálculo:** σm = 0,15/(3,0·0,13) = 0,3846 MPa; 0,2·6,4·[1 − (2,40/4,55)²] = 0,9239 < 0,15·6,4 = 0,96; 0,3846 ≤ 0,9239

<details><summary>E070-2006#19.1b · 19.1 b) · aprobado</summary>

```text
b) Esfuerzo Axial Máximo. El esfuerzo axial máximo (σm) producido por la carga de gravedad máxima de servicio (Pm), incluyendo el 100% de sobrecarga, será inferior a: σm = Pm/(L·t) ≤ 0,2 f'm [1 − (h/(35 t))²] ≤ 0,15 f'm   (19.1b) Donde "L" es la longitud total del muro (incluyendo el peralte de las columnas para el caso de los muros confinados). De no cumplirse esta expresión habrá que mejorar la calidad de la albañilería (f'm), aumentar el espesor del muro, transformarlo en concreto armado, o ver la manera de reducir la magnitud de la carga axial "Pm" (*). (*) La carga axial actuante en un muro puede reducirse, por ejemplo, utilizando losas de techo macizas o aligeradas armadas en dos direcciones.
```

Fórmula: `sigma_m = Pm / (L * t);  cumple = sigma_m <= min(0.2 * fm * (1 - (h / (35 * t))**2), 0.15 * fm)`

Evidencia: `04_reglas/pasajes/revision/E070-2006_19.1_p32.png`

</details>

## 13. TC-M-PE-263-Vm

- **Método:** `pe_vm_263`
- **Entradas:** `{'vm_MPa': 0.8, 'alpha': '1/3', 'L': 3.0, 't': 0.13, 'Pg_MN': 0.1, 'unidad': 'arcilla'}`
- **Esperado:** `{'Vm_MN': '3/40'}`
- **Cálculo:** 0,5·0,8·(1/3)·0,13·3,0 + 0,23·0,10 = 0,052 + 0,023 = 0,075 MN; tope 13.8: 0,319·√6,4 = 0,807 ≥ 0,8, no controla

<details><summary>E070-2006#26.3 · 26.3 a) · aprobado</summary>

```text
26.3 Resistencia al Agrietamiento Diagonal a) La resistencia al corte (Vm) de los muros de albañilería se calculará en cada entrepiso mediante las siguientes expresiones: Unidades de Arcilla y de Concreto: Vm = 0,5 v'm · α · t · L + 0,23 Pg Unidades Sílico-calcáreas: Vm = 0,35 v'm · α · t · L + 0,23 Pg donde: v'm = resistencia característica a corte de la albañilería (ver Artículos 13 (13.8 y 13.9)). Pg = carga gravitacional de servicio, con sobrecarga reducida (NTE E.030 Diseño Sismorresistente) t = espesor efectivo del muro (ver Artículo 3 (3.13)) L = longitud total del muro (incluyendo a las columnas en el caso de muros confinados) α = factor de reducción de resistencia al corte por efectos de esbeltez, calculado como: 1/3 ≤ α = Ve·L/Me ≤ 1   (26.3) donde: "Ve" es la fuerza cortante del muro obtenida del análisis elástico; y, "Me" es el momento flector del muro obtenido del análisis elástico.
```

Fórmula: `alpha = min(max(Ve * L / Me, 1/3), 1);  Vm = (0.5 if unidad in ('arcilla', 'concreto') else 0.35) * vm * alpha * t * L + 0.23 * Pg`

Evidencia: `04_reglas/pasajes/revision/E070-2006_26.2-26.4_p39.png`

</details>

<details><summary>E070-2006#13.8-13.9-Tabla9 · 13.8, 13.9 y Tabla 9 · aprobado</summary>

```text
13.8 El valor de v'm para diseño no será mayor de 0,319 √f'm MPa (√f'm kg/cm²) 13.9 En el caso de no realizarse ensayos de prismas, podrá emplearse los valores mostrados en la Tabla 9, correspondientes a pilas y muretes construidos con mortero 1:4 (cuando la unidad es de arcilla) y 1: ½ : 4 (cuando la materia prima es sílice-cal o concreto), para otras unidades u otro tipo de mortero se tendrá que realizar los ensayos respectivos. TABLA 9 (**) RESISTENCIAS CARACTERÍSTICAS DE LA ALBAÑILERÍA Mpa (kg/cm²) (materia prima | denominación | unidad f'b | pilas f'm | muretes v'm): Arcilla | King Kong Artesanal | 5,4 (55) | 3,4 (35) | 0,5 (5,1). Arcilla | King Kong Industrial | 14,2 (145) | 6,4 (65) | 0,8 (8,1). Arcilla | Rejilla Industrial | 21,1 (215) | 8,3 (85) | 0,9 (9,2). Sílice-cal | King Kong Normal | 15,7 (160) | 10,8 (110) | 1,0 (9,7). Sílice-cal | Dédalo | 14,2 (145) | 9,3 (95) | 1,0 (9,7). Sílice-cal | Estándar y mecano (*) | 14,2 (145) | 10,8 (110) | 0,9 (9,2). Concreto | Bloque Tipo P (*) | 4,9 (50) | 7,3 (74) | 0,8 (8,6). Concreto | Bloque Tipo P (*) | 6,4 (65) | 8,3 (85) | 0,9 (9,2). Concreto | Bloque Tipo P (*) | 7,4 (75) | 9,3 (95) | 1,0 (9,7). Concreto | Bloque Tipo P (*) | 8,3 (85) | 11,8 (120) | 1,1 (10,9). (*) Utilizados para la construcción de Muros Armados. (**) El valor f'b se proporciona sobre área bruta en unidades vacías (sin grout), mientras que las celdas de las pilas y muretes están totalmente rellenas con grout de f'c = 13,72 MPa (140 kg/cm²). El valor f'm ha sido obtenido contemplando los coeficientes de corrección por esbeltez del prisma que aparece en la Tabla 10.
```

Fórmula: `vm_diseno = min(vm_tabla, 0.319 * fm_MPa**0.5)  # MPa;  en kg/cm2: min(vm_tabla, fm_kgcm2**0.5)`

Evidencia: `04_reglas/pasajes/revision/E070-2006_13.1-13.9_p26.png`

</details>

## 14. TC-M-PE-271-refuerzo

- **Método:** `pe_refuerzo_horizontal_271`
- **Entradas:** `{'Vu': 0.12, 'Vm': 0.17, 'sigma_m_MPa': 0.4, 'fm_MPa': 6.4, 'pisos': 2}`
- **Esperado:** `{'estado': 'hallazgo'}`
- **Cálculo:** Vu < Vm; σm = 0,40 ≥ 0,05·6,4 = 0,32 → 27.1 a) exige refuerzo horizontal continuo (ρ ≥ 0,001); 2 pisos: 27.1 b) no aplica
- **Dudas:**
  - 'hallazgo' aquí significa 'requiere refuerzo horizontal', no un incumplimiento: ¿estado propio?

<details><summary>E070-2006#27.1 · 27.1 · aprobado</summary>

```text
27.1 Verificación de la necesidad de colocar refuerzo horizontal en los muros a) Todo muro confinado cuyo cortante bajo sismo severo sea mayor o igual a su resistencia al corte (Vu ≥ Vm), o que tenga un esfuerzo a compresión axial producido por la carga gravitacional considerando toda la sobrecarga, σm = Pm / (L.t), mayor o igual que 0,05 f'm, deberá llevar refuerzo horizontal continuo anclado a las columnas de confinamiento. b) En los edificios de más de tres pisos, todos los muros portantes del primer nivel serán reforzados horizontalmente. c) La cuantía del acero de refuerzo horizontal será: ρ = As / (s.t) ≥ 0,001. Las varillas de refuerzo penetrarán en las columnas de confinamiento por lo menos 12,5 cm y terminarán con gancho a 90° vertical de 10 cm de longitud.
```

Evidencia: `04_reglas/pasajes/revision/E070-2006_27.1_p41.png`

</details>

## 15. TC-M-PE-E030-basal

- **Método:** `pe_cortante_basal_E030`
- **Entradas:** `{'Z': 0.35, 'S': 1.15, 'suelo': 'S2', 'P_MN': 1.0, 'hn': 5.4}`
- **Esperado:** `{'T': 0.09, 'C': 2.5, 'R': 3, 'V_MN': '161/480'}`
- **Cálculo:** T = 5,4/60 = 0,09 s < TP = 0,6 → C = 2,5; R = 3·1·1; C/R = 0,833 ≥ 0,11; V = 0,35·1·2,5·1,15/3·1,0 = 0,3354 MN
- **Supuestos:**
  - U = 1 (vivienda, categoría C)
  - estructura regular: Ia = Ip = 1
- **Dudas:**
  - con irregularidades: R = 3·Ia·Ip (E.030-2026) o R = 3 fijo (E.070 22 a)?

<details><summary>E030-2026#34 · 34.1 y 34.2 · aprobado</summary>

```text
34.1. La fuerza cortante total en la base de la estructura, correspondiente a la dirección considerada, se determina por la siguiente expresión: V = (Z · U · C · S / R) · P Cuando el periodo fundamental de la estructura sea menor que TP, se debe usar un valor de C igual a 2,5. 34.2. El valor de C/R debe cumplir con: C/R ≥ 0,11
```

Fórmula: `C_R = max(C / R, 0.11);  V = Z * U * C_R * S * P`

Evidencia: `04_reglas/pasajes/revision/E030-2026_31-34_p22.png`

</details>

<details><summary>E030-2026#36.1-36.3 · 36.1 y 36.3 · aprobado</summary>

```text
36.1. El período fundamental de vibración para cada dirección se estima con la siguiente expresión: T = hn / CT Donde: CT = 35 Para edificios cuyos elementos resistentes en la dirección considerada sean únicamente: a) Pórticos de concreto armado sin muros de corte. b) Pórticos dúctiles de acero con uniones resistentes a momentos, sin arriostramiento. CT = 45 Para edificios cuyos elementos resistentes en la dirección considerada sean: a) Pórticos de concreto armado con muros en las cajas de ascensores y escaleras. b) Pórticos de acero arriostrados. CT = 60 Para edificios de albañilería y para todos los edificios de concreto armado duales, de muros estructurales, y muros de ductilidad limitada. [36.2: expresión alternativa con desplazamientos, no transcrita.] 36.3. Cuando el análisis no considere la rigidez de los elementos no estructurales que no se aíslen debidamente de la estructura, el período fundamental T se toma como 0,85 del valor obtenido con la fórmula precedente.
```

Fórmula: `T = hn / 60  # albañilería, hn en m, T en s`

Evidencia: `04_reglas/pasajes/revision/E030-2026_34-36_p23.png`

</details>

<details><summary>E030-2026#17-Tabla5 · 17, Tabla N° 5 y nota (*) · aprobado</summary>

```text
Tabla N° 5 Períodos "TP" y "TL" (columnas S0 | S1 | S2(*) | S3(*) | S4): TP (s): 0,3 | 0,4 | 0,4 – 0,6 | 0,6 – 0,9 | 1,2. TL (s): 3,0 | 2,5 | 2,5 – 2,0 | 2,0 – 1,6 | 1,6. (*) Los valores de S, TP y TL deben definirse interpolando linealmente entre los extremos del intervalo en función de las velocidades de ondas de corte, señaladas en la Tabla N° 3 de la presente Norma Técnica. En caso no se disponga información relativa a la velocidad de ondas de corte (Vs30), se debe considerar el mayor valor del intervalo para el factor "S", TP = 0,6 s y TL = 2,0 s para suelos S2 y TP = 0,9 s y TL = 1,60 s para suelos S3.
```

Evidencia: `04_reglas/pasajes/revision/E030-2026_17-18_p13.png`

</details>

<details><summary>E030-2026#18-Tabla6 · 18.1, Tabla N° 6, 18.2 y 18.3 · aprobado</summary>

```text
18.1. De acuerdo a las características de sitio, se determina el factor de amplificación sísmica (C) conforme la siguiente tabla: Tabla N° 6 Determinación del factor de amplificación sísmica (C): T < 0,2 TP: C = 1 + 7,5 · (T/TP). 0,2 TP ≤ T ≤ TP: C = 2,5. TP < T < TL: C = 2,5 · (TP/T). T > TL: C = 2,5 · (TP · TL / T²). 18.2. Este coeficiente "C" se interpreta como el factor de amplificación de la aceleración estructural respecto de la aceleración en el suelo. 18.3. Para determinar la fuerza cortante basal del análisis estático, establecido por el artículo 34 de la presente Norma Técnica, se debe usar un valor de C igual a 2,5 en todo el rango de 0 ≤ T ≤ TP.
```

Fórmula: `C = 2.5 if T <= TP else (2.5 * TP / T if T < TL else 2.5 * TP * TL / T**2)  # estático (18.3); el tramo 1 + 7.5*T/TP solo aplica al espectro`

Evidencia: `04_reglas/pasajes/revision/E030-2026_17-18_p13.png`

</details>

<details><summary>E030-2026#22-Tabla10 · 22.1, Tabla N° 10 (fila albañilería) y 22.2 · aprobado</summary>

```text
22.1. Los sistemas estructurales se clasifican según los materiales usados y el sistema de estructuración sismorresistente en cada dirección de análisis, tal como se indica en la siguiente tabla: Tabla N° 10 Sistemas estructurales y R0 [...] Concreto Armado: [...] De muros estructurales: 6. Muros de ductilidad limitada: 3.5. Albañilería Armada o Confinada: 3. [...] (*) Estos coeficientes se aplican únicamente a estructuras en las que los elementos verticales y horizontales permitan la disipación de la energía manteniendo la estabilidad de la estructura. 22.2. Cuando en la dirección de análisis, la edificación presente más de un sistema estructural, se toma el menor coeficiente R0 que corresponda.
```

Evidencia: `04_reglas/pasajes/revision/E030-2026_22-24_p17.png`

</details>

## 16. TC-M-PE-E020-cargas

- **Método:** `pe_cargas_muro`
- **Entradas:** `{'L': 3.0, 't': 0.13, 'h': 2.4, 'unidad': 'solida', 'niveles': [{'At': 6, 'losa': '0.20'}, {'At': 6, 'losa': '0.20', 'techo': True}]}`
- **Esperado:** `{'CM_kN': 69.696, 'CV_kN': 18, 'Pm_kN': 87.696, 'Pg_kN': 74.196}`
- **Cálculo:** muro 18·3,0·0,13·2,40 = 16,848 kN × 2 pisos; aligerado 3,0 kPa·6 m² × 2 = 36 → CM = 69,696; CV = 2·6 + 1·6 = 18; Pm = CM + CV; Pg = CM + 0,25 CV
- **Supuestos:**
  - base del 1.er piso con el muro de los 2 pisos
  - sin tarrajeo, piso terminado ni tabiques
  - techo plano no usado como terraza (1,0 kPa)
  - sin reducción de carga viva (19.1b pide el 100 %)
  - columnas como albañilería sólida
- **Dudas:**
  - cada supuesto cambia el resultado (p. ej. solo el muro del 1.er piso: Pm = 70,848 kN; azotea terraza: 2,0 kPa)

<details><summary>E020-2006#Anexo1 · Anexo 1 Pesos unitarios (filas para vivienda de albañilería) y losas aligeradas en una dirección · aprobado</summary>

```text
ANEXO 1 PESOS UNITARIOS. MATERIALES | PESO kN/m³ (Kg/m3): Albañilería de: Adobe | 16,0 (1600); Unidades de albañilería cocida sólidas | 18,0 (1800); Unidades de albañilería cocida huecas | 13,5 (1350). Concreto Simple de: Cascote de ladrillo | 18,0 (1800); Grava | 23,0 (2300); Pómez | 16,0 (1600). Concreto Armado | Añadir 1,0 (100) al peso del concreto simple. Enlucido o Revoque de: Mortero de cemento | 20,0 (2000); Mortero de cal y cemento | 18,5 (1850); Mortero de cal | 17,0 (1700); Yeso | 10,0 (1000). Materiales amontonados: Tierra seca | 16,0 (1600); Tierra saturada | 18,0 (1800). Otros: Concreto asfáltico | 24,0 (2400); Ladrillo pastelero | 16,0 (1600); Locetas | 24,0 (2400); Teja artesanal | 16,0 (1600); Teja industrial | 18,0 (1800); Vidrios | 25,0 (2500). Losas aligeradas armadas en una sola dirección de Concreto Armado. Con vigueta 0,10 m de ancho y 0,40 m entre ejes. Espesor del aligerado (m) | Espesor de losa superior en metros | Peso propio kPa (kgf/m²): 0,17 | 0,05 | 2,8 (280); 0,20 | 0,05 | 3,0 (300); 0,25 | 0,05 | 3,5 (350); 0,30 | 0,05 | 4,2 (420).
```

Fórmula: `gamma_CA = gamma_CS + 1.0  # kN/m³ (o + 100 kgf/m³);  w_aligerado = {0.17: 2.8, 0.20: 3.0, 0.25: 3.5, 0.30: 4.2}[h]  # kPa`

Evidencia: `04_reglas/pasajes/revision/E020-2006_Anexo1_p17.png`

</details>

<details><summary>E020-2006#6.1-6.4-Tabla1 · 6.1 (con fila Viviendas de la Tabla 1 y su nota), 6.3 y 6.4 · aprobado</summary>

```text
Artículo 6.- CARGA VIVA DEL PISO 6.1 Carga Viva Mínima Repartida. Se usará como mínimo los valores que se establecen en la Tabla 1 para los diferentes tipos de ocupación o uso, valores que incluyen un margen para condiciones ordinarias de impacto. Su conformidad se verificará de acuerdo a las disposiciones en Artículo 6 (6.4). a) Cuando la ocupación o uso de un espacio no sea conforme con ninguno de los que figuran en la Tabla 1, el proyectista determinará la carga viva justificándola ante las autoridades competentes. b) Las cargas vivas de diseño deberán estar claramente indicadas en los planos del proyecto. TABLA 1 CARGAS VIVAS MÍNIMAS REPARTIDAS. OCUPACIÓN O USO | CARGAS REPARTIDAS kPa (Kgf/m2): [...] Baños | Igual a la carga principal del resto del área, sin que sea necesario que exceda de 3,0 (300). [...] Garajes: Para parqueo exclusivo de vehículos de pasajeros, con altura de entrada menor que 2,40 m | 2,5 (250). [...] Viviendas | 2,0 (200); Corredores y escaleras | 2,0 (200). (*) Estas cargas no incluyen la posible tabiquería móvil 6.3 Tabiquería Móvil. El piso de los tabiques móviles se incluirá como carga viva equivalente uniformemente repartida por metro cuadrado, con un mínimo de 0,50 kPa (50 Kgf/m²), para divisiones livianas móviles de media altura y de 1,0 kPa (100 kgf/m²) para divisiones móviles de altura completa. Cuando en el diseño se contemple tabiquerías móviles, deberá colocarse una nota al respecto, tanto en los planos de arquitectura como en los de estructuras. 6.4 Conformidad. Para determinar si la magnitud de la carga viva real es conforme con la carga viva mínima repartida, se hará una aproximación de la carga viva repartida real promediando la carga total que en efecto se aplica sobre una región rectangular representativa de 15 m² que no tenga ningún lado menor que 3,00 m.
```

Fórmula: `L_piso = 2.0  # kPa, Viviendas y sus corredores y escaleras;  L_baño = L_resto  # sin necesidad de exceder 3.0 kPa;  L_cochera = 2.5  # kPa, si la entrada mide < 2.40 m`

Evidencia: `04_reglas/pasajes/revision/E020-2006_6.1-Tabla1_p02.png`

</details>

<details><summary>E020-2006#7 · 7 y 7.1 a)-g) · aprobado</summary>

```text
Artículo 7.- CARGA VIVA DEL TECHO. Se diseñarán los techos y las marquesinas tomando en cuenta las cargas vivas, las de sismo, viento y otras prescritas a continuación. 7.1 Carga Viva.- Las cargas vivas mínimas serán las siguientes: a) Para los techos con una inclinación hasta de 3° con respecto a al horizontal, 1,0 kPa (100 kgf/m²). b) Para techos con inclinación mayor de 3°, con respecto a la horizontal 1,0 kPa (100 kgf/m²) reducida en 0,05 kPa (5 kgf/m²), por cada grado de pendiente por encima de 3°, hasta un mínimo de 0,50 kPa (59 kgf/m²). c) Para techos curvos, 0,50 kPa (50 kgf/m²). d) Para techos con coberturas livianas de planchas onduladas o plegadas, calaminas, fibrocemento, material plástico, etc., cualquiera sea su pendiente, 0,30 kPa (30 kgf/m²), excepto cuando en el techo pueda haber acumulación de nieve, en cuyo caso se aplicará lo indicado en el Artículo 11. e) Cuando se trate de malecones o terrazas, se aplicará la carga viva correspondiente a su uso particular, según se indica en la Tabla 1. f) Cuando los techos tengan jardines, la carga viva mínima de diseño de las porciones con jardín será de 1,0 kPa (100 kgf/m²). Excepto cuando los jardines puedan ser de uso común o público, en cuyo caso la carga viva de diseño será de 4,0 kPa (400 kgf/m²). El peso de los materiales del jaqrdín será considerado como carga muerta y se hará este cómputo sobre la base de tierra saturada. Las zonas adyacentes a las porciones con jardín serán consideradas como áreas de asamblea, a no ser que haya disposiciones específicas permanentes que impidan su uso. g) Cuando se coloque algún anuncio o equipo en un techo, el diseño tomará en cuenta todas las acciones que dicho anuncio o equipo ocasione.
```

Fórmula: `L_techo = 1.0 if theta <= 3 else max(1.0 - 0.05 * (theta - 3), 0.50)  # kPa, 7.1 a)-b);  L_techo = 0.50 if curvo;  L_techo = 0.30 if cobertura_liviana  # sin nieve`

Evidencia: `04_reglas/pasajes/revision/E020-2006_6.1-7.1_p04.png`

</details>

<details><summary>E030-2026#31 · 31 · aprobado</summary>

```text
Artículo 31.- Estimación del peso (P). El peso (P) se calcula adicionando a la carga permanente y total de la edificación un porcentaje de la carga viva o sobrecarga que se determina de la siguiente manera: a) En edificaciones de las categorías A y B, se toma el 50% de la carga viva. b) En edificaciones de la categoría C, se toma el 25% de la carga viva. c) En depósitos, se toma el 80% del peso total que es posible almacenar. d) En azoteas y techos en general se toma el 25% de la carga viva. e) En estructuras de tanques, silos y estructuras similares se considera el 100% de la carga que puede contener.
```

Fórmula: `P = CM + 0.25 * CV  # categoría C y azotea`

Evidencia: `04_reglas/pasajes/revision/E030-2026_31-34_p22.png`

</details>

## 17. TC-M-PE-E060-anclaje-columna

- **Método:** `e060_ld, e060_ldg, e060_traslape`
- **Entradas:** `{'fy_MPa': 420, 'fc_MPa': 17.15, 'db_mm': 8, 'condiciones_tabla_12_1': True}`
- **Esperado:** `{'ld_mm': 312.1, 'ldg_mm': 194.7, 'traslape_clase_B_mm': 405.7}`
- **Cálculo:** √17,15 = 4,1413; ℓd = 420/(2,6·4,1413)·8 = 312,06 ≥ 300; ℓdg = 0,24·420/4,1413·8 = 194,72 ≥ 64; clase B = 1,3·312,06 = 405,67
- **Dudas:**
  - la E.070 11.5 tiene su propio traslape (45 db = 360 mm) y prohíbe traslapar en el 1.er entrepiso: ¿cuál rige en la columna de confinamiento?

<details><summary>E060-2009#12.2.1-12.2.2-Tabla12.1 · 12.1.2, 12.2.1, 12.2.2 y Tabla 12.1 · aprobado</summary>

```text
12.1.2 Los valores de √f'c usados en este capítulo no deben exceder de 8,3 MPa. 12.2 LONGITUD DE DESARROLLO DE BARRAS CORRUGADAS Y DE ALAMBRES CORRUGADOS A TRACCIÓN. 12.2.1 La longitud de desarrollo para barras corrugadas y alambre corrugado en tracción, ℓd, debe determinarse a partir de 12.2.2 ó 12.2.3, pero no debe ser menor que 300 mm. 12.2.2 Para barras corrugadas o alambres corrugados, ℓd se calculará de acuerdo a la Tabla 12.1. TABLA 12.1 LONGITUD DE DESARROLLO DE BARRAS EN TRACCIÓN (condiciones | alambres corrugados o barras de 3/4" y menores | barras mayores de 3/4"): Espaciamiento libre entre barras o alambres que están siendo empalmados o desarrolladas no menor que db, con recubrimiento libre no menor que db, y estribos a lo largo de ℓd por lo menos iguales al mínimo indicado en 11.5.6. Aplicable también cuando el espaciamiento libre entre barras o alambres que están siendo desarrolladas o empalmadas no sea menor que 2 db y el recubrimiento libre no menor que db (ver Fig. 12.1) | (fy ψt ψe λ / (2,6 √f'c)) db | (fy ψt ψe λ / (2,1 √f'c)) db. Otros casos | Ver 12.2.3 | Ver 12.2.3.
```

Fórmula: `ld = max(fy * psi_t * psi_e * lam / (2.6 * min(sqrt(fc), 8.3)) * db, 300)  # db <= 3/4 pulg;  ld = max(fy * psi_t * psi_e * lam / (2.1 * min(sqrt(fc), 8.3)) * db, 300)  # db > 3/4 pulg`

Evidencia: `04_reglas/pasajes/revision/E060-2009_12.2_p109.png`

</details>

<details><summary>E060-2009#12.5 · 12.5.1 a 12.5.4 · aprobado</summary>

```text
12.5 DESARROLLO DE GANCHOS ESTÁNDAR EN TRACCIÓN. 12.5.1 La longitud de desarrollo para barras corrugadas en tracción que terminen en un gancho estándar (véase 7.1), ℓdg se debe calcular según 12.5.2 y los factores de modificación de 12.5.3, pero no debe ser menor que el menor valor entre 8 db y 150 mm. 12.5.2 Para las barras corrugadas, ℓdg debe ser (0,24 Ψe λ fy / √f'c) db con Ψe igual a 1,2 para refuerzo con recubrimiento epóxico y λ igual a 1,3 para concretos livianos. Para otros casos, Ψe y λ deben tomarse igual a 1,0. 12.5.3 La longitud ℓdg de 12.5.2 se puede multiplicar por los siguientes factores cuando corresponda: (a) Para barras de 1 3/8" y menores, ganchos con recubrimiento lateral (normal al plano del gancho) no menor de 65 mm y para ganchos de 90º adicionalmente con recubrimiento en la extensión de la barra más allá del gancho no menor de 50 mm ... 0,7 (b) Para ganchos de 90º de barras 1 3/8" y menores que se encuentran confinados por estribos perpendiculares a la barra que se está desarrollando, espaciados a lo largo de ℓdg a no más de 3 db; o rodeado con estribos paralelos a la barra que se está desarrollando y espaciados a no más de 3 db a lo largo de la longitud de desarrollo del extremo del gancho más el doblez ... 0,8 (c) Ganchos de 180º en barras de 1 3/8" y menores que se encuentran confinados con estribos perpendiculares a la barra que se está desarrollando, espaciados a no más de 3 db a lo largo de ℓdg ... 0.8 (d) Para elementos sin responsabilidad sísmica en los cuales no se requiera específicamente anclaje o longitud de desarrollo para lograr fy y se dispone de una cuantía de refuerzo mayor a la requerida por análisis ... As requerido / As proporcionado En 12.5.3 b) y 12.5.3 c), db es el diámetro de la barra con gancho. El primer estribo debe envolver la parte doblada del gancho a una distancia no mayor que 2 db, medida desde el borde exterior del gancho. 12.5.4 Los ganchos no deben considerarse efectivos para el desarrollo de barras en compresión.
```

Fórmula: `ldg = 0.24 * psi_e * lam * fy / min(sqrt(fc), 8.3) * db * factor;  ldg = max(ldg, min(8 * db, 150))  # factor = 1.0, 0.7 (a), 0.8 (b, c) o As_req/As_prop (d)`

Evidencia: `04_reglas/pasajes/revision/E060-2009_12.5_p112.png`

</details>

<details><summary>E060-2009#12.14.2-12.15.2-Tabla12.3 · 12.14.1, 12.14.2.1 a 12.14.2.3, 12.15.1, 12.15.2 y Tabla 12.3 · aprobado</summary>

```text
12.14.1 En el refuerzo sólo se permite hacer empalmes cuando lo requieran o permitan los planos de diseño, las especificaciones, o si lo autoriza el ingeniero proyectista. 12.14.2 Empalmes por traslape. 12.14.2.1 Para las barras mayores de 1 3/8" no se deben utilizar empalmes por traslape, excepto para los casos indicados en 12.16.2. 12.14.2.2 Los empalmes por traslape en paquetes de barras deben basarse en la longitud de empalme por traslape requerida para las barras individuales del paquete, incrementada de acuerdo con 12.4. [...] 12.14.2.3 En elementos sometidos a flexión, las barras empalmadas por traslape que no quedan en contacto entre si, no deben espaciarse transversalmente más de 1/5 de la longitud de empalme por traslape requerida ni de 150 mm. 12.15 EMPALMES DE ALAMBRES Y BARRAS CORRUGADAS A TRACCIÓN. 12.15.1 La longitud mínima del empalme por traslape en tracción debe ser la requerida para empalmes por traslape Clases A o B, pero no menor que 300 mm, donde: Empalme por traslape Clase A ... 1,0 ℓd; Empalme por traslape Clase B ... 1,3 ℓd; donde ℓd se calcula de acuerdo con 12.2 para desarrollar fy sin el factor de modificación de 12.2.5. 12.15.2 Los empalmes por traslape de alambres y barras corrugadas sometidas a tracción deben ser empalmes por traslape Clase A o Clase B de acuerdo con la Tabla 12.3. Tabla 12.3 EMPLAMES POR TRASLAPE EN TRACCIÓN (As proporcionado / As requerido (*) | porcentaje máximo de As empalmado en la longitud requerida para dicho empalme: 50 | 100): Igual o mayor que 2 | Clase A | Clase B; Menor que 2 | Clase B | Clase B. (*) Relación entre el área de refuerzo proporcionada y la requerida por cálculo en la zona de empalme.
```

Fórmula: `clase = 'A' if (As_prop / As_req >= 2 and pct_empalmado <= 50) else 'B';  ls = max({'A': 1.0, 'B': 1.3}[clase] * ld, 300)  # ld de 12.2 sin el factor 12.2.5`

Evidencia: `04_reglas/pasajes/revision/E060-2009_12.14-12.15_p117.png`

</details>

## 18. TC-M-PE-E060-Ec-Em

- **Método:** `pe_relacion_Ec_Em`
- **Entradas:** `{'fc_MPa': 17.15, 'fm_MPa': 6.4, 'unidad': 'arcilla'}`
- **Esperado:** `{'Ec_MPa': 19464, 'Em_MPa': 3200, 'n': 6.082}`
- **Cálculo:** Ec = 4700·√17,15 = 19 463,9 MPa; Em = 500·6,4 = 3200 MPa; n = 6,0825

<details><summary>E060-2009#8.5.1-8.5.2 · 8.5.1 y 8.5.2 · aprobado</summary>

```text
8.5 MÓDULO DE ELASTICIDAD Y MÓDULO DE CORTE. 8.5.1 Para concretos de peso unitario wc comprendido entre 1450 y 2500 kg/m³, el módulo de elasticidad, Ec, para el concreto puede tomarse como: Ec = (wc)^1,5 · 0,043 · √f'c (en MPa) (8-2) 8.5.2 Para concretos de peso unitario normal (wc ≈ 2300 kg/m³), Ec, puede tomarse como: Ec = 4700 √f'c (en MPa) (8-3)
```

Fórmula: `Ec = wc**1.5 * 0.043 * sqrt(fc)  # (8-2), 1450 <= wc <= 2500;  Ec = 4700 * sqrt(fc)  # (8-3), wc ≈ 2300`

Evidencia: `04_reglas/pasajes/revision/E060-2009_8.5_p62.png`

</details>

<details><summary>E070-2006#24.7 · 24.7 · aprobado</summary>

```text
24.7 El módulo de elasticidad (Em) y el módulo de corte (Gm) para la albañilería se considerará como sigue: Unidades de arcilla: Em = 500 f'm Unidades Sílico-calcáreas: Em = 600 f'm Unidades de concreto vibrado: Em = 700 f'm Para todo tipo de unidad de albañilería: Gm = 0,4 Em Opcionalmente, los valores de "Em" y "Gm" podrán calcularse experimentalmente según se especifica en el Artículo 13.
```

Fórmula: `Em = {'arcilla': 500, 'silico_calcarea': 600, 'concreto_vibrado': 700}[unidad] * fm;  Gm = 0.4 * Em`

Evidencia: `04_reglas/pasajes/revision/E070-2006_24.3-26.1_p37.png`

</details>

## 19. TC-M-PE-E060-losa

- **Método:** `e060_espesor_minimo`
- **Entradas:** `{'luz_mm': 3600, 'tipo': 'nervada', 'apoyo': 'un_extremo', 'fy_MPa': 420}`
- **Esperado:** `{'h_min_mm': '7200/37'}`
- **Cálculo:** ℓ/18,5 = 3600/18,5 = 194,59 mm (fy = 420: factor 1)
- **Dudas:**
  - la Tabla 9.1 no vale si la losa soporta tabiques que se puedan dañar (con tabiques de albañilería: ¿no_evaluable?)
  - ¿aligerado = fila 'nervada'? (con 'maciza': 150 mm)
  - ℓ: luz libre o a ejes

<details><summary>E060-2009#9.6.2.1-Tabla9.1 · 9.6.2.1 y Tabla 9.1 (con sus notas) · aprobado</summary>

```text
9.6.2 Elementos reforzados en una dirección (no preesforzados). 9.6.2.1 Los peraltes o espesores mínimos para no verificar deflexiones, que se señalan en la Tabla 9.1 pueden utilizarse como referencia en elementos armados en una dirección (aligerados, losas macizas y vigas) que no soporten o estén ligados a elementos no estructurales susceptibles de dañarse por deflexiones excesivas del elemento estructural. Estos límites pueden obviarse si el cálculo de las deflexiones demuestra que es posible utilizar un espesor menor sin provocar efectos adversos. TABLA 9.1 PERALTES O ESPESORES MÍNIMOS DE VIGAS NO PREESFORZADAS O LOSAS REFORZADAS EN UNA DIRECCIÓN A MENOS QUE SE CALCULEN LAS DEFLEXIONES. Espesor o peralte mínimo, h (simplemente apoyados | con un extremo continuo | ambos extremos continuos | en voladizo). Elementos que no soporten o estén ligados a divisiones u otro tipo de elementos no estructurales susceptibles de dañarse debido a deflexiones grandes. Losas macizas en una dirección: ℓ/20 | ℓ/24 | ℓ/28 | ℓ/10. Vigas o losas nervadas en una dirección: ℓ/16 | ℓ/18,5 | ℓ/21 | ℓ/8. Notas: Los valores dados en esta tabla se deben usar directamente en elementos de concreto de peso normal (alrededor de 2300 Kg/m³) y refuerzo con fy igual a 420 MPa. Para otras condiciones, los valores deben modificarse como sigue: (a) Para concreto liviano estructural con densidad dentro del rango de 1450 a 1900 Kg/m³, los valores de la tabla deben multiplicarse por (1,65 − 0,0003 wc), pero no menos de 1,09 (b) Para fy distinto de 420 MPa, los valores de la Tabla deben multiplicarse por (0,4 + fy / 700).
```

Fórmula: `h_min = luz / {'simple': 20, 'un_extremo': 24, 'ambos': 28, 'voladizo': 10}[apoyo]  # losa maciza;  h_min = luz / {'simple': 16, 'un_extremo': 18.5, 'ambos': 21, 'voladizo': 8}[apoyo]  # viga o losa nervada;  h_min *= (0.4 + fy / 700) if fy != 420 else 1;  h_min *= max(1.65 - 0.0003 * wc, 1.09) if concreto_liviano else 1  # nota (a), wc en kg/m3 (1450 a 1900)`

Evidencia: `04_reglas/pasajes/revision/E060-2009_9.6.2.1_p67.png`

</details>
