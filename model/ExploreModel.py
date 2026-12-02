from bibli import *

class ExploreModel:
    # Date formats used to translate the .db datetype of yyyymmdd to dd/mm/yyyy
    DATE_FORMATS = ("%Y%m%d", "%d/%m/%Y")

    # Used as a fallback if db_handler does not work
    DEFAULT_FEATURE_GROUPS = {
        "Fibrosis": [
            "Firstorder Entropy",
            "Sum Entropy",
            "Dependence Entropy",
            "Difference Entropy",
            "Joint Entropy",
        ],
        "Endocrine Insufficiency": [
            "High Gray Level Emphasis",
            "Cluster SHade",
            "Imc2",
            "Sum Squares",
            "Cluster Prominence",
        ],
        "Exocrine Insufficiency": [
            "Cluster Tendency",
            "Contrast",
            "Difference Average",
            "Gray Level Variance",
        ],
    }

    # Putting the db_handler object inside the __init__ to use for the other functions in the model
    def __init__(self, db_handler=None):
        self.db_handler = db_handler
        self.current_patient_id: int | None = None #Type hinting
        self.current_sequence_type: str = "SSFSE"
        self.feature_colors: dict[str, str] = {}

        if self.db_handler is not None and hasattr(self.db_handler, "getFeatureGroups"):
            raw_groups = self.db_handler.getFeatureGroups()
            self.feature_groups = {
                group: [self.clean_feature_name(f) for f in features]
                for group, features in raw_groups.items()
                if group.casefold() != "pred_model"
            }
        self.examinations: dict[str, dict[str, float]] = {}


    def load_from_all_data(
        self, all_data: dict | None, sequence_type: str = "SSFSE"
    ) -> list[str]:
        """
        Reads examinations and radiomics values directly from db_handler.allData for the chosen
        mri sequence. Returns sorted dates in the format ("dd/mm/yyyy")
        """
        self.current_sequence_type = sequence_type.strip()

        if not all_data:
            self.current_patient_id = None
            self.examinations = {}
            return []

        self.current_patient_id = all_data["Patient"]["PatientID"]

        # Map examinationID to normalised dates
        exam_id_to_date: dict[int, str] = {}
        for exam in all_data["Examinations"]:
            date_str = self.normalize_date_str(exam["Date"])
            if date_str is not None:
                exam_id_to_date[exam["ExaminationID"]] = date_str

        # Filter radiomics on chosen sequence and build dictionary per examination
        parsed: dict[str, dict[str, float]] = {}
        for row in all_data["Radiomics"]:
            if (
                str(row["SequenceType"]).strip().upper()
                != self.current_sequence_type.upper()
            ):
                continue

            date_str = exam_id_to_date.get(row["ExaminationID"])
            val = row["FeatureValue"]
            if date_str is None or val is None:
                continue

            feature_name = self.clean_feature_name(row["FeatureName"])
            parsed.setdefault(date_str, {})[feature_name] = float(val)

        self.examinations = self._sort_examinations(parsed)
        return self.get_available_dates()

    # Method for converting the date in the database to a datetime objekt in python that can be plotted
    # It is needed to sort chronologically
    # Classmethod is used to tell the compiler this method is connected to the class instead of the objekt
    # Used because this method does not care which patient is selected, only the DATE_FORMATS, which is common for the whole class
    @classmethod
    def parse_date(cls, date_str: str | int | None) -> datetime | None:
        # Reject empty inputs
        if date_str is None:
            return None
        cleaned = str(date_str).strip()
        if not cleaned:
            return None
        # Looks for what format the time is formatted in, and turns it to a datetime objekt
        for fmt in cls.DATE_FORMATS:
            try:
                return datetime.strptime(cleaned, fmt)
            except ValueError:
                continue
        return None

    # Normalizes the datetime objekts returned from parse_date to the textformat dd/mm/yyyy
    @classmethod
    def normalize_date_str(cls, date_str: str | int | None) -> str | None:
        dt = cls.parse_date(date_str)
        return dt.strftime("%d/%m/%Y") if dt else None

    def _sort_examinations(
        self, exams: dict[str, dict[str, float]]
    ) -> dict[str, dict[str, float]]:
        # Sorted() sorts either alphabetically or numerically
        sorted_keys = sorted( 
            exams.keys(), # Retrieve alle dates from the exams dict
            key=lambda d: self.parse_date(d) or datetime.min, # Key= tells sorted() what value to 
        )
        return {k: exams[k] for k in sorted_keys}

    # Returnerer de tilgængelige examinations for den valgte patient
    def get_available_dates(self) -> list[str]:
        return list(self.examinations.keys())

    # Filtrer de dates som er valgt i det højre panel, så graf og tabel udelukkende plotter det
    def get_filtered_dates(
        self, excluded_dates: set[str] | list[str] | None = None,
    ) -> list[str]:
        excluded_norm = {
            norm
            for d in (excluded_dates or [])
            if (norm := self.normalize_date_str(d)) is not None
        }
        return [
            date_str 
            for date_str in self.get_available_dates()
            if date_str not in excluded_norm
        ]

    # Groups, features and colours

    # Henter alle grupper i datasættet
    def get_all_groups(self) -> list[str]:
        return list(self.feature_groups.keys())

    # Henter alle features i datasættet
    def get_all_features(self) -> list[str]:
        features = []
        for group_features in self.feature_groups.values():
            features.extend(group_features)
        return features


    # Two feautures used to control checked groups and features
    # This checks when you check a group on or off
    def get_features_for_group(self, group_name: str) -> list[str]:
        return list(self.feature_groups.get(group_name, []))

    # This checks when a feature is checked on or off, which group it is connected to
    def get_group_for_feature(self, feature_name: str) -> str | None:
        for group_name, features in self.feature_groups.items():
            if feature_name in features:
                return group_name
        return None

    # Gets the corresponding color for a given feature
    def get_color(self, feature_name: str, index: int = 0) -> str:
        if feature_name not in self.feature_colors:
            hue = random.randint(0, 359) # Random color
            saturation = random.randint(160, 235) # Make color nice and bright
            value = random.randint(110, 200) # Make it dark enough to see with the white background
            self.feature_colors[feature_name] = QColor.fromHsv(
                hue, saturation, value
            ).name()
            
        return self.feature_colors[feature_name]

    # Calculation of %Delta for graph and table
    # Method that calculates change for given feature
    @staticmethod
    def _calc_pct_change(current: float, reference: float) -> float:
        if reference == 0:
            return 0.0
        return ((current - reference) / abs(reference)) *100.0

    # Formats the raw numbers into the numbers shown on the table
    @staticmethod
    def _format_raw_value(value: float) -> str:
        if value == int(value) and abs(value) >= 1000:
            return f"[{int(value)}]"
        return f"[{value:g}]"


    # Formats the given change into a % for the table
    @staticmethod
    def _format_pct_delta(pct: float) -> str:
        rounded = round(pct)
        if rounded == 0:
            return "+ 0%"
        sign = "-" if rounded < 0 else "+"
        return f"{sign} {abs(rounded)}%"
    
    # Method that builds the lines for the features,
    def get_plot_series(
        self, selected_features: list[str], dates: list[str]
    ) -> dict[str, dict]:

       # if not dates are chosen or no patient is chosen, end method
        if not dates:
            return {}

        # set baseline
        series = {}
        baseline_date = dates[0]

        # Go through every chosen feature
        for idx, feature in enumerate(selected_features):
            if feature not in self.examinations.get(baseline_date, {}):
                continue

            baseline_val = self.examinations[baseline_date][feature]
            pct_values = []

            # Calculate percent change for each date for every chosen feature
            for date_str in dates:
                raw_val = self.examinations.get(date_str, {}).get(feature)
                if raw_val is None:
                    pct_values.append(None)
                else:
                    pct = self._calc_pct_change(raw_val, baseline_val)
                    pct_values.append(round(pct,2))

            # Save values and colours in result dictionary
            series[feature] = {
                "values": pct_values,
                "color": self.get_color(feature, idx),
            }

        return series
        # Output looks like this "Sum Entropy": {"values": [0.0, 141.02, 165.48],"color": "#1f77b4",


    # Builds the input for table
    def get_table_rows(
        self, selected_features: list[str], dates: list[str]
    ) -> list[list[str]]:
        # Raw value for baseline in [...] and delta% for last shown examinations
        # Safety check and choses selected features
        if not dates:
            return []

        baseline_date = dates[0]
        valid_features = [
            f for f in selected_features if f in self.examinations.get(baseline_date, {})
        ]

        # Go through dates and make one row per examination
        # go through each feature per examination and add one block per feature
        rows = []
        for row_idx, date_str in enumerate(dates):
            row_cells = []
            for feature in valid_features:
                curr_val = self.examinations.get(date_str, {}).get(feature)
                if curr_val is None:
                    row_cells.append("-")
                elif row_idx == 0:
                    row_cells.append(self._format_raw_value(curr_val))
                else:
                    prev_date = dates[row_idx - 1]
                    prev_val = self.examinations.get(prev_date, {}).get(feature)
                    if prev_val is None:
                        row_cells.append("-")
                    else:
                        pct = self._calc_pct_change(curr_val, prev_val)
                        row_cells.append(self._format_pct_delta(pct))
            rows.append(row_cells)
        return rows

    @staticmethod
    def clean_feature_name(name: str) -> str:
        # Removes original and the feature category
        cleaned = re.sub(
            r"^original_(glcm|gldm|firstorder)_",
            "",
            str(name).strip(),
            flags=re.IGNORECASE,
        )
        # Adds a space between capital letters i.e. ClusterShade becomes Cluster Shade
        cleaned = re.sub(r"(?<=[a-z])(?=[A-Z])"," ", cleaned)
        return cleaned