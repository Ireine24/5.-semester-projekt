import colorsys
import random

from modules.utility.helpers import clean_feature_name

class ParametersModel:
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
            "Cluster Shade",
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

    def __init__(self, db_handler=None):
        self.db_handler = db_handler
        self.feature_colors: dict[str, str] = {}
        self.feature_groups: dict[str, list[str]] = self._load_feature_groups()
        self.selected_features: set[str] = set()

    def _load_feature_groups(self) -> dict[str, list[str]]:
        if self.db_handler is not None and hasattr(self.db_handler, "get_feature_groups"):
            raw_groups = self.db_handler.get_feature_groups()
            cleaned_groups = {
                group: [clean_feature_name(f) for f in features]
                for group, features in raw_groups.items()
                if group.casefold() != "pred_model"
            }
            if cleaned_groups:
                return cleaned_groups

        return {
            group: list(features)
            for group, features in self.DEFAULT_FEATURE_GROUPS.items()
        }

    def get_feature_groups(self) -> dict[str, list[str]]:
        return {group: list(features) for group, features in self.feature_groups.items()}

    def get_all_groups(self) -> list[str]:
        return list(self.feature_groups.keys())

    def get_all_features(self) -> list[str]:
        features = []
        for group_features in self.feature_groups.values():
            features.extend(group_features)
        return features

    def get_features_for_group(self, group_name: str) -> list[str]:
        return list(self.feature_groups.get(group_name, []))

    def get_group_for_feature(self, feature_name: str) -> str | None:
        for group_name, features in self.feature_groups.items():
            if feature_name in features:
                return group_name
        return None

    def set_group_selected(self, group_name: str, is_selected: bool):
        features = self.get_features_for_group(group_name)
        if is_selected:
            self.selected_features.update(features)
        else:
            self.selected_features.difference_update(features)

    def select_only_group(self, group_name: str):
        if group_name not in self.feature_groups:
            raise ValueError(f"Unknown feature group: {group_name}")
        self.selected_features = set(self.feature_groups[group_name])

    def set_feature_selected(self, feature_name: str, is_selected: bool):
        if is_selected:
            self.selected_features.add(feature_name)
        else:
            self.selected_features.discard(feature_name)

    def is_group_fully_selected(self, group_name: str) -> bool:
        group_features = self.get_features_for_group(group_name)
        return bool(group_features) and all(
            feature in self.selected_features for feature in group_features
        )

    def get_selected_groups(self) -> set[str]:
        return {
            group
            for group in self.feature_groups
            if self.is_group_fully_selected(group)
        }

    def get_selected_features(self) -> list[str]:
        return [
            feature
            for feature in self.get_all_features()
            if feature in self.selected_features
        ]

    def get_color(self, feature_name: str) -> str:
        if feature_name not in self.feature_colors:
            hue = random.randint(0, 359) / 360.0
            saturation = random.randint(160, 235) / 255.0
            value = random.randint(110, 200) / 255.0
            r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
            self.feature_colors[feature_name] = (
                f"#{int(round(r * 255)):02x}"
                f"{int(round(g * 255)):02x}"
                f"{int(round(b * 255)):02x}"
            )
        return self.feature_colors[feature_name]

    def get_selected_color_map(self) -> dict[str, str]:
        return {
            feature: self.get_color(feature)
            for feature in self.get_selected_features()
        }