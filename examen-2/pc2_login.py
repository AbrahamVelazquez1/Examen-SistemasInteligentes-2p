"""
pc2_login.py  -  PC2: Control de Acceso

Dos modalidades de login:
  1. Reconocimiento facial automatico (camara en vivo).
  2. Login manual con usuario y contrasena.

Indicadores visuales:
  - ACCESO CORRECTO: fondo verde + nombre del usuario detectado.
  - ACCESO DENEGADO: fondo rojo + nombre o "Desconocido".

Ejecutar: python pc2_login.py
"""

import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading
import time

import bd
from reconocimiento import obtener_encoding_desde_frame, identificar_rostro

# ─── Paleta de colores ────────────────────────────────────────────────────────
BG_DARK      = "#1e1e2e"
BG_PANEL     = "#2a2a3e"
BG_INPUT     = "#3a3a52"
FG_TEXTO     = "#cdd6f4"
FG_GRIS      = "#a6adc8"
COLOR_VERDE  = "#a6e3a1"
COLOR_ROJO   = "#f38ba8"
COLOR_AZUL   = "#89b4fa"
COLOR_NARANJA = "#fab387"
BG_EXITO     = "#1a3a24"
BG_ERROR     = "#3a1a1a"
# ─────────────────────────────────────────────────────────────────────────────


