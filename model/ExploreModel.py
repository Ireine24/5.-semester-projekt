from bibli import *

class ExploreModel:
    # Date formats used to translate the .db datetype of yyyymmdd to dd/mm/yyyy
    DATE_FORMATS = ("%Y%m%d", "%d/%m/%Y")

    # Establishes the groups and features within the groups. Is also used to check for the checkboxes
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

    # One distinct colour for each individual feature 
    # (Kan være det skal ændres idk gav dem bare nogle tilfældige farver)
    FEATURE_COLORS = {
        "Firstorder Entropy": QColor("#E41A1C"),
        "Sum Entropy": QColor("#FF7F00"),
        "Dependence Entropy": QColor("#FDCB00"),
        "Difference Entropy": QColor("#4DAF4A"),
        "Joint Entropy": QColor("#00A6A6"),
        "High Gray Level Emphasis": QColor("#377EB8"),
        "Cluster SHade": QColor("#984EA3"),
        "Imc2": QColor("#A65628"),
        "Sum Squares": QColor("#F781BF"),
        "Cluster Prominence": QColor("#66C2A5"),
        "Cluster Tendency": QColor("#8DA0CB"),
        "Contrast": QColor("#E6AB02"),
        "Difference Average": QColor("#A6D854"),
        "Gray Level Variance": QColor("#E78AC3"),
    }

    # Putting the db_handler object inside the __init__ to use for the other functions in the model
    def __init__(self, db_handler=None):
        self.db_handler = db_handler
        self.current_patient_id: int | None = None #Type hinting
        self.current_sequence_type: str = "SSFSE"

        #Structure: { CategoryName: [FeatureName, ....]}
        self.feature_groups: dict[str, list[str]] = {}
        # Structure: {"YYYYMMDD": {"FeatureName": FeatureValue, ....}, ....}
        self.examinations: dict[str, dict[str, float]] = {}

        self.load_feature_groups()
        self._load_default_mock_data()  # Load mock data for testing purposes

    # db_handler function, kan slettes eller flyttes 
    # hvis det ikke er relevant
    # Opens the database and makes sure it actually exists
    def _get_connection(self) -> sqlite3.Connection | None:
        if self.db_handler is None or not hasattr(self.db_handler, "db_path"):
            return None
        return sqlite3.connect(self.db_handler.db_path)

    def load_feature_groups(self) -> dict[str, list[str]]:
        """
        Loads feature categories and the corresponding features
        from the table RadiomicsFeatures in the database and then
        puts them in the dictionary feature_groups. Tells the program what features
        are in what groups.
        If database does not exist, it falls back on the default feature groups
        """
        # Call _get_connection to check if the database is available
        conn = self._get_connection()
        if conn is None:
            self.feature_groups = {
                k: list(v) for k, v in self.DEFAULT_FEATURE_GROUPS.items()
            }
            return self.feature_groups
        # If connection is available, load data with SQL
        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT CategoryName, FeatureName
                    FROM RadiomicsFeature
                    ORDER BY CategoryName, FeatureName
                    """
                )
                rows = cursor.fetchall()
        except sqlite3.OperationalError:
            rows = []  # Handle the case where the table does not exist
        finally:
            conn.close()

        # Weird voodoo shit used to convert the tuples sql give into lists that correspond to
        # the the groups and features in the format {"Fibrosis": ["Joint EntropyW, "Sum Entropy", ...]}
        if rows:
            groups: dict[str, list[str]] = {}
            for category_name, feature_name in rows:
                groups.setdefault(category_name, []).append(feature_name)
            self.feature_groups = groups
        else:
            self.feature_groups = {
                k: list(v) for k, v in self.DEFAULT_FEATURE_GROUPS.items()
            }

        return self.feature_groups

    # Main data loader, can be removed if implemented by others
    def load_patient_examinations(self, patient_id: int, 
    sequence_type: str = "SSFSE") -> list[str]:
        """
        Loads all examinations and raw radiomics values 
        for a patient from the database.
        Returns a list of available dates sorted chronologically.
        """
        #  Cleans the typed patient_id in the searched to an int
        try:
            parsed_patient_id = int(str(patient_id).strip())
        except ValueError:
            self.current_patient_id = None
            self.examinations = {}
            return []

        # Saves the searched patient id
        self.current_patient_id = parsed_patient_id
        self.current_sequence_type = sequence_type.strip()



        # Replace with function in db_handler when coded
        # Loads the data from the database, if cannot find data, load mock data
        db_result = self._fetch_patient_data_from_db(parsed_patient_id, 
        self.current_sequence_type) 
        if db_result is None:
            self._load_default_mock_data()  # Load mock data if no data is found for test
        else:
            self.examinations = db_result

        return self.get_available_dates()

    def _fetch_patient_data_from_db(self, patient_id: int, 
    sequence_type: str) -> dict[str, dict[str, float]] | None:
        """
        Returns:
        - Talks with the SQLite database and retrieves a patients feature values for one mri sequence
        - None if the does not exist or cannot be found
        """
        # Make sure there is a connection to the database
        conn = self._get_connection()
        if conn is None:
            return None
        
        # This can be moved, it talks with the database and gets the relevant information.
        # JOIN ON connects two tables that have the same values for one column, in this case examinationID
        # e and rd are just short names for the tables because i didnt want to write the whole ting everytime

        try:
            with conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT e.Date, rd.FeatureName, rd.FeatureValue
                    FROM Examination e
                    JOIN RadiomicsData rd 
                        ON e.ExaminationID = rd.ExaminationID
                    WHERE e.PatientID = ?
                        AND UPPER(rd.SequenceType) = UPPER(?)  
                    """,
                    (patient_id, sequence_type),
                )
                rows = cursor.fetchall()
        except sqlite3.OperationalError:
            return None  # Handle the case where the table does not exist
        finally:
            conn.close()

        # Same voodoo magic that turns flat rows into a dict

        parsed: dict[str, dict[str, float]] = {}
        for raw_date, feature_name, feature_value in rows:
            date_str = self.normalize_date_str(raw_date)
            if date_str is None or feature_value is None:
                continue
            parsed.setdefault(date_str, {})[feature_name] = float(feature_value)

        # Sort examinations chronologically
        return self._sort_examinations(parsed)

    # Method that retrieves all mri-sequences for a patient
    def get_available_sequences_for_patient(self, 
    patient_id: int | str) -> list[str]:
        # See if connection to database is available
        conn = self._get_connection()
        if conn is None:
            return ["SSFSE", "FIESTA"]

        try:
            parsed_id = int(str(patient_id).strip())
            with conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT DISTINCT rd.SequenceType
                    FROM Examination e
                    JOIN RadiomicsData rd
                        ON e.ExaminationID = rd.ExaminationID
                    WHERE e.PatientID = ?
                    ORDER BY rd.SequenceType
                    """,
                    (parsed_id)
                )
                return [row[0] for row in cursor.fetchall()]
        except (ValueError, sqlite3.OperationalError):
            return ["SSFSE, FIESTA"]
        finally:
            conn.close()

    # Test method for loading mock data
    def _load_default_mock_data(self):
        """
        Testdata used for testing the explore or viewpage
        """
        raw_mock = {
            "20240819":{
                "Firstorder Entropy": 3.412,
                "Sum Entropy": 0.1292,
                "Dependence Entropy": 0.0001,
                "Difference Entropy": 5556.0,
                "Joint Entropy": 220.0,
                "High Gray Level Emphasis": 12.45,
                "Cluster SHade": 0.874,
                "Imc2": 1450.0,
                "Sum Squares": 4.210,
                "Cluster Prominence": 23.31,
                "Cluster Tendency": 1.923,
                "Contrast": 222.4,
                "Difference Average": 12.67,
                "Gray Level Variance": 555.5
            },
            "20250703": {
                "Firstorder Entropy": 7.222,
                "Sum Entropy": 0.312,
                "Dependence Entropy": 0.0003,
                "Difference Entropy": 5543,
                "Joint Entropy": 217,
                "High Gray Level Emphasis": 21.46,
                "Cluster SHade": 0.999,
                "Imc2": 1322.5,
                "Sum Squares": 4.676,
                "Cluster Prominence": 23.33,
                "Cluster Tendency": 3.564,
                "Contrast": 223.44,
                "Difference Average": 22.87,
                "Gray Level Variance": 666.6
            },
            "20261011":{
                "Firstorder Entropy": 8.333,
                "Sum Entropy": 0.451,
                "Dependence Entropy": 0.0013,
                "Difference Entropy": 5311,
                "Joint Entropy": 228,
                "High Gray Level Emphasis": 23.55,
                "Cluster SHade": 1.200,
                "Imc2": 1113.3,
                "Sum Squares": 5.553,
                "Cluster Prominence": 22.21,
                "Cluster Tendency": 4.212,
                "Contrast": 245.33,
                "Difference Average": 21.56,
                "Gray Level Variance": 777.7
            },
        }
        self.examinations = self._sort_examinations(raw_mock)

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
        self, from_date: str | None = None, to_date: str | None = None,
        excluded_dates: set[str] | list[str] | None = None,
    ) -> list[str]:
        from_dt = self.parse_date(from_date)
        to_dt = self.parse_date(to_date)
        excluded_norm = {
            norm
            for d in (excluded_dates or [])
            if (norm := self.normalize_date_str(d)) is not None
        }

        result = []
        for date_str in self.get_available_dates():
            if date_str in excluded_norm:
                continue
            dt = self.parse_date(date_str)
            if dt is None:
                continue
            if from_dt and dt < from_dt:
                continue
            if to_dt and dt > to_dt:
                continue
            result.append(date_str)

        return result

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
        if feature_name in self.FEATURE_COLORS:
            color = self.FEATURE_COLORS[feature_name]
        else:
            color = self.FALLBACK_COLORS[index % len(self.FALLBACK_COLORS)]
        return color.name() if hasattr(color, "name") else color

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
    
        

            
