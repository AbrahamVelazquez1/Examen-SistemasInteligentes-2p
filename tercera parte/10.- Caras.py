import cv2
import numpy as np
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

faceClass = cv2.CascadeClassifier(os.path.join(script_dir, 'haarcascade_frontalface_default.xml'))

imagen = cv2.imread(os.path.join(script_dir, 'yo.jpg'))
gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

caritas = faceClass.detectMultiScale(gray, 
                                     scaleFactor=1.1,
                                     minNeighbors=5,
                                     minSize=(30, 30),
                                     maxSize=(1000, 1000))

for (x, y, w, h) in caritas:
    cv2.rectangle(imagen, (x, y), (x + w, y + h), (0, 255, 0), 3)

cv2.imshow('Caras', imagen)
cv2.waitKey(0)
cv2.destroyAllWindows()
                                     