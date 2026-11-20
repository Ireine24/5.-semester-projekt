from bibli import *

from view.PatientInformationView import PatientInformationView
from view.SearchBarView import SearchBarView
from view.OverView import OverView
from view.OverView import CategoryOverview
from view.OverView import TimelineGraph
from view.MRIPanelView import MRIPanelView, ProbabilityPanel
from view.MRIPanelView import StagePanel
from view.MRIPanelView import MRISequencePanel
from view.ExploreView import ExploreView



class MainView(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("gruppe 5404 app")

        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }

            QWidget {
                background-color: white;
                color: black;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Hovedlayout
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        
        # oprette linjer der sepererer de forskellige ting i mainview
        separator1 = QFrame()
        separator1.setFrameShape(QFrame.Shape.VLine)
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.VLine)


# --------------------------------------------------------------------------
# Searchbar øverst


        self.search_bar = SearchBarView()
        main_window_layout = QVBoxLayout()
        upper_layout = QHBoxLayout()
        upper_layout.addWidget(self.search_bar)
        main_window_layout.addLayout(upper_layout)

# --------------------------------------------------------------------------
# Indhold under searchbar
# --------------------------------------------------------------------------


# --------------------------------------------------------------------------
# Venstre side
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 0, 0, 0)
        patient_panel = PatientInformationView()
        left_layout.addWidget(patient_panel)

# --------------------------------------------------------------------------

        # Midten
        middle_layout = QVBoxLayout()
        header_layout = QHBoxLayout()
        middle_layout.setContentsMargins(0, 0, 0, 0)


        title = QLabel("Radiomics")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.overview_page = OverView()
        self.explore_page = ExploreView()
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.overview_page)
        self.stacked_widget.addWidget(self.explore_page)

        self.overview_btn = QPushButton("Overview")
        self.explore_btn = QPushButton("Explore")

        self.overview_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                border: 1px solid gray;
                padding: 10px 30px;
                font-weight: bold;
            }
        """)

        self.explore_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a6b;
                color: white;
                border: 1px solid gray;
                padding: 10px 30px;
                font-weight: bold;
            }
        """)

# 1. Saml titel og knapper på samme linje
        header_layout.addWidget(title)
        header_layout.addSpacing(20)  # Lidt luft mellem "Radiomics" og knapperne
        header_layout.addWidget(self.overview_btn)
        header_layout.addWidget(self.explore_btn)
        header_layout.addStretch()    # Skubber det hele til venstre

# 2. Vandret linje under headeren
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)

# 3. Tilføj til middle_layout i den rigtige rækkefølge
        middle_layout.addLayout(header_layout)
        middle_layout.addWidget(line)
        middle_layout.addWidget(self.stacked_widget)

        self.overview_btn.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.overview_page)
        )
        self.explore_btn.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.explore_page)
        )

# --------------------------------------------------------------------------
# Højre side
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.mri_panel = MRIPanelView()

        right_layout.addWidget(self.mri_panel)

# --------------------------------------------------------------------------
# Tilføjer alt venstre, midt og højre indholdet under searchbaren
        main_window_layout.addLayout(main_layout)

# Sæt layout på central widget
        central_widget.setLayout(main_window_layout)

# --------------------------------------------------------------------------
# Dette er linjerne mellem venstre, midt og højre dele/kasser som er lavet ovenover

        main_layout.addLayout(left_layout, 4)
        main_layout.addWidget(separator1)
        main_layout.addLayout(middle_layout, 6)
        main_layout.addWidget(separator2)
        main_layout.addLayout(right_layout, 2)