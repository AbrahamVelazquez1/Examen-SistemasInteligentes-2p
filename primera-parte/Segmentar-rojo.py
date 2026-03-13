import cv2 
import numpy as np

imagen = cv2.imread('yo.jpg')

rBajo1 = np.array([0, 100, 20], np.uint8)
rBajo2 = np.array([175, 100, 20], np.uint8)

rAlto1 = np.array([10, 255, 255], np.uint8)
rAlto2 = np.array([179, 255, 255], np.uint8)


imgHSV = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)

mask1 = cv2.inRange(imgHSV, rBajo1, rAlto1)
mask2 = cv2.inRange(imgHSV, rBajo2, rAlto2)
maskCompleta = cv2.add(mask1, mask2)
maskPura = cv2.bitwise_and(imagen, imagen, mask = maskCompleta)

cv2.imshow('Imagen cruda', imagen)
cv2.imshow('Mascara roja ', maskCompleta)
cv2.imshow('Segmentacion de rojo', maskPura)

cv2.waitKey(0)
cv2.destroyAllWindows()
