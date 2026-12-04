from bibli import *
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QStyle, QStyleOptionButton


# Right-side MRI panel containing sequence selection
class SettingsPanelView(QFrame):
    def __init__(self):
        super().__init__()

        # Main layout for MRI panel
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        # Create widgets used in MRI panel
        self.mri_sequence = MRISequencePanel()
        self.probability = ProbabilityPanel()
        self.stage = StagePanel()
        self.duration = DurationPanel()
        self.features_panel = FeatureSelectionPanel()

        self.top_separator = self._create_separator()
        self.explore_separator = self._create_separator()

        # Add widgets to layout
        layout.addWidget(self.mri_sequence)
        layout.addWidget(self.top_separator)

        layout.addWidget(self.probability)
        layout.addWidget(self.stage)

        layout.addWidget(self.duration)
        layout.addWidget(self.explore_separator)
        layout.addWidget(self.features_panel, stretch=1)
        
        layout.addStretch()
        self.setLayout(layout)

    def _create_separator(self):
        # Horizontal separator line between sequence selection and prediction results
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Plain)
        line.setFixedHeight(1)
        line.setStyleSheet("""
            QFrame {
                background-color: black;
                border: none;
            }
        """)
        return line
   
    #Shows ProbabilityPanel and StagePanel when user is on Overview page
    def showOverviewPanels(self):
        self.probability.show()
        self.stage.show()
        self.duration.hide()
        self.explore_separator.hide()
        self.features_panel.hide()
    
    #Hides ProbabilityPanel and StagePanel when user is on Explore page
    def showExplorePanels(self):
        self.probability.hide()
        self.stage.hide()
        self.duration.show()
        self.explore_separator.show()
        self.features_panel.show()



# ----------------------------------mri_sequence-------------------------------------------
#Allows the user to switch between SSFSE and FIESTA sequences
class MRISequencePanel(QFrame):

    # Signal to notify when a sequence is selected
    sequence_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        # Panel title
        title = QLabel("MRI sequence")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)

        # MRI sequence buttons
        self.ssfse_btn = QPushButton("SSFSE")
        self.fiesta_btn = QPushButton("FIESTA")

        # Emit the selected sequence when a button is clicked
        self.ssfse_btn.clicked.connect(lambda: self.sequence_selected.emit("SSFSE"))
        self.fiesta_btn.clicked.connect(lambda: self.sequence_selected.emit("FIESTA"))

        # Center all widgets inside the panel
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter) #centers all in the widget

        layout.addWidget(title)
        layout.addWidget(self.ssfse_btn)
        layout.addWidget(self.fiesta_btn)

        # Create a button group so only one sequence can be selected at a time and adds them to the group
        self.sequence_group = QButtonGroup(self)
        self.sequence_group.setExclusive(True)
        self.sequence_group.addButton(self.ssfse_btn)
        self.sequence_group.addButton(self.fiesta_btn)
        
        buttons = [
                self.ssfse_btn,
                self.fiesta_btn,
         ]
 
        # Format both buttons: Allows buttons to remain selected after being clicked and same size for both buttons
        for btn in buttons:
            btn.setCheckable(True)
            btn.setFixedSize(200, 30)
 
            #When pused the button changes from blue with white text to white with black text
            btn.setStyleSheet("""
                 QPushButton {
                    background-color: #1d1a7a;
                    color: white;
                    border: 1px solid gray;
                    font-size: 18px;
                    font-weight: bold;
                    text-align: center;
                 }
 
                QPushButton:checked {
                    background-color: white;
                    color: black;
                 }
            """)

        # Default selected sequence
        self.ssfse_btn.setChecked(True)

        self.setLayout(layout)


