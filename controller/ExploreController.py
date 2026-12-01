from bibli import *

class ExploreController:
    def __init__(self, view, model, right_panel: QWidget | None = None):
        self.view = view
        self.model = model
        self.right_panel = right_panel

        self.group_checkboxes: dict[str, QCheckBox] = {}
        self.feature_checkboxes: dict[str, QCheckBox] = {}
        self._synching_checkboxes = False

        self.current_patient_id: int | str | None = None
        self.current_sequence_type: str = "SSFSE"

        self.from_date: str | None = None
        self.to_date: str | None = None
        self.excluded_dates: set[str] = set()

        if right_panel is not None:
            self.connect_right_panel(right_panel)
        else:
            self.refresh_view()

    # Reads patients examinations from db and resets datefilters
    def load_patient(
        self, patient_id: int | str, sequence_type: str | None = None
    ):
        
        self.current_patient_id = patient_id
        if sequence_type is not None:
            self.current_sequence_type = sequence_type

        available_dates = self.model.load_patient_examinations(
            patient_id, self.current_sequence_type
        )

        self.from_date = available_dates[0] if available_dates else None
        self.to_date = available_dates[-1] if available_dates else None
        self.excluded_dates.clear()

        if self.right_panel is not None and hasattr(self.right_panel, "set_available_dates"):
            self.right_panel.set_available_dates(available_dates)

        self.refresh_view()

    # Bare slet det lort her
    def set_sequence_type(self, sequence_type: str):
        """Switches MRI sequence and reloads data"""
        self.current_sequence_type = sequence_type.strip()
        if self.current_patient_id is not None:
            self.load_patient(self.current_patient_id, self.current_sequence_type)
        else:
            self.refresh_view()

    # Connect to right panel
    def connect_right_panel(self, right_panel: QWidget):
        self.right_panel = right_panel
        self._connect_checkboxes(right_panel)
        self._connect_date_controls(right_panel)
        self._connect_sequence_controls(right_panel)
        self.refresh_view()

    connect_parameter_panel = connect_right_panel

    # Method for checking and switching sequence, not relevant rn
    def _connect_sequence_controls(self, panel: QWidget):
        if hasattr(panel, "sequenceChanged"):
            panel.sequenceChanged.connect(self.set_sequence_type)
            return

        # Prob has to be changed, matched to the current version in mripanelview
        seq_container = getattr(panel, "mri_sequence", panel)
        ssfse_btn = getattr(seq_container, "ssfse_btn", None)
        fiesta_btn = getattr(seq_container, "fiesta_btn", None)

        if ssfse_btn is not None:
            ssfse_btn.clicked.connect(lambda: self.set_sequence_type("SSFSE"))
        if fiesta_btn is not None:
            fiesta_btn.clicked.connect(lambda: self.set_sequence_type("FIESTA"))

    # Funktion for registering when a checkbox is checked
    def _connect_checkboxes(self, panel: QWidget):
        group_cbs = getattr(panel, "group_checkboxes", None)
        feature_cbs = getattr(panel, "feature_checkboxes", None)

        if isinstance(group_cbs, dict) and isinstance(feature_cbs, dict):
            self.register_checkboxes(group_cbs, feature_cbs)
            return

        found_groups: dict[str, QCheckBox] = {}
        found_features: dict[str, QCheckBox] = {}
        known_groups = set(self.model.get_all_groups())
        known_features = set(self.model.get_all_features())

        for cb in panel.findChildren(QCheckBox):
            label = cb.text().strip()
            if label in known_groups:
                found_groups[label] = cb
            elif label in known_features:
                found_features[label] = cb

        self.register_checkboxes(found_groups, found_features)

    # Maps the checkboxes to the correct handler method, so the system reacts when a checkboxes in un/checked
    def register_checkboxes(
        self, group_checkboxes: dict[str, QCheckBox],
        feature_checkboxes: dict[str, QCheckBox],
    ):
        self.group_checkboxes = group_checkboxes
        self.feature_checkboxes = feature_checkboxes

        for group_name, cb in self.group_checkboxes.items():
            cb.toggled.connect(
                lambda checked, g=group_name: self._on_group_toggled(g, checked)
            )

        for feature_name, cb in self.feature_checkboxes.items():
            cb.toggled.connect(
                lambda checked, f=feature_name: self._on_feature_toggled(f, checked)
            )

    # Connects the UI date filters with the models date handling
    def _connect_date_controls(self, panel: QWidget):
        if hasattr(panel, "durationChanged"):
            panel.durationChanged.connect(self.set_date_filter)
            return

        from_widget = self._find_first_attr(
            panel, ["from_date_edit", "from_date_combo", "from_date", "from_input"]
        )
        to_widget = self._find_first_attr(
            panel, ["to_date_edit", "to_date_combo", "to_date", "to_input"]
        )
        exclude_widget = self._find_first_attr(
            panel, ["exclude_dates_list", "exclude_combo", "exclude_input", "exclude_dates"]
        )

        if from_widget is not None:
            self._bind_single_date_widget(from_widget, self.set_from_date)
        if to_widget is not None:
            self._bind_single_date_widget(to_widget, self.set_to_date)
        if exclude_widget is not None:
            self._bind_exclude_widget(exclude_widget)

    # Helper method, searches through objekts and finds the first attribute that matches the name given in the function
    @staticmethod
    def _find_first_attr(obj: QWidget, names: list[str]):
        for name in names:
            if hasattr(obj, name):
                return getattr(obj, name)
        return None

    # Method for handling the connecting of dates to different types of widgets: QDateEdit, QComboBox, QLineEdit
    def _bind_single_date_widget(self, widget: QWidget, setter):
        if isinstance(widget, QDateEdit):
            widget.dateChanged.connect(
                lambda qdate: setter(qdate.toString("dd/MM/yyyy"))
            )
            setter(widget.date().toString("dd/MM/yyyy"), refresh=False)
        elif isinstance(widget, QComboBox):
            widget.currentTextChanged.connect(setter)
            if widget.currentText():
                setter(widget.currentText(), refresh=False)
        elif isinstance(widget, QLineEdit):
            widget.editingFinished.connect(lambda: setter(widget.text()))
            if widget.text():
                setter(widget.text(), refresh=False)

    # Connects a widgets to the excluded dates
    def _bind_exclude_widget(self, widget: QWidget):
        if isinstance(widget, QListWidget):
            def on_list_changed():
                excluded = []
                for i in range(widget.count()):
                    item = widget.item(i)
                    if (
                        item.checkState() == Qt.CheckState.Checked
                        or item.isSelected()
                    ):
                        excluded.append(item.text().strip())
                self.set_excluded_dates(excluded)

            widget.itemChanged.connect(lambda _: on_list_changed())
            widget.itemSelectionChanged.connect(on_list_changed)
        elif isinstance(widget, QLineEdit):
            widget.editingFinished.connect(
                lambda: self.set_excluded_dates(
                    [d.strip() for d in widget.text().split(",") if d.strip()]
                )
            )
        elif isinstance(widget, QComboBox):
            widget.currentTextChanged.connect(self.toggle_excluded_date)

    # Date filtering
    # Sets the from date
    def set_from_date(self, date_value: str | QDate | None, 
        refresh: bool = True):
        if isinstance(date_value, QDate):
            date_value = date_value.toString("dd/MM/yyyy")
        self.from_date = self.model.normalize_date_str(date_value)
        if refresh:
            self.refresh_view()
    # Sets the to date
    def set_to_date(self, date_value: str | QDate | None,
        refresh: bool = True):
        if isinstance(date_value, QDate):
            date_value = date_value.toString("dd/MM/yyyy")
        self.to_date = self.model.normalize_date_str(date_value)
        if refresh:
            self.refresh_view()
    # Dictionary that sets the excluded dates for the patient, updates whenever it is changed
    def set_excluded_dates(self, dates: list[str] | set[str], refresh: bool = True):
        self.excluded_dates = {
            norm
            for d in dates
            if (norm := self.model.normalize_date_str(d)) is not None
        }
        if refresh:
            self.refresh_view()
    # Removes one date or adds one date to the excluded list and updates the view
    def toggle_excluded_date(self, date_str: str):
        norm = self.model.normalize_date_str(date_str)
        if not norm:
            return
        if norm in self.excluded_dates:
            self.excluded_dates.remove(norm)
        else:
            self.excluded_dates.add(norm)
        self.refresh_view()

    # Function that updates all three date filters and updates view
    def set_date_filter(
        self,
        from_date: str | QDate | None = None,
        to_date: str | QDate | None = None,
        excluded_dates: list[str] | set[str] | None = None,
    ):
        self.set_from_date(from_date, refresh=False)
        self.set_to_date(to_date, refresh=False)
        self.set_excluded_dates(excluded_dates or [], refresh=False)
        self.refresh_view()

    # Synchronises all feature-checkboxes, when a groupcheckbox is checked or unchecked
    def _on_group_toggled(self, group_name: str, is_checked: bool):
        if self._synching_checkboxes:
            return

        self._syncing_checkboxes = True
        try:
            for feature_name in self.model.get_features_for_group(group_name):
                if feature_name in self.feature_checkboxes:
                    self.feature_checkboxes[feature_name].setChecked(is_checked)
        finally:
            self._syncing_checkboxes = False

        self.refresh_view()

    # Connects a feature checkbox to the view, and makes sure when a feature is un/checked, it updates the view accordingly
    def _on_feature_toggled(self, feature_name: str, _is_checked: bool):
        if self._synching_checkboxes:
            return

        group_name = self.model.get_group_for_feature(feature_name)
        if group_name and group_name in self.group_checkboxes:
            group_features = self.model.get_features_for_group(group_name)
            any_checked = any(
                self.feature_checkboxes[f].isChecked()
                for f in group_features
                if f in self.feature_checkboxes
            )

            self._syncing_checkboxes = True
            try:
                self.group_checkboxes[group_name].setChecked(any_checked)
            finally:
                self._syncing_checkboxes = False

        self.refresh_view()

    # Returns a list of all the names of the features that are checked
    def get_selected_features(self) -> list[str]:
        selected = []
        for feature_name in self.model.get_all_features():
            cb = self.feature_checkboxes.get(feature_name)
            if cb is not None and cb.isChecked():
                selected.append(feature_name)
        return selected

    # Update graph and table
    def refresh_view(self):
        selected_features = self.get_selected_features()
        filtered_dates = self.model.get_filtered_dates(
            from_date=self.from_date,
            to_date=self.to_date,
            excluded_dates=self.excluded_dates,
        )

        plot_series = self.model.get_plot_series(selected_features, filtered_dates)
        table_rows = self.model.get_table_rows(selected_features, filtered_dates)

        self.view.update_date_range(filtered_dates)
        self.view.update_graph(filtered_dates, plot_series)
        self.view.update_table(filtered_dates, selected_features, table_rows)