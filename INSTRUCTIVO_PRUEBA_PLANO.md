# Instructivo: prueba de un plano de Sergio (de punta a punta)

Escrito el 30-nov-2026 para que otra sesión retome el trabajo. Responde siempre en español. Lee antes `CLAUDE.md` (decisiones y reglas de trabajo) y `03_diseno/METODOLOGIA_PE_CO.md` (qué fija la norma, pieza por pieza).

## 1. Qué se prueba

Sergio pasa un plano (foto o PDF) y la ubicación. Claude hace a mano el paso que en la app hará un LLM: leer el plano y armar la tabla de muros. Sergio confirma la tabla. Después corren el flujo de evaluación y el generador de especificaciones para **Perú y Colombia por separado**.

Todavía no hay app ni modelo de visión elegido (ver `CLAUDE.md`, pendiente 7). La tabla confirmada por Sergio es el centro del flujo: nunca evalúes con medidas que él no haya confirmado.

## 2. Datos que hay que pedirle a Sergio (si el plano no los trae)

- Ubicación en cada país. En Perú: departamento, provincia y distrito; hay 4 distritos llamados Miraflores, así que pide la provincia. En Colombia: departamento y municipio.
- Número de pisos (1 o 2) y uso (vivienda).
- Espesor de muro. En Perú, el espesor efectivo sin tarrajeo, en m. En Colombia, en mm por nivel.
- Altura libre entre elementos horizontales de confinamiento (sobrecimiento a solera), en m.
- Techo y entrepiso. En Perú: espesor de la losa de techo (m); y para la Tabla 9.1, la luz, el tipo (`maciza` o `nervada`) y el apoyo. En Colombia: `losa_concreto` o `liviana`; si la losa de entrepiso es maciza; área de cubierta y área de entrepiso.
- Suelo. En Perú: perfil (S0–S4) o el cuestionario Q1–Q6. En Colombia: seco o húmedo, para el recubrimiento de cimentación.
- Acabado del muro en Perú (`tarrajeado` o `caravista`) y fy del acero, que la E.070 no fija.

## 3. Pasos

1. **Transcribir el plano** a la carpeta `05_demo/plano_<nombre>/`, con el mismo formato de `05_demo/plano_prueba/`:
   - `datos_generales.yaml`
   - `muros.csv` con las columnas `id,piso,direccion,x0,y0,x1,y1,L,t,portante,confinado,continuo_cimentacion,tiene_abertura,nota`, medidas a ejes en m
   - `aberturas.csv`
   - una lista de **columnas** (centros x, y)
   
   Marca lo que leíste del plano y lo que supusiste. Un muro con vano se parte en tramos.
2. **Hoja de confirmación para Sergio.** Muestra la tabla de muros, las columnas y los supuestos, y si ayuda, un dibujo de control: puedes adaptar `05_demo/plano_prueba/dibujar_plano.py` o el visor de `05_demo/plano_usuario_12x10/`. **Espera su OK fila por fila.** Si corrige algo, corrige el CSV, no el resultado.
3. **Armar la entrada** de cada país, como hace `entrada_plano_prueba()` en `motor/flujo.py`:
   - Campos de las reglas (`pais`, `N`, `uso`, `tipologia`, `ubicacion`, `muros`, y `Ap_p` + `perfil_suelo` en PE o `tipo_cubierta` + `area_cubierta` + `area_entrepiso` + `t_n` en CO).
   - Más `x0`, `y0`, `x1`, `y1` por muro, y `columnas`, `altura_libre`, `rect` (CO) y `losa` (PE).
   - En PE el campo de continuidad es `continuo_a_cimentacion`; en CO es `continuo_desde_cimentacion`.
   - Cada muro con `origen: plano_acotado` o `usuario_confirmado`.
4. **Correr** (desde la raíz del proyecto; en la consola de Windows usa `python -I -X utf8`):
   ```
   python -I -X utf8 -c "import sys; sys.path.insert(0,'motor'); import flujo, json; e = ...; print(json.dumps(flujo.a_json(flujo.evaluar(e)), ensure_ascii=False, indent=1))"
   ```
   Mejor: un script `05_demo/plano_<nombre>/evaluar.py` que lea los CSV, llame a `flujo.evaluar(e)` para PE y para CO, y a `especificacion.especificacion_pe(...)` y `especificacion.especificacion_co(...)`, y guarde `resultado_PE.json` y `resultado_CO.json`.
5. **Informe a Sergio**, separado por país:
   - `estado_global`
   - la regla de densidad o Lmin, con los muros que cuentan por dirección
   - cada chequeo con su valor, límite y pasaje
   - `no_evaluados` con su motivo
   - la especificación por pieza
   
   Cómo se dice el resultado:
   - **Perú:** nunca "cumple". Es un pre-chequeo de mínimos y lo firma un ingeniero.
   - **Colombia:** "verificación incompleta" mientras haya `PENDIENTES_CO`.
   
   Cada cifra lleva su numeral. Lo que la norma no fija se dice como "lo dimensiona el ingeniero" o "ilustrativo".
