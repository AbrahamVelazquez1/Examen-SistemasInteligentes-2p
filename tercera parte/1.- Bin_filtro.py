import cv2
import numpy as np
from matplotlib import pyplot as plt

img = cv2.imread('segunda parte/imagenes/yo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

kernel = np.array([[0, -1, 0],
                   [-1, 4, -1],
                   [0, -1, 0]])

bordes = cv2.filter2D(gray, -1, kernel)

_, binary = cv2.threshold(bordes, 15, 255, cv2.THRESH_BINARY)

plt.subplot(221), plt.imshow(gray, cmap='gray'), plt.title('Grisota')
plt.subplot(222), plt.imshow(binary, cmap='gray'), plt.title('Binarizada')
plt.subplot(223), plt.imshow(bordes, cmap='gray'), plt.title('Bordes')

plt.show()