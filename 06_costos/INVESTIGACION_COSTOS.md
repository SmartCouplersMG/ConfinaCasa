# Costos de materiales y mano de obra en Colombia y Perú — investigación para APU y presupuesto

Fecha de la investigación: 4-dic-2026. La hizo Claude a pedido de Sergio.
**Nada de este documento está aprobado.** Cada cifra lleva su fuente, su fecha y su nivel de confianza.
Los archivos de datos que acompañan a este informe (`precios_insumos.csv`, `dosificaciones.yaml`,
`rendimientos_PE.yaml`, `APU_BORRADOR.yaml`) tienen todas sus filas en `pendiente`.

> **Actualización del mismo 4-dic, después de que Sergio autorizara las dos descargas.** Se bajaron el
> visor de precios del IDU (XLSX, 2,8 MB) y el libro de CAPECO (PDF, 18 MB), los dos en
> `06_costos/_fuentes/` (ignorado por git). Con ellos se cerraron los dos huecos mayores del informe:
> **Colombia ya tiene precios de insumos y de mano de obra** (29 de 40 filas del CSV tienen precio,
> antes eran 11) y **Perú ya tiene rendimientos y cuadrillas por partida** (`rendimientos_PE.yaml`,
> 53 filas; las 16 partidas del APU ya tienen rendimiento de Perú). Las secciones 2.2, 2.4, 5 y 6
> quedaron reescritas con lo leído; lo que sigue abierto se dice en cada una.

## 1. Qué se quiere hacer

La app ya estima cantidades de obra (`app/cantidades.py`, del mismo modelo 3D que los planos):
acero por diámetro y total en kg, concreto en m³ por pieza y piso, área neta de muro en m²,
unidades de bloque y mortero de pega en m³. Falta convertir eso en dinero:

```
presupuesto = Σ ( cantidad_de_obra × precio_unitario )      ← precio unitario = APU
APU         = materiales + mano de obra + equipo y herramienta
materiales  = cantidad por unidad de obra (dosificación / metrado) × precio del insumo
mano de obra= costo diario de la cuadrilla ÷ rendimiento (unidad/día)
```

Las dos entradas nuevas son entonces: **dosificaciones y rendimientos** (técnicos, estables, citables)
y **precios de insumos y jornales** (locales, volátiles, con fecha). Conviene tratarlas por separado,
porque envejecen a velocidades distintas.

## 2. Lo mejor que se encontró, por país

### 2.1 Dosificaciones y metrados — ya están en nuestro corpus

Este fue el hallazgo más útil: no hay que salir a buscarlos. Están en documentos que ya tenemos,
con página, y son del mismo tipo de vivienda que la app evalúa.

**Perú — doc 03, PUCP/SENCICO, Blondet y otros, cartilla de la costa, 2004** (`02_corpus/03_PUCP-SENCICO_Blondet_Costa-2004.pdf`):
- pág. 58: dosificaciones por volumen, en latas, para cimiento ciclópeo, sobrecimiento ciclópeo,
  columnas y vigas, losas y escaleras, falso piso, tarrajeos.
- **pág. 59 y 60: tabla de metrado de materiales por m³ y por m², "incluye el 3 % de desperdicios"**
  (bolsas de cemento, m³ de arena gruesa, m³ de ripio o hormigón, litros de agua, unidades de ladrillo).
  Es literalmente la mitad de materiales de un APU, ya resuelta y pensada para un propietario.

**Colombia — doc 12, AIS/LA RED/FOREC, Manual de construcción… de mampostería, 2001**
(`02_corpus/12_AIS-LARED_Manual-mamposteria-2001.pdf`):
- pág. 21: tabla "Dosificación del Concreto" por volumen (cemento : arena lavada : grava) para bases,
  columnas y vigas, pisos y dinteles; agua en peso = ½ del cemento en peso.
- pág. 24: mortero de pega **nunca inferior a 1:4** (cemento : arena); la cal mejora la mezcla pero no
  reemplaza al cemento (40 kg de cal por 55 galones de agua).
- pág. 28: cimiento de concreto ciclópeo = **60 % de concreto 1:2:3 + 40 % de piedra rajón o media zonga**.

Complementan: doc 13 (Javeriana PROSOFI, 2013, págs. 19 y 24), doc 23 (UNGRD, 2021, págs. 27 y 29:
mortero de pega con resistencia mínima de 7,5 MPa a 28 días) y doc 04 (Confined Masonry Network, 2018,
págs. 34–38: concreto 1:2:3 ≈ 250 kg de cemento/m³ ≈ 15 MPa, mínimo 300 kg/m³ si queda expuesto;
mortero 1:3 = 12 N/mm² y 1:5 = 4 N/mm², y el 1:5 solo si el bloque es de más de 15 cm de ancho).

Las transcripciones candidatas están en `06_costos/dosificaciones.yaml`. **Vienen de la capa de texto
del PDF y varias salieron rotas**, así que hay que verificarlas contra la imagen una por una, como se
hizo con los pasajes de norma. Lo que ya se ve en el texto extraído:

- **Discrepancia del porcentaje de piedra del cimiento ciclópeo:** el doc 12 (pág. 28) y el doc 13
  (pág. 24) dicen **40 %** del volumen; el doc 13 en la pág. 19 dice **aproximadamente 30 %**; la
  cartilla peruana (doc 03, pág. 58) usa **30 % de piedra grande** en el cimiento y **25 % de piedra
  mediana** en el sobrecimiento. Cambia el consumo de cemento en el cimiento, que es la partida más
  grande en volumen de la casa. Hay que decidir qué valor usa la app en cada país.
- **El desperdicio citado es 3 %** (doc 03, pág. 59), y `cantidades.py` usa **5 %** como supuesto
  rotulado. Conviene o adoptar el 3 % citado o dejar el 5 % diciendo que es más conservador.

### 2.2 Rendimientos de mano de obra — resuelto en Perú, abierto en Colombia

**Perú: resuelto.** El libro de CAPECO (*Costos y Presupuestos en Edificación*, 8.ª ed., Ing. Jesús
Ramos Salazar, Colección del Constructor n.º 29) trae la tabla **II.2.4 "Rendimientos promedios de mano
de obra para obras de edificación en las provincias de Lima y Callao"** (págs. 85–88 del impreso), con
rendimiento diario **de cuadrilla** y la composición de la cuadrilla por partida. Está transcrita
completa en `06_costos/rendimientos_PE.yaml` (53 filas, candidatas, sin aprobar). Los cuatro
rendimientos que faltaban para esta casa:

| Partida | Rend. diario (8 h) | Cuadrilla (capataz/operario/oficial/peón) |
|---|---|---|
| Columnas (vaciado) | 10,00 m³ | 0,2 / 2 / 2 / 10 |
| Vigas y losas macizas (vaciado) | 20,00 m³ | 0,2 / 2 / 2 / 10 |
| Losa aligerada (vaciado) | 25,00 m³ | 0,3 / 3 / 2 / 11 |
| Fierro: habilitación | 250 kg | 0,1 / 1 / 1 / — |
| Fierro: colocación | 250 kg | 0,1 / 1 / 1 / — |
| Encofrado de columna típica: encofrado | 10,00 m² | 0,1 / 1 / 1 / — |
| Encofrado de viga típica: encofrado | 9,00 m² | 0,1 / 1 / 1 / — |
| Encofrado de losa aligerada: encofrado | 12,00 m² | 0,1 / 1 / 1 / — |
| Muro de K.K. de canto | 8,00 m² | 0,1 / 1 / — / 0,5 |
| Tarrajeo interior (tarrajeo) | 20,00 m² | 0,1 / 1 / — / 0,5 |

Tres cosas que hay que tener presentes al usarlos:
- **Es rendimiento de cuadrilla, no de un obrero.** 10 m³/día de columnas los hacen 15 personas. Para
  una vivienda de autoconstrucción hay que escalar cuadrilla y rendimiento juntos, no tomar el número suelto.
- **Habilitación, encofrado y desencofrado son partidas separadas** y se suman; lo mismo habilitación y
  colocación del acero (250 + 250 kg/día). Para los 1.088 kg de la casa de ejemplo son unos 8,7 días de cuadrilla.
