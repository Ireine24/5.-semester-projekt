from bibli import *

from modules.utility.helpers import parse_date

class PatientInfoModel:
    def __init__(self):
        self.current_info: dict | None = None

    def calculate_age(self,examinations):
        if not examinations:
            return None

        first_exam = examinations[0]
        first_examination_age = examinations[0]["AgeAtFollowUp"]
        parsed_date = parse_date(first_exam["Date"])
        
        # Get the first examination age
        if first_examination_age is None or parsed_date is None:
            return None
        return int(first_examination_age) + (date.today().year - parsed_date.year)

    def extract_patient_info(self, all_data: dict | None) -> dict | None:
        if not all_data or all_data.get("Patient") is None:
            self.current_info = None
            return None

        patient = all_data["Patient"]
        examinations = all_data.get("Examinations", [])

        self.current_info = {
            "patient_id": patient["PatientID"],
            "age": self.calculate_age(examinations),
            "gender": patient["Gender"],
            "examination_count": len(examinations),
        }
        return self.current_info