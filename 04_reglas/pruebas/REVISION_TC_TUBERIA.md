# Revisión de las piezas que preparan y resumen los datos

Casos: `TC-TUBERIA-plantilla.yaml` (16). Los esperados los calculó un revisor que no vio el código; coinciden 16/16.
Se aprueban por pieza.
**APROBADOS por Sergio (30-nov-2026): los 3 de geometría y los 3 de propuesta.** Conversión y estados: pendientes.

**Actualización: D1–D6 aceptadas e implementadas; los casos de conversión y estados se rehicieron (la tabla de abajo describe la versión anterior).**
**APROBADOS después: los 15 de estados (con los efectos de `requisitos_co.EFECTOS`) y los 3 de sección y juntas. Solo falta conversión.**

**Qué prueba esto y qué no:** el revisor calculó siguiendo mi especificación. Que coincida demuestra que el código hace
lo que la especificación dice, **no que la especificación sea correcta**. Por eso importan sus observaciones.

## Casos por pieza

| Pieza | Casos | Qué comprueban | Mi recomendación |
|---|---|---|---|
| Geometría | geo-CO-ele, geo-PE-dos-partes, geo-error | área bruta y neta, rectángulo, áreas que van a cada regla | **aprobar** |
| Propuesta de columnas | prop-largo, prop-T-y-vano, prop-35t-dos-pisos | extremos, encuentro, jambas, reparto con 1,5 h y con 35 t | **aprobar**; es propuesta, no diseño |
| Conversión | conv-basico, conv-extremos, conv-continuidad, conv-peru-desalineado | confinado y continuidad entre pisos | **esperar** a D5 y D6 |
| Estados de requisitos | 6 casos `est-*` | atribución de faltas y resultado global | **no aprobar todavía**: D1 a D4 |

Resultados clave: `corto` (0,50 m con una columna de 0,60) no queda confinado; `falta` y `lejos` tampoco; `p1d` con
justo el 95 % apoyado cuenta como continuo; un solo exceso de 3,70 m marca E.4.3.3 y no E.3.5.2; la profundidad
insuficiente marca solo E.2.2.4.

## Corregido ya (solo hace el resultado más prudente)

- Un hallazgo cuyo texto no se pueda atribuir a un requisito ya no desaparece: marca todos los de su chequeo.
- La separación de columnas toma la peor de sus dos fuentes. **Cambié el esperado del caso `est-sin-liberar`**
  (K6 pasa de `cumple` a `sin_liberar`), como pidió el revisor.
- Un resultado "condicionado" de la regla principal sale `cumple_parcial`.
- Una columna propuesta en el 2.º piso sin columna debajo lo advierte (E.4.3.1).
- Con una pieza sin liberar, el resultado nunca sale limpio y el informe lo dice.

## Decisiones suyas, en orden de riesgo

| # | Problema | Mi propuesta |
|---|---|---|
| D1 | **Las preguntas al propietario tienen mal el sentido.** "confirmado" cierra la pregunta aunque la respuesta signifique incumplimiento: "sí, una bajante quita más de la mitad del muro" o "sí, hay una ampliación". Si el entrepiso no es diafragma, E.5.1.1 prohíbe usar el Título E y hoy no bloquea. | Respuestas sí / no / no sé por pregunta, cada una con su efecto: bloquea, hallazgo, falta dato o ingeniero. "No sé" nunca cierra. |
| D2 | **"Verificación completa" sale sin comprobar al menos 41 de 81** (14 del ingeniero y 27 especificados). Usted decidió esa definición; el revisor la considera engañosa. | Cambiar el nombre a "sin hallazgos en lo automático", con los conteos a la vista. |
| D3 | **SC3 sin datos de ciclópeo sale como pasado en parte**, aunque no se miró nada. | `falta_dato`, y permitir declarar que no hay ciclópeo. |
| D4 | **Clasificación:** K4 (sección de columna) está como "especificado" y se puede comprobar: una de 12 × 12 pasa hoy sin falta. Igual C11 (juntas), E3, E5 y T8, con límites numéricos. A2 y A7 no deberían ser requisitos aparte. M9, M10, K11 y T7 afirman más de lo que comprueban. | Pasar K4 y C11 a chequeo ya; E3, E5 y T8 a `falta_dato` mientras no tengan chequeo; marcar M9, M10 y T7 como parciales. |
| D5 | **Confinado sin viga:** la conversión declara confinado un muro con dos columnas, sin saber si tiene viga (E.1.2 pide columnas y vigas). | Mantenerlo, pero M1 y M8 como `cumple_parcial` mientras los anillos de vigas no estén comprobados. |
| D6 | **Continuidad:** un muro del 2.º piso cuenta con 95 % de apoyo, aunque el de abajo no esté confinado, y se toma su longitud completa. | Exigir apoyo en muro confinado y contar solo la longitud apoyada. |

Otros puntos anotados: el rectángulo del 1.er piso puede no contener un voladizo de la cubierta (decisión previa, Acta
154; conviene advertirlo) y la propuesta de columnas no define la sección de las que propone.

## Conversión corregida (30-nov): 10 casos APROBADOS por Sergio, con las tres lecturas de abajo

Reglas: un muro del piso 2 apoyado en parte se **parte en tramos**; el tramo sin muro confinado debajo no es estructural
y sale como hallazgo de continuidad; el apoyado solo es confinado con columnas en sus dos extremos. En el piso 2 solo
sirven columnas emparejadas una a una con una de abajo (desfase máximo 0,05); las demás no llegan a ningún chequeo y se
avisan. Una diferencia de apoyo de hasta 2 cm no parte el muro.

| Caso | Qué comprueba | Resultado esperado |
|---|---|---|
| conv-basico | recinto con un divisorio | dos confinados; el divisorio no |
| conv-extremos | columnas a las caras; murito con columna enorme; extremo sin columna | solo `caras` confinado |
| conv-continuidad | apoyos completos, parciales y desalineados de dos pisos | tramos y continuidad (ver YAML) |
| conv-peru-desalineado | ejes corridos 0,10 y muro más largo arriba | `a2` sin apoyo; `b2` partido |
| conv-apoyo-parcial | muro sobre otro más corto y muro sobre uno sin confinar | un tramo apoyado y uno en el aire |
| conv-corte-sin-columna | falta columna donde termina el apoyo | ningún tramo del piso 2 confinado |
| conv-corte-con-columna | con esa columna | el tramo apoyado confinado |
| conv-columna-sin-apoyo | columna del piso 2 sin nada debajo | no confina |
| conv-centro-apoyado | apoyo solo en el centro | tres tramos; solo el central confinado |
| conv-columnas-desalineadas | 7 cm de desfase frente a 4 cm | con 7 cm no confina; con 4 cm sí |

Lecturas que aprueba junto con los casos:
1. **"Llega a la cubierta" = 95 % del tramo con muro confinado encima.** Ese 95 % es una tolerancia de la app; **ninguna
   norma lo fija**. Un muro con hasta 5 % sin cubrir cuenta con toda su longitud.
2. Un tramo de menos de 0,10 m se descarta y no cuenta en ningún sentido.
3. La misma conversión se aplica a Perú, sin un pasaje de la E.070 que fije estas tolerancias.

Corregido en el flujo, fuera de estos casos (solo autoprueba): la regla de la mitad (E.1.3.4.1.1) ahora se mide contra
la **pared completa** del 1.er piso; antes se comparaba con la parte apoyada y nunca fallaba.
