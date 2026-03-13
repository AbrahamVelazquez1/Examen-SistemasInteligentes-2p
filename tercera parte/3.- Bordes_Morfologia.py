import cv2
import numpy as np
from matplotlib import pyplot as plt

img = cv2.imread('segunda parte/imagenes/yo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

kernel = np.array([[0, -1, 0],
                   [-1, 4, -1],
                   [0, -1, 0]])

bordes = cv2.filter2D(gray, -1, kernel)
_, binary = cv2.threshold(bordes, 20, 255, cv2.THRESH_BINARY)

kernel2 = np.ones((3,3), np.uint8)

# Use kernel2 for erosion and dilation
erosion = cv2.erode(binary, kernel2, iterations=1)
dilatacion = cv2.dilate(binary, kernel2, iterations=5)

# Correct subplot indices
plt.subplot(231), plt.imshow(gray, cmap='gray'), plt.title('Grisota')
plt.subplot(232), plt.imshow(binary, cmap='gray'), plt.title('Binarizada')
plt.subplot(233), plt.imshow(bordes, cmap='gray'), plt.title('Bordes')
plt.subplot(234), plt.imshow(erosion, cmap='gray'), plt.title('Erosionada')
plt.subplot(235), plt.imshow(dilatacion, cmap='gray'), plt.title('Dilatada')

plt.show()