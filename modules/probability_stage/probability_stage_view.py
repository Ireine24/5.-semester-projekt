from bibli import *

from modules.utility.widgets import show_message_box

class ProbabilityPanel(QFrame):
    explain_requested = pyqtSignal()

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Probability")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: black;
            text-align: center;
        """)

        self.probability_box = QLabel("CP\n-")
        self.probability_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._set_default_style()

        explanation = QPushButton("ⓘ Explain prediction")
        explanation.clicked.connect(self.explain_requested.emit)

        layout.addWidget(title)
        layout.addWidget(self.probability_box)
        layout.addWidget(explanation)
        self.setLayout(layout)

    def _set_default_style(self):
        self.probability_box.setStyleSheet("""
            background-color: white;
            color: black;
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
            border: 1px solid lightgray;
        """)

    def update_probability(self, probability: float):
        self.probability_box.setText(f"CP\n{probability:.0%}")
        color = "#a7f48f" if probability <= 0.50 else "#f48f8f"
        self.probability_box.setStyleSheet(f"""
            background-color: {color};
            color: black;
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
        """)

    def clear_probability(self):
        self.probability_box.setText("CP\n-")
        self._set_default_style()

    def show_no_patient_message(self):
        show_message_box(
            self,
            QMessageBox.Icon.Information,
            "No Patient Selected",
            "Please select a patient first.",
        )

    def show_explanation_dialog(
        self, feature_names, contributions, coefficients, probability: float
    ):
        dialog = ProbabilityExplanation(
            feature_names, contributions, coefficients, probability
        )
        dialog.exec()


class ProbabilityExplanation(QDialog):
    def __init__(self, feature_names, contributions, coefficients, probability: float):
        super().__init__()

        self.setWindowTitle("Prediction Explanation")
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
        """)
        self.resize(620, 370)
        layout = QVBoxLayout()

        if probability <= 0.50:
            risk_text = "LOW CP RISK (≤ 50%)"
            risk_color = "#a7f48f"
        else:
            risk_text = "HIGH CP RISK (> 50%)"
            risk_color = "#f48f8f"

        risk_label = QLabel(risk_text)
        risk_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        risk_label.setStyleSheet(f"""
            background-color: {risk_color};
            color: black;
            font-size: 14px;
            font-weight: bold;
            padding: 10px;
        """)
        risk_label.setFixedHeight(34)
        layout.addWidget(risk_label)

        explanation = QLabel(
            "Feature contributions are shown below, the colored:\n"
            "Red bars increases the predicted CP probability\n"
            "Green bars increase the predicted not-CP probability"
        )
        explanation.setAlignment(Qt.AlignmentFlag.AlignCenter)
        explanation.setStyleSheet("color: black;")
        layout.addWidget(explanation)

        figure = Figure(figsize=(6, 3.2))
        canvas = FigureCanvas(figure)
        ax = figure.add_subplot(111)

        colors = [
            "#f48f8f" if contribution > 0 else "#a7f48f"
            for contribution in contributions
        ]

        ax.barh(feature_names, contributions, color=colors)
        ax.axvline(0, color="black")
        ax.tick_params(axis="both", labelsize=8)
        ax.set_xlabel("Feature Contribution", fontsize=9)
        ax.set_title("Feature Importance", fontsize=10)
        figure.tight_layout(pad=0.8)

        layout.addWidget(canvas)
        self.setLayout(layout)


class StagePanel(QFrame):
    explain_requested = pyqtSignal()

    STAGE_MAPPING = {
        0: "Stage 0 \n(Normal)",
        1: "Stage 1 \n(Equivocal)",
        2: "Stage 2 \n(Mild) ",
        3: "Stage 3\n(Moderate)",
        4: "Stage 4\n(Severe)",
    }

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Stage")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)

        self.stage_box = QLabel("Stage -\n -")
        self.stage_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._set_default_style()

        explanation = QPushButton("ⓘ Explain staging")
        explanation.clicked.connect(self.explain_requested.emit)

        layout.addWidget(title)
        layout.addWidget(self.stage_box)
        layout.addWidget(explanation)
        self.setLayout(layout)

    def _set_default_style(self):
        self.stage_box.setStyleSheet("""
            background-color: white;
            color: black;
            font-size: 18px;
            font-weight: bold;
            padding: 15px;
            border: 1px solid lightgray;
        """)

    def update_stage(self, cambridge_score: int):
        self.stage_box.setText(self.STAGE_MAPPING.get(cambridge_score, "Stage -\n"))

        if cambridge_score == 0:
            color = "#a7f48f"
        elif cambridge_score in (1, 2):
            color = "#f0c04f"
        else:
            color = "#f48f8f"

        self.stage_box.setStyleSheet(f"""
            background-color: {color};
            color: black;
            font-size: 18px;
            font-weight: bold;
            padding: 15px;
        """)

    def clear_stage(self):
        self.stage_box.setText("Stage -\n -")
        self._set_default_style()

    def show_no_patient_message(self):
        show_message_box(
            self,
            QMessageBox.Icon.Information,
            "No Patient Selected",
            "Please select a patient first.",
        )

    def show_explanation_dialog(self, cambridge_score: int):
        dialog = StageExplanation(cambridge_score)
        dialog.exec()


class StageExplanation(QDialog):
    def __init__(self, cambridge_score: int):
        super().__init__()

        self.setWindowTitle("Stage Explanation")
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
        """)
        layout = QVBoxLayout()

        if cambridge_score == 0:
            status = "Normal"
            color = "#a7f48f"
        elif cambridge_score in (1, 2):
            status = "Equivocal-Mild"
            color = "#f0c04f"
        else:
            status = "Moderate-Severe"
            color = "#f48f8f"

        severity_label = QLabel(status)
        severity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        severity_label.setStyleSheet(f"""
            background-color: {color};
            color: black;
            font-size: 14px;
            font-weight: bold;
            padding: 10px;
        """)
        severity_label.setFixedHeight(34)
        layout.addWidget(severity_label)

        explanation = QLabel(
            "Disease severity is categorized into five stages:\n"
            "0 - Normal\n"
            "1 - Equivocal\n"
            "2 - Mild\n"
            "3 - Moderate\n"
            "4 - Severe"
        )
        explanation.setWordWrap(True)
        explanation.setStyleSheet("color: black; font-size: 10pt;")
        explanation.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter
        )
        layout.addWidget(explanation)

        self.setLayout(layout)
        self.adjustSize()