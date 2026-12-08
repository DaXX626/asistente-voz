# Asistente de voz para Windows

Asistente manos libres que escucha la palabra clave **"asistente"**, entiende órdenes en español usando Gemini y las ejecuta: controla aplicaciones, navega en Brave, reproduce videos de YouTube y maneja bases de datos PostgreSQL con lenguaje natural.

## Características

- Escucha continua con detección de silencio: después de decir "asistente", el sistema procesa tu frase completa y sigue atento unos segundos para una orden de seguimiento.
- Transcripción local con Whisper (no envía tu audio a la nube).
- Respuestas habladas con voz neuronal (edge-tts).
- Ventana flotante minimalista con la última orden, la respuesta, la base de datos activa y un botón **Corregir**.
- PostgreSQL en lenguaje natural: cambiar de base, crear bases de datos, crear tablas con tipos de datos inferidos y consultar tablas.
- Control de Brave: listar videos de la pestaña de YouTube y reproducir uno por su posición ("reproduce el 5to video").
- Control de Windows: abrir, cerrar o enfocar aplicaciones, escribir texto y ejecutar atajos de teclado.

## Requisitos

- Windows 10 u 11.
- Python 3.12 (recomendado 3.12.10).
- PostgreSQL con un usuario y contraseña accesibles desde `localhost`.
- Brave instalado (para las funciones de YouTube).
- Micrófono y altavoces predeterminados configurados en Windows.
- Una clave de API de Gemini: https://aistudio.google.com/apikey
- Opcional: GPU NVIDIA con CUDA para transcripción más rápida.

## Instalación

1. Clona o copia la carpeta del proyecto y abre una terminal en ella.

2. Crea y activa el entorno virtual:

   ```
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   Si PowerShell bloquea la activación, ejecuta una vez:

   ```
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```

3. Instala las dependencias:

   ```
   python -m pip install --upgrade pip
   pip install webrtcvad-wheels
   pip install google-genai python-dotenv psycopg2-binary sounddevice faster-whisper numpy edge-tts pygame pyautogui pyperclip pygetwindow AppOpener playwright
   python -m playwright install chromium
   ```

   `webrtcvad-wheels` evita tener que instalar Microsoft C++ Build Tools.

4. Crea un archivo `.env` en la raíz del proyecto:

   ```
   GEMINI_API_KEY=tu_clave_de_gemini
   PG_HOST=localhost
   PG_PORT=5432
   PG_USER=postgres
   PG_PASSWORD=tu_contraseña
   PG_DB_INICIAL=postgres
   BRAVE_DEBUG_PORT=9222
   PALABRA_ACTIVACION=asistente
   SILENCIO_FIN_SEG=1.0
   VENTANA_CONVERSACION_SEG=8
   WHISPER_MODELO=small
   WHISPER_DEVICE=cpu
   HF_TOKEN=opcional
   ```

   No subas el `.env` a ningún repositorio. Incluye `.env` y `venv/` en un `.gitignore`.

5. La primera ejecución descarga el modelo de Whisper (unos 500 MB). Necesitas conexión a internet para esa descarga.

## Configuración de Brave

Para que el asistente lea la lista de YouTube, Brave debe abrirse con depuración remota. Crea un acceso directo con este destino:

```
"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" --remote-debugging-port=9222
```

Ciérralo por completo (también desde la bandeja del sistema) antes de abrirlo con ese acceso directo.

Para comprobarlo, abre en el navegador `http://localhost:9222/json/version`. Si ves datos en formato JSON, está listo.

## Uso

Activa el entorno virtual y ejecuta desde la carpeta del proyecto:

```
python main.py
```

Ejemplos de órdenes (siempre empiezan con la palabra clave):

- "asistente, abre Visual Studio Code"
- "asistente, cambia a la base de datos cajaahorros"
- "asistente, crea la base de datos Union"
- "asistente, crea la tabla articulos con código, precio y nombre, y que código sea llave primaria"
- "asistente, muestra las tablas"
- "asistente, busca en YouTube música relajante"
- "asistente, reproduce el quinto video" (con YouTube abierto en Brave)
- "asistente, baja la página"
- "asistente, sube el volumen" (mediante atajo de teclado)

Para decir "salir" o "apagar asistente" cierra el sistema.

Si el asistente entendió mal, pulsa **Corregir** en la ventana, edita la orden y pulsa Enter.

## Estructura del proyecto

```
Proyecto/
├── main.py              # arranque: une voz, cerebro, herramientas e interfaz
├── config.py            # lectura del .env
├── oido.py              # micrófono, detección de silencio y transcripción
├── voz.py               # respuesta hablada (edge-tts)
├── cerebro.py           # conexión con Gemini y sesión de chat
├── contexto.py          # ventana activa de Windows
├── gestor_postgres.py   # conexión y consultas básicas a PostgreSQL
├── interfaz.py          # ventana flotante
└── herramientas/
    ├── postgres.py      # crear bases y tablas, cambiar de base
    ├── pc.py            # aplicaciones, texto y atajos de teclado
    └── navegador.py     # YouTube y búsquedas en Brave
```

## Solución de problemas

**`ModuleNotFoundError`**: ejecuta el programa desde la carpeta del proyecto y con el entorno virtual activado.

**`No module named 'playwright'`**: el entorno virtual no está activado, o la instalación no terminó. Vuelve a ejecutar la línea de `pip install`.

**`No encuentro una pestaña de YouTube abierta en Brave`**: Brave se abrió sin el puerto de depuración. Ciérralo completamente y ábrelo con el acceso directo configurado.

**El asistente no oye nada**: revisa que el micrófono predeterminado de Windows sea el correcto. Lista los dispositivos con:

```
python -c "import sounddevice as sd; print(sd.query_devices())"
```

**Transcribe mal**: prueba `WHISPER_MODELO=medium` en el `.env`. Es más lento pero más preciso.

**Error de Gemini por cuota o saldo**: revisa la clave de API y el límite de uso en Google AI Studio.

**Advertencia de Hugging Face**: es solo informativa. Agrega `HF_TOKEN` al `.env` para descargas más rápidas.

## Seguridad

- Las órdenes de borrado de datos deben confirmarse explícitamente.
- El asistente puede escribir texto y pulsar teclas en cualquier ventana activa. Úsalo con cuidado cuando tengas abiertas aplicaciones sensibles.
- La contraseña de PostgreSQL vive en el `.env`, nunca en el código.