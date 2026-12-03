from bibli import *
from model.DataProcessingModel import DataProcessing

class PatientController(QObject):
    patient_selected = pyqtSignal()

#-----------------------------------------------------------------------------------------------------------------------------------------
    def __init__(self,search_bar,db_handler, patient_panel, mri_panel):
        super().__init__()
        self.search_bar = search_bar
        self.db_handler = db_handler
        self.patient_panel = patient_panel
        self.mri_panel = mri_panel
        self.data_processing = DataProcessing()
        self.allData = None

        # Call searchPatient when the user presses Enter
        self.search_bar.search_input.returnPressed.connect(self.searchPatient)

        # Connect the patient_selected signal to the updatePatientInformation method
        self.patient_selected.connect(self.updatePatientInformation)

#-----------------------------------------------------------------------------------------------------------------------------------------
    def searchPatient(self):

        # Retrieve user input as text
        PatientID = self.search_bar.search_input.text()

        # Clear search input
        self.search_bar.clearSeachBar()

        # Validates user input and converts into an integer that the database can handle
        try:
            PatientID = int(PatientID) # Convert into an integer
        except ValueError:
            self.search_bar.showError("Please enter a valid Patient ID (1-56)")
            return

        # Retrieve all data
        allData = self.db_handler.getAllData(PatientID) # calls a method from db_handler.py

        print("\n=== DATA HENTET FRA DATABASE ===")
        print(allData)
        print("===============================\n")

        if allData is None:
            self.search_bar.showError("Please enter a valid Patient ID (1-56)")
            return

        # Store the ID of the currently selected patient. current_patient_id attribute hold vaqlue from from Patient ID
        self.current_patient_id = PatientID
        # Update patient information
        self.patient_selected.emit()
        
#-----------------------------------------------------------------------------------------------------------------------------------------
    def updatePatientInformation(self):

        # Retrieve relevant patient information
        PatientID = self.db_handler.allData["Patient"]["PatientID"]
        gender = self.db_handler.allData["Patient"]["Gender"]
        examinations = len(self.db_handler.allData["Examinations"])
        age = self.data_processing.calculateAge(self.db_handler.allData["Examinations"])  # Calculate age using the DataProcessing class   

        if examinations == 1:
            QMessageBox.information(
                self.patient_panel,
                "Limited Functionality",
                "Only 1 examination available, system functionality restricted.",
            )

        # Update PatientInformationView
        self.patient_panel.updatePatientInformation(
            PatientID, age, gender, examinations
        )

        # Retrieve the patient's most recent examination
        newest_exam = max(
        self.db_handler.allData["Examinations"],
        key=lambda x: x["ExaminationID"]
        )

        # Extract the Cambridge Score and update the StagePanel
        cambridge_score = newest_exam["CambridgeScore"]
        self.mri_panel.stage.updateStage(
            cambridge_score
        )

