# Propuesta de planos: planta CAD, alzados por muro y despiece

Fecha: 2-dic-2026. Estado: **propuesta para que Sergio la apruebe**. Todavía no está integrada a la app.

Se genera con: `python -X utf8 03_diseno/planos_propuesta/generar_propuesta.py`. Usa matplotlib, es determinista y trae una autoprueba (conteo de estribos, longitud de estribos, kg/m y altura de la barra continua). Produce 6 PNG A3 horizontales a 150 dpi, con el marco, el cajetín y la regla de control de 100 mm de `app/lamina.py`. Ningún texto mide menos de 2 mm.

## Proyecto usado

Es el ejemplo de Colombia del front: casa de 6 × 8 m, 2 pisos, altura libre de 2,40 m, t = 0,12 m, en Villavicencio, en formato `proyecto` v1 (pasa `proyecto.validar` sin errores). Se le hicieron dos cambios:

- **Aberturas del 2.º piso alineadas sobre las del 1.º**, como propone `propuesta_muros.continuidad`:
  - ventana del eje A en 2,5–3,5 (en el front está en 2,4–3,6);
  - ventana nueva en el eje C, encima de la del 1.er piso;
  - puerta del eje B en 3,4–4,3 (en el front está en 1,0–1,9).

  Sin este cambio, el motor proponía en el eje A dos columnas a 0,10 m una de otra (2,4 y 2,5), que se solapan en el dibujo.
- **Columnas:** son las que propone `plano.propuestas_de`, pedidas en rondas hasta que no propone más (en la 1.ª ronda el 2.º piso no tiene muros confinados). En total salen 22 posiciones, numeradas C1…C22 por posición; una columna lleva el mismo número en ambos pisos. Sección: 0,12 × 0,17 m (`seccion_propuesta`).

## Hojas

| Archivo | Variante | Qué muestra |
|---|---|---|
| `P-01_plantas.png` | común | Plantas del 1.º y del 2.º piso a 1:50. Trae ejes 1–3 y A–C con burbujas, cotas encadenadas (vanos de las fachadas A y C, ejes y total exterior) y cota local de la puerta interior. Los muros van con espesor y achurado; las columnas, en negro y numeradas; las puertas, con hoja y abatimiento; las ventanas, con tres líneas. Cada eje lleva su **marca de alzado M-1…M-6**: círculo, triángulo hacia la cara vista y la hoja donde se dibuja. |
| `A-01_alzado_despiece_M-1.png` | A | Muro con puerta y ventanas (eje A, con culata), un muro por hoja. A la izquierda, el alzado a 1:50. A la derecha, las figuras de doblado (sin escala), la tabla de despiece y el resumen del muro. |
| `A-02_alzado_despiece_M-3.png` | A | Muro con ventana en ambos pisos (eje C, con culata, visto desde el norte, por eso en espejo). |
| `A-03_alzado_despiece_M-6.png` | A | Muro ciego (eje 3, de alero, 8 m). |
| `B-01_alzados.png` | B | Los tres alzados a 1:75 en una hoja, con un cuadro resumen por muro (acero por diámetro, concreto, mampostería neta y columnas). |
| `B-02_despiece_agrupado.png` | B | Figuras de doblado y cartilla única: las marcas de los tres muros se agrupan por barra, forma y medidas, cada una con los muros donde aparece. Al final, el total por diámetro (kg y m). |

Cada alzado muestra:
- la viga de cimentación (oculta bajo el terreno) y el sobrecimiento;
- las hiladas, las columnas numeradas y las vigas de amarre de entrepiso y de cubierta;
- los vanos con sus medidas y los dinteles;
- los niveles: −0,50 fondo de cimentación, −0,10 terreno, ±0,00 NPT, +2,40, +2,57 NPT del 2.º piso, +4,97, +5,14 enrase y +6,06 cumbrera;
- las cotas verticales encadenadas y la total, y las cotas horizontales (vanos, ejes y total exterior);
- en los hastiales, la **culata con la viga de cierre inclinada** (E.4.4.3 c) y la teja y las correas como ilustración.

## De dónde sale cada cifra

- **Del motor** (`motor/especificacion.py`, estado `casos_aprobados`). Cada pieza lleva su pasaje:
  - Cimiento: 300 × 300 mm, 4 No. 4, estribos No. 2 @ 200, recubrimiento 50 mm (E.2.2.1, E.6.2).
  - Columna: 120 × 170 mm, 4 No. 3, estribos No. 2 @ 200 con los 6 primeros @ 100, gancho de 135° + 6 db, remate de 90° + 12 db a ≤ 50 mm de la cara superior de la viga, recubrimiento 20 mm (E.4.3.2–E.4.3.4, C.7.1, E.6.3, C.7.7.1).
  - Viga de amarre: 120 × 170 mm, 4 No. 3, estribos @ 100 en los primeros 500 mm de cada luz y @ 200 en el resto, ganchos de 90° + 12 db (E.4.4).
  - El script verifica con `assert` que la especificación todavía dice esos textos. Si cambian, falla en vez de dibujar cifras viejas.
