from bibli import *


class ExploreView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        
        content = QWidget()
        content.setMaximumWidth(900)
        
        content_layout = QVBoxLayout(content)

        self.timeline_graphex = TimelineGraphex()
        self.category_overviewex = CategoryOverviewex()
        

        content_layout.addWidget(self.timeline_graphex)
        content_layout.addWidget(self.category_overviewex)
        
        
        layout.addWidget(
        content,
        alignment=Qt.AlignmentFlag.AlignHCenter
        )
        
        self.setLayout(layout)


class TimelineGraphex(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("TIMELINE OF CATEGORIES")
        graph_placeholder = QLabel("Graf kommer her")

        graph_placeholder.setMinimumHeight(250)
        graph_placeholder.setStyleSheet(
            "border: 1px solid black;"
        )

        layout.addWidget(title)
        layout.addWidget(graph_placeholder)
        graph_placeholder.setMinimumHeight(300)
        self.setLayout(layout)

class CategoryOverviewex(QFrame):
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

        self.setLayout(layout)



