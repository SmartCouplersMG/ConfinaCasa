# Verificación independiente — `04_reglas/pasajes/TITULOC_CO.yaml` (NSR-10 Título C)

Fecha: 30-nov-2026. Verificador: subagente Claude (no redactó los pasajes).
Método: lectura de las imágenes de evidencia (`revision/NSR10-TituloC_p091…p241.png`, `Decreto-092-2011_p029_TituloC.png`,
`Decreto-945-2017_p033_TituloC.png`); tabla de C.12.2.2 ampliada a 300 dpi desde `02_corpus/28_NSR-10_Titulo-C_Concreto-estructural.pdf`
(pág. PDF 218); búsqueda en la capa de texto de los dos decretos completos de toda mención a C.7.1, C.7.2, C.7.7, C.12.2, C.12.5 y C.12.15;
recálculo de los ejemplos en Python. No se modificó ningún archivo del proyecto salvo este informe.

## Resumen

| Pasaje | Texto literal | Decretos / texto 2010 | formula_lectura | Ejemplos | nota_lectura | Resultado |
|---|---|---|---|---|---|---|
| C.7.1 | OK | OK (ningún decreto lo modifica) | OK | OK | OK | **OK** |
| C.7.2 + Tabla C.7.2 | OK | OK | OK | OK | OK | **OK** |
| C.7.7.1 | OK | OK (ver F1) | OK | — | forma (F1, F2) | **forma** |
| C.12.2 | OK | forma (F3) | OK | OK | forma (F4, F5) | **forma** |
| C.12.5 | OK | OK | OK | OK | OK | **OK** |
| C.12.15 | OK | OK | OK | forma (F6) | OK | **forma** |

**Diferencias DECISORIAS: ninguna.** Ninguna cifra, unidad, símbolo, número de barra ni fórmula del texto difiere de la imagen.
Ningún pasaje contiene texto de la columna COMENTARIO.

## Detalle por pasaje

### 1. NSR10-TituloC#C.7.1 (C-91) — OK
- Texto idéntico a la columna REGLAMENTO: 180º + 4db ≥ 65 mm; 90º + 12db; C.7.1.3 (a) No. 5/16M y menores 90º + 6db, (b) No. 6, 7 y 8 → 90º + 12db,
  (c) No. 8/25M y menor 135º + 6db; C.7.1.4 gancho sísmico 135º, 6db ≥ 75 mm, ganchos suplementarios con un extremo de 90º + 6db, "definidos en C.2.2".
- El D.092/2011 solo menciona C.7.1.3 como referencia (C.7.10.4.5, espirales, p. 24-25); no lo modifica.
- Ejemplos: 6 × 6,4 = 38 mm; 12 × 9,5 = 114; 12 × 12,7 = 152; 4db (38/51 mm) < 65 → 65 mm. Correctos.

### 2. NSR10-TituloC#C.7.2-TablaC.7.2 (C-91/92) — OK
- C.7.2.1, C.7.2.2, C.7.2.3 (MD40 = 7.1 mm; 4db / 2db; 8db a menos de 4db de la soldadura) y Tabla C.7.2 (6db / 8db / 10db con sus barras) idénticos.
- La incoherencia señalada (C.7.2.1 exceptúa estribos No. 3–No. 5; C.7.2.2 dice "No. 5 y menores") es real en el texto.
- Ejemplos: 4 × 6,4 = 25,6; 6 × 9,5 = 57; 6 × 12,7 = 76. Correctos.

### 3. NSR10-TituloC#C.7.7.1 (C-96/97) — forma
- Texto, cifras (75; 50/40; 40/20; 40; 20/13) y barras idénticos. Confirmado: C.7.7.1 tiene solo los literales (a) a (c). El texto se corta
  correctamente antes de C.7.7.2.
- **F1 (forma, observación):** el D.092/2011 (pág. PDF 24) **sí modifica C.7.7.6**, numeral al que remite la frase "A menos que en C.7.7.6 ó C.7.7.8…".
  No cambia el texto de C.7.7.1, pero la nota debería decir que C.7.7.6 tiene texto del D.092 (ambientes corrosivos, categorías de exposición del
  Cap. C.4) si algún día se transcribe. El D.092 también cita C.7.7.1 en el Título J (fuego, págs. 64-65), sin modificarlo.
- **F2 (forma):** la variable `rec` dice "medido hasta la superficie exterior del acero"; esa definición es del Comentario (CR7.7). La nota lo
  reconoce, pero la variable debería marcarlo igual que se hizo con `ldh` en C.12.5.

