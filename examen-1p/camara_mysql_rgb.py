import cv2
import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from PIL import Image, ImageTk
import numpy as np
import os
from datetime import datetime

# ============== CLASE MANEJADOR DE BASE DE DATOS ==============
class ManejadorBaseDatos:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = "abraham123"
        self.database = "imagenes_rgb_db"
        self.conexion = None
        
    def conectar(self):
        try:
            if self.conexion is None or not self.conexion.is_connected():
                self.conexion = mysql.connector.connect(
                    host=self.host,
                    user=self.user,
                    password=self.password,
                    database=self.database
                )
                # Aumentar limite de paquetes para esta sesion
                cursor = self.conexion.cursor()
                cursor.execute("SET GLOBAL max_allowed_packet=67108864")  # 64MB
                cursor.close()
                return True
        except mysql.connector.Error as err:
            if err.errno == 1049:
                self.crear_base_datos()
                return self.conectar()
            else:
                print(f"Error de conexion: {err}")
                return False
        return True
        
    def crear_base_datos(self):
        try:
            conexion_temp = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            cursor = conexion_temp.cursor()
            
            cursor.execute("CREATE DATABASE IF NOT EXISTS imagenes_rgb_db")
            cursor.execute("USE imagenes_rgb_db")
            
            # Tabla para imagenes con valores RGB en texto plano
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS imagenes_rgb (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255),
                    ruta_archivo VARCHAR(500),
                    ancho INT,
                    alto INT,
                    total_pixeles INT,
                    imagen_texto_rgb LONGTEXT,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conexion_temp.commit()
            cursor.close()
            conexion_temp.close()
            print("Base de datos creada exitosamente")
            
        except mysql.connector.Error as err:
            print(f"Error al crear base de datos: {err}")
            
    def convertir_imagen_a_texto_rgb(self, imagen_array):
        # Convierte imagen a texto plano con valores RGB
        alto, ancho, _ = imagen_array.shape
        
        # Crear lista 3D de valores RGB (fila por fila)
        lista_rgb = []
        for y in range(alto):
            fila = []
            for x in range(ancho):
                # OpenCV usa BGR, convertir a RGB
                b, g, r = imagen_array[y, x]
                fila.append([int(r), int(g), int(b)])
            lista_rgb.append(fila)
        
        # Convertir a string de texto plano
        texto_rgb = str(lista_rgb)
        return texto_rgb
        
    def convertir_texto_rgb_a_imagen(self, texto_rgb, ancho, alto):
        # Convierte texto plano RGB a imagen
        import ast
        lista_rgb = ast.literal_eval(texto_rgb)
        
        # Crear array numpy
        imagen_array = np.zeros((alto, ancho, 3), dtype=np.uint8)
        
        for y in range(alto):
            for x in range(ancho):
                r, g, b = lista_rgb[y][x]
                # Convertir RGB a BGR para OpenCV
                imagen_array[y, x] = [b, g, r]
                
        return imagen_array
    
    def guardar_imagen_rgb(self, nombre, ruta_archivo, imagen_array):
        if not self.conectar():
            print("ERROR: No se pudo conectar a la base de datos")
            return None
            
        try:
            cursor = self.conexion.cursor()
            
            # Obtener dimensiones
            alto, ancho, _ = imagen_array.shape
            total_pixeles = alto * ancho
            
            print(f"Convirtiendo {total_pixeles} pixeles a texto plano...")
            texto_rgb = self.convertir_imagen_a_texto_rgb(imagen_array)
            
            tamaño_texto = len(texto_rgb)
            print(f"Tamaño del texto: {tamaño_texto:,} caracteres ({tamaño_texto/1024/1024:.2f} MB)")
            
            # Insertar en base de datos
            print("Insertando en base de datos...")
            sql = """INSERT INTO imagenes_rgb (nombre, ruta_archivo, ancho, alto, total_pixeles, imagen_texto_rgb) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            valores = (nombre, ruta_archivo, ancho, alto, total_pixeles, texto_rgb)
            
            cursor.execute(sql, valores)
            imagen_id = cursor.lastrowid
            
            self.conexion.commit()
            cursor.close()
            print(f"EXITO: Imagen guardada con ID: {imagen_id}")
            return imagen_id
            
        except mysql.connector.Error as err:
            print(f"ERROR MYSQL: {err}")
            print(f"Codigo de error: {err.errno}")
            print(f"Estado SQL: {err.sqlstate if hasattr(err, 'sqlstate') else 'N/A'}")
            return None
        except Exception as e:
            print(f"ERROR GENERAL: {e}")
            import traceback
            traceback.print_exc()
            return None
            
    def obtener_lista_imagenes(self):
        if not self.conectar():
            return []
            
        try:
            cursor = self.conexion.cursor()
            cursor.execute("""
                SELECT id, nombre, ancho, alto, fecha_registro 
                FROM imagenes_rgb 
                ORDER BY id DESC
            """)
            resultados = cursor.fetchall()
            cursor.close()
            return resultados
        except mysql.connector.Error as err:
            print(f"Error al consultar: {err}")
            return []
            
    def obtener_imagen_rgb(self, imagen_id):
        if not self.conectar():
            return None, None, None
            
        try:
            cursor = self.conexion.cursor()
            
            # Obtener datos incluyendo texto RGB
            cursor.execute("""
                SELECT nombre, ancho, alto, imagen_texto_rgb 
                FROM imagenes_rgb 
                WHERE id = %s
            """, (imagen_id,))
            
            resultado = cursor.fetchone()
            cursor.close()
            
            if not resultado:
                return None, None, None
                
            nombre, ancho, alto, texto_rgb = resultado
            
            # Reconstruir imagen desde texto RGB
            imagen_array = self.convertir_texto_rgb_a_imagen(texto_rgb, ancho, alto)
            
            return imagen_array, nombre, texto_rgb
            
        except mysql.connector.Error as err:
            print(f"Error al recuperar imagen: {err}")
            return None, None, None
            
    def cerrar(self):
        if self.conexion and self.conexion.is_connected():
            self.conexion.close()


# ============== CLASE VENTANA CAPTURA ==============
class VentanaCaptura:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Captura de Imagenes - RGB")
        self.ventana.geometry("800x700")
        
        self.captura = None
        self.imagen_actual = None
        self.db = ManejadorBaseDatos()
        
        # Crear carpeta para imagenes si no existe
        self.carpeta_imagenes = "c:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/examen-1p/imagenes_capturadas"
        if not os.path.exists(self.carpeta_imagenes):
            os.makedirs(self.carpeta_imagenes)
        
        self.crear_interfaz()
        
    def crear_interfaz(self):
        # Titulo
        titulo = tk.Label(self.ventana, text="Sistema de Captura RGB", 
                         font=("Arial", 18, "bold"))
        titulo.pack(pady=15)
        
        # Frame de botones
        frame_botones = tk.Frame(self.ventana)
        frame_botones.pack(pady=10)
        
        self.btn_camara = tk.Button(frame_botones, text="Encender Camara", 
                                    command=self.encender_camara, width=15, height=2,
                                    bg="#4CAF50", fg="white", font=("Arial", 11, "bold"))
        self.btn_camara.grid(row=0, column=0, padx=5)
        
        self.btn_foto = tk.Button(frame_botones, text="Tomar Foto", 
                                  command=self.tomar_foto, width=15, height=2,
                                  bg="#2196F3", fg="white", font=("Arial", 11, "bold"),
                                  state=tk.DISABLED)
        self.btn_foto.grid(row=0, column=1, padx=5)
        
        self.btn_guardar = tk.Button(frame_botones, text="Guardar RGB", 
                                     command=self.guardar_imagen, width=15, height=2,
                                     bg="#FF9800", fg="white", font=("Arial", 11, "bold"),
                                     state=tk.DISABLED)
        self.btn_guardar.grid(row=0, column=2, padx=5)
        
        # Frame de imagen
        frame_imagen = tk.LabelFrame(self.ventana, text="Vista Previa", 
                                     font=("Arial", 12))
        frame_imagen.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        self.label_imagen = tk.Label(frame_imagen, text="No hay imagen", bg="gray")
        self.label_imagen.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Info de RGB
        frame_info = tk.LabelFrame(self.ventana, text="Informacion RGB", font=("Arial", 11))
        frame_info.pack(pady=10, padx=20, fill=tk.X)
        
        self.label_info = tk.Label(frame_info, text="Captura una foto para ver info RGB", 
                                   font=("Arial", 10), justify=tk.LEFT)
        self.label_info.pack(pady=10, padx=10)
        
        # Boton para abrir ventana de consulta
        btn_consultar = tk.Button(self.ventana, text="Ver Imagenes Guardadas", 
                                 command=self.abrir_ventana_consulta, width=20, height=2,
                                 bg="#9C27B0", fg="white", font=("Arial", 11, "bold"))
        btn_consultar.pack(pady=10)
        
        # Estado
        self.label_estado = tk.Label(self.ventana, text="Estado: Listo", 
                                     font=("Arial", 10), fg="green")
        self.label_estado.pack(pady=5)
        
    def actualizar_estado(self, mensaje, color="black"):
        self.label_estado.config(text=f"Estado: {mensaje}", fg=color)
        self.ventana.update()
        
    def encender_camara(self):
        try:
            if self.captura is None or not self.captura.isOpened():
                self.captura = cv2.VideoCapture(0)
                self.actualizar_estado("Camara encendida", "green")
                self.btn_foto.config(state=tk.NORMAL)
                self.btn_camara.config(text="Apagar Camara")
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
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk)
                
                self.ventana.after(10, self.mostrar_video)
                
    def tomar_foto(self):
        if self.captura is not None and self.captura.isOpened():
            ret, frame = self.captura.read()
            if ret:
                self.imagen_actual = frame
                self.apagar_camara()
                
                # Mostrar foto
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk)
                
                # Mostrar info RGB
                self.mostrar_info_rgb(frame)
                
                self.btn_guardar.config(state=tk.NORMAL)
                self.actualizar_estado("Foto capturada - Lista para guardar", "blue")
                
    def mostrar_info_rgb(self, imagen):
        alto, ancho, _ = imagen.shape
        total_pixeles = alto * ancho
        
        # Calcular promedios RGB
        b_promedio = int(np.mean(imagen[:, :, 0]))
        g_promedio = int(np.mean(imagen[:, :, 1]))
        r_promedio = int(np.mean(imagen[:, :, 2]))
        
        info_texto = f"""
