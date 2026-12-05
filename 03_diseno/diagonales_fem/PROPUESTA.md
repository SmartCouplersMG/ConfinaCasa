# Muros diagonales y motor de análisis: propuesta (4-dic-2026)

**Decidido por Sergio (4-dic-2026)**, las 7 preguntas del final: (1) cos²θ y suma en 19.2b, E.3.6.4 y 26.4; (2)
tolerancia 5°; (3) 30° contra la dirección de análisis más próxima; (4) Colombia: advertencia no bloqueante; (5) Perú:
R = 3 × 0,90; (6) supuestos S1–S4 aprobados, seguir con la opción 1 en Perú; (7) traer los pasajes de los Títulos D y A
en borrador.

**Implementado (4-dic-2026):**
- `motor/flujo.py`: `_aportes`, `_suma_regla`, `_virtuales_264`, `_no_paralelos`, `_avisos_aporte`. La suma y el Ip
  = 0,90 solo se aplican si la puerta libera `pieza_inclinados_suma`. Esa pieza tiene 10 casos ciegos en TC-TUBERIA
  (10/10 coinciden) que están **pendientes de Sergio**. Mientras tanto la app avisa cuánto sumaría el muro.
- `motor/global_pe.py`: acepta `Ip` y `L_total`, con autoprueba.
- `motor/reparto_pe.py`: reparto por rigidez en BORRADOR, que la puerta no carga. Casos en
  `04_reglas/pruebas/TC-REPARTO-plantilla.yaml`, pendientes.
- El 10 % de «sistemas no paralelos» se supone alcanzado, del lado seguro, hasta conectar `reparto_pe.py`.

Abajo, la propuesta original.

---

## (a) Muros diagonales (inclinados en planta)

### a.1 Qué dicen las normas del corpus

Búsquedas hechas: `indexar.py --buscar` con "muro inclinado", "muros no paralelos a los ejes", "diagonal planta muro",
"direccion ortogonal muros" (PE y CO), y barrido de los fragmentos de E.030, E.070, Título E, Título A y D.945 con
`no paralel|ortogonal|direcciones principales|inclinad`. **Ninguna norma del corpus dice cómo contar un muro inclinado
en la densidad (19.2b) ni en la longitud mínima (E.3.6.4).** Lo que sí hay:

| Norma | Numeral (página) | Qué dice | Estado |
|---|---|---|---|
| NSR-10 Título E | E.1.3.2 (pág. PDF 4, E-4) | Muros "en dos direcciones ortogonales, **o aproximadamente ortogonales**". Sin tolerancia numérica. | Pasaje aprobado `NSR10-TituloE#E.1.3.2` |
| NSR-10 Título E | E.1.3 (a) (págs. 3–7) | La resistencia se obtiene "teniendo en cuenta **sólo la rigidez longitudinal** de cada muro". | Fragmento; sin pasaje |
| NSR-10 Título A | Tabla A.3-6, tipo **5P** "Sistemas no paralelos", φp = 0,9 | Irregular si los elementos verticales no son paralelos o simétricos respecto de los ejes principales. Remite a A.5.2.1, que exige un modelo 3D (A.5.2.1.1). | Transcripción `.md` del Drive; Título A `verificada` solo para A.2.2.3, A.1.3.11 y A-4: **no verificado** |
| E.030-2026 | Tabla N° 12, "Sistemas no paralelos", Ip = 0,90 (pág. PDF 19, impresa 15) | Irregular si los elementos no son paralelos; **no se aplica si forman ángulos menores que 30° ni si los no paralelos resisten menos que 10 % del cortante del piso**. | Pasaje aprobado `E030-2026#Tabla12` |
| E.030-2026 | 28.2 (pág. 21) | Con sistemas no paralelos, considerar el sismo también en la dirección de los ejes no paralelos. | Fragmento; sin pasaje |
| E.070 | 15 (pág. 28) | "Muros dúctiles dispuestos en las direcciones principales del edificio". | Pasaje aprobado `E070-2006#15-15.5` |

Conclusión: las normas **toleran** un muro "aproximadamente ortogonal" (CO) y fijan cuándo un muro no paralelo vuelve
irregular la planta (PE: ≥ 30° y ≥ 10 %), pero **no dicen cuánto aporta** a la densidad o a la longitud.

### a.2 Cómo contaría un muro inclinado (supuesto, sin fuente primaria)

