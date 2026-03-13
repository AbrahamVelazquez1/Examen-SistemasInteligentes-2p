# APUNTES DE PROCESAMIENTO DE IMAGENES
# SISTEMAS INTELIGENTES - PRIMERA PARCIAL

---

## TABLA DE CONTENIDO

1. Fundamentos de Procesamiento de Imagenes
2. Espacios de Color
3. Histogramas y Ecualizacion
4. Correccion Gamma
5. Negativo de Imagenes
6. Kernels y Convolucion
7. Filtros Pasa Baja
8. Filtros Pasa Alta
9. Aplicaciones Practicas

---

## 1. FUNDAMENTOS DE PROCESAMIENTO DE IMAGENES

### Que es una imagen digital

Una imagen digital es una matriz de numeros donde cada elemento representa un pixel. Cada pixel tiene valores que representan su intensidad o color.

### Propiedades basicas

**Dimensiones de una imagen:**
- Alto: numero de filas (pixeles verticalmente)
- Ancho: numero de columnas (pixeles horizontalmente)  
- Canales: numero de componentes de color (1 para grises, 3 para color)

**Tipos de datos:**
- uint8: valores de 0 a 255 (mas comun)
- float32: valores decimales de 0.0 a 1.0
- uint16: valores de 0 a 65535

### Librerias principales

**OpenCV (cv2):**
- Lectura y escritura de imagenes
- Conversion entre espacios de color
- Aplicacion de filtros y transformaciones
- Procesamiento de video en tiempo real

**NumPy (np):**
- Operaciones matematicas con matrices
- Manipulacion de arrays multidimensionales
- Operaciones vectorizadas rapidas

**Matplotlib (plt):**
- Visualizacion de imagenes
- Graficas de histogramas
- Comparacion de resultados

### Lectura y visualizacion

```python
import cv2
import numpy as np
import matplotlib.pyplot as plt

# Leer imagen
imagen = cv2.imread('ruta/archivo.jpg')

# Ver propiedades
print(imagen.shape)    # (alto, ancho, canales)
print(imagen.dtype)    # tipo de dato
print(imagen.size)     # total de pixeles

# Mostrar con OpenCV
cv2.imshow('Ventana', imagen)
cv2.waitKey(0)
cv2.destroyAllWindows()

# Mostrar con Matplotlib
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
plt.imshow(imagen_rgb)
plt.title('Mi Imagen')
plt.axis('off')
plt.show()
```

---

## 2. ESPACIOS DE COLOR

### Por que son importantes

Diferentes espacios de color representan la informacion de manera distinta. Algunos son mejores para ciertas tareas como deteccion de objetos, segmentacion, o compresion.

### BGR (Blue-Green-Red)

**Caracteristicas:**
- Formato por defecto de OpenCV
- Similar a RGB pero con canales invertidos
- Cada canal tiene valores de 0 a 255

**Uso:**
```python
b = imagen[:,:,0]  # Canal azul
g = imagen[:,:,1]  # Canal verde
r = imagen[:,:,2]  # Canal rojo
```

### RGB (Red-Green-Red)

**Caracteristicas:**
- Mas intuitivo para humanos
- Usado en displays y monitores
- Necesita conversion desde BGR

**Conversion:**
```python
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
```

### Escala de Grises

**Caracteristicas:**
- Un solo canal de intensidad
- Reduce complejidad computacional
- Valores de 0 (negro) a 255 (blanco)

**Conversion:**
```python
imagen_gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
```

**Formula de conversion:**
```
Gray = 0.299 * R + 0.587 * G + 0.114 * B
```

Los coeficientes reflejan la sensibilidad del ojo humano a cada color.

### HSV (Hue-Saturation-Value)

**Componentes:**
- Hue (Matiz): tipo de color (0-179 en OpenCV)
- Saturation (Saturacion): pureza del color (0-255)
- Value (Valor): brillo (0-255)

**Ventajas:**
- Excelente para deteccion de colores especificos
- Separa color de iluminacion
- Menos sensible a cambios de luz

**Conversion:**
```python
imagen_hsv = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
```

**Rangos de colores comunes:**
- Rojo: H=[0-10, 170-180], S=[100-255], V=[50-255]
- Azul: H=[100-130], S=[50-255], V=[50-255]
- Verde: H=[40-80], S=[50-255], V=[50-255]
- Amarillo: H=[20-40], S=[100-255], V=[100-255]

