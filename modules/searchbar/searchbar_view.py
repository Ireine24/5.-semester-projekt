from bibli import *

from modules.utility.widgets import show_message_box

class SearchBarView(QFrame):
    search_submitted = pyqtSignal(str)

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
        """)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search Patient ID")
        self.search_input.setFixedWidth(180)
        self.search_input.returnPressed.connect(self._on_return_pressed)

        self.search_input.textChanged.connect(lambda text: print("Text in searchbar:", text))

        layout = QHBoxLayout()
        layout.addWidget(self.search_input)
        layout.addStretch()
        self.setLayout(layout)

    def _on_return_pressed(self):
        self.search_submitted.emit(self.search_input.text())

    def clear_search_bar(self):
        self.search_input.clear()

    def show_error(self, message: str):
        show_message_box(
            self,
            QMessageBox.Icon.Warning,
            "Invalid Patient ID",
            message,
        )

