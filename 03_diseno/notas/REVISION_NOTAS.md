# Guía de revisión de las notas-tema (Sergio)

Las 6 notas pasaron el auditor (`_auditar_notas.py`: estructura, enlaces, pasajes aprobados, licencias) y el cruce de cifras normativas con los pasajes. Lo que **no** puede revisar una máquina, y queda para ti:

1. **¿La explicación es técnicamente correcta?** Sobre todo la sección 6 (texto para el propietario) y la 7 (errores comunes).
2. **¿Las decisiones de interpretación están bien contadas?** (P1–P5, C1–C5).
3. **¿Aceptas las "referencias no verificadas" tal como están marcadas,** o las convertimos en pasajes aprobados?
4. **¿El tono para el propietario es el que quieres?** Nunca debe decir "su casa cumple".

Para aprobar una nota: dime "aprobada" (yo cambio `estado: aprobada` y `revisado_por: Sergio <fecha>`) o dime qué corregir.

## Orden sugerido (de más a menos visible en la demo)

| # | Nota | Palabras | Qué mirar con más cuidado |
|---|---|---|---|
| 1 | [NOTA-densidad-longitud-muros](NOTA-densidad-longitud-muros.md) | 1.517 | Que la comparación PE/CO (densidad 1,25 % frente a Lmin con Mo) no sugiera que una norma es "más segura". Los números del plano de prueba van como ejemplo |
| 2 | [NOTA-cuando-consultar-ingeniero](NOTA-cuando-consultar-ingeniero.md) | 1.459 | La lista de motivos de derivación y su traducción a los estados de §5 (propuesta del subagente). Que en Perú todo resultado deriva (E.070 2.3) |
| 3 | [NOTA-muros-que-cuentan](NOTA-muros-que-cuentan.md) | 1.206 | Las actas 126 y 133 (no están en el inventario), la decisión C4 y la explicación de "muro que cuenta" |
| 4 | [NOTA-zona-y-suelo](NOTA-zona-y-suelo.md) | 1.196 | El cuestionario de suelo (las 6 preguntas siguen siendo sugerencia de Claude) y S2 sin Vs30 = normativo |
| 5 | [NOTA-espesor-efectivo](NOTA-espesor-efectivo.md) | 1.227 | t ≥ h/20 y h/25 (sin pasaje) y la Tabla E.3.5-1 (sin cifras; recuerda el error 100/110 mm del caso Neiva en tu vault) |
| 6 | [NOTA-errores-fachada-cochera](NOTA-errores-fachada-cochera.md) | 1.688 | Las estadísticas: Mosqueira-Tarque con cifras (permiso de datos "sí"); Swisscontact y Kuroiwa sin cifras (permiso "no"/"por confirmar") |

Las seis superan las 1.000 palabras orientativas. Si prefieres notas más cortas para la app, se puede hacer un resumen por nota.

## Referencias no verificadas (afirmaciones normativas sin pasaje aprobado)

Están marcadas en el texto. Para cada una puedes: (a) aceptarla como "referencia no verificada" (la app la mostraría con esa etiqueta) o (b) pedirme que redacte su pasaje para que lo apruebes con su imagen.

| Numeral | Fragmento | Notas que lo usan |
|---|---|---|
| E.070 2.3 (los mínimos no eximen del diseño) | `E070-2006#2.3` | cuándo consultar |
| E.070 19.1a (t ≥ h/20; h/25) — **la capa de texto pierde las cifras** | `E070-2006#19.1` | espesor |
| E.070 20.1 (confinamiento, columnas ≤ 2h y ≤ 5 m) | `E070-2006#20.1` | muros que cuentan |
| E.070 Tabla 2 y definición de unidad hueca/tubular | `E070-2006#5.3`, `E070-2006#3.*`, `E070-2006#31.*` | errores fachada |
| E.030 10.3 (Anexo II lista distritos por zona) | `E030-2026#10.3` | zona y suelo |
| NSR-10 E.3.4.1 (vanos ≤ 35 % del área del muro) | `NSR10-TituloE#E.3.4` | errores fachada, muros que cuentan |
| NSR-10 E.3.5 / Tabla E.3.5-1 (espesores mínimos) — **la capa de texto no trae los valores** | `NSR10-TituloE#E.3.5` | espesor |
| NSR-10 E.3.6.3 (longitudes similares; un plano ≤ mitad) | `NSR10-TituloE#E.3.6` | densidad |
| NSR-10 E.5.3 (muros divisorios no estructurales) | `NSR10-TituloE#E.5.3` | muros que cuentan |
| D.945/2017: A.1.3.11 y E.1.1.1.1 (alcance) | `Decreto-945-2017#p7`, `#p34` | cuándo consultar |

Recomendación de Claude: convertir en pasaje los que la demo puede mostrar (2.3, 20.1, Tabla 2, E.3.4.1, A.1.3.11). Los dos con fórmulas o tablas rotas en la capa de texto (19.1a y Tabla E.3.5-1) solo se pueden transcribir desde la imagen.
