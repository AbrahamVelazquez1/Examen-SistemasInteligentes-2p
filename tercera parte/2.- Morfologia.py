import cv2
import numpy as np
from matplotlib import pyplot as plt

img = cv2.imread('segunda parte/imagenes/yo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# tODOS LOS PIXELES QUE ESTEN ARRIBA DEL >= 127 = 1
# PIXELES POR DEBAJO DE 127 = 0

# TRESHHOLD = BINARIZACION

_, binary = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)

kernel = np.ones((3,3), np.uint8)

erosion = cv2.erode(binary, kernel, iterations=5)
dilatacion = cv2.dilate(binary, kernel, iterations=5)

plt.subplot(221), plt.imshow(gray, cmap='gray'), plt.title('Grisota')
plt.subplot(222), plt.imshow(binary, cmap='gray'), plt.title('Binarizada')
plt.subplot(223), plt.imshow(erosion, cmap='gray'), plt.title('Erosionada')
plt.subplot(224), plt.imshow(dilatacion, cmap='gray'), plt.title('Dilatada')

plt.show()