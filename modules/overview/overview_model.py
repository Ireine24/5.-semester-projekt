from bibli import *
from statistics import mean

from modules.utility.config import (
    DEFAULT_MRI_SEQUENCE,
    OVERVIEW_CATEGORIES,
    OVERVIEW_CATEGORY_COLORS,
)
from modules.utility.helpers import calc_pct_change, parse_date

class OverviewModel:
    def __init__(self, initial_sequence: str = DEFAULT_MRI_SEQUENCE):
        self.all_data: dict | None = None
        self.selected_sequence: str = initial_sequence

    def set_patient_data(self, all_data: dict | None):
        self.all_data = all_data

    def set_sequence(self, sequence: str):
        self.selected_sequence = sequence.strip()

    def is_single_examination(self) -> bool:
        return (
            self.all_data is not None
            and len(self.all_data.get("Examinations", [])) == 1
        )

    @staticmethod
    def _percentage_change(current_values: dict, reference_values: dict) -> float | None:
        changes = [
            calc_pct_change(current, reference)
            for feature, current in current_values.items()
            if (reference := reference_values.get(feature)) not in (None, 0)
        ]
        return mean(changes) if changes else None

    @staticmethod
    def _format_change(change: float | None) -> str:
        if change is None:
            return "-"
        return f"{change:+.1f}%"

    def build_timeline(
        self,
        all_data: dict | None = None,
        sequence: str | None = None,
    ) -> dict:
        data = self.all_data if all_data is None else all_data
        active_sequence = self.selected_sequence if sequence is None else sequence

        if data is None:
            return {
                "dates": [],
                "series": {},
                "rows": [],
                "recent_changes": {},
            }

        exam_dates = {}
        for exam in data.get("Examinations", []):
            parsed_date = parse_date(exam["Date"])
            if parsed_date is not None:
                exam_dates[exam["ExaminationID"]] = parsed_date

        measurements: dict[int, dict[str, dict[str, float]]] = {}
        for item in data.get("Radiomics", []):
            category = item["CategoryName"]
            if (
                category not in OVERVIEW_CATEGORIES
                or str(item["SequenceType"]).strip().upper() != active_sequence.upper()
                or item["ExaminationID"] not in exam_dates
                or item["FeatureValue"] is None
            ):
                continue

            exam_id = item["ExaminationID"]
            measurements.setdefault(exam_id, {}).setdefault(category, {})[
                item["FeatureName"]
            ] = float(item["FeatureValue"])

        exam_ids = sorted(
            exam_dates,
            key=lambda exam_id: (exam_dates[exam_id], exam_id),
        )

        dates = [exam_dates[exam_id].strftime("%d/%m/%Y") for exam_id in exam_ids]
        examinations = [measurements.get(exam_id, {}) for exam_id in exam_ids]

        series = {}
        for category in OVERVIEW_CATEGORIES:
            first_data_index = next(
                (
                    index
                    for index, examination in enumerate(examinations)
                    if examination.get(category)
                ),
                None,
            )

            baseline = (
                examinations[first_data_index].get(category, {})
                if first_data_index is not None
                else {}
            )

            values = []
            for index, examination in enumerate(examinations):
                current = examination.get(category, {})
                if not baseline or not current:
                    values.append(None)
                elif index == first_data_index:
                    values.append(0.0)
                else:
                    change = self._percentage_change(current, baseline)
                    values.append(round(change, 2) if change is not None else None)

            series[category] = {
                "values": values,
                "color": OVERVIEW_CATEGORY_COLORS[category],
            }

        rows = []
        for index, date_str in enumerate(dates):
            row = [date_str]
            for category in OVERVIEW_CATEGORIES:
                if index == 0:
                    row.append("-")
                    continue

                current = examinations[index].get(category, {})
                previous = examinations[index - 1].get(category, {})
                change = self._percentage_change(current, previous)
                row.append(self._format_change(change))
            rows.append(row)

        recent_changes = {
            category: (
                self._percentage_change(
                    examinations[-1].get(category, {}),
                    examinations[-2].get(category, {}),
                )
                if len(examinations) > 1
                else None
            )
            for category in OVERVIEW_CATEGORIES
        }

        return {
            "dates": dates,
            "series": series,
            "rows": rows,
            "recent_changes": recent_changes,
        }