class AppLogin:

    def __init__(self, ventana: tk.Tk):
        self.ventana = ventana
        self.ventana.title("Sistema de Login  |  PC2 - Control de Acceso")
        self.ventana.geometry("980x620")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg=BG_DARK)

        # Estado de camara
        self.running          = False
        self.ultimo_frame     = None
        self._imgtk           = None

        # Estado de reconocimiento
        self.reconociendo      = False       # True = modo activo
        self.recon_en_proceso  = False       # True = hilo de reconocimiento corriendo
        self.cooldown_activo   = False       # True = esperando reset de resultado
        self._ts_ultimo_recon  = 0.0        # timestamp del ultimo intento de reconocimiento

        # Cache de usuarios
        self.usuarios_bd: list = []
        self._cargar_usuarios()

        self._construir_ui()
        self._iniciar_camara()

    # ──────────────────────────────────────────────── Datos / BD ─────────────

    def _cargar_usuarios(self):
        try:
            self.usuarios_bd = bd.obtener_todos_usuarios()
        except Exception as ex:
            self.usuarios_bd = []
            print(f"[BD] Error al cargar usuarios: {ex}")

    # ──────────────────────────────────────────────────────── UI ─────────────

    def _construir_ui(self):
        tk.Label(
            self.ventana,
            text="CONTROL DE ACCESO",
            bg=BG_DARK, fg=FG_TEXTO,
            font=("Arial", 17, "bold"),
        ).pack(pady=(14, 6))

        contenedor = tk.Frame(self.ventana, bg=BG_DARK)
        contenedor.pack(fill="both", expand=True, padx=22, pady=6)

        self._armar_panel_camara(contenedor)
        self._armar_panel_derecho(contenedor)

    # ---- Panel izquierdo: camara + controles ----

    def _armar_panel_camara(self, padre):
        panel = tk.Frame(
            padre, bg=BG_PANEL,
            highlightbackground="#585b70", highlightthickness=1,
        )
        panel.pack(side="left", padx=(0, 12), pady=4, fill="y")

        tk.Label(
            panel, text="Reconocimiento Facial",
            bg=BG_PANEL, fg=FG_GRIS, font=("Arial", 10),
        ).pack(pady=(10, 4))

        self.lbl_cam = tk.Label(panel, bg="#111118", width=450, height=338)
        self.lbl_cam.pack(padx=10)

        self.lbl_estado_cam = tk.Label(
            panel,
            text="Reconocimiento desactivado",
            bg=BG_PANEL, fg=FG_GRIS, font=("Arial", 10),
        )
        self.lbl_estado_cam.pack(pady=(8, 4))

        fila = tk.Frame(panel, bg=BG_PANEL)
        fila.pack(pady=(2, 12))

        self.btn_reconocer = tk.Button(
            fila,
            text="  ACTIVAR RECONOCIMIENTO  ",
            command=self._toggle_reconocimiento,
            bg=COLOR_AZUL, fg=BG_DARK,
            font=("Arial", 10, "bold"),
            relief="flat", bd=0, padx=6, pady=6,
            cursor="hand2",
        )
        self.btn_reconocer.pack(side="left", padx=(0, 8))

        tk.Button(
            fila,
            text="Actualizar usuarios",
            command=self._recargar_usuarios,
            bg=BG_INPUT, fg=FG_GRIS,
            font=("Arial", 9),
            relief="flat", bd=0, padx=6, pady=6,
            cursor="hand2",
        ).pack(side="left")

    # ---- Panel derecho: resultado + login manual ----

    def _armar_panel_derecho(self, padre):
        panel = tk.Frame(padre, bg=BG_DARK)
        panel.pack(side="left", fill="both", expand=True, pady=4)

        # Sub-panel: resultado de acceso
        tk.Label(
            panel, text="RESULTADO DEL ACCESO",
            bg=BG_DARK, fg=FG_GRIS, font=("Arial", 10, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        self.frame_resultado = tk.Frame(
            panel, bg=BG_PANEL,
            highlightbackground="#585b70", highlightthickness=1,
        )
        self.frame_resultado.pack(fill="x", pady=(0, 12))

        self.lbl_resultado = tk.Label(
            self.frame_resultado,
            text="Esperando...",
            bg=BG_PANEL, fg=FG_GRIS,
            font=("Arial", 26, "bold"),
            pady=14,
        )
        self.lbl_resultado.pack(fill="x")

        self.lbl_nombre_result = tk.Label(
            self.frame_resultado,
            text="",
            bg=BG_PANEL, fg=FG_TEXTO,
            font=("Arial", 13),
        )
        self.lbl_nombre_result.pack(pady=(0, 12))

        # Sub-panel: login manual
        tk.Label(
            panel, text="LOGIN MANUAL",
            bg=BG_DARK, fg=FG_GRIS, font=("Arial", 10, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        panel_manual = tk.Frame(
            panel, bg=BG_PANEL,
            highlightbackground="#585b70", highlightthickness=1,
        )
        panel_manual.pack(fill="x")

        # Campo usuario
        fila_u = tk.Frame(panel_manual, bg=BG_PANEL)
        fila_u.pack(fill="x", padx=20, pady=(12, 6))
        tk.Label(
            fila_u, text="Usuario:",
            bg=BG_PANEL, fg=FG_TEXTO, font=("Arial", 10), width=12, anchor="w",
        ).pack(side="left")
        self.entry_usuario_m = tk.Entry(
            fila_u, font=("Arial", 11),
            bg=BG_INPUT, fg=FG_TEXTO, insertbackground=FG_TEXTO,
            relief="flat", bd=6,
        )
        self.entry_usuario_m.pack(side="left", fill="x", expand=True)

        # Campo contrasena
        fila_p = tk.Frame(panel_manual, bg=BG_PANEL)
        fila_p.pack(fill="x", padx=20, pady=6)
        tk.Label(
            fila_p, text="Contrasena:",
            bg=BG_PANEL, fg=FG_TEXTO, font=("Arial", 10), width=12, anchor="w",
        ).pack(side="left")
        self.entry_contra_m = tk.Entry(
            fila_p, show="*", font=("Arial", 11),
            bg=BG_INPUT, fg=FG_TEXTO, insertbackground=FG_TEXTO,
            relief="flat", bd=6,
        )
        self.entry_contra_m.pack(side="left", fill="x", expand=True)

        self.lbl_msg_manual = tk.Label(
            panel_manual, text="",
            bg=BG_PANEL, fg=FG_GRIS, font=("Arial", 10),
        )
        self.lbl_msg_manual.pack(pady=(4, 2))

        tk.Button(
            panel_manual,
            text="  ENTRAR CON CREDENCIALES  ",
            command=self._login_manual,
            bg=COLOR_NARANJA, fg=BG_DARK,
            font=("Arial", 11, "bold"),
            relief="flat", bd=0, padx=10, pady=7,
            cursor="hand2",
        ).pack(pady=(2, 14))

        # Vincular Enter en los campos de texto con el login manual
        self.entry_usuario_m.bind("<Return>", lambda _e: self.entry_contra_m.focus())
        self.entry_contra_m.bind("<Return>", lambda _e: self._login_manual())

    # ──────────────────────────────────────────────── Camara (hilo) ──────────

    def _iniciar_camara(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.running = True
        threading.Thread(target=self._leer_camara, daemon=True).start()
        self.ventana.after(30, self._actualizar_display)

    def _leer_camara(self):
        """Hilo secundario: solo lee frames de la camara."""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                self.ultimo_frame = cv2.flip(frame, 1)

    def _actualizar_display(self):
        """
        Hilo principal (via after a 30 ms):
        - Muestra el frame mas reciente.
        - Dispara reconocimiento en hilo separado si esta habilitado.
        """
        if self.ultimo_frame is not None:
            rgb = cv2.cvtColor(self.ultimo_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb).resize((450, 338))
            self._imgtk = ImageTk.PhotoImage(image=img)
            self.lbl_cam.configure(image=self._imgtk)

            # Intentar reconocimiento: max 2 veces por segundo
            ahora = time.time()
            puede_reconocer = (
                self.reconociendo
                and not self.recon_en_proceso
                and not self.cooldown_activo
                and (ahora - self._ts_ultimo_recon) > 0.5
            )
            if puede_reconocer:
                self._ts_ultimo_recon = ahora
                self.recon_en_proceso = True
                threading.Thread(
                    target=self._reconocer_frame,
                    args=(self.ultimo_frame.copy(),),
                    daemon=True,
                ).start()

        if self.running:
            self.ventana.after(30, self._actualizar_display)

    # ──────────────────────────────────────────────── Reconocimiento ─────────

    def _toggle_reconocimiento(self):
        self.reconociendo = not self.reconociendo
        if self.reconociendo:
            self.btn_reconocer.config(
                text="  DESACTIVAR RECONOCIMIENTO  ", bg=COLOR_ROJO
            )
            self.lbl_estado_cam.config(
                text="Reconocimiento activo...", fg=COLOR_VERDE
            )
        else:
            self.btn_reconocer.config(
                text="  ACTIVAR RECONOCIMIENTO  ", bg=COLOR_AZUL
            )
            self.lbl_estado_cam.config(
                text="Reconocimiento desactivado", fg=FG_GRIS
            )

    def _reconocer_frame(self, frame):
        """
        Corre en hilo secundario.
        Llama a ventana.after(0, ...) para actualizar la UI de forma segura.
        """
        try:
            encoding, _ = obtener_encoding_desde_frame(frame)
            if encoding is not None:
                usuario = identificar_rostro(encoding, self.usuarios_bd)
                if usuario:
                    nombre = f"{usuario['nombre']} {usuario['apellido']}"
                    self.ventana.after(0, lambda: self._mostrar_resultado(True, nombre))
                else:
                    self.ventana.after(
                        0, lambda: self._mostrar_resultado(False, "Desconocido")
                    )
        except Exception as ex:
            print(f"[Reconocimiento] Error: {ex}")
        finally:
            self.recon_en_proceso = False

    def _mostrar_resultado(self, exito: bool, nombre: str):
        """Actualiza el panel de resultado y activa el cooldown de 3 segundos."""
        self.cooldown_activo = True

        bg     = BG_EXITO if exito else BG_ERROR
        color  = COLOR_VERDE if exito else COLOR_ROJO
        titulo = "ACCESO CORRECTO" if exito else "ACCESO DENEGADO"
        nombre_txt = (
            f"Bienvenido: {nombre}" if exito else f"No autorizado: {nombre}"
        )

        self.frame_resultado.config(bg=bg)
        self.lbl_resultado.config(text=titulo, fg=color, bg=bg)
        self.lbl_nombre_result.config(text=nombre_txt, fg=color, bg=bg)

        # Resetear despues de 3 segundos
        self.ventana.after(3000, self._resetear_resultado)

    def _resetear_resultado(self):
        self.frame_resultado.config(bg=BG_PANEL)
        self.lbl_resultado.config(text="Esperando...", fg=FG_GRIS, bg=BG_PANEL)
        self.lbl_nombre_result.config(text="", fg=FG_TEXTO, bg=BG_PANEL)
        self.cooldown_activo = False

    # ──────────────────────────────────────────────── Login manual ───────────

    def _login_manual(self):
        usuario   = self.entry_usuario_m.get().strip()
        contrasena = self.entry_contra_m.get().strip()

        if not usuario or not contrasena:
            self.lbl_msg_manual.config(
                text="Ingrese usuario y contrasena.", fg=COLOR_ROJO
            )
            return

        self.lbl_msg_manual.config(text="Verificando...", fg=FG_GRIS)
        self.ventana.update_idletasks()

        try:
            user = bd.verificar_credenciales(usuario, contrasena)
            if user:
                nombre = f"{user['nombre']} {user['apellido']}"
                self._mostrar_resultado(True, nombre)
                self.lbl_msg_manual.config(
                    text="Credenciales correctas.", fg=COLOR_VERDE
                )
            else:
                self._mostrar_resultado(False, usuario)
                self.lbl_msg_manual.config(
                    text="Usuario o contrasena incorrectos.", fg=COLOR_ROJO
                )
        except Exception as ex:
            self.lbl_msg_manual.config(text=f"Error: {ex}", fg=COLOR_ROJO)

        # Limpiar campos
        self.entry_usuario_m.delete(0, tk.END)
        self.entry_contra_m.delete(0, tk.END)

    # ──────────────────────────────────────────────── Utilidades ─────────────

    def _recargar_usuarios(self):
        try:
            self._cargar_usuarios()
            messagebox.showinfo(
                "Usuarios actualizados",
                f"Se cargaron {len(self.usuarios_bd)} usuario(s).",
            )
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    # ──────────────────────────────────────────────────── Cierre ─────────────

    def cerrar(self):
        self.running = False
        self.reconociendo = False
        if self.cap:
            self.cap.release()
        self.ventana.destroy()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    ventana = tk.Tk()
    app = AppLogin(ventana)
    ventana.protocol("WM_DELETE_WINDOW", app.cerrar)
    ventana.mainloop()
