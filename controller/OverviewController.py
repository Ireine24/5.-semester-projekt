from model.OverviewModel import OverviewModel

class OverviewController:
    """
    Class overview:
    - OverviewController: Connects the OverviewModel with the Overview View.
      It listens for patient and MRI sequence selections, retrieves the relevant
      data, and updates the View.
    """

    # Initializes the Controller and establishes its connections to other components.
    def __init__(self, overview_view, db_handler, patient_controller, mri_panel):
        # Stores references to the View and external components.
        self.view = overview_view
        self.db_handler = db_handler
        self.patient_controller = patient_controller
        self.mri_panel = mri_panel

        # Creates the Model responsible for processing the overview data.
        self.model = OverviewModel()
        
        # Initializes the selected MRI sequence based on the current state of the MRI panel.
        self.selected_sequence = self.mri_panel.mri_sequence.sequence_group.checkedButton().text()

        # Connects patient selection events to the refresh method.
        self.patient_controller.patient_selected.connect(self.refresh)

        # Connects MRI sequence selection events to the sequence selection handler.
        self.mri_panel.mri_sequence.sequence_selected.connect(self._on_sequence_selected)

        # Loads the initial timeline when the Controller is created.
        self.refresh()

    # Retrieves the latest data, processes it through the Model, and updates the View.
    def refresh(self):
        # Retrieves all available data from the database handler.
        all_data = getattr(self.db_handler, "allData", None)
        only_one_examination = (
            all_data is not None
            and len(all_data.get("Examinations", [])) == 1
        )

        # Builds the timeline data for the currently selected MRI sequence.
        timeline = self.model.build_timeline(all_data, self.selected_sequence)

        # Passes the processed timeline data to the Overview View.
        self.view.update_timeline(timeline, only_one_examination)

    # Handles changes to the selected MRI sequence.
    def _on_sequence_selected(self, sequence):
        # Updates the currently selected sequence.
        self.selected_sequence = sequence

        # Rebuilds the timeline using the newly selected sequence.
        self.refresh()