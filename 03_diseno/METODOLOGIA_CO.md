# Metodología empírica del Título E — auditoría de cobertura (Colombia)

**30-nov-2026.** Auditoría de Claude, a pedido de Sergio. Alcance: **solo Colombia** (NSR-10 Título E, lo aplicable del Título A, D.092/2011, D.340/2012, D.945/2017 y actas citadas en el proyecto). No se mezcla Perú.

**Fuentes revisadas:** pasajes `04_reglas/pasajes/` (`CO_TituloE_E.3.6.4`, `DETALLES_CO`, `DETALLES2_CO`, `METODOS_CO` y las entradas CO de `NOTAS_complementarios` y `SET_complementarios`); reglas `04_reglas/CO/*.yaml`; `motor/motor.py`, `motor/metodos.py`; salida de `python -I -X utf8 motor/puerta.py` (30-nov); `03_diseno/MATRIZ_COBERTURA_CO.csv`, `NORMATIVA_APLICABLE_CO.md`, `COTEJO_NSR10_E.md`, `DETALLES_CONSTRUCTIVOS.md` y las notas-tema; fragmentos `02_corpus/fragmentos/NSR10-TituloE.jsonl` para encontrar los numerales que no tienen pasaje.

**Regla de esta tabla:** toda cifra se copia de un pasaje **aprobado**. Si un numeral no tiene pasaje, la cifra se marca **no verificada** y no se transcribe como valor normativo.

## 0. Estado de partida (salida de la puerta, 30-nov)

| Pieza | Estado |
|---|---|
| `R-CO-NSR10-E.3.6.4` (longitud mínima, Mo) | **LIBERADA** (incluye los controles de alcance A.1.3.11, pisos, municipio, tipo de cubierta y unidades) |
| `R-CO-NSR10-E.4.3.3` (ubicación de columnas) | BLOQUEADA: borrador, sin motor; C-C1 decidida, C-C2 a C-C6 abiertas; `TC-COLUMNAS.yaml` sin llenar |
| `R-CO-NSR10-E.4.4.3` (anillos de vigas de amarre) | BLOQUEADA: borrador, sin motor; C-D1 a C-D4 abiertas; `TC-DIAFRAGMA.yaml` con 7 pruebas; prototipo `bordes_libres()` fuera de `motor/` (en `05_demo/plano_usuario_12x10/revisar.py`) |
| Métodos CO liberados | `co_simetria_E362`, `co_mismo_plano_E363`, `co_separacion_columnas_E433`, `co_continuidad_E13411` |
| Métodos CO **escritos pero no liberados** (sin pruebas en TC-METODOS) | `co_espesor_E35`, `co_altura_libre_E351`, `co_longitud_libre_E352`, `co_aberturas_E34` |
| Filas aprobadas del A-4 | 2 de 1.123: Villavicencio (50001, Aa 0,35) y Tumaco (52835, Aa 0,45) |
| Agregador "verificación completa / incompleta" | **No existe.** El motor devuelve el resultado de cada regla o método por separado; nada lista los requisitos que quedaron sin evaluar |

## 1. Leyenda

**Tipo:** `ALC` alcance o aplicabilidad · `GEO` chequeo empírico sobre la planta o la tabla de muros · `ESP` especificación empírica (mínimos que la app prescribe y dibuja; no se "verifica" con la planta) · `CAL` requiere cálculo · `REM` remite a otro Título o a un ingeniero · `OBRA` procedimiento constructivo (lista de chequeo de obra).

**Estado en la app:** **C** cubierto (regla o método liberado) · **P** parcial (borrador, método sin liberar, filtro con datos declarados o datos sin aprobar) · **S** sin cubrir (solo pasaje o nota, o nada).

## 2. Tablas por elemento

### 2.1 Alcance y amenaza sísmica

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| A1 | A.1.3.11 (D.945/2017) | `Decreto-945-2017#A.1.3.11` (aprobado) | Casas de 1 y 2 pisos del grupo de uso I que no formen parte de programas de **cinco o más** viviendas ni tengan o superen **2000 m²** construidos en conjunto; sin supervisión técnica independiente | ALC | **C** (control `alcance_titulo_E` dentro de la regla E.3.6.4, decisión C5) | `viviendas_programa`, `area_construida_conjunto_m2` | El control vive solo dentro de E.3.6.4; un agregador debería aplicarlo una vez para todos los requisitos |
| A2 | E.1.1.1.1 (D.945/2017) | `Decreto-945-2017#E.1.1.1.1` (aprobado) | "programas de máximo 5 viviendas y menos de 2000 m²" (contradice A.1.3.11 en 5 exactas) | ALC | **C** (C5: rige A.1.3.11; no citar "máximo 5" sola; Acta 197) | — | — |
| A3 | A.1.3.11 / E.1.1.1.1 | ídem | 1 y 2 pisos | ALC | **C** (`pisos_en_alcance`) | `N` | — |
| A4 | Grupo de uso I (A.2.5.1.4) | **sin pasaje** de A.2.5.1.4 | Actas 124, 171, 193: sin uso mixto ni multifamiliar | ALC | **P** (solo advertencia `uso_fuera_grupo_I`, C6) | `usos_otros`, `multifamiliar` | A.2.5.1.4 no tiene pasaje |
| A5 | A.2.2.3 + Apéndice A-4 (+ D.092/2011, D.945/2017) | `NSR10-TituloA#A.2.2.3` (aprobado) | Aa por municipio, del A-4 (`TAB-CO-A4.csv`) | ALC | **P**: regla liberada, pero **2 de 1.123** filas aprobadas | municipio + departamento | Aprobar las filas de las ubicaciones de la demo (Villavicencio ya está) |
| A6 | Tabla E.3.6-1 | `NSR10-TituloE#Tabla-E.3.6-1` (aprobado) | Mo: Aa 0,40 → 33,0; 0,35 → 30,0; 0,30 → 25,0; 0,25 → 21,0; 0,20 → 17,0; 0,15 → 13,0; 0,10 → 8,0; 0,05 → 4,0 | GEO | **C** (Aa 0,45/0,50 → 38,0/42,0 extrapolados, resultado `condicionado`, C2) | — | 42,0 sin prueba propia; Acta 195 (Fa/Fv) no extrapola |
| A7 | Nivel de amenaza (alta, intermedia, baja) | Agrupación de la Tabla E.3.6-1 (aprobada): alta 0,25–0,40; intermedia 0,15–0,20; baja 0,05–0,10 | Se necesita para la Tabla E.3.5-1 | ALC | **P** (`co_espesor_E35` recibe el nivel a mano; no hay mapeo Aa → nivel) | — | Decidir el nivel para Aa 0,45–0,50 (fuera de la tabla; por extensión "alta", sin pasaje) |
| A8 | Solo obra nueva | Acta 200 (sin pasaje): ampliaciones por A.10 | — | ALC | **S** | ¿obra nueva o ampliación? | Pregunta de entrada + derivación |
| A9 | Quién diseña y firma | Ley 400 y actas 161/186 (sin pasaje) | — | REM | **S** (criterio: derivar, no afirmar) | — | Abierto en CLAUDE.md |

