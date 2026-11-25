from bibli import *



class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # title
        title = QLabel("            Patient Information")
        title.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)

        # Patient data
        patient_id = QLabel("      ID: xxxxx")
        patient_id.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #333333;
        """)
        
        age = QLabel("      Age: xxxxxxxxxxxxx")
        age.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        gender = QLabel("      Gender: xxxxxxxxxxxx")
        gender.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        examinations = QLabel("      Examinations: xxxxxxx")
        examinations.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)

      
        layout.addWidget(title)
        layout.addWidget(patient_id)
        layout.addWidget(age)
        layout.addWidget(gender)
        layout.addWidget(examinations)
        layout.addSpacing(20)


        self.setLayout(layout)

        # Fast bredde som i mockuppet
        self.setFixedWidth(250)
        self.setFixedHeight(150)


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