- **Del proyecto:** geometría, vanos, columnas y alturas.
- **Calculado:** longitudes, cantidades y pesos. La masa es π·db²/4 × 7 850 kg/m³ con el diámetro nominal de `ESP.DB`. Las longitudes no descuentan dobleces y no incluyen traslapos ni desperdicio; así lo dicen las hojas.
- **Rotulado SUPUESTO, ILUSTRATIVO o LO DEFINE EL INGENIERO:**
  - supuestos: terreno −0,10, sobrecimiento de 0,20 m, entrepiso del alto de la viga, pendiente del 30 %, anclajes en los extremos del cimiento y en la base de la columna, primer estribo a 50 mm;
  - antepecho de 0,90: viene del ejemplo del front;
  - ilustrativos: hiladas, dinteles, teja y correas;
  - lo define el ingeniero: traslapos y empalme en la cumbrera.

## Decisiones para Sergio

1. **Composición:** ¿A (un muro por hoja), B (alzados juntos + cartilla agrupada) o una mezcla? Propongo la mezcla: P-01 + una hoja A por muro + B-02 como cartilla general de la casa.
2. **Columnas:** ¿4 No. 3 o 3 No. 4? La especificación da las dos opciones; se dibujó la primera.
3. **Barra vertical continua de cimiento a cubierta** (5,77 m, sin traslapo), o traslapo en el entrepiso. El traslapo exige ℓd (C.12.2), que falta en el motor.
4. **Vigas de más de 6 m** (6,31, 8,31 y 8,50 m): ¿se avisa el traslapo a partir de qué longitud comercial (6, 9 o 12 m)? Hoy solo se dice «traslapos: ingeniero».
5. **Anclajes** en la base de la columna y en los extremos de la viga de cimentación: se dibujó 90° + 12 db como supuesto, porque la Tabla E.2.2-1 no fija longitud.
6. **Estribos:**
   - ¿el primero va a 50 mm de la cara?
   - ¿se cuentan estribos dentro de las vigas y del cimiento? Hoy no se cuentan.
   - ¿gancho de 135° o de 90°? Las dos son válidas por C.7.1.3.
7. **Culata:**
   - ¿columna en la cumbrera? Hoy no hay, y la viga de cierre toma toda la culata como una sola luz;
   - pendiente (30 % supuesto);
   - ¿se revisa E.3.5.1 hasta el punto más alto de la culata?
8. **Antepecho:** el formato `proyecto` v1 no lo guarda (el front sí, como `alf`). ¿Se agrega el campo a los vanos?
9. **Niveles:** ¿NPT del 2.º piso = +2,40 + alto de la viga? Esto depende del entrepiso (otra sesión) y de la memoria de cubierta.
10. **Elementos compartidos:** las columnas de esquina y los cruces aparecen en los dos muros. ¿La cartilla general de la casa los cuenta una sola vez (por columna y por eje)?
11. **Numeración:** C1…C22 por posición (esta propuesta) o tipos C-1… por sección (como `lamina.py`). Se pueden usar las dos: posición en planta y tipo en el cuadro.

## Qué falta para integrarlo a `/api/lamina` (PDF A3)

- **Generalizar la geometría.** Hoy están fijos para la casa 6 × 8: los ejes (0/3/6 y 0/4/8), `MUROS_ID`, `ALZ` y la elección de hastiales. Habría que:
  - sacar los ejes de `lamina._ejes`;
  - crear un muro M-n por eje y por piso con muros;
  - decidir los hastiales a partir de un dato nuevo de cubierta (dirección de la cumbrera y pendiente) que comparta la sesión de la memoria de cubierta.
- **Dibujar con un solo motor.** `lamina.py` dibuja SVG dentro de HTML y se imprime a PDF desde el navegador. Opciones:
  - (a) portar estas funciones a SVG dentro de `lamina.py`, que conserva un solo estilo y la impresión actual;
  - (b) que matplotlib escriba el PDF directamente (`savefig(..., format="pdf")`, varias páginas con `PdfPages`).

  Recomiendo (a) por coherencia con E-01 a E-04.
- **Datos que no están en el proyecto v1:** antepecho de ventanas, nivel del terreno, alto del sobrecimiento y tipo y espesor del entrepiso. Hoy son supuestos del script.
- **Paginación:**
  - una casa real puede tener 10–15 ejes: con la variante A son 10–15 hojas;
  - los muros largos (> 8 m a 1:50) necesitan 1:75 o partirse;
  - la tabla de despiece crece con los vanos; hoy el script solo avisa si no cabe.
- **Casos ciegos:** despiece de un muro con cálculo a mano independiente (cantidades de estribos y longitudes) antes de liberarlo, como los demás métodos.
- **Perú:** esta propuesta es solo para Colombia (NSR-10). Perú usa `especificacion_pe` (solera, estribos ¼" en el 2.º piso, 45 db) y no fija el cimiento.