### 2.2 Suelo y cimentación

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| C1 | E.2.1.1 investigación mínima (apique) | **sin pasaje** | Cifras **no verificadas** (el fragmento habla de apiques por unidades/área y profundidad; actas 177, 195, 197, 200, 186) | REM | **S** | número de viviendas, área | Redactar pasaje E.2.1.1; hoy la app solo puede derivar |
| C2 | E.2.1.2 estudio geotécnico (Título H) | **sin pasaje** | Casos que exigen estudio (pendiente, compresibilidad, expansividad, colapsabilidad, remoción en masa…): **no verificados** | REM | **S** | preguntas de suelo y pendiente | Redactar pasaje E.2.1.2: es la puerta de salida del método empírico por suelo |
| C3 | E.2.1.3 / E.6.2.1 limpieza y adecuación | E.2.1.3 **sin pasaje**; `NSR10-TituloE#E.6.2` (aprobado) | Retirar escombros, material vegetal, suelo suelto; mejoramiento compactado en capas no mayores de 150 mm ni menores de 100 mm | OBRA | **S** (solo nota) | — | — |
| C4 | E.2.1.4 sistema de cimentación | `NSR10-TituloE#E.2.1.4` (aprobado) | Vigas en anillos aproximadamente rectangulares; **una viga de cimentación por cada muro estructural**; ningún elemento discontinuo | GEO/ESP | **S** (solo nota) | tabla de muros (estructurales) | Con la planta confirmada la malla se genera directa; falta código |
| C5 | E.2.1.5 viga intermedia | `NSR10-TituloE#E.2.1.5` (aprobado) | Si un anillo tiene largo/ancho **> 2** o dimensiones interiores **> 4,0 m**: viga intermedia, mínimo **200 × 200 mm**; intersecciones monolíticas; ganchos de 90° en la cara exterior del elemento transversal terminal | GEO | **S** | planta (anillos) | Chequeo determinista sencillo; Acta 133: solo en cimentación, no en entrepiso |
| C6 | E.2.2.1 + Tabla E.2.2-1 | `NSR10-TituloE#E.2.2.1` (aprobado) | Mampostería: **1 piso 250 × 200 mm, 4 N.º 3 (10M)**; **2 pisos 300 × 300 mm, 4 N.º 4 (12M)**; fy 420; estribos N.º 2 a 200 mm, fy 240; anclaje de muros N.º 3 ("fy 412" en el texto literal); f'c 17 MPa; refuerzo superior e inferior y estribos en toda la longitud | ESP | **S** (solo nota) | `N` | Generador de secciones. Ojo: "fy 412" y f'c 17 (vs 17,5 de E.4.2.1) son literales; no corregir sin decisión de Sergio |
| C7 | E.2.2.2 cimientos excéntricos | `NSR10-TituloE#E.2.2.2` (aprobado) | Permitidos con medianería o junta sísmica, con los mismos mínimos | ESP | **S** | ¿colinda con vecino? | El texto remite a "E.2.2.2" (a sí mismo); lectura obvia: E.2.2.1. Decisión de Sergio |
| C8 | E.2.2.3, E.2.2.3.1 terreno inclinado | `NSR10-TituloE#E.2.2.3` (aprobado) | Cortes/contención → Título H; pendiente **> 20 %**: pilares circulares en las esquinas del borde inferior, a **≤ 5 m** entre centros, anclados **≥ 1 m**; canastilla 4 N.º 4 de **150 × 150 mm** que penetra **≥ 500 mm** | ESP/REM | **S** | pendiente del lote | Falta la pregunta de pendiente en la entrada |
| C9 | E.2.2.5 contrapiso | `NSR10-TituloE#E.2.2.5` (aprobado) | Contrapiso aislado del sobrecimiento, no conectado a la cimentación | ESP | **S** | — | Nota de plano |
| C10 | E.2.3.1 instalaciones | `NSR10-TituloE#E.2.3.1` (aprobado) | Tubería sobre la malla, a través del sobrecimiento o debajo con **> 100 mm** libres; nunca empotrada en vigas de cimentación | ESP | **S** | — | Nota de plano |
| C11 | E.2.4.1 juntas de cimentación | `NSR10-TituloE#E.2.4` (aprobado) | Juntas a distancias **no mayores de 30 m** (salvo estudio del Título H) | GEO | **S** | dimensiones de la planta | Trivial en viviendas de 1–2 pisos |
| C12 | E.2.4.2 cimiento de divisorios | `NSR10-TituloE#E.2.4` (aprobado) | Divisorios sobre cimentación similar, con las dimensiones de un piso | ESP | **S** | muros divisorios | Generador |
| C13 | Recubrimiento | `NSR10-TituloE#E.6.2` (aprobado, E.6.2.3) | Armaduras separadas del suelo **≥ 50 mm** (seco) o **≥ 75 mm** (húmedo); tolerancia **10 mm**. El Título E **no** fija recubrimiento de columnas ni vigas | ESP | **S** | suelo seco o húmedo | Recubrimientos de C.7.7 (Acta 150) **sin pasaje**: Título C no está en el corpus (sí en el Drive) |
| C14 | Ganchos estándar y traslapos | E.2.1.5, E.4.3.1, E.4.4.1, E.6.5.2 piden gancho de 90° y permiten traslapo; **ninguna longitud** en el Título E | — | REM | **S** | — | Longitudes del Título C: **no verificadas** (Título C sin pasajes) |

