from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QScrollArea
)

from controller.OverviewController import OverviewController
from controller.PatientController import PatientController
from controller.MRIPanelController import SequenceController, MRIPanelController

class MainController(QWidget):

     def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        # Initializse Patient Controller
        self.PatientController = PatientController(
            self.view.search_bar, self.model, self.view.patient_panel, self.view.mri_panel
        )

        # Initialize Overview Controller
        self.OverviewController = OverviewController(self.model,self.view.mri_panel)


        # Initializse MRIPanel Controllers
        self.SequenceController = SequenceController(self.view.mri_panel, self.model)
        self.MRIPanelController = MRIPanelController(self.view, self.model)
        # Update MRI panel when a patient is selected
        self.PatientController.patient_selected.connect(
            self.MRIPanelController.loadExaminations
        )

        # Update probability when a patient is selected
        self.PatientController.patient_selected.connect(
            lambda: self.SequenceController.updateProbability(
                "SSFSE"
            )
        )