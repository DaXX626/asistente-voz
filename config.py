import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_USER = os.getenv("PG_USER", "postgres")
PG_PASSWORD = os.environ["PG_PASSWORD"]
PG_DB_INICIAL = os.getenv("PG_DB_INICIAL", "postgres")
BRAVE_DEBUG_PORT = int(os.getenv("BRAVE_DEBUG_PORT", "9222"))
PALABRA = os.getenv("PALABRA_ACTIVACION", "asistente").lower()
SILENCIO_FIN = float(os.getenv("SILENCIO_FIN_SEG", "1.0"))
VENTANA_CONV = float(os.getenv("VENTANA_CONVERSACION_SEG", "8"))
WHISPER_MODELO = os.getenv("WHISPER_MODELO", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")