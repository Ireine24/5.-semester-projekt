from bibli import *


class OverView(QWidget):
    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        # Sæt evt. venstre/højre margin til 0, hvis stregen skal røre de lodrette streger helt
        # main_layout.setContentsMargins(0, 10, 0, 10)
        main_layout.setContentsMargins(0, 10, 0, 10)

        # Kun category_overview begrænses i bredden og centreres
        self.category_overview = CategoryOverview()
        self.category_overview.setMaximumWidth(1200)

        # Vandret separator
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

        self.timeline_graph = TimelineGraph()

        # Tilføj direkte til main_layout
        main_layout.addWidget(
            self.category_overview,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )
        main_layout.addWidget(line)
        main_layout.addWidget(self.timeline_graph)


class CategoryOverview(QFrame):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout()


        self.fibrosis_btn = QPushButton("Fibrosis\n0%")
        self.exocrine_btn = QPushButton("Eksokrine tissue\n-15%")
        self.endocrine_btn = QPushButton("Endokrine tissue\n+10%")
        self.setMinimumHeight(100)

        layout.addWidget(self.fibrosis_btn)
        layout.addWidget(self.exocrine_btn)
        layout.addWidget(self.endocrine_btn)
        layout.setSpacing(40)

        self.setLayout(layout)


        self.fibrosis_btn.clicked.connect(
            lambda: self.categorySelected.emit("fibrosis")
        )
        self.exocrine_btn.clicked.connect(
            lambda: self.categorySelected.emit("exocrine")
        )
        self.endocrine_btn.clicked.connect(
            lambda: self.categorySelected.emit("endocrine")
        )

        buttons = [
            self.fibrosis_btn,
            self.exocrine_btn,
            self.endocrine_btn,
        ]

        for btn in buttons:
            btn.setFixedSize(180, 90)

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


        layout = QHBoxLayout()

       
        
        layout.setContentsMargins(0, 20, 20, 0)





class TimelineGraph(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("TIMELINE OF CATEGORIES")
        graph_placeholder = QLabel("Graf kommer her")

        graph_placeholder.setStyleSheet(
            "border: 1px solid black;"
        )

        layout.addWidget(title)
        layout.addWidget(graph_placeholder)
        graph_placeholder.setMinimumHeight(300)
        graph_placeholder.setMaximumWidth(400)

        self.setLayout(layout)


