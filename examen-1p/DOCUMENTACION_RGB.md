# Sistema de Captura RGB con POO
# Documentacion Completa

## Como Funciona el Nuevo Sistema

### Diferencias Principales:

**ANTES (Base64):**
- Imagen completa → Texto Base64 → MySQL
- 1 registro por imagen

**AHORA (RGB):**
- Imagen → Descomposicion pixel por pixel
- Cada pixel = (X, Y, R, G, B)
- Miles de registros por imagen
- Imagen fisica guardada en carpeta

---

## Estructura POO (Programacion Orientada a Objetos)

### 3 CLASES PRINCIPALES:

### 1. ManejadorBaseDatos (Lineas 11-179)
**Responsabilidad:** Toda la comunicacion con MySQL

**Metodos principales:**
- `conectar()` - Se conecta a MySQL
- `crear_base_datos()` - Crea tablas si no existen
- `guardar_imagen_rgb()` - Guarda pixeles RGB
- `obtener_imagen_rgb()` - Reconstruye imagen desde pixeles
- `obtener_lista_imagenes()` - Lista todas las imagenes

**Por que POO:**
- Separa logica de base de datos
- Se puede reutilizar en otras ventanas
- Facil de mantener

### 2. VentanaCaptura (Lineas 182-402)
**Responsabilidad:** Interfaz para tomar fotos

**Componentes:**
- Boton Encender Camara
- Boton Tomar Foto
- Boton Guardar RGB
- Vista previa de imagen
- Info RGB promedio
- Boton para abrir ventana de consulta

**Metodos principales:**
- `encender_camara()` - Activa webcam
- `tomar_foto()` - Captura frame
- `guardar_imagen()` - Guarda RGB en BD y archivo
- `mostrar_info_rgb()` - Calcula promedios RGB

### 3. VentanaConsulta (Lineas 405-537)
**Responsabilidad:** Interfaz para ver imagenes guardadas

**Componentes:**
- Menu desplegable con lista de imagenes
- Boton Actualizar Lista
- Boton Ver Imagen
- Area de visualizacion
- Info de la imagen

**Metodos principales:**
- `actualizar_lista()` - Obtiene imagenes de BD
- `ver_imagen()` - Reconstruye y muestra imagen

---

## Estructura de Base de Datos

### Tabla: imagenes
```sql
id              INT (autoincremental)
nombre          VARCHAR(255)     - Ejemplo: foto_20260206_153045
ruta_archivo    VARCHAR(500)     - Ruta del archivo PNG
ancho           INT              - Ejemplo: 640
alto            INT              - Ejemplo: 480
total_pixeles   INT              - Ejemplo: 307200
fecha_registro  TIMESTAMP        - Automatico
```

### Tabla: pixeles_rgb
```sql
id           INT (autoincremental)
imagen_id    INT                - FK a tabla imagenes
posicion_x   INT                - Coordenada X (0 a ancho-1)
posicion_y   INT                - Coordenada Y (0 a alto-1)
valor_r      INT                - Rojo (0-255)
valor_g      INT                - Verde (0-255)
valor_b      INT                - Azul (0-255)
```

**Ejemplo de registros para 1 pixel:**
```
imagen_id: 1
posicion_x: 0
posicion_y: 0
valor_r: 255
valor_g: 128
valor_b: 64
```

---

## Flujo Completo del Programa

### CAPTURA:

1. Usuario abre programa → VentanaCaptura
2. Click "Encender Camara" → cv2.VideoCapture(0)
3. Video en vivo se muestra
4. Click "Tomar Foto" → Captura frame
5. Se muestra info RGB promedio
6. Click "Guardar RGB":
   - Crea nombre: foto_20260206_153045
   - Guarda PNG en carpeta: imagenes_capturadas/
   - Recorre cada pixel:
     * Para pixel en posicion (x, y)
     * Extrae valores B, G, R
     * Inserta registro en pixeles_rgb
   - Guarda metadatos en tabla imagenes

### CONSULTA:

1. Click "Ver Imagenes Guardadas" → Abre VentanaConsulta
2. Click "Actualizar Lista" → Consulta tabla imagenes
3. Selecciona imagen del menu
4. Click "Ver Imagen":
   - Consulta todos los pixeles de esa imagen
   - Crea array vacio de tamaño (alto x ancho x 3)
   - Para cada registro de pixel:
     * Lee (x, y, r, g, b)
     * Asigna valor en array[y][x] = [b, g, r]
   - Convierte array a imagen
   - Muestra en pantalla

---

## Optimizaciones Implementadas

