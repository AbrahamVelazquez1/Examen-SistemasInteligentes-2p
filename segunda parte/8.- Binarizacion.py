import cv2
import numpy as np
from matplotlib import pyplot as plt

img = cv2.imread('imagenes/yo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# tODOS LOS PIXELES QUE ESTEN ARRIBA DEL >= 127 = 1
# PIXELES POR DEBAJO DE 127 = 0

# TRESHHOLD = BINARIZACION

_, binary = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)

plt.subplot(221), plt.imshow(gray, cmap='gray'), plt.title('Grisota')
plt.subplot(222), plt.imshow(binary, cmap='gray'), plt.title('Binarizada')
plt.show()