import cv2
import face_recognition

image = face_recognition.load_image_file("LoginFaceID/yo.jpg")
face_loc = face_recognition.face_locations(image)[0]
#print("localización de rostros: ", face_loc)

face_image_encodings = face_recognition.face_encodings(image, known_face_locations=[face_loc])[0]
#print("codificación de rostros: ", face_image_encodings)

#cv2.rectangle(image, (face_loc[3], face_loc[0]), (face_loc[1], face_loc[2]), (0, 255, 0))
#cv2.imshow("Image", image)
#cv2.waitKey(0)
#cv2.destroyAllWindows()


######################################################################################
# Video Streaming
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
frame_count = 0
process_every = 3  # Procesar cada 3 frames
face_locations = []
result = [False]
text = ""
color = (50, 50, 255)

while True:
     ret, frame = cap.read()
     if ret == False: break
     frame = cv2.flip(frame, 1)
     
     # Solo procesar cada N frames
     if frame_count % process_every == 0:
          # Reducir tamaño para procesamiento más rápido
          small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
          rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
          face_locations = face_recognition.face_locations(rgb_small)
          
          if face_locations != []:
               for face_location in face_locations:
                    face_frame_encodings = face_recognition.face_encodings(rgb_small, known_face_locations=[face_location])[0]
                    result = face_recognition.compare_faces([face_image_encodings], face_frame_encodings)
                    print("Result:", result)
                    if result[0] == True:
                         text = "Abraham"
                         color = (125, 220, 0)
                    else:
                         text = "Desconocid@"
                         color = (50, 50, 255)
     
     frame_count += 1
     
     # Dibujar resultados (escalar coordenadas x4)
     for face_location in face_locations:
          top, right, bottom, left = [v * 4 for v in face_location]
          cv2.rectangle(frame, (left, bottom), (right, bottom + 30), color, -1)
          cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
          cv2.putText(frame, text, (left, bottom + 20), 2, 0.7, (0, 0, 0), 1)
     
     cv2.imshow("Frame", frame)
     k = cv2.waitKey(1)
     if k == 27 & 0xFF: break
cap.release()
cv2.destroyAllWindows()