from bibli import *

DB_PATH = Path("data/dataset.db")
ML_MODELS_DIR = Path(__file__).resolve().parent / "ml_models"

MRI_SEQUENCES = ("SSFSE", "FIESTA")
DEFAULT_MRI_SEQUENCE = "SSFSE"

DATE_FORMATS = ("%Y%m%d", "%d/%m/%Y")

OVERVIEW_CATEGORIES = (
    "Fibrosis",
    "Endocrine Insufficiency",
    "Exocrine Insufficiency",
)

OVERVIEW_CATEGORY_COLORS = {
    "Fibrosis": "#1d1a7a",
    "Endocrine Insufficiency": "#e67e22",
    "Exocrine Insufficiency": "#2e8b57",
}

OVERVIEW_TABLE_HEADERS = ("Date:",) + tuple(
    f"{category}\n[Δ%]" for category in OVERVIEW_CATEGORIES
)