from bibli import *
from model.ProbabilityModel import ProbabilityModel

class OverviewController:
    def __init__(self,db_handler,mri_panel):
        self.db_handler = db_handler
        self.probability_model = ProbabilityModel()
        self.mri_panel = mri_panel

        # Default selected sequence is set to "FIESTA" when the application starts
        self.selected_sequence = "FIESTA"

        # When the user selects a sequence in the MRI panel, call the GetProbability method
        self.mri_panel.mri_sequence.sequence_selected.connect(
            self.GetProbability
        )

    def GetProbability(self, sequence):

        self.selected_sequence = sequence
        # Access the stored data from db_handler
        allData = self.db_handler.allData

        # Retrieve the probability, contributions, and feature names for the given sequence and patient data
        probability, contributions, feature_names = self.probability_model.EstimateProbability(sequence, allData)

        # Update the probability panel in the MRI panel view
        self.mri_panel.probability.updateProbability(probability)

        return probability, contributions, feature_names