- **El curado va aparte** en todas las partidas de concreto armado (p. ej. columnas, 20 m³/día con 1 peón).

El mismo libro cerró dos asuntos más:
- **Tabla II.1.9 de desperdicios** (pág. 71 del PDF): concreto 5 %, **mortero 10 %**, ladrillo de muro 5 %,
  acero 3 % (3/8") a 10 % (1"). `app/cantidades.py` usa 5 % parejo: coincide en concreto y ladrillo, queda
  del lado seguro en acero, y **al mortero no le aplica desperdicio, que según esta tabla es el más alto de todos**.
- **BUC confirmado desde el libro** (pág. 75): operario 32 %, oficial y peón 30 %; CONAFOVICER 2 % del
  jornal básico, retenido *al trabajador* (no es costo del empleador, no va en el APU).

**Límite de edición.** El ejemplar es de ~2003: la pág. 74 cita el IES vigente "hasta el 31 de diciembre
de 2003". Los rendimientos y los aportes unitarios de materiales son datos técnicos estables y se usan;
**los porcentajes legales de esa edición (EsSalud, SCTR, IES) no se pueden tomar como vigentes.**

**Colombia: sigue abierto.** El visor del IDU trae 3.190 filas de APU, pero **todas son de obra vial y
espacio público** (excavación manual para redes, concreto de 3.000 psi para redes, sardineles): ninguna
es de vivienda de mampostería confinada, y por eso no da rendimientos aprovechables para esta casa. Lo
que sí da el IDU es el **precio de la mano de obra ya con prestaciones** (§2.4), que es la mitad del
problema. Queda pendiente el rendimiento: o se adoptan los peruanos declarándolo, o se busca una lista
departamental (p. ej. la del Meta, que es la que corresponde a Villavicencio).

### 2.3 Perú — jornales y precios

**Mano de obra (régimen especial de construcción civil).** Perú sí tiene tabla nacional, lo que hace
el cálculo mucho más defendible que en Colombia. Jornales básicos por día de 8 horas, vigentes del
1-ene-2026 al 31-dic-2026, del convenio colectivo CAPECO–FTCCP, que las fuentes atribuyen a la
**R.M. 197-2025-TR**: **operario S/ 89,30 · oficial S/ 69,75 · peón S/ 62,80** (aumento del pliego:
+2,00 / +1,25 / +1,15). **BUC** (Bonificación Unificada de Construcción): 32 % del jornal para el
operario, 30 % para oficial y peón.
*Advertencias:* no se cotejó contra El Peruano; hay sitios que publican jornales distintos
(S/ 72,40 / 60,20 / 54,10) que no cuadran con la tabla; el factor de leyes y beneficios sociales
aparece entre 1,48 y 1,60 según la fuente, y el 113 % que se cita clásicamente no se pudo verificar;
faltan CONAFOVICER (2 % del básico, a cargo del trabajador) y SENCICO (0,2 % de la facturación, a
cargo del empleador). **Para 2027 todavía no hay tabla**: se negocia a fines de 2026.

**Precios de materiales.** La fuente oficial es la serie **"Precios Promedio de Materiales de
Construcción" del MVCS** en gob.pe. El portal devuelve HTTP 418 a clientes automáticos: hay que
abrirlo en un navegador normal. Los valores que la prensa cita de esa serie (Gestión, 12-ago-2026):

| insumo | enero 2026 | junio 2026 |
|---|---|---|
| cemento, bolsa de ~42,5 kg | S/ 30,40 | S/ 31,26 |
| ladrillo King Kong, millar | S/ 826 | ~S/ 982 |
| ladrillo para techo, millar | S/ 2 400 | S/ 3 084 |

**Índice de Precios de Materiales de Construcción del INEI** (verificado: se leyó el boletín de
setiembre de 2026, pág. 16; base diciembre 2013 = 100; ámbito Lima Metropolitana). Setiembre:
+0,57 % mensual, **+3,90 % acumulado enero–setiembre**, +2,96 % en doce meses. Por grupo, con su
ponderación en la canasta:

| grupo | pond. % | set. % | ene–set. % | 12 meses % |
|---|---|---|---|---|
| Aglomerantes | 25,84 | 0,01 | 2,63 | 2,33 |
| Metálicos | 21,57 | 2,16 | 1,00 | −2,39 |
| Estructuras de concreto y armazones | 9,75 | 0,37 | 6,04 | 5,51 |
| Tubos y accesorios de plástico | 8,86 | 0,33 | 4,93 | 4,91 |
| Mayólicas y mosaicos | 7,81 | −0,06 | 0,26 | 0,19 |
| Suministros eléctricos | 7,78 | −0,23 | 0,95 | −0,67 |
| Agregados | 6,06 | 0,48 | 5,63 | 6,17 |
| Maderas | 6,04 | 0,47 | 5,27 | 5,95 |
| **Ladrillos** | 5,14 | 0,94 | **24,18** | **24,21** |
| Vidrios | 1,15 | −0,04 | −2,89 | −5,64 |
| **Total** | 100,00 | 0,57 | 3,90 | 2,96 |

**Hallazgo que hay que mostrarle al propietario: el ladrillo subió 24,2 % en nueve meses.** Un
presupuesto hecho con precios de enero se queda corto en la partida de mampostería. En el mismo mes
las varillas de construcción subieron 3,9 %, la arena 1,0 %, y la piedra y el hormigón 0,4 %.

**Para reajustar precios viejos** están los **Índices Unificados de Precios de la Construcción (IUPC)**
del INEI: resolución jefatural mensual en El Peruano, 13 áreas geográficas, base diciembre 2025 = 100,
obligatorios para el reajuste de obra pública por fórmula polinómica. Octubre 2026: R.J. 244-2026-INEI;
setiembre: R.J. 216-2026-INEI (15-oct-2026); agosto: 200; julio: 187; junio: 171; mayo: 149; febrero: 072;
enero: 051. No se leyeron los cuadros.

**Para verificar el total** sirven los **Valores Unitarios Oficiales de Edificación** del MVCS, en S//m²
de área techada por categorías (muros y columnas, techos, pisos, puertas y ventanas, revestimientos,
baños, instalaciones), con cuadros separados para Lima y Callao, costa, sierra y selva:
**R.M. 277-2025-VIVIENDA** (30-oct-2025) para el ejercicio 2026 y **R.M. 413-2026-VIVIENDA** para 2027.
Son la base del autovalúo, así que son un piso de referencia, no un precio de mercado. No se leyeron
los montos.

**Otro contraste útil:** el Bono Familiar Habitacional de Techo Propio en construcción en sitio propio
de 2026 es de **S/ 33 000** (6 UIT), con montos mayores en sierra y selva (una guía da S/ 38 610; otra,
S/ 36 960 para Puno y Cusco) y S/ 41 250 si hay un integrante con discapacidad; convocatoria por
R.M. 102-2026-VIVIENDA, 14 880 bonos, ingreso familiar máximo S/ 2 706 y ahorro mínimo S/ 2 475.
Eso es lo que el Estado considera que cuesta un módulo básico: si el presupuesto de la app se aleja
mucho de ese orden de magnitud, algo está mal. Cifras de prensa y guías, no del reglamento operativo.

### 2.4 Colombia — jornales y precios

**Mano de obra.** Colombia **no tiene** un régimen laboral especial de construcción con tabla de
jornales como el peruano: el jornal es de mercado y hay que construirlo desde el salario mínimo más el
factor prestacional. Datos verificables:
- Salario mínimo 2026: **$1 750 905/mes** (Decreto 1469 de 2025), auxilio de transporte **$249 095**
  (Decreto 1470 de 2025); salario mínimo diario $58 363.
- *Lío jurídico que conviene conocer:* el Consejo de Estado suspendió provisionalmente el Decreto 1469,
  el Gobierno dictó el **Decreto 0159 del 19-feb-2026** con el mismo valor, y después se revocó la
  suspensión. **El monto no cambió**, pero el decreto que se cita sí. Confirmar el vigente antes de
  escribirlo en un documento.
- **Jornada:** la Ley 2101 de 2021 y la Ley 2466 de 2025 bajan la jornada de 44 a 42 horas. El IDU
  reconoce explícitamente un ajuste por eso en sus precios de mano de obra de 2026, así que **afecta el
  costo-hora y por tanto todos los APU de 2026**.