6. **Antes de decir "listo"**, corre los validadores (sección 5) y muestra la salida.

## 4. Límites que hay que decir siempre

- **Generador de especificaciones:** está en `borrador_sin_pruebas`; sus 4 casos (`04_reglas/pruebas/TC-ESPECIFICACION-plantilla.yaml`) esperan la revisión de Sergio.
- **Fuera del flujo del propietario:** en Perú quedan las cargas, 19.1b, Vm, 27.1 y el cortante basal, que necesitan datos del ingeniero.
- **Reglas en borrador, no se evalúan:** ubicación de columnas (E.4.3.3 / 20.1) y anillos/diafragma (E.4.4.3 / 14). Para revisar bordes de losa sin viga se puede usar `bordes_libres()` de `05_demo/plano_usuario_12x10/revisar.py` como prototipo, avisando que no está liberado.
- **Colombia:** E.3.5 (espesor) y E.3.4 (aberturas) tienen método escrito pero no tienen pruebas de Sergio.
- **Recubrimientos:**
  - Columnas y vigas de amarre en CO: 20 mm por C.7.7.1 (c), decisión de Sergio.
  - Cimentación en CO: 50 o 75 mm (E.6.2.3).
  - Columnas y soleras en PE: 20 o 30 mm (E.070 11.10).
- **Decisiones abiertas** que pueden aparecer: D-2, D-3, D-4 (zona 4: Lima), D-6, D-8, D-9, el patrón de estribos de PE frente al s calculado, y el gancho de 135° en CO.
- **Ubicación:** si la fila de la tabla Anexo II o A-4 no está aprobada, la regla da `no_evaluable`. Se muestra el valor como "no verificado" y se le pide a Sergio aprobar la fila en `04_reglas/tablas/aprobaciones.csv`.

## 5. Validadores (todos deben pasar)

```
python -I -X utf8 motor/correr_pruebas.py      # 24/24
python -I -X utf8 motor/puerta.py               # 2/6 reglas; 28/28 métodos y piezas; sale con código 1 por las 4 reglas en borrador

python -I -X utf8 motor/casos_tuberia.py        # 35/35 casos del cálculo ciego, todos aprobados
python -I -X utf8 motor/chequeos_co.py          # autoprueba OK y 12/12 casos del cálculo ciego
python -I -X utf8 motor/requisitos_co.py        # autoprueba OK (81 requisitos)
python -I -X utf8 motor/proyecto.py             # formato y validador, con los ataques de la revisión adversarial
python -I -X utf8 motor/plano.py
python -I -X utf8 motor/informe.py
python -I -X utf8 motor/asistente.py            # búsqueda, herramientas y verificador (con modelo falso)
python -I -X utf8 03_diseno/evaluacion/evaluar_asistente.py   # pasajes 36/41 casos; fuentes 42/45
python -I -X utf8 motor/geometria.py            # autoprueba de áreas y rectángulo OK
python -I -X utf8 motor/global_pe.py            # autoprueba 26.4 OK y 66/66 comparaciones con los casos aprobados
python -I -X utf8 motor/metodos.py              # autoprueba OK
python -I -X utf8 motor/flujo.py                # autocomprobación del flujo OK
python -I -X utf8 motor/especificacion.py       # autoprueba OK (toda cifra cita un pasaje aprobado)
python -I -X utf8 03_diseno/notas/_auditar_notas.py
python -I -X utf8 03_diseno/evaluacion/validar_set.py   # top3 40/46, top5 44/46
```

## 6. Reglas de trabajo (de CLAUDE.md, no saltarlas)

- Valores normativos solo de pasajes aprobados, con numeral, leídos de la imagen.
- No cambies una aprobación, un esperado ni una decisión sin el OK explícito de Sergio.
- Perú y Colombia siempre por separado.
- Actas: solo `ACTA_*.md`, nunca los `.notes.md`, y sin nombres de consultores.
- Pide permiso antes de descargar.
- Ningún secreto en el chat ni en git.
- Registra cada decisión nueva en `CLAUDE.md` (y en `IDEA.md` si es de producto).

## 7. Después de la prueba (orden sugerido)

1. Si la prueba muestra errores del flujo, corrígelos con un caso nuevo en la autocomprobación de `flujo.py`.
2. Pedir a Sergio las pruebas de E.3.5 y E.3.4 para poder cerrar Colombia.
3. Lámina A3 en PDF desde `flujo` + `especificacion` (METODOLOGIA_PE_CO.md §4, paso 2).
4. Probar 2–3 modelos de visión con este mismo plano y con `05_demo/plano_prueba` contra la tabla confirmada. Esto sirve para la decisión de stack.
