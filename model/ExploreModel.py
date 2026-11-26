from bibli import *

class ExploreModel:
    # Connect the group checkboxes to the feature checkboxes
    FEATURE_GROUPS = {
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