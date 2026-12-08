# prueba_ruido.py
import time
import numpy as np
import sounddevice as sd

RATE = 16000
FRAME = 480

print("Midiendo durante 10 segundos. Habla y haz ruido para ver los cambios...\n")
with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=FRAME) as mic:
    inicio = time.time()
    while time.time() - inicio < 10:
        data, _ = mic.read(FRAME)
        nivel = float(np.sqrt(np.mean(data.astype(np.float32) ** 2))) / 32768.0
        barras = "#" * int(nivel * 300)
        print(f"{nivel:.4f} {barras}")
        time.sleep(0.1)