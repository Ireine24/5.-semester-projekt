from bibli import *
from modules.explore.explore_view import DurationPanel
from modules.mri_sequences.mri_sequences_view import MRISequencePanel
from modules.parameters.parameters_view import FeatureSelectionPanel
from modules.probability_stage.probability_stage_view import (
    ProbabilityPanel,
    StagePanel,
)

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

    @staticmethod
    def _create_separator():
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
    def show_overview_panels(self):
        self.probability.show()
        self.stage.show()
        self.duration.hide()
        self.explore_separator.hide()
        self.features_panel.hide()
    
    #Hides ProbabilityPanel and StagePanel when user is on Explore page
    def show_explore_panels(self):
        self.probability.hide()
        self.stage.hide()
        self.duration.show()
        self.explore_separator.show()
        self.features_panel.show()