---
id: NOTA-errores-fachada-cochera
titulo: "Errores frecuentes: fachada con cochera, muros sin continuidad, pandereta y falta de confinamiento"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-29"
reglas: [R-PE-E070-19.2b, R-CO-NSR10-E.3.6.4]
pasajes: ["E070-2006#19.2b", "E070-2006#17", "NSR10-TituloE#E.3.6.4", "NSR10-TituloE#E.3.6.5", E070-2006#3.25-3.27, E070-2006#31.1, E070-2006#5.3-Tabla2, NSR10-TituloE#E.3.4.1, E070-2006#20.1]
fragmentos: ["Mosqueira-Tarque-2005#p93", "Mosqueira-Tarque-2005#p97", "Mosqueira-Tarque-2005#p98", "Mosqueira-Tarque-2005#p136", "MVCS-Kuroiwa-2016#p60", "MVCS-Kuroiwa-2016#p66", "MVCS-Kuroiwa-2016#p67", "MVCS-Kuroiwa-2016#p69", "MVCS-Kuroiwa-2016#p79", "Swisscontact-Construya-2023#p45", "Swisscontact-Construya-2023#p46", "Swisscontact-Construya-2023#p47", "Swisscontact-Construya-2023#p49", "Swisscontact-Construya-2023#p52", "Swisscontact-Construya-2025#p18", "Swisscontact-Construya-2025#p50", "Swisscontact-Bogota-2011#p11", "Swisscontact-Bogota-2011#p27", "Swisscontact-Bogota-2011#p30", "Swisscontact-Bogota-2011#p86", "Swisscontact-Bogota-2011#p90", "CMN-2018#p19", "CMN-2018#p22", "CMN-2018#p73", "PUCP-SENCICO-2004#p11", "PUCP-SENCICO-2004#p33", "UNGRD-2021#p43", "UNGRD-2021#p45", "COSUDE-Guia-2017#p28", "E070-2006#3.27", "E070-2006#5.3", "E070-2006#31.1", "NSR10-TituloE#E.1.3-a", "NSR10-TituloE#E.3.4"]
notas_relacionadas: [NOTA-densidad-longitud-muros, NOTA-muros-que-cuentan, NOTA-espesor-efectivo, NOTA-cuando-consultar-ingeniero]
---
# Errores frecuentes: fachada con cochera, muros sin continuidad, pandereta y falta de confinamiento

## 1. Para qué sirve

Reúne cuatro errores de autoconstrucción que se refuerzan entre sí y que el plano de prueba (`05_demo/plano_prueba/README.md`) trae a propósito. Para cada uno da la evidencia de campo (con fragmento y página) y dice qué regla lo detecta, si alguna lo hace.

## 2. Cómo se usa

Sirve de texto de apoyo cuando una regla de densidad o longitud de muros da un hallazgo en la dirección de la fachada, o cuando la tabla de muros marca muros sin confinar, sin continuidad o de pandereta. Las cifras de campo son contexto: el resultado normativo sale siempre del motor.

## 3. Fórmulas y métodos clave: cada error y la regla que lo detecta

**E1. Poco muro en la fachada (cochera, portón, vanos grandes).** En un lote medianero, las medianeras ciegas dan mucho muro en la dirección perpendicular a la calle. En la dirección de la fachada solo quedan los tramos que dejan el portón y las ventanas.
- *Perú:* lo detecta **R-PE-E070-19.2b**, que pide ΣL·t/Ap ≥ Z·U·S·N/56 por dirección (`E070-2006#19.2b`). Un tramo menor de 1,20 m no cuenta (`E070-2006#17`, inciso c).
- *Colombia:* lo detecta **R-CO-NSR10-E.3.6.4**, con Lmin = Mo·Ap/t (`NSR10-TituloE#E.3.6.4`). Un paño con puerta o ventana entre sus columnas no cuenta (`NSR10-TituloE#E.3.6.5`). Además, el área de vanos de un muro no debe pasar del 35 % del área del muro (E.3.4.1; `NSR10-TituloE#E.3.4.1`). Esto todavía no tiene regla.
- *Plano de prueba* (cálculo de referencia de Claude; **no es prueba independiente**): en el piso 1, dirección X, Perú da 0,00975 frente a 0,0125 requerido. Colombia da 5,50 m frente a 18,46 m.

**E2. Muros del 2.º piso sobre vanos o sin muro debajo.**
- *Perú:* un muro portante debe tener continuidad vertical hasta la cimentación (`E070-2006#17`, inciso b). En R-PE-E070-19.2b, un muro del piso 2 sin muro debajo no cuenta (decisión P2/P5).
- *Colombia:* solo cuentan los muros continuos desde la cimentación (`NSR10-TituloE#E.3.6.5`). La regla R-CO-NSR10-E.3.6.4 aplica esto y agrega la advertencia C4. El Título E también dice que un muro del 2.º piso sin continuidad hasta la cimentación no es estructural (E.1.3.4.1.1; referencia no verificada: `NSR10-TituloE#E.1.3-a`, págs. 3–7).

**E3. Ladrillo pandereta (tubular) en muros portantes.**
- *Perú:* la E.070 define la pandereta como una unidad con huecos paralelos a la cara de asiento (`E070-2006#3.25-3.27`). La Tabla 2 limita su uso estructural según la zona (`E070-2006#5.3-Tabla2`: en zonas 2 y 3 la unidad tubular no se permite en muros portantes; en zona 1, sí hasta 2 pisos). Para muros no portantes sí se permite (`E070-2006#31.1`).
- *Regla:* **ninguna regla aprobada lo detecta todavía.** R-PE-E070-19.2b no revisa el tipo de unidad y cuenta todo muro que el usuario marque como portante y confinado. Se necesitaría una regla de Tabla 2 (matriz PE: `sin_regla`).

**E4. Falta de confinamiento (sin columnas, sin viga solera, vanos sin marco).**
- *Perú:* R-PE-E070-19.2b solo cuenta los muros con `confinado = true` (art. 20.1, `E070-2006#20.1`).
- *Colombia:* R-CO-NSR10-E.3.6.4 solo cuenta los muros confinados (`NSR10-TituloE#E.3.6.5`).
- En los dos países el dato depende de lo que confirme el usuario. Con un plano solo, no se ve si hay columnas.

## 4. Entradas necesarias

Por muro: dirección, L, t, `portante`, `confinado`, continuidad (a cimentación en PE; desde cimentación y hasta cubierta en CO) y abertura entre columnas (CO). Además, la lista de aberturas (`05_demo/plano_prueba/aberturas.csv`).

## 5. Límites de aplicabilidad

Las estadísticas vienen de muestras concretas: costa peruana en 2005, Lima con la línea base de 2016, Bogotá en 2011. No describen una casa en particular. Las reglas cubren E1, E2 y E4 solo a través de lo que el usuario confirma. E3 no tiene regla.

## 6. Explicación para el propietario

Los muros son los que sostienen su casa en un sismo, y tiene que haber suficientes **en las dos direcciones**. Cuando la cochera y las ventanas ocupan casi todo el frente, la casa queda débil "de lado a lado de la calle". Un muro del segundo piso que se apoya sobre el portón, o sobre el piso sin un muro debajo, no ayuda: puede empeorar las cosas. El ladrillo pandereta sirve para separar ambientes, no para cargar. Todo muro que carga necesita columnas y viga a su alrededor. Si la app le muestra un hallazgo en la fachada, llévelo a un ingeniero: hay soluciones, como más muro, muros más gruesos o placas de concreto.

## 7. Errores comunes (evidencia de campo)

**Perú**
- *Tesis Mosqueira–Tarque* (270 viviendas en 5 ciudades de la costa; `publicar_texto: no`, resumen propio). Los autores observan que se suele construir mucho muro perpendicular a la calle y poco paralelo a ella. El **61 %** de las viviendas no alcanza su densidad mínima en al menos una dirección. El **21 %** tiene muros portantes de pandereta, y en algunos casos todo el segundo piso. El **72 %** tiene vulnerabilidad sísmica alta (`Mosqueira-Tarque-2005#p136`, pág. 136). Por lugar, la densidad inadecuada va del 20 % (Ate) al 87 % (Puente Piedra) (`#p93`, pág. 93, Tabla 6.06). La tesis recomienda que los muros superiores estén alineados con los inferiores y que los vanos sigan un alineamiento vertical (`#p97`, pág. 97).
- *Swisscontact Construya, línea base 2016* (`publicar_texto: no`, resumen). Califica como **"muy frecuente"**: usar pandereta en muros portantes, poner ladrillo de 18 huecos abajo y pandereta en los pisos de arriba, dejar sin confinar los muros del último piso, construir muros sin viga de amarre y los tabiques sin anclaje. Los vanos sin confinamiento salen como "frecuentes" (`Swisscontact-Construya-2023#p45`, `#p47`, `#p49`, págs. 45, 47 y 49). No respetar la continuidad vertical de columnas sale como "poco frecuente" (`#p46`, pág. 46). Una vivienda evaluada tenía ladrillo King Kong en el 1.er piso y pandereta en el 2.º, sin vigas de confinamiento (`#p52`, pág. 52).
- *Swisscontact 2025* (`publicar_datos: no`: resumen sin cifras). Los maestros capacitados superaron la mayoría de las malas prácticas, pero les sigue faltando criterio de configuración, por ejemplo dar rigidez a la dirección más desfavorable. En algunos casos la mala práctica fue decisión del propietario, por costo, incluido el uso de pandereta portante para repetir lo que tenían los pisos de abajo (`Swisscontact-Construya-2025#p50`, pág. 50; ver también `#p18`, pág. 18).
- *MVCS/Kuroiwa 2016* (`publicar_texto` y `publicar_datos: por_confirmar`: resumen sin cifras). Tras el sismo de Áncash de 1970 se estudiaron en detalle miles de viviendas de albañilería, sobre todo en Chimbote (`MVCS-Kuroiwa-2016#p60`, pág. 60). Las casas con pocos muros paralelos al frente sufrieron daños severos, y algunas perdieron la fachada principal y la posterior (`#p66`, `#p67`, `#p69`, págs. 66, 67 y 69). El manual describe además la falla típica del muro de un garaje que solo tiene columnas en los extremos, y cómo reforzarlo con columnas y viga (`#p79`, pág. 79).
- *PUCP/SENCICO 2004*: los tabiques de pandereta solo sirven para separar ambientes (`PUCP-SENCICO-2004#p11`, pág. 11). También señala que es común encontrar vigas peraltadas sin muro que las reciba (`#p33`, pág. 33).

**Colombia**
- *Swisscontact Bogotá 2011* (`publicar_texto` y `publicar_datos: no`: resumen sin cifras). La falta de continuidad de los elementos estructurales entre niveles es habitual (`Swisscontact-Bogota-2011#p11`, pág. 11). El estudio que cita encuentra muchos menos muros en el sentido transversal que en el longitudinal (`#p27`, pág. 27). Las deficiencias del sistema estructural, entre ellas la falta de continuidad vertical y la gran diferencia de muro entre direcciones, aparecen en todo lo estudiado (`#p86`, pág. 86), y los errores en muros, como aberturas en fachada sin dintel, en una parte importante de los casos (`#p90`, pág. 90). Los propietarios ven la viga de amarre como un gasto y la postergan años (`#p30`, pág. 30).
- *UNGRD 2021* (CC BY-NC-ND): solo son estructurales los muros con "continuidad vertical desde la cimentación hasta el diafragma superior" (UNGRD 2021, `UNGRD-2021#p43`, pág. 43). También limita los vanos a lo largo de un eje (`#p45`, pág. 45).

**Guías generales**
- *CMN 2018* (CC BY-NC-SA, Confined Masonry Network). Cada fachada necesita por lo menos un panel de muro sólido, y todas las aberturas deben ir confinadas (`CMN-2018#p19`, pág. 19). El 2.º piso se construye sobre los muros del 1.º, y el nivel inferior no debe ser más débil que el superior (`#p22`, pág. 22). Recomienda que los muros de corte sumen al menos el 50 % de la longitud de la fachada (`#p73`, pág. 73; guía, no norma).
- *COSUDE 2017* (resumen): cada muro debe apoyarse en el de abajo, de la cimentación a la cubierta (`COSUDE-Guia-2017#p28`, pág. 28).

## 8. Cuándo consultar a un ingeniero

Siempre que R-PE-E070-19.2b o R-CO-NSR10-E.3.6.4 den un hallazgo en la dirección de la fachada; si se piensa resolverlo con placas de concreto (en PE exige Ec/Em, `E070-2006#19.2b`); si hay muros del 2.º piso sin muro debajo; y antes de construir un piso nuevo sobre muros de pandereta. Ver `NOTA-cuando-consultar-ingeniero`.

## 9. Conflictos entre fuentes

- **"Densidad inadecuada" en la tesis (PE, 2005) frente a E.070-2006 19.2b:** la tesis usa su propio criterio, basado en factores Z y S de la E.030 anterior (`Mosqueira-Tarque-2005#p98`). El 61 % no se obtuvo con la fórmula de `E070-2006#19.2b` ni con la E.030-2026.
- **Perú frente a Colombia en el plano de prueba:** el Título E pide mucho más muro que la densidad de la E.070. Además, el tramo de 1,00 m cuenta en CO (no tiene abertura) y no cuenta en PE (L < 1,20 m).
- **Continuidad (CO):** la decisión C4 cuenta para el nivel 1 un muro que no llega a la cubierta, mientras que E.3.6.5 pide continuidad hasta la cubierta. E.1.3.4.1.1 (no verificado) pide continuidad hasta el diafragma inmediatamente superior, lo que apoyaría C4. **Sergio debe revisarlo.**
- **Regla de vanos:** el 35 % de E.3.4.1 (NSR-10, por muro), el 35 % por eje y los límites de 50 % y 75 % de la UNGRD (citando AIS 2020), y el "abertura < mitad del muro" de la CMN no son el mismo criterio.

## 10. Reglas, pasajes y fichas enlazadas

`04_reglas/PE/R-PE-E070-19.2b.yaml`, `04_reglas/CO/R-CO-NSR10-E.3.6.4.yaml`, `04_reglas/pasajes/PE_E070_19.2b.yaml`, `04_reglas/pasajes/CO_TituloE_E.3.6.4.yaml`, `05_demo/plano_prueba/README.md` (`muros.csv`, `aberturas.csv`), `03_diseno/MATRIZ_COBERTURA_PE.csv` (Tabla 2, 17b y 20.1 sin regla), `03_diseno/MATRIZ_COBERTURA_CO.csv`.