### 2.3 Sobrecimiento

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| SC1 | E.2.2.4 | `NSR10-TituloE#E.2.2.4` (aprobado) | Fondo de la viga de cimentación **≥ 500 mm** bajo el acabado del 1.er piso; sobrecimiento de mampostería confinada/reforzada o de concreto que sobresalga **mínimo 80 mm**; anclado a la cimentación con barras; si es de mampostería, rematado con viga de amarre (diafragma del contrapiso, E.4.4) | ESP | **S** (solo nota) | — | Generador de corte de cimentación |
| SC2 | E.2.2.4.1 | ídem (aprobado) | Pendiente **> 5 %**: sobrecimiento de altura constante en muros paralelos a las curvas y escalonado en los perpendiculares; nunca vigas con fondo inclinado | ESP | **S** | pendiente del lote | Pregunta de pendiente |
| SC3 | E.2.2.4.2 | ídem (aprobado) | Suelo competente a **> 700 mm**: ciclópeo **≥ 300 mm** de ancho y **≥ 200 mm** de alto; piedra ≤ mitad del ancho y **≤ 250 mm**; piedra **≤ 40 %** del volumen | ESP | **S** | profundidad del suelo firme (del apique) | Depende de C1 |
| SC4 | E.6.3.1 (a) | `NSR10-TituloE#E.6.3.1-E.6.3.2` (aprobado) | Mortero de la primera hilada y remate de la hilada madrina con impermeabilizante integral | OBRA | **S** | — | Nota de plano |