| Regla | Aporte a X / Y | Muro del ejemplo «diag» (L = 4,272 m, 20,6° del eje Y) | Comentario |
|---|---|---|---|
| Hoy (`flujo._inclinados`) | 0 / 0 | 0 / 0 | Lado seguro. Puede crear hallazgos de densidad que no son reales. |
| **L·cos²θ / L·sin²θ** | 0,527 / 3,745 m (suma = L) | igual | Es la proyección de la **rigidez** en el plano (matriz de rotación del voladizo): coherente con E.1.3 (a) "sólo la rigidez longitudinal". No cuenta el muro dos veces. |
| L·\|cosθ\| / L·\|sinθ\| | 1,500 / 4,000 m (suma 5,5 > L) | igual | Proyección geométrica. Cuenta el muro dos veces: +29 % aquí, +41 % a 45°. **No la recomiendo.** |

**Propuesta (supuesto de Claude, marcar así en la app):** contar L·cos²θ en X y L·sin²θ en Y en 19.2b, E.3.6.4 y
26.4; seguir sin contarlo en E.3.6.3 (planos verticales) y en la simetría E.3.6-2, salvo que Sergio decida otra cosa.
La razón física: el muro solo resiste en su plano; si el diafragma se mueve en X, la fuerza en el muro es k·u·cosθ y su
componente en X es k·u·cos²θ. Para la densidad (que es un sustituto de rigidez y resistencia), cos² es la proyección
consistente. **Ninguna fuente del corpus lo respalda: es método, no norma.**

Irregularidad, ya evaluable con fuente:
- **Perú:** si el muro forma ≥ 30° con la dirección de análisis **y** su componente toma ≥ 10 % del cortante del piso,
  la planta es irregular (Ip = 0,90). Eso choca con R = 3 fijo de E.070 22 a) y del `global_pe.py` (decisión ya abierta
  en la nota del pasaje 22-23.2). En el ejemplo «diag» el muro está a 20,6° del eje Y: **no hay irregularidad** aunque
  tome 15,5 % del cortante en Y (prototipo). Lectura: el ángulo se mide contra la dirección de análisis más próxima;
  la tabla dice "ejes de los pórticos o muros forman ángulos" y no dice contra qué: **lectura por confirmar**.
- **Colombia:** 5P no tiene excepción por ángulo ni por porcentaje en el texto leído. Con un inclinado estructural que
  no sea "aproximadamente ortogonal", E.1.3.2 no se puede dar por cumplido y el método empírico pierde su apoyo
  (A.5.2.1.1 pide modelo 3D). Propuesta: requisito E.1.3.2 = `requiere_ingeniero` (o `cumple_parcial`) cuando haya
  muros inclinados estructurales más allá de una tolerancia que decida Sergio.

### a.3 Qué cambiaría en lo implementado (no hecho; decide Sergio)

- `motor/proyecto.py`: nada; `muros_inclinados` ya trae coordenadas, y de ahí salen θ y L.
- `motor/flujo._inclinados`: añadir al resultado el ángulo y el aporte cos² (primero solo **informativo**, como aviso:
  "contaría 0,53 m en X y 3,75 m en Y"); si Sergio lo aprueba, sumarlo a la longitud de la regla 19.2b / E.3.6.4 con
  casos ciegos nuevos (`pieza_inclinados` está aprobada con 12 casos que suponen aporte 0: cambiarían esperados).
- Tolerancia: un muro con θ menor que una tolerancia (p. ej. 5°) se trataría como alineado. **Sin fuente**: decisión.
- Perú: marcar la irregularidad "sistemas no paralelos" (Tabla 12) con el criterio ≥ 30° y ≥ 10 % (este último
  necesita el reparto por rigidez de la parte (b)); si se activa, `global_264` pasa a `no_concluyente` (R = 3 ya no
  es seguro).
- Colombia: E.1.3.2 a `requiere_ingeniero` / parcial (arriba).

---

## (b) ¿Motor FEM simplificado?

### b.1 ¿Hace falta para el alcance de la app?

**No para el Demo Day (5-dic, mañana)** y **no un FEM**. Razones:
- Colombia: viviendas de 1–2 pisos dentro de E.1.1 se verifican por el método empírico del Título E; el Título D es la
  vía con diseño, para cuando un ingeniero la firma. Lo que la app hace hoy es lo que la norma pide al propietario.
