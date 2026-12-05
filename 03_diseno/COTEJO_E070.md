# Cotejo de la E.070 "PROYECTO" (copia UPN) contra textos oficiales

**28-nov-2026.** Pendiente 2 del CLAUDE.md. Lo hizo Claude; **la decisión es de Sergio** (al final).

## 1. Fuentes

| Id | Archivo (`02_corpus/_cotejo_E070/` salvo la UPN) | Origen | sha256 (12) | Qué es |
|---|---|---|---|---|
| UPN | `02_corpus/02_E070-2006_copia-UPN.pdf` | repositorio.upn.edu.pe | b5ca324a8bd8 | Word de "asanbar" (Á. San Bartolomé) convertido en ene-2008. Tiene 55 encabezados "PROYECTO DE NTE E.070". 58 págs. |
| MVCS | `MVCS_RNE.pdf` (E.070 = págs. 301–315) | ww3.vivienda.gob.pe (MVCS), PDF de dic-2006 | 8ebaefffe19e | Compilación oficial del RNE del Ministerio, a dos columnas, con el texto del DS 011-2006-VIVIENDA |
| ERR | `FeErratas_20060621.pdf` | arbitrajeperucedepe.org (copia de un tercero de páginas de El Peruano) | e6c274955aa9 | Fe de erratas del RNE, El Peruano del 21-jun-2006 |
| SEN | `Sergio_E070.pdf` (lo aportó Sergio) | SENCICO, edición digital de dic-2020, ISBN 978-612-48427-6-4 | 2310f847bab9 | Reedición de SENCICO con el DS. "Derechos reservados" |

No se consiguió la separata de El Peruano de los días 8 a 11 de junio de 2006 directamente: gob.pe/SENCICO responde HTTP 418 a herramientas y navegador.
La RM 278-2026-VIVIENDA modifica solo G.010 y G.020. No se encontró ninguna norma posterior que modifique la E.070.

## 2. Método

1. Extracción con `pdftotext`. Normalización: minúsculas, sin tildes y sin espacios (la separata parte palabras sin guion: "refuer zo").
   También se quitaron encabezados, pies y números de página.
2. Comparación carácter a carácter **por artículo** (difflib), UPN contra MVCS. Se listaron las diferencias de 3 o más caracteres y **toda** diferencia que contenga un dígito.
3. Revisión **visual**, con las páginas renderizadas lado a lado, de: art. 14–20 (incluida la ecuación 19.2b y 19.1a/b/c), la Tabla 2 y la nota de 15.6.
4. Verificación, en las tres fuentes, de los pasajes corregidos por la fe de erratas (5.1d, 6.2a, 6.4a, 7.3a).

Scripts: `cotejo.py` y `cotejo_art.py` (en el scratchpad de la sesión). Salidas: `_cotejo_E070/diff_por_articulo.txt` y `diff_palabras*.txt`.

## 3. Resultados

### 3.1 Similitud por artículo, UPN contra MVCS (carácter a carácter)

| Artículos | Similitud | Lectura |
|---|---|---|
| 1, 2, 14–18, 20–23, 25, 27, 32 | 0,997–1,000 | Idénticos. Las únicas diferencias son números de página de la separata (299, 305…) |
| 19 | 0,979 | Las diferencias son de extracción de fórmulas (símbolos ≥, ≤ y fracciones desordenados). **A ojo: 19.1a, 19.1b, 19.1c y 19.2a/b idénticos** |
| 12, 13, 24, 26, 28–31, 33 | 0,89–0,998 | Tablas y fórmulas que la separata a dos columnas extrae en otro orden. Sin diferencias de texto detectadas |
| 3–11 | baja o sin dato | La separata pone la nomenclatura y las tablas en otro orden, así que el corte por artículo falla. Se cubren con la verificación de erratas (§3.3) y la revisión visual de la Tabla 2 |

### 3.2 Pasajes de la demo, revisados a ojo