# ----------------------------------probability-------------------------------------------
# Displays probability prediction of CP
class ProbabilityPanel(QFrame):
    def __init__(self):
        super().__init__()

        self.coefficients = []

        layout = QVBoxLayout()

         # Section title
        title = QLabel("Probability")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: black;
            text-align: center;
        """)

        #Placeholder prediction value (later this value should be loaded from the model)
        self.probability_box = QLabel("CP\n-")
        self.probability_box.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Stores the feature names and corresponding feature contributions used later in the prediction explanation window
        self.feature_names = []
        self.contributions = []

        # No patient is seletec yet
        self.current_probability = None

        #Background color for prediction box is white prior to patient selection
        self.probability_box.setStyleSheet(f"""
            background-color: white;
            color: black;"""  """
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
            border: 1px solid lightgray;
        """)

        # ⓘ-Button opens explanation window
        explanation = QPushButton("ⓘ Explain prediction")
        explanation.clicked.connect(self.showProbabilityExplanation)

        layout.addWidget(title)
        layout.addWidget(self.probability_box)
        layout.addWidget(explanation)

        self.setLayout(layout)

    # Updates the displayed CP probability and stores the corresponding feature information used for explanation
    def updateProbability(self, probability, feature_names=None, contributions=None, coefficients=None):

        if coefficients is not None:
            self.coefficients = coefficients

        # Store probability for later use in the explanation window
        self.current_probability = probability

        # Update the displayed probability value with 0 decimals
        self.probability_box.setText(f"CP\n{probability:.0%}")

        # Color code prediction:
        if probability <= 0.50:
            color = "#a7f48f"
        else:
            color = "#f48f8f"

        # Apply the color coding to the probability box
        self.probability_box.setStyleSheet(f"""
            background-color: {color};
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
        """)

        # Store feature names for the explanation window
        if feature_names is not None:
            self.feature_names = feature_names

        # Store feature contributions for the explanation window
        if contributions is not None:
            self.contributions = contributions

    #Opens dialog window explaining prediction (the dialog window creates new window displayed on top of the main window - the user must close the dialog before continuing to work in the main window)
    def showProbabilityExplanation(self):
        
        # Show error message if no patient has been selected yet
        ## IMPORTANT we must decide how we should make these
        if self.current_probability is None:
            QMessageBox.information( 
                self,
                "No Patient Selected",
                "Please select a patient first."
            )
            return

        #Create and open the prediction explanation dialog, passing the current feature names, feature contributions and probability prediction to the explanation window
        dialog = ProbabilityExplanation(self.feature_names, self.contributions, self.coefficients, self.current_probability)
        dialog.exec()


#Pop-up window showing feature contributions to the prediction
class ProbabilityExplanation(QDialog):
    def __init__(self, feature_names, contributions, coefficients, probability):
        super().__init__()

        # Configure dialog window
        self.setWindowTitle("Prediction Explanation")
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
        """)
        self.resize(700, 400)
        layout = QVBoxLayout()

        #Color coating explanation:
        if probability <= 0.50:
            risk_text = "LOW CP RISK (≤ 50%)"
            risk_color = "#a7f48f"
        else:
            risk_text = "HIGH CP RISK (> 50%)"
            risk_color = "#f48f8f" 

        # Create label displaying the current CP risk category
        risk_label = QLabel(risk_text)

        risk_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # Apply color coding corresponding to the current CP risk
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

        # Create matplotlib figure
        figure = Figure(figsize=(7, 4))

        # Canvas allows matplotlib figure to be displayed inside a PyQt widget
        canvas = FigureCanvas(figure)

        # Create axis used for plotting
        ax = figure.add_subplot(111)

        # The five radiomic features used by the selected prediction model and their contributions to the current patient's prediction
        features = feature_names
        contribution = contributions

        # Assign colors based on feature contribution to the prediction:
        # Red   = contributes towards CP
        # Green = contributes away from CP
        colors = []
        
        for contribution in contributions:
            if contribution > 0:
                colors.append("#f48f8f")
            else:
                colors.append("#a7f48f")



        # Create horizontal bar plot; draw vertical line at x = 0; labels and plot title
        ax.barh(features, contributions, color=colors)
        ax.axvline(0, color="black")
        ax.set_xlabel("Feature Contribution")
        ax.set_title("Feature Importance")
        figure.tight_layout()

        # Add plot to dialog layout
        layout.addWidget(canvas)

        self.setLayout(layout)