### 2.4 Muros

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| M1 | E.3.1.1, E.3.1.2 | `NSR10-TituloE#E.3.1.1-E.3.1.2` (aprobado) | Estructural = continuidad vertical desde la cimentación hasta el diafragma superior del nivel, sin aberturas, confinado | GEO | **P** (filtro por banderas declaradas en E.3.6.4) | `confinado`, `continuo_desde_cimentacion`, `tiene_abertura` por muro | Las banderas no se deducen de la geometría; las declara el usuario |
| M2 | E.3.2.1 unidades | `NSR10-TituloE#E.3.2.1` (aprobado) | Concreto (NTC 4026, NTC 4076), arcilla (NTC 4205), sílico-calcáreas (NTC 922) | ESP | **S** | tipo de unidad | Pregunta + nota "pida la ficha NTC" |
| M3 | E.3.3.1 mortero | `NSR10-TituloE#E.3.3.1` (aprobado) | **7,5 MPa** a 28 días (cilindros 75 × 150 mm); dosificación cementante:arena **no inferior a 1:4** en volumen | ESP | **S** | — | Nota de plano |
| M4 | E.3.5.3 + Tabla E.3.5-1 | `NSR10-TituloE#E.3.5` (aprobado) | Espesor nominal mínimo (mm), sin pañetes: alta **110 / 110 / 100**; intermedia **100 / 110 / 95**; baja **95 / 110 / 95** (1 piso / 2 pisos 1.er nivel / 2 pisos 2.º nivel) | GEO | **P** (`co_espesor_E35` escrito, **sin pruebas ni liberación**) | `t_n` nominal | Pruebas en TC-METODOS + mapeo Aa → nivel (A7); `TAB-CO-ladrillos-tipicos` no existe |
| M5 | E.3.5.1 altura libre | `NSR10-TituloE#E.3.5.1` (aprobado) | Distancia libre vertical entre diafragmas **≤ 25 t**; con culata, hasta la altura media o hasta la viga de dintel, verificando también hasta el punto más alto de la culata (con cinta de remate) | GEO | **P** (`co_altura_libre_E351` sin liberar) | altura libre por piso, altura de culata | Pruebas; regla para culatas |
| M6 | E.3.5.2 longitud libre | `NSR10-TituloE#E.3.5` (aprobado) | Distancia libre horizontal **≤ 35 t** (entre columnas o muros transversales trabados) | GEO | **P** (`co_longitud_libre_E352` sin liberar) | posición de columnas | Queda cubierto en la práctica por K6 (que incluye 35 t) |
| M7 | E.3.6.4 + E.3.6.7 | `NSR10-TituloE#E.3.6.4`, `#E.3.6.7` (aprobados) | Lmin = Mo·Ap/t por dirección y nivel; Ap según (a)–(d); si no cumple, aumentar muros o análisis por Títulos A y D | GEO | **C** (regla liberada, 11 pruebas) | muros, `area_cubierta`, `area_entrepiso`, `tipo_cubierta`, `t_n`, municipio | Abierto: Ap = área de cubierta o en planta (actas 146, 183) |
| M8 | E.3.6.5 | `NSR10-TituloE#E.3.6.5` (aprobado) | Solo cuentan muros confinados, continuos de cimentación a cubierta y sin aberturas entre columnas | GEO | **C** (filtro de la regla) | banderas por muro | Igual que M1: banderas declaradas |
| M9 | E.3.6.3 | `NSR10-TituloE#E.3.6.3` (aprobado) | Muros en un mismo plano vertical **≤ mitad** de la longitud total de la dirección | GEO | **C** (método liberado) | coordenadas de muros | No integrado en una regla ni en la salida de la app |
| M10 | E.3.6.6 + E.3.6.8 (+ E.1.3.3, E.3.6.2) | `NSR10-TituloE#E.3.6.6`, `#E.3.6.8`, `#E.1.3.3`, `#E.3.6.1-E.3.6.2` (aprobados) | \|[Σ(Lmi·b)/ΣLmi − B/2]/B\| **≤ 0,15**; si no, redistribuir y volver a verificar E.3.6-1 | GEO | **C** (método liberado; b al eje, Lmi con todos los estructurales, rectángulo del 1.er piso) | coordenadas, rectángulo menor | No integrado en una regla |
| M11 | E.1.3.2 | `NSR10-TituloE#E.1.3.2` (aprobado) | Muros en dos direcciones ortogonales; longitudes en las dos direcciones **aproximadamente iguales** | GEO | **S** | — | Sin cifra: solo advertencia posible |
| M12 | E.1.3.4.1.1 continuidad | `NSR10-TituloE#E.1.3.4.1.1` (aprobado; fuera del alcance verificado E.2–E.6, liberado por decisión de Sergio) | Muro del 2.º piso: continuo hasta la cubierta, sin reducir su longitud en más de la mitad de la del 1.º; si L2 > L1 cuenta L1; sin muro debajo no es estructural | GEO | **C** (método liberado, 4 pruebas) | L1, L2, `llega_a_cubierta` | **La regla E.3.6.4 no llama al método**: usa banderas y no recorta L2 a L1 ni aplica la mitad |
| M13 | E.1.3.4.1.2, E.1.3.4.1.3 regularidad | `NSR10-TituloE#E.1.3.4.1.2-E.1.3.4.1.3` (aprobado) | Remite a las figuras A.3-1 (2P, 3P) y A.3-2 (3A) | GEO | **S** | planta y alzado | Figuras A.3-1/A.3-2 **sin pasaje**: límites **no verificados** |
| M14 | E.3.4.1 aberturas | `NSR10-TituloE#E.3.4.1` (aprobado) | Aberturas pequeñas, bien espaciadas, **no en las esquinas**; vanos **≤ 35 %** del área del muro | GEO | **S** (`co_aberturas_E34` no lo revisa) | vanos (ancho, alto, posición) | Agregar al método |
| M15 | E.3.4.2 | `NSR10-TituloE#E.3.4.2-E.3.4.3` (aprobado) | Distancia entre aberturas **> 500 mm** y no menor que la mitad de la dimensión mínima de la abertura | GEO | **P** (`co_aberturas_E34` sin liberar) | posición de vanos | Pruebas |
| M16 | E.3.4.3 | ídem (aprobado) | Vanos reforzados con vigas y columnas alrededor; longitud total de vanos **< mitad** de la longitud del muro | GEO | **P** (método sin liberar; columnas en jambas en la regla borrador, C-C2) | vanos | C-C2 (¿viga bajo alféizar?) |
| M17 | E.3.4.3.1 | ídem (aprobado) | No dejar aberturas continuas en la parte superior junto a columnas (columna corta) | GEO | **S** | ventanas altas | Advertencia cualitativa |
| M18 | E.3.1.4 pérdida de sección | `NSR10-TituloE#E.3.1.4` (aprobado) | Si un muro pierde **más del 50 %** de su sección por una bajante: se considera dos muros, cada uno confinado | GEO | **S** | bajantes dentro de muros | Pregunta de entrada |
| M19 | E.3.1.3, E.5.3.1, E.6.3.4 divisorios | `#E.3.1.3`, `#E.5.3.1-completo`, `#E.6.3.4` (aprobados) | Trabados con muros perpendiculares y diafragmas; adheridos con mortero arriba, abajo y a los lados; paño aislado anclado arriba con refuerzo a tracción | ESP | **S** | muros divisorios | Nota de plano |
| M20 | E.1.3.4.2 adiciones | `NSR10-TituloE#E.1.3.4.2` (aprobado) | Evitar o aislar adiciones en materiales distintos | ALC | **S** | ¿hay adiciones? | Casi todo es de bahareque; prioridad baja |

