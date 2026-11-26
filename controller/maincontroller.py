from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QScrollArea
)

from controller.PatientController import PatientController

class MainController(QWidget):

     def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        # Initializse Patient Controller
        self.PatientController = PatientController(
            self.view.search_bar, self.model, self.view.patient_panel
        )
