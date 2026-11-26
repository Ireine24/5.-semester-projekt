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
        self.patient_id = QLabel("      ID: xxxxx")
        self.patient_id.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #333333;
        """)
        
        self.age = QLabel("      Age: xxxxxxxxxxxxx")
        self.age.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        self.gender = QLabel("      Gender: xxxxxxxxxxxx")
        self.gender.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        self.examinations = QLabel("      Examinations: xxxxxxx")
        self.examinations.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)

      
        layout.addWidget(title)
        layout.addWidget(self.patient_id)
        layout.addWidget(self.age)
        layout.addWidget(self.gender)
        layout.addWidget(self.examinations)
        layout.addSpacing(20)


        self.setLayout(layout)

        # Fast bredde som i mockuppet
        self.setFixedWidth(250)
        self.setFixedHeight(150)

    def updatePatientInformation(self, PatientID, age, gender, examinations):
        
        # Update patient information labels
        self.patient_id.setText(f"      ID: {PatientID}")
        self.age.setText(f"      Age: {age}")
        self.gender.setText(f"      Gender: {gender}")
        self.examinations.setText(f"      Examinations: {examinations}")

class NotePanel(QFrame):
    def __init__(self):
        super().__init__()

        self.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout()

        self.notes_label = QLabel("Previous notes")
        self.notes_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.notes_label.setStyleSheet("""
        color: black;
        font-size: 16px;
        font-weight: bold;
        """)

        # add note buttom of left section
        self.note_input = QTextEdit()

        self.note_input.setStyleSheet("""
            QTextEdit {
            border: 2px solid black;
            background-color: white;
            color: black;
            }
        """)
        
        self.note_input.setPlaceholderText("Add note")

        self.save_button = QPushButton("save note")
        self.save_button.setStyleSheet("""
            QPushButton {
            border: 2px solid black;
            background-color: white;
            color: black;
            }
        """)

        self.cancel_button = QPushButton("cancel")
        self.cancel_button.setStyleSheet("""
                    QPushButton {
                    border: 2px solid black;
                    background-color: white;
                    color: black;
                    }
                """)

        self.submit_button = QPushButton("submit")
        self.submit_button.setStyleSheet("""
            QPushButton {
            border: 2px solid black;
            background-color: white;
            color: black;
                    }
        """)

        # existing notes
        notes_previous= QLabel("""

            02-06-2026 (IJR)​
            New treatment to stabilize fibrosis started.​

            06-07-2025 (CBR)
            Fibrosis has increased

            21-08-2024 (MHB)​
            Early CP.
        """)

        layout.addWidget(self.notes_label)
        layout.addWidget(self.notes_label)
        layout.addWidget(notes_previous)

        layout.addStretch()

        layout.addWidget(self.note_input)
        layout.addWidget(self.save_button)
        layout.addWidget(self.cancel_button)
        layout.addWidget(self.submit_button)

        self.setLayout(layout)

