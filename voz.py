# voz.py
import asyncio
from pathlib import Path
import pygame
import edge_tts


class MotorVoz:
    def __init__(self, base_dir: Path, voz_tts: str = "es-MX-JorgeNeural"):
        self.archivo_audio = str(base_dir / "respuesta.mp3")
        self.voz_tts = voz_tts

    async def _generar_mp3(self, texto: str):
        comunicador = edge_tts.Communicate(texto, self.voz_tts)
        await comunicador.save(self.archivo_audio)

    def hablar(self, texto: str):
        asyncio.run(self._generar_mp3(texto))
        pygame.mixer.init()
        pygame.mixer.music.load(self.archivo_audio)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.music.unload()
        pygame.mixer.quit()