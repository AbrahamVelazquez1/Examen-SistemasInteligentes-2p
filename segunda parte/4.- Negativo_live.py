import cv2
import numpy as np

captura = cv2.VideoCapture(0)

while True:
    ret, imagen = captura.read()
    
    if ret == True:
        # Crear imagen en escala de grises
        imagenGray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
        
        # Aplicar negativo a la imagen en escala de grises
        imagenGrayNegativo = 255 - imagenGray
        
        # Aplicar negativo a la imagen RGB (BGR en OpenCV)
        # Separar los canales BGR
        B = imagen[:, :, 0]
        G = imagen[:, :, 1] 
        R = imagen[:, :, 2]
        
        # Aplicar negativo a cada canal
        Bn = 255 - B
        Gn = 255 - G
        Rn = 255 - R
        
        # Combinar los canales negativos
        imagenRGBNegativo = np.stack((Bn, Gn, Rn), axis=2)
        
        # Mostrar las ventanas
        cv2.imshow('Imagen Original', imagen)
        cv2.imshow('Imagen Gris', imagenGray)
        cv2.imshow('Negativo Gris', imagenGrayNegativo)
        cv2.imshow('Negativo RGB', imagenRGBNegativo)
        
        # Salir con 'a'
        if cv2.waitKey(1) & 0xFF == ord('a'):
            break
    else:
        break
captura.release()
cv2.destroyAllWindows()