from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit
)


class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Overskrift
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

        # Notes
        notes_label = QLabel("Notes")

        add_note_btn = QPushButton("+ Add note")

        notes_box = QTextEdit()
        notes_box.setReadOnly(True)

        notes_box.setText(
            "09-11-2026\n"
            "Fibrosis is stable.\n\n"
            "06-07-2025\n"
            "Fibrosis has increased."
        )

        layout.addWidget(title)
        layout.addWidget(patient_id)
        layout.addWidget(age)
        layout.addWidget(gender)
        layout.addWidget(examinations)
        layout.addSpacing(20)

        layout.addWidget(notes_label)
        layout.addWidget(add_note_btn)
        layout.addWidget(notes_box)

        self.setLayout(layout)

        # Fast bredde som i mockuppet
        self.setFixedWidth(300)