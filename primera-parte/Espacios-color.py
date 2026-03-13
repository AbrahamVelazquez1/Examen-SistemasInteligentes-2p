import cv2 
import numpy as np

imagen = cv2.imread('yo.jpg')

imagenRGB = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
imagenGray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
imagenHSV = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
imagenCBCR = cv2.cvtColor(imagen, cv2.COLOR_BGR2YCrCb)

cv2.imshow('Imagen cruda', imagen)
cv2.imshow('Imagen gris: ', imagenGray)
cv2.imshow('Imagen HSV: ', imagenHSV)
cv2.imshow('Imagen YCrCb: ', imagenCBCR)

cv2.waitKey(0)
cv2.destroyAllWindows()