class PatientInfoController:
    def __init__(self, view, model):
        self.view = view
        self.model = model

    def load_patient(self, all_data: dict | None):
        info = self.model.extract_patient_info(all_data)
        if info is None:
            self.view.clear_patient_information()
            return

        if info["examination_count"] == 1:
            self.view.show_limited_functionality_warning()

        self.view.update_patient_information(
            patient_id=info["patient_id"],
            age=info["age"],
            gender=info["gender"],
            examinations=info["examination_count"],
        )