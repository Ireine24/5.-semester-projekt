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
