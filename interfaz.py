# interfaz.py
import queue
import tkinter as tk


class Interfaz:
    def __init__(self, db_inicial: str, cola_correcciones: queue.Queue, on_close=None):
        self.cola = cola_correcciones
        self.on_close = on_close
        self._cola_ui = queue.Queue()

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.94)
        self.root.configure(bg="#18181b")

        self.ancho = 340
        self.alto = 200
        self._posicionar()

        self.frame = tk.Frame(self.root, bg="#18181b", highlightbackground="#27272a", highlightthickness=1)
        self.frame.pack(fill="both", expand=True)
        self.frame.bind("<Button-1>", self._iniciar_arrastre)
        self.frame.bind("<B1-Motion>", self._arrastrar)

        self.canvas = tk.Canvas(self.frame, width=14, height=14, bg="#18181b", highlightthickness=0)
        self.canvas.place(x=14, y=16)
        self.punto = self.canvas.create_oval(2, 2, 12, 12, fill="#71717a", outline="")

        self.lbl_estado = tk.Label(self.frame, text="Iniciando...", fg="#f4f4f5",
                                   bg="#18181b", font=("Segoe UI", 9, "bold"))
        self.lbl_estado.place(x=34, y=12)

        btn_cerrar = tk.Label(self.frame, text="✕", fg="#71717a", bg="#18181b",
                              font=("Segoe UI", 9), cursor="hand2")
        btn_cerrar.place(x=self.ancho - 24, y=10)
        btn_cerrar.bind("<Button-1>", lambda e: self.cerrar())

        self.lbl_bd = tk.Label(self.frame, text=f"PostgreSQL · {db_inicial}", fg="#a1a1aa",
                               bg="#18181b", font=("Segoe UI", 8))
        self.lbl_bd.place(x=34, y=33)

        self.lbl_orden = tk.Label(self.frame, text="Di 'asistente' seguido de tu orden",
                                  fg="#38bdf8", bg="#18181b", font=("Segoe UI", 8),
                                  wraplength=self.ancho - 28, justify="left", anchor="w")
        self.lbl_orden.place(x=14, y=60, width=self.ancho - 28)

        self.lbl_respuesta = tk.Label(self.frame, text="", fg="#e4e4e7", bg="#18181b",
                                      font=("Segoe UI", 9), wraplength=self.ancho - 28,
                                      justify="left", anchor="nw")
        self.lbl_respuesta.place(x=14, y=95, width=self.ancho - 28, height=52)

        self.btn_corregir = tk.Label(self.frame, text="✎ Corregir última orden", fg="#71717a",
                                     bg="#18181b", font=("Segoe UI", 8), cursor="hand2")
        self.btn_corregir.place(x=14, y=160)
        self.btn_corregir.bind("<Button-1>", lambda e: self._mostrar_correccion())

        self.entrada = tk.Entry(self.frame, bg="#27272a", fg="#f4f4f5", insertbackground="#f4f4f5",
                                relief="flat", font=("Segoe UI", 9))
        self.entrada.bind("<Return>", lambda e: self._enviar_correccion())
        self.entrada.bind("<Escape>", lambda e: self._ocultar_correccion())

        self.btn_enviar = tk.Label(self.frame, text="Enviar", fg="#38bdf8", bg="#18181b",
                                   font=("Segoe UI", 8, "bold"), cursor="hand2")
        self.btn_enviar.bind("<Button-1>", lambda e: self._enviar_correccion())

        self.btn_cancelar = tk.Label(self.frame, text="Cancelar", fg="#71717a", bg="#18181b",
                                     font=("Segoe UI", 8), cursor="hand2")
        self.btn_cancelar.bind("<Button-1>", lambda e: self._ocultar_correccion())

        self.ultima_orden = ""

    # --- comunicación segura entre hilos ---

    def enviar_a_ui(self, funcion, *args):
        """Ejecuta una función en el hilo de Tkinter. Se puede llamar desde cualquier hilo."""
        self._cola_ui.put((funcion, args))

    def _procesar_cola_ui(self):
        try:
            while True:
                funcion, args = self._cola_ui.get_nowait()
                funcion(*args)
        except queue.Empty:
            pass
        self.root.after(50, self._procesar_cola_ui)

    # --- posición y arrastre ---

    def _posicionar(self):
        x = self.root.winfo_screenwidth() - self.ancho - 24
        y = self.root.winfo_screenheight() - self.alto - 64
        self.root.geometry(f"{self.ancho}x{self.alto}+{x}+{y}")

    def _iniciar_arrastre(self, event):
        self._x = event.x
        self._y = event.y

    def _arrastrar(self, event):
        x = self.root.winfo_x() + (event.x - self._x)
        y = self.root.winfo_y() + (event.y - self._y)
        self.root.geometry(f"+{x}+{y}")

    # --- funciones que se ejecutan en el hilo de Tkinter ---

    def actualizar_bd(self, nombre_db: str):
        self.lbl_bd.config(text=f"PostgreSQL · {nombre_db}")

    def mostrar_orden(self, orden: str):
        self.ultima_orden = orden
        self.lbl_orden.config(text=f"Tú: {orden}")
        self.lbl_respuesta.config(text="")
        self._render_estado("Procesando...", "#eab308")

    def mostrar_respuesta(self, texto: str):
        corto = texto if len(texto) <= 200 else texto[:197] + "..."
        self.lbl_respuesta.config(text=corto)
        self._render_estado("En espera", "#71717a")

    # --- corrección de la última orden ---

    def _mostrar_correccion(self):
        self.btn_corregir.place_forget()
        self.entrada.delete(0, tk.END)
        self.entrada.insert(0, self.ultima_orden)
        self.entrada.place(x=14, y=158, width=self.ancho - 100, height=26)
        self.btn_enviar.place(x=self.ancho - 80, y=162)
        self.btn_cancelar.place(x=self.ancho - 46, y=162)
        self.entrada.focus_set()

    def _ocultar_correccion(self):
        self.entrada.place_forget()
        self.btn_enviar.place_forget()
        self.btn_cancelar.place_forget()
        self.btn_corregir.place(x=14, y=160)

    def _enviar_correccion(self):
        texto = self.entrada.get().strip()
        if texto:
            self.cola.put(texto)
            self.lbl_orden.config(text=f"Corregida: {texto}")
        self._ocultar_correccion()

    # --- internos ---

    def _render_estado(self, estado: str, color: str):
        self.lbl_estado.config(text=estado)
        self.canvas.itemconfig(self.punto, fill=color)

    def cerrar(self):
        if self.on_close:
            self.on_close()
        self.root.destroy()

    def iniciar(self):
        self._render_estado("Escuchando", "#22c55e")
        self._procesar_cola_ui()
        self.root.mainloop()