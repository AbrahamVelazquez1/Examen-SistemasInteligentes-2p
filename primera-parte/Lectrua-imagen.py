###Toda libreria en python se importa de la siguiente manera
### import cuando es directo
### from cuando es desde una carpeta

print ("hola")

import cv2 #para lectura de imagenes

imagen = cv2.imread('C:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/images/casa.png')

print(imagen.shape)
print(imagen.dtype)

