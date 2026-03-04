import cv2
import os
import pickle
import numpy as np
from ultralytics import YOLO
import face_recognition
import time
from datetime import datetime
from Rig_attendance import RigDB
class member_register():
    def __init__(self):

        self.model = YOLO("yolov11n-face.pt", verbose=False)

    def details(self, name, id, dob, branch):
        self.name = name
        self.id = id
        self.dob = dob
        self.branch = branch
        
        self.db = RigDB()

    def register(self,password):
        self.db.reg(self.id,self.name,self.branch,self.dob)
        print('pls')
        self.db.add_credentials(self.id,password)
        # debug = self.embedding()
        # print(debug)


    def embedding(self):
        dataset_path = "dataset"

        if self.name != "":
            for person_name in os.listdir(dataset_path):
                person_dir = os.path.join(dataset_path, person_name)
                if os.path.isdir(person_dir):
                    face_encodings = []

                    for filename in os.listdir(person_dir):
                        if filename.endswith(('.jpg', '.jpeg', '.png')):
                            image_path = os.path.join(person_dir, filename)
                            image = cv2.imread(image_path)
                            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                            encodings = face_recognition.face_encodings(rgb_image)

                            if encodings:
                                face_encodings.append(encodings[0])

                    if face_encodings:
                        avg_embedding = np.mean(face_encodings, axis=0)
                        normalized_embedding = avg_embedding / np.linalg.norm(avg_embedding)
                        embedding_blob = pickle.dumps(normalized_embedding)

                        self.db.cursor.execute("UPDATE members SET embedding = ? WHERE name = ?", (embedding_blob, person_name))
                        self.db.con.commit()

            print("Embeddings of all the members extracted successfully!")

        else:
            person_dir = os.path.join(dataset_path, self.name)
            if os.path.isdir(person_dir):
                face_encodings = []
                encodings = None

                for filename in os.listdir(person_dir):
                    if filename.endswith(('.jpg', '.jpeg', '.png')):
                        image_path = os.path.join(person_dir, filename)
                        image = cv2.imread(image_path)
                        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                        encodings = face_recognition.face_encodings(rgb_image)

                    if encodings:
                        face_encodings.append(encodings[0])

                if face_encodings:
                    avg_embedding = np.mean(face_encodings, axis=0)
                    normalized_embedding = avg_embedding / np.linalg.norm(avg_embedding)
                    embedding_blob = pickle.dumps(normalized_embedding)

                    self.db.cursor.execute("UPDATE members SET embedding = ? WHERE name = ?", (embedding_blob, self.name))
                    self.db.con.commit()
                    

        return "Embeddings successfully uploaded to the database"

    def face_detection_variable_setup(self,db):
        self.known_face_encodings = []
        self.known_face_names = []

        db.cursor.execute("SELECT name, embedding FROM members")
        for record in db.cursor.fetchall():
            self.known_face_names.append(record[0])
            self.known_face_encodings.append(pickle.loads(record[1]))

        self.FRAME_SKIP = 3
        self.CONFIDENCE_THRESHOLD = 0.6
        self.DISTANCE_THRESHOLD = 0.3
        self.frame_count = 0

        self.last_detection_time = 0
        self.show_name = ""
        self.show_box = None

        self.DELAY_SECONDS = 5
        self.person = "Not Detected"

    def main_part(self,frame,db):
        is_login = None
        self.frame_count += 1
        current_time = time.time()

        if current_time - self.last_detection_time < self.DELAY_SECONDS and self.show_box:
            x1, y1, x2, y2 = self.show_box
            return frame,self.person,(int(x1*1.8),int(y1*1.8),int(x2*1.8),int(y2*1.8)), is_login
            
        if self.frame_count % self.FRAME_SKIP != 0:
            # cv2.imshow('Face Recognition System', frame)
            return frame,self.person,None, is_login
        
        results = self.model(frame)

        person_detected = False
        for result in results:
            for box in result.boxes:
                if int(box.cls) == 0 and box.conf[0] >= self.CONFIDENCE_THRESHOLD:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    face_frame = frame[y1:y2, x1:x2]

                    rgb_frame = cv2.cvtColor(face_frame, cv2.COLOR_BGR2RGB)
                    face_locations = face_recognition.face_locations(rgb_frame)

                    if face_locations:
                        self.person = "Unknown"
                        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                        for face_encoding in face_encodings:
                            face_encoding = face_encoding / np.linalg.norm(face_encoding)
                            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)

                            if True in matches:
                                face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                                best_match_index = np.argmin(face_distances)

                                if face_distances[best_match_index] < self.DISTANCE_THRESHOLD:
                                    self.person = self.known_face_names[best_match_index]

                            self.show_box = (x1, y1, x2, y2)
                            self.last_detection_time = current_time
                            person_detected = True
                
        if self.person == "Unknown" and person_detected:
            pass
        elif self.person != "Unknown" and person_detected:
            print(self.person, "name of the person ----")

            self.id = db.get_person_id(self.person)
            print(self.id)

            is_login = db.logout(self.id)
        elif not person_detected:
            self.person = "Not Detected"
            self.show_box = None
        
        if self.show_box:
            return frame, self.person, (int(x1*1.8),int(y1*1.8),int(x2*1.8),int(y2*1.8)), is_login
        else:
            return frame, self.person, None, is_login

#for registering
# add=member_register()
#for attendance
# add.details(name,student_id,dob,branch)
# add.register()

# add.video()