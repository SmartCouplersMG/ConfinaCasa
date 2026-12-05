---
id: NOTA-juntas-y-vecino
titulo: "Juntas: separación del vecino, juntas de control y de construcción"
jurisdiccion: PE+CO
estado: aprobada
autor_borrador: claude (subagente)
revisado_por: "Sergio 2026-11-30"
reglas: []
pasajes: ["NSR10-TituloE#E.1.3.4.3", "NSR10-TituloA#A.6.5.2.3c", "NSR10-TituloA#Tabla-A.6.5-1", "NSR10-TituloE#E.2.2.2", "NSR10-TituloE#E.2.4", "NSR10-TituloE#E.6.2", "E070-2006#17e-17f", "E070-2006#11.7-11.8", "E070-2006#10.5-10.8", "E070-2006#2.3"]
fragmentos: ["E030-2026#52.1", "E030-2026#52.3", "E070-2006#2.4", "COSUDE-Guia-2017#p93"]
notas_relacionadas: [NOTA-cimentacion-y-sobrecimiento, NOTA-traslapes-anclajes-y-proceso, NOTA-columnas-vigas-confinamiento, NOTA-cuando-consultar-ingeniero, NOTA-zona-y-suelo]
---
# Juntas: separación del vecino, juntas de control y de construcción

## 1. Para qué sirve

Responde la pregunta "¿Puedo pegar mi muro a la pared del vecino?" (caso E-CO-16 del set de evaluación) y ordena las tres clases de "junta" que aparecen en las normas: la **junta sísmica** (separación entre edificaciones), la **junta de control** (para que el muro no se fisure por contracción, temperatura o asentamiento) y la **junta de construcción** (dónde se interrumpe un vaciado de concreto o una jornada de muro). Cada país las trata distinto.

## 2. Cómo se usa

Hoy **ninguna regla del motor** evalúa juntas. La nota sirve para explicar y recomendar. En Colombia, desde el Decreto 092 de 2011, la junta sísmica entre casas de 1–2 pisos es **sugerida**: la app no puede reportar su ausencia como hallazgo, solo como recomendación (nota de lectura de `NSR10-TituloE#E.1.3.4.3`). En Perú no hay pasaje aprobado sobre junta sísmica: la app deriva al ingeniero.

## 3. Fórmulas y métodos clave

### Colombia — NSR-10 (Título E con D.092/2011; Título A con D.340/2012)

**Junta sísmica con el vecino.**
- Edificaciones con uno o dos pisos aéreos en la colindancia **no requieren separación sísmica** (`NSR10-TituloA#A.6.5.2.3c`, texto del D.340/2012). La Tabla A.6.5-1 da, para edificación nueva de 1 y 2 pisos, "no requiere separación" en las tres columnas (vecino sin separación con losas que coinciden o no, o sin vecino) (`NSR10-TituloA#Tabla-A.6.5-1`). Su nota 2: con distinto número de pisos en la colindancia se toma el que dé la mayor separación.
- El Título E **sugiere** junta sísmica en cuatro casos: (a) relación largo/ancho en planta mayor que 3:1; (b) terreno con pendiente superior al 30 %; (c) casas seriadas medianeras donde conviven bahareque y otros materiales; (d) casas construidas independientemente (`NSR10-TituloE#E.1.3.4.3`, E.1.3.4.3.1).
- Ancho sugerido: j veces la altura de la edificación medida hasta el caballete de la cubierta. Para mampostería, j = 0,015 m/m si las aberturas superan el 25 % de las fachadas y 0,010 m/m si son menores (Tabla E.1.3-1, `NSR10-TituloE#E.1.3.4.3`). *Ejemplo ilustrativo, no normativo:* casa de 6 m hasta el caballete con aberturas menores al 25 % → 0,010 × 6 = 0,06 m (60 mm), como sugerencia.
- Las edificaciones separadas pueden **compartir cimentación**, pero deben separarse **desde el sobrecimiento** para actuar de forma independiente (E.1.3.4.3.3, `NSR10-TituloE#E.1.3.4.3`). Si hay medianería o junta, el cimiento puede ir excéntrico con la geometría y el refuerzo mínimos (`NSR10-TituloE#E.2.2.2`; ver [[NOTA-cimentacion-y-sobrecimiento]]).
- **Interpretación de Sergio** (29-nov-2026) sobre la frase "sin que hayan muros medianeros entre dos viviendas contiguas": aplica a todas las viviendas contiguas, no solo en pendiente > 30 %. Se hizo sobre el texto de 2010; con el texto vigente es parte de la sugerencia, no una obligación (nota de lectura del pasaje).

