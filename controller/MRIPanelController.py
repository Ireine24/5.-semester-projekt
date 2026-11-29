from bibli import *
from model.ProbabilityModel import ProbabilityModel

#Controls MRI sequence selection: handles switching between SSFSE and FIESTA
class SequenceController:
    def __init__(self, mri_panel, db_handler):

        # Reference to MRIPanelView, db_handler og ProbabilityModel()
        self.mri_panel = mri_panel
        self.db_handler = db_handler
        self.probability_model = ProbabilityModel()

        # Default selected MRI sequence
        self.currentSequence = "SSFSE" 

        # Connect sequence buttons to controller methods
        self.mri_panel.mri_sequence.ssfse_btn.clicked.connect(self.selectSSFSE)
        self.mri_panel.mri_sequence.fiesta_btn.clicked.connect(self.selectFIESTA) ## IMPORTANT: error - When FIESTA is selected prior to patient selection the program crases due to self.db_handler.allData does not exist yet
        self.mri_panel.mri_sequence.sequence_selected.connect(self.updateProbability) 

    # Selects SSFSE sequence
    def selectSSFSE(self):
            self.currentSequence = "SSFSE"
            print("SSFSE selected") #tempoary print for testing and show funktionality.

    # Selects FIESTA sequence
    def selectFIESTA(self):
            self.currentSequence = "FIESTA"
            print("FIESTA selected") #tempoary print to show funktionality.

    def updateProbability(self, sequence):

        # Stop prediction if no patient has been selected yet
        if self.db_handler.allData is None:
            QMessageBox.information(
                self.mri_panel,
                "No Patient Selected",
                "Please select a patient first."
            )
            return

        # Retrieve all loaded patient data from the database handler
        allData = self.db_handler.allData
        probability, contributions, feature_names = (
            self.probability_model.EstimateProbability(
                sequence,
                allData
            )
        )
        self.mri_panel.probability.updateProbability(
            probability, 
            feature_names, 
            contributions
        )


# Controls visibility of MRI panels depending on whether Overview or Explore is selected
class MRIPanelController:
    def __init__(self, main_view, db_handler):
        
        # References
        self.main_view = main_view
        self.db_handler = db_handler
        
        # Show probability and stage panels at startupsince Overview is the default page
        self.main_view.mri_panel.showOverviewPanels()

        # Connect navigation buttons to controller methods
        self.main_view.overview_btn.clicked.connect(
            self.showOverview
        )
        self.main_view.explore_btn.clicked.connect(
            self.showExplore
        )

    #Shows ProbabilityPanel and StagePanel when user navigates to Overview
    def showOverview(self):
        self.main_view.mri_panel.showOverviewPanels() # Add hideExplorePanels when implemented

    # Hides ProbabilityPanel and StagePanel when user navigates to Explore
    def showExplore(self):
        self.main_view.mri_panel.hideOverviewPanels() # Add showExplorePanels when implemented

    # Loads examinations belonging to selected patient
    def loadExaminations(self):

        # Retrieve patient data
        allData = self.db_handler.allData

        if allData is None:
            return

        # Retrieve examinations
        examinations = allData["Examinations"]

        # Update DurationPanel
        self.main_view.mri_panel.duration.setExaminations(
            examinations
        )

        