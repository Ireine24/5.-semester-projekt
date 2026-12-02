from bibli import *

class ExploreController:
    def __init__(self, view, model, right_panel: QWidget | None = None):
        self.view = view
        self.model = model
        self.right_panel = right_panel

        self.group_checkboxes: dict[str, QCheckBox] = {}
        self.feature_checkboxes: dict[str, QCheckBox] = {}
        self._syncing_checkboxes = False

        self.current_patient_id: int | str | None = None
        self.current_sequence_type: str = "SSFSE"
        self.excluded_dates: set[str] = set()
        self.only_one_examination = False

        if right_panel is not None:
            self.connect_right_panel(right_panel)
        else:
            self.refresh_view()

    # Reads patient data directly from db_handler.allData (is called when patient_selected)
    def load_from_db_handler(self, sequence_type: str | None = None):
        if sequence_type is not None:
            self.model.current_sequence_type = sequence_type.strip()

        db_handler = getattr(self.model, "db_handler", None)
        all_data = getattr(db_handler, "allData", None) if db_handler else None

        print("--- Debug Explore ---")
        print("all_data er None?:", all_data is None)
        self.only_one_examination = False
        if all_data is not None:
            print("Antal Examinations:", len(all_data["Examinations"]))
            self.only_one_examination = len(all_data["Examinations"]) == 1
            print("Antal Radiomics:", len(all_data["Radiomics"]))
            seqs = {row["SequenceType"]for row in all_data["Radiomics"]}
            print("Sekvenser i DB:", seqs, "| Valgt:", self.model.current_sequence_type)
            new_patient_id = all_data["Patient"]["PatientID"]
            if new_patient_id != self.current_patient_id:
                self.excluded_dates.clear()

            dates = self.model.load_from_all_data(
                all_data, self.model.current_sequence_type
            )
            print("Indlæste datoer i ExploreModel:", dates)
            self.current_patient_id = new_patient_id
        
        self.refresh_view()


    # Connect to right panel
    def connect_right_panel(self, right_panel: QWidget):
        self.right_panel = right_panel
        self._connect_checkboxes(right_panel)
        self._connect_date_controls(right_panel)
        self.refresh_view()

    # Finds and connects group and feature checkboxes in the right panel
    def _connect_checkboxes(self, panel: QWidget):
        features_panel = getattr(panel, "features_panel", None)
        if features_panel is not None and hasattr(features_panel, "set_feature_groups"):
            features_panel.set_feature_groups(self.model.feature_groups)
            self.register_checkboxes(
                features_panel.group_checkboxes,
                features_panel.feature_checkboxes,
            )
            return
        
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

    # Connects DurationPanel to the date filtering
    def _connect_date_controls(self, panel: QWidget):
        duration_panel = getattr(panel, "duration", None)
        if duration_panel is not None and hasattr(duration_panel, "dates_changed"):
            duration_panel.dates_changed.connect(self.set_selected_dates)

    def set_selected_dates(self, selected_dates: list[str]):
        available = set(self.model.get_available_dates())
        selected_norm = {
            norm 
            for d in selected_dates
            if (norm := self.model.normalize_date_str(d)) is not None
        }
        self.excluded_dates = available - selected_norm
        print("set_selected_dates:", selected_dates, "| excluded:", self.excluded_dates)
        self.refresh_view()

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

    def select_group(self, group_name: str):
        if group_name not in self.group_checkboxes:
            raise ValueError(f"Unknown feature group: {group_name}")

        self._syncing_checkboxes = True
        try:
            for current_group, group_checkbox in self.group_checkboxes.items():
                is_selected = current_group == group_name
                group_checkbox.setChecked(is_selected)

                for feature_name in self.model.get_features_for_group(current_group):
                    feature_checkbox = self.feature_checkboxes.get(feature_name)
                    if feature_checkbox is not None:
                        feature_checkbox.setChecked(is_selected)
        finally:
            self._syncing_checkboxes = False

        self.refresh_view()

    # Synchronises all feature-checkboxes, when a groupcheckbox is checked or unchecked
    def _on_group_toggled(self, group_name: str, is_checked: bool):
        if self._syncing_checkboxes:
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
        if self._syncing_checkboxes:
            return

        group_name = self.model.get_group_for_feature(feature_name)
        if group_name and group_name in self.group_checkboxes:
            group_features = [
                f
                for f in self.model.get_features_for_group(group_name)
                if f in self.feature_checkboxes
            ]
            all_checked = bool(group_features) and all(
                self.feature_checkboxes[f].isChecked() for f in group_features
            )
            self._syncing_checkboxes = True
            try:
                self.group_checkboxes[group_name].setChecked(all_checked)
            finally:
                self._syncing_checkboxes = False

        self.refresh_view()

    # Returns a list of all the names of the features that are checked
    def get_selected_features(self) -> list[str]:
        return [
            feature_name
            for feature_name in self.model.get_all_features()
            if (cb := self.feature_checkboxes.get(feature_name)) is not None
            and cb.isChecked()
        ]

    # Update graph and table
    def refresh_view(self):
        selected_features = self.get_selected_features()
        filtered_dates = self.model.get_filtered_dates(self.excluded_dates)

        plot_series = self.model.get_plot_series(selected_features, filtered_dates)
        valid_features = list(plot_series.keys())
        table_rows = self.model.get_table_rows(valid_features, filtered_dates)

        self.view.update_date_range(filtered_dates)
        self.view.update_graph(filtered_dates, plot_series, self.only_one_examination)
        self.view.update_table(filtered_dates, valid_features, table_rows)