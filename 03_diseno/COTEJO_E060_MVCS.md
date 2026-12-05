# Cotejo E.060: pasajes aprobados (SENCICO 2020) contra la compilación MVCS del RNE

Fecha: 30-nov-2026. Verificador: subagente Claude. No se editó `CONCRETO_E060.yaml`, `inventario.yaml`, CLAUDE.md ni `motor/`.

## Fuentes

| Copia | Archivo | sha256 |
|---|---|---|
| Texto de trabajo (E.060-2009, DS 010-2009-VIVIENDA, edición digital SENCICO dic-2020) | `02_corpus/27_E060-2009_Concreto-armado_SENCICO-2020.pdf` | `7c1210cbd2e94dee87940988dcc633c26de0729362c3fd00602e6d8b4286ebe9` |
| Compilación MVCS del RNE | `02_corpus/_cotejo_E070/MVCS_RNE.pdf` (439 págs.) | `8ebaefffe19e889595c32040843cc52811331f7dc5155a215a340f37d524eec3` |

**Fecha y versión de la compilación MVCS.** La pág. PDF 3 trae el **DS N° 011-2006-VIVIENDA**, que aprueba el RNE, y la pág. 32 tiene el pie "El Peruano, martes 23 de mayo de 2006". Los metadatos del PDF dan creación el 14-dic-2006 y modificación el 21-nov-2012. La página impresa es la página PDF menos 2 (pág. PDF 258 = impresa 256).

**La compilación NO trae el texto del DS 010-2009.** Su "NORMA E.060 CONCRETO ARMADO" (págs. PDF 247–300, impresas 245–298) es la E.060 anterior, la del Reglamento Nacional de Construcciones de 1989, adoptada tal cual en el RNE de 2006. Se ve por:
- Cita normas ITINTEC (341.031, 400.037) y no NTP. Remite al "Reglamento Nacional de Construcciones" (1.3.2.1).
- Usa unidades kg/cm² y cm: Ec = 15 000 √f'c (kg/cm²), longitudes "en centímetros".
- Tiene otra numeración: ganchos en 7.1, doblado en 7.2, recubrimiento en **7.9**, desarrollo y empalmes en el **Artículo 8** (8.2 a 8.12), Ec en **9.4**, deflexiones en **10.4**.
- No existen los numerales 12.x, las Tablas 9.1, 12.1, 12.2 y 12.3, ni los factores Ψt, Ψe, Ψs, λ.

Por eso este cotejo **no puede verificar** el texto de trabajo: las dos copias son versiones distintas de la norma. Lo que sigue compara cada pasaje con el numeral equivalente de 1989, solo para dejar constancia de qué cambió. Todas las diferencias son **decisorias por cambio de versión** y no son erratas de SENCICO.

## Tabla por pasaje

Págs. MVCS: PDF / impresa. Evidencias en `04_reglas/pasajes/revision/`, renderizadas a zoom 3 y revisadas sobre la imagen.

