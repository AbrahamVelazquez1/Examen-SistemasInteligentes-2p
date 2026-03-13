import cv2
import numpy as np
import os

# Obtener la ruta correcta del archivo
script_dir = os.path.dirname(os.path.abspath(__file__))
imagen_path = os.path.join(script_dir, 'yo.jpg')

# Cargar la imagen con validación
imagen = cv2.imread(imagen_path)

# Verificar que la imagen se cargó correctamente
if imagen is None:
    print(f"Error: No se pudo cargar la imagen desde {imagen_path}")
    print("Verifique que el archivo existe y es una imagen válida.")
    exit()

#########################################
rBajo1 = np.array([0, 100, 20], np.uint8)
rBajo2 = np.array([175, 100, 20], np.uint8)
rAlto1 = np.array([0, 255, 255], np.uint8)
rAlto2 = np.array([179, 255, 255], np.uint8)

#######################################

#En azul

aBajo = np.array([100, 100, 20], np.uint8)
aAlto = np.array([125, 255, 255], np.uint8)

########################################

#En verde

vBajo = np.array([35, 100, 20], np.uint8)
vAlto = np.array([85, 255, 255], np.uint8)

########################################

#En amarillo

abajo = np.array([15, 100, 20], np.uint8)
alto = np.array([35, 255, 255], np.uint8)

########################################

#En cyan

cbajo = np.array([85, 100, 20], np.uint8)
calto = np.array([100, 255, 255], np.uint8)

######################################

#En magenta

mbajo = np.array([145, 150, 50], np.uint8)
malto = np.array([165, 255, 255], np.uint8)

##############################################

#En blanco

bbajo = np.array([0, 0, 200], np.uint8)
balto = np.array([179, 20, 255], np.uint8)

##############################################

#En negro

nbajo = np.array([0, 0, 0], np.uint8)
nalto = np.array([179, 255, 30], np.uint8)

###############################################

#En piel

pielBajo = np.array([0, 30, 60], np.uint8)
pielAlto = np.array([20, 150, 255], np.uint8)

###############################################

imgHSV = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)

mask1 = cv2.inRange(imgHSV, rBajo1, rAlto1)
mask2 = cv2.inRange(imgHSV, rBajo2, rAlto2)

maskcompleta = cv2.add(mask1, mask2) #Binaria
maskPura = cv2.bitwise_and(imagen, imagen, mask=maskcompleta) #Lo pone en rojito

maskAzul = cv2.inRange(imgHSV, aBajo, aAlto)
maskPura2 = cv2.bitwise_and(imagen, imagen, mask=maskAzul) #Lo pone en azul

maskVerde = cv2.inRange(imgHSV, vBajo, vAlto)
maskPura3 = cv2.bitwise_and(imagen, imagen, mask=maskVerde) #Lo pone en verde

maskAmarillo = cv2.inRange(imgHSV, abajo, alto)
maskPura4 = cv2.bitwise_and(imagen, imagen, mask=maskAmarillo) #Lo pone en amarillo

maskCyan = cv2.inRange(imgHSV, cbajo, calto)
maskPura5 = cv2.bitwise_and(imagen, imagen, mask=maskCyan) #Lo pone en cyan

maskMagenta = cv2.inRange(imgHSV, mbajo, malto)
maskPura6 = cv2.bitwise_and(imagen, imagen, mask=maskMagenta) #Lo pone en magenta

maskBlanco = cv2.inRange(imgHSV, bbajo, balto)
maskPura7 = cv2.bitwise_and(imagen, imagen, mask=maskBlanco) #Lo pone en blanco

maskNegro = cv2.inRange(imgHSV, nbajo, nalto)
maskPura8 = cv2.bitwise_and(imagen, imagen, mask=maskNegro) #Lo pone en negro

maskPiel = cv2.inRange(imgHSV, pielBajo, pielAlto)
maskPura9 = cv2.bitwise_and(imagen, imagen, mask=maskPiel) #Lo pone en piel

cv2.imshow('Imagen Original', imagen)
cv2.imshow('Mascara Rojo', maskcompleta)
cv2.imshow('Rojo Segmentado', maskPura)
cv2.imshow('Mascara Azul', maskAzul)
cv2.imshow('Azul Segmentado', maskPura2)
cv2.imshow('Mascara Verde', maskVerde)
cv2.imshow('Verde Segmentado', maskPura3)
cv2.imshow('Mascara Amarillo', maskAmarillo)
cv2.imshow('Amarillo Segmentado', maskPura4)
cv2.imshow('Mascara Cyan', maskCyan)
cv2.imshow('Cyan Segmentado', maskPura5)
cv2.imshow('Mascara Magenta', maskMagenta)
cv2.imshow('Magenta Segmentado', maskPura6)
cv2.imshow('Mascara Blanco', maskBlanco)
cv2.imshow('Blanco Segmentado', maskPura7)
cv2.imshow('Mascara Negro', maskNegro)
cv2.imshow('Negro Segmentado', maskPura8)
cv2.imshow('Mascara Piel', maskPiel)
cv2.imshow('Piel Segmentado', maskPura9)

cv2.waitKey(0)
cv2.destroyAllWindows()