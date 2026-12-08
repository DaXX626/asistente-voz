# oido.py
import numpy as np
import sounddevice as sd
import webrtcvad
from faster_whisper import WhisperModel

from config import SILENCIO_FIN, WHISPER_MODELO, WHISPER_DEVICE

RATE = 16000
FRAME_MS = 30
FRAME = RATE * FRAME_MS // 1000   # muestras por trama (480)
MAX_SEG = 20

modelo = WhisperModel(
    WHISPER_MODELO,
    device=WHISPER_DEVICE,
    compute_type="int8" if WHISPER_DEVICE == "cpu" else "float16",
)
vad = webrtcvad.Vad(2)


def capturar_frase() -> np.ndarray:
    """Graba desde que empieza la voz hasta que hay silencio prolongado."""
    tramas, hablando, silencio = [], False, 0.0
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=FRAME) as mic:
        while True:
            data, _ = mic.read(FRAME)
            es_voz = vad.is_speech(data.tobytes(), RATE)
            if es_voz:
                hablando, silencio = True, 0.0
                tramas.append(data.flatten())
            elif hablando:
                silencio += FRAME_MS / 1000
                tramas.append(data.flatten())
                if silencio >= SILENCIO_FIN:
                    break
            if hablando and len(tramas) * FRAME_MS / 1000 > MAX_SEG:
                break
    return np.concatenate(tramas).astype(np.float32) / 32768.0


def transcribir(audio: np.ndarray) -> str:
    segmentos, _ = modelo.transcribe(audio, language="es", beam_size=1, vad_filter=False)
    return " ".join(s.text for s in segmentos).strip()