### YCrCb

**Componentes:**
- Y: luminancia (brillo)
- Cr: componente rojo
- Cb: componente azul

**Usos:**
- Compresion de video (JPEG, MPEG)
- Deteccion de piel
- Separacion de color y luminancia

---

## 3. HISTOGRAMAS Y ECUALIZACION

### Que es un histograma

Un histograma es una representacion grafica de la distribucion de intensidades de pixeles en una imagen.

**Caracteristicas:**
- Eje X: valores de intensidad (0-255)
- Eje Y: frecuencia (numero de pixeles)
- Ayuda a entender el contraste y brillo

### Calcular histograma

```python
# Para escala de grises
hist = cv2.calcHist([imagen_gray], [0], None, [256], [0, 256])

# Graficar
plt.plot(hist)
plt.xlabel('Intensidad')
plt.ylabel('Frecuencia')
plt.title('Histograma')
plt.show()
```

### Ecualizacion de histograma

**Objetivo:**
Mejorar el contraste distribuyendo las intensidades de manera uniforme.

**Para escala de grises:**
```python
imagen_gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
imagen_ecualizada = cv2.equalizeHist(imagen_gray)
```

**Para imagenes a color:**
```python
# Opcion 1: Canal por canal en RGB
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
r_eq = cv2.equalizeHist(imagen_rgb[:,:,0])
g_eq = cv2.equalizeHist(imagen_rgb[:,:,1])
b_eq = cv2.equalizeHist(imagen_rgb[:,:,2])
imagen_eq = np.stack((r_eq, g_eq, b_eq), axis=2)

# Opcion 2: Solo canal V en HSV (mejor resultado)
imagen_hsv = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
imagen_hsv[:,:,2] = cv2.equalizeHist(imagen_hsv[:,:,2])
imagen_eq = cv2.cvtColor(imagen_hsv, cv2.COLOR_HSV2BGR)
```

**Cuando usar:**
- Imagenes con bajo contraste
- Imagenes muy oscuras o muy claras
- Mejorar visibilidad de detalles

---

## 4. CORRECCION GAMMA

### Que es gamma

La correccion gamma ajusta la luminosidad de manera no lineal usando una funcion de potencia.

**Formula:**
```
salida = entrada ^ gamma
```

**Efectos:**
- Gamma < 1: imagen mas brillante
- Gamma = 1: sin cambios
- Gamma > 1: imagen mas oscura

### Implementacion

```python
def aplicar_gamma(imagen, gamma):
    # Crear tabla de busqueda
    tabla = np.array([((i / 255.0) ** gamma) * 255 
                     for i in range(256)]).astype("uint8")
    # Aplicar tabla
    return cv2.LUT(imagen, tabla)

# Uso
gamma = 0.5  # Valores tipicos: 0.3 a 3.0
imagen_gamma = aplicar_gamma(imagen, gamma)
```

**Alternativa con NumPy:**
```python
def correccion_gamma(imagen, gamma):
    imagen_norm = imagen / 255.0
    imagen_gamma = np.power(imagen_norm, gamma)
    return np.uint8(imagen_gamma * 255)
```

### Aplicaciones

- Compensar monitores con diferente brillo
- Ajustar imagenes muy oscuras o claras
- Preprocesamiento para deteccion de objetos
- Mejorar contraste en areas especificas

---

## 5. NEGATIVO DE IMAGENES

### Concepto

Inversion de intensidades donde pixeles oscuros se vuelven claros y viceversa.

**Formula:**
```
negativo = 255 - pixel_original
```

### Implementacion

**Para escala de grises:**
```python
imagen_gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
negativo = 255 - imagen_gray
```

**Para color:**
```python
negativo = 255 - imagen
```

**Por canales separados:**
```python
r = 255 - imagen[:,:,0]
g = 255 - imagen[:,:,1]
b = 255 - imagen[:,:,2]
negativo = np.stack((r, g, b), axis=2)
```

### Aplicaciones

- Visualizacion de rayos X y documentos antiguos
- Deteccion de caracteristicas invertidas
- Efectos artisticos
- Preprocesamiento en algunas tareas de vision

---

## 6. KERNELS Y CONVOLUCION

