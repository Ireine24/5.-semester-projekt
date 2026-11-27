from bibli import *


class MRIPanelView(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()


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

        self.mri_sequence = MRISequencePanel()
        self.probability = ProbabilityPanel()
        self.stage = StagePanel()

        layout.addWidget(self.mri_sequence)
        layout.addWidget(line)
        layout.addWidget(self.probability)
        layout.addWidget(self.stage)
        layout.addStretch()

        self.setLayout(layout)

   


class MRISequencePanel(QFrame):

    # Signal to notify when a sequence is selected
    sequence_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("MRI SEQUENCE")

        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.ssfse_btn = QPushButton("SSFSE")
        self.fiesta_btn = QPushButton("FIESTA")

        # Emit the selected sequence when a button is clicked
        self.ssfse_btn.clicked.connect(lambda: self.sequence_selected.emit("SSFSE"))
        self.fiesta_btn.clicked.connect(lambda: self.sequence_selected.emit("FIESTA"))

        layout.setAlignment(Qt.AlignmentFlag.AlignCenter) #centers all in the widget

        layout.addWidget(title)
        layout.addWidget(self.ssfse_btn)
        layout.addWidget(self.fiesta_btn)

        buttons = [
                self.ssfse_btn,
                self.fiesta_btn,
         ]
 
        for btn in buttons:
            btn.setFixedSize(200, 30)
 
            btn.setStyleSheet("""
                 QPushButton {
                     border: 1px solid gray;
                     background-color: white;
                     font-size: 18px;
                     font-weight: bold;
                     text-align: center;
                 }
 
                 QPushButton:hover {
                     background-color: #f0f0f0;
                 }
 
                 QPushButton:pressed {
                     background-color: #e0e0e0;
                 }
            """)

        self.setLayout(layout)


class ProbabilityPanel(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("PROBABILITY")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.probability_box = QLabel("CP\n--%")
        self.probability_box.setAlignment(Qt.AlignmentFlag.AlignCenter)

        bg_color = QColor("#f48f8f")
        self.probability_box.setStyleSheet(f"""
            background-color: {bg_color.name()};
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
        """)

        explanation = QLabel("ⓘ Explain prediction")

        layout.addWidget(title)
        layout.addWidget(self.probability_box)
        layout.addWidget(explanation)

        self.setLayout(layout)

    def updateProbability(self, probability):
        self.probability_box.setText(f"CP\n{probability:.0%}")



class StagePanel(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("STAGE")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        stage_box = QLabel("Moderate [3]")
        stage_box.setAlignment(Qt.AlignmentFlag.AlignCenter)

        bg1_color = QColor("#f0c04f")
        stage_box.setStyleSheet(f"""
            background-color: {bg1_color.name()};
            font-size: 18px;
            font-weight: bold;
            padding: 15px;
        """)

        explanation = QLabel("ⓘ Explain staging")

        layout.addWidget(title)
        layout.addWidget(stage_box)
        layout.addWidget(explanation)

        self.setLayout(layout)






