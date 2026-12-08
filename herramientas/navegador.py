# herramientas/navegador.py
import webbrowser
import urllib.parse
import pygetwindow as gw
from playwright.sync_api import sync_playwright
from config import BRAVE_DEBUG_PORT


class HerramientasNavegador:
    def __init__(self):
        self._pw = None
        self._browser = None

    # --- conexión con Brave ---

    def _conectar(self):
        """Conecta a Brave abierto con --remote-debugging-port. Reutiliza la conexión."""
        if self._browser is None:
            if self._pw is None:
                self._pw = sync_playwright().start()
            self._browser = self._pw.chromium.connect_over_cdp(
                f"http://localhost:{BRAVE_DEBUG_PORT}"
            )
        return self._browser

    def _pagina_youtube(self):
        """Devuelve la pestaña de YouTube activa en Brave, o None si no hay ninguna."""
        for contexto in self._conectar().contexts:
            for pagina in contexto.pages:
                if "youtube.com" in pagina.url:
                    return pagina
        return None

    def _videos_visibles(self, pagina) -> list[dict]:
        items = pagina.locator(
            "ytd-video-renderer a#video-title, ytd-compact-video-renderer a#video-title, "
            "ytd-rich-item-renderer a#video-title-link"
        )
        resultado = []
        for i in range(min(items.count(), 50)):
            titulo = items.nth(i).inner_text().strip()
            url = items.nth(i).get_attribute("href")
            if titulo and url:
                resultado.append({"titulo": titulo, "url": url})
        return resultado

    # --- herramientas expuestas a Gemini ---

    def ventana_actual(self) -> str:
        """Dice cuál es la ventana activa en este momento en Windows."""
        ventana = gw.getActiveWindow()
        return ventana.title if ventana else "Sin ventana activa"

    def listar_videos_youtube(self) -> str:
        """Lista los videos que están visibles en la pestaña de YouTube de Brave, numerados desde 1."""
        try:
            pagina = self._pagina_youtube()
            if not pagina:
                return "No encuentro una pestaña de YouTube abierta en Brave."
            videos = self._videos_visibles(pagina)
            if not videos:
                return "Hay YouTube abierto, pero no veo videos en la lista."
            return "Videos: " + "; ".join(f"{i}. {v['titulo']}" for i, v in enumerate(videos, 1))
        except Exception as e:
            return f"No pude leer YouTube en Brave. Revisa que esté abierto con depuración activada. Detalle: {e}"

    def reproducir_video_youtube(self, posicion: int) -> str:
        """Reproduce el video de la posición indicada en la lista de YouTube visible en Brave.
        Por ejemplo, posicion=5 reproduce el quinto video."""
        try:
            pagina = self._pagina_youtube()
            if not pagina:
                return "No encuentro una pestaña de YouTube abierta en Brave."
            videos = self._videos_visibles(pagina)
            if posicion < 1 or posicion > len(videos):
                return f"Solo veo {len(videos)} videos en la lista."
            elegido = videos[posicion - 1]
            pagina.goto("https://www.youtube.com" + elegido["url"])
            return f"Reproduciendo: {elegido['titulo']}"
        except Exception as e:
            return f"No pude reproducir el video. Detalle: {e}"

    def buscar_en_youtube(self, consulta: str) -> str:
        """Abre una búsqueda en YouTube dentro de Brave."""
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(consulta)
        webbrowser.open(url)
        return f"Buscando {consulta} en YouTube."

    def buscar_en_google(self, consulta: str) -> str:
        """Abre una búsqueda en Google en el navegador predeterminado."""
        url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(consulta)
        webbrowser.open(url)
        return f"Buscando {consulta} en Google."

    def lista(self) -> list:
        """Devuelve las funciones de esta clase para registrarlas en Gemini."""
        return [
            self.ventana_actual,
            self.listar_videos_youtube,
            self.reproducir_video_youtube,
            self.buscar_en_youtube,
            self.buscar_en_google,
        ]