# ----------------------------------stage-------------------------------------------
#Displays disease stage
class StagePanel(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        # Section title
        title = QLabel("Stage")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        
        # Placeholder stage prediction (later this should be loaded from the model)
        self.stage_box = QLabel("Stage -\n -")
        self.stage_box.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Background color for stage classification is white prior to patient selection
        self.stage_box.setStyleSheet(f"""
            background-color: white;
            font-size: 18px;
            font-weight: bold;
            padding: 15px;
            border: 1px solid lightgray;
        """)

        # ⓘ-Button opens explanation window
        explanation = QPushButton("ⓘ Explain staging")
        explanation.clicked.connect(self.showStageExplanation)

        layout.addWidget(title)
        layout.addWidget(self.stage_box)
        layout.addWidget(explanation)

        self.setLayout(layout)

    # Updates the displayed disease stage based on the patient's Cambridge Score and applies color coding
    def updateStage(self, cambridge_score):

        # Maps Cambridge Score values to stage descriptions
        mapping = {
            0: "Stage 0 \n(Normal)",
            1: "Stage 1 \n(Equivocal)",
            2: "Stage 2 \n(Mild) ",
            3: "Stage 3\n(Moderate)",
            4: "Stage 4\n(Severe)"
        }

        # Store the current Cambridge Score for use
        self.current_score = cambridge_score

        # Update the displayed stage classification
        self.stage_box.setText(
            mapping.get(cambridge_score, "Stage -\n")
        ) 

        # Apply color coding based on disease severity
        if cambridge_score == 0:
            color = "#a7f48f"
        elif cambridge_score in [1, 2]:
            color = "#f0c04f"
        else:
            color = "#f48f8f"  

        self.stage_box.setStyleSheet(f"""
            background-color: {color};
            font-size: 18px;
            font-weight: bold;
            padding: 15px;
        """)

    #Opens dialog window explaining prediction
    def showStageExplanation(self):

        # Prevents opening the explanation window before a patient has been selected and a Cambridge Score has been loaded
        if not hasattr(self, "current_score"):
            QMessageBox.information(
                self,
                "No Patient Selected",
                "Please select a patient first."
            )   
            return

        # Create and open the stage explanation dialog using the currently loaded Cambridge Score
        dialog = StageExplanation(self.current_score)
        dialog.exec()


#Pop-up window showing an explanation of the stages
class StageExplanation(QDialog):
    def __init__(self, cambridge_score):
        super().__init__()

        # Configure dialog window
        self.setWindowTitle("Stage Explanation")
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
        """)
        self.resize(700, 400)
        layout = QVBoxLayout()

        # Determine severity category and corresponding color based on the patient's Cambridge Score
        if cambridge_score == 0:
            status = "Normal"
            color = "#a7f48f"
        elif cambridge_score in [1, 2]:
            status = "Equivocal-Mild"
            color = "#f0c04f"
        else:
            status = "Moderate-Severe"
            color = "#f48f8f"

        # Display the severity category using the matching color
        severity_label = QLabel(status)
        severity_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        severity_label.setStyleSheet(f"""
            background-color: {color};
            color: black;
            font-size: 14px;
            font-weight: bold;
            padding: 10px;
        """)
        severity_label.setFixedHeight(34)

        layout.addWidget(severity_label)

        # Description of the stage classification system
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


# ----------------------------------duration-------------------------------------------
# Displays Duration panel
class DurationPanel(QFrame):
    dates_changed = pyqtSignal(list) # Sends the checked dates through to ExploreController everytime
        # a date is un/checked  
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

         # Section title
        title = QLabel("Duration")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        layout.addWidget(title)

        # Layout for examination checkboxes
        self.checkbox_layout = QVBoxLayout()
        layout.addLayout(self.checkbox_layout)

        # Dictionary for storing examination checkboxes
        self.examination_checkboxes = {}

        self.setLayout(layout)


    # Make the checklist of examinations for the patient
    def setExaminations(self, examinations):
        # Remove previously created checkboxes
        for checkbox in self.examination_checkboxes.values():
            self.checkbox_layout.removeWidget(checkbox)
            checkbox.deleteLater()
        self.examination_checkboxes.clear()

        for examination in examinations:
            examination_id = examination["ExaminationID"]
            date = str(examination["Date"])

            # Format the examination date
            try:
                formatted_date = datetime.strptime(
                    date, "%Y%m%d"
                ).strftime("%d/%m/%Y")
            except ValueError:
                formatted_date = date

            checkbox = BorderedFeatureCheckBox(formatted_date)

            # Automatically select all examinations by default
            checkbox.setChecked(True)

            # Connect checkbox changes to the selection method
            checkbox.toggled.connect(self.getSelectedExaminations)

            self.checkbox_layout.addWidget(checkbox)
            self.examination_checkboxes[examination_id] = checkbox

        # Get all initially checked examinations
        self.getSelectedExaminations()

    # Save the selected examination_ids
    def getSelectedExaminations(self):
        selected = []
        selected_dates = []

        for examination_id, checkbox in self.examination_checkboxes.items():
            if checkbox.isChecked():
                selected.append(examination_id)
                selected_dates.append(checkbox.text().replace("&", "").strip())
        
        print("Selected examinations:", selected)
        self.dates_changed.emit(selected_dates)
        return selected


# -------------------------------------Features/checkboxes-----------------------------------------
class BorderedFeatureCheckBox(QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)

        option = QStyleOptionButton()
        self.initStyleOption(option)
        indicator = self.style().subElementRect(
            QStyle.SubElement.SE_CheckBoxIndicator, option, self
        )
        painter = QPainter(self)
        painter.setPen(QColor("gray"))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(indicator.adjusted(0, 0, -1, -1))


class FeatureSelectionPanel(QFrame):
    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        title = QLabel("Features")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        main_layout.addWidget(title)

        # Scroll area so all groups and features can be seen
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.container = QWidget()
        self.checkbox_layout = QVBoxLayout(self.container)
        self.checkbox_layout.setContentsMargins(4, 4, 4, 4)
        self.checkbox_layout.setSpacing(4)
        self.checkbox_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.container)
        main_layout.addWidget(scroll)

        self.group_checkboxes: dict[str, QCheckBox] = {}
        self.feature_checkboxes: dict[str, QCheckBox] = {}

    def set_feature_groups(self, feature_groups: dict[str, list[str]]):
        # Clear old checkboxes
        while self.checkbox_layout.count():
            item = self.checkbox_layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())

        self.group_checkboxes.clear()
        self.feature_checkboxes.clear()

        for group_name, features in feature_groups.items():
            # Group checkbox with bold text
            group_cb = BorderedFeatureCheckBox(group_name)
            group_cb.setStyleSheet("font-weight: bold;")
            self.checkbox_layout.addWidget(group_cb)
            self.group_checkboxes[group_name] = group_cb

            # Indented layout for features
            features_layout = QVBoxLayout()
            features_layout.setContentsMargins(20, 0, 0, 8)
            features_layout.setSpacing(3)

            for feature_name in features:
                feature_cb = BorderedFeatureCheckBox(feature_name)
                features_layout.addWidget(feature_cb)
                self.feature_checkboxes[feature_name] = feature_cb

            self.checkbox_layout.addLayout(features_layout)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())