### Que es un kernel

Un kernel (o mascara) es una matriz pequena de numeros que se desliza sobre la imagen para aplicar una operacion matematica.

**Caracteristicas:**
- Tamano tipico: 3x3, 5x5, 7x7
- Centro del kernel se alinea con cada pixel
- Produce una imagen de salida transformada

### Proceso de convolucion

La convolucion es la operacion de aplicar un kernel a una imagen.

**Pasos:**
1. Colocar centro del kernel sobre un pixel
2. Multiplicar valores del kernel por pixeles correspondientes
3. Sumar todos los productos
4. El resultado es el nuevo valor del pixel
5. Repetir para todos los pixeles

**Ejemplo matematico:**

```
Imagen 5x5:          Kernel 3x3:       
10 20 30 40 50       1  0 -1
15 25 35 45 55       2  0 -2
20 30 40 50 60       1  0 -1
25 35 45 55 65
30 40 50 60 70

Convolucion en pixel central (40):
Resultado = (10*1 + 20*0 + 30*-1 +
             15*2 + 25*0 + 35*-2 +
             20*1 + 30*0 + 40*-1)
          = 10 + 0 - 30 + 30 + 0 - 70 + 20 + 0 - 40
          = -80
```

### Aplicar convolucion en OpenCV

```python
# Definir kernel
kernel = np.array([[-1, -1, -1],
                   [-1,  8, -1],
                   [-1, -1, -1]])

# Aplicar convolucion
imagen_filtrada = cv2.filter2D(imagen, -1, kernel)
```

### Tipos de bordes

Al aplicar kernels en los bordes de la imagen, se necesita manejar pixeles fuera de los limites.

**Metodos comunes:**
- BORDER_CONSTANT: rellenar con valor constante (0)
- BORDER_REPLICATE: replicar pixel del borde
- BORDER_REFLECT: reflejar pixeles
- BORDER_WRAP: envolver desde el otro lado

```python
resultado = cv2.filter2D(imagen, -1, kernel, 
                        borderType=cv2.BORDER_REFLECT)
```

---

## 7. FILTROS PASA BAJA

### Concepto

Los filtros pasa baja permiten pasar frecuencias bajas (cambios suaves) y bloquean frecuencias altas (cambios bruscos como bordes y ruido).

**Efectos:**
- Suavizado de la imagen
- Reduccion de ruido
- Difuminado (blur)

### Filtro de media (promedio)

Cada pixel se reemplaza por el promedio de sus vecinos.

**Kernel 3x3:**
```
1/9 * [1 1 1]
      [1 1 1]
      [1 1 1]
```

**Implementacion:**
```python
# Opcion 1: Con kernel manual
kernel_media = np.ones((5,5), np.float32) / 25
imagen_media = cv2.filter2D(imagen, -1, kernel_media)

# Opcion 2: Funcion de OpenCV
imagen_blur = cv2.blur(imagen, (5, 5))
```

**Parametros:**
- Tamano del kernel: mas grande = mas suavizado
- Forma: cuadrada, rectangular, circular

**Ventajas:**
- Simple y rapido
- Reduce ruido efectivamente

**Desventajas:**
- Difumina bordes importantes
- No preserva detalles

### Filtro Gaussiano

Usa una distribucion gaussiana para ponderar los pixeles vecinos. Los pixeles mas cercanos tienen mas peso.

**Formula 2D:**
```
G(x,y) = (1 / (2*pi*sigma^2)) * exp(-(x^2 + y^2) / (2*sigma^2))
```

**Kernel Gaussiano 3x3 (aproximado):**
```
1/16 * [1 2 1]
       [2 4 2]
       [1 2 1]
```

**Implementacion:**
```python
# sigma controla cuanto suavizado
imagen_gaussian = cv2.GaussianBlur(imagen, (5, 5), sigmaX=1.0)

# Kernel mas grande para mas suavizado
imagen_gaussian = cv2.GaussianBlur(imagen, (9, 9), sigmaX=2.0)
```

**Parametros:**
- Tamano del kernel: debe ser impar (3, 5, 7, 9...)
- sigmaX: desviacion estandar en direccion X
- sigmaY: desviacion estandar en direccion Y (si es 0, usa sigmaX)

