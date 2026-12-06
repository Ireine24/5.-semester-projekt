from bibli import *

from modules.utility.config import DEFAULT_MRI_SEQUENCE
from modules.utility.helpers import (
    calc_pct_change,
    clean_feature_name,
    normalize_date_str,
    parse_date,
)


class ExploreModel:
    def __init__(self):
        self.all_data: dict | None = None
        self.current_patient_id: int | None = None
        self.current_sequence_type: str = DEFAULT_MRI_SEQUENCE
        self.examinations: dict[str, dict[str, float]] = {}
        self.excluded_dates: set[str] = set()
        self.selected_features: list[str] = []
        self.feature_colors: dict[str, str] = {}

    def load_patient_data(
        self,
        all_data: dict | None,
        sequence_type: str | None = None,
    ) -> list[str]:
        if sequence_type is not None:
            self.current_sequence_type = sequence_type.strip()

        self.all_data = all_data

        if not all_data:
            self.current_patient_id = None
            self.examinations = {}
            self.excluded_dates.clear()
            return []

        new_patient_id = all_data["Patient"]["PatientID"]
        if new_patient_id != self.current_patient_id:
            self.excluded_dates.clear()

        self.current_patient_id = new_patient_id
        self._rebuild_examinations()
        return self.get_available_dates()

    def set_sequence(self, sequence_type: str) -> list[str]:
        self.current_sequence_type = sequence_type.strip()
        if self.all_data is None:
            self.examinations = {}
            return []

        self._rebuild_examinations()
        return self.get_available_dates()

    def _rebuild_examinations(self):
        if not self.all_data:
            self.examinations = {}
            return

        exam_id_to_date: dict[int, str] = {}
        for exam in self.all_data.get("Examinations", []):
            date_str = normalize_date_str(exam["Date"])
            if date_str is not None:
                exam_id_to_date[exam["ExaminationID"]] = date_str

        parsed: dict[str, dict[str, float]] = {}
        for row in self.all_data.get("Radiomics", []):
            if (
                str(row["SequenceType"]).strip().upper()
                != self.current_sequence_type.upper()
            ):
                continue

            date_str = exam_id_to_date.get(row["ExaminationID"])
            val = row["FeatureValue"]
            if date_str is None or val is None:
                continue

            feature_name = clean_feature_name(row["FeatureName"])
            parsed.setdefault(date_str, {})[feature_name] = float(val)

        self.examinations = self._sort_examinations(parsed)

    @staticmethod
    def _sort_examinations(
        exams: dict[str, dict[str, float]]
    ) -> dict[str, dict[str, float]]:
        sorted_keys = sorted(
            exams.keys(),
            key=lambda d: parse_date(d) or datetime.min,
        )
        return {k: exams[k] for k in sorted_keys}

    def is_single_examination(self) -> bool:
        return (
            self.all_data is not None
            and len(self.all_data.get("Examinations", [])) == 1
        )

    def get_raw_examinations(self) -> list:
        if not self.all_data:
            return []
        return list(self.all_data.get("Examinations", []))

    def has_patient_data(self) -> bool:
        return self.current_patient_id is not None

    def get_available_dates(self) -> list[str]:
        return list(self.examinations.keys())

    def set_selected_dates(self, selected_dates: list[str]):
        available = set(self.get_available_dates())
        selected_norm = {
            norm
            for d in selected_dates
            if (norm := normalize_date_str(d)) is not None
        }
        self.excluded_dates = available - selected_norm

    def get_filtered_dates(self) -> list[str]:
        return [
            date_str
            for date_str in self.get_available_dates()
            if date_str not in self.excluded_dates
        ]

    def set_selected_parameters(
        self,
        selected_features: list[str],
        color_map: dict[str, str],
    ):
        self.selected_features = list(selected_features)
        self.feature_colors = dict(color_map)

    def get_selected_features(self) -> list[str]:
        return list(self.selected_features)

    @staticmethod
    def _format_raw_value(value: float) -> str:
        if value == int(value) and abs(value) >= 1000:
            return f"[{int(value)}]"
        return f"[{value:g}]"

    @staticmethod
    def _format_pct_delta(pct: float) -> str:
        rounded = round(pct)
        if rounded == 0:
            return "+ 0%"
        sign = "-" if rounded < 0 else "+"
        return f"{sign} {abs(rounded)}%"

    def get_plot_series(
        self,
        selected_features: list[str] | None = None,
        dates: list[str] | None = None,
    ) -> dict[str, dict]:
        active_dates = self.get_filtered_dates() if dates is None else dates
        features = (
            self.selected_features if selected_features is None else selected_features
        )

        if not active_dates:
            return {}

        series = {}
        baseline_date = active_dates[0]

        for feature in features:
            if feature not in self.examinations.get(baseline_date, {}):
                continue

            baseline_val = self.examinations[baseline_date][feature]
            pct_values = []

            for date_str in active_dates:
                raw_val = self.examinations.get(date_str, {}).get(feature)
                if raw_val is None:
                    pct_values.append(None)
                else:
                    pct = calc_pct_change(raw_val, baseline_val)
                    pct_values.append(round(pct, 2))

            series[feature] = {
                "values": pct_values,
                "color": self.feature_colors.get(feature, "#1d1a7a"),
            }

        return series

    def get_table_rows(
        self,
        selected_features: list[str] | None = None,
        dates: list[str] | None = None,
    ) -> list[list[str]]:
        active_dates = self.get_filtered_dates() if dates is None else dates
        features = (
            self.selected_features if selected_features is None else selected_features
        )

        if not active_dates:
            return []

        baseline_date = active_dates[0]
        valid_features = [
            f for f in features if f in self.examinations.get(baseline_date, {})
        ]

        rows = []
        for row_idx, date_str in enumerate(active_dates):
            row_cells = []
            for feature in valid_features:
                curr_val = self.examinations.get(date_str, {}).get(feature)
                if curr_val is None:
                    row_cells.append("-")
                elif row_idx == 0:
                    row_cells.append(self._format_raw_value(curr_val))
                else:
                    prev_date = active_dates[row_idx - 1]
                    prev_val = self.examinations.get(prev_date, {}).get(feature)
                    if prev_val is None:
                        row_cells.append("-")
                    else:
                        pct = calc_pct_change(curr_val, prev_val)
                        row_cells.append(self._format_pct_delta(pct))
            rows.append(row_cells)
        return rows