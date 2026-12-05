# Simulación de la app con IA sin gastar API (2-dic-2026)

Pedido de Sergio: operar la app como un usuario, con agentes de Claude Code haciendo de modelo
(Sonnet lee el bosquejo y propone mejoras; Haiku responde el chat), para ver cómo operaría la API publicada.

## Cómo se simuló

- `python -X utf8 app/arrancar.py --simulado 05_demo/simulacion_api/pedidos` (en launch.json: «app-simulada», puerto 8771).
- En ese modo, cada vez que la app llama al modelo, el servidor deja el pedido en `pedidos/pedido_<n>_<rol>.json`
  (las imágenes van aparte) y espera `respuesta_<n>.json`. Un agente de Claude Code con el mismo modelo lee el pedido
  y escribe la respuesta. Lo que vuelve pasa por las mismas revisiones que una respuesta de la API.
- Los agentes solo podían leer el pedido. Diferencia con la API real: el agente corre dentro de Claude Code (otro prompt
  de base y herramientas), así que el parecido es alto, pero no es idéntico.
- Modelos por función (decisión de Sergio): chat `claude-haiku-5-5`; lector y mejora `claude-sonnet-5-5`
  (`MODELO_CHAT`, `MODELO_LECTOR`, `MODELO_MEJORA`).

## Recorrido (Colombia, Villavicencio)

1. **Bosquejo**: `bosquejo_mano_alzada.png` (`hacer_bosquejo.py`): la casa de prueba 6 × 10 m de 2 pisos dibujada a mano,
   sin columnas.
2. **Lectura (agente Sonnet)**. Primer intento rechazado por la app: nombró «P1…P6» los nudos del 2.º piso y el validador
   exige «N…». **Corregido en el prompt del lector** (regla explícita de ids). Segundo intento: 11 muros, 6 vanos, ambos pisos
   correctos (portón 2,60, puerta 0,90, abertura al patio 3,00, ventanas 1,50 y 3,00, muro interior del 2.º piso con puerta).
   Capturas `02_lectura_cargada.png`, `03_lectura_piso2.png`.
3. **Dos fallas del front que también habrían pasado con la API real, corregidas**:
   - La lectura nunca se cargaba: al crear el plano nuevo, el front creía que «usted empezó otro plano» y la guardaba
     aparte, y en la pantalla de inicio ese aviso no se ve. (`leeFoto` en `app/web/index.html`.)
   - La puerta de 0,90 dibujada contra la esquina bloqueaba la revisión (se exigen 10 cm de muro). Ahora la app la corre
     hasta 15 cm y lo anota como ADVERTENCIA en los supuestos (regla del 2-dic: las validaciones no bloquean).
     Efecto visible: queda un tramo de muro de 10 cm junto a la esquina.
4. **Revisión** (`04_revisada.png`): con hallazgos, 8 hallazgos y 22 sin dato (el bosquejo no trae columnetas).
5. **Mejorar columnetas**: la propuesta del programa salió con una sola opción (27 columnetas; no sobraba ninguna), así que
   no se llamó a la IA, como está previsto. Tras aceptarla y revisar de nuevo: 10 hallazgos y 8 sin dato.
   Para probar la elección por IA se usó la casa de 6 × 8 m con dos opciones (36 y 38 columnetas, ambas con 10 hallazgos).
   **El agente Sonnet eligió la de 36 y la explicó sin cifras ni normas; la app la aceptó** (`resultado_mejora_columnas.json`).
6. **Mejorar muros**: hoy lo hace solo el programa (sin IA): 9 cambios de muros y aberturas y 4 vigas de cimentación,
   uno de ellos un muro de 6 m que cruza la cochera (`06_mejorar_muros.png`); según la app quedan unos 2 problemas.
   Como prueba de lo que podría hacer la API, un agente Sonnet propuso 3 opciones menos intrusivas (no corta la cochera
   ni la escalera). Revisadas con el motor (`verificar_opciones_muros.py`): 12 problemas de base → **9, 9 y 8**.
   Son más fáciles de aceptar, pero arreglan bastante menos que el programa: la IA no ve las cifras de lo que falta.
   Esto **no está en la app**: es una función por diseñar.
7. **Chat (agente Haiku)**, «¿Qué profundidad debe tener la cimentación de mi casa de dos pisos?»: Haiku respondió con
   E.2.2.4 (500 mm, sobrecimiento de 80 mm, ciclópeo si el suelo competente está a más de 700 mm). El verificador descartó
   la redacción (cifras no literales), pero esta vez la app mostró el pasaje citado E.2.2.4 tal cual (`resultado_chat.json`).
   Con Sonnet por la API real (prueba anterior) salió el mensaje genérico «No puedo darle una respuesta verificada».

## Costo estimado con la API real

| Función | Modelo | Medido o estimado | Por uso |
|---|---|---|---|
| Leer bosquejo | Sonnet 5.5 | medido con la API: 3.238 tokens de entrada, 6.768 de salida | ≈ US$0,074 |
| Elegir columnetas | Sonnet 5.5 | medido con la API: 3.591 / 644 | ≈ US$0,014 |
| Chat | Haiku 5.5 | estimado: unos 7.500 / 1.000 tokens a US$0,10 / 0,50 por millón | ≈ US$0,001 |
| Opciones de muros (por diseñar) | Sonnet 5.5 | estimado: unos 10.000 / 2.000 | ≈ US$0,04 |

Una casa (bosquejo, una mejora y 10 preguntas) cuesta unos US$0,10; con US$200, unas 2.000 casas.

## «Mejorar muros» con IA (construido después de la simulación)

- La IA (Sonnet) propone hasta 3 opciones menos intrusivas; el motor revisa cada una y solo muestra las que arreglan algo.
  Se descarta una opción si arregla lo mismo que otra que cambia menos.
- Simulación (`pedir_mejora_muros.py` → `resultado_mejora_muros_ia.json`): el agente Sonnet propuso 3 opciones.
  1. Correr la ventana del 2.º piso sobre el portón: arregla 1.
  2. Lo anterior y un muro en y = 5 con paso: arregla 7 (3 por completo y 4 en parte).
  3. Lo anterior y dos muros cortos: arregla lo mismo que la 2 y la app la descartó.
- En la app (`07_mejorar_muros_ia.png`, `08_aceptada_opcion_ia.png`): al aceptar la opción 2 y revisar, se pasa de 10 a 4
  hallazgos, los mismos 4 que predijo el servidor. El programa deja unos 2, pero mete un muro que cruza la cochera.

## Escalera dibujada (2-dic)

- La app no sabía dónde iba la escalera; por eso descartaba una opción de la IA que dejaba 1,50 m junto a ella.
- Ahora el usuario la marca con «+ Escalera» (dos clics) o el lector la devuelve si está dibujada en el bosquejo. Vale para
  los dos pisos y no sale en planos ni cálculos.
- Ni el programa ni la IA pueden proponer un muro que la atraviese; un muro en su borde sí vale.
- Captura `11_escalera_marcada.png`.