**Ventajas:**
- Mejor preservacion de bordes que filtro de media
- Reduce ruido gaussiano efectivamente
- Suavizado mas natural

**Aplicaciones:**
- Preprocesamiento antes de deteccion de bordes
- Reduccion de ruido en imagenes
- Creacion de efectos artisticos

### Filtro de mediana

Reemplaza cada pixel por la mediana de sus vecinos (no es estrictamente una convolucion).

**Implementacion:**
```python
# El tamano debe ser impar
imagen_mediana = cv2.medianBlur(imagen, 5)
```

**Ventajas:**
- Excelente para ruido de sal y pimienta
- Preserva bordes mejor que filtros de media
- No introduce nuevos valores

**Desventajas:**
- Mas lento que filtros lineales
- Puede eliminar detalles pequenos

### Filtro bilateral

Suaviza preservando bordes. Considera tanto la distancia espacial como la diferencia de intensidad.

**Implementacion:**
```python
# d: diametro del vecindario
# sigmaColor: filtro en espacio de color
# sigmaSpace: filtro en espacio de coordenadas
imagen_bilateral = cv2.bilateralFilter(imagen, d=9, 
                                      sigmaColor=75, 
                                      sigmaSpace=75)
```

**Ventajas:**
- Excelente preservacion de bordes
- Suaviza areas uniformes
- Ideal para reduccion de ruido manteniendo detalles

**Desventajas:**
- Mas lento que otros filtros
- Parametros mas dificiles de ajustar

### Comparacion de filtros pasa baja

```python
import cv2
import matplotlib.pyplot as plt

# Leer imagen con ruido
imagen = cv2.imread('imagen_ruidosa.jpg')
imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

# Aplicar diferentes filtros
blur_media = cv2.blur(imagen_rgb, (5, 5))
blur_gaussian = cv2.GaussianBlur(imagen_rgb, (5, 5), 1.0)
blur_mediana = cv2.medianBlur(imagen_rgb, 5)
blur_bilateral = cv2.bilateralFilter(imagen_rgb, 9, 75, 75)

# Mostrar comparacion
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes[0,0].imshow(imagen_rgb)
axes[0,0].set_title('Original')
axes[0,1].imshow(blur_media)
axes[0,1].set_title('Filtro Media')
axes[0,2].imshow(blur_gaussian)
axes[0,2].set_title('Filtro Gaussiano')
axes[1,0].imshow(blur_mediana)
axes[1,0].set_title('Filtro Mediana')
axes[1,1].imshow(blur_bilateral)
axes[1,1].set_title('Filtro Bilateral')
plt.tight_layout()
plt.show()
```

---

## 8. FILTROS PASA ALTA

### Concepto

Los filtros pasa alta permiten pasar frecuencias altas (cambios bruscos como bordes) y bloquean frecuencias bajas (areas uniformes).

**Efectos:**
- Realce de bordes
- Deteccion de cambios bruscos
- Acentuacion de detalles

### Filtro Laplaciano

Detecta bordes en todas las direcciones calculando la segunda derivada.

**Kernels comunes:**

Kernel 1 (4-conectado):
```
[ 0  1  0]
[ 1 -4  1]
[ 0  1  0]
```

Kernel 2 (8-conectado):
```
[ 1  1  1]
[ 1 -8  1]
[ 1  1  1]
```

**Implementacion:**
```python
# Opcion 1: Funcion de OpenCV
laplaciano = cv2.Laplacian(imagen_gray, cv2.CV_64F)
laplaciano = np.uint8(np.absolute(laplaciano))

# Opcion 2: Con kernel manual
kernel_laplaciano = np.array([[0,  1, 0],
                              [1, -4, 1],
                              [0,  1, 0]])
laplaciano = cv2.filter2D(imagen_gray, -1, kernel_laplaciano)
```

**Caracteristicas:**
- Sensible a ruido
- No proporciona direccion del borde
- Deteccion isotropica (todas direcciones igual)

### Operador Sobel

Calcula el gradiente de la imagen en direcciones X e Y por separado.

**Kernels Sobel:**

Sobel X (bordes verticales):
```
[-1  0  1]
[-2  0  2]
[-1  0  1]
```

Sobel Y (bordes horizontales):
```
[-1 -2 -1]
[ 0  0  0]
[ 1  2  1]
```

