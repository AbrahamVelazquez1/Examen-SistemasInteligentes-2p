import cv2
captura = cv2.VideoCapture(0)
facesClass = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

while True:
    #ret boot True, false. la captura fue exitosa o erronea
    ret, imagen = captura.read()
    gray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

    caritas = facesClass.detectMultiScale(gray,
                                          scaleFactor=1.1,
                                          minNeighbors=5,
                                          minSize=(30, 30),
                                          maxSize=(1000, 1000))

    for (x, y, w, h) in caritas:
        cv2.rectangle(imagen, (x, y), (x + w, y + h), (0, 0, 255), 6)

    if ret == True:
        cv2.imshow('video',imagen)
        if cv2.waitKey(1) & 0xff == ord('a'): break
    else: break
captura.release()
cv2.destroyAllWindows()