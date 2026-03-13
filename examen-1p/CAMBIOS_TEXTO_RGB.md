# Cambios al Sistema RGB - Texto Plano

## Modificaciones Realizadas

### 1. Base de Datos Simplificada

**ANTES:**
- Tabla `imagenes`: Metadatos
- Tabla `pixeles_rgb`: Un registro por cada pixel (miles de registros)

**AHORA:**
- Solo tabla `imagenes_rgb`: Todo en un solo registro por imagen

**Nueva estructura:**
```sql
CREATE TABLE imagenes_rgb (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(255),
    ruta_archivo VARCHAR(500),
    ancho INT,
    alto INT,
    total_pixeles INT,
    imagen_texto_rgb LONGTEXT,  -- NUEVO: Imagen en texto plano
    fecha_registro TIMESTAMP
)
```

### 2. Guardado en Texto Plano

**Como se guarda:**
```python
# Imagen se convierte a lista 3D de valores RGB
imagen = [
  [[255,0,0], [0,255,0], [0,0,255]],    # Fila 0
  [[255,255,0], [255,0,255], [0,255,255]]  # Fila 1
]
# Se guarda como STRING en MySQL
```

**Ventajas:**
- 1 solo registro por imagen (antes eran miles)
- Guardado instantaneo (antes tomaba segundos)
- Mas facil de consultar y ver

### 3. Visualizacion con Texto

**Nueva interfaz de consulta muestra:**

1. **Imagen reconstruida** (arriba)
2. **Texto RGB completo** (abajo con scroll)

**Formato del texto mostrado:**
```
# ID de Imagen: 1
# Nombre: foto_20260206_153045
# Imagen original 3D: shape (480, 640, 3)

imagen_rgb = [
  [
    [255,128,64], [200,150,100], [180,90,45], ...
  ],
  [
    [150,200,180], [90,120,200], [255,255,0], ...
  ],
  ... (478 filas mas) ...
]

# Despues de flatten(): shape (921600,)
aplanado = [255, 128, 64, 200, 150, 100, 180, 90, 45, ...]

# Total de valores: 921600
# Total de pixeles: 307200
# Dimension original: 480 filas x 640 columnas x 3 canales RGB
```

### 4. Funciones Nuevas

**convertir_imagen_a_texto_rgb(imagen_array)**
- Convierte imagen numpy a lista 3D
- Retorna string con formato [[R,G,B], [R,G,B], ...]

**convertir_texto_rgb_a_imagen(texto_rgb, ancho, alto)**
- Lee string desde MySQL
- Convierte a lista con ast.literal_eval()
- Reconstruye imagen numpy array

### 5. Flujo Completo

**GUARDAR:**
1. Captura foto con camara
2. Convierte imagen a lista 3D de RGB
3. Convierte lista a texto: str([[R,G,B], ...])
4. Guarda texto en campo imagen_texto_rgb
5. Guarda archivo PNG en carpeta (respaldo)

**CONSULTAR:**
1. Lee texto RGB desde MySQL
2. Convierte texto a lista: ast.literal_eval()
3. Reconstruye imagen desde lista
4. Muestra imagen arriba
5. Muestra texto RGB formateado abajo

## Ejemplo Real

**Imagen de 640x480:**

**ANTES:**
- 1 registro en tabla imagenes
- 307,200 registros en tabla pixeles_rgb
- Total: 307,201 registros

**AHORA:**
- 1 registro en tabla imagenes_rgb
- Total: 1 registro (con texto largo)

**Velocidad:**
- Antes: 10-30 segundos para guardar
- Ahora: 1-2 segundos para guardar

## Como Usar

```powershell
python camara_mysql_rgb.py
```

1. Toma foto normalmente
2. Click "Guardar RGB" (mas rapido ahora)
3. Click "Ver Imagenes Guardadas"
4. Selecciona imagen
5. Click "Ver Imagen"
6. Veras:
   - Imagen arriba
   - Texto RGB completo abajo (con scroll)

## Consultas SQL Utiles

**Ver todas las imagenes:**
```sql
SELECT id, nombre, ancho, alto, fecha_registro 
FROM imagenes_rgb;
```

**Ver ID y primeros 100 caracteres del texto RGB:**
```sql
SELECT id, nombre, LEFT(imagen_texto_rgb, 100) as primeros_valores
FROM imagenes_rgb;
```

**Ver tamaño del texto guardado:**
```sql
SELECT id, nombre, LENGTH(imagen_texto_rgb) as tamaño_texto
FROM imagenes_rgb;
```

**Ver toda la imagen en texto:**
```sql
SELECT imagen_texto_rgb 
FROM imagenes_rgb 
WHERE id = 1;
```

## Diferencias Clave

| Aspecto | Version Anterior | Version Nueva |
|---------|-----------------|---------------|
| Registros por foto | 307,201 | 1 |
| Tiempo de guardado | 10-30 seg | 1-2 seg |
| Formato almacenado | Tabla pixeles separados | Texto plano |
| Visualizacion | Solo imagen | Imagen + texto |
| Facilidad consulta | Complejo (JOIN) | Simple (SELECT) |

## Ventajas del Nuevo Sistema

1. **Mas rapido:** Guardado instantaneo
2. **Mas simple:** 1 tabla, 1 registro
3. **Mas legible:** Puedes ver los valores RGB como texto
4. **Mejor para aprender:** Entiendes el formato RGB claramente
5. **Menos espacio:** No hay overhead de miles de registros

## Formato del Texto Guardado

```python
# En MySQL se guarda exactamente asi:
"[[[255,0,0],[0,255,0],[0,0,255]],[[255,255,0],[255,0,255],[0,255,255]]]"

# Que representa una imagen 2x3 (2 filas, 3 columnas):
# Fila 0: pixel rojo, pixel verde, pixel azul
# Fila 1: pixel amarillo, pixel magenta, pixel cian
```

## Notas Importantes

- Base de datos: `imagenes_rgb_db` (nueva, diferente a la anterior)
- Password MySQL: `abraham123`
- Carpeta imagenes: `imagenes_capturadas`
- El archivo PNG es solo respaldo
- La consulta reconstruye desde el texto en MySQL
- Todo en español sin acentos
