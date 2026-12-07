from bibli import *

from modules.utility.config import DEFAULT_MRI_SEQUENCE, ML_MODELS_DIR, MRI_SEQUENCES
from modules.utility.helpers import clean_feature_name

class ProbabilityStageModel:
    def __init__(self):
        self.models: dict[str, tuple] = {}
        self.all_data: dict | None = None
        self.current_sequence: str = DEFAULT_MRI_SEQUENCE
        self.last_prediction: dict | None = None
        self.current_cambridge_score: int | None = None

        for sequence in MRI_SEQUENCES:
            model_path = ML_MODELS_DIR / f"{sequence}_classification_model.pkl"
            with open(model_path, "rb") as file:
                self.models[sequence] = pickle.load(file)

    def set_patient_data(self, all_data: dict | None, sequence: str | None = None):
        self.all_data = all_data
        if sequence is not None:
            self.current_sequence = sequence.strip().upper()
        self.last_prediction = None
        self.current_cambridge_score = None

    def set_sequence(self, sequence: str):
        self.current_sequence = sequence.strip().upper()

    def has_patient_data(self) -> bool:
        return self.all_data is not None

    def estimate_probability(
        self,
        sequence: str | None = None,
        all_data: dict | None = None,
    ) -> dict | None:
        data = self.all_data if all_data is None else all_data
        active_sequence = (
            self.current_sequence if sequence is None else sequence.strip().upper()
        )

        if data is None or active_sequence not in self.models:
            self.last_prediction = None
            return None

        model, scaler = self.models[active_sequence]
        feature_names = scaler.feature_names_in_

        all_examinations = [
            row["ExaminationID"]
            for row in data.get("Radiomics", [])
            if str(row["SequenceType"]).strip().upper() == active_sequence
        ]
        if not all_examinations:
            self.last_prediction = None
            return None

        newest_examination = max(all_examinations)
        features = pd.DataFrame(columns=feature_names)

        for row in data.get("Radiomics", []):
            if (
                str(row["SequenceType"]).strip().upper() == active_sequence
                and row["ExaminationID"] == newest_examination
                and row["FeatureName"] in feature_names
            ):
                features.loc[0, row["FeatureName"]] = row["FeatureValue"]

        if features.empty or features.isna().any(axis=None):
            self.last_prediction = None
            return None

        features_scaled = scaler.transform(features)
        probability = float(model.predict_proba(features_scaled)[0, 1])
        contributions = self.calculate_contributions(model, features_scaled)
        coefficients = model.coef_[0]
        display_feature_names = [
            clean_feature_name(name) for name in feature_names
        ]

        self.last_prediction = {
            "probability": probability,
            "contributions": contributions,
            "feature_names": display_feature_names,
            "coefficients": coefficients,
        }
        return self.last_prediction

    @staticmethod
    def calculate_contributions(model, features_scaled):
        return model.coef_[0] * features_scaled[0]

    def get_latest_cambridge_score(self, all_data: dict | None = None) -> int | None:
        data = self.all_data if all_data is None else all_data
        if data is None:
            self.current_cambridge_score = None
            return None

        examinations = data.get("Examinations", [])
        if not examinations:
            self.current_cambridge_score = None
            return None

        newest_exam = max(examinations, key=lambda x: x["ExaminationID"])
        self.current_cambridge_score = newest_exam["CambridgeScore"]
        return self.current_cambridge_score