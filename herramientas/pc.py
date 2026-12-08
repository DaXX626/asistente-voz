# herramientas/pc.py
import pyautogui
import pyperclip
import pygetwindow as gw
from AppOpener import open as open_app, close as close_app


class HerramientasPC:
    def __init__(self):
        # Alias para nombres comunes en Windows
        self.alias_apps = {
            "postgres": "pgAdmin 4",
            "postgresql": "pgAdmin 4",
            "pgadmin": "pgAdmin 4",
            "code": "Visual Studio Code",
            "vs code": "Visual Studio Code",
            "visual": "Visual Studio Code",
            "bloc de notas": "Notepad",
            "notepad": "Notepad",
        }

    def gestionar_aplicacion(self, accion: str, nombre_app: str) -> str:
        """Abre, cierra o enfoca un programa de Windows. accion: 'abrir', 'cerrar' o 'enfocar'."""
        accion = accion.lower().strip()
        app = self.alias_apps.get(nombre_app.lower().strip(), nombre_app)

        if accion == "abrir":
            open_app(app, match_closest=True, output=False)
            return f"Abriendo {app}."
        if accion == "cerrar":
            close_app(app, match_closest=True, output=False)
            return f"Cerrando {app}."
        if accion == "enfocar":
            ventanas = gw.getWindowsWithTitle(app)
            if ventanas:
                ventanas[0].activate()
                return f"Ventana {app} enfocada."
            return f"No encontré {app} abierto."
        return "Acción no válida. Usa abrir, cerrar o enfocar."

    def escribir_texto(self, texto: str, presionar_enter: bool = False) -> str:
        """Escribe texto en la ventana activa usando el portapapeles."""
        pyperclip.copy(texto)
        pyautogui.hotkey("ctrl", "v")
        if presionar_enter:
            pyautogui.press("enter")
        return "Texto escrito."

    def atajo_teclado(self, teclas: list[str]) -> str:
        """Ejecuta un atajo del sistema, por ejemplo ['ctrl', 's'], ['alt', 'tab'], ['win', 'd'] o ['volumeup']."""
        pyautogui.hotkey(*teclas)
        return f"Atajo {'+'.join(teclas)} ejecutado."

    def controlar_pagina(self, accion: str, cantidad: int = 500) -> str:
        """Controla la página activa. accion: 'bajar', 'subir', 'pausar', 'siguiente', 'cerrar_pestana' o 'cambiar_pestana'."""
        accion = accion.lower().strip()
        acciones = {
            "bajar": lambda: pyautogui.scroll(-abs(cantidad)),
            "subir": lambda: pyautogui.scroll(abs(cantidad)),
            "pausar": lambda: pyautogui.press("space"),
            "siguiente": lambda: pyautogui.hotkey("shift", "n"),
            "cerrar_pestana": lambda: pyautogui.hotkey("ctrl", "w"),
            "cambiar_pestana": lambda: pyautogui.hotkey("ctrl", "tab"),
        }
        if accion in acciones:
            acciones[accion]()
            return f"Acción {accion} ejecutada."
        return "Acción no reconocida."

    def lista(self) -> list:
        """Devuelve las funciones de esta clase para registrarlas en Gemini."""
        return [
            self.gestionar_aplicacion,
            self.escribir_texto,
            self.atajo_teclado,
            self.controlar_pagina,
        ]