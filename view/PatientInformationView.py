from bibli import *
#from profiling.tracing import label

class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 15, 25, 15)
        layout.setSpacing(12)

        # title
        title = QLabel("Patient Information")
        title.setStyleSheet("""
                    font-size: 16px;
                    font-weight: bold;
                    color: #333333;
                """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Horizontal line
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFixedHeight(1)
        line.setStyleSheet("background-color: #D5D5D5;")

        # Patient information labels that cannot be changed
        id_label = QLabel("ID:")
        age_label = QLabel("Age:")
        gender_label = QLabel("Gender:")
        examinations_label = QLabel("Examinations:")

        # Changeable patient information labels that will be updated when a patient is selected
        self.patient_id = QLabel("-")
        self.age = QLabel("-")
        self.gender = QLabel("-")
        self.examinations = QLabel("-")
        
        # Styling for the labels
        for label in [id_label, age_label, gender_label, examinations_label]:
            label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #333333;
            """)

        for value in [self.patient_id, self.age, self.gender, self.examinations]:
             value.setAlignment(Qt.AlignmentFlag.AlignLeft)
             value.setStyleSheet("""
                font-size: 14px;
                font-weight: normal;
                color: #333333;
            """)

        # Layout for patient information
        information_layout = QGridLayout()
        information_layout.setContentsMargins(0, 0, 0, 0)
        information_layout.setVerticalSpacing(8)
        information_layout.setHorizontalSpacing(15)
        information_layout.setColumnMinimumWidth(0, 110)
        #information_layout.setColumnStretch(1, 1) - saved if needed for future use to instead make patient information start from the left side of the widget instead of centered

        information_layout.addWidget(id_label, 0, 0)
        information_layout.addWidget(self.patient_id, 0, 1)

        information_layout.addWidget(age_label, 1, 0)
        information_layout.addWidget(self.age, 1, 1)

        information_layout.addWidget(gender_label, 2, 0)
        information_layout.addWidget(self.gender, 2, 1)

        information_layout.addWidget(examinations_label, 3, 0)
        information_layout.addWidget(self.examinations, 3, 1)

        # Main layout     
        layout.addWidget(title)
        layout.addWidget(line)
        layout.addLayout(information_layout)
        layout.setAlignment(information_layout, Qt.AlignmentFlag.AlignHCenter)
        self.setLayout(layout)

    def updatePatientInformation(self, PatientID, age, gender, examinations):
        
        # Update patient information labels
        self.patient_id.setText(f"{PatientID}")
        self.age.setText(f"{age} years")
        self.gender.setText(f"{gender}".capitalize())
        self.examinations.setText(f"{examinations}")

class NotePanel(QFrame):
     pass

class PreviousNote(QFrame):
    def __init__(self):
            super().__init__()
    
            self.setup_ui()
    
    def setup_ui(self):
            layout = QVBoxLayout()
    
            # title
            title = QLabel("Previous notes")
            title.setStyleSheet("""
                        font-size: 14px;
                        font-weight: bold;
                        color: #333333;
                        text-align: center;
                    """)    
            
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter) #centers all in the widget

            layout.addWidget(title)
            layout.addSpacing(20)
            self.setLayout(layout)
            layout.addStretch()   # skubber evt. efterfølgende widgets ned

            # Fast bredde som i mockuppet
            self.setFixedWidth(250)
            self.setFixedHeight(200)

      

class Note(QFrame):
    def __init__(self):
        super().__init__()

        self.setFrameShape(QFrame.Shape.StyledPanel)

        main_layout = QVBoxLayout()



        # add note buttom of left section
        self.note_input = QTextEdit()

        self.note_input.setStyleSheet("""
            QTextEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)
        
        self.note_input.setPlaceholderText("Add note")


        # add note buttom of left section
        self.signature = QTextEdit()
        
        self.signature.setStyleSheet("""
            QTextEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)

        self.signature.setPlaceholderText("Add signature")

        self.cancel_button = QPushButton("cancel")
        self.save_button = QPushButton("save note")
        self.submit_button = QPushButton("submit")

        buttons = [
            self.save_button,
            self.cancel_button,
            self.submit_button,
        ]

        
     
        for btn in buttons:
            btn.setFixedSize(80, 30)
 
            btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid gray;
                    background-color: white;
                    font-size: 10px;
                    font-weight: bold;
                    text-align: center;
                }
 
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
 
                QPushButton:pressed {
                    background-color: #e0e0e0;
                }
            """) 


        button_layout = QHBoxLayout()

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.cancel_button)

        self.note_input.setFixedHeight(110)
        self.signature.setFixedHeight(30)

        main_layout.addStretch()  # Skubber alt ned i bunden
        main_layout.addWidget(self.signature)
        main_layout.addWidget(self.note_input)
        main_layout.addLayout(button_layout)  # under the buttons

        self.setLayout(main_layout)