- Factor prestacional: las fuentes dan entre 1,52 y 1,58, con ARL de construcción (clase IV o V, 6,96 %)
  como el renglón que más mueve la cifra. **Ninguna fuente oficial.** Hay que calcularlo renglón por
  renglón o tomarlo del visor del IDU.

**Mano de obra, con cifra: el IDU la publica con prestaciones incluidas.** De la hoja `Inusmos` del
visor descargado (grupo SUELDOS Y JORNALES, Actualización 2026-I):

| Código | Insumo | Precio |
|---|---|---|
| 6088 | Tarifa jornal **oficial** (incluye factor de prestaciones) | **$121.212/jornal** |
| 6087 | Tarifa jornal **ayudante** (incluye factor de prestaciones) | **$97.414/jornal** |
| 7050 | Tarifa hora oficial | $17.317/hora |
| 7057 | Tarifa hora ayudante | $13.917/hora |
| — | Tarifa mes SMMLV / auxilio de transporte | $1.750.905 / $249.095 |

Las dos categorías dan **7,0 h por jornal** (121.212/17.317 = 7,00 y 97.414/13.917 = 7,00), que es
exactamente la jornada de la Ley 2101 (42 h en 6 días). Esto **reemplaza la necesidad de estimar el
factor prestacional**: el IDU ya lo aplicó.

**Precios de insumos leídos del mismo archivo** (2.736 insumos; Bogotá, con IVA salvo aviso):
cemento gris **tipo III** bulto de 50 kg **$32.600**; acero figurado n.º 3 **$4.657/kg** (n.º 4 a 7
$4.665, n.º 8 $4.701); malla electrosoldada $6.069/kg; alambre recocido n.º 18 $5.711/kg; arena lavada
de peña **$90.566/m³** (de peña $82.110, de río $133.130); triturado 3/4" y gravilla 1/2" **$99.960/m³**;
rajón ≥ 12" **$61.285/m³** (de 6" a 12" $72.901); **bloque n.º 5 $1.450/un**; cal hidratada $1.355/kg;
agua $28/litro; formaleta en madera $12.964 por m² **y mes de alquiler**; mezcladora de 1,5 bultos con
combustible $74.066/día; concreto premezclado 21 MPa $603.117/m³ (14 MPa $564.303, 17 MPa $599.299),
útil como tope contra el concreto hecho en obra. Todos están en `precios_insumos.csv` con su código.

*Dos salvedades sobre estos precios:* el único cemento del listado es **tipo III, de alta resistencia
inicial**, que no es el de uso general de una vivienda; y el bloque n.º 5 del IDU no dice marca, así que
no se puede afirmar que sea el de Santafé que usa la app.

