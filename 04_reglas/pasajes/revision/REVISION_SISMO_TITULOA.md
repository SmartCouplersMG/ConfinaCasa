# Hoja de revisión — `04_reglas/pasajes/SISMO_TITULOA_CO.yaml` (11 pasajes, 4-dic-2026)

Para aprobar uno por uno. Fuente: Título A de G:/My Drive/03_CORPUS (texto 2010) más el D.092/2011 y el D.945/2017.
Verificación independiente contra imagen: `VERIFICACION_SISMO_TITULOA.md`, **11/11 sin diferencias decisorias** (2 de forma; la omisión de A.2.4.1.2 ya está marcada con «[...]»).

| # | Pasaje | Qué fija (cifras) | Modificado por | Decisión que pide |
|---|---|---|---|---|
| 1 | A.2.4.1-A.2.4.2 | El perfil de suelo lo determina el geotecnista. Los depósitos inestables (ladera, licuables) quedan fuera. | — | **D1** perfil por defecto |
| 2 | Tabla A.2.4-1 | Perfiles A–F por v̄s: 1500 / 760 / 360 / 180 m/s; N̄ 50 / 15; s̄u 100 / 50 kPa. E: arcilla blanda de más de 3 m. | — | — |
| 3 | Tabla A.2.4-3 (Fa) | Fila D: 1,6 / 1,4 / 1,2 / 1,1 / 1,0 para Aa de 0,1 a 0,5; se interpola. | — | — |
| 4 | Tabla A.2.4-4 (Fv) | Fila D: 2,4 / 2,0 / 1,8 / 1,6 / 1,5; se interpola **con Av**. | D.092/2011 (Aa por Av) | — |
| 5 | A.2.5 | Grupo I, I = 1,00 (II 1,10; III 1,25; IV 1,50). | — | — |
| 6 | A.2.6.1 | Sa = 2,5·Aa·Fa·I si T ≤ TC; TC = 0,48·Av·Fv/(Aa·Fa); 1,2·Av·Fv·I/T; TL = 2,4·Fv. | — | — |
| 7 | A.4.2 | Ta = 0,049·h^0,75 (muros); Cu = 1,75 − 1,2·Av·Fv ≥ 1,2. | D.092/2011, D.945/2017 (fila Cw y ecuación A.4.2-4 suprimidas) | **D2** qué es h |
| 8 | A.4.3.1 | Vs = Sa·g·M; M sin carga viva salvo en depósitos (25 %). | D.092/2011 (N) | **D3** M sin carga viva; **D4** ¿aplica a una casa del Título E? |
| 9 | A.4.3.2 | Fx = Cvx·Vs; Cvx = mx·hx^k/Σ; k = 1 si T ≤ 0,5 s. | — | **D5** nivel de la cubierta liviana y la base |
| 10 | A.3.3.3 | R = φa·φp·φr·R0; φa = 1 por A.3.3.5.1; φr según A.3.3.8. | — | **D6** φr |
| 11 | Tabla A.3-1, fila 2.g | Mampostería confinada: R0 = 2,0 y Ω0 = 2,5. En zona alta, grupo I y 2 pisos; intermedia 12 m; baja 18 m. | D.092 agrega la fila 2.j y no toca la 2.g | — |

## Decisiones (propuesta de Claude entre paréntesis)

- **D1 Perfil de suelo por defecto.** A.2.4 no da ninguno. (Propuesta: D como supuesto rotulado, con aviso de que el geotecnista lo confirma. Del lado seguro sería E.)
- **D2 h en Ta = Ct·h^α.** A.4.0 no la define tras el D.945. (Propuesta: altura del último diafragma o viga de amarre; el verificador nota que en el original hn decía «Véase A.4.2.2», lo que apoya leerla como la altura del piso más alto medida desde la base. Para casas no cambia nada, porque T ≪ TC y queda en la meseta.)
- **D3 M sin carga viva** en vivienda. El 25 % solo aplica a depósitos. (Propuesta: sí.)
- **D4 ¿Una casa del Título E necesita Vs?** A.1.3.11 permite el método empírico E.3.6.4. (Propuesta: Vs solo en la vía de análisis (Título D), es decir, en la prueba 3D y para el ingeniero. No en el flujo del propietario.)
- **D5 Distribución en altura.** (Propuesta: un nivel por diafragma; el remate liviano se suma al último nivel con su peso. La base es la parte superior de la cimentación.)
- **D6 φr.** El literal (e) dice «otros sistemas: no hay requisitos especiales», pero el párrafo siguiente da 0,75 a quien no cumple (a) a (d). (Propuesta: φr = 1,0 por (e). La alternativa del lado seguro es 0,75 si no hay dos «vanos» de muro periféricos por lado.)

Lo que falta transcribir y la prueba 3D ya usa: **A.4.4** (E = Fs/R) y las combinaciones de **B.2.4.2**.
