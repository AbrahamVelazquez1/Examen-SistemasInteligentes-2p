import cv2

captura = cv2.VideoCapture(0)

while True:

	ret, imagen = captura.read()

	imagenGray = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
	imagenHSV = cv2.cvtColor(imagen, cv2.COLOR_BGR2HSV)
	imagenCBCR = cv2.cvtColor(imagen, cv2.COLOR_BGR2YCrCb)

	if ret ==  True:
		cv2.imshow('Video en vivo', imagen)
		cv2.imshow('Video gris: ', imagenGray)
		cv2.imshow('Video HSV: ', imagenHSV)
		cv2.imshow('Video YCrCb: ', imagenCBCR)

		# Salir con 'a'
		if cv2.waitKey(1) & 0xFF == ord('a'): break
	else: break
captura.release()
cv2.destroyAllWindows()




