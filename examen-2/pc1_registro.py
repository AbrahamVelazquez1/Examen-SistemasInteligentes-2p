"""
pc1_registro.py  -  PC1: Registro de Usuarios

Permite registrar un nuevo usuario con:
  - Nombre, apellido, nombre de usuario y contrasena.
  - Foto del rostro capturada desde la camara.

Los datos se almacenan en Supabase.
Ejecutar: python pc1_registro.py
"""

import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading
import face_recognition

import bd
from reconocimiento import obtener_encoding_desde_frame

# ─── Paleta de colores ────────────────────────────────────────────────────────
BG_DARK     = "#1e1e2e"
BG_PANEL    = "#2a2a3e"
BG_INPUT    = "#3a3a52"
FG_TEXTO    = "#cdd6f4"
FG_GRIS     = "#a6adc8"
COLOR_VERDE = "#a6e3a1"
COLOR_ROJO  = "#f38ba8"
COLOR_AZUL  = "#89b4fa"
# ─────────────────────────────────────────────────────────────────────────────


class AppRegistro:

    def __init__(self, ventana: tk.Tk):
        self.ventana = ventana
        self.ventana.title("Sistema de Login  |  PC1 - Registro")
        self.ventana.geometry("920x580")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg=BG_DARK)

        # Estado interno
        self.running          = False
        self.ultimo_frame     = None   # frame BGR mas reciente de la camara
        self._imgtk           = None   # referencia para evitar que GC elimine la imagen
        self.encoding_capturado = None

        self._construir_ui()
        self._iniciar_camara()

    # ──────────────────────────────────────────────────────────── UI ──────────

    def _construir_ui(self):
        # Barra de titulo
        tk.Label(
            self.ventana,
            text="REGISTRO DE USUARIO",
            bg=BG_DARK, fg=FG_TEXTO,
            font=("Arial", 17, "bold"),
        ).pack(pady=(14, 6))

        contenedor = tk.Frame(self.ventana, bg=BG_DARK)
        contenedor.pack(fill="both", expand=True, padx=22, pady=6)

        self._armar_panel_camara(contenedor)
        self._armar_panel_form(contenedor)

    # ---- Panel izquierdo: camara ----

    def _armar_panel_camara(self, padre):
        panel = tk.Frame(
            padre, bg=BG_PANEL,
            highlightbackground="#585b70", highlightthickness=1,
        )
        panel.pack(side="left", padx=(0, 12), pady=4, fill="y")

        tk.Label(
            panel, text="Vista de Camara",
            bg=BG_PANEL, fg=FG_GRIS, font=("Arial", 10),
        ).pack(pady=(10, 4))

        # Lienzo de camara (450 x 338 px)
        self.lbl_cam = tk.Label(panel, bg="#111118", width=450, height=338)
        self.lbl_cam.pack(padx=10)

        self.lbl_estado_cara = tk.Label(
            panel,
            text="Sin rostro capturado",
            bg=BG_PANEL, fg=COLOR_ROJO, font=("Arial", 10),
        )
        self.lbl_estado_cara.pack(pady=(6, 4))

        tk.Button(
            panel,
            text="  CAPTURAR ROSTRO  ",
            command=self._capturar_rostro,
            bg=COLOR_AZUL, fg=BG_DARK,
            font=("Arial", 10, "bold"),
            relief="flat", bd=0, padx=8, pady=7,
            cursor="hand2",
        ).pack(pady=(2, 14))

    # ---- Panel derecho: formulario ----

    def _armar_panel_form(self, padre):
        panel = tk.Frame(
            padre, bg=BG_PANEL,
            highlightbackground="#585b70", highlightthickness=1,
        )
        panel.pack(side="left", fill="both", expand=True, pady=4)

        tk.Label(
            panel, text="Datos del nuevo usuario",
            bg=BG_PANEL, fg=FG_GRIS, font=("Arial", 12, "bold"),
        ).pack(pady=(14, 8))

        self.entradas: dict[str, tk.Entry] = {}

        campos = [
            ("Nombre",     "nombre",     False),
            ("Apellido",   "apellido",   False),
            ("Usuario",    "usuario",    False),
            ("Contrasena", "contrasena", True),
        ]
        for etiqueta, clave, oculto in campos:
            fila = tk.Frame(panel, bg=BG_PANEL)
            fila.pack(fill="x", padx=26, pady=6)

            tk.Label(
                fila, text=etiqueta + ":",
                bg=BG_PANEL, fg=FG_TEXTO,
                font=("Arial", 10), width=12, anchor="w",
            ).pack(side="left")

            entry = tk.Entry(
                fila,
                show="*" if oculto else "",
                font=("Arial", 11),
                bg=BG_INPUT, fg=FG_TEXTO,
                insertbackground=FG_TEXTO,
                relief="flat", bd=6,
            )
            entry.pack(side="left", fill="x", expand=True)
            self.entradas[clave] = entry

        # Mensaje de estado del registro
        self.lbl_msg = tk.Label(
            panel, text="",
            bg=BG_PANEL, fg=COLOR_VERDE,
            font=("Arial", 10), wraplength=300,
        )
        self.lbl_msg.pack(pady=8)

        tk.Button(
            panel,
            text="  REGISTRAR USUARIO  ",
            command=self._registrar,
            bg=COLOR_VERDE, fg=BG_DARK,
            font=("Arial", 12, "bold"),
            relief="flat", bd=0, padx=10, pady=9,
            cursor="hand2",
        ).pack(pady=(4, 18))

    # ──────────────────────────────────────────────── Camara (hilo) ──────────

    def _iniciar_camara(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.running = True
        threading.Thread(target=self._leer_camara, daemon=True).start()
        self.ventana.after(30, self._actualizar_display)

    def _leer_camara(self):
        """Hilo secundario: solo lee frames y los guarda en self.ultimo_frame."""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                self.ultimo_frame = cv2.flip(frame, 1)

    def _actualizar_display(self):
        """Hilo principal (via after): toma el ultimo frame y actualiza el Label."""
        if self.ultimo_frame is not None:
            rgb = cv2.cvtColor(self.ultimo_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb).resize((450, 338))
            self._imgtk = ImageTk.PhotoImage(image=img)
            self.lbl_cam.configure(image=self._imgtk)
        if self.running:
            self.ventana.after(30, self._actualizar_display)

    # ──────────────────────────────────────────────────── Acciones ───────────

    def _capturar_rostro(self):
        if self.ultimo_frame is None:
            messagebox.showwarning(
                "Aviso", "La camara no esta lista. Intente de nuevo."
            )
            return

        encoding, _ = obtener_encoding_desde_frame(self.ultimo_frame)

        if encoding is None:
            messagebox.showwarning(
                "Sin rostro",
                "No se detecto ningun rostro.\n"
                "Coloquese frente a la camara e intente de nuevo.",
            )
            return

        self.encoding_capturado = encoding
        self.lbl_estado_cara.config(
            text="Rostro capturado correctamente  OK", fg=COLOR_VERDE
        )

    def _registrar(self):
        nombre     = self.entradas["nombre"].get().strip()
        apellido   = self.entradas["apellido"].get().strip()
        usuario    = self.entradas["usuario"].get().strip()
        contrasena = self.entradas["contrasena"].get().strip()

        # Validaciones
        if not all([nombre, apellido, usuario, contrasena]):
            self.lbl_msg.config(
                text="Todos los campos son obligatorios.", fg=COLOR_ROJO
            )
            return
        if len(contrasena) < 4:
            self.lbl_msg.config(
                text="La contrasena debe tener al menos 4 caracteres.", fg=COLOR_ROJO
            )
            return
        if self.encoding_capturado is None:
            self.lbl_msg.config(
                text="Capture el rostro antes de registrar.", fg=COLOR_ROJO
            )
            return

        self.lbl_msg.config(text="Guardando en la base de datos...", fg=FG_GRIS)
        self.ventana.update_idletasks()

        try:
            if bd.usuario_existe(usuario):
                self.lbl_msg.config(
                    text=f"El nombre de usuario '{usuario}' ya existe.", fg=COLOR_ROJO
                )
                return

            bd.registrar_usuario(
                nombre, apellido, usuario, contrasena, self.encoding_capturado
            )

            self.lbl_msg.config(
                text=f"Usuario '{usuario}' registrado correctamente.", fg=COLOR_VERDE
            )
            # Limpiar formulario
            for e in self.entradas.values():
                e.delete(0, tk.END)
            self.encoding_capturado = None
            self.lbl_estado_cara.config(text="Sin rostro capturado", fg=COLOR_ROJO)

        except Exception as ex:
            self.lbl_msg.config(text=f"Error: {ex}", fg=COLOR_ROJO)

    # ──────────────────────────────────────────────────────── Cierre ─────────

    def cerrar(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.ventana.destroy()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppRegistro(ventana)
    ventana.protocol("WM_DELETE_WINDOW", app.cerrar)
    ventana.mainloop()
