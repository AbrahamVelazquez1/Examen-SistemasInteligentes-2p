import matplotib.pyplot ass plt
import cv2

imagen = cv2.imread('C:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/images/casa.png')
imagen = cv2.cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

r = imagen[:,:,0]
g = imagen[:,:,1]
b = imagen[:,:,2]

plt.figure(figsize=(10,4))

plt.subplot(1,4,2)
plt.imshow(imagen)
plt.title('imagen cruda')

