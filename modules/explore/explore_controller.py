class ExploreController:
    def __init__(self, explore_view, duration_view, model):
        self.explore_view = explore_view
        self.duration_view = duration_view
        self.model = model

        self.duration_view.dates_changed.connect(self.set_selected_dates)
        self.refresh_view()

    def load_patient_data(self, all_data: dict | None, sequence: str):
        self.model.load_patient_data(all_data, sequence)
        self.duration_view.set_examinations(
            self.model.get_raw_examinations(),
            self.model.has_patient_data(),
        )
        self.model.set_selected_dates(self.duration_view.get_selected_dates())
        self.refresh_view()

    def set_sequence(self, sequence: str):
        self.model.set_sequence(sequence)
        self.model.set_selected_dates(self.duration_view.get_selected_dates())
        self.refresh_view()

    def set_selected_dates(self, selected_dates: list[str]):
        self.model.set_selected_dates(selected_dates)
        self.refresh_view()

    def set_selected_parameters(
        self,
        selected_features: list[str],
        color_map: dict[str, str],
    ):
        self.model.set_selected_parameters(selected_features, color_map)
        self.refresh_view()

    def refresh_view(self):
        filtered_dates = self.model.get_filtered_dates()
        plot_series = self.model.get_plot_series(dates=filtered_dates)
        valid_features = list(plot_series.keys())
        table_features = (
            valid_features
            if filtered_dates
            else self.model.get_selected_features()
        )
        table_rows = self.model.get_table_rows(
            selected_features=table_features,
            dates=filtered_dates,
        )
        only_one_examination = self.model.is_single_examination()

        self.explore_view.update_date_range(filtered_dates)
        self.explore_view.update_graph(
            filtered_dates, plot_series, only_one_examination
        )
        self.explore_view.update_table(
            filtered_dates, table_features, table_rows
        )