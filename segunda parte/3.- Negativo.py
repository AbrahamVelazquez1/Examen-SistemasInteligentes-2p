import cv2
import numpy as np  
import matplotlib.pyplot as plt

imagen = cv2.imread('C:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/segunda parte/imagenes/yo.jpg')

imagenGray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY) #Gris
imgRGB = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB) #RGB

### Convertir gris en negativo

imagenGrayN = 255 - imagenGray

### RGB Negativo
R = imgRGB[:, :, 0]
G = imgRGB[:, :, 1]
B = imgRGB[:, :, 2]

Rn = 255 - R
Gn = 255 - G
Bn = 255 - B

imgRGBN = np.stack((Rn, Gn, Bn))

# Mostrar imagenes

plt.subplot(221), plt.imshow(imagenGray, cmap='gray')
plt.title('Imagen original Gris')
plt.subplot(222), plt.imshow(imagenGrayN, cmap='gray')
plt.title('Imagen Gris Negativo')

plt.subplot(223), plt.imshow(imgRGB)
plt.title('Imagen original RGB')
plt.subplot(224), plt.imshow(imgRGBN)
plt.title('Imagen RGB Negativo')

plt.show()