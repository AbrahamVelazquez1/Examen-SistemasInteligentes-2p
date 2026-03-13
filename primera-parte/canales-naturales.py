import matplotlib.pyplot as plt
import cv2
import numpy as np
imagen = cv2.imread('C:/Users/anton/Desktop/8vo cuatrimestre/sistemas_inteligentes/S204/images/casa.png')
imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

r = imagen[:,:,0]
g = imagen[:,:,0]
b = imagen[:,:,0]

RB = imagen[:,:,[0,2]] #MAGENTA
GB = imagen[:,:,[1,2]] #YELLOW
BR = imagen[:,:,[0,1]] #CYAN

###################################################
R = np.zeros_like(imagen)
R[:,:,0] = r
G = np.zeros_like(imagen)
G[:,:,1] = g
B = np.zeros_like(imagen)
B[:,:,2] = b
#######################################################

M = np.zeros_like(imagen)
M = [:,:,[0,2]] = RB

C = np.zeros_like(imagen)
C = [:,:,[1,2]] = GB

Y = np.zeros_like(imagen)
Y = [:,:,[0,1]] = BR

plt.figure(figsize=(10,8))

plt.subplot(3,3,1)
plt.imshow(imagen)
plt.title('imagen cruda')
plt.axis('off')

plt.subplot(3,3,2)
plt.imshow(R)
plt.title('canal R')
plt.axis('off')

plt.subplot(3,3,3)
plt.imshow(G)
plt.title('canal G')
plt.axis('off')

plt.subplot(3,3,4)
plt.imshow(B)
plt.title('canal B')
plt.axis('off')

plt.show()