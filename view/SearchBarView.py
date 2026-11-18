from bibli import *


class SearchBarView(QFrame):
    def __init__(self):
        super().__init__()

        self.setObjectName("TopBar")

        self.setStyleSheet("""
            QFrame#TopBar {
                background-color: #0b0b52;
                border-bottom: 1px solid black;
            }

            QLineEdit {
                background-color: white;
                color: black;
                border: 1px solid black;
                padding: 4px;
            }

            QPushButton {
                background-color: white;
                color: black;
                border: 1px solid black;
            }
        """)


        layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Patient ID      🔍")
        self.search_input.setFixedWidth(180)  # Gør feltet lidt bredere, nu knappen er væk

        # Tilføj KUN søgefeltet til dit layout (fjern koden for knappen)
        layout.addWidget(self.search_input)

        # fylder resten af topbaren
        layout.addStretch()

        # vinduesknapper
        self.min_btn = QPushButton("−")
        self.max_btn = QPushButton("□")
        self.close_btn = QPushButton("×")

        for btn in [self.min_btn, self.max_btn, self.close_btn]:
            btn.setFixedSize(25, 25)
            layout.addWidget(btn)

        self.setLayout(layout)