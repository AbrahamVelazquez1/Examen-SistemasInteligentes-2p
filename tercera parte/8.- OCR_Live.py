import cv2
import numpy as np
import easyocr

# Secciones iniciales
reader = easyocr.Reader(['en', 'es', 'fr'])
captura = cv2.VideoCapture(0)
kernel = np.ones((3, 3), np.uint8)

# Bucle principal
while True:
    ret, imagen = captura.read()
    if not ret:
        break

    gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Generación de imagen binaria necesaria para erode/dilate
    _, binary = cv2.threshold(blur, 127, 255, cv2.THRESH_BINARY_INV)

    erode = cv2.erode(binary, kernel, iterations=1)
    dilate = cv2.dilate(binary, kernel, iterations=1)

    # Procesamiento OCR
    textBin = reader.readtext(binary)
    textErode = reader.readtext(erode)
    textDilate = reader.readtext(dilate)

    print("Binaria:", [x[1] for x in textBin])
    print("Erode:", [x[1] for x in textErode])
    print("Dilate:", [x[1] for x in textDilate])

    # Visualización
    cv2.imshow('Video', imagen)
    cv2.imshow('Binaria', binary)
    cv2.imshow('Erosionada', erode)
    cv2.imshow('Dilatada', dilate)

    if cv2.waitKey(1) & 0xFF == ord('a'):
        break

# Finalización
captura.release()
cv2.destroyAllWindows()