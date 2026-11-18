from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLineEdit,
    QPushButton
)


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
        self.search_input.setPlaceholderText("Patient ID")

        self.search_button = QPushButton("⌕")
        self.search_button.setFixedWidth(20)


        layout.addWidget(self.search_input)
        layout.addWidget(self.search_button)

        self.setLayout(layout)