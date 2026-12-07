from bibli import *

from modules.utility.widgets import BorderedFeatureCheckBox

class FeatureSelectionPanel(QFrame):
    group_toggled = pyqtSignal(str, bool)
    feature_toggled = pyqtSignal(str, bool)

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        title = QLabel("Features")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        main_layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.container = QWidget()
        self.checkbox_layout = QVBoxLayout(self.container)
        self.checkbox_layout.setContentsMargins(4, 4, 4, 4)
        self.checkbox_layout.setSpacing(4)
        self.checkbox_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)

        self.group_checkboxes: dict[str, QCheckBox] = {}
        self.feature_checkboxes: dict[str, QCheckBox] = {}

    def set_feature_groups(self, feature_groups: dict[str, list[str]]):
        while self.checkbox_layout.count():
            item = self.checkbox_layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())

        self.group_checkboxes.clear()
        self.feature_checkboxes.clear()

        for group_name, features in feature_groups.items():
            group_cb = BorderedFeatureCheckBox(group_name)
            group_cb.setStyleSheet("font-weight: bold;")
            group_cb.toggled.connect(
                lambda checked, g=group_name: self.group_toggled.emit(g, checked)
            )
            self.checkbox_layout.addWidget(group_cb)
            self.group_checkboxes[group_name] = group_cb

            features_layout = QVBoxLayout()
            features_layout.setContentsMargins(20, 0, 0, 8)
            features_layout.setSpacing(3)

            for feature_name in features:
                feature_cb = BorderedFeatureCheckBox(feature_name)
                feature_cb.toggled.connect(
                    lambda checked, f=feature_name: self.feature_toggled.emit(
                        f, checked
                    )
                )
                features_layout.addWidget(feature_cb)
                self.feature_checkboxes[feature_name] = feature_cb

            self.checkbox_layout.addLayout(features_layout)

    def set_selection_state(
        self, checked_groups: set[str], checked_features: set[str]
    ):
        for group_name, cb in self.group_checkboxes.items():
            cb.blockSignals(True)
            cb.setChecked(group_name in checked_groups)
            cb.blockSignals(False)

        for feature_name, cb in self.feature_checkboxes.items():
            cb.blockSignals(True)
            cb.setChecked(feature_name in checked_features)
            cb.blockSignals(False)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())