| pasaje_id | Numeral MVCS equivalente | Pág. MVCS | Resultado | Detalle (SENCICO 2009 → MVCS 1989) | Evidencia PNG |
|---|---|---|---|---|---|
| E060-2009#3.5.1-3.5.3.2 | 3.4.3.1–3.4.3.3 | 251 / 249 | DECISORIA (otra versión) | 2009 pide NTP 341.031 o NTP 339.186. 1989 pide ITINTEC 341.031 o ASTM A706, además de la prueba de doblado de la Tabla 3.4.3.2 y la prohibición de fy > ARN 420 en el esqueleto sismorresistente. Coinciden el 0,35 % para fy alto y la "sección transversal completa". | E060-2009_MVCS_3.5_p251.png |
| E060-2009#7.1 | 7.1 | 258 / 256 | DECISORIA | 180°: 4 db y ≥ 65 mm (1989: "6.5 cm"); 90°: 12 db; las dos versiones coinciden. Estribos: 2009 da 90° + 6 db (≤ 5/8"), 90° + 12 db (3/4"–1") y 135° + 6 db. 1989 da **135° + 10 db**, y 90° o 135° + 6 db solo en elementos sin acción sísmica que no requieren confinamiento. 1989 no tiene 7.1.4 (remisión a 21.1). | E060-2009_MVCS_7.1-7.2_p258.png |
| E060-2009#7.2-Tabla7.1 | 7.2 a), b), c) | 258 / 256 | DECISORIA | Barras: 6 db (3/8"–1") y 8 db (1 1/8"–1 3/8") coinciden. 1989 no tiene la fila 10 db (1 11/16"–2 1/4") y empieza en 3/8" (2009 empieza en 1/4"). Estribos: 4 db (3/8"–5/8") y **6 db (3/4" y mayores)**; 2009 remite esos estribos a la Tabla 7.1. Malla: 4 db para alambre **≥ 6 mm**; 2009 da 4 db para alambre **> 7 mm**. 8 db a menos de 4 db de una soldadura en ambas. | E060-2009_MVCS_7.1-7.2_p258.png |
| E060-2009#7.7.1 | 7.9.1 | 258–259 / 256–257 | DECISORIA | Contra el suelo: 7 cm = 70 mm (1989 añade "o en contacto con agua de mar"). Suelo o intemperie: 4 cm (≤ 5/8") y 5 cm (≥ 3/4") coinciden. No expuesto: losas o aligerados 2 cm, muros 2 cm, vigas y columnas **4 cm "medido al estribo"**, cáscaras **2 cm**. 2009: 20/40 mm según el diámetro en losas, 40 mm en vigas y columnas, 20/15 mm en cáscaras. Para las barras de vivienda las cifras coinciden salvo en cáscaras. | E060-2009_MVCS_7.7.1_p258.png, E060-2009_MVCS_7.7.1_p259.png |
| E060-2009#8.5.1-8.5.2 | 9.4.2–9.4.3 | 262 / 260 | DECISORIA | 1989: **Ec = 15 000 √f'c (kg/cm²)** y Es = 2 × 10⁶ kg/cm². 2009: Ec = 4700 √f'c (MPa) y Ec = wc^1,5 · 0,043 √f'c. 1989 no tiene la fórmula con wc. Numéricamente son casi iguales (4700 MPa ≈ 15 000 kg/cm² · √10,197 / 10,197 ≈ 4697). El "15 000 √f'c" de uso común viene de la norma de 1989, y la de 2009 ya no lo trae. | E060-2009_MVCS_8.5_p262.png, E060-2009_MVCS_8.5b_p262.png |
| E060-2009#9.6.2.1-Tabla9.1 | 10.4.1.1–10.4.1.4 | 264 / 262 | DECISORIA | 1989 no tiene tabla. Aligerado continuo normalizado (viguetas de 10 cm, ladrillo de 30 cm, losa de 5 cm, s/c < 300 kg/m², luz < 7,5 m): **h ≥ ℓ/25**. Losa maciza continua: **h ≥ ℓ/30**. Vigas de pórtico: **h ≥ ℓ/16**. En voladizo o con elementos que puedan dañarse, hay que verificar deflexiones. 2009: Tabla 9.1 (ℓ/20, 24, 28, 10 y ℓ/16, 18,5, 21, 8) con las notas a) y b). | E060-2009_MVCS_9.6.2.1_p264.png |
| E060-2009#12.2.1-12.2.2-Tabla12.1 | 8.2.1 | 260 / 258 | DECISORIA | 1989: **ℓdb = máx(0,06 Ab fy/√f'c ; 0,006 db fy)** en cm (kg/cm²), por 1,4 en barras superiores (> 30 cm de concreto fresco) o 0,8 si la separación es ≥ 15 cm y el recubrimiento lateral ≥ 7,5 cm. Mínimo de 30 cm, igual al de 2009. No tiene el tope √f'c ≤ 8,3 MPa ni la Tabla 12.1 (fy ψt ψe λ / 2,6 o 2,1 √f'c). | E060-2009_MVCS_12.2-12.3-12.5_p260.png |
| E060-2009#12.2.3 | no existe | — | DECISORIA (sin equivalente) | 1989 no tiene la ecuación 12-1, ni (cb + Ktr)/db ≤ 2,5, ni Ktr. | — |
| E060-2009#12.2.4-Tabla12.2 | 8.2.1 a) | 260 / 258 | DECISORIA (sin equivalente) | 1989 no tiene la Tabla 12.2 ni los factores Ψ y λ. Solo tiene el factor 1,4 de barra superior (2009: Ψt = 1,3) y no trae ningún tope de producto. **No sirve para resolver la errata "Ψt Ψs".** | E060-2009_MVCS_12.2-12.3-12.5_p260.png |
| E060-2009#12.3 | 8.3.1 | 260 / 258 | DECISORIA | 1989: **ℓd = máx(0,08 db fy/√f'c ; 0,004 db fy)** en cm (kg/cm²), con mínimo de 20 cm (igual a 2009). En SI equivale aproximadamente a 0,24 fy/√f'c y a 0,04 fy. 1989 no tiene factores de modificación (12.3.3 a y b), así que **no resuelve el símbolo ilegible de 12.3.3 b)**. | E060-2009_MVCS_12.2-12.3-12.5_p260.png |
| E060-2009#12.5 | 8.5.1–8.5.2 | 260 / 258 | DECISORIA | 1989: **ℓdg = 318 db/√f'c** en cm (kg/cm²), sin fy, Ψe ni λ, y no menor que 8 db ni 15 cm (igual a 2009). Factor 0,70 por recubrimiento (65 mm lateral y 50 mm en la extensión de 90°) y 0,8 con estribos a ≤ 3 db, "no excluyentes". 1989 no tiene el factor As req/As prov, el gancho de 180° confinado ni la regla del primer estribo a 2 db. | E060-2009_MVCS_12.2-12.3-12.5_p260.png, E060-2009_MVCS_12.2-12.3-12.5b_p260.png |
| E060-2009#12.14.2-12.15.2-Tabla12.3 | 8.9.2, 8.10, 8.11 | 261 / 259 | DECISORIA | Separación de traslapes sin contacto: 1/5 de la longitud y 15 cm, igual. Empalmes autorizados por planos o especificaciones: en 1989 los autoriza el **Inspector** y en 2009 el ingeniero proyectista. Tracción: 1989 usa **tipo B = 1,3 ld y tipo C = 1,7 ld** (C cuando se empalma más de la mitad de las barras), con mínimo de 30 cm. 2009 usa clase A = 1,0 ℓd y clase B = 1,3 ℓd según la Tabla 12.3. Paquetes: 1989 da +20 % y +33 %; 2009 remite a 12.4. 1989 no tiene la prohibición de traslapar barras > 1 3/8". | E060-2009_MVCS_12.14-12.16_p261.png, E060-2009_MVCS_12.14-12.16b_p261.png |
| E060-2009#12.16.1-12.16.2 | 8.12 | 261 / 259 | DECISORIA | 1989: empalme en compresión = ℓd en compresión, pero no menor que **0,007 fy db** (kg/cm², cm; ≈ 0,071 fy db en SI) ni que 30 cm. Si f'c < 210 kg/cm², se **incrementa en un tercio**. 2009: 0,071 fy db, o (0,13 fy − 24) db si fy > 420 MPa, ≥ 300 mm y ×1,3 si f'c < 21 MPa. 1989 tampoco dice si el incremento va antes o después del mínimo de 30 cm, y no tiene 12.16.2 (diámetros distintos). | E060-2009_MVCS_12.14-12.16b_p261.png |

