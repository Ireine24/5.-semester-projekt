from bibli import *

from modules.explore.explore_controller import ExploreController
from modules.explore.explore_model import ExploreModel
from modules.mri_sequences.mri_sequences_controller import MRISequenceController
from modules.mri_sequences.mri_sequences_model import MRISequenceModel
from modules.notes.notes_controller import NotesController
from modules.notes.notes_model import NotesModel
from modules.overview.overview_controller import OverviewController
from modules.overview.overview_model import OverviewModel
from modules.parameters.parameters_controller import ParametersController
from modules.parameters.parameters_model import ParametersModel
from modules.patient_information.patient_information_controller import PatientInfoController
from modules.patient_information.patient_information_model import PatientInfoModel
from modules.probability_stage.probability_stage_controller import (
    ProbabilityStageController,
)
from modules.probability_stage.probability_stage_model import ProbabilityStageModel
from modules.searchbar.searchbar_controller import SearchBarController
from modules.searchbar.searchbar_model import SearchBarModel


class MainController(QObject):
    def __init__(self, view, db_handler):
        super().__init__()
        self.view = view
        self.db_handler = db_handler

        # 1. SearchBar
        self.searchbar_model = SearchBarModel(db_handler=self.db_handler)
        self.searchbar_controller = SearchBarController(
            view=self.view.search_bar,
            model=self.searchbar_model,
        )

        # 2. Patient Information
        self.patient_info_model = PatientInfoModel()
        self.patient_info_controller = PatientInfoController(
            view=self.view.patient_panel,
            model=self.patient_info_model,
        )

        # 3. Notes
        self.notes_model = NotesModel(db_handler=self.db_handler)
        self.notes_controller = NotesController(
            note_view=self.view.note_panel,
            previous_notes_view=self.view.previous_notepanel,
            model=self.notes_model,
        )

        # 4. MRI Sequences
        self.mri_sequence_model = MRISequenceModel()
        self.mri_sequence_controller = MRISequenceController(
            view=self.view.mri_panel.mri_sequence,
            model=self.mri_sequence_model,
        )

        # 5. Overview
        self.overview_model = OverviewModel()
        self.overview_controller = OverviewController(
            view=self.view.overview_page,
            model=self.overview_model,
            initial_sequence=self.mri_sequence_controller.get_current_sequence(),
        )

        # 6. Probability & Stage
        self.probability_stage_model = ProbabilityStageModel()
        self.probability_stage_controller = ProbabilityStageController(
            probability_view=self.view.mri_panel.probability,
            stage_view=self.view.mri_panel.stage,
            model=self.probability_stage_model,
        )

        # 7. Parameters (Feature groups, features & duration)
        self.parameters_model = ParametersModel(db_handler=self.db_handler)
        self.parameters_controller = ParametersController(
            view=self.view.mri_panel.features_panel,
            duration_view=self.view.mri_panel.duration,
            model=self.parameters_model,
        )

        # 8. Explore
        self.explore_model = ExploreModel()
        self.explore_controller = ExploreController(
            explore_view=self.view.explore_page,
            model=self.explore_model,
        )

        # Sync initial parameter state to Explore
        initial_features, initial_colors = (
            self.parameters_controller.get_selected_parameters()
        )
        self.explore_controller.set_selected_parameters(
            initial_features, initial_colors
        )

        self._connect_signals()
        self.view.show_overview()

    def _connect_signals(self):
        # Navigation tabs
        self.view.overview_btn.clicked.connect(self.view.show_overview)
        self.view.explore_btn.clicked.connect(self.view.show_explore)

        # Cross-module signals
        self.searchbar_controller.patient_selected.connect(self._on_patient_selected)
        self.mri_sequence_controller.sequence_changed.connect(
            self._on_sequence_changed
        )
        self.parameters_controller.parameters_changed.connect(
            self.explore_controller.set_selected_parameters
        )
        self.parameters_controller.dates_changed.connect(
            self.explore_controller.set_selected_dates
        )
        self.overview_controller.category_selected.connect(
            self._on_overview_category_selected
        )

    def _on_patient_selected(self, patient_id: int, all_data: dict):
        sequence = self.mri_sequence_controller.get_current_sequence()

        self.patient_info_controller.load_patient(all_data)
        self.notes_controller.set_patient(patient_id)
        self.overview_controller.set_patient_data(all_data)
        self.probability_stage_controller.update_patient_data(all_data, sequence)
        self.parameters_controller.set_patient_data(all_data)
        self.explore_controller.load_patient_data(all_data, sequence)

    def _on_sequence_changed(self, sequence: str):
        self.overview_controller.set_sequence(sequence)
        self.probability_stage_controller.update_sequence(sequence)
        self.explore_controller.set_sequence(sequence)

    def _on_overview_category_selected(self, category: str):
        self.parameters_controller.select_group(category)
        self.view.show_explore()