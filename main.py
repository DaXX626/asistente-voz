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

cola_ordenes = queue.Queue()
ejecutando = True
asistente_hablando = threading.Event()


def detener():
    global ejecutando
    ejecutando = False


def bucle_voz():
    """Escucha el micrófono y encola las órdenes. Se pausa mientras el asistente habla."""
    en_conversacion_hasta = 0.0
    while ejecutando:
        if asistente_hablando.is_set():
            time.sleep(0.2)
            continue

        texto = transcribir(capturar_frase()).lower().strip()
        if not texto or asistente_hablando.is_set():
            continue
        print(f"[oído] {texto}")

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


def hablar(voz, texto):
    """Habla marcando que el asistente está ocupado, para que no se escuche a sí mismo."""
    asistente_hablando.set()
    try:
        voz.hablar(texto)
    finally:
        time.sleep(0.5)  # deja que termine el eco antes de volver a escuchar
        asistente_hablando.clear()


def bucle_ordenes(ui, voz, cerebro, db):
    """Procesa las órdenes encoladas: las envía a Gemini y responde."""
    while ejecutando:
        orden = cola_ordenes.get()
        print(f"[orden] {orden}")

        if orden == "__saludo__":
            hablar(voz, "¿Dime?")
            continue

        if "apagar asistente" in orden or orden in ("salir", "adiós", "adios"):
            hablar(voz, "Apagando sistema.")
            ui.enviar_a_ui(ui.cerrar)
            break

        ui.enviar_a_ui(ui.mostrar_orden, orden)
        try:
            contexto = {"ventana": ventana_activa(), "bd": db.db_actual}
            respuesta = cerebro.responder(orden, contexto)
            print(f"[respuesta] {respuesta}")
            ui.enviar_a_ui(ui.mostrar_respuesta, respuesta)
            hablar(voz, respuesta)
        except Exception as e:
            print(f"[error] {e}")
            mensaje = "No pude completar esa acción."
            ui.enviar_a_ui(ui.mostrar_respuesta, mensaje)
            hablar(voz, mensaje)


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