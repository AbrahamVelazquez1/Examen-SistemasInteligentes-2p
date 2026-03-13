import cv2
import face_recognition

img =  cv2.imread("img/yo.jpg")
face_loc = face_recognition.face_locations(img)[0]
face_img2_endcodings = face_recognition.face_encodings(img, know_face_locations=[face_loc])[0]

##Video
cap = cv2.VideoCapture(0)

while True:
    ret, img2 = cap.read()
    if ret == False: break
    img2 = cv2.flip(img2, 1)
    face_locations = face_recognition.face_locations(img2)
    if face_locations != []: 
        for face_location in face_locations:
            face_img2_endcoding = face_recognition.face_encodings(img2, know_face_locations=[face_locations])[0]
            result = face_recognition.compare_faces([face_img2_endcodings], face_img2_endcoding)
            print(result)

            if result[0] == True:
                Text = "coincide"
                color = (0, 255, 0)
            else:
                Text = "No coincide"
                color = (0, 0, 255)
            cv2.rectangle(img2, (face_location[3], face_location[0], face_location[1], face_location[2]), (255, 0, 255), 2)

    cv2.imshow("Face", img2)
    if cv2.waitKey(1) & 0xFF == ord("q"): break
cap.release()
cv2.destroyAllWindows()