**Conteo:** idénticos 0, solo forma 0, decisorios 13 (11 con numeral equivalente distinto y 2 sin equivalente: 12.2.3 y Tabla 12.2). Ninguno es error de transcripción del texto de trabajo: todos vienen del cambio de versión 1989 → 2009.

## Errata "Ψt Ψs ≤ 1,7" (Tabla 12.2)

La compilación MVCS **no tiene** la Tabla 12.2 ni ningún factor Ψ: la norma de 1989 solo multiplica por 1,4 las barras superiores y no fija un tope de producto. Esta fuente no confirma ni descarta la errata. La lectura ya registrada en `cotejo_errata` (Ψt·Ψe ≤ 1,7, según NSR-10 C.12.2.4 b) y ACI 318-25 Tabla 25.4.2.5 / R25.4.2.5) se mantiene, pero sigue sin cotejo contra el texto oficial peruano de 2009.

## Conclusiones

1. `MVCS_RNE.pdf` es el RNE de mayo de 2006 (DS 011-2006). Su E.060 es la de 1989. **No sirve para cotejar la E.060-2009.** El estado `pendiente_cotejo_oficial` del doc 27 debe seguir igual: este cotejo no lo levanta.
2. Ninguno de los puntos dudosos (Ψt Ψs, símbolo de 12.3.3 b), orden del ×1,3 y de los 300 mm en 12.16, ℓ libre o a ejes en la Tabla 9.1) se resuelve con esta fuente.
3. Para cotejar hace falta el texto oficial del **DS 010-2009-VIVIENDA** (E.060 publicada en El Peruano, mayo de 2009) o la compilación actualizada del RNE en la web del MVCS. No se encontró una copia en `02_corpus/` ni en `G:\My Drive\03_CORPUS\01_Normas\`, que no tiene carpeta de normas peruanas. Descargarla requiere permiso de Sergio (nombre, origen y tamaño).
4. Efecto práctico: los pasajes aprobados citan correctamente la norma vigente (2009). Las diferencias con 1989 confirman que la app no debe usar valores "de uso común" heredados de 1989: Ec = 15 000 √f'c, gancho de estribo de 135° + 10 db, h ≥ ℓ/25 en aligerados y empalmes tipo B/C de 1,3 y 1,7 ld.
