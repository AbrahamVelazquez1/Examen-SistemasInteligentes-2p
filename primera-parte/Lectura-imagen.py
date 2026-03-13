###Toda libreria en python se importa de la siguiente manera
### import cuando es directo
### from cuando es desde una carpeta

print ("hola")

import cv2 #para lectura de imagenes

imagen = cv2.imread('C:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/images/casa.png')

print(imagen.shape) 
print(imagen.dtype)
print(imagen.size)
print(imagen[50, 150])
cv2.imshow('Prueba: ', imagen)
cv2.waitKey(0)
cv2.destroyAllWindows()