- Perú: no hay vía empírica (E.070 2.3) y la E.070 **sí pide análisis** (24.1, 24.5, 26.2, 26.3). Pero el análisis que
  pide no es un FEM: es el **reparto en voladizo con diafragma rígido y torsión** (24.5, pasaje aprobado). Eso es la
  opción 1, no un motor de elementos finitos.
- El propietario no puede aportar los datos que un FEM necesita (f'm medido, Em, rigideces de dinteles y soleras,
  cargas reales) sin inventarlos: un FEM con datos supuestos da números precisos y falsos.

### b.2 Qué exigen las normas si se pide análisis, y qué cubre `global_pe.py`

| Requisito | Fuente | Qué pide | `global_pe.py` (26.4) hoy |
|---|---|---|---|
| Cortante basal y en altura | E.070 24.2 → E.030 arts. 31, 33–36 | V y Fi | Sí (R = 3, Ia = Ip = 1) |
| Reparto en planta por rigidez + torsión | E.070 24.5; E.030 art. 37 (e = 0,05·B) | V por muro | **No** ("sin torsión ni reparto por muro") |
| Rigidez del muro | E.070 24.5 (voladizo), 24.6 (alas 25 % o 6t), 24.7 (Em, Gm = 0,4 Em) | k por muro | No |
| Muro que lleva ≥ 10 % | E.070 19.2 a) (pasaje aprobado) | reforzarlo | No |
| Fisuración (sismo moderado) | E.070 26.2: Ve ≤ 0,55 Vm, por muro y entrepiso | Ve por muro | **No** |
| Agrietamiento diagonal | E.070 26.3: Vm con α = Ve·L/Me ∈ [1/3, 1] y Pg por muro | Ve, Me, Pg por muro | Usa α = 1/3 (decisión de Sergio) y Pg global, no por muro |
| Resistencia global | E.070 26.4: ΣVm ≥ VE | por entrepiso | **Sí**, con cotas mín/máx y zona `no_concluyente` |
| Irregularidad torsional | E.030 Tabla 12: Δmax > 1,3 Δprom (si Δmax > 50 % de 0,005 h) | desplazamientos | No |
| Colombia, distribución | NSR-10 D.5.3.2 → A.3.6.7 (torsión accidental 5 %, A.3.6.7.1) | V por muro | No (Título D no está en el inventario) |
| Colombia, modelo | D.1.4.2: "muros en voladizo empotrados en la base y arriostrados por los diafragmas" | — | — |
| Colombia, cortante | D.10.7.7, ec. D.10.7-18: Vn = (√f'm/12 + Pu/(3Ae))·Amv ≤ √f'm/6·Amv (Titulo-D.pdf pág. 60) | Vu por muro | No |
| Colombia, área mínima | D.10.3.4, ec. D.10.3-1: Am ≥ N·Aa·Ap/20 (Titulo-D.pdf pág. 55) | — | No |

Lo del Título D y del Título A se leyó de las transcripciones `.md` del Drive (las ecuaciones dicen "cotejada" contra
el recorte del impreso), **no de la imagen y no está en el inventario**: no es fuente aprobada.

La zona `no_concluyente` de `global_264` existe porque falta justamente el reparto por muro y el Pg por muro. La
opción 1 cierra la primera mitad; el Pg por muro (áreas tributarias) se puede sacar de `lamina.panos_losa`.

### b.3 Opciones, de menos a más esfuerzo

| | 1. Reparto por rigidez (voladizo + diafragma rígido + torsión), sin FEM | 2. Pórtico equivalente / columna ancha (OpenSees o numpy) | 3. FEM de placas |
|---|---|---|---|
| Requisitos que cubre | PE: 24.5, 19.2 a), 26.2 por muro, α real en 26.3, Tabla 12 torsional (cociente), Tabla 12 no paralelos (10 %); muros inclinados sin regla especial. CO: D.5.3.2 / A.3.6.7.1 y D.10.7.7 si se ingiere el Título D | Lo mismo + acoplamiento por dinteles y soleras (24.5 "acoplado") y deformación por piso | Lo mismo + esfuerzos locales, aberturas reales, alas reales |
| ¿Lo pide la norma para estas casas? | **Sí, es el método de 24.5 y D.1.4.2** | Solo si hay vigas de acoplamiento **diseñadas para comportarse dúctilmente** (24.5); en estas casas no las hay | No |
| Datos del propietario | Ninguno nuevo: plano, t, h, tipo de ladrillo (ya se piden); `cargas` para Pg (ya existe en 26.4) | + secciones de dinteles y soleras (la app las propone), Ec/Em | + todo lo anterior; además, decisiones de malla que el propietario no puede juzgar |
| Supuestos de método (sin norma) | f = 1,2; machones a altura completa; centro de masas = centro del rectángulo; piso por piso | + brazos rígidos, inercia de la viga, agrietamiento | + malla, Em constante, sin agrietamiento ni no linealidad |
| Riesgo | Bajo: álgebra 3×3 por piso, verificable a mano | Medio: resultados sensibles a supuestos de modelado no normativos | Alto: precisión aparente; validar contra 1 y 2 cuesta más que construirlo |
| Horas (Claude, con casos ciegos) | Prototipo: hecho (≈ 3 h). Método PE con 26.2/26.3 por muro y casos ciegos: 10–14 h. Pg tributario: +6 h. CO con Título D: +6 h de ingesta/cotejo de pasajes +8 h | 20–30 h (`openseespy` está instalado) + validación cruzada contra la opción 1 | 60 h o más |

