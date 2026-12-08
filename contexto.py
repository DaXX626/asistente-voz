import pygetwindow as gw

def ventana_activa() -> str:
    """Devuelve el título de la ventana que tienes activa en Windows."""
    ventana = gw.getActiveWindow()
    return ventana.title if ventana else ""