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
        title = QLabel("Patient Information")

        # Patient data
        patient_id = QLabel("ID: mathias lugter")
        age = QLabel("Age: grim")
        gender = QLabel("Gender: flodhest")
        exams = QLabel("Examinations: 50")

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
        layout.addWidget(exams)
        layout.addSpacing(20)

        layout.addWidget(notes_label)
        layout.addWidget(add_note_btn)
        layout.addWidget(notes_box)

        self.setLayout(layout)

        # Fast bredde som i mockuppet
        self.setFixedWidth(250)