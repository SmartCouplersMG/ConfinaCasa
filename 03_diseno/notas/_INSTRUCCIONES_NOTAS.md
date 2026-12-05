# Instrucciones para redactar notas-tema (esquema §3.8)

Proyecto: app para propietarios autoconstructores de viviendas de mampostería/albañilería confinada de 1–2 pisos, Perú (E.070-2006 + E.030-2026, pre-chequeo) y Colombia (NSR-10 Título E, requisitos empíricos). Raíz: `C:\Sergio_Proyectos\0X_Otros\ConstruThon_AECODE_2026`.

## Qué es una nota-tema

Navegación y explicación. **No decide nada**: los resultados normativos salen del motor de reglas. La nota **no hereda campos normativos**; la aplicabilidad y la aprobación viven en cada regla.

## Fuentes y su autoridad

1. **Pasajes aprobados** (`04_reglas/pasajes/*.yaml`, `estado: aprobado`): única fuente de cifras, criterios, excepciones y fórmulas normativas. Cítalos por `pasaje_id`.
2. **Reglas aprobadas** (`04_reglas/PE/*.yaml`, `04_reglas/CO/*.yaml`): cita por `id`. Incluyen decisiones de interpretación de Sergio (P1–P5, C1–C4) y actas de la Comisión Asesora (Colombia).
3. **Fragmentos** (`02_corpus/fragmentos/*.jsonl`, `estado: candidato`): sirven para buscar y para tips, errores frecuentes y estadísticas de cartillas, manuales y tesis. Si una afirmación normativa sale solo de un fragmento, escribe "(referencia no verificada: `<id del fragmento>`, pág. N)". Ojo: en la copia UPN de la E.070 las fórmulas pierden números en la capa de texto; las cifras se toman de los pasajes.
4. Otros documentos de diseño útiles: `03_diseno/ESQUEMA_CORPUS.md` (§3.8 y §5), `03_diseno/COTEJO_E070.md`, `03_diseno/COTEJO_NSR10_E.md`, `04_reglas/tablas/README.md`, `05_demo/plano_prueba/README.md`.

Buscar: `python -I -X utf8 02_corpus/_scripts/indexar.py --buscar "palabras" --pais PE` (o CO; sin `--pais` busca todo). Leer un fragmento: busca su `id` en `02_corpus/fragmentos/<doc_id>.jsonl`.

## Licencias (columna `publicar_texto` de `02_corpus/inventario.yaml`)

- `si`: puedes citar textual breve con atribución.
- `no` o `por_confirmar`: **solo resumen con palabras propias** + cita (doc_id y página). Nada de copiar frases.
- UNGRD-2021 (CC BY-NC-ND): cita textual breve con atribución, sin adaptar su contenido como propio.
- CMN-2018 (CC BY-NC-SA): atribución; lo derivado queda bajo la misma licencia.
- Nunca inventes estadísticas: cada cifra no normativa lleva su fragmento y página.

## Formato del archivo `03_diseno/notas/<id>.md`

```
---
id: NOTA-<tema>
titulo: "<título>"
jurisdiccion: PE+CO        # PE | CO | PE+CO
estado: borrador
autor_borrador: claude (subagente)
revisado_por: null
reglas: [<ids de reglas>]
pasajes: [<pasaje_id>]
fragmentos: [<ids de fragmentos usados>]
notas_relacionadas: [<ids de otras notas>]
---
# <título>
## 1. Para qué sirve
## 2. Cómo se usa
## 3. Fórmulas y métodos clave      (con enlace a cada regla y pasaje)
## 4. Entradas necesarias
## 5. Límites de aplicabilidad
## 6. Explicación para el propietario   (lenguaje simple, sin jerga; nunca "su casa cumple")
## 7. Errores comunes
## 8. Cuándo consultar a un ingeniero
## 9. Conflictos entre fuentes      (país y versión de cada una)
## 10. Reglas, pasajes y fichas enlazadas
```

Separa siempre Perú y Colombia cuando el contenido difiera; nunca apliques la norma de un país al otro. En Perú el resultado global es un pre-chequeo que deriva al ingeniero (E.070 2.3). Extensión orientativa: 500–1.000 palabras. Español.

## Notas del recorrido de demo (ids fijos para enlazarse entre sí)

- `NOTA-densidad-longitud-muros`
- `NOTA-muros-que-cuentan`
- `NOTA-zona-y-suelo`
- `NOTA-espesor-efectivo`
- `NOTA-cuando-consultar-ingeniero`
- `NOTA-errores-fachada-cochera`
