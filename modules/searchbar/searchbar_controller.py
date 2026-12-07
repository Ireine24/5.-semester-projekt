from bibli import *

class SearchBarController(QObject):
    patient_selected = pyqtSignal(int, dict)

    def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        self.view.search_submitted.connect(self.search_patient)

    def search_patient(self, raw_patient_id: str):
        self.view.clear_search_bar()

        patient_id, all_data, error_message = self.model.search_patient(raw_patient_id)
        if error_message is not None:
            self.view.show_error(error_message)
            return

        self.patient_selected.emit(patient_id, all_data)