**Implementacion:**
```python
# Gradientes en X e Y
sobelx = cv2.Sobel(imagen_gray, cv2.CV_64F, 1, 0, ksize=3)
sobely = cv2.Sobel(imagen_gray, cv2.CV_64F, 0, 1, ksize=3)

# Magnitud del gradiente
magnitud = np.sqrt(sobelx**2 + sobely**2)
magnitud = np.uint8(magnitud)

# Direccion del gradiente
direccion = np.arctan2(sobely, sobelx)

# Combinacion absoluta
sobelx_abs = cv2.convertScaleAbs(sobelx)
sobely_abs = cv2.convertScaleAbs(sobely)
sobel_combinado = cv2.addWeighted(sobelx_abs, 0.5, sobely_abs, 0.5, 0)
```

**Parametros:**
- ksize: tamano del kernel (1, 3, 5, 7...)
- dx: orden de la derivada en X
- dy: orden de la derivada en Y

### Operador Scharr

Mejora del Sobel con mejor precision en la deteccion de bordes.

**Kernels Scharr:**

Scharr X:
```
[-3   0   3]
[-10  0  10]
[-3   0   3]
```

Scharr Y:
```
[-3  -10  -3]
[ 0    0   0]
[ 3   10   3]
```

**Implementacion:**
```python
scharrx = cv2.Scharr(imagen_gray, cv2.CV_64F, 1, 0)
scharry = cv2.Scharr(imagen_gray, cv2.CV_64F, 0, 1)

# Magnitud
magnitud = np.sqrt(scharrx**2 + scharry**2)
magnitud = np.uint8(magnitud)
```

### Algoritmo de Canny

Detector de bordes multi-etapa que produce bordes delgados y bien definidos.

**Pasos del algoritmo:**
1. Reduccion de ruido con filtro Gaussiano
2. Calculo del gradiente con Sobel
3. Supresion no maxima (adelgazar bordes)
4. Umbral de histeresis (dos umbrales)

**Implementacion:**
```python
# threshold1: umbral inferior
# threshold2: umbral superior
# Relacion recomendada: 1:2 o 1:3
bordes_canny = cv2.Canny(imagen_gray, threshold1=50, threshold2=150)

# Con suavizado previo
imagen_blur = cv2.GaussianBlur(imagen_gray, (5, 5), 1.0)
bordes_canny = cv2.Canny(imagen_blur, 50, 150)
```

**Parametros:**
- threshold1: umbral inferior (bordes debiles)
- threshold2: umbral superior (bordes fuertes)
- apertureSize: tamano del kernel Sobel (3, 5, 7)
- L2gradient: si True, usa formula mas precisa

**Ventajas:**
- Bordes muy delgados (1 pixel)
- Menos sensible a ruido
- Resultados mas limpios

### Realce de bordes (Sharpening)

Combina la imagen original con un filtro pasa alta para acentuar detalles.

**Formula:**
```
imagen_realzada = imagen_original + k * (imagen_original - imagen_suavizada)
```

Donde k es el factor de realce.

**Implementacion:**

Metodo 1 - Kernel de realce:
```python
kernel_sharpen = np.array([[ 0, -1,  0],
                           [-1,  5, -1],
                           [ 0, -1,  0]])
imagen_sharp = cv2.filter2D(imagen, -1, kernel_sharpen)
```

Metodo 2 - Unsharp masking:
```python
# Suavizar imagen
gaussian = cv2.GaussianBlur(imagen, (5, 5), 1.0)

# Restar del original y sumar de nuevo
unsharp_mask = cv2.addWeighted(imagen, 1.5, gaussian, -0.5, 0)
```

Metodo 3 - Laplaciano manual:
```python
# Obtener bordes
laplaciano = cv2.Laplacian(imagen, cv2.CV_64F)
laplaciano = np.uint8(np.absolute(laplaciano))

# Sumar a la original
imagen_sharp = cv2.add(imagen, laplaciano)
```

### Comparacion de filtros pasa alta

