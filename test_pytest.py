from modules.utility.db_handler import DBHandler

def test_get_all_data():
    """Test that get_all_data retrieves valid data for all consecutive patients in the database."""
# Initialize the database handler and counters
    db = DBHandler()

    try:
        patient_id = 1  #starts verifying patient record exists from patient 1
        found_patients = 0 #starts counting from 0 patientfound
        
    # Loops through patient IDs in retrieved in get_all_data function 
        while True:
            data = db.get_all_data(patient_id) #Fetch all data for the current patient ID

            if data is None: #Stop the loop when ID does not exist in the database
                break

    # Verifies if keys exists in data dictionary and if data in key excists for current patient in loop
            assert data["Patient"] 
            assert data["Examinations"] 
            assert data["Radiomics"] 

    # Verifies that the "Patient Notes" key exists in data and its value is not None (allows empty lists)        
            assert data["Patient Notes"] is not None

    # Verifies if data exists in Patient notes key for patient 5 
            if patient_id == 5:
                assert len(data["Patient Notes"]) > 0, "Patient 5 has no data in 'Patient Notes'"
                
            found_patients += 1 #Increments the count of verified patients by 1
            patient_id += 1     #Advances to next patient by 1, for next iteration of loop

    # Verifies if 56 patients excists in retrieved data
        assert found_patients == 56, f"Only found {found_patients}" 


    finally:
        patient_id = None
        found_patients = None
        db = None





