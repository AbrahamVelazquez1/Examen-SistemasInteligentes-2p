import cv2
import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from PIL import Image, ImageTk
import base64
import numpy as np
from io import BytesIO

class AplicacionCamaraMySQL:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Sistema de Captura de Imagenes - MySQL")
        self.ventana.geometry("1000x750")
        
        # Variables
        self.captura = None
        self.imagen_actual = None
        self.conexion_db = None
        
        # Configurar interfaz
        self.crear_interfaz()
        
    def crear_interfaz(self):
        # Titulo
        titulo = tk.Label(self.ventana, text="Sistema de Captura y Almacenamiento", 
                         font=("Arial", 16, "bold"))
        titulo.pack(pady=10)
        
        # Frame para botones principales
        frame_botones = tk.Frame(self.ventana)
        frame_botones.pack(pady=10)
        
        # Botones principales
        self.btn_camara = tk.Button(frame_botones, text="Encender Camara", 
                                    command=self.encender_camara, width=15, height=2,
                                    bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_camara.grid(row=0, column=0, padx=5)
        
        self.btn_foto = tk.Button(frame_botones, text="Tomar Foto", 
                                  command=self.tomar_foto, width=15, height=2,
                                  bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
                                  state=tk.DISABLED)
        self.btn_foto.grid(row=0, column=1, padx=5)
        
        self.btn_guardar = tk.Button(frame_botones, text="Guardar en DB", 
                                     command=self.guardar_imagen, width=15, height=2,
                                     bg="#FF9800", fg="white", font=("Arial", 10, "bold"),
                                     state=tk.DISABLED)
        self.btn_guardar.grid(row=0, column=2, padx=5)
        
        # Frame para area de imagen
        frame_imagen = tk.LabelFrame(self.ventana, text="Vista Previa", 
                                     font=("Arial", 12))
        frame_imagen.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        self.label_imagen = tk.Label(frame_imagen, text="No hay imagen", 
                                     bg="gray")
        self.label_imagen.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Frame para consultas
        frame_consulta = tk.LabelFrame(self.ventana, text="Consultar Imagenes Guardadas", 
                                       font=("Arial", 12))
        frame_consulta.pack(pady=10, padx=20, fill=tk.X)
        
        # Lista de registros
        frame_lista = tk.Frame(frame_consulta)
        frame_lista.pack(pady=5)
        
        tk.Label(frame_lista, text="Selecciona ID de imagen:").pack(side=tk.LEFT, padx=5)
        
        self.combo_ids = ttk.Combobox(frame_lista, width=10, state="readonly")
        self.combo_ids.pack(side=tk.LEFT, padx=5)
        
        self.btn_actualizar = tk.Button(frame_lista, text="Actualizar Lista", 
                                       command=self.actualizar_lista_imagenes,
                                       bg="#9C27B0", fg="white")
        self.btn_actualizar.pack(side=tk.LEFT, padx=5)
        
        self.btn_consultar = tk.Button(frame_lista, text="Ver Imagen", 
                                      command=self.consultar_imagen,
                                      bg="#009688", fg="white", font=("Arial", 10, "bold"))
        self.btn_consultar.pack(side=tk.LEFT, padx=5)
        
        # Estado
        self.label_estado = tk.Label(self.ventana, text="Estado: Listo", 
                                     font=("Arial", 10), fg="green")
        self.label_estado.pack(pady=5)
        
    def actualizar_estado(self, mensaje, color="black"):
        self.label_estado.config(text=f"Estado: {mensaje}", fg=color)
        self.ventana.update()
        
    def conectar_db(self):
        try:
            if self.conexion_db is None or not self.conexion_db.is_connected():
                self.conexion_db = mysql.connector.connect(
                    host="localhost",
                    user="root",
                    password="abraham123",  # Ajusta tu password aqui
                    database="imagenes_db"
                )
                self.actualizar_estado("Conectado a MySQL", "green")
                return True
        except mysql.connector.Error as err:
            if err.errno == 1049:  # Database doesn't exist
                self.crear_base_datos()
                return self.conectar_db()
            else:
                messagebox.showerror("Error de Conexion", 
                                   f"No se pudo conectar a MySQL: {err}")
                self.actualizar_estado("Error de conexion", "red")
                return False
        return True
        
    def crear_base_datos(self):
        try:
            # Conectar sin especificar base de datos
            conexion_temp = mysql.connector.connect(
                host="localhost",
                user="root",
                password="abraham123"  # Ajusta tu password aqui
            )
            cursor = conexion_temp.cursor()
            
            # Crear base de datos
            cursor.execute("CREATE DATABASE IF NOT EXISTS imagenes_db")
            cursor.execute("USE imagenes_db")
            
            # Crear tabla
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS imagenes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255),
                    imagen_texto LONGTEXT,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conexion_temp.commit()
            cursor.close()
            conexion_temp.close()
            
            messagebox.showinfo("Base de Datos", 
                              "Base de datos 'imagenes_db' creada exitosamente")
            
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error al crear base de datos: {err}")
            
    def encender_camara(self):
        try:
            if self.captura is None or not self.captura.isOpened():
                self.captura = cv2.VideoCapture(0)
                self.actualizar_estado("Camara encendida", "green")
                self.btn_foto.config(state=tk.NORMAL)
                self.mostrar_video()
            else:
                self.apagar_camara()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo encender la camara: {e}")
            
    def apagar_camara(self):
        if self.captura is not None:
            self.captura.release()
            self.captura = None
            self.btn_foto.config(state=tk.DISABLED)
            self.btn_camara.config(text="Encender Camara")
            self.actualizar_estado("Camara apagada", "orange")
            
    def mostrar_video(self):
        if self.captura is not None and self.captura.isOpened():
            ret, frame = self.captura.read()
            if ret:
                # Convertir BGR a RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Redimensionar para la interfaz
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                
                # Convertir a ImageTk
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk)
                
                # Actualizar el texto del boton
                self.btn_camara.config(text="Apagar Camara")
                
                # Continuar mostrando video
                self.ventana.after(10, self.mostrar_video)
                
    def tomar_foto(self):
        if self.captura is not None and self.captura.isOpened():
            ret, frame = self.captura.read()
            if ret:
                self.imagen_actual = frame
                
                # Apagar camara
                self.apagar_camara()
                
                # Mostrar foto capturada
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk)
                
                self.btn_guardar.config(state=tk.NORMAL)
                self.actualizar_estado("Foto capturada - Lista para guardar", "blue")
                
    def imagen_a_texto(self, imagen):
        # Convertir imagen a base64
        _, buffer = cv2.imencode('.png', imagen)
        imagen_bytes = buffer.tobytes()
        imagen_base64 = base64.b64encode(imagen_bytes).decode('utf-8')
        return imagen_base64
        
    def texto_a_imagen(self, texto_base64):
        # Convertir base64 a imagen
        imagen_bytes = base64.b64decode(texto_base64)
        imagen_array = np.frombuffer(imagen_bytes, dtype=np.uint8)
        imagen = cv2.imdecode(imagen_array, cv2.IMREAD_COLOR)
        return imagen
        
    def guardar_imagen(self):
        if self.imagen_actual is None:
            messagebox.showwarning("Advertencia", "No hay imagen para guardar")
            return
            
        if not self.conectar_db():
            return
            
        try:
            cursor = self.conexion_db.cursor()
            
            # Convertir imagen a texto
            imagen_texto = self.imagen_a_texto(self.imagen_actual)
            
            # Insertar en base de datos
            from datetime import datetime
            nombre_imagen = f"foto_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            sql = "INSERT INTO imagenes (nombre, imagen_texto) VALUES (%s, %s)"
            valores = (nombre_imagen, imagen_texto)
            
            cursor.execute(sql, valores)
            self.conexion_db.commit()
            
            messagebox.showinfo("Exito", 
                              f"Imagen guardada con ID: {cursor.lastrowid}")
            
            cursor.close()
            
            # Limpiar
            self.imagen_actual = None
            self.btn_guardar.config(state=tk.DISABLED)
            self.actualizar_estado("Imagen guardada en MySQL", "green")
            
            # Actualizar lista
            self.actualizar_lista_imagenes()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error al guardar: {err}")
            self.actualizar_estado("Error al guardar", "red")
            
    def actualizar_lista_imagenes(self):
        if not self.conectar_db():
            return
            
        try:
            cursor = self.conexion_db.cursor()
            cursor.execute("SELECT id, nombre, fecha_registro FROM imagenes ORDER BY id DESC")
            resultados = cursor.fetchall()
            cursor.close()
            
            if resultados:
                ids = [f"ID {row[0]} - {row[1]}" for row in resultados]
                self.combo_ids['values'] = ids
                if len(ids) > 0:
                    self.combo_ids.current(0)
                self.actualizar_estado(f"Se encontraron {len(ids)} imagenes", "green")
            else:
                self.combo_ids['values'] = []
                messagebox.showinfo("Informacion", "No hay imagenes guardadas")
                
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error al consultar: {err}")
            
    def consultar_imagen(self):
        seleccion = self.combo_ids.get()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona una imagen")
            return
            
        # Extraer ID
        id_imagen = int(seleccion.split()[1])
        
        if not self.conectar_db():
            return
            
        try:
            cursor = self.conexion_db.cursor()
            cursor.execute("SELECT imagen_texto, nombre FROM imagenes WHERE id = %s", (id_imagen,))
            resultado = cursor.fetchone()
            cursor.close()
            
            if resultado:
                imagen_texto = resultado[0]
                nombre = resultado[1]
                
                # Convertir texto a imagen
                imagen = self.texto_a_imagen(imagen_texto)
                
                # Mostrar imagen
                imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
                imagen_resized = cv2.resize(imagen_rgb, (640, 480))
                img = Image.fromarray(imagen_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk)
                
                self.actualizar_estado(f"Mostrando: {nombre}", "blue")
            else:
                messagebox.showerror("Error", "No se encontro la imagen")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al recuperar imagen: {e}")
            
    def cerrar_aplicacion(self):
        if self.captura is not None:
            self.captura.release()
        if self.conexion_db is not None and self.conexion_db.is_connected():
            self.conexion_db.close()
        self.ventana.destroy()

# Iniciar aplicacion
if __name__ == "__main__":
    ventana = tk.Tk()
    app = AplicacionCamaraMySQL(ventana)
    ventana.protocol("WM_DELETE_WINDOW", app.cerrar_aplicacion)
    ventana.mainloop()