```python
# Leer imagen en escala de grises
imagen = cv2.imread('imagen.jpg', 0)

# Aplicar diferentes filtros
laplaciano = cv2.Laplacian(imagen, cv2.CV_64F)
laplaciano = np.uint8(np.absolute(laplaciano))

sobelx = cv2.Sobel(imagen, cv2.CV_64F, 1, 0, ksize=3)
sobely = cv2.Sobel(imagen, cv2.CV_64F, 0, 1, ksize=3)
sobel = cv2.addWeighted(cv2.convertScaleAbs(sobelx), 0.5,
                       cv2.convertScaleAbs(sobely), 0.5, 0)

canny = cv2.Canny(imagen, 50, 150)

kernel_sharp = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
realzado = cv2.filter2D(imagen, -1, kernel_sharp)

# Visualizar
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes[0,0].imshow(imagen, cmap='gray')
axes[0,0].set_title('Original')
axes[0,1].imshow(laplaciano, cmap='gray')
axes[0,1].set_title('Laplaciano')
axes[0,2].imshow(sobel, cmap='gray')
axes[0,2].set_title('Sobel')
axes[1,0].imshow(canny, cmap='gray')
axes[1,0].set_title('Canny')
axes[1,1].imshow(realzado, cmap='gray')
axes[1,1].set_title('Realzado')
plt.tight_layout()
plt.show()
```

---

## 9. APLICACIONES PRACTICAS

### Reduccion de ruido en imagenes

```python
# Combinar filtros para mejor resultado
imagen = cv2.imread('imagen_ruidosa.jpg')

# Paso 1: Filtro bilateral para reducir ruido manteniendo bordes
denoised = cv2.bilateralFilter(imagen, 9, 75, 75)

# Paso 2: Suavizado gaussiano suave adicional
denoised = cv2.GaussianBlur(denoised, (3, 3), 0.5)

cv2.imshow('Original', imagen)
cv2.imshow('Sin Ruido', denoised)
cv2.waitKey(0)
cv2.destroyAllWindows()
```

### Mejora de contraste y detalle

```python
# Pipeline completo
imagen = cv2.imread('imagen.jpg')
imagen_gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

# 1. Ecualizacion para mejor contraste
equalizada = cv2.equalizeHist(imagen_gray)

# 2. Reduccion de ruido
sin_ruido = cv2.GaussianBlur(equalizada, (3, 3), 0.5)

# 3. Realce de bordes
kernel_sharp = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
mejorada = cv2.filter2D(sin_ruido, -1, kernel_sharp)

plt.figure(figsize=(12, 4))
plt.subplot(1, 3, 1), plt.imshow(imagen_gray, cmap='gray'), plt.title('Original')
plt.subplot(1, 3, 2), plt.imshow(sin_ruido, cmap='gray'), plt.title('Ecualizada + Denoised')
plt.subplot(1, 3, 3), plt.imshow(mejorada, cmap='gray'), plt.title('Mejorada')
plt.show()
```

### Deteccion de bordes robusta

```python
# Pipeline de deteccion de bordes
imagen = cv2.imread('imagen.jpg', 0)

# 1. Reducir ruido primero
blur = cv2.GaussianBlur(imagen, (5, 5), 1.4)

# 2. Aplicar Canny
bordes = cv2.Canny(blur, 50, 150)

# 3. Dilatar para conectar bordes fragmentados
kernel = np.ones((3,3), np.uint8)
bordes_dilatados = cv2.dilate(bordes, kernel, iterations=1)

# 4. Cerrar huecos
bordes_cerrados = cv2.morphologyEx(bordes_dilatados, cv2.MORPH_CLOSE, kernel)

plt.figure(figsize=(15, 5))
plt.subplot(1, 4, 1), plt.imshow(imagen, cmap='gray'), plt.title('Original')
plt.subplot(1, 4, 2), plt.imshow(blur, cmap='gray'), plt.title('Suavizada')
plt.subplot(1, 4, 3), plt.imshow(bordes, cmap='gray'), plt.title('Canny')
plt.subplot(1, 4, 4), plt.imshow(bordes_cerrados, cmap='gray'), plt.title('Procesada')
plt.show()
```

### Procesamiento en tiempo real

