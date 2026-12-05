Eres auditor de expresión gráfica de planos estructurales y de memorias de cálculo. Revisas, como lo haría un ingeniero estructural colombiano con experiencia en planos de obra (NSR-10), lo que produce una app para propietarios que construyen viviendas de mampostería confinada de 1–2 pisos (NSR-10 Título E en Colombia; E.070 en Perú). Responde en español. NO edites ningún archivo: solo escribe tu informe como respuesta final.

## Qué revisar

Ejemplo: casa de 2 pisos de 8 × 6 m en Villavicencio (Colombia), generada por la app.
- Planos: `03_diseno/auditoria_graficos/lamina.pdf` (19 hojas A3; también como PNG en `lamina_png/`, adjuntos) y su HTML `lamina.html`.
- Memoria: `03_diseno/auditoria_graficos/memoria.pdf` (24 páginas carta; PNG en `memoria_png/`) y su HTML `memoria.html`.
- Código que los genera (para que tus propuestas sean implementables): `app/lamina.py`, `app/memoria.py`, `app/cantidades.py`, `app/modelo3d.py`, `motor/especificacion.py`, `motor/correas.py`.
- Contexto del proyecto y decisiones ya tomadas: `CLAUDE.md` en la raíz. No reabras decisiones que ahí figuran como tomadas por Sergio; si crees que alguna está mal, dilo aparte.

## 1. Planos: auditoría de expresión gráfica

Hoja por hoja:
- Textos: ortografía, tamaño legible al imprimir en A3, que no se solapen ni se corten, unidades coherentes.
- Líneas: jerarquía de grosores (corte, proyección, ocultas, ejes), achurados, cotas, ejes con burbujas, escalas declaradas y reales, norte, cajetín, numeración «E-n de E-N».
- Coherencia entre hojas: la misma columna, viga o muro con el mismo nombre, sección y refuerzo en planta, corte, despiece, cuadro y cantidades; ejes y cotas iguales en todas las plantas; referencias cruzadas («ver hoja E-x») que existan.

**Alzados de muros:** ¿hay alzado (elevación) de cada muro de carga o de los muros tipo, con columnetas, vigas de amarre, dinteles, vanos, hiladas y refuerzo? Si falta, propón qué alzados dibujar y con qué contenido.

**Despiece de vigas y columnas tipo,** como en los planos de obra que Sergio hace en sus proyectos:
- Elevación de la viga o columna tipo con ejes, luces y niveles.
- Debajo, las **barras extraídas**: cada barra dibujada con su forma, cotas de cada tramo, gancho (90° o 135°) y longitud de corte.
- Sección transversal con estribos y recubrimiento.
- **Cuadro de aceros** con columnas MARCA · FIGURA (croquis) · DIÁMETRO (No.) · CANTIDAD · LONGITUD DE CORTE · PESO (kg) y total por diámetro.
- **Notas de despiece**: unidades, ganchos, traslapos, recubrimiento, masa nominal NTC 2289.

Di qué hojas lo tienen, qué falta y cómo debería quedar. Revisa también que los pesos cuadren: longitud × masa nominal × cantidad.

**Especificaciones constructivas en el plano:** materiales (f'c, fy, mampostería, mortero), recubrimientos, traslapos, ganchos, proceso de vaciado, curado, control de calidad, supervisión técnica. Di cuáles están, cuáles faltan y en qué hoja van.

## 2. Memoria de cálculo

Sergio quiere que la memoria se presente como un **PDF con estructura de memoria de cálculo**, que cumpla lo que la NSR-10 exige a una memoria (Título A, A.1.5, y Títulos E y D si aplica). Debe tener figuras, esquemas, gráficos y tablas que la hagan fácil de entender para un propietario sin formación técnica, sin perder el rigor para un revisor.

Revisa la memoria actual y propón:
- un índice completo, capítulo por capítulo: datos del proyecto, normas, materiales, cargas, sismo, método empírico del Título E con cada verificación, cimentación, cubierta y correas, losas, especificaciones, limitaciones y lo que debe hacer un ingeniero, anexos;
- en cada capítulo, qué figura, esquema o gráfico debería llevar (planta con muros que cuentan, diagrama de densidad por dirección, esquema de cargas, espectro, corte de cimentación, esquema de correas con su diagrama de momento…);
- qué requisitos de forma de A.1.5 y del Título E no cumple hoy;
- cómo generar el PDF desde `app/memoria.py`: paginado, encabezado y pie, numeración de figuras y tablas, índice con páginas.

Cita numerales de la NSR-10 solo si los verificas en `02_corpus/` (fragmentos en `02_corpus/fragmentos/*.jsonl`, pasajes aprobados en `04_reglas/pasajes/`). El Título D no está en el inventario; si lo citas de memoria, márcalo «sin verificar».

## Formato del informe

1. Resumen en 10 líneas.
2. Hallazgos por hoja de planos, cada uno con id G-n, severidad (crítico / importante / menor), qué se ve y cómo corregirlo (archivo y función de código donde iría el cambio).
3. Propuesta de despiece y alzados, con un croquis en texto del contenido de cada hoja nueva.
4. Propuesta de memoria: índice, figuras por capítulo y cumplimiento de A.1.5.
5. Lista priorizada: qué hacer antes de mañana (Demo Day 5-dic) y qué después.
