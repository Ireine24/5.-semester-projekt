from bibli import *

from model.ExploreModel import ExploreModel
from controller.ExploreController import ExploreController
from controller.PatientController import PatientController
from controller.MRIPanelController import SequenceController, MRIPanelController
from controller.NotesController import NotesController
from controller.OverviewController import OverviewController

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
        
        # Initialize the OverviewController and connect it to the Overview View.
        self.overview_controller = OverviewController(
            overview_view=self.view.overview_page,
            db_handler=self.model,
            patient_controller=self.PatientController,
            mri_panel=self.view.mri_panel,
        )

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

        # Update explore when switching between SSFSE and FIESTA
        self.view.mri_panel.mri_sequence.sequence_selected.connect(
            self.explorer_controller.load_from_db_handler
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
