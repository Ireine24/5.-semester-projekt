from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QLineEdit,
    QVBoxLayout
)

from view.patientinformation import PatientInformation
from view.searchbar import SearchBar


class MainView(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Radiomics")

        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }

            QWidget {
                background-color: white;
                color: black;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Hovedlayout
        main_layout = QHBoxLayout()

        # Venstre side
        left_layout = QVBoxLayout()

        self.search_bar = SearchBar()
        self.search_bar.search_input.setText("Patient ID: 21")
        self.search_bar.setFixedWidth(400)

        self.search_input = QLineEdit()
        self.search_input.setFixedWidth(300)

        patient_panel = PatientInformation()

        left_layout.addWidget(self.search_bar)
        left_layout.addWidget(patient_panel)

        main_layout.addLayout(left_layout)

        # Tom plads til resten af UI'et
        main_layout.addStretch()

        central_widget.setLayout(main_layout)