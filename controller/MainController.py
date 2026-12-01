from bibli import *

from model.ExploreModel import ExploreModel
from controller.ExploreController import ExploreController
from controller.PatientController import PatientController
from controller.MRIPanelController import SequenceController, MRIPanelController
from controller.NotesController import NotesController

class MainController(QWidget):
    def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        # Initializse Patient Controller
        self.PatientController = PatientController(
            self.view.search_bar, self.model, self.view.patient_panel, self.view.mri_panel
        )

        # Initializse MRIPanel Controllers
        self.SequenceController = SequenceController(self.view.mri_panel, self.model)
        self.MRIPanelController = MRIPanelController(self.view, self.model)

        # create model and controller and pass to the controller so it can control them
        self.explorer_model = ExploreModel(db_handler=self.model)
        self.explorer_controller = ExploreController(
            view=self.view.explore_page,
            model=self.explorer_model,
            right_panel=self.view.mri_panel,
        )

        # Update explore when a patient is chosen
        self.PatientController.patient_selected.connect(
            self.explorer_controller.load_from_db_handler
        )

        # Update MRI panel when a patient is selected
        self.PatientController.patient_selected.connect(
            self.MRIPanelController.loadExaminations
        )

        # Update probability when a patient is selected
        self.PatientController.patient_selected.connect(
            lambda: self.SequenceController.updateProbability("SSFSE")
        )  

        # create model and controller and pass to the controller so it can control them
        self.explorer_model = ExploreModel(db_handler=self.model)
        self.explorer_controller = ExploreController(
            view=self.view.explore_page,
            model=self.explorer_model,
            right_panel=self.view.mri_panel,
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

# save notecontroller as attribute self-attribut
        self.notes_controller = NotesController(
            model=self.model,  #x 
            note_panel=self.view.note_panel,
            previous_notepanel=self.view.previous_notepanel
        )

        #stays on selected patient
        self.PatientController.patient_selected.connect(
            lambda: self.notes_controller.set_patient(self.PatientController.current_patient_id)
        )
