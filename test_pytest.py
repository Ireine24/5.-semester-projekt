from modules.utility.db_handler import DBHandler


def test_get_all_data():
    """Test that get_all_data retrieves valid data for all consecutive patients in the database."""
    # Initialize the database handler and counters
    db = DBHandler()
    patient_id = 1  #starts verifying patient record exists from patient 1
    found_patients = 0 #starts counting from 0 patientfound
    
        # Loops through patient IDs in retrieved in get_all_data function 
    while True:
        data = db.get_all_data(patient_id)#Fetch all data for the current patient ID
        if data is None: # Stop the loop when ID does not exist in the database
            break

#Verify that all expected data keys are present when retrieving data for each patient
#looks for keys in data dictionary and if data in key excists for current patient in loop
        assert data["Patient"] is not None 
        assert data["Examinations"] is not None 
        assert data["Radiomics"] is not None
        assert "Patient Notes" in data

        if patient_id == 5:
            assert len(data["Patient Notes"]) > 0, "Patient 5 has no data in 'Patient Notes'"
            
        # Increment the count of verified patients and move to the next patient ID
        found_patients += 1
        patient_id += 1


    assert found_patients == 56, f"Expected 56 patients, but found {found_patients}"