**Juntas en la cimentación.** La cimentación debe tener juntas a distancias **no mayores de 30 m**, salvo que un estudio geotécnico completo (Título H) dé otras (`NSR10-TituloE#E.2.4`).

**Juntas de construcción.** Si se suspende el vaciado de la malla de cimentación, se hace con **juntas verticales en los ejes de los muros de rigidez** (transversales a los de carga) (`NSR10-TituloE#E.6.2`, E.6.2.4). El Título E no fija juntas de control en los muros: **la norma no lo fija**.

### Perú — E.070-2006

**Juntas de control en muros portantes** (`E070-2006#17e-17f`):
- Ubicación: donde haya juntas de control en la cimentación, losas y techos; en alféizar de ventanas o cambios de sección apreciable en un mismo piso (el cambio de espesor aplica solo a albañilería armada).
- Distancia máxima entre juntas: **8 m** con unidades de concreto y **25 m** con unidades de arcilla.

**Juntas de construcción.** Entre elementos de concreto: rugosas, humedecidas y libres de partículas sueltas (`E070-2006#11.7-11.8`). Entre jornadas de muro: limpias y humedecidas; no más de 1,30 m de muro por jornada (`E070-2006#10.5-10.8`). Detalle en [[NOTA-traslapes-anclajes-y-proceso]].

**Junta sísmica con el vecino: sin pasaje aprobado.** La separación entre edificios es materia de la E.030-2026, art. 52: toda estructura se separa de las vecinas desde el nivel del terreno natural por una distancia mínima s (referencia no verificada: `E030-2026#52.1`, pág. 28), y respecto del límite de propiedad la distancia depende del desplazamiento calculado (referencia no verificada: `E030-2026#52.3`, pág. 28). La E.070 pide que los planos indiquen las juntas de separación sísmica (referencia no verificada: `E070-2006#2.4`, págs. 6–7). Ese cálculo lo hace el ingeniero; la app no da un ancho para Perú.

## 4. Entradas necesarias

| Dato | Perú | Colombia |
|---|---|---|
| ¿Hay construcción vecina pegada? y n.º de pisos de cada una | deriva | sí (A.6.5.2.3c, Tabla A.6.5-1) |
| Largo y ancho en planta (relación > 3:1) | — | sí (literal a) |
| Pendiente del terreno > 30 % | — | sí (literal b) |
| Altura hasta el caballete y % de aberturas en fachada | — | sí (Tabla E.1.3-1) |
| Tipo de unidad (arcilla / concreto) y largo continuo de muro | sí (17 f) | — |
| Largo continuo de cimentación | — | sí (≤ 30 m) |

## 5. Límites de aplicabilidad

- Sin regla en el motor: todo lo de esta nota es explicación o recomendación.
- **Perú:** el ancho de la junta sísmica no se puede dar (E.030 sin pasaje aprobado, y requiere desplazamientos de un análisis). En Perú el resultado global es siempre un pre-chequeo que deriva al ingeniero (`E070-2006#2.3`).
- **Colombia:** los literales (a)–(h) de A.6.5.2.3 distintos del (c) no tienen pasaje; según el Acta 203 (registrada en el pasaje A.6.5.2.3c) con 1–2 pisos se siguen cumpliendo esos demás literales. No se evalúan.
- Casas de 3 o más pisos, plataformas con torre o vecinos más altos: fuera de alcance.
- La norma no fija juntas de control en muros para Colombia ni un ancho de junta de control para Perú.

## 6. Explicación para el propietario

**En Colombia**, si su casa y la del vecino tienen uno o dos pisos, la norma no le exige dejar un espacio entre las dos. Pero sí **recomienda** separarlas, sobre todo si el terreno es muy inclinado, si la casa es muy larga y angosta, o si cada casa se construye por su lado. Lo recomendable es no apoyar su casa en la pared del vecino: cada casa con sus propios muros, columnas y vigas, aunque compartan el cimiento. La separación recomendada es de unos centímetros, según la altura de la casa.

**En Perú**, la separación con el vecino la calcula el ingeniero con la norma sísmica; la app no le da una medida. Pregúntele antes de levantar el muro del lindero.

En los dos países, cuando un muro o un cimiento es muy largo, hay que cortarlo con juntas para que no se raje.

## 7. Errores comunes