### b.4 Recomendación

**Opción 1, después del Demo Day, primero solo en Perú.** Argumento técnico: (i) es literalmente el método que
autoriza la E.070 24.5 (y el D.1.4.2 en Colombia), así que cada resultado se puede citar; (ii) con diafragma rígido
—que la app ya exige con anillos y losa— el reparto 3-GDL es exacto para muros en voladizo, y un FEM solo cambia el
resultado por acoplamiento o por alas, que la norma trata aparte (24.5, 24.6); (iii) no pide datos nuevos al
propietario; (iv) resuelve los muros inclinados sin regla inventada: su rigidez se proyecta con cos²θ dentro del
mismo cálculo, y da el 10 % de la Tabla 12; (v) se valida con cálculos a mano, como el resto del motor.

Para el Demo Day: dejar los inclinados como están (no suman) y, como mucho, mostrar el aporte cos² como aviso.

**Prototipo** (`reparto_rigidez.py`): autoprueba con caso a mano (4 muros iguales, Vy con e = 0,3 m → 0,518 / 0,024,
Δmax/Δprom = 1,036), rigidez a mano (L = 1, t = 0,12, h = 2,4 → 1/520,8), proyección cos² y suma de componentes = V.
Aplicado al ejemplo «dos» / «diag» (6 × 8 m, t = 0,12, h = 2,4):

| | Δmax/Δprom X | Δmax/Δprom Y | Machones con ≥ 10 % | Inclinado |
|---|---|---|---|---|
| «dos» piso 1 | 1,120 | 1,084 | X 3/14, Y 5/14 | — |
| «dos» piso 2 | **1,290** | 1,050 | X 4/9, Y 4/9 | — |
| «diag» piso 1 | 1,124 | 1,109 | X 4/15, Y 6/15 | toma 5,8 % en X y 15,5 % en Y; a 20,6° del eje Y |

Hallazgo del prototipo: el piso 2 en X queda en 1,29, justo bajo el 1,3 de la E.030 (y sobre el 1,2 del tipo 1aP de
la NSR-10, no verificado); falta el filtro de 50 % del desplazamiento permisible, que necesita V y Em absolutos.

---

## Decisiones que necesita Sergio

1. Contar el inclinado con **L·cos²θ** (propuesta), con L·|cosθ|, o seguir en 0. Y si solo aviso o también suma.
2. Tolerancia angular para tratar un muro como alineado (sin fuente; propuesta 5°).
3. E.030 Tabla 12 "< 30°": ¿ángulo contra la dirección de análisis más próxima? (lectura de Claude).
4. Colombia con inclinados estructurales: E.1.3.2 `requiere_ingeniero` o `cumple_parcial`.
5. Si se activa "sistemas no paralelos" en Perú: ¿`global_264` a `no_concluyente`, o R = 3 × 0,90?
6. Opción 1 después del 5-dic: aprobar los supuestos S1–S4 del prototipo (f = 1,2; machones a altura completa;
   centro de masas al centro; e = 0,05·B) y escribir casos ciegos.
7. Ingerir los pasajes del Título D (D.1.4.2, D.5.3.2, D.10.3.4, D.10.7.7) y del Título A (A.3.6.7.1, Tabla A.3-6)
   con verificación contra imagen, si se quiere la parte de Colombia.
