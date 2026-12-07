from bibli import *

class ParametersController(QObject):
    parameters_changed = pyqtSignal(list, dict)

    def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        self.view.set_feature_groups(self.model.get_feature_groups())
        self.view.group_toggled.connect(self._on_group_toggled)
        self.view.feature_toggled.connect(self._on_feature_toggled)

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
        
        