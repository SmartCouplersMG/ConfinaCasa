# Revisión de los 12 casos de los chequeos de planta de Colombia

Fuente: `TC-CHEQUEOS-CO-plantilla.yaml`. Esperados calculados por un subagente que no vio el código; coinciden 12/12
(estado y número de faltas; no se compara el texto de cada falta). **APROBADOS por Sergio (30-nov-2026).** Un chequeo se libera
cuando todos sus casos están aprobados y pasan, y sus pasajes y documentos están aprobados y verificados.

| Caso | Chequeo | Situación | Esperado y cuenta a mano |
|---|---|---|---|
| col-recinto | columnas | recinto 4 × 3 con un muro en T, t 0,12, h 2,40 | **4 faltas:** sin columna en la T y en el extremo libre; dos tramos de 4,00 > 3,60 |
| col-jambas-y-divisorio | columnas | ventana con una jamba sin columna; divisorio | **1 falta:** la jamba; el divisorio no pide columna |
| col-35t | columnas | t 0,10, tramos de 3,50 | **cumple:** 35 t = 3,50 y la igualdad pasa |
| abert-cumple | aberturas | muro de 6 m con dos ventanas de 1 × 1 | **cumple** |
| abert-varias | aberturas | muro de 4 m, puerta y ventana | **4 faltas:** longitud 2,5 ≥ 2,0; área 39,7 %; separación 0,40; puerta en esquina |
| anillo-borde-y-desfase | anillos | muro corrido 5 cm y borde a medias | **2 faltas** |
| anillo-viga | anillos | borde cerrado por viga sin muro | **cumple** (con aviso al ingeniero) |
| cim-anillos | cimentación | muro sin viga y dos anillos estrechos | **3 faltas:** E.2.1.4 y dos de largo/ancho 3,25 |
| cim-medidas-un-piso | cimentación | sobrecimiento de 60 mm | **1 falta** |
| cim-medidas-ciclopeo | cimentación | viga angosta y piedra grande | **2 faltas:** 250 < 300; piedra 180 > 150 |
| losa | losa aligerada | placa de 45 mm | **1 falta** |
| espesor | espesor y altura | zona intermedia, 2 pisos | **3 faltas:** 100 < 110; 2,60 > 2,50; 2,40 > 2,375 |

## Lecturas que usted aprueba junto con los casos

1. **Losa:** E.5.1.5.1.3 dice que la placa "debe ser de 50 mm", sin la palabra "mínimo". Se lee como mínimo.
2. **Aberturas:** separación **mayor** que 0,50 (0,50 exactos no pasa); frente a la "mitad de la dimensión mínima" rige
   la mayor de las dos aberturas. En longitud, el 50 % exacto no pasa; en área, el 35 % exacto sí.
3. **Cimentación:** la relación largo/ancho de E.2.1.5 se mide con las dimensiones interiores.
4. **Anillos:** todo borde de paño y de vacío exige muro o viga. Con losa maciza de 75 mm o más con el refuerzo dentro,
   E.4.4.3 b) permite no poner la viga: el chequeo **no lo detecta**, solo lo advierte, y puede dar un hallazgo falso.
5. **Columnas:** la separación se mide solo entre columnas existentes; el extremo sin columna sale como falta aparte.

## Lo que estos chequeos NO comprueban

Cuando un requisito pasa pero solo se miró una parte, sale como `cumple_parcial` con el motivo (lista en
`motor/requisitos_co.py`, `PARCIAL`): acero y estribos de cimentación, sección y refuerzo de columnas y vigas, vigas
alrededor de los vanos, culatas, torta y refuerzo de la losa aligerada, entre otros.

Cobertura de casos: no hay caso de dos pisos para columnas, ni de anillo de cimentación no rectangular, ni de datos
faltantes.
