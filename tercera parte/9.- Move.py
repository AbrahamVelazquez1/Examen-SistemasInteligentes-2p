import numpy as np
import cv2

video = cv2.VideoCapture(0)
i = 0

while True:
    ret, img = video.read()
    if ret == False: break

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) #Se convierte a gris

    if i == 20:
        Gray = gray
    if i > 20:
        dif = cv2.absdiff(gray, Gray) #Se obtiene la diferencia entre el primer frame y el actual
        _, binary = cv2.threshold(gray, 100, 255, cv2.THRESH_BINARY) #Se binariza la imagen de diferencia
        contorno, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE) #Se encuentran los contornos de la imagen binarizada

        for c in contorno:
            area = cv2.contourArea(c) #Si el área del contorno es mayor a 500, se dibuja un rectángulo alrededor del movimiento
            if area > 1000:
                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)

        cv2.imshow('Binario', binary)
        cv2.imshow('Motion blur', dif)

    cv2.imshow('ROI', img)            
    i = i + 1
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

video.release()




