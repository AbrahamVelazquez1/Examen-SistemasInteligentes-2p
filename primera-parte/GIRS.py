import matplotlib.pyplot as plt
import cv2
import numpy as np

imagen = cv2.imread('yo.jpg')
imagenrrgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

r = imagenrrgb[:,:,0]
g = imagenrrgb[:,:,1]
b = imagenrrgb[:,:,2]

gray = (r * 0.2989) + (g * 0.5870 + b * 0.114).astype(np.uint8)
gray = gray.astype(np.uint8)
print(gray)

cv2.imshow('Imagen cruda', imagen)
cv2.imshow('Canal Gris', gray)
cv2.waitKey(0)
cv2.destroyAllWindows()