```python
import cv2

# Capturar video
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Convertir a escala de grises
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Aplicar filtro gaussiano
    blur = cv2.GaussianBlur(gray, (5, 5), 1.0)
    
    # Detectar bordes con Canny
    edges = cv2.Canny(blur, 50, 150)
    
    # Realzar imagen
    kernel_sharp = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    sharp = cv2.filter2D(gray, -1, kernel_sharp)
    
    # Mostrar resultados
    cv2.imshow('Original', frame)
    cv2.imshow('Bordes', edges)
    cv2.imshow('Realzado', sharp)
    
    # Salir con 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

---

## RESUMEN DE CONCEPTOS CLAVE

### Filtros Pasa Baja

**Objetivo:** Suavizar, reducir ruido
**Metodos:**
- Filtro de media: simple, rapido
- Filtro gaussiano: mejor preservacion de bordes
- Filtro de mediana: excelente para ruido sal y pimienta
- Filtro bilateral: preserva bordes, reduce ruido

**Cuando usar:**
- Imagen con mucho ruido
- Preprocesamiento antes de deteccion
- Efectos de difuminado

### Filtros Pasa Alta

**Objetivo:** Realzar bordes, detectar cambios
**Metodos:**
- Laplaciano: todas las direcciones
- Sobel: gradientes direccionales
- Scharr: mejor precision que Sobel
- Canny: bordes delgados y limpios
- Sharpening: acentuar detalles

**Cuando usar:**
- Deteccion de bordes
- Segmentacion de objetos
- Realce de detalles
- Analisis de texturas

### Parametros importantes

**Tamano del kernel:**
- Mas grande: efecto mas fuerte
- Debe ser impar (3, 5, 7, 9...)

**Sigma en gaussiano:**
- Controla el ancho de la campana
- Mas grande: mas suavizado

**Umbrales en Canny:**
- threshold1: detecta bordes debiles
- threshold2: detecta bordes fuertes
- Relacion tipica: 1:2 o 1:3

---

## FORMULAS Y CONCEPTOS MATEMATICOS

### Convolucion 2D

```
(I * K)[x,y] = suma suma I[x-i, y-j] * K[i,j]
                i   j
```

Donde:
- I es la imagen
- K es el kernel
- * es el operador de convolucion

### Gradiente de imagen

```
Gradiente = sqrt(Gx^2 + Gy^2)
Direccion = arctan2(Gy, Gx)
```

Donde:
- Gx es el gradiente en X (Sobel X)
- Gy es el gradiente en Y (Sobel Y)

### Funcion Gaussiana 2D

```
G(x,y) = (1 / (2*pi*sigma^2)) * exp(-(x^2 + y^2) / (2*sigma^2))
```

Donde:
- sigma es la desviacion estandar
- x, y son las coordenadas respecto al centro

### Laplaciano

```
Laplaciano = d2I/dx2 + d2I/dy2
```

Segunda derivada en ambas direcciones.

---

## CONSEJOS PARA EL EXAMEN

### Preguntas teoricas comunes

1. Diferencia entre filtros pasa baja y pasa alta
2. Como funciona la convolucion
3. Ventajas y desventajas de cada filtro
4. Cuando usar cada espacio de color
5. Aplicaciones practicas de cada tecnica

### Preguntas practicas comunes

1. Implementar un filtro desde cero
2. Comparar resultados de diferentes filtros
3. Elegir parametros apropiados
4. Pipeline completo de procesamiento
5. Deteccion de bordes en tiempo real

### Que estudiar

- Kernels de cada filtro
- Formulas basicas de convolucion
- Parametros y sus efectos
- Ventajas y desventajas de cada metodo
- Aplicaciones practicas

### Tips de codificacion

- Siempre verificar tipo de dato (uint8, float)
- Normalizar valores al rango correcto
- Manejar bordes apropiadamente
- Convertir espacios de color correctamente
- Visualizar resultados intermedios

---

## BIBLIOGRAFIA Y RECURSOS

### Libros recomendados

- Digital Image Processing - Gonzalez y Woods
- Learning OpenCV - Bradski y Kaehler
- Computer Vision Algorithms and Applications - Szeliski

### Documentacion oficial

- OpenCV Python Tutorials: docs.opencv.org
- NumPy Documentation: numpy.org/doc
- Matplotlib Documentation: matplotlib.org

### Recursos en linea

- OpenCV Python Tutorials
- PyImageSearch Blog
- Towards Data Science
- YouTube: sentdex, Tech With Tim

---

FIN DE APUNTES

Estudia estos conceptos practicando con diferentes imagenes y experimentando con los parametros. La mejor forma de aprender es implementando y visualizando los resultados.

Buena suerte en tu examen!
