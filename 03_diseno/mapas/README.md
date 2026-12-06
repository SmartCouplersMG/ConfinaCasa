# Mapas para elegir la ubicación (5-dic-2026)

Sergio autorizó la descarga el 5-dic-2026. Los archivos originales, sin modificar, están en `fuente/`; `convertir_mapas.py` genera los de la app en `app/web/mapas/<PAÍS>/`.

| Archivo en `fuente/` | Origen | Licencia | sha256 |
|---|---|---|---|
| `co_departamentos_q3.topo.json` (195 KB) | github.com/jacasta2/colombian_map, `from_shapefiles/departamentos/mapa_departamentos_q3.json` (MGN del DANE, TopoJSON) | MIT (`LICENSE_colombian_map.txt`) | b8ccdae7… |
| `co_municipios_q3.topo.json` (982 KB) | mismo repositorio, `from_shapefiles/municipios/mapa_municipios_q3.json` | MIT | 7ce08174… |
| `pe_departamental_simple.geojson` (140 KB) | github.com/juaneladio/peru-geojson (límites del INEI de 2007) | MPL-2.0 (`LICENSE_peru-geojson.txt`) | 3d34d545… |
| `pe_provincial_simple.geojson` (825 KB) | mismo repositorio | MPL-2.0 | 3663a2b5… |

## Qué hace el script

- Decodifica el TopoJSON.
- Redondea y simplifica: tolerancia de 0,02° en departamentos y de 0,006° en municipios y provincias.
- Pone a cada polígono el nombre de la tabla de la norma:
  - en Colombia, por el código DIVIPOLA del A-4;
  - en Perú, por el nombre sin tildes del Anexo II, con 6 alias para nombres escritos distinto en el mapa de 2007.
- Escribe un archivo por departamento, así la app baja solo el que se elige.

Los archivos de Perú en `app/web/mapas/PE/` son obra derivada de un archivo bajo MPL-2.0, así que siguen bajo esa licencia.

## Límites

- **Es un mapa orientativo.** La fila que se usa es la del desplegable, que sale de la tabla de la norma.
- **San Andrés está desplazado.** En el archivo de Colombia (sufijo `rJAC`), el autor acercó y agrandó el archipiélago para que se vea.
- **Bogotá aparece como parte de Cundinamarca.** El código DANE 11 se dibuja dentro de Cundinamarca, porque así está en el A-4.
- **Filas del A-4 sin polígono:** 27086 (Belén de Bajirá) y 94663 (Mapiripana). Se eligen con el desplegable.
- **Perú: falta la provincia de Putumayo (Loreto, creada en 2014).** No está en el mapa de 2007 y se elige con el desplegable.
