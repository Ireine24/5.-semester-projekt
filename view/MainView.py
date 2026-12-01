from bibli import *

from view.PatientInformationView import PatientInformationView
from view.PatientInformationView import PreviousNote
from view.PatientInformationView import Note
from view.SearchBarView import SearchBarView
from view.OverView import OverView
from view.OverView import CategoryOverview
from view.OverView import TimelineGraph
from view.MRIPanelView import MRIPanelView, MRISequencePanel, ProbabilityPanel, ProbabilityExplanation, StagePanel, StageExplanation, DurationPanel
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

        #Creates an empty QWidget container and sets it as the main content area of the window.
        # everything else will be added inside the main content area
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout is the base layout and decides how all widgets/layouts are placed inside the central widget
        #QHBoxLayout makes i possible to automatically place boxes in the layout with some content
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        
        # makes the lines, between sections, wich will be included later
        separator1 = QFrame()
        separator1.setFrameShape(QFrame.Shape.VLine)
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.VLine)


# --------------------------------------------------------------------------
# makes searchbar object searchbar from searchbar class
# Searchbar on top of everything else

        self.search_bar = SearchBarView()
        main_window_layout = QVBoxLayout()
        #Remove the default margin around the main window, allowing widgets to extend to the edges of the window.
        main_window_layout.setContentsMargins(0, 0, 0, 0) 
        upper_layout = QHBoxLayout()
        upper_layout.addWidget(self.search_bar)
        main_window_layout.addLayout(upper_layout)

# --------------------------------------------------------------------------
# All code/sections with
# --------------------------------------------------------------------------


# --------------------------------------------------------------------------
# left side section
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8) 

        self.patient_panel = PatientInformationView()
        self.previous_notepanel = PreviousNote()
        self.note_panel = Note()

        left_layout.addWidget(self.patient_panel, 0)       # fixed placing top
        left_layout.addWidget(self.previous_notepanel, 1)  # 1 filles space between patient panel and notepanel
        left_layout.addWidget(self.note_panel, 0)          # fixed placing buttom

# --------------------------------------------------------------------------

        # middle section
        middle_layout = QVBoxLayout()
        header_layout = QHBoxLayout()
        middle_layout.setContentsMargins(0, 0, 0, 0)

        #titel in middle section
        title = QLabel("Radiomics")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)


        #creates the objects from the classes in overview and explore scripts
        self.overview_page = OverView()
        self.explore_page = ExploreView()
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.overview_page)
        self.stacked_widget.addWidget(self.explore_page)


        #makes two buttons
        self.overview_btn = QPushButton("Overview")
        self.explore_btn = QPushButton("Explore")

        # Only one page clicked at a time
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)


        #buttons format and make buttons turn buttons blue if true(clicked) and change back to white if false (not clicked)
        for btn in [self.overview_btn, self.explore_btn]:
            btn.setCheckable(True) #makes the buttons remember if its clicked/checked or not. 
            btn.setFixedWidth(200) #same size boxes
            btn.setStyleSheet(""" 
                QPushButton {
                    background-color: #1d1a7a;  
                    color: white;
                    border: 1px solid gray;
                    padding: 10px 30px;
                    font-size: 18px;
                    font-weight: bold;
                }

                QPushButton:checked {
                    background-color: white;
                    color: black;
                }
            """)
            self.nav_group.addButton(btn)

        # first page always overview
            self.overview_btn.setChecked(True) 

# titles on same line
        header_layout.addWidget(title)
        header_layout.addSpacing(20)  # space between radiomis title and buttons
        header_layout.addWidget(self.overview_btn)
        header_layout.addWidget(self.explore_btn)
        header_layout.addStretch()    # makes everything go left

# line under header
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)

# goes under the header(RADIOMICS LABEL, AND OVERVIEW/EXPLORE labels) in the middle layout section
        self.date_label = QLabel(
            "CHANGES FROM 01/06/2026 to 11/10/2026"
        )

        self.date_label.setAlignment(
        Qt.AlignmentFlag.AlignCenter
        )
        self.date_label.setStyleSheet("""
            color: black;
            font-size: 16px;
            font-weight: bold;
        
        """)
        middle_layout = QVBoxLayout()
          
          
        middle_layout.addLayout(header_layout)
        middle_layout.addWidget(line)
        middle_layout.addSpacing(45)
        middle_layout.addWidget(self.date_label)
        middle_layout.addWidget(self.stacked_widget)

# makes the app go to the selected page overview og explore
# lambda makes app stay on selected button connected to either overview or explore. page not selectet dont run in background
        self.overview_btn.clicked.connect(
            self._show_overview)
        
        self.explore_btn.clicked.connect(
            self._show_explore)
        

# --------------------------------------------------------------------------
# right side section
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.mri_panel = MRIPanelView()

        right_layout.addWidget(self.mri_panel)

# --------------------------------------------------------------------------
# adds all left, middle and right section under searchbar
        main_window_layout.addLayout(main_layout)
        main_window_layout.setContentsMargins(0, 0, 0, 0)
        main_window_layout.setSpacing(0)

# putts all layout on central widget
        central_widget.setLayout(main_window_layout)

# --------------------------------------------------------------------------
# sizes of sections and seperaters/lines between the sections

        main_layout.addLayout(left_layout, 23)
        main_layout.addWidget(separator1)
        main_layout.addLayout(middle_layout, 68)
        main_layout.addWidget(separator2)
        main_layout.addLayout(right_layout, 20)

    def _show_overview(self):
        self.date_label.setVisible(True)
        self.stacked_widget.setCurrentWidget(self.overview_page)

    def _show_explore(self):
        self.date_label.setVisible(False)
        self.stacked_widget.setCurrentWidget(self.explore_page) 
