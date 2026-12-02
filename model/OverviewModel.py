from datetime import datetime
from statistics import mean

from overview_config import OVERVIEW_CATEGORIES, OVERVIEW_CATEGORY_COLORS

class OverviewModel:
    """
    Class overview:
    - OverviewModel: Processes examination and radiomics data for the Overview View.
      It calculates percentage changes, prepares timeline data, and formats values
      for the graph and table.
    """

    # Attempts to convert a date string into a datetime object.
    @staticmethod # Marks the method as independent of the class instance.
    def _parse_date(value):
        # Supports dates in YYYYMMDD and DD/MM/YYYY format.
        for date_format in ("%Y%m%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(str(value), date_format)
            except (TypeError, ValueError):
                continue

        # Returns None if the date does not match either supported format.
        return None

    # Calculates the average percentage change between two sets of feature values.
    @staticmethod
    def _percentage_change(current_values, reference_values):
        # Calculates the percentage change for features present in both examinations.
        # Features with a missing or zero reference value are excluded.
        changes = [
            ((current - reference) / abs(reference)) * 100
            for feature, current in current_values.items()
            if (reference := reference_values.get(feature)) not in (None, 0)
        ]

        # Returns the average change, or None if no valid comparisons were found.
        return mean(changes) if changes else None

    # Prepares all data required by the Overview timeline for the selected sequence.
    def build_timeline(self, all_data, sequence):
        # Returns empty data structures if no examination data is available.
        if all_data is None:
            return {
                "dates": [],
                "series": {},
                "rows": [],
                "recent_changes": {},
            }

        # Parses examination dates and associates each valid date with its examination ID.
        exam_dates = {}
        for exam in all_data.get("Examinations", []):
            parsed_date = self._parse_date(exam["Date"])
            if parsed_date is not None:
                exam_dates[exam["ExaminationID"]] = parsed_date

        # Groups radiomics feature values by examination, category, and feature name.
        measurements = {}
        for item in all_data.get("Radiomics", []):
            category = item["CategoryName"]

            # Filters out unsupported categories, other sequences, examinations without
            # valid dates, and measurements without a feature value.
            if (
                category not in OVERVIEW_CATEGORIES
                or item["SequenceType"].upper() != sequence.upper()
                or item["ExaminationID"] not in exam_dates
                or item["FeatureValue"] is None
            ):
                continue

            exam_id = item["ExaminationID"]

            # Stores each feature value under its examination and category.
            measurements.setdefault(exam_id, {}).setdefault(category, {})[
                item["FeatureName"]
            ] = float(item["FeatureValue"])

        # Sorts examinations chronologically, using the examination ID as a secondary key.
        exam_ids = sorted(
            exam_dates,
            key=lambda exam_id: (exam_dates[exam_id], exam_id),
        )

        # Creates a list of formatted dates and their corresponding measurements.
        dates = [exam_dates[exam_id].strftime("%d/%m/%Y") for exam_id in exam_ids]
        examinations = [measurements.get(exam_id, {}) for exam_id in exam_ids]

        # Prepares the graph data for each category.
        series = {}
        for category in OVERVIEW_CATEGORIES:

            # Finds the first examination containing measurements for this category.
            first_data_index = next(
                (
                    index for index, examination in enumerate(examinations)
                    if examination.get(category)
                ),
                None,
            )

            # Uses the first available examination as the baseline for percentage changes.
            baseline = (
                examinations[first_data_index].get(category, {})
                if first_data_index is not None
                else {}
            )

            values = []
            for index, examination in enumerate(examinations):
                current = examination.get(category, {})

                # Leaves the value empty if no baseline or current measurements exist.
                if not baseline or not current:
                    values.append(None)

                # The baseline examination is represented as 0% change.
                elif index == first_data_index:
                    values.append(0.0)

                # Calculates the percentage change relative to the baseline examination.
                else:
                    change = self._percentage_change(current, baseline)
                    values.append(round(change, 2) if change is not None else None)

            # Stores the calculated values and assigned color for the graph.
            series[category] = {
                "values": values,
                "color": OVERVIEW_CATEGORY_COLORS[category],
            }

        # Prepares the table rows, comparing each examination with the previous one.
        rows = []
        for index, date in enumerate(dates):
            row = [date]

            for category in OVERVIEW_CATEGORIES:

                # The first examination has no previous examination to compare against.
                if index == 0:
                    row.append("-")
                    continue

                # Retrieves the current and previous examination's measurements.
                current = examinations[index].get(category, {})
                previous = examinations[index - 1].get(category, {})

                # Calculates and formats the percentage change between examinations.
                change = self._percentage_change(current, previous)
                row.append(self._format_change(change))

            rows.append(row)

        # Calculates the percentage change between the two most recent examinations.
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

        # Returns the prepared data for the Overview View to display.
        return {
            "dates": dates,
            "series": series,
            "rows": rows,
            "recent_changes": recent_changes,
        }

    # Converts a percentage change into a string suitable for display in the table.
    @staticmethod
    def _format_change(change):
        # Uses a dash when no valid percentage change could be calculated.
        if change is None:
            return "-"

        # Formats the percentage with an explicit sign and one decimal place.
        return f"{change:+.1f}%"