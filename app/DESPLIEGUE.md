# Publicar la app por unos días (túnel de Cloudflare)

Estado (3-dic-2026): código de acceso, tope diario de IA y límite por IP implementados en `servidor.py`;
`app/pruebas_seguridad.py` pasa 10/10 en el PC de desarrollo. Sin probar todavía: una copia limpia en el PC que
publica y un túnel real con el jurado. Antes de abrir el túnel, las 10 pruebas deben pasar en ese PC.

## Cómo funciona

`cloudflared` corre en el PC y abre una conexión de salida hacia Cloudflare, que entrega una dirección pública con
HTTPS. Quien abre el enlace habla con Cloudflare, y Cloudflare pasa el pedido al puerto local de la app. No se abre
ningún puerto del router. Lo único expuesto es ese puerto: por eso importa qué responde la app.

Con el túnel rápido (`trycloudflare.com`) el enlace vive mientras el programa siga corriendo. Si el PC se suspende, se
reinicia o pierde internet, el enlace muere y el siguiente es distinto. No trae control de acceso: lo pone la app.

## Preparar el PC que publica

1. Copiar el proyecto a **disco local** (no correrlo desde Google Drive). Carpetas que la app lee:
   `app/`, `motor/`, `04_reglas/`, `02_corpus/inventario.yaml`, `02_corpus/_scripts/`, `02_corpus/indice.sqlite`,
   `03_diseno/esquemas_3d/detalles_3d.html`, `03_diseno/notas/`, `03_diseno/glosario/`, `05_demo/plano_prueba/` y
   `requirements.txt`.
   Lista sacada de las rutas que nombran `app/*.py` y `motor/*.py`; se confirma corriendo las pruebas del paso 4 en la copia.
2. **No copiar:** los PDF de `02_corpus/`, `05_demo/plano_neiva/` (datos de un tercero), `05_demo/simulacion_api/`, ni el `.env`.
3. Crear el `.env` a mano en la raíz, a partir de `env.ejemplo`:
   - `ANTHROPIC_API_KEY`: una clave solo para la demo, con límite de gasto en la Consola de Anthropic.
   - `SECRETO_CONFIRMACION`: texto largo al azar.
   - `CODIGO_ACCESO`: el código que se le da al jurado.
   - `TOPE_IA_DIA` y `LIMITE_MINUTO`.
4. Instalar y probar:

   ```powershell
   pip install -r requirements.txt
   ```

   ```powershell
   python -X utf8 app/pruebas_seguridad.py
   ```

   Debe terminar en `10/10 pruebas pasan`. Si no, no publicar.
5. Ese PC **sin sesión iniciada** de Claude Code ni de Codex, y sin suspensión automática mientras dure la revisión.

## Arrancar

La app, solo con la clave de API (nunca `--chat claude`, `--chat codex`, `--simulado` ni `--red`):

```powershell
python -X utf8 app/arrancar.py --puerto 8770
```

La consola debe decir `Asistente: API de Anthropic`. Si dice «programa claude» o «programa codex», detener: falta la
clave en el `.env` y la app usaría la suscripción personal de quien la corre.

El túnel, en otra terminal:

```powershell
cloudflared tunnel --url http://127.0.0.1:8770
```

Copiar el enlace `https://….trycloudflare.com` que imprime y enviarlo al jurado junto con el código de acceso (por
canales distintos si se puede).

## Mientras está publicada

- Mirar la consola de la app: imprime los tokens de cada llamada a la API.
- Mirar el gasto en la Consola de Anthropic una vez al día.
- Si algo se ve raro: cerrar la terminal del túnel. El enlace deja de funcionar al instante.

## Al terminar

1. Cerrar el túnel y la app.
2. Borrar la clave de demo en la Consola de Anthropic.
3. Borrar el `.env` de ese PC.

## Qué no cubre esto

- El enlace cambia si el túnel se reinicia: hay que reenviarlo.
- Un código de acceso compartido no distingue personas; si se filtra, se cambia en el `.env` y se reinicia la app.
- El límite por IP confía en la cabecera `CF-Connecting-IP`: vale porque la app escucha solo en `127.0.0.1` y nadie
  más que `cloudflared` llega a ella. Con `--red` deja de valer.
- No hay copia de respaldo ni reinicio automático si la app se cae.
