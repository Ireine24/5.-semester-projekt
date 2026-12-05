class SearchBarModel:
    INVALID_ID_MESSAGE = "Please enter a valid Patient ID (1-56)"

    def __init__(self, db_handler):
        self.db_handler = db_handler
        self.current_patient_id: int | None = None
        self.current_patient_data: dict | None = None

    def search_patient(self, raw_patient_id):
        cleaned = raw_patient_id.strip()
    
        # Validates user input and converts into an integer that the database can handle
        try:
            patient_id = int(cleaned) # Convert into an integer
        except ValueError:
            return None, None, self.INVALID_ID_MESSAGE

        # Retrieve all data
        all_data = self.db_handler.getAllData(patient_id) # calls a method from db_handler.py

        if all_data is None:
            return None, None, self.INVALID_ID_MESSAGE

        # Store the ID of the currently selected patient. current_patient_id attribute hold vaqlue from from Patient ID
        self.current_patient_id = patient_id
        self.current_patient_data = all_data
        return patient_id, all_data, None
        