# main.py
import queue
import threading
import time

from config import BASE_DIR, PALABRA, VENTANA_CONV
from gestor_postgres import GestorPostgres
from herramientas.postgres import HerramientasPostgres
from herramientas.pc import HerramientasPC
from herramientas.navegador import HerramientasNavegador
from cerebro import Cerebro
from voz import MotorVoz
from oido import capturar_frase, transcribir
from contexto import ventana_activa
from interfaz import Interfaz
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

cola_ordenes = queue.Queue()
ejecutando = True


def detener():
    global ejecutando
    ejecutando = False


def bucle_voz():
    """Escucha el micrófono y pone en la cola las órdenes que empiezan con la palabra clave."""
    en_conversacion_hasta = 0.0
    while ejecutando:
        texto = transcribir(capturar_frase()).lower().strip()
        if not texto:
            continue

        if PALABRA in texto:
            orden = texto.split(PALABRA, 1)[1].strip(" ,.")
            if not orden:
                cola_ordenes.put("__saludo__")
                en_conversacion_hasta = time.time() + VENTANA_CONV
                continue
        elif time.time() < en_conversacion_hasta:
            orden = texto
        else:
            continue

        cola_ordenes.put(orden)
        en_conversacion_hasta = time.time() + VENTANA_CONV


def bucle_ordenes(ui, voz, cerebro, db):
    """Procesa las órdenes de la cola: las manda a Gemini y responde por voz."""
    while ejecutando:
        orden = cola_ordenes.get()

        if orden == "__saludo__":
            voz.hablar("¿Dime?")
            continue

        if "apagar asistente" in orden or orden in ("salir", "adiós", "adios"):
            voz.hablar("Apagando sistema.")
            ui.root.after(0, ui.cerrar)
            break

        ui.mostrar_orden(orden)
        try:
            contexto = {
                "ventana": ventana_activa(),
                "bd": db.db_actual,
            }
            respuesta = cerebro.responder(orden, contexto)
            ui.mostrar_respuesta(respuesta)
            voz.hablar(respuesta)
        except Exception as e:
            print(f"Error: {e}")
            mensaje = "No pude completar esa acción."
            ui.mostrar_respuesta(mensaje)
            voz.hablar(mensaje)


if __name__ == "__main__":
    db = GestorPostgres()
    ui = Interfaz(db_inicial=db.db_actual, cola_correcciones=cola_ordenes, on_close=detener)
    voz = MotorVoz(base_dir=BASE_DIR)

    herramientas = [
        *HerramientasPostgres(db).lista(),
        *HerramientasPC().lista(),
        *HerramientasNavegador().lista(),
    ]
    cerebro = Cerebro(herramientas)

    threading.Thread(target=bucle_voz, daemon=True).start()
    threading.Thread(target=bucle_ordenes, args=(ui, voz, cerebro, db), daemon=True).start()

    ui.iniciar()