- **Usar la pared del vecino como muro propio** o apoyar el techo en ella: la casa deja de trabajar sola en un sismo. La interpretación de Sergio (Colombia) recomienda no tener muros medianeros entre viviendas contiguas.
- **Separar solo los muros y no el sobrecimiento** (Colombia): la separación sugerida empieza desde el sobrecimiento (E.1.3.4.3.3).
- **Rellenar la junta con concreto o ladrillo bien pegado.** Una guía internacional sugiere taparla solo con piezas ligeras que puedan caer en un sismo sin dañar la estructura (`COSUDE-Guia-2017#p93`, pág. 93; resumen propio, licencia restringida). No es requisito de ninguna de las dos normas.
- **Muros de bloque de concreto largos sin juntas** (Perú): el máximo es 8 m, mucho menor que los 25 m de la arcilla (`E070-2006#17e-17f`).
- **Cortar el vaciado de la cimentación en cualquier punto** (Colombia): debe ser en el eje de un muro de rigidez (`NSR10-TituloE#E.6.2`).

## 8. Cuándo consultar a un ingeniero

- Siempre en Perú antes de construir en el lindero.
- En Colombia: vecino de 3 o más pisos, terreno con pendiente > 30 %, casa larga (> 3:1), casas seriadas de materiales distintos, o si quiere usar o reforzar un muro compartido.
- Muros o cimientos de más de 25 m (PE) o 30 m (CO). Ver [[NOTA-cuando-consultar-ingeniero]] y [[NOTA-zona-y-suelo]].

## 9. Conflictos entre fuentes

- **Colombia, "requieren" vs "sugieren":** la copia local del Título E (texto de 2010, pág. E-5) dice "Se requieren juntas sísmicas" y "debe tener"; el D.092/2011 (pág. 37) las volvió **sugeridas**. Manda el D.092; el pasaje aprobado ya tiene su texto. `COTEJO_NSR10_E.md` e `inventario.yaml` decían que la copia incluía el D.092 en ese numeral; se corrigió el 30-nov (`DETALLES_CONSTRUCTIVOS.md` §2).
- **Colombia, Título A:** la copia local de A.6.5.2.3(c) (pág. A-78) solo trae la primera frase; el texto completo es el del D.340/2012. La nota de lectura de E.1.3.4.3 dice que A.6.5.2.3(c) y la Tabla A.6.5-1 no estaban cotejados; hoy ambos tienen pasaje aprobado (30-nov).
- **Colombia, literal (b):** la frase sobre muros medianeros está impresa dentro del literal (b) (pendiente > 30 %). Sergio la lee como general, pero lo hizo sobre el texto de 2010, cuando era obligación; con el texto vigente es recomendación.
- **Colombia, E.2.2.2:** el numeral se remite a sí mismo ("mínimos especificados en E.2.2.2"); por contexto son los de E.2.2.1 / Tabla E.2.2-1.
- **Perú vs Colombia:** según la E.030 la separación arranca desde el terreno natural (referencia no verificada: `E030-2026#52.1`); el Título E permite compartir cimentación y separar desde el sobrecimiento. No se mezclan: cada país con su norma.
- **Distancias entre juntas:** 8 m / 25 m en muros (E.070-2006) frente a 30 m en cimentación (NSR-10). Son juntas distintas; no se comparan.

## 10. Reglas, pasajes y fichas enlazadas

- Reglas: ninguna (no hay regla de juntas en el motor).
- Pasajes CO: `NSR10-TituloE#E.1.3.4.3` y `NSR10-TituloA#A.6.5.2.3c`, `NSR10-TituloA#Tabla-A.6.5-1` (`04_reglas/pasajes/SET_complementarios.yaml`); `NSR10-TituloE#E.2.2.2`, `NSR10-TituloE#E.2.4`, `NSR10-TituloE#E.6.2` (`DETALLES_CO.yaml`).
- Pasajes PE: `E070-2006#17e-17f`, `E070-2006#11.7-11.8`, `E070-2006#10.5-10.8` (`DETALLES_PE.yaml`); `E070-2006#2.3` (`NOTAS_complementarios.yaml`).
- Pendiente: pasaje aprobado de la E.030-2026 art. 52 (separación entre edificios) para Perú.
- Set: caso E-CO-16 (`03_diseno/evaluacion/SET_EVALUACION_v0.yaml`).
- Notas: [[NOTA-cimentacion-y-sobrecimiento]], [[NOTA-traslapes-anclajes-y-proceso]], [[NOTA-columnas-vigas-confinamiento]].