### 1. Insercion por Lotes (Linea 115-123)
```python
# En lugar de insertar 1 pixel a la vez
# Acumula 1000 pixeles y los inserta juntos
pixeles_datos.append((imagen_id, x, y, r, g, b))
if len(pixeles_datos) >= 1000:
    cursor.executemany(sql, pixeles_datos)
```

**Por que:** Insertar 307,200 pixeles de uno en uno tomaria horas
**Con lotes:** Toma segundos

### 2. Relacion Foreign Key (Linea 74)
```sql
FOREIGN KEY (imagen_id) REFERENCES imagenes(id) ON DELETE CASCADE
```

**Beneficio:** Si borras una imagen, automaticamente borra sus pixeles

### 3. Archivo Fisico + Base de Datos
- Archivo PNG: Para referencia rapida
- Base de datos RGB: Para analisis y reconstruccion

---

## Como Ejecutar

```powershell
cd "c:\Users\anton\Desktop\8vo cuatrimestre\sistemas_inteligentes\S204"
.\Scripts\activate
python camara_mysql_rgb.py
```

---

## Ejemplo de Uso Real

### Imagen de 640x480 pixeles:

**Total de pixeles:** 307,200

**Registros en MySQL:**
- Tabla imagenes: 1 registro
- Tabla pixeles_rgb: 307,200 registros
- Total: 307,201 registros

**Tiempo aproximado:**
- Captura: Instantaneo
- Guardado: 10-30 segundos (depende de tu PC)
- Reconstruccion: 5-10 segundos

---

## Ventajas del Nuevo Sistema

1. **Descomposicion RGB Real:** Cada pixel guardado individualmente
2. **Analisis Posible:** Puedes hacer queries SQL sobre valores RGB
3. **POO Limpio:** Cada clase tiene una responsabilidad
4. **Interfaces Separadas:** Captura y consulta independientes
5. **Respaldo Doble:** Archivo PNG + Base de datos

---

## Desventajas (Honestas)

1. **Lento para imagenes grandes:** Muchos pixeles = muchos inserts
2. **Mucho espacio en BD:** Una foto puede ser 300k+ registros
3. **No practico para produccion:** Es educativo, no eficiente

---

## Queries SQL Utiles

### Ver todas las imagenes:
```sql
SELECT * FROM imagenes;
```

### Ver pixeles de imagen ID 1:
```sql
SELECT * FROM pixeles_rgb WHERE imagen_id = 1 LIMIT 100;
```

### Promedio RGB de una imagen:
```sql
SELECT 
    AVG(valor_r) as promedio_rojo,
    AVG(valor_g) as promedio_verde,
    AVG(valor_b) as promedio_azul
FROM pixeles_rgb 
WHERE imagen_id = 1;
```

### Pixeles mas rojos de una imagen:
```sql
SELECT posicion_x, posicion_y, valor_r, valor_g, valor_b
FROM pixeles_rgb 
WHERE imagen_id = 1 AND valor_r > 200
LIMIT 10;
```

### Contar pixeles por imagen:
```sql
SELECT imagen_id, COUNT(*) as total_pixeles
FROM pixeles_rgb
GROUP BY imagen_id;
```

---

## Conceptos POO Aplicados

### Encapsulamiento:
- Cada clase maneja sus propios datos
- `self.db` en VentanaCaptura oculta detalles de MySQL

### Separacion de Responsabilidades:
- ManejadorBaseDatos: Solo MySQL
- VentanaCaptura: Solo captura
- VentanaConsulta: Solo visualizacion

### Reutilizacion:
- `ManejadorBaseDatos` se pasa entre ventanas
- No se crea multiples veces

### Modularidad:
- Puedes cambiar la BD sin tocar las ventanas
- Puedes cambiar la interfaz sin tocar la BD

---

## Diferencias con Codigo Anterior

| Aspecto | Codigo Anterior | Codigo Nuevo |
|---------|----------------|--------------|
| Guardado | Base64 texto | RGB pixel x pixel |
| Registros | 1 por imagen | Miles por imagen |
| Interfaces | 1 ventana | 2 ventanas separadas |
| Estructura | Todo en 1 clase | 3 clases POO |
| Archivo fisico | No | Si (carpeta) |
| Analisis | No posible | Si (queries SQL) |

---

## Notas Importantes

- Password MySQL: "abraham123" (linea 16)
- Carpeta imagenes: "imagenes_capturadas" (se crea automaticamente)
- Base de datos: "imagenes_rgb_db" (se crea automaticamente)
- El programa usa POO pero mantiene codigo simple y comentado
- Todo en español mexicano sin acentos
