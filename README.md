# Asistente de voz para Windows

Asistente manos libres que escucha la palabra clave **"asistente"**, entiende órdenes en español con Gemini y las ejecuta: controla aplicaciones, navega en Brave, reproduce videos de YouTube y maneja bases de datos PostgreSQL con lenguaje natural.

## Características

- Escucha continua con detección de silencio: tras decir "asistente", procesa tu frase completa y sigue atento unos segundos para órdenes de seguimiento.
- Transcripción local con Whisper, sin enviar el audio a la nube.
- Respuestas habladas con voz neuronal (edge-tts).
- Ventana flotante minimalista con la última orden, la respuesta, la base de datos activa y un botón **Corregir**.
- PostgreSQL en lenguaje natural: cambiar de base, crear bases, crear tablas con tipos de datos inferidos y consultar tablas.
- Control de Brave: listar videos de YouTube y reproducir uno por su posición ("reproduce el quinto video").
- Control de Windows: abrir, cerrar o enfocar aplicaciones, escribir texto y ejecutar atajos de teclado.

## Requisitos

- Windows 10 u 11.
- Python 3.12 (recomendado 3.12.10).
- PostgreSQL accesible desde `localhost`.
- Brave instalado, para las funciones de YouTube.
- Micrófono y altavoces predeterminados configurados en Windows.
- Clave de API de Gemini: https://aistudio.google.com/apikey
- Opcional: GPU NVIDIA con CUDA para transcripción más rápida.

## Instalación

1. Clona el repositorio y abre una terminal en la carpeta:

   ```
   git clone https://github.com/DaXX626/asistente-voz.git
   cd asistente-voz
   ```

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

   `webrtcvad-wheels` evita instalar Microsoft C++ Build Tools.

4. Crea tu archivo de configuración a partir de la plantilla:

   ```
   copy .env.example .env
   ```

   Abre `.env` y completa `GEMINI_API_KEY` y `PG_PASSWORD`. El resto puede quedar con sus valores por defecto.

5. La primera ejecución descarga el modelo de Whisper (unos 500 MB), así que necesitas internet en ese momento.

## Configuración de Brave

Para que el asistente lea la lista de YouTube, Brave debe abrirse con depuración remota. Crea un acceso directo con este destino:

```
"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" --remote-debugging-port=9222
```

Ciérralo por completo (también desde la bandeja del sistema) antes de abrirlo con ese acceso directo.

Para comprobarlo, abre `http://localhost:9222/json/version` en el navegador. Si ves datos en formato JSON, está listo.

## Uso

Con el entorno virtual activo, ejecuta desde la carpeta del proyecto:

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

Para cerrar el sistema, di "salir" o "apagar asistente".

Si el asistente entendió mal, pulsa **Corregir** en la ventana, edita la orden y pulsa Enter.

## Estructura del proyecto

```
asistente-voz/
├── main.py              # arranque: une voz, cerebro, herramientas e interfaz
├── config.py            # lectura del .env
├── oido.py              # micrófono, detección de silencio y transcripción
├── voz.py               # respuesta hablada (edge-tts)
├── cerebro.py           # conexión con Gemini y sesión de chat
├── contexto.py          # ventana activa de Windows
├── gestor_postgres.py   # conexión y consultas básicas a PostgreSQL
├── interfaz.py          # ventana flotante
├── .env.example         # plantilla de configuración
└── herramientas/
    ├── postgres.py      # crear bases y tablas, cambiar de base
    ├── pc.py            # aplicaciones, texto y atajos de teclado
    └── navegador.py     # YouTube y búsquedas en Brave
```

## Solución de problemas

**`ModuleNotFoundError`**: ejecuta el programa desde la carpeta del proyecto y con el entorno virtual activado.

**`No module named 'playwright'`**: el entorno virtual no está activo, o la instalación no terminó. Vuelve a ejecutar `pip install`.

**`No encuentro una pestaña de YouTube abierta en Brave`**: Brave se abrió sin el puerto de depuración. Ciérralo completamente y usa el acceso directo configurado.

**El asistente no oye nada**: revisa el micrófono predeterminado de Windows. Lista los dispositivos con:

```
python -c "import sounddevice as sd; print(sd.query_devices())"
```

**Transcribe mal**: prueba `WHISPER_MODELO=medium` en `.env`. Es más lento pero más preciso.

**Error de Gemini por cuota o saldo**: revisa la clave y el límite de uso en Google AI Studio.

## Seguridad

- Las órdenes de borrado de datos deben confirmarse explícitamente.
- El asistente puede escribir texto y pulsar teclas en la ventana activa. Ten cuidado si tienes abiertas aplicaciones sensibles.
- Nunca subas tu `.env` a un repositorio.

## Licencia

Proyecto académico de uso personal. Añade aquí la licencia que prefieras (por ejemplo MIT) si quieres permitir su reutilización.