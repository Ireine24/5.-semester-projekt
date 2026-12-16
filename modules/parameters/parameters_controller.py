from bibli import *

class ParametersController(QObject):
    parameters_changed = pyqtSignal(list, dict)
    dates_changed = pyqtSignal(list)

    def __init__(self, view, duration_view, model):
        super().__init__()
        self.view = view
        self.duration_view = duration_view
        self.model = model

        self.view.set_feature_groups(self.model.get_feature_groups())
        self.view.group_toggled.connect(self._on_group_toggled)
        self.view.feature_toggled.connect(self._on_feature_toggled)
        self.duration_view.dates_changed.connect(self.dates_changed.emit)
        
    def set_patient_data(self, all_data: dict | None):
        examinations = list(all_data.get("Examinations", [])) if all_data else []
        has_patient = all_data is not None
        self.duration_view.set_examinations(examinations, has_patient)
        
    def get_selected_dates(self) -> list[str]:
        return self.duration_view.get_selected_dates()

    def select_group(self, group_name: str):
        self.model.select_only_group(group_name)
        self._sync_view_and_emit()

    def get_selected_parameters(self) -> tuple[list[str], dict[str, str]]:
        return (
            self.model.get_selected_features(),
            self.model.get_selected_color_map(),
        )

    def _on_group_toggled(self, group_name: str, is_checked: bool):
        self.model.set_group_selected(group_name, is_checked)
        self._sync_view_and_emit()

    def _on_feature_toggled(self, feature_name: str, is_checked: bool):
        self.model.set_feature_selected(feature_name, is_checked)
        self._sync_view_and_emit()

    def _sync_view_and_emit(self):
        selected_features = self.model.get_selected_features()
        selected_groups = self.model.get_selected_groups()
        color_map = self.model.get_selected_color_map()

        self.view.set_selection_state(selected_groups, set(selected_features))
        self.parameters_changed.emit(selected_features, color_map)
        
        