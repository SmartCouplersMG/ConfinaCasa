# Tablas decisorias (esquema §3.6 y §7.4)

Generadas el 29-nov-2026 por Claude. **Toda fila está `pendiente`**: la regla que la usa devuelve `no_evaluable` hasta que Sergio la apruebe contra la imagen de la página (`estado: aprobada`, `revisado_por: Sergio`).

## Método

Dos transcripciones independientes de la capa de texto de cada PDF (los dos PDF son digitales, no escaneados), con librerías y algoritmos distintos, comparadas celda por celda:

- **T1, PyMuPDF.** Para el A-4: palabras agrupadas por renglón y columnas por coordenada x. Para el Anexo II: celdas reconstruidas con las líneas horizontales de la cuadrícula y los rectángulos del encabezado.
- **T2, pdfplumber.** `find_tables()` con relleno hacia abajo de las celdas combinadas.

Lo que no coincide queda en `*_discrepancias.csv` y se resolvió mirando la imagen (abajo). Los scripts están en `_scripts/` y regeneran todo:

```
python -I 04_reglas/tablas/_scripts/extraer_A4.py 02_corpus/09_NSR-10_Titulo-A_Requisitos-sismo-resistencia.pdf 04_reglas/tablas 04_reglas/tablas/fuentes/A4_modificaciones.csv
python -I 04_reglas/tablas/_scripts/extraer_AnexoII.py 02_corpus/01_E030-2026_RM183-2026.pdf 04_reglas/tablas
```

## TAB-CO-A4.csv — Aa por municipio (NSR-10 Apéndice A-4 vigente)

| Dato | Valor |
|---|---|
| Municipios | 1.123 (1.117 del A-4 de 2010 + 6 agregados por el D.945/2017) |
| T1 / T2 de acuerdo en todo | 1.113 |
| Omisión de nombre en T1 (valores iguales) | 3: Santa Marta 47001, Pereira 66001, Yopal 85001 |
| Solo en T1 | 1: Sevilla 76736. **Verificado en la imagen** (pág. 175): 0.25 / 0.20 / Alta / 0.13 / 0.08 |
| Corregidos por el D.092/2011 | 29 (columna `valores_2010` guarda el valor derogado) |
| Agregados por el D.945/2017 | 6 (Norosí, Guachené, San José de Uré, Tuchín, Nariño, Coveñas) |
| Aa = 0,45 / 0,50 | 7 / 4 municipios → Mo extrapolado (regla Mo, C2) |

**El doc 09 (Título A, ene-2010) no trae las correcciones del D.092/2011.** Las 29 correcciones y las 6 adiciones están en `fuentes/A4_modificaciones.csv`, transcritas dos veces: del Markdown del decreto en el corpus de Sergio (`G:\My Drive\03_CORPUS\...\Decreto-092-del-17_01_2011.md`) y leyendo la imagen de las págs. 9–11 del PDF del D.092 y la pág. 18 del D.945. Coinciden las 35. Ejemplos de lo que cambia: Villavicencio Aa 0,25 → 0,35; Lloró 0,40 → 0,25; Río Quito 0,35 → 0,40; Ubalá 0,35 → 0,25.

## TAB-PE-E030-AnexoII.csv — zona sísmica por distrito (E.030-2026 Anexo II)

| Dato | Valor |
|---|---|
| Distritos | 1.892 en 26 departamentos (incluye el Callao) |
| T1 / T2 de acuerdo en zona | 1.884 |
| Zona distinta | 7 (Ocros) + 1 solo en T1 (San Cristóbal de Raján): artefacto de T2. El nombre "SAN CRISTÓBAL DE RAJÁN" se sale de su celda y T2 lee la "N" como parte de la zona ("3 N"). **Verificado en la imagen** (pág. 44): los 8 distritos de Ocros son zona 3, como T1 |
| Diferencias solo en el texto de ÁMBITO | 15 (T1 lee "UN", T2 "UN DISTRITO"); no deciden nada |
| Control con la columna ÁMBITO ("TRES DISTRITOS" = 3 filas) | 0 errores en T1 y en T2 |
| Zonas | 1: 32 · 2: 696 · 3: 799 · 4: 365 |

`ubigeo` está vacío: el Anexo II no lo trae. La clave hoy es (departamento, provincia, distrito) con el nombre tal como está en la norma.

## Revisión de Sergio

Las aprobaciones se registran en `aprobaciones.csv` (tabla, clave, revisor, fecha, recorte de evidencia en `revision/`); los scripts las aplican al regenerar, así que no se pierden.

Aprobadas (29-nov-2026): Huancayo, Junín (zona 3) y Villavicencio, Meta (Aa 0,35, vigente por el D.092/2011). Son las ubicaciones del recorrido de demo.

Siguiente:

1. Empezar por las filas del recorrido de demo (el distrito y el municipio del plano de prueba): comparar contra la página indicada en `fila_pagina` / `pagina_pdf` y marcar `aprobada`.
2. Después, por lotes. Las filas con `transcripciones` distinto de `coinciden` ya están resueltas arriba, pero son las primeras que conviene mirar.

## TAB-ACESCO-Metaltub.csv — tubería estructural cuadrada y rectangular (2-dic-2026)

Fuente: ficha técnica Acesco Metaltub No. 16, agosto 2023 (`02_corpus/_catalogos/Acesco_ficha-tecnica-metaltub.pdf`, sha256
732f1daa…; catálogo de fabricante, **no va al repo público**). ASTM A500 / NTC 4526 Grado C, Fy 345 MPa, Fu 425 MPa (pág. 2).
Script: `python -I -X utf8 04_reglas/tablas/_scripts/extraer_metaltub.py`.

- **Doble transcripción:** T1 PyMuPDF y T2 pdfplumber, peso por columna de espesor (x del encabezado) y referencia (y del
  rótulo). 93 celdas en cada una, **0 discrepancias** (`TAB-ACESCO-Metaltub_discrepancias.csv` vacío). Las 93 celdas son
  las que se cuentan en la imagen (48 rectangulares + 45 cuadradas) y las 63 secciones se revisaron una por una contra
  `revision/Acesco_Metaltub_p3.png` y `_p4.png` (Claude, 2-dic). En referencias de dos renglones, arriba = galvanizado.
- **Propiedades calculadas, no del catálogo:** A, Ix, Iy, Sx, Sy, Zx, Zy, rx, ry con `motor/correas.propiedades`, espesor
  nominal y esquinas de radio exterior 2t e interior t (convención del Manual AISC; ASTM A500 solo limita el radio a 3t:
  **supuesto**). El espesor de diseño (0,93 t en Colombia, F.2.2.4.2) lo aplica `correas.py`, no el CSV.
- **Control de peso:** con 7850 kg/m³ el peso calculado sale 2–5 % menor que el de la ficha; con esquinas vivas la
  diferencia es −2 % a −0,2 %: la ficha parece calcular con esquinas vivas. Las propiedades con radio quedan del lado
  seguro; el peso propio de la correa usa el peso de la ficha (el mayor).
- Todas las filas con `revision: pendiente` hasta que Sergio las apruebe.
