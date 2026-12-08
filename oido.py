# oido.py
import numpy as np
import sounddevice as sd
import webrtcvad
from faster_whisper import WhisperModel

from config import SILENCIO_FIN, WHISPER_MODELO, WHISPER_DEVICE

RATE = 16000
FRAME_MS = 30
FRAME = RATE * FRAME_MS // 1000
MAX_SEG = 15
MIN_SEG = 0.5  # sonidos más cortos (clics, golpes) se descartan

# Frases que Whisper suele inventar cuando solo hay ruido
ALUCINACIONES = {
    "gracias por ver el video", "gracias por ver", "suscríbete",
    "subtítulos por", "amara.org", "thank you", "you",
}

modelo = WhisperModel(
    WHISPER_MODELO,
    device=WHISPER_DEVICE,
    compute_type="int8" if WHISPER_DEVICE == "cpu" else "float16",
)
vad = webrtcvad.Vad(3)  # 3 = más estricto con el ruido
umbral = None


def _nivel(data) -> float:
    return float(np.sqrt(np.mean(data.astype(np.float32) ** 2))) / 32768.0


def calibrar(segundos: float = 1.5) -> float:
    """Mide el ruido de fondo y fija el umbral. Debe ejecutarse en silencio."""
    global umbral
    niveles = []
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=FRAME) as mic:
        for _ in range(int(segundos * 1000 / FRAME_MS)):
            data, _ = mic.read(FRAME)
            niveles.append(_nivel(data))
    ruido = float(np.median(niveles))
    umbral = max(ruido * 4, 0.003)
    print(f"[calibración] ruido={ruido:.4f} umbral={umbral:.4f}")
    return umbral


def capturar_frase() -> np.ndarray:
    """Graba desde que hay voz real hasta que hay silencio prolongado."""
    if umbral is None:
        calibrar()

    tramas, hablando, silencio = [], False, 0.0
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=FRAME) as mic:
        while True:
            data, _ = mic.read(FRAME)
            es_voz = vad.is_speech(data.tobytes(), RATE) and _nivel(data) > umbral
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

    if not tramas:
        return np.array([], dtype=np.float32)
    return np.concatenate(tramas).astype(np.float32) / 32768.0


def transcribir(audio: np.ndarray) -> str:
    if len(audio) / RATE < MIN_SEG:
        return ""

    segmentos, _ = modelo.transcribe(
        audio,
        language="es",
        beam_size=1,
        vad_filter=True,
        condition_on_previous_text=False,
    )
    partes = [s.text for s in segmentos if s.no_speech_prob < 0.6]
    texto = " ".join(partes).strip()

    if texto.lower().strip(" .,!¡?¿") in ALUCINACIONES:
        return ""
    return texto