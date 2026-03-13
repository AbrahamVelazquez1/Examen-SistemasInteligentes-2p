import cv2
import numpy as np

captura = cv2.VideoCapture(0)

rBajo1 = np.array([0, 100, 20], np.uint8)
rBajo2 = np.array([175, 100, 20], np.uint8)

rAlto1 = np.array([0, 255, 255], np.uint8)
rAlto2 = np.array([179, 255, 255], np.uint8)

while True:
    ret, imagen = captura.read()
    
    if ret == True:
        imgHSV = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
        
        mask1 = cv2.inRange(imgHSV, rBajo1, rAlto1)
        mask2 = cv2.inRange(imgHSV, rBajo2, rAlto2)
        maskCompleta = cv2.add(mask1, mask2)
        maskPura = cv2.bitwise_and(imagen, imagen, mask=maskCompleta)
        
        cv2.imshow('Imagen cruda', imagen)
        cv2.imshow('Mascara roja', maskCompleta)
        cv2.imshow('Segmentacion de rojo', maskPura)
        
        # Salir con 'a'
        if cv2.waitKey(1) & 0xFF == ord('a'):
            break
    else:
        break
captura.release()
cv2.destroyAllWindows()