| Pasaje | UPN | MVCS | ¿Igual? |
|---|---|---|---|
| 19.2b: ΣL·t/Ap ≥ Z·U·S·N/**56**, definiciones de Z, U, S, N, L y t, y la amplificación por Ec/Em | p. 33 | p. 307 | Sí |
| 19.1a: t ≥ h/20 (zonas 2 y 3), t ≥ h/25 (zona 1) | p. 32 | p. 306 | Sí |
| 19.1b: σm = Pm/(L·t) ≤ 0,2 f'm[1−(h/35t)²] ≤ 0,15 f'm; 19.1c: 0,375 f'm | p. 32 | p. 306–307 | Sí |
| 17 (muro portante: L ≥ 1,20 m, continuidad hasta la cimentación) | — | p. 306 | Sí (similitud 1,000) |
| 20.1 (columnas a ≤ dos veces la distancia entre los elementos horizontales de refuerzo y ≤ 5 m; f'c ≥ 17,15 MPa / 175 kg/cm²) | p. 33–34 | p. 307 | Sí |
| Tabla 2 (limitaciones de la unidad por zona) | p. 14 | p. 302 | Sí, celda por celda |
| 2.3 (los mínimos no eximen del diseño) | — | — | Sí (art. 2: similitud 0,9995) |

### 3.3 Fe de erratas de El Peruano (21-jun-2006)

Corrige solo pasajes de materiales: 5.1d, 6.2a, 6.4a, 7.3a y 7.5. Ninguno toca la demo.

| Pasaje | UPN | MVCS | SEN (2020) |
|---|---|---|---|
| 5.1d: "…28 días, que se comprobará de acuerdo a la NTP 399.602" | corregido | (no extraído) | **sin corregir** |
| 6.2a: cemento "normalizados … Normas Técnicas Peruanas correspondientes" | corregido | corregido | **sin corregir** |
| 6.4a: se suprime "y se asegure la durabilidad de la albañilería" | corregido | corregido | **sin corregir** |
| 7.3a: igual que 6.2a | corregido | (no extraído) | **sin corregir** |

### 3.4 Única diferencia de texto UPN contra MVCS

- **Nota (*) de 15.6:** la UPN dice que el método de diseño se propone en el "Capítulo **8**", y la MVCS (y la SEN) dice "Capítulo **9**".
- En las tres fuentes el Capítulo 8 es "Análisis y diseño estructural", que contiene el método de diseño de muros confinados y armados. El Capítulo 9 es "Diseño para cargas ortogonales al plano del muro".
- Por eso la UPN parece la correcta y la MVCS trae una errata editorial.
- Es una nota que solo remite a otro capítulo; **no es decisoria**.

### 3.5 Hallazgo sobre la edición SENCICO 2020

- **Renumera** artículos y numerales: 19.2b pasa a ser **7.1.2b**, y la clasificación de unidades pasa a ser 3.1.2.
- **No incorpora** la fe de erratas de 2006.
- Dice "Derechos reservados".
- **Riesgo para la app:** un propietario o ingeniero puede citar "7.1.2b". La app debe citar la numeración del DS (19.2b) y puede mencionar la equivalencia.

## 4. Conclusión

- El texto de la copia UPN **coincide con la compilación oficial del MVCS** en todos los pasajes decisorios de la demo, y ya incorpora la fe de erratas de jun-2006.
- El encabezado "PROYECTO DE NTE E.070" parece el nombre del archivo Word del redactor (Á. San Bartolomé, 2008), no un texto distinto del aprobado.
- La única diferencia de texto (§3.4) no es decisoria.

**Límite del cotejo:** la referencia es la compilación del MVCS de dic-2006 más la copia de la fe de erratas, no la separata original de El Peruano (inaccesible). Los arts. 3–11 se verificaron solo en los puntos de las erratas y en la Tabla 2, no palabra por palabra.

## 5. Decisión de Sergio (pendiente)

Opciones:
- **A (recomendada).** Doc 02 = copia UPN como **texto de trabajo**, con `estado_version: verificada` y la nota "cotejada contra la compilación MVCS dic-2006 y la fe de erratas del 21-jun-2006; ver COTEJO_E070.md".
  Se registra el MVCS como **referencia de cita** (página MVCS en cada pasaje aprobado). Se desbloquean las reglas E.070 de la demo (siguen en `borrador` hasta tu aprobación).
- **B.** Reemplazar el doc 02 por `MVCS_RNE.pdf` (págs. 301–315) como fuente única. Es más "oficial" por el sitio que lo aloja, pero su texto es peor para extraer (dos columnas, fórmulas rotas, palabras partidas).
- **C.** Mantener bloqueado hasta conseguir la separata de El Peruano original.

En cualquier caso, **no usar la edición SENCICO 2020** como fuente de citas: está renumerada y sin las erratas.