### 2.5 Confinamiento (columnas, vigas y cintas de amarre)

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| K1 | E.4.1.1 | `NSR10-TituloE#E.4.1.1` (aprobado) | Procedimiento empírico; cualquier variación → todo el diseño por el Título D | REM | **S** | — | Texto de derivación (dentado y grafil: Acta 137) |
| K2 | E.4.2.1 materiales | `NSR10-TituloE#E.4.2.1` (aprobado) | f'c **≥ 17,5 MPa**; acero liso o corrugado, fy **≥ 240 MPa** | ESP | **S** | — | Nota de plano |
| K3 | E.4.3.1 | `NSR10-TituloE#E.4.3.1` (aprobado) | Columnas ancladas a la cimentación (traslapo en la base permitido) y rematadas en la viga de amarre; traslapo en cada nivel; vaciadas después del muro y contra él | ESP | **S** | — | Longitud de traslapo: Título C, **no verificada** |
| K4 | E.4.3.2 sección | `NSR10-TituloE#E.4.3.2-E.4.3.4` (aprobado) | Área **≥ 20 000 mm²**, espesor **igual al del muro** | ESP | **S** | `t` | Derivado: con t = 120 mm, lado ≥ 20 000/120 = 167 mm (12 × 20 cumple) |
| K5 | E.4.3.3 ubicación | ídem (aprobado) | Columnas en los **extremos** de los muros estructurales y en las **intersecciones** con otros muros estructurales | GEO | **P** (regla borrador) | columnas en planta, muros estructurales | C-C2 a C-C6; pruebas TC-COLUMNAS; implementación |
| K6 | E.4.3.3 separación | ídem (aprobado) | Separación **≤ min(35 t; 1,5 h; 4 m)** | GEO | **C** (método liberado) | `t`, `h`, posiciones | C-C3 (qué h) y C-C4 (t nominal) abiertas en la regla |
| K7 | E.4.3.4 refuerzo | ídem (aprobado) | Longitudinal **≥ 4 N.º 3 (10M)** o **3 N.º 4 (12M)**; estribos cerrados **N.º 2 (6M) a 200 mm**, los **primeros seis a 100 mm** junto a los elementos horizontales | ESP | **S** | — | Generador de sección |
| K8 | E.6.3.2 | `NSR10-TituloE#E.6.3.1-E.6.3.2` (aprobado) | Refuerzo vertical anclado con gancho de 90° hasta la cara superior de la viga; la parte superior del gancho a **≤ 50 mm** de la cara superior | ESP | **S** | — | Detalle de nudo |
| K9 | E.4.4.1, E.6.5.2 | `#E.4.4`, `#E.6.5` (aprobados) | Refuerzo de vigas anclado en extremos con ganchos de 90°; vigas vaciadas sobre los muros; todo remate de refuerzo longitudinal en gancho estándar de 90° anclado en el elemento transversal | ESP | **S** | — | Dimensión del gancho: Título C, no verificada |
| K10 | E.4.4.2 + E.1.2 | `#E.4.4`, `#E.1.2-amarres` (aprobados) | Viga de amarre: ancho **= espesor del muro**, área **≥ 20 000 mm²**, altura **≥ 150 mm**; con enchape el ancho puede reducirse hasta **75 mm** manteniendo el área | ESP | **S** | `t` | Derivado: t = 120 → altura ≥ 167 mm |
| K11 | E.4.4.3 ubicación (+ E.1.3.1 b) | `#E.4.4` (aprobado) | Anillos cerrados en las dos direcciones: (a) cimentación; (b) entrepiso (losa maciza **≥ 75 mm** puede reemplazar la viga con su refuerzo dentro); (c) enrase de cubierta, dos opciones | GEO | **P** (regla borrador; 7 pruebas; prototipo fuera del motor) | paños de losa, vigas, vacíos | C-D1 a C-D4; implementación en `motor/` |
| K12 | E.4.4.4 refuerzo | `#E.4.4` (aprobado) | **4 N.º 3 (10M)** en rectángulo si el ancho **≥ 110 mm**; si **< 110 mm** o entrepiso de losa maciza: **2 N.º 4 (12M)** con fy **≥ 420**; estribos **N.º 2 (6M) a 100 mm en los primeros 500 mm** de cada extremo de la luz y **a 200 mm** en el resto | ESP | **S** | `t`, tipo de entrepiso | Generador de sección |
| K13 | E.4.4.4.1 | `#E.4.4` (aprobado) | Viga que además hace de dintel o apoyo de losa → diseño por el Título C + el refuerzo de amarre | REM | **S** | ¿la viga carga losa o vano? | Casi siempre ocurre (dinteles, apoyo de aligerado): la app debe advertir y derivar |
| K14 | E.4.5 cintas | `NSR10-TituloE#E.4.5` (aprobado) | Concreto: altura **≥ 100 mm**, ancho = elemento rematado, **2 N.º 3**; o mampostería en U con **2 N.º 3** o **1 N.º 4** e inyección **≥ 7,5 MPa**; refuerzo anclado en los extremos | ESP | **S** | — | Generador (antepechos, culatas, parapetos) |

