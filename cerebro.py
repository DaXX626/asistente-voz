# cerebro.py
from google import genai
from google.genai import types
from config import GEMINI_API_KEY

INSTRUCCIONES = (
    "Eres un asistente de escritorio en Windows con PostgreSQL. Responde breve y natural, "
    "para ser leído en voz alta. Al crear tablas: códigos o claves -> INTEGER o VARCHAR(20); "
    "dinero -> NUMERIC(10,2); nombres -> VARCHAR(100); descripciones largas -> TEXT; "
    "fechas -> DATE; sí/no -> BOOLEAN. Si falta información para crear algo, pregunta antes. "
    "Para borrar datos o tablas, pide confirmación explícita antes de ejecutar."
)


class Cerebro:
    def __init__(self, herramientas: list):
        self.herramientas = herramientas
        self.cliente = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=20000),  # milisegundos
        )
        self._crear_chat()

    def _crear_chat(self):
        config = types.GenerateContentConfig(
            system_instruction=INSTRUCCIONES,
            tools=self.herramientas,
            temperature=0.1,
        )
        self.chat = self.cliente.chats.create(model="gemini-3.5-flash-lite", config=config)

    def responder(self, orden: str, contexto: dict) -> str:
        prompt = (
            f"[Contexto] Ventana: {contexto['ventana']}. BD: {contexto['bd']}.\n"
            f"Orden: {orden}"
        )
        return self.chat.send_message(prompt).text or ""

    def nueva_sesion(self):
        """Reinicia la conversación con Gemini desde cero."""
        self._crear_chat()