Dimensiones: {ancho} x {alto} pixeles
Total de pixeles: {total_pixeles:,}

Valores RGB promedio:
  Rojo (R): {r_promedio}
  Verde (G): {g_promedio}
  Azul (B): {b_promedio}

Cada pixel sera guardado como:
  (posicion_x, posicion_y, R, G, B)
        """
        
        self.label_info.config(text=info_texto)
        
    def guardar_imagen(self):
        if self.imagen_actual is None:
            messagebox.showwarning("Advertencia", "No hay imagen para guardar")
            return
            
        self.actualizar_estado("Guardando RGB en base de datos...", "orange")
        
        try:
            # Generar nombre unico
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            nombre_imagen = f"foto_{timestamp}"
            
            # Guardar imagen fisica en carpeta
            ruta_archivo = os.path.join(self.carpeta_imagenes, f"{nombre_imagen}.png")
            cv2.imwrite(ruta_archivo, self.imagen_actual)
            
            # Guardar valores RGB en base de datos
            print(f"Iniciando guardado de imagen {nombre_imagen}...")
            imagen_id = self.db.guardar_imagen_rgb(nombre_imagen, ruta_archivo, self.imagen_actual)
            
            if imagen_id:
                messagebox.showinfo("Exito", 
                    f"Imagen guardada con ID: {imagen_id}\n\n"
                    f"Archivo guardado en:\n{ruta_archivo}\n\n"
                    f"Valores RGB guardados en MySQL")
                
                self.imagen_actual = None
                self.btn_guardar.config(state=tk.DISABLED)
                self.btn_camara.config(state=tk.NORMAL)  # Rehabilitar boton camara
                self.actualizar_estado("Imagen y RGB guardados correctamente", "green")
            else:
                error_msg = "No se pudo guardar en la base de datos.\n\n"
                error_msg += "Revisa la terminal para ver el error especifico.\n\n"
                error_msg += "Posibles causas:\n"
                error_msg += "- MySQL no esta corriendo\n"
                error_msg += "- Password incorrecta\n"
                error_msg += "- Imagen muy grande para MySQL\n"
                error_msg += "- Falta permisos en la base de datos"
                messagebox.showerror("Error", error_msg)
                self.actualizar_estado("Error al guardar en BD", "red")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")
            self.actualizar_estado("Error al guardar", "red")
            
    def abrir_ventana_consulta(self):
        ventana_consulta = tk.Toplevel(self.ventana)
        VentanaConsulta(ventana_consulta, self.db)
        
    def cerrar_aplicacion(self):
        if self.captura is not None:
            self.captura.release()
        self.db.cerrar()
        self.ventana.destroy()


# ============== CLASE VENTANA CONSULTA ==============
class VentanaConsulta:
    def __init__(self, ventana, db):
        self.ventana = ventana
        self.ventana.title("Consulta de Imagenes RGB")
        self.ventana.geometry("1400x800")
        self.db = db
        
        self.crear_interfaz()
        self.actualizar_lista()
        
    def crear_interfaz(self):
        # Titulo
        titulo = tk.Label(self.ventana, text="Consulta de Imagenes RGB", 
                         font=("Arial", 18, "bold"))
        titulo.pack(pady=10)
        
        # Frame de seleccion
        frame_seleccion = tk.LabelFrame(self.ventana, text="Seleccionar Imagen", 
                                       font=("Arial", 12))
        frame_seleccion.pack(pady=5, padx=20, fill=tk.X)
        
        frame_controles = tk.Frame(frame_seleccion)
        frame_controles.pack(pady=10)
        
        tk.Label(frame_controles, text="ID de Imagen:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.combo_ids = ttk.Combobox(frame_controles, width=30, state="readonly")
        self.combo_ids.pack(side=tk.LEFT, padx=5)
        
        self.btn_actualizar = tk.Button(frame_controles, text="Actualizar Lista", 
                                       command=self.actualizar_lista,
                                       bg="#9C27B0", fg="white", font=("Arial", 10, "bold"))
        self.btn_actualizar.pack(side=tk.LEFT, padx=5)
        
        self.btn_ver = tk.Button(frame_controles, text="Ver Imagen", 
                                command=self.ver_imagen,
                                bg="#009688", fg="white", font=("Arial", 10, "bold"))
        self.btn_ver.pack(side=tk.LEFT, padx=5)
        
        # Frame principal con dos columnas
        frame_principal = tk.Frame(self.ventana)
        frame_principal.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
        
        # COLUMNA IZQUIERDA - Imagen
        frame_izquierdo = tk.LabelFrame(frame_principal, text="Imagen Reconstruida", 
                                        font=("Arial", 12, "bold"))
        frame_izquierdo.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5)
        
        self.label_imagen = tk.Label(frame_izquierdo, text="Selecciona una imagen", 
                                     bg="gray")
        self.label_imagen.pack(pady=10, padx=10)
        
        # COLUMNA DERECHA - Texto RGB
        frame_derecho = tk.LabelFrame(frame_principal, text="Valores RGB en Formato Lista", 
                                      font=("Arial", 12, "bold"))
        frame_derecho.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Scrollbar para texto
        scrollbar = tk.Scrollbar(frame_derecho)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.texto_rgb = tk.Text(frame_derecho, 
                                 yscrollcommand=scrollbar.set,
                                 font=("Courier", 8), wrap=tk.NONE)
        self.texto_rgb.pack(pady=5, padx=5, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.texto_rgb.yview)
        
        # Scrollbar horizontal
        scrollbar_h = tk.Scrollbar(frame_derecho, orient=tk.HORIZONTAL)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.texto_rgb.config(xscrollcommand=scrollbar_h.set)
        scrollbar_h.config(command=self.texto_rgb.xview)
        
        # Estado
        self.label_estado = tk.Label(self.ventana, text="Estado: Listo", 
                                     font=("Arial", 10), fg="green")
        self.label_estado.pack(pady=5)
        
    def actualizar_estado(self, mensaje, color="black"):
        self.label_estado.config(text=f"Estado: {mensaje}", fg=color)
        self.ventana.update()
        
    def actualizar_lista(self):
        imagenes = self.db.obtener_lista_imagenes()
        
        if imagenes:
            opciones = [f"ID {img[0]} - {img[1]} ({img[2]}x{img[3]}) - {img[4]}" 
                       for img in imagenes]
            self.combo_ids['values'] = opciones
            if opciones:
                self.combo_ids.current(0)
            self.actualizar_estado(f"Se encontraron {len(imagenes)} imagenes", "green")
        else:
            self.combo_ids['values'] = []
            messagebox.showinfo("Informacion", "No hay imagenes guardadas")
            
    def ver_imagen(self):
        seleccion = self.combo_ids.get()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona una imagen")
            return
            
        # Extraer ID
        id_imagen = int(seleccion.split()[1])
        
        self.actualizar_estado("Reconstruyendo imagen desde texto RGB...", "orange")
        
        try:
            imagen_array, nombre, texto_rgb = self.db.obtener_imagen_rgb(id_imagen)
            
            if imagen_array is not None:
                # Mostrar imagen reconstruida
                imagen_rgb = cv2.cvtColor(imagen_array, cv2.COLOR_BGR2RGB)
                imagen_resized = cv2.resize(imagen_rgb, (500, 400))
                img = Image.fromarray(imagen_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.label_imagen.imgtk = imgtk
                self.label_imagen.configure(image=imgtk, text="")
                
                # Mostrar texto RGB COMPLETO en formato de lista
                alto, ancho, _ = imagen_array.shape
                total_pixeles = alto * ancho
                
                # Convertir texto a lista
                import ast
                lista_rgb = ast.literal_eval(texto_rgb)
                
                # Crear el texto completo en formato lista
                texto_mostrar = f"# ID de Imagen: {id_imagen}\n"
                texto_mostrar += f"# Nombre: {nombre}\n"
                texto_mostrar += f"# Imagen original 3D: shape ({alto}, {ancho}, 3)\n"
                texto_mostrar += f"# Total de pixeles: {total_pixeles:,}\n\n"
                
                # Mostrar lista RGB completa
                texto_mostrar += "imagen_rgb = [\n"
                
                for i in range(alto):
                    # Cada fila como lista
                    texto_mostrar += "  ["
                    for j in range(ancho):
                        r, g, b = lista_rgb[i][j]
                        texto_mostrar += f"[{r},{g},{b}]"
                        if j < ancho - 1:
                            texto_mostrar += ", "
                    texto_mostrar += "]"
                    if i < alto - 1:
                        texto_mostrar += ","
                    texto_mostrar += "\n"
                
                texto_mostrar += "]\n\n"
                
                # Version aplanada completa
                aplanado = []
                for fila in lista_rgb:
                    for pixel in fila:
                        aplanado.extend(pixel)
                
                texto_mostrar += f"# Despues de flatten(): shape ({len(aplanado)},)\n"
                texto_mostrar += "aplanado = ["
                
                # Todos los valores en una linea separados por comas
                valores_str = ", ".join(str(v) for v in aplanado)
                texto_mostrar += valores_str
                texto_mostrar += "]\n\n"
                
                texto_mostrar += f"# Estadisticas:\n"
                texto_mostrar += f"# - Total de valores: {len(aplanado):,}\n"
                texto_mostrar += f"# - Total de pixeles: {total_pixeles:,}\n"
                texto_mostrar += f"# - Dimension original: {alto} x {ancho} x 3\n"
                
                # Mostrar en el Text widget
                self.texto_rgb.delete(1.0, tk.END)
                self.texto_rgb.insert(1.0, texto_mostrar)
                
                self.actualizar_estado(f"ID {id_imagen}: {nombre} | {total_pixeles:,} pixeles | {len(texto_mostrar):,} caracteres", "blue")
            else:
                messagebox.showerror("Error", "No se encontro la imagen")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al recuperar imagen: {e}")


# ============== PROGRAMA PRINCIPAL ==============
if __name__ == "__main__":
    ventana_principal = tk.Tk()
    app = VentanaCaptura(ventana_principal)
    ventana_principal.protocol("WM_DELETE_WINDOW", app.cerrar_aplicacion)
    ventana_principal.mainloop()
