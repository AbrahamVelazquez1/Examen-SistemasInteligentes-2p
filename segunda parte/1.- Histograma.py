import cv2
import numpy as np
import matplotlib.pyplot as plt

####################################################

imagen = cv2.imread('sistemas_inteligentes/S204/segunda parte/imagenes/Parque.jpg')
imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
imgEQ = cv2.equalizeHist(imagen)

imagen2 = cv2.imread('sistemas_inteligentes/S204/segunda parte/imagenes/uni.png')
imagen2 = cv2.cvtColor(imagen2, cv2.COLOR_BGR2RGB)

####################################################

R = imagen2[:,:,0]
G = imagen2[:,:,1]
B = imagen2[:,:,2]

EqR = cv2.equalizeHist(R)
EqG = cv2.equalizeHist(G)
EqB = cv2.equalizeHist(B)

img2Eq = np.zeros_like(imagen2)
img2Eq[:,:,0] = EqR
img2Eq[:,:,1] = EqG
img2Eq[:,:,2] = EqB

####################################################

plt.subplot(221)
plt.imshow(imagen, cmap='gray')
plt.title('Imagen cruda')
plt.subplot(222)
plt.imshow(imgEQ, cmap='gray')
plt.title('Imagen gris ecualizada')

plt.subplot(223)
plt.imshow(imagen2)
plt.title('Imagen color cruda RGB')
plt.subplot(224)
plt.imshow(img2Eq)
plt.title('Imagen color ecualizada RGB')

plt.show()
cv2.waitKey(0)
cv2.destroyAllWindows()
