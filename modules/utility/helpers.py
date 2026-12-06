from bibli import *

from modules.utility.config import DATE_FORMATS

# Method for converting the date in the database to a datetime objekt in python that can be plotted
# It is needed to sort chronologically
def parse_date(date_value: str | int | None) -> datetime | None:
        # Reject empty inputs
        if date_value is None:
            return None
        cleaned = str(date_value).strip()
        if not cleaned:
            return None
        # Looks for what format the time is formatted in, and turns it to a datetime objekt
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(cleaned, fmt)
            except ValueError:
                continue
        return None

# Normalizes the datetime objekts returned from parse_date to the textformat dd/mm/yyyy
def normalize_date_str(date_value: str | int | None) -> str | None:
        dt = parse_date(date_value)
        return dt.strftime("%d/%m/%Y") if dt else None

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

# Calculation of %Delta for graph and table
# Method that calculates change for given feature
def calc_pct_change(current: float, reference: float) -> float:
    if reference == 0:
        return 0.0
    return ((current - reference) / abs(reference)) *100.0