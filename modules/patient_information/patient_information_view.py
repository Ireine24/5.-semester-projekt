from bibli import *

class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()
        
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
        layout.addLayout(information_layout)
        layout.setAlignment(information_layout, Qt.AlignmentFlag.AlignHCenter)
        self.setLayout(layout)

    def update_patient_information(self, patient_id, age, gender, examinations):
        
        # Update patient information labels
        self.patient_id.setText(f"{patient_id}")
        self.age.setText("-" if age is None else f"{age} years")
        self.gender.setText("-" if not gender else f"{gender}".capitalize())
        self.examinations.setText(f"{examinations}")

    def clear_patient_information(self):
        self.patient_id.setText("-")
        self.age.setText("-")
        self.gender.setText("-")
        self.examinations.setText("-")

    def show_limited_functionality_warning(self):
        QMessageBox.information(
            self,
            "Limited Functionality",
            "Only 1 examination available, system functionality restricted.",
        )