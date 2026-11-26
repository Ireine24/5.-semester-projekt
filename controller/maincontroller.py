from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QScrollArea
)
from model.ExploreModel import ExploreModel
from controller.ExploreController import ExploreController

class MainController(QWidget):
    def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        # Opret Explore-model og -controller
        self.explorer_model = ExploreModel(db_handler=self.model)
        self.explorer_controller = ExploreController(
            view=self.view.explore_page,
            model=self.explorer_model,
            right_panel=self.view.mri_panel,
        )

        # Kobl søgefeltet øverst, så Enter på et PatientID indlæser patienten
        self.view.search_bar.search_input.returnPressed.connect(
            self._on_patient_search
        )

        # Midlertidig test-visning indtil højre panel får tjekbokse
        test_features = [
            "Sum Entropy",
            "Dependence Entropy",
            "Difference Entropy",
            "Joint Entropy",
        ]
        dates = self.explorer_model.get_available_dates()
        self.view.explore_page.update_date_range(dates)
        self.view.explore_page.update_graph(
            dates, self.explorer_model.get_plot_series(test_features, dates)
        )
        self.view.explore_page.update_table(
            dates, test_features, self.explorer_model.get_table_rows(test_features, dates)
)

    def _on_patient_search(self):
        patient_id = self.view.search_bar.search_input.text().strip()
        if patient_id:
            self.explorer_controller.load_patient(patient_id)