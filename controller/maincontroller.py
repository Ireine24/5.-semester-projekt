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

        # create model and controller and pass to the controller so it can control them
        self.explorer_model = ExploreModel(db_handler=self.model)
        self.explorer_controller = ExploreController(
            view=self.view.explore_page,
            model=self.explorer_model,
            right_panel=self.view.mri_panel,
        )

        # Search bar user, can be changed for whenever it is implemented
        self.view.search_bar.search_input.returnPressed.connect(
            self._on_patient_search
        )

        # Here is the features should be implemented, when they are done, or just delete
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
    # When searching for patient, can be removed or moved to another, only implemented to test
    def _on_patient_search(self):
        patient_id = self.view.search_bar.search_input.text().strip()
        if patient_id:
            self.explorer_controller.load_patient(patient_id)