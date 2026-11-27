from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QScrollArea
)

from controller.OverviewController import OverviewController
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

        # Initialize Overview Controller
        self.OverviewController = OverviewController(self.model,self.view.mri_panel)

        # Update probability when a patient is selected
        self.PatientController.patient_selected.connect(
            lambda: self.OverviewController.GetProbability(
                self.OverviewController.selected_sequence))