### 2.6 Entrepiso

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| E1 | E.5.1.1 | `#E.5.1.1-E.5.1.3` (aprobado) | Cargas del Título B; rigidez de diafragma; **si el entrepiso no trabaja como diafragma, no se puede usar el Título E** | ALC/REM | **S** | tipo de entrepiso | Control `no_aplica` faltante; Título B no está en el corpus |
| E2 | E.5.1.2 (a), (b) | ídem | Losas por el Título C; esfuerzo de contacto de cargas concentradas **≤ 40 %** de la resistencia bruta de las unidades | CAL/REM | **S** | — | Derivar |
| E3 | E.5.1.2 (c), E.5.1.3.1 prefabricadas | ídem | Espesor real del muro **≥ 120 mm**; apoyo **≥ 20 mm**; recubrimiento **≥ 25 mm**, **≥ 7,5 MPa**, reforzado al menos en la dirección transversal; apuntalar; elementos unidos y conectados a las vigas perimetrales | GEO/ESP | **S** | ¿placa prefabricada?, t real | Control simple de t real |
| E4 | E.5.1.3 + Tabla E.5.1-1 | ídem | Maciza: **L/20 · L/24 · L/10**; aligerada (una dirección): **L/16 · L/18,5 · L/8** (simplemente apoyada · un apoyo continuo · voladizo) | GEO/ESP | **S** | luces y apoyos | **Inconsistencia** con Tabla E.5.1-2 (ver E5): decisión de Sergio |
| E5 | E.5.1.4 + Tabla E.5.1-2 maciza | `#E.5.1.4` (aprobado) | Luz 1,0–2,0: **80 mm**, 1 N.º 4 c/300 / 1 N.º 2 c/200 · 2,1–2,5: **100**, N.º 4 c/300 / N.º 2 c/150 · 2,6–3,0: **120**, N.º 4 c/250 / N.º 3 c/250 · 3,1–3,5: **150**, N.º 4 c/250 / N.º 3 c/200 · 3,6–4,0: **180**, N.º 4 c/200 / N.º 2 c/150 arriba y abajo; solo grupo de uso I; luces mayores → Título C; al menos dos muros de apoyo opuestos | ESP | **S** | luz | Ej.: luz 3,0 m → tabla 120 mm, pero L/20 = 150 mm (E4). ¿Cuál rige? |
| E6 | E.5.1.5 + Tabla E.5.1-3 aligerada | `#E.5.1.5` (aprobado) | Torta **20–30 mm** (mortero 1:3, alambrón c/300 o malla 25 mm); placa **50 mm** con N.º 2 c/300; viguetas **≥ 80 mm** a **≤ 600 mm** entre ejes; espesor total por luz: 1,0–2,5 → **150**; 2,6–3,5 → **200**; 3,6–4,5 → **280**; 4,6–5,5 → **350 mm**, con el refuerzo de la tabla; válido solo con muerta de muros y acabados **≤ 1 kN/m²** y viva **1,8 kN/m²** (si no → Título C) | ESP | **S** | luz, uso de la losa, tabiques encima | Pregunta de cargas (E.5.1.5.2.1); mismo cruce con E4 |
| E7 | E.6.4.1–E.6.4.3 | `#E.6.4.1`, `#E.6.4.2` (aprobados) | **≥ 24 h** entre el vaciado de columnas y el de la losa | OBRA | **S** | — | Lista de obra |

### 2.7 Cubierta

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| T1 | E.5.2.1 | `NSR10-TituloE#E.5.2` (aprobado) | Conjunto estable a cargas laterales: anclajes en apoyos y arriostramiento (tirantes, contravientos, riostras) | ESP | **S** | tipo de cubierta | Sin cifra: nota de plano |
| T2 | E.5.2.2 soleras | ídem | Correas ancladas en la solera (viga o cinta de amarre); transfieren cargas verticales y horizontales | ESP | **S** | — | Anclaje: sin cifra en el Título E |
| T3 | E.5.2.3 cubierta de concreto | ídem | Cumple E.5.1; precauciones por radiación solar | ESP | **S** | `tipo_cubierta` | Igual que el entrepiso |
| T4 | E.5.2.4 secciones de correas | **sin pasaje** | Remite a las tablas E.9.2-1 y E.9.2-2 (capítulo de bahareque, fuera del alcance verificado) | ESP | **S** | material de correas | Cifras **no verificadas** |
| T5 | E.4.4.3 (c) enrase y culatas | `#E.4.4` (aprobado) | Dos opciones: vigas a nivel de dinteles + cintas en las culatas, o vigas horizontales en muros sin culata + vigas inclinadas en culatas (verificar E.3.5.1) | GEO | **P** (regla borrador, C-D3 propone excluir cubierta liviana) | geometría de culatas | Para la demo con cubierta liviana falta la regla |
| T6 | E.3.5.1 culatas | `#E.3.5.1` (aprobado) | Culata con cinta de amarre en su remate; altura medida según el caso | GEO | **P** (método sin liberar) | altura de culata | Ver M5 |
| T7 | E.3.6.4 (d) cubierta liviana | `#E.3.6.4` (aprobado) | Ap × **2/3** con cubierta liviana | GEO | **C** (regla liberada, C3) | `tipo_cubierta` | — |
| T8 | E.5.4.1 parapetos y antepechos | `NSR10-TituloE#E.5.4` (aprobado) | Parapeto **≤ 1,5 m**: cinta de remate + columnas a **≤ 3 m** y una en cada extremo; **> 1,5 m** → Título D; antepecho de balcón: columnas en esquinas, extremos y a **≤ 1,5 m** | GEO/ESP | **S** | parapetos, balcones | Chequeo simple |
| T9 | E.6.5.1 | `NSR10-TituloE#E.6.5` (aprobado) | Vigas de amarre, soleras, culatas y anclajes; columnas vaciadas hasta dinteles dejando empalmes o hasta el remate | OBRA | **S** | — | Lista de obra |

