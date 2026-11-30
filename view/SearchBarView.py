from bibli import *
from PyQt6.QtWidgets import QMessageBox


class SearchBarView(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("TopBar")

        # Set styling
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

        # Create search input (white field)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search Patient ID                  🔍")
        self.search_input.setFixedWidth(180)  # searchbar width

        # Set layout of the top bar
        layout = QHBoxLayout()
        layout.addWidget(self.search_input) # Adds search_input
        layout.addStretch() # filla rest of topbar
        self.setLayout(layout)

    # Clear search bar when entered Patient ID
    def clearSeachBar(self):
        self.search_input.clear()

    # Error Mesagge if wrong Patient ID
    def showError(self, message):
        QMessageBox.warning(self, "Invalid Patient ID", message)