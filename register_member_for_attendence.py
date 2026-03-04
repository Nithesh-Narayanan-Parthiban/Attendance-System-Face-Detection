import sys
import os
import cv2
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QFormLayout, QLineEdit, QDateEdit, QMessageBox
from PyQt6.QtCore import QDate
from face_recgoniser_yolo import member_register

class CameraApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Camera App")
        self.setGeometry(100, 100, 640, 480)
        
        # Create the label to display the camera feed
        self.image_label = QLabel(self)
        
        # Create the capture button
        self.capture_button = QPushButton("Capture Photo", self)
        self.capture_button.clicked.connect(self.capture_photo)

        # Create the register button
        self.register_button = QPushButton("Register", self)
        self.register_button.clicked.connect(self.register_user)

        # Create a label to display the photo counter
        self.counter_label = QLabel("Photos Captured: 0", self)

        # Create input fields for name, DOB, branch, ID, and password
        self.name_field = QLineEdit(self)
        self.dob_field = QDateEdit(self)
        self.dob_field.setDate(QDate.currentDate())  # Set default date to today's date
        self.branch_field = QLineEdit(self)
        self.id_field = QLineEdit(self)

        # Create password field with echo mode set to Password
        self.password_field = QLineEdit(self)
        # self.password_field.setEchoMode(QLineEdit.EchoMode.Password)  # Set to password input mode

        # Create a form layout for the input fields
        form_layout = QFormLayout()
        form_layout.addRow("Name:", self.name_field)
        form_layout.addRow("DOB:", self.dob_field)
        form_layout.addRow("Branch:", self.branch_field)
        form_layout.addRow("ID:", self.id_field)
        form_layout.addRow("Password:", self.password_field)  # Add password field to the form

        # Layout to organize the components
        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        layout.addLayout(form_layout)  # Add the form layout here
        layout.addWidget(self.capture_button)
        layout.addWidget(self.counter_label)  # Add the counter label to the layout
        layout.addWidget(self.register_button)  # Add the register button to the layout
        self.setLayout(layout)

        # Initialize OpenCV camera capture
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("Error: Camera not found!")
            sys.exit()

        # Timer to update the camera feed
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)  # Update every 30ms
        
        # Initialize photo counter
        self.photo_counter = 0

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            # Convert the frame to RGB format
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Convert to QImage and set it on the label
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            qimg = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(qimg)
            self.image_label.setPixmap(pixmap)

    def capture_photo(self):
        ret, frame = self.cap.read()
        if ret:
            # Get the person's name from the input field
            name = self.name_field.text().strip()
            if not name:
                print("Please enter a name before capturing.")
                return

            # Create the 'dataset' directory if it doesn't exist
            dataset_dir = 'dataset'
            if not os.path.exists(dataset_dir):
                os.makedirs(dataset_dir)

            # Create a folder for the person inside 'dataset'
            person_folder = os.path.join(dataset_dir, name)
            if not os.path.exists(person_folder):
                os.makedirs(person_folder)

            # Increment photo counter
            self.photo_counter += 1

            # Save the captured frame as a photo inside the person's folder
            photo_filename = f"captured_photo_{self.photo_counter}.jpg"
            photo_path = os.path.join(person_folder, photo_filename)
            cv2.imwrite(photo_path, frame)
            print(f"Photo {self.photo_counter} captured and saved at {photo_path}")

            # Update the counter label to show the number of photos taken
            self.counter_label.setText(f"Photos Captured: {self.photo_counter}")

            # Print the entered information
            print(f"Name: {self.name_field.text()}")
            print(f"DOB: {self.dob_field.date().toString()}")
            print(f"Branch: {self.branch_field.text()}")
            print(f"ID: {self.id_field.text()}")

    def register_user(self):
        if self.photo_counter >= 5:
            # Display registration success message
            QMessageBox.information(self, "Registration", "Registration Successful! Please Wait for few minutes...", QMessageBox.StandardButton.Ok)

            # Reset the counter after registration
            self.photo_counter = 0
            self.counter_label.setText(f"Photos Captured: {self.photo_counter}")
            self.dob_str = self.dob_field.date().toString("yyyy-MM-dd")
            self.register = member_register()
            self.register.details(self.name_field.text(), self.id_field.text(), self.dob_str, self.branch_field.text())
            self.register.register(self.password_field.text())
            print('hi')

            # Optionally, clear the input fields after registration
            self.register.embedding()
            QTimer.singleShot(1000, self.close)
            
        else:
            # Display a message if less than 5 photos have been taken
            QMessageBox.warning(self, "Registration Failed", "You must take at least 5 photos before registering.", QMessageBox.StandardButton.Ok)

    def closeEvent(self, event):    
        # Release the camera when the application is closed
        self.cap.release()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CameraApp()
    window.show()
    sys.exit(app.exec())