### 2.8 Juntas con el vecino y separación sísmica

| # | Numeral | Pasaje (estado) | Cifra o regla (del pasaje) | Tipo | Estado | Dato del propietario | Hueco o decisión |
|---|---|---|---|---|---|---|---|
| J1 | A.6.5.2.3 (c) (D.340/2012) + Tabla A.6.5-1 | `NSR10-TituloA#A.6.5.2.3c`, `#Tabla-A.6.5-1` (aprobados) | Edificaciones de **1 y 2 pisos** aéreos en la colindancia: **no requieren separación sísmica** | ALC | **S** | colinda o no | Mensaje fijo; sin código |
| J2 | E.1.3.4.3.1 (D.092/2011) | `NSR10-TituloE#E.1.3.4.3` (aprobado) | Juntas **sugeridas**: (a) largo/ancho **> 3:1**; (b) pendiente **> 30 %** (sin muros medianeros entre viviendas contiguas; lectura de Sergio: aplica a todas las contiguas); (c) bahareque junto a otros materiales; (d) casas construidas independientemente | GEO | **S** | planta, pendiente, colindancia | Recomendación, **no** incumplimiento (decisión 30-nov); (a) es un chequeo trivial |
| J3 | E.1.3.4.3.2 + Tabla E.1.3-1 | ídem | Junta sugerida = j × altura hasta el caballete; mampostería: j = **0,015** (aberturas > 25 % de fachada) o **0,010** (< 25 %) | ESP | **S** | altura al caballete, % de aberturas en fachada | Generador de recomendación |
| J4 | E.1.3.4.3.3 | ídem | Pueden compartir cimentación, separadas desde el sobrecimiento | ESP | **S** | — | Detalle de junta (ya en el esquema 3D) |

(E.2.2.2 cimiento excéntrico en medianería y E.2.4.1 juntas de cimentación a ≤ 30 m están en C7 y C11.)

## 3. Resumen de cobertura

| Elemento | Requisitos | C | P | S |
|---|---|---|---|---|
| Alcance y amenaza | 9 | 4 | 3 | 2 |
| Suelo y cimentación | 14 | 0 | 0 | 14 |
| Sobrecimiento | 4 | 0 | 0 | 4 |
| Muros | 20 | 5 | 6 | 9 |
| Confinamiento | 14 | 1 | 2 | 11 |
| Entrepiso | 7 | 0 | 0 | 7 |
| Cubierta | 9 | 1 | 2 | 6 |
| Juntas | 4 | 0 | 0 | 4 |
| **Total** | **81** | **11** | **13** | **57** |

De los 57 sin cubrir, **50 ya tienen pasaje aprobado** (falta código o generador); **7 no tienen pasaje**: A8 (obra nueva, Acta 200), A9 (quién firma), C1 (E.2.1.1), C2 (E.2.1.2), C14 (ganchos y traslapos del Título C), M13 (figuras A.3-1/A.3-2) y T4 (tablas E.9.2). Además, C13 (recubrimientos de C.7.7) y E1 (cargas del Título B) tienen pasaje solo en parte.

**Consecuencia:** hoy, para cualquier vivienda en Colombia, la única salida honesta es **"verificación incompleta"**: la app evalúa E.3.6.4 (y, por separado, 4 métodos), pero ninguna pieza dice cuáles de los otros ~70 requisitos quedaron sin evaluar.

## 4. Huecos priorizados para una demo de cimentación a cubierta

1. **Agregador CO de "verificación completa / incompleta".** Una función que recorra esta matriz y devuelva, por requisito: evaluado (con resultado), especificado por la app (ESP), declarado por el propietario, o no evaluado. Debe aplicar una sola vez el alcance (A1–A3) y la condición E.5.1.1 (sin diafragma → no aplica). Sin esto el producto no puede afirmar lo que promete.
2. **Generador de especificaciones mínimas (ESP).** Todo tiene pasaje aprobado y es una búsqueda en tabla por `N` y `t`: Tabla E.2.2-1 (C6), E.2.1.5 (C5), E.2.2.4 (SC1–SC3), E.4.2.1 (K2), E.4.3.2/E.4.3.4 (K4, K7), E.4.4.2/E.4.4.4 (K10, K12), E.4.5 (K14), E.5.1.4/E.5.1.5 (E5, E6), E.1.3.4.3.2 (J3). Necesita pruebas de Sergio como cualquier método.
3. **Columnas y anillos (K5, K11, T5).** Decidir C-C2 a C-C6 y C-D1 a C-D4, llenar `TC-COLUMNAS.yaml`, pasar `bordes_libres()` a `motor/` y liberar ambas reglas. Son los dos chequeos de planta que más se ven en una demo.
4. **Liberar los métodos ya escritos e integrar los liberados.** Pruebas para `co_espesor_E35`, `co_altura_libre_E351`, `co_longitud_libre_E352`, `co_aberturas_E34` (y agregarle E.3.4.1: 35 % y esquinas); mapeo Aa → nivel de amenaza (A7); que la regla E.3.6.4 use `co_continuidad_E13411` (hoy cuenta L2 completo con una bandera) y que E.3.6.3 y E.3.6-2 salgan en el resultado.
5. **Suelo, pendiente y Título C.** Redactar pasajes de E.2.1.1 y E.2.1.2 (la puerta de salida por suelo); agregar a la entrada la pendiente del lote (umbrales 5 %, 20 % y 30 % ya aprobados en SC2, C8, J2); y traer del Título C del Drive los recubrimientos (C.7.7), ganchos y traslapos, sin los cuales los detalles de plano quedan sin cota.
6. **Decisiones normativas pendientes:** (a) Tabla E.5.1-1 contra Tablas E.5.1-2/E.5.1-3 (maciza de 3,0 m: 120 mm en la tabla, 150 mm con L/20); (b) E.2.2.2 que se cita a sí mismo; (c) "fy 412" y f'c 17 MPa de la Tabla E.2.2-1 frente a 17,5 MPa de E.4.2.1; (d) Ap (actas 146 y 183); (e) nivel de amenaza para Aa 0,45–0,50; (f) E.4.4.4.1: casi toda viga de amarre que recibe losa o vano sale del método empírico y debe advertirse.

