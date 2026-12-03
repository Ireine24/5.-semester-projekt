from bibli import *
from model.ExploreModel import ExploreModel #Not precisely the correct way to do this...

class ProbabilityModel:
    def __init__(self):
        self.models = {}

        # Load the trained models (both scaler and classifier) for each sequence
        for sequence in ["FIESTA","SSFSE"]:
            with open(f"model/{sequence}_classification_model.pkl", 'rb') as file:
                    self.models[sequence] = pickle.load(file)

    def EstimateProbability(self,sequence, allData):

        # Select model and scaler based on the sequence
        model, scaler = self.models[sequence]

        # Get the feature names used during training
        feature_names = scaler.feature_names_in_

        # Get newest examination for the given sequence
        all_examinations = [row["ExaminationID"] for row in allData["Radiomics"] if row["SequenceType"] == sequence]
        newest_examination = max(all_examinations)  # Get the newest examination ID

        # Extract the features for the newest examination
        features = pd.DataFrame(columns=feature_names)

        for row in allData["Radiomics"]:
            if (row["SequenceType"] == sequence and row["ExaminationID"] == newest_examination and row["FeatureName"] in feature_names):
                features.loc[0, row["FeatureName"]] = row["FeatureValue"]

        # Scale the features
        features_scaled = scaler.transform(features)

        # Get the probability 
        probability = model.predict_proba(features_scaled)[0, 1] 

        # Calculate feature contributions
        contributions = self.CalculateContributions(model, features_scaled) 

        # Retrieve model coefficients
        coefficients = model.coef_[0]

        display_feature_names = [
            ExploreModel.clean_feature_name(name) for name in feature_names
        ]
        return probability, contributions, display_feature_names, coefficients

    def CalculateContributions(self, model, features_scaled):

        # Calculate the contributions of each feature to the prediction
        contributions = model.coef_[0]*features_scaled[0]

        return contributions