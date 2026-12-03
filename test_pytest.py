from PyQt6.QtCore import Qt  # Brug Qt.LeftButton hvis du kører PyQt5
from view.SearchBarView import SearchBarView  # Ret til dit eget fil- og klassenavn
from model.db_handler import DBHandler



def test_get_all_data():
    """Test that getAllData retrieves valid data for all consecutive patients in the database."""
    # Initialize the database handler and counters
    db = DBHandler()
    patient_id = 1
    found_patients = 0

    # Loop through patient IDs starting from 1 until no more patients are found
    while True:
        # Fetch all data for the current patient ID
        data = db.getAllData(patient_id)

        # Stop the loop when we reach the first ID that does not exist in the database
        if data is None:
            break

        # Print the retrieved patient data to the terminal (visible when running pytest with -s)
        print(f"\nData for patient {patient_id}:")
        print(data)

        # Verify that the patient record exists and all expected data categories are present
        assert data["Patient"] is not None
        assert "Examinations" in data
        assert "Patient Notes" in data
        assert "Radiomics" in data

        # Increment the count of verified patients and move to the next patient ID
        found_patients += 1
        patient_id += 1

    # Print summary and confirm that at least one patient was found and tested
    print(f"\nTested a total of {found_patients} patients.")
    assert found_patients > 0