Portal de origen: "Portafolio Componente Económico"
(https://www.idu.gov.co/page/siipviales/economico/portafolio):
- *Visor de Precios Unitarios de Referencia 2026-I Fase II más Mano de Obra Ley 2101 de 2021*,
  publicado el 04-sep-2026, último ajuste 21-oct-2026 (el nombre del archivo dice 27-10-2026). XLSX:
  `.../economico/10-octubre/1A-Visor_BPR_2026-I_Fase_II_MO_Ley_2101_27-10-2026.xlsx`
- *Fuente de estudios de mercado 2026* (XLSX): `.../Visor_Fuente_de_estudios_de_mercado_2026.xlsx`
- *Perfiles Viales POT 190 Construcción, APU-BD 2026-I Fase II* (XLS, reporte del 04-sep-2026).
- Condiciones que el propio portal declara: el IDU no garantiza que los precios se ajusten a un proyecto
  particular; el uso es responsabilidad del interesado; **los precios publicados no son indicativos de
  valores de contratación**; los precios de insumos **como regla general incluyen IVA** y no consideran
  escalas por volumen ni descuentos; hay que verificar la temporalidad. No declara licencia.
  Contacto: precios.referencia@idu.gov.co
- *Límites, ya comprobados en el archivo:* es **obra vial y espacio público de Bogotá**. Sus precios de
  insumos y de mano de obra sirven; **sus 3.190 APU no**, porque son de vías (se revisaron: excavación
  manual para redes $58.471/m³, concreto de 3.000 psi hecho en obra para redes $751.398/m³) y ninguno es
  de vivienda de mampostería. Y Bogotá no es Villavicencio, que es nuestra ubicación de demo en Colombia.
  La hoja "Aspectos técnicos" explica que la captura de precios es cuatrimestral y luego semestral, y
  solo para insumos de obra vial y espacio público.

**Otras fuentes colombianas:**
- **DANE:** el ICCV (índice de costos de construcción de vivienda) fue reemplazado por el **ICOCED**
  (Índice de Costos de Construcción de Edificaciones). Sirve para actualizar precios viejos, igual que
  el IUPC peruano; no da precios. No se confirmó si publica desglose por ciudad.
- **Gobernaciones:** Boyacá publica en datos.gov.co una "Lista oficial de precios unitarios fijos de
  Obra Pública y de consultoría" (dataset `ae7u-y7m2`), abierta y descargable. **Vale la pena buscar la
  del Meta**, que es la que corresponde a Villavicencio.
- **Construdata (Legis)** es la referencia de la industria, y es de pago.

### 2.5 Advertencia sobre lo que devuelve un buscador

Las primeras páginas de resultados para "precios de materiales 2026" en los dos países son, casi todas,
**contenido generado con cifras que se contradicen entre sí y a veces dentro del mismo sitio**:
oneestimate.ai, presucosto.com, obramaestra.com, onemake.ai, obrah.pro y similares. Ejemplos medidos en
esta investigación: el salario mínimo colombiano aparece como $1 423 500 y como $1 750 905; el bulto de
cemento entre $25 600 y $48 000; la varilla peruana de 3/8" entre S/ 16 y S/ 155; los jornales peruanos
en dos juegos incompatibles. **No se usó ninguna de esas páginas como fuente de una cifra de este informe**,
y conviene que la app tampoco las use nunca.

## 3. Estructura de APU propuesta

Una sola estructura para los dos países; lo que cambia es cómo se arma el costo de la cuadrilla y qué
se le suma al final.

```
partida (unidad)
  materiales:   insumo × cantidad_por_unidad     ← dosificaciones.yaml (con pasaje y página)
  mano de obra: Σ (n_obreros × costo_diario) / rendimiento
  equipo:       herramienta como % de la mano de obra + equipo con hm (mezcladora, vibrador)
  = costo directo unitario
presupuesto = Σ (cantidad_de_obra × costo directo) + gastos generales + utilidad + impuesto
```

- **Perú:** costo hora-hombre = (jornal + BUC + leyes y beneficios sociales) ÷ 8; las partidas llevan
  un porcentaje de herramientas manuales; al final, gastos generales, utilidad e IGV.
- **Colombia:** costo día-hombre = jornal × factor prestacional; al final, AIU (administración,
  imprevistos y utilidad) e IVA sobre la utilidad en contratos de obra.

**Recomendación de producto.** El usuario de esta app no contrata por APU: compra materiales en la
ferretería y paga a un maestro por contrato o por día. Conviene darle **dos números separados**:

1. **Lista de compra de materiales** (bolsas de cemento, m³ de arena, m³ de ripio, kg de acero por
   diámetro, unidades de bloque), que es lo que de verdad va a pagar y lo que puede cotizar él mismo.
   Esta parte ya se puede armar: sale de `cantidades.py` × `dosificaciones.yaml`, y solo necesita precios.
2. **Mano de obra estimada**, con el rango y el supuesto a la vista, porque es la parte que menos se
   puede prometer.

El APU formal queda para la memoria y para el ingeniero, no para la pantalla del propietario.

## 4. Lo que le falta a `cantidades.py` para presupuestar

Hoy entrega acero (kg por diámetro), concreto (m³ por pieza y piso), área neta de muro (m²), unidades
de bloque y mortero de pega (m³). Para un presupuesto faltan:

| falta | de dónde sale | dificultad |
|---|---|---|
| excavación de zanjas, m³ | `vigas_cimentacion` × ancho × profundidad del fondo | baja |
| encofrado, m² | caras laterales de las piezas de concreto del modelo 3D | media |
| cubierta: teja m², correas ml | ya está en `modelo3d` y en la memoria; falta sumarlo aquí | baja |
| elementos de aligeramiento: bloquelón o ladrillo de techo, perfiles de PlacaFácil | `lamina.PLACAFACIL` y `losa_aligerada` | baja |
| tarrajeo o pañete, m² | área de muro, hoy solo se cuenta el mortero de pega | baja |
| contrapiso: malla y juntas | `motor/contrapiso.py` | baja |

Además, el mortero que se reporta es **solo el de las juntas de pega** (lo dice su propio supuesto): no
incluye pañete ni relleno de perforaciones.

## 5. Descargas — dos hechas, el resto pendiente

**Hechas** (autorizadas por Sergio el 4-dic; quedan en `06_costos/_fuentes/`, ignorado por git):

1. **IDU — Visor de Precios de Referencia 2026-I Fase II más Mano de Obra Ley 2101** (XLSX, 2.849.917 B,
   idu.gov.co). 14 hojas; se usaron `Inusmos` (2.736 insumos con precio y fecha), `APU` (3.190 filas,
   todas viales) y `Aspectos técnicos` (metodología). Sin licencia declarada; el portal pone condiciones
   de uso (los precios no son indicativos de valores de contratación).
2. **CAPECO — "Costos y Presupuestos en Edificación"** (PDF, 18.027.974 B, 375 págs., 8.ª ed.).
   Se leyeron las tablas de proporciones de concreto (pág. 64), ladrillos por m² (pág. 65), desperdicios
   (pág. 71), régimen laboral y BUC (pág. 75) y rendimientos (págs. 84–87). Edición de ~2003.
   **Obra con derechos de autor:** no se transcribe texto corrido, solo las cifras técnicas que se citan
   con su página, y el PDF no entra al corpus ni se publica.

**Pendientes de tu permiso:**

3. **MVCS — serie "Precios Promedio de Materiales de Construcción"** (gob.pe). El portal responde
   **HTTP 418** a clientes automáticos, también al navegador integrado: hay que abrirlo a mano.
   Es lo único que daría precios peruanos por insumo en vez de los tres que se tienen por prensa.
4. **MVCS — R.M. 277-2025-VIVIENDA** (valores unitarios 2026) y **R.M. 413-2026-VIVIENDA** (2027).
   Sirven para contrastar el total, no para armar el APU.
5. **R.M. 197-2025-TR** (El Peruano), para cotejar los jornales de construcción civil 2026 que hoy están
   por fuente secundaria.
6. **Una lista de precios del Meta o de Villavicencio** (datos.gov.co), para no presupuestar Villavicencio
   con precios de Bogotá.

## 6. Qué haría falta decidir

1. Porcentaje de piedra del cimiento ciclópeo. **En Perú ya no hay duda:** CAPECO (1:10 + **30 %** de
   piedra mediana, 2,9 bolsas/m³) y la cartilla PUCP (3 bolsas/m³ con 3 % de desperdicio: 2,9 × 1,03 = 2,99)
   coinciden en el 30 % y en la dosificación. **La contradicción que queda es colombiana**, dentro del
   doc 13 (30 % en su pág. 19 y 40 % en la 24).
2. ~~Desperdicio del mortero: 10 % de la tabla de CAPECO o el 5 % parejo.~~
   **DECIDIDO (Sergio, 5-dic): 5 %**, el mismo parejo del acero, el concreto y el ladrillo, y no el 10 % de
   la tabla II.1.9 de CAPECO. Antes el mortero salía **sin** desperdicio, así que el cambio real es de 0 a
   5 %: `cantidades.py` publica `mortero_desperdicio_pct` y `mortero_m3_con_desperdicio`, la lista de compra
   y la hoja de cantidades usan ese valor. Efecto en la casa de ejemplo: materiales de Colombia
   26.200.535 → **26.221.223 COP** (+20.688, +0,08 %), por m² 514.992 → 515.208; Perú S/ 29.278 → 29.298,
   y el costo por m² sigue en S/ 753. Queda declarado como supuesto rotulado, no como dato de CAPECO.
3. Si la app muestra precios con una fecha y un índice para actualizarlos (IUPC en Perú, ICOCED en
   Colombia), o si solo muestra cantidades y deja que el propietario ponga los precios de su ferretería.
4. Si se verifican contra imagen las tablas de dosificación y metrado de los docs 03, 12, 13, 23 y 04
   para convertirlas en pasajes aprobados, como se hizo con las normas.
5. Qué se promete en pantalla: lista de compra de materiales sí, mano de obra como estimación, y
   presupuesto total solo como orden de magnitud contrastado con los Valores Unitarios o con Techo Propio.
6. ~~Si Colombia usa los rendimientos peruanos de CAPECO y dónde se declara.~~
   **DECIDIDO (Sergio, 5-dic): los usa, y se declara SOLO EN LA MEMORIA.** No hay fuente colombiana de
   rendimientos de vivienda: el visor del IDU solo trae análisis de obra vial y la lista de Boyacá publica
   precios unitarios pero no rendimientos ni cuadrillas. El capítulo 3 de la memoria de presupuesto dice
   que son de CAPECO (Lima y Callao, cuadrilla de edificio) y por qué; la ventana de costo del 3D sigue con
   una sola línea («estimación de referencia, sin A.I.U. ni acabados, no sirve para contratar»), sin
   mencionar el origen. La autoprueba de `app/presupuesto.py` falla si la memoria deja de decirlo.
7. ~~Si se adopta el jornal del IDU como referencia nacional provisional de Colombia.~~
   **DECIDIDO (Sergio, 5-dic): ADOPTADO.** $121.212 el oficial y $97.414 el ayudante por día de 7 h, con
   prestaciones incluidas (Ley 2101 de 2021), escalados 8/7 a la jornada de los rendimientos
   ($138.528 y $111.330). Es la referencia provisional de Colombia mientras no haya tabla de jornales de
   vivienda; sus dos límites quedan declarados en la memoria de presupuesto: es obra pública de Bogotá, no
   del Meta, y el IDU solo publica dos categorías, así que capataz, operario y oficial se cobran como
   oficial y el peón como ayudante. Las dos filas del CSV pasan de `pendiente` a `adoptado_referencia`.
   No cambia ninguna cifra: es lo que `mano_obra.py` ya usaba, y ahora es decisión y no supuesto.
8. ~~Si el contraste con Boyacá es control de calidad en la app o verificación interna.~~
   **DECIDIDO (Sergio, 4-dic): verificación INTERNA.** El contraste se corre a mano al cambiar precios o
   dosificaciones; no entra al flujo de la app, no se le muestra al propietario y no dispara avisos.

## 7. Lista de compra de materiales — armada y corrida (4-dic)

`06_costos/lista_compra.py` (con autoprueba; `python -I -X utf8 06_costos/lista_compra.py`) toma
`app.cantidades.cantidades()` del mismo modelo 3D de los planos, le aplica una dosificación por elemento
y multiplica por `precios_insumos.csv`. Cada factor lleva su nivel: **cartilla** (tabla de metrados del
corpus), **cita** (equivalencia citada, p. ej. 1:2:3 ≈ 250 kg de cemento/m³, doc 04) o **derivado**
(calculado por Claude desde la proporción; supuesto, sin fuente que lo diga así).

**Casa de ejemplo del botón «Cargar ejemplo» (6 × 8 m, 2 pisos, 96 m² construidos), Colombia:**

| Insumo | Cantidad | Subtotal (COP) | % |
|---|---|---|---|
| Acero de refuerzo figurado | 1.081 kg | 5.034.483 | 37,1 % |
| Cemento gris, bulto de 50 kg | 119,6 bultos | 3.900.056 | 28,8 % |
| Bloque n.º 5 | 1.909 un | 2.768.050 | 20,4 % |
| Triturado / gravilla | 9,94 m³ | 993.687 | 7,3 % |
| Arena lavada de peña | 8,56 m³ | 775.684 | 5,7 % |
| Agua | 3.087 L | 86.443 | 0,6 % |
| **Total materiales de estructura** | | **13.558.404** | |

Son **$141.233/m²** de materiales de estructura, con **10,7 kg de acero/m²**, **0,155 m³ de concreto/m²**
y **1,25 bultos de cemento/m²**. En Perú la misma casa da 135 bolsas de cemento, 1.904 ladrillos, 820 kg
de acero y 12,8 m³ de hormigón, pero **solo 2 de 8 insumos tienen precio**, así que no hay total: ese es
el pendiente de §5.3.

**Contraste interno con dos fuentes primarias distintas.** Los 14,9 m³ de concreto de esta casa, hechos
en obra, cuestan **$5.755.870 solo en materiales**, contra **$8.998.506** del premezclado de 21 MPa del
mismo listado del IDU. La mitad, que es lo que cabe esperar: el premezclado trae planta, transporte,
mezclado, utilidad e IVA. Es una comprobación de coherencia, no una validación del total. **No se pudo
contrastar el total contra un valor de referencia por m²**: los Valores Unitarios Oficiales peruanos no
se han descargado y para Colombia no hay fuente oficial gratuita equivalente (§5).

**Qué NO incluye la lista** (y por eso el número de arriba no es un presupuesto): mano de obra y equipo,
madera o formaleta de encofrado, alambre de amarre, el aligeramiento del entrepiso (PlacaFácil, bloquelón
o ladrillo de techo), la malla del contrapiso, la teja, las correas y las cuchillas de la cubierta,
transporte, instalaciones, acabados, carpintería, gastos generales, utilidad e impuestos.

### 7.1 Revisión de los tres factores derivados (4-dic)

Los tres factores que estaban marcados `derivado` se revisaron contra el libro de CAPECO. **Los tres
estaban bajos**, y los tres quedaron con una base citada o reproducible.

**(1) y (2) Agregados y cemento del concreto de Colombia.** La cartilla colombiana da la proporción
(1:2:3 en pisos, dinteles y cimentación; 1:2:2 en columnas y vigas) pero no la cantidad por m³. Antes se
dedujo suponiendo el cemento suelto a 1.250 kg/m³ y el cemento se ancló en la cita de 250 kg/m³ del doc
04. Ahora se calcula con el **método de CAPECO** (págs. 67 y 71: volúmenes absolutos más 1 % de aire)
con **sus** densidades —cemento 1 bolsa = 1 p³ y peso específico 3.150 kg/m³; arena y grava sueltas
1.600 kg/m³ y peso específico 2.700— y la relación **a/c = 0,50 de la propia cartilla** (agua en peso =
mitad del cemento):

| Proporción | Cemento | Arena | Grava | Agua |
|---|---|---|---|---|
| 1:2:3 | 8,35 bolsas de 42,5 kg (**355 kg/m³** = 7,1 bultos de 50) | 0,473 m³ | 0,709 m³ | 177 L |
| 1:2:2 | 9,72 bolsas (**413 kg/m³** = 8,3 bultos) | 0,550 m³ | 0,550 m³ | 207 L |

**La comprobación que da confianza:** ese cálculo para 1:2:2 da **9,72 bolsas, 0,55 y 0,55**, y el APU de
columnas de **f'c = 210 kg/cm²** del mismo libro (pág. 141) trae **9,73, 0,52 y 0,53**. Dos caminos
independientes, la misma cifra; y de paso dice que el 1:2:2 de la cartilla es un concreto de unos 21 MPa,
que es justo lo que se espera de una columna de confinamiento. El 1:2:3 cae entre los APU de f'c = 140
(7,01 bolsas) y f'c = 210 (9,73), como corresponde.

**Hallazgo del corpus:** la equivalencia del doc 04, *"1:2:3 equivale a unos 250 kg de cemento por m³"*,
**no cuadra con su propia proporción**: 250 kg/m³ es una mezcla del orden de 1:3:5. Queda anotada como
`CONTRADICCION` en `dosificaciones.yaml` y la lista ya no la usa.

**(3) Mortero de pega.** Antes se usaba la regla de obra "arena suelta = volumen de mortero", sin fuente.
Ahora sale de la tabla **"Cantidad de materiales por m³ de mortero"** (CAPECO pág. 71, sin cal, sin
desperdicio): **1:4 → 8,9 bolsas + 1,00 m³ de arena + 272 L**; **1:5 → 7,4 bolsas + 1,05 m³ + 268 L**.
La regla anterior daba ~20 % menos cemento. Perú usa 1:5 (cartilla PUCP) y Colombia 1:4 (AIS: nunca
inferior a 1:4).

**De paso, el sobrecimiento de Perú** dejó de salir de la transcripción marcada DUDOSA: ahora usa la fila
**1:8 + 25 % P.M.** de CAPECO (3,7 bolsas, 0,85 m³ de hormigón, 0,40 m³ de piedra, 0,13 m³ de agua).

**Efecto en el total de Colombia: +11,2 %** ($12.189.395 → $13.558.404; el cemento sube 39 %, de 86,1 a
119,6 bultos). El contraste con el premezclado sigue siendo coherente: $5.755.870 de materiales contra
$8.998.506 del premezclado de 21 MPa.

**Los cuatro puntos abiertos los decidió Sergio el 4-dic**, y quedan en `DECISIONES` de
`lista_compra.py` (la lista los imprime al pie) y en el `meta` de `dosificaciones.yaml`:
- **a/c = 0,50** para el concreto de Colombia, el de la cartilla (agua = mitad del cemento en peso).
  La alternativa medida era 0,60 → 8,06 bolsas, −3,5 % de cemento.
- **Densidad suelta del agregado: 1.600 kg/m³** para arena y grava, la que CAPECO usa para la arena.
  La alternativa era 1.700 (la de la piedra mediana) → 8,13 bolsas, −2,6 %.
- **Mortero de pega de Colombia: 1:4**, el mínimo de la cartilla (8,9 bolsas + 1,00 m³ + 272 L por m³).
- **La cita de 250 kg/m³ del doc 04 se deja en el corpus, anotada como contradicción**: no se retira, y
  la app no la usa.

Las cuatro confirman lo que la lista ya calculaba, así que **el total no cambió**: $13.558.404 en la casa
de ejemplo. Lo que cambió es el estado: dejaron de ser elección de Claude. Las cantidades que salen de
esa base siguen sin aprobarse una por una.

**Lo frágil que sigue, en orden:**
1. El **acero es el 37 %** del total, y el precio es el del acero figurado del IDU, de obra vial en Bogotá.
2. Los factores de Colombia salen de un libro peruano. El **método** es físico y vale igual en los dos
   países; lo que es peruano son las **densidades sueltas** del agregado, que dependen de la cantera.
3. En Perú el ladrillo que cuenta la app (Bloque n.º 5) no es el que tiene precio (King Kong, por millar),
   y **6 de 8 insumos no tienen precio**.
4. El cemento del IDU es **tipo III**, de alta resistencia inicial, no el de uso general de una vivienda.
5. Nada de esto está conectado a la app todavía.

## 8. Mano de obra: APU corrido sobre la misma casa (4-dic)

`06_costos/mano_obra.py` (con autoprueba) calcula, por partida,
`(Σ n_obreros × costo día-hombre) / rendimiento × cantidad de obra`.

**El costo día-hombre de Perú se arma con la estructura de CAPECO (pág. 81):** remuneración básica +
BUC + leyes y beneficios sociales sobre la básica y sobre el BUC + movilidad + overol. **La autoprueba
reproduce la tabla de 2003 del libro** (operario 81,07, oficial 73,33, peón 66,00 con las básicas de
ese año): la estructura queda verificada contra su propia fuente, y lo único que se cambia al traerla a
2026 son los jornales, el porcentaje y la movilidad.

| Concepto | Valor usado | De dónde sale |
|---|---|---|
| Remuneración básica 2026 | 89,30 / 69,75 / 62,80 | convenio CAPECO-FTCCP (fuente secundaria) |
| BUC | 32 % / 30 % / 30 % | CAPECO pág. 75 (primaria) |
| Leyes y beneficios sociales | **113,45 %** sobre la básica, **12,00 %** sobre el BUC | CAPECO pág. 79 da 116,10 y 14,00 **al 01.06.03**; se les resta el Impuesto Extraordinario de Solidaridad (2,00 + 2,00 + 0,65 de deducidos) |
| Movilidad | 12,00/día (**supuesto**: 6 pasajes × S/ 2,00) | CAPECO pág. 81 trae 7,20 (6 pasajes, R.D. 777-87-DR-LIM) |
| Overol | 0,40/día | CAPECO pág. 81 (2 unidades anuales) |
| Capataz | **supuesto**: operario × 1,20 | el convenio no lo trae como categoría; las cuadrillas sí lo usan |

**De dónde sale el "113 %".** La tabla del libro suma 116,10 % al 01.06.03 e incluye el **Impuesto
Extraordinario de Solidaridad (Ley 27884, 2 %)**. Si ese impuesto ya no rige, la misma tabla queda en
**113,45 %**, que es exactamente la cifra que repiten las fuentes secundarias sin decir de dónde sale.
**No se cotejó en El Peruano que el IES esté derogado**: es la lectura que usa el script, y está marcada.

Día-hombre resultante en Perú (2026): **operario S/ 235,02 · oficial S/ 184,72 · peón S/ 167,55**, es
decir **2,6 veces el jornal básico**. En Colombia no hay nada que armar: el jornal del IDU ya trae el
factor prestacional, y solo se escala 8/7 porque su jornal es de 7 h y los rendimientos son de 8 h
(**supuesto declarado**) → oficial $138.528 y ayudante $111.330 por día de 8 h.

**La misma casa de ejemplo (6 × 8 m, 2 pisos, 96 m²), Colombia:**

| Partida | Cantidad | Días de cuadrilla | Subtotal (COP) |
|---|---|---|---|
| Muro de albañilería | 148,4 m² | 18,55 | 3.859.512 |
| Acero: habilitación + colocación | 1.081 kg × 2 | 8,64 | 2.515.912 |
| Encofrado (habilitación + encofrado + desencofrado) | 108,99 m² | 16,51 | 5.019.730 |
| Contrapiso (nivelar, vaciar, reglar) | 44,6 m² | 1,04 | 511.032 |
| Columnetas, cimiento, sobrecimiento, vigas y losa (vaciado) | 10,47 m³ | 0,62 | 1.025.062 |
| **Subtotal OBRA GRIS** | | **45,4** | **12.931.251** |
| Tarrajeo de muros (paneteo + tarrajeo, interior y exterior) | 296,8 m² | 29,48 | 5.943.192 |
| Tarrajeo de columnas, vigas, aristas y derrames | 65,3 m² + 42,6 ml | 11,21 | 2.124.415 |
| Cielo raso (pañeteo y cintas + revestimiento) | 49,7 m² × 2 | 10,76 | 2.239.857 |
| **Subtotal ACABADOS** | | **51,5** | **10.307.463** |
| **Total** | | **96,8** | **23.238.714** |

**Materiales 17.338.207 + mano de obra 23.238.714 = 40.576.921 COP, o $422.676/m², con la mano de obra
en 57 %** (obra gris 12.931.251 + acabados 10.307.463). En Perú: S/ 25.539 de obra gris y S/ 17.459 de
acabados (107,1 días), sin total porque faltan 10 de 12 precios de material.

**Ese 57 % hay que leerlo con §9:** el contraste con la lista oficial de Boyacá muestra que **la mano de
obra no está inflada** (queda entre 0,81 y 1,19 veces la de esa lista, traída a 2026), y que lo que está
bajo es el **material**. O sea que el 57 % es alto sobre todo porque el denominador es corto, no porque
el numerador se haya disparado.

### 8.1 Las áreas de encofrado y tarrajeo salen del modelo 3D (4-dic)

`06_costos/superficies.py` (con autoprueba) saca las superficies de las mismas cajas y prismas de
`app/modelo3d.py` que dibujan los planos, con **una regla declarada por pieza** (son supuestos de
Claude, no norma ni cartilla; están en `reglas` de la respuesta para discutirlas una por una):

| Pieza | Qué se encofra | Por qué |
|---|---|---|
| Columneta | 2 caras (lado mayor en planta × altura) | las otras dos van contra el ladrillo |
| Viga de amarre o solera | 2 caras laterales | el fondo se apoya en el muro ya levantado |
| Dintel | 2 caras laterales **+ el fondo** | cruza el vano, no tiene en qué apoyarse |
| Viga de cimentación y sobrecimiento | 2 caras laterales | si se vacía contra la zanja, esta área sobra |
| Losa | fondo completo si es maciza o aligerada; **PlacaFácil no lleva** | la prefabricada solo lleva puntales |
| Viga de cierre inclinada | las 2 caras del prisma | el fondo se apoya en la cuchilla de ladrillo |
| Contrapiso | nada | se vacía contra el terreno |

Tarrajeo = 2 caras del muro (área neta que ya daba `cantidades.py`) + las caras vistas de columnetas,
vigas y dinteles, que son las mismas de su encofrado porque van enrasadas con el muro. El reparto entre
interior y exterior usa el **perímetro de la envolvente × altura libre, sin descontar vanos** (queda del
lado seguro para la cara cara, que es la exterior: 12 m²/día contra 20). Las **aristas vivas** se cuentan
solo en las 4 esquinas de la envolvente: la columneta embebida en el muro no deja arista. Los
**derrames** son el perímetro de cada vano menos el umbral de las puertas.

En la casa de ejemplo (Colombia): **108,99 m² de encofrado** (columnetas 37,67; vigas y dinteles 33,78;
viga de cimentación 22,44; sobrecimiento 15,10), **296,8 m² de muro por tarrajear** (134,4 exterior),
65,3 m² de cara vista de concreto, 49,7 m² de cielo raso, 19,2 ml de arista y 23,4 ml de derrame. En
Perú sube a 193,92 m² de encofrado porque la losa aligerada sí lleva fondo (49,69 m²) y la cimentación
es corrida.

**Ese 49 % ya no es un piso tan bajo, pero sigue faltando:** excavación de zanja (la app no calcula el
volumen de tierra), cubierta (CAPECO no trae rendimiento de cubierta liviana) y aligeramiento del
entrepiso. Tampoco están el equipo (mezcladora, vibrador, winche) ni la herramienta, que los APU del
mismo libro ponen como **3 % de la mano de obra**. Y del lado de los materiales faltan la madera de
encofrado (el IDU la cobra por m² **y mes de alquiler**), el alambre, los clavos y el mortero de
tarrajeo.

### 8.2 El material del encofrado y del tarrajeo (4-dic)

Con las áreas ya calculadas, `lista_compra.py` agrega los dos insumos que faltaban. Los aportes salen de
los **APU del propio CAPECO leídos de la imagen**, y son *por uso*: el libro ya descontó los usos de la
madera y le sumó el desperdicio.

| Encofrado (por m² de contacto) | Madera tornillo | Clavos | Alambre negro | Fuente |
|---|---|---|---|---|
| Viga de cimentación | 5,47 p² | 0,15 kg (3½") | 0,30 kg (N.º 8) | pág. 114, APU 018 |
| Sobrecimiento ≤ 0,30 m | 4,83 p² | 0,13 kg (3") | 0,26 kg (N.º 8) | pág. 112, APU 016 |
| Columna típica | 5,16 p² | 0,17 kg (3") | 0,30 kg (N.º 8) | pág. 119, APU 023 |
| Viga típica (y dintel, viga de cierre) | 6,71 p² | 0,24 kg (3") | 0,21 kg (N.º 8) | pág. 121, APU 025 |
| Losa aligerada | 5,15 p² | 0,11 kg (2½") | 0,10 kg (N.º 16) | pág. 123, APU 027 |

| Revoque (por m²) | Cemento | Arena fina | Fuente |
|---|---|---|---|
| Tarrajeo 1,5 cm, mezcla 1:5 | 0,117 bls | 0,016 m³ | pág. 178, APU 082 |
| Cielo raso con mezcla y cintas 1,5 cm (pañeteo 1:4 + revestimiento 1:5) | 0,257 bls | 0,033 m³ | pág. 189, APU 093 |

El aporte de tarrajeo cuadra con la tabla de morteros que ya se usaba: 0,015 m³/m² × 7,4 bolsas/m³ =
0,111 bolsas, y el APU pone 0,117 con desperdicio.

**Tres reglas de cotización, declaradas:**
1. En **Colombia no se compra madera, se alquila formaleta**: el IDU la cobra por **m² y mes**
   ($12.964), así que el costo es área × **1 mes de uso**, que es un **supuesto** y es la perilla más
   sensible de todo el encofrado. Como alternativa de compra queda en el CSV la **tabla otobo cepillada
   a $18.305/m²** (código 9962 del IDU). En Perú se usan los p² de madera tornillo del libro.
2. **Arena fina:** el IDU no la lista (solo arena de peña, lavada de peña y de río), así que el revoque
   colombiano se cotiza con la **arena lavada de peña**, la misma del mortero de pega (supuesto).
3. **Aristas y derrames no suman material** (19,2 ml y 23,4 ml en la casa de ejemplo): menos del 2 % del
   mortero de revoque. Sí suman mano de obra.

**Clavos: sin precio en los dos países.** El IDU no lista puntilla común — lo más cercano es "PUNTILLA
GRAPA EN U 1¼ × 9" a $9.695/kg, que no sirve — y Perú no tiene ninguno. Son 19,8 kg en la casa de
ejemplo.

**Efecto en la casa de ejemplo (Colombia):** los materiales pasan de **13.558.404 a 17.338.207 COP
(+27,9 %)**. Lo nuevo: cemento +46,9 bultos y arena +7,4 m³ por el revoque (**+2.201.773**), formaleta
**1.412.946** y alambre **165.921**. El CSV pasa a **49 filas**.

**Dos advertencias de peso sobre los rendimientos:**
1. Son **cuadrillas de edificio**, no de autoconstrucción: vaciar columnas a 10 m³/día lo hacen 15
   personas. En una casa que se construye de a poco, la cuadrilla es de 2 o 3 y el rendimiento cae con
   ella; lo que se conserva es el **jornal por unidad de obra**, no el plazo.
2. Son de **Lima y Callao**, aplicados también a Colombia a falta de una fuente colombiana de vivienda
   (decisión 6 de §6, todavía abierta).

## 9. Contraste con una lista oficial colombiana: Boyacá (4-dic)

Hasta aquí todo lo colombiano salía del IDU (obra vial de Bogotá) y todos los rendimientos de CAPECO
(Lima). La **Gobernación de Boyacá** publica en datos.gov.co su *Lista oficial de precios unitarios
fijos de Obra Pública y de consultoría* (Resolución 092 del 3-ago-2022, que modifica la 053 de 2020;
**CC BY-SA 4.0**, 1.255 filas, 635 de ellas de **EDIFICACIONES**, 178 KB; copia en
`06_costos/_fuentes/boyaca/`). Es la primera fuente colombiana **de edificación** que tenemos, y además
**separa en cada ítem el valor de la mano de obra del total**, que es justo el reparto que estábamos
estimando a ciegas. No incluye A.I.U.

Es de **2022**, así que el contraste (`06_costos/contraste_boyaca.py`, con autoprueba; filas usadas en
`06_costos/boyaca_referencia.csv`) trae su **mano de obra** a 2026 con la razón del salario mínimo
(1.750.905 / 1.000.000 = **× 1,751**) y **no escala el material**, porque no tenemos el índice. Esa
asimetría es a propósito: si un material nuestro de 2026 queda **por debajo** de uno de Boyacá de 2022,
es que lo estamos subestimando.

| Partida | u | Material nuestro | Material Boyacá 2022 | rel | M. obra nuestra | M. obra Boyacá × 1,751 | rel |
|---|---|---|---|---|---|---|---|
| Mortero 1:4 | m³ | 344.801 | 364.555 | **0,95** | — | 79.118 | — |
| Concreto 1:2:2 (24,5 MPa) | m³ | 379.926 | 451.245 | **0,84** | — | 122.112 | — |
| Concreto 21 MPa clase D | m³ | 350.044 | 405.765 | **0,86** | — | 122.112 | — |
| Acero figurado 420 MPa | kg | 4.657 | 3.423 | **1,36** | 2.327 | 1.758 | **1,32** |
| Pañete liso muros 1:5 | m² | 4.691 | 8.012 | **0,59** | 15.974 | 19.776 | **0,81** |
| Pañete liso culatas 1:5 | m² | 4.691 | 19.075 | **0,25** | 24.915 | 22.357 | **1,11** |
| Muro en bloque N.º 5 e = 0,12 | m² | 24.709 | 24.448 | **1,01** | 26.006 | 21.927 | **1,19** |

**Lo que dice el contraste, en orden de importancia:**

1. **La mano de obra no está inflada.** Entre 0,81 y 1,19 veces la de Boyacá traída a 2026, con el muro
   de bloque N.º 5 —la partida que más pesa en la casa— en 1,19. Mezclar rendimientos de CAPECO con
   jornales colombianos **no produce un disparate**, que era el temor de §8. La decisión 6 de §6 sigue
   abierta, pero ya no a ciegas.
2. **El muro de bloque N.º 5 cuadra casi exacto en material: 1,01.** Es la mejor validación que tenemos,
   porque es el mismo bloque y el mismo espesor.
3. **Los concretos y el mortero nos quedan entre 5 % y 16 % por debajo de un precio de 2022**, o sea
   bastante más abajo en 2026. La diferencia es razonable: los *análisis básicos* de Boyacá llevan
   mezcladora, herramienta y desperdicio, que nuestra lista de compra no cobra.
4. **El pañete es donde más cortos estamos: 0,59 en muros y 0,25 en culatas.** La fila de culatas lleva
   el andamio dentro del material, y la nuestra solo el mortero de 1,5 cm. Para una casa de 1–2 pisos la
   de muros es la comparable, y aun así nos falta como un 40 %.
5. **El acero es nuestro insumo caro: 1,36 el material.** El precio que usamos es acero figurado del IDU
   (obra vial de Bogotá), y el acero es el 29 % de la lista de compra, así que compensa parte de lo que
   falta en los demás.

**Dos cosas que esta fuente NO resuelve:** no publica rendimientos ni composición de cuadrilla (solo el
precio y la parte de mano de obra), así que el hueco colombiano de rendimientos sigue abierto; y es de
Boyacá, no del Meta, con precios de 2022 sin A.I.U.

**DECIDIDO (Sergio, 4-dic): este contraste es verificación INTERNA.** No entra al flujo de la app, no
se le muestra al propietario y no dispara avisos. Se corre a mano (`python -I -X utf8
06_costos/contraste_boyaca.py`) cuando cambien los precios, las dosificaciones o los rendimientos, y lo
que se mire es que las razones no se muevan de donde están hoy: muro de bloque N.º 5 cerca de 1,00 en
material y de 1,2 en mano de obra, concretos y morteros entre 0,8 y 1,0, acero sobre 1,0. Un salto
fuera de eso quiere decir que algo se rompió en la cadena cantidades → dosificación → precio, no que la
casa haya cambiado.

## 10. Perú cerrado: 4 precios de referencia y 8 inferidos (5-dic)

Perú pasó de 2 insumos con precio a **todos los que la casa necesita**, y por eso ya hay total peruano.
De los 12 que faltaban, 4 salieron de una referencia de retail y 8 quedaron **inferidos con un método
declarado**; cada fila del CSV dice cuál es cuál en su columna `nivel_fuente` (`retail` o `inferido`) y
la nota nombra el producto o el cálculo.

**Referencias nuevas (Promart Perú, página pública de producto, consultada el 4-dic-2026):**

| insumo | precio | de dónde |
|---|---|---|
| acero corrugado fy 4200 | **S/ 4,00/kg** | Aceros Arequipa: 3/8" × 9 m S/ 20,07 (5,04 kg) = 3,98/kg; 1/2" × 9 m S/ 35,98 (8,95 kg) = 4,02/kg; 6 mm × 9 m S/ 8,09 (2,0 kg) = 4,05/kg. Tres diámetros que coinciden en 4,00 |
| alambre negro n.º 8 | **S/ 3,55/kg** | alambre recocido de albañil n.º 8 × 100 kg Prodac, S/ 355 el rollo (el de 10 kg sale a 5,99/kg) |
| alambre negro n.º 16 | **S/ 5,99/kg** | alambre recocido n.º 16 × 10 kg Prodac, S/ 59,90 |
| madera para encofrado | **S/ 5,41/p2** | madera pino 1" × 3" × 10,5 pies Leonera, S/ 14,20 = 2,625 p2. Es pino cepillado de ferretería, no madera tornillo de encofrado: **cota alta** |

**Método de inferencia.** El factor sale de los insumos que tienen precio en los dos países, no de un
tipo de cambio: cemento por kg 886, acero 1.164, teja 769 y alambre 953 COP por 1 PEN. Se toma la
**mediana, 920 COP/PEN** (el cambio nominal ronda 1.080, así que el precio de construcción peruano es
un 15 % más barato que el colombiano a tasa de mercado, que es lo esperable). El rango 769–1.164 dice
la incertidumbre: **±25 % por insumo**.

| insumo inferido | precio | base colombiana |
|---|---|---|
| arena gruesa | S/ 98,44/m³ | arena de peña lavada 90.566 COP/m³ (IDU 2026-I) |
| arena fina | S/ 98,44/m³ | se iguala a la gruesa por falta de dato propio |
| piedra chancada de 1/2" | S/ 108,65/m³ | grava o triturado 99.960 COP/m³ |
| hormigón (mezcla natural) | S/ 103,55/m³ | promedio de arena y grava, 95.263 COP/m³ |
| piedra grande para cimiento | S/ 66,61/m³ | piedra rajón o media zonga 61.285 COP/m³ |
| clavos de 3 pulgadas | S/ 11,09/kg | clavos de 3" 10.200 COP/kg (Homecenter) |
| agua | S/ 0,030/litro | agua puesta en obra 28 COP/litro (IDU) |
| perfil tubular para correa | S/ 10,68/kg | tubo rectangular 76 × 38 × 2,0 HR50 9.824 COP/kg |

**Un contraste independiente, para los agregados, que es lo que más pesa de lo inferido:** el saco de
40 kg de piedra chancada de Promart equivale a unos S/ 276/m³, y el granel de cantera suele costar un
tercio del saco, o sea unos S/ 92/m³; el inferido da 98,4. Las dos vías coinciden dentro del 7 %, por
caminos distintos. Los sacos de retail no se cargaron al CSV justamente porque triplican el precio de
cantera.

**Dos cotas altas declaradas:** la madera (pino de ferretería en vez de tornillo de encofrado, y la
madera es el 20 % de los materiales peruanos) y el agua (los 28 COP/litro del IDU son agua acarreada en
obra, equivalentes a S/ 30/m³ contra los ~S/ 6/m³ de la tarifa domiciliaria de Lima; pesa menos del
0,2 %, así que no mueve nada).

**Resultado en la casa de ejemplo (6 × 8 m, 2 pisos, 96 m²):** Perú **S/ 72.276** = **S/ 753/m²**
(materiales S/ 29.278 + mano de obra S/ 42.998), con cobertura de precios del 100 %. Colombia, la misma
casa, 49.439.249 COP = 514.992 $/m², que al factor 920 son S/ 560/m². La diferencia **no está en los
materiales** (S/ 28.479 contra S/ 29.278, +3 %, por la madera de pino y por el King Kong), sino en la
**mano de obra**: S/ 25.260 en Colombia contra S/ 42.998 en Perú, porque el jornal peruano con leyes
y BUC da S/ 235/día para el operario y el del IDU equivale a S/ 150/día. Es el mismo hueco que ya
estaba anotado en §6: dos estructuras salariales distintas aplicadas con los mismos rendimientos.

**Lo que sigue abierto aquí:** todos estos precios quedan en estado `pendiente`, son de retail de Lima
(no de Huancayo) y ninguno es de cantera ni de ferretería local; la fila del ladrillo peruano sigue
descuadrada (la app cuenta Bloque N.º 5 y el único precio es del King Kong por millar), y la inferencia
se cae si cambia la relación de precios entre los dos países.

## Fuentes

Primarias leídas en esta investigación (las dos primeras, descargadas el 4-dic con autorización):
- IDU, *Visor de Precios Unitarios de Referencia 2026-I Fase II más Mano de Obra Ley 2101 de 2021*, XLSX,
  hojas `Inusmos`, `APU` y `Aspectos técnicos`: `06_costos/_fuentes/IDU_BPR_2026-I_FaseII_MO.xlsx`
- CAPECO, *Costos y Presupuestos en Edificación*, 8.ª ed., Ing. Jesús Ramos Salazar, Colección del
  Constructor n.º 29 (ejemplar de ~2003): págs. 64, 65, 71, 75 y 84–87 del PDF;
  `06_costos/_fuentes/CAPECO_Costos-y-Presupuestos-Edificacion.pdf`
- INEI, *Boletín de precios*, setiembre 2026, pág. 16 (índice de materiales de construcción, base dic. 2013 = 100): https://www.inei.gob.pe/media/MenuRecursivo/boletines/boletin-precios-set2026.pdf
- IDU, *Portafolio Componente Económico* (precios unitarios de referencia y APU, Bogotá): https://www.idu.gov.co/page/siipviales/economico/portafolio
- Corpus propio: docs 03 (PUCP/SENCICO 2004, págs. 58–60), 04 (Confined Masonry Network 2018, págs. 34–38), 12 (AIS/LA RED 2001, págs. 21, 24, 28), 13 (Javeriana PROSOFI 2013, págs. 19, 24), 23 (UNGRD 2021, págs. 27, 29).

Secundarias (citan fuente oficial, no se leyó el original):
- Gestión, precios del MVCS, 12-ago-2026: https://gestion.pe/economia/construir-es-mas-costoso-precios-de-materiales-en-lima-metropolitana-al-alza-en-estos-siete-productos-claves-para-el-sector-noticia/
- MVCS, *Precios Promedio de Materiales de Construcción* (no accesible a clientes automáticos): https://www.gob.pe/institucion/vivienda/informes-publicaciones/8370080-precios-promedio-de-materiales-de-construccion
- FTCCP, negociación colectiva 2026: https://www.ftccp.com/index.php/es/component/content/article/negociacion-colectiva-construccion-civil-2026-aumento-salarial-peru?catid=24&Itemid=122
- El Peruano, IUPC (ejemplo, mayo 2026): https://busquedas.elperuano.pe/dispositivo/NL/2526641-1
- MVCS, R.M. 277-2025-VIVIENDA (valores unitarios 2026): https://www.gob.pe/institucion/vivienda/normas-legales/7347403-277-2025-vivienda
- El Peruano, R.M. 413-2026-VIVIENDA (valores unitarios 2027): https://busquedas.elperuano.pe/dispositivo/NL/2453433-1
- Promart Perú (Homecenters Peruanos S.A.), páginas públicas de producto, consultadas el 4-dic-2026:
  acero Aceros Arequipa, alambre recocido Prodac, madera pino Leonera, teja Werken, ladrillo de techo Pirámide
- El Peruano, Techo Propio 2026, construcción en sitio propio: https://busquedas.elperuano.pe/dispositivo/NL/2500480-1
- Salario mínimo 2026 en Colombia (decretos 1469 y 1470 de 2025, decreto 0159 de 2026): https://siemprealdia.co/colombia/derecho-laboral/salario-minimo-2026/ y https://www.infobae.com/colombia/2026/04/14/salario-minimo-de-2026-en-cuanto-queda-con-la-nueva-decision-del-consejo-de-estado-y-que-viene-para-los-trabajadores/
- Gobernación de Boyacá, *Lista oficial de precios unitarios fijos de Obra Pública y de consultoría*,
  Resolución 092 del 3-ago-2022, datos.gov.co, conjunto `ae7u-y7m2`, CC BY-SA 4.0 (descargada el 4-dic
  con autorización): https://www.datos.gov.co/api/views/ae7u-y7m2/rows.csv?accessType=DOWNLOAD
- DANE, ICOCED: https://www.dane.gov.co/files/operaciones/ICOCED/bol-ICOCED-ago2026.pdf
- Gobernación de Boyacá, lista oficial de precios unitarios fijos: https://www.datos.gov.co/api/views/ae7u-y7m2/rows.pdf

Descartadas por cifras contradictorias (no se tomó ningún dato de ellas): oneestimate.ai, presucosto.com,
obramaestra.com, onemake.ai, obrah.pro, herramientaspro.com.co.
