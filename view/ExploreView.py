from bibli import *


class ExploreView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Explore"))
        self.setLayout(layout)