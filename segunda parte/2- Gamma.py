import cv2
import numpy as np
import matplotlib.pyplot as plt

def gammaCorrection(imagen, gamma):
    imgNorm = imagen / 255.0
    imgGamma = np.power(imgNorm, gamma)
    return np.uint8(imgGamma * 255)

imagen = cv2.imread('sistemas_inteligentes/S204/segunda parte/imagenes/Parque.jpg')
imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

gamma = 0.5
imagen_gamma = gammaCorrection(imagen, gamma)

imgRGB = cv2.cvtColor(imagen, cv2.COLOR_GRAY2RGB)
imgRGBgamma = gammaCorrection(imgRGB, gamma)

plt.subplot(221)
plt.imshow(imagen, cmap='gray')
plt.title('Imagen original gris')
plt.subplot(222)
plt.imshow(imagen_gamma, cmap='gray')
plt.title('Imagen gamma gris')

plt.subplot(223)
plt.imshow(imgRGB)
plt.title('Imagen original RGB')
plt.subplot(224)
plt.imshow(imgRGBgamma)
plt.title('Imagen gamma RGB')

plt.show()