### 4. NSR10-TituloC#C.12.2 (C-218 a C-220 + D.092 p. 29) — forma
- C.12.2.1 (300 mm), tabla de C.12.2.2, ecuación C.12-1, C.12-2 (Ktr = 40Atr/sn), Ktr = 0 permitido y C.12.2.4 (a)–(d) idénticos a la imagen.
- **Errata λ confirmada** (ampliación a 300 dpi): la celda "Otros casos / Barras No. 7 (7/8") ó 22M (22 mm) y mayores" dice
  **(fy ψt ψe λ / 1.1 λ √f'c) db**, con λ arriba y abajo. Las otras tres celdas no tienen λ en el numerador. El pasaje la transcribe tal cual.
- D.092 aplicado correctamente: "(cb + Ktr)/db" en C.12.2.3 y "y barras con recubrimiento dual de zinc y epóxico" en las dos frases de (b);
  "zinc (galvanizado)" del decreto reemplaza "cinc" de 2010. `texto_original_2010` fiel ("(cb + Ktr/db)", "cinc").
- Erratas menores confirmadas en la imagen: "se colocan más 300 mm" (falta "de").
- `formula_lectura` equivalente: coeficientes 2.1/1.7/1.4/1.1, tope min(ψtψe, 1.7), √f'c ≤ 8.3 (C.12.1.2, p. 217), (cb+Ktr)/db ≤ 2.5, mínimo 300 mm.
  Corrige la errata de λ (lectura declarada en la nota).
- Ejemplos (f'c 21, fy 420): 420/(2.1·√21) = 43,64 db; 420/(1.4·√21) = 65,47 db → No. 3: 414,6 / 621,9 mm; No. 4: 554,3 / 831,4 mm. Coinciden
  (415/622, 554/831).
- **F3 (forma — afirmación no declarada como lectura):** el D.092 dice "El literal (b) de C.12.2.4 debe quedar así:" y su texto **no incluye** la frase
  "No obstante, el producto ψt ψe no necesita ser mayor de 1.7.", que en la NSR-10 está como párrafo aparte justo después de (b). El pasaje afirma
  que "no la toca el decreto". Es la lectura razonable (el decreto adopta el cambio de ACI 318-11, que conserva el tope), pero es una interpretación
  y debería decirse así. Sin efecto en mampostería confinada (ψe = 1,0 → ψtψe ≤ 1,3).
- **F4 (forma):** la nota apoya la errata en "el Comentario (CR12.2, ejemplo 72db)", pero ese ejemplo (p. 219) usa λ = 1,0 y no distingue las dos
  lecturas. El apoyo real dentro del documento es CR12.2.4 (p. 220): "el término λ ha sido trasladado del numerador al denominador". Sugerencia:
  citar CR12.2.4 (sin reproducirlo).
- **F5 (forma):** la definición de `cb` coincide con la que da el Comentario CR12.2 (p. 218), no con la Notación C.2 (no verificada aquí); la
  variable ya lo advierte.
- Afirmación "C.12.2 solo para barras y alambres corrugados": correcta (título y C.12.2.1–C.12.2.3).

### 5. NSR10-TituloC#C.12.5 (C-222/223 + D.945 p. 33 + D.092 p. 29) — OK
- C.12.5.1 (8db y 150 mm), C.12.5.3 a)–d) (0.7 / 0.8 / 0.8 / As req/As prop) y párrafo final (primer estribo a menos de 2db) idénticos.
- D.945 C.12.5.2 idéntico: (0.24 ψe fy / λ √f'c) db, ψe = 1.2 epóxico, λ = 0.75 agregados livianos, otros casos 1.0.
- `texto_original_2010` fiel: la imagen de 2010 dice "con ψe igual a 0.75 para concreto con agregados livianos" (confirmado).
- D.092: confirmado que escribe "**Nº 11 (1-3/8"), 32M (32 mm)**" en (a) y (b), mientras (c) y la Tabla C.7.2 dan No. 11 = 36M. La lectura
  "32M es errata del decreto" es correcta; sin efecto para No. 3/No. 4.
- Ejemplo: 0.24·420/√21 = 22,0 db → No. 3: 209,0 mm; No. 4: 279,4 mm; ambos > 8db y 150 mm. Correcto.
- `ldh` como "desde la sección crítica hasta el extremo exterior del gancho" viene de CR12.5 (p. 223); la variable lo declara.

### 6. NSR10-TituloC#C.12.15 (C-240/241) — forma
- C.12.15.1 (Clase A 1.0ℓd, Clase B 1.3ℓd, ≥ 300 mm, sin 300 mm de C.12.2.1 ni C.12.2.5) y C.12.15.2 (a)–(b) idénticos; "la requerido" confirmado.
- Ningún decreto menciona C.12.15.
- **F6 (forma):** ejemplo No. 4: 1,3 × 554,3 = 720,6 → 721 mm (el pasaje da 720 porque multiplica el valor ya redondeado 554). No. 3: 539 mm, correcto.

## Conclusión

Los 6 pasajes reproducen fielmente la columna REGLAMENTO, sin texto del Comentario, y los cambios de los decretos 092/2011 y 945/2017 están bien
aplicados. Las 5 afirmaciones pedidas se confirman: (1) errata "λ arriba y abajo" solo en la celda Otros casos / No. 7 y mayores; (2) C.12.5.2 de
2010 decía "ψe igual a 0.75"; (3) el D.092 escribe "32M" para la No. 11; (4) C.7.7.1 solo tiene los literales (a) a (c); (5) C.12.2, C.12.5 y
C.12.15 se refieren a barras corrugadas. **No hay diferencias decisorias**; hay 6 de forma (F1–F6), de las cuales conviene corregir antes de
aprobar: F3 (declarar como lectura que el tope de 1.7 sigue vigente tras el D.092), F4 (citar CR12.2.4 en vez del ejemplo de 72db) y F6 (721 mm).