## 5. Piezas listas para generar planos y detalles constructivos

Todas salen de pasajes aprobados; la app puede dibujarlas como **mínimos** con su `pasaje_id`. Lo que dice "no verificada" debe ir en el plano como "según Título C, a definir por el ingeniero".

| Detalle | Contenido mínimo (del pasaje) | Pasaje | Falta para cotar completo |
|---|---|---|---|
| Viga de cimentación, 1 piso | 250 × 200 mm; 4 N.º 3 (10M) fy 420 arriba y abajo; estribos N.º 2 a 200 mm fy 240; anclaje de muros N.º 3; f'c 17 MPa | `NSR10-TituloE#E.2.2.1` | Recubrimiento lateral (Título C); ganchos |
| Viga de cimentación, 2 pisos | 300 × 300 mm; 4 N.º 4 (12M); resto igual | `NSR10-TituloE#E.2.2.1` | Igual |
| Viga intermedia de cimentación | ≥ 200 × 200 mm cuando largo/ancho > 2 o interior > 4,0 m | `NSR10-TituloE#E.2.1.5` | Refuerzo (no lo da el texto) |
| Corte de cimentación | Fondo ≥ 500 mm bajo piso terminado; sobrecimiento que sobresale ≥ 80 mm, anclado con barras; solado de limpieza de unos 40 mm; acero a ≥ 50 mm (seco) / ≥ 75 mm (húmedo) del suelo; ciclópeo ≥ 300 × 200 mm si el suelo firme está a > 700 mm; contrapiso aislado | `#E.2.2.4`, `#E.6.2`, `#E.2.2.5` | Altura total del sobrecimiento (no fijada) |
| Columna de confinamiento | Espesor = muro; área ≥ 20 000 mm² (t 120 → ≥ 120 × 167 mm); 4 N.º 3 o 3 N.º 4; estribos N.º 2 a 200 mm, 6 primeros a 100 mm en cada extremo; f'c ≥ 17,5 MPa; gancho de 90° a ≤ 50 mm de la cara superior de la viga | `#E.4.3.2-E.4.3.4`, `#E.4.2.1`, `#E.6.3.1-E.6.3.2` | Traslapo en la base y por nivel (Título C) |
| Viga de amarre | Ancho = t; área ≥ 20 000 mm²; altura ≥ 150 mm (t 120 → ≥ 167 mm); 4 N.º 3 si ancho ≥ 110 mm, si no 2 N.º 4 fy 420; estribos N.º 2 a 100 mm en 500 mm de cada extremo y a 200 mm en el resto; ganchos de 90° en extremos | `#E.4.4`, `#E.1.2-amarres` | Si recibe losa o es dintel: Título C (E.4.4.4.1) |
| Cinta de amarre | Altura ≥ 100 mm, ancho = elemento; 2 N.º 3 (o bloque U con 2 N.º 3 / 1 N.º 4, inyección ≥ 7,5 MPa) | `NSR10-TituloE#E.4.5` | — |
| Losa maciza | Espesor y refuerzo por luz (Tabla E.5.1-2), hasta 4,0 m | `NSR10-TituloE#E.5.1.4` | Decisión E4 contra E5 |
| Losa aligerada | Torta 20–30 mm; placa 50 mm con N.º 2 c/300; viguetas ≥ 80 mm a ≤ 600 mm; espesor y refuerzo por luz (Tabla E.5.1-3), hasta 5,5 m, con el límite de cargas | `NSR10-TituloE#E.5.1.5` | Decisión E4 contra E6; cargas reales |
| Parapeto / antepecho | Cinta de remate; columnas a ≤ 3 m (parapeto ≤ 1,5 m) o ≤ 1,5 m (antepecho de balcón) y en extremos | `NSR10-TituloE#E.5.4` | — |
| Junta con el vecino (sugerida) | j × altura al caballete (0,010 o 0,015); cimentación compartida, separación desde el sobrecimiento; cimiento excéntrico en medianería | `#E.1.3.4.3`, `#E.2.2.2` | — |
| Notas generales de plano | Mortero 7,5 MPa, 1:4; unidades NTC; tubería fuera de las vigas de cimentación; divisorios trabados y con cimiento de un piso; 24 h entre columnas y losa | `#E.3.3.1`, `#E.3.2.1`, `#E.2.3.1`, `#E.2.4`, `#E.5.3.1-completo`, `#E.6.4.2` | — |

El esquema 3D (`03_diseno/esquemas_3d/detalles_3d.html`) ya dibuja varias de estas piezas para CO; el generador de especificaciones del hueco 2 sería su fuente única de cifras.
