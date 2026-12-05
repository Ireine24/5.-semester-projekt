class ProbabilityStageController:
    def __init__(self, probability_view, stage_view, model):
        self.probability_view = probability_view
        self.stage_view = stage_view
        self.model = model

        self.probability_view.explain_requested.connect(
            self._on_explain_probability
        )
        self.stage_view.explain_requested.connect(self._on_explain_stage)

    def update_patient_data(self, all_data: dict | None, sequence: str):
        self.model.set_patient_data(all_data, sequence)
        self._refresh_probability()
        self._refresh_stage()

    def update_sequence(self, sequence: str):
        self.model.set_sequence(sequence)

        if not self.model.has_patient_data():
            self.probability_view.show_no_patient_message()
            return

        self._refresh_probability()

    def _refresh_probability(self):
        prediction = self.model.estimate_probability()
        if prediction is None:
            self.probability_view.clear_probability()
            return

        self.probability_view.update_probability(prediction["probability"])

    def _refresh_stage(self):
        cambridge_score = self.model.get_latest_cambridge_score()
        if cambridge_score is None:
            self.stage_view.clear_stage()
            return

        self.stage_view.update_stage(cambridge_score)

    def _on_explain_probability(self):
        prediction = self.model.last_prediction
        if prediction is None:
            self.probability_view.show_no_patient_message()
            return

        self.probability_view.show_explanation_dialog(
            feature_names=prediction["feature_names"],
            contributions=prediction["contributions"],
            coefficients=prediction["coefficients"],
            probability=prediction["probability"],
        )

    def _on_explain_stage(self):
        score = self.model.current_cambridge_score
        if score is None:
            self.stage_view.show_no_patient_message()
            return

        self.stage_view.show_explanation_dialog(score)