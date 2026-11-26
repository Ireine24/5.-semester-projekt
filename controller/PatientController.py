from bibli import *

class PatientController:
    def __init__(self,search_bar,db_handler, patient_panel):
        self.search_bar = search_bar
        self.db_handler = db_handler
        self.patient_panel = patient_panel
        self.allData = None

        # Call searchPatient when the user presses Enter
        self.search_bar.search_input.returnPressed.connect(self.searchPatient)

    def searchPatient(self):

        # Retrieve user input as text
        PatientID = self.search_bar.search_input.text()

        # Clear search input
        self.search_bar.search_input.clear()

        # Validates user input and converts into an integer that the database can handle
        try:
            PatientID = int(PatientID) # Convert into an integer
        except ValueError:
            self.search_bar.showError("Please enter a valid Patient ID (1-56)")
            return

        # Retrieve all data
        allData = self.db_handler.getAllData(PatientID)

        if allData is None:
            self.search_bar.showError("Please enter a valid Patient ID (1-56)")
            return

        # Store the selected patient's data
        self.allData = allData

        # Update patient information
        self.updatePatientInformation()

    def updatePatientInformation(self):

        # Retrieve relevant patient information
        PatientID = self.allData["Patient"]["PatientID"]
        gender = self.allData["Patient"]["Gender"]
        examinations = len(self.allData["Examinations"])
        age = "-"

        # Update PatientInformationView
        self.patient_panel.updatePatientInformation(
            PatientID, age, gender, examinations
        )

