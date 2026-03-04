from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QLineEdit,QHBoxLayout, QVBoxLayout, QGridLayout
from PyQt6.QtCore import QTimer, QPoint, Qt, QRect
from PyQt6.QtGui import QImage, QPixmap, QPainter, QPainterPath, QColor, QIcon, QFont
from Rig_attendance import RigDB
from face_recgoniser_yolo import member_register
from datetime import datetime

import cv2,sys

class MyWindow(QWidget):
    def __init__(self):
        self.keypad_is_shown = False
        super().__init__()
        self.recogniser = member_register()

        self.db = RigDB()
        self.recogniser.face_detection_variable_setup(self.db)

        self.camera_setup()
        self.window_setup()     
        self.cameraLabel = QLabel(self)
        self.cameraLabel.setFixedSize(self.frame_width, self.frame_height)
        
        self.login_button_setup()
        self.face_border_setup()
        self.shift_button_setup()
        self.shift_button.setVisible(False)
        self.shift_button.setEnabled(False)
        self.errorfield_setup()

        self.show_errorstate("Hello",'green')

        self.face_font = QFont()
        self.face_font.setPointSize(20)
        self.face_label.setFont(self.face_font)
        self.face_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.mainlayout = QVBoxLayout()
        self.gridlayoutnumpad_setup()
        self.gridlayoutkeyboard_setup()

        self.other_fields = [self.loginfield, self.loginpasswordfield, self.returnback_button, self.shift_button]
        self.disable_keypad()
        self.disable_keyboard()

        self.field_on_focus = self.loginfield

        self.setLayout(self.mainlayout)
        self.cameraLabel.show()
        self.timer_setup()
    
    def login_button_setup(self):
        self.button = QPushButton('Log In', self)
        self.button.setStyleSheet("QPushButton { height: 100px; width: 200px; border-radius: 25px; color: rgb(114, 228, 119); background-color: rgba(76, 175, 80, 128); border: 2px solid #4CAF50; } QPushButton:hover { background-color: #4CAF50; color: black; border: none; }")
        self.button.setFixedSize(100,50)
        self.button.clicked.connect(self.on_login_click)

    def shift_button_setup(self):
        self.shift_button = self.create_numpad_button('Shift')
        self.shift_button.clicked.connect(self.on_shift_click)
   
    def window_setup(self):
        self.setWindowTitle("Sling")
        self.setGeometry(100, 100, self.frame_width, self.frame_height)      
        self.setWindowIcon(QIcon("sling.png")) 
    
    def camera_setup(self):
        # Get camera feed and get camera size
        self.cap = cv2.VideoCapture(0)
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)*1.8)
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)*1.8)
        
    def timer_setup(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):
        ret, frame = self.cap.read()
        self.person = ""
        is_login = None
        if ret:
            frame_bgr = cv2.flip(frame,1)

            if not (self.keypad_is_shown or self.keyboard_is_shown):
                frame_bgr, self.person, self.face_box, is_login = self.recogniser.main_part(frame_bgr,self.db)

            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w

            q_img = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)

            self.pixmap = QPixmap.fromImage(q_img)            

            # Create a mask for the image (rounded corners)
            rounded_pixmap = self.get_pixmap(self.pixmap)
            self.cameraLabel.setPixmap(rounded_pixmap)
            self.cameraLabel.setScaledContents(True)
            self.cameraLabel.setStyleSheet("QLabel { border: 5px solid rgba(76, 175, 80, 1); border-radius: 40px; padding: 3px; }")

            lheight = self.cameraLabel.size().height()

            center_button_pos = self.cameraLabel.geometry().center().x() - self.button.rect().center().x(),lheight-self.button.rect().center().y()-50

            self.button.move(center_button_pos[0],center_button_pos[1])

            if not (self.keypad_is_shown or self.keyboard_is_shown):
                self.button.show()
                self.button.setEnabled(True)
                self.hide_other_fields()
            
            if self.person != "" and not(self.keyboard_is_shown and self.keypad_is_shown()) and self.face_box != None:
                self.face_label.setFixedSize(self.face_box[2]-self.face_box[0],self.face_box[3]-self.face_box[1])
                self.face_label.move(self.face_box[0],self.face_box[1])
                self.face_label.setText(self.person)
                self.face_label.show()
            elif self.person =='' or self.errorfield_text == "No Face Detected":
                self.face_label.setVisible(False)

            self.handle_errorstate(is_login)
            
            
            self.errorfield.setText(self.errorfield_text)

    def handle_errorstate(self,is_login):
        if (self.keyboard_is_shown or self.keypad_is_shown) and True:    
            # self.show_errorstate('Hello! Please Enter your Credentials')
            pass
        elif self.person == "Not Detected":
            self.show_errorstate("No Face Detected",'red')
        elif self.person == "Unknown":
            self.show_errorstate("Face not Recognized",'yellow')
        else:
            if is_login == None:
                pass
            elif is_login:
                self.show_errorstate(f'Hello {self.person.capitalize()}! Login Successful','green')
            elif is_login == False:
                self.show_errorstate(f'Hello {self.person.capitalize()}! Logout Successful','green')

            self.person_id = self.db.get_person_id(self.person)

    def face_border_setup(self,x=100,y=100,w=100,h=100):
        self.face_label = QLabel(self)
        self.face_label.setStyleSheet("QLabel { border: 5px solid rgba(76, 175, 80, 1); border-radius: 40px; padding: 3px; }")
        self.face_label.setFixedSize(w,h)
        self.face_label.move(x,y)
        self.face_label.show()

            
    def get_pixmap(self,pixmap):
        rounded_pixmap = QPixmap(pixmap.size())
        rounded_pixmap.fill(QColor(0, 0, 0, 0))  # Fill with transparency

        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        path = QPainterPath()
        path.addRoundedRect(0, 0, pixmap.width(), pixmap.height(), 20, 20)

        painter.setClipPath(path)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()

        return rounded_pixmap
            
    def closeEvent(self,event):
        self.cap.release()
        event.accept()

    def on_login_click(self):
        self.button.setEnabled(False)
        self.button.setVisible(False)
        self.face_label.setVisible(False)
        
        self.show_errorstate("Hello! Please Enter your Credentials",'green')
        shift_button_pos =  self.loginpasswordfield.pos() - QPoint(200,-100)
        self.shift_button.move(shift_button_pos)

        self.show_keypad()

    def disable_keyboard(self):
        self.keyboard_is_shown = False
        for button in self.keyboard_buttons:
            button.setEnabled(False)
            button.setVisible(False)

    def disable_keypad(self):
        self.keypad_is_shown = False

        self.confirm_button.setEnabled(False)
        self.backspace_button.setEnabled(False)

        self.hide_other_fields()
        

        for numpad_button in self.numpad_buttons:
            numpad_button.setEnabled(False)

        self.confirm_button.setVisible(False)
        self.backspace_button.setVisible(False)

        for numpad_button in self.numpad_buttons:
            numpad_button.setVisible(False)


    def show_keypad(self):
        self.keypad_is_shown = True

        self.confirm_button.setEnabled(True)
        self.backspace_button.setEnabled(True)

        self.show_other_fields()

        for numpad_button in self.numpad_buttons:
            numpad_button.setEnabled(True)

        self.confirm_button.setVisible(True)
        self.backspace_button.setVisible(True)

        for numpad_button in self.numpad_buttons:
            numpad_button.setVisible(True)
    
    def show_keyboard(self):
        self.keyboard_is_shown = True
        for button in self.keyboard_buttons:
            button.setEnabled(True)
            button.setVisible(True)

    def create_numpad_button(self, number):
        button = QPushButton(f"{number}", self)
        button.setFixedSize(80,80)
        button.setStyleSheet("QPushButton { height: 100px; width: 100px; border-radius: 25px; color: rgb(255, 255, 255); background-color: rgba(76, 175, 80, 128); } QPushButton:hover { background-color: #4CAF50; color: black; border: none; }")

        return button
    
    def hide_other_fields(self):

        for field in self.other_fields:
            field.setVisible(False)
            field.setEnabled(False)

    def show_other_fields(self):
        for field in self.other_fields:
            field.setVisible(True)
            field.setEnabled(True)

    def gridlayoutnumpad_setup(self):
        self.gridlayout = QGridLayout()
        self.mainlayout.addLayout(self.gridlayout)

        self.gridlayout.setContentsMargins(350,350,350,40)

        self.loginfield = QLineEdit(self)
        self.loginfield.setPlaceholderText("Enter Your ID here...")
        self.loginfield.setFixedSize(350,70)
        self.loginfield.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loginfield.setStyleSheet("background-color: rgba(100,100,100,200); border-radius: 20px;")

        self.loginpasswordfield = QLineEdit(self)
        self.loginpasswordfield.setPlaceholderText("Enter Your Password here...")
        self.loginpasswordfield.setFixedSize(350,70)
        self.loginpasswordfield.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loginpasswordfield.setStyleSheet("background-color: rgba(100,100,100,200); border-radius: 20px;")

        self.backspace_button = self.create_numpad_button("Del")
        self.backspace_button.setStyleSheet("QPushButton { height: 100px; width: 100px; border-radius: 25px; color: rgb(255, 255, 255); background-color: rgba(244, 67, 54, 0.5); } QPushButton:hover { background-color: #F44336; color: black; border: none; }")

        self.confirm_button = self.create_numpad_button("OK")
        self.confirm_button.setStyleSheet("QPushButton { height: 100px; width: 100px; border-radius: 25px; color: rgb(255, 255, 255); background-color: rgba(255, 235, 59, 0.5); } QPushButton:hover { background-color: #FFEB3B; color: black; border: none; }")

        self.returnback_button = self.create_numpad_button("Back")
        self.returnback_button.move(40,40)

        for i in range(10):
            setattr(self, f"numpad_button{i}", self.create_numpad_button(i))

        self.numpad_buttons = [self.numpad_button1, self.numpad_button2, self.numpad_button3, self.numpad_button4, self.numpad_button5, self.numpad_button6, self.numpad_button7, self.numpad_button8, self.numpad_button9, self.backspace_button, self.numpad_button0, self.confirm_button]

        self.loginfieldpos = self.numpad_button2.mapTo(self, QPoint(0,0))
        self.loginfieldpos = self.mapToGlobal(self.loginfieldpos) + QPoint(300,160) - QPoint(0,100)
        self.loginpasswordfieldpos = self.loginfieldpos + QPoint(0,100)

        self.loginfield.move(self.loginfieldpos)
        self.loginpasswordfield.move(self.loginpasswordfieldpos)

        for i,numpad_button in enumerate(self.numpad_buttons):
            if i in [9,11]:
                continue
            numpad_button.clicked.connect(lambda _, b=numpad_button: self.append_to_text_field(b.text()))

        self.backspace_button.clicked.connect(self.on_backspace)
        self.confirm_button.clicked.connect(self.on_confirm)
        self.returnback_button.clicked.connect(self.on_returnback)

        for i, button in enumerate(self.numpad_buttons):
            row = i // 3  # Integer division for row (0-3)
            col = i % 3   # Modulus for column (0-2)
            self.gridlayout.addWidget(button, row, col)

    def gridlayoutkeyboard_setup(self):
        self.keyboardlayout = QVBoxLayout()
        self.keyboardlayout.setContentsMargins(50,370,50,40)

        self.topkeyboardlayout = QHBoxLayout()
        self.middlekeyboardlayout = QHBoxLayout()
        self.bottomkeyboardlayout = QHBoxLayout()

        self.middlekeyboardlayout.setContentsMargins(20,0,20,0)
        self.bottomkeyboardlayout.setContentsMargins(90,0,90,0)

        self.keyboardlayout.addLayout(self.topkeyboardlayout)
        self.keyboardlayout.addLayout(self.middlekeyboardlayout)
        self.keyboardlayout.addLayout(self.bottomkeyboardlayout)

        button_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

        for label in button_labels:
            setattr(self, f'keyboard_button{label}', self.create_numpad_button(label))

        self.keyboard_buttons = [self.keyboard_buttonA, self.keyboard_buttonB, self.keyboard_buttonC, self.keyboard_buttonD, self.keyboard_buttonE, self.keyboard_buttonF, self.keyboard_buttonG, self.keyboard_buttonH, self.keyboard_buttonI, self.keyboard_buttonJ, self.keyboard_buttonK, self.keyboard_buttonL, self.keyboard_buttonM, self.keyboard_buttonN, self.keyboard_buttonO, self.keyboard_buttonP, self.keyboard_buttonQ, self.keyboard_buttonR, self.keyboard_buttonS, self.keyboard_buttonT, self.keyboard_buttonU, self.keyboard_buttonV, self.keyboard_buttonW, self.keyboard_buttonX, self.keyboard_buttonY, self.keyboard_buttonZ]

        # Define the rows and the corresponding button names
        top_row_buttons = [self.keyboard_buttonQ, self.keyboard_buttonW, self.keyboard_buttonE, self.keyboard_buttonR, self.keyboard_buttonT,
                        self.keyboard_buttonY, self.keyboard_buttonU, self.keyboard_buttonI, self.keyboard_buttonO, self.keyboard_buttonP]

        middle_row_buttons = [self.keyboard_buttonA, self.keyboard_buttonS, self.keyboard_buttonD, self.keyboard_buttonF, self.keyboard_buttonG,
                            self.keyboard_buttonH, self.keyboard_buttonJ, self.keyboard_buttonK, self.keyboard_buttonL]

        bottom_row_buttons = [self.keyboard_buttonZ, self.keyboard_buttonX, self.keyboard_buttonC, self.keyboard_buttonV, self.keyboard_buttonB,
                            self.keyboard_buttonN, self.keyboard_buttonM]

        for button in top_row_buttons:
            self.topkeyboardlayout.addWidget(button)

        for button in middle_row_buttons:
            self.middlekeyboardlayout.addWidget(button)

        for button in bottom_row_buttons:
            self.bottomkeyboardlayout.addWidget(button)

        for keyboard_button in self.keyboard_buttons:
            keyboard_button.clicked.connect(lambda _, b=keyboard_button: self.append_to_text_field(b.text()))

    def append_to_text_field(self, text):
        current_text = self.field_on_focus.text()
        self.field_on_focus.setText(current_text + text)

    def on_backspace(self):
        new_text = self.field_on_focus.text()[:-1]
        self.field_on_focus.setText(new_text)
        if new_text =="":
            self.loginfield.setFocus()
            self.field_on_focus = self.loginfield

    def on_returnback(self):
        self.disable_keypad()
        self.disable_keyboard()
        
        self.keypad_is_shown = False

    def on_shift_click(self):
        item = self.mainlayout.itemAt(0)
        self.mainlayout.removeItem(item)

        if item == self.gridlayout:
            self.mainlayout.addLayout(self.keyboardlayout)
            self.disable_keypad()
            self.show_keyboard()

            self.backspace_button.move(self.keyboard_buttonO.pos().x(), self.shift_button.pos().y())
            self.backspace_button.setVisible(True)
            self.backspace_button.setEnabled(True)

            self.confirm_button.move(self.keyboard_buttonP.pos().x(), self.shift_button.pos().y())
            self.confirm_button.setVisible(True)
            self.confirm_button.setEnabled(True)

        else:
            self.mainlayout.addLayout(self.gridlayout)
            self.disable_keyboard()
            self.show_keypad()

        self.show_other_fields()
    
    def on_confirm(self):
        if self.loginfield.text() == "":
            self.highlight_field()
            self.loginfield.setFocus()
            self.field_on_focus = self.loginfield
            self.show_errorstate("UserID Field is Empty",'yellow')
        elif self.loginpasswordfield.text() == "":
            self.loginpasswordfield.setFocus()
            self.field_on_focus = self.loginpasswordfield
            self.show_errorstate("Password Field is Empty",'yellow')
        else:
            self.verify()

    def verify(self):
        # self.id = self.db.get_person_id(self.loginfield.text())
        user_id = self.loginfield.text()
        user_password = self.db.get_credentials(user_id)

        print(user_id, user_password)

        if user_password == self.loginpasswordfield.text():
            print('correct password')
            is_login = self.db.logout(user_id)
            if is_login:
                self.show_errorstate("Login Successful",'green')
            else:
                self.show_errorstate("Logout Successful",'green')
                
        else:
            self.show_errorstate("Username or Password Incorrect",'red')

    def highlight_field(self):
        self.errorfield.setStyleSheet("background-color: rgba(100,100,100,0.5); border-radius: 20px; border: 2px solid red;")
        QTimer.singleShot(1000, self.reset_border)
    
    def reset_border(self):
        self.errorfield.setStyleSheet("background-color: rgba(76,175,80,0.5); border-radius: 20px;")

    def errorfield_setup(self):
        self.errorfield = QLabel(self)
        self.errorfield_text = self.errorfield.text()
        self.errorfield.setText("No Face Detected...")
        self.errorfield.setFixedSize(450,50)
        self.errorfield.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.errorfield.setStyleSheet("background-color: rgba(255,100,100,0.5); border-radius: 20px;")
        self.errorfield.move(650,100)

    def show_errorstate(self,text,color):
        self.errorfield_text = text
        if color == "green":
            self.errorfield.setStyleSheet("background-color: rgba(76, 175, 80, 128); border-radius: 20px;")
        elif color == 'red':
            self.errorfield.setStyleSheet("background-color: rgba(255,100,100,128); border-radius: 20px;")
        elif color == 'yellow':
            self.errorfield.setStyleSheet("background-color: rgba(255, 235, 59, 0.5); border-radius: 20px;")

# Running the app
app = QApplication(sys.argv)
window = MyWindow()
window.show()
app.exec()