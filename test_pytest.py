import pytest
from modules.utility.db_handler import DBHandler
from modules.utility.main_view import MainView
from modules.utility.main_controller import MainController  
from PyQt6.QtCore import QEventLoop, QTimer

"""""
def test_get_all_data():
    Test that get_all_data retrieves valid data for all consecutive patients in the database.
# Initialize the database handler and counters
    db = DBHandler()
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
"""

import time
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWidgets import QStyle, QStyleOptionButton


# Run the test for different Patient IDs
@pytest.mark.parametrize("patient_id", [1, 2])
@pytest.mark.parametrize("repetition", range(10))
def test_overview_response_time(qtbot, patient_id, repetition):

    # Initialize the system and display the user interface
    db_handler = DBHandler()
    view = MainView()
    controller = MainController(view, db_handler)
    qtbot.addWidget(view)
    view.showMaximized()
    QApplication.processEvents()

    # Enter the Patient ID in the search bar
    search_bar = view.search_bar.search_input
    search_bar.setText(str(patient_id))

    # Measure the response time, including an approximation of rendering
    start = time.perf_counter()
    qtbot.keyClick(search_bar, Qt.Key.Key_Return)
    QApplication.processEvents()
    end = time.perf_counter()

    # Calculate and print the response time in seconds
    response_time = end - start
    print(f"Patient ID {patient_id}: {response_time:.4f} s")

    # Verify correct patient selection and response time
    assert view.patient_panel.patient_id.text() == str(patient_id)
    assert response_time <= 2

@pytest.mark.parametrize("patient_id", [1, 2])
@pytest.mark.parametrize("repetition", range(10))
def test_explore_response_time(qtbot, patient_id, repetition):

    # Initialize the system
    db_handler = DBHandler()
    view = MainView()
    controller = MainController(view, db_handler)
    qtbot.addWidget(view)
    view.showMaximized()
    QApplication.processEvents()

    # Select patient
    search_bar = view.search_bar.search_input
    search_bar.setText(str(patient_id))
    qtbot.keyClick(search_bar, Qt.Key.Key_Return)

    # Navigate to Explore by selecting a radiomic category
    category_button = list(view.overview_page.category_overview.category_buttons.values())[0]
    qtbot.mouseClick(category_button, Qt.MouseButton.LeftButton)
    QApplication.processEvents()

    # Retrieve the first examination checkbox 
    checkbox = list(view.mri_panel.duration.examination_checkboxes.values())[0]

    option = QStyleOptionButton()
    checkbox.initStyleOption(option)
    indicator = checkbox.style().subElementRect(
        QStyle.SubElement.SE_CheckBoxIndicator, option, checkbox
    )

    # Measure response time when deselecting an examination
    start = time.perf_counter()
    qtbot.mouseClick(checkbox, Qt.MouseButton.LeftButton, pos=indicator.center())
    QApplication.processEvents()
    response_time = time.perf_counter() - start

    print(f"Patient ID {patient_id}, examination deselection: {response_time:.4f} s")
    assert not checkbox.isChecked()
    assert response_time <= 2

    # Retrieve the first selected radiomic feature
    feature_checkbox = None

    for checkbox in view.mri_panel.features_panel.feature_checkboxes.values():
        if checkbox.isChecked():
            feature_checkbox = checkbox
            break

    assert feature_checkbox is not None

    # Retrieve the feature checkbox 
    option = QStyleOptionButton()
    feature_checkbox.initStyleOption(option)
    indicator = feature_checkbox.style().subElementRect(
        QStyle.SubElement.SE_CheckBoxIndicator, option, feature_checkbox
    )

    # Measure response time when deselecting a radiomic feature
    start = time.perf_counter()
    qtbot.mouseClick(feature_checkbox, Qt.MouseButton.LeftButton, pos=indicator.center())
    QApplication.processEvents()
    response_time = time.perf_counter() - start

    print(f"Patient ID {patient_id}, feature deselection: {response_time:.4f} s")
    assert not feature_checkbox.isChecked()
    assert response_time <= 2

    # Measure response time when selecting a radiomic feature
    start = time.perf_counter()
    qtbot.mouseClick(feature_checkbox, Qt.MouseButton.LeftButton, pos=indicator.center())
    QApplication.processEvents()
    response_time = time.perf_counter() - start

    print(f"Patient ID {patient_id}, feature selection: {response_time:.4f} s")
    assert feature_checkbox.isChecked()
    assert response_time <= 2