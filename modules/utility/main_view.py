from bibli import *

from modules.explore.explore_view import ExploreView
from modules.notes.notes_view import Note, PreviousNote
from modules.overview.overview_view import OverView
from modules.patient_information.patient_information_view import PatientInformationView
from modules.searchbar.searchbar_view import SearchBarView
from modules.utility.settings_panel_view import SettingsPanelView



class MainView(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Group 5404 PoC app")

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
        separator1.setFixedWidth(1)
        separator1.setStyleSheet("background-color: gray; border: none;")
        separator2 = QFrame()
        separator2.setFixedWidth(1)
        separator2.setStyleSheet("background-color: gray; border: none;")


# --------------------------------------------------------------------------
# makes searchbar object searchbar from searchbar class
# Searchbar on top of everything else

        self.search_bar = SearchBarView()
        main_window_layout = QVBoxLayout()
        #Remove the default margin around the main window, allowing widgets to extend to the edges of the window.
        main_window_layout.setContentsMargins(0, 0, 0, 0) 
        main_window_layout.setSpacing(0)
        upper_layout = QHBoxLayout()
        upper_layout.addWidget(self.search_bar)
        main_window_layout.addLayout(upper_layout)

# --------------------------------------------------------------------------
# left side section
        self.patient_panel = PatientInformationView()
        self.previous_notepanel = PreviousNote()
        self.note_panel = Note()
        self.note_panel.expand_toggled.connect(self._on_note_expanded)
        
        #Fix formatting of Patient information, Previous notes and Note panels
        for panel in (self.patient_panel, self.previous_notepanel, self.note_panel):
            panel.setStyleSheet("border: none;")
            panel.setContentsMargins(0, 0, 0, 0)

        self.left_layout = QVBoxLayout()
        self.left_layout.setContentsMargins(0, 0, 0, 0)
        self.left_layout.setSpacing(8)
        self.left_layout.addWidget(self.patient_panel, 0)
        self.left_layout.addWidget(self.previous_notepanel, 1)
        self.left_layout.addWidget(self.note_panel, 0)

# --------------------------------------------------------------------------

        # middle section
        middle_layout = QVBoxLayout()
        header_layout = QHBoxLayout()
        middle_layout.setContentsMargins(0, 6, 0, 0)
        middle_layout.setSpacing(0)
        header_layout.setSpacing(0)
        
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
            btn.setCheckable(True)
            btn.setFixedWidth(200)
            btn.setFixedHeight(38)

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
                    border-top: 1px solid gray;
                    border-left: 1px solid gray;
                    border-right: 1px solid gray;
                    border-bottom: none;
                }
            """)

            self.nav_group.addButton(btn)

        # Sets Overview as the initially selected tab
        self.overview_btn.setChecked(True) 

# titles on same line
        header_layout.addSpacing(10)
        header_layout.addWidget(title)
        header_layout.addSpacing(20)  # space between radiomis title and buttons
        header_layout.addWidget(self.overview_btn)
        header_layout.addSpacing(6)
        header_layout.addWidget(self.explore_btn)
        header_layout.addStretch()    # makes everything go left

        # Creates the horizontal divider underneath the navigation tabs
        self.header_divider = QFrame()
        self.header_divider.setFixedHeight(1)
        self.header_divider.setStyleSheet("background-color: gray; border: none;")
        # Creates a white segment that covers the divider underneath the selected tab
        self.active_tab_gap = QFrame(self.header_divider)
        self.active_tab_gap.setFixedHeight(1)
        self.active_tab_gap.setStyleSheet("background-color: white; border: none;")
        # Updates the divider whenever the selected tab changes
        self.overview_btn.toggled.connect(self._update_tab_divider)
        self.explore_btn.toggled.connect(self._update_tab_divider)
          
        middle_layout.addLayout(header_layout)
        middle_layout.addWidget(self.header_divider)
        middle_layout.addWidget(self.stacked_widget)

# --------------------------------------------------------------------------
# right side section
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.mri_panel = SettingsPanelView()

        right_layout.addWidget(self.mri_panel)

        main_layout.addLayout(self.left_layout, 23)
        main_layout.addWidget(separator1)
        main_layout.addLayout(middle_layout, 68)
        main_layout.addWidget(separator2)
        main_layout.addLayout(right_layout, 20)

# --------------------------------------------------------------------------
# adds all left, middle and right section under searchbar
        main_window_layout.addLayout(main_layout)

# putts all layout on central widget
        central_widget.setLayout(main_window_layout)

# --------------------------------------------------------------------------
# sizes of sections and seperaters/lines between the sections

        
        QTimer.singleShot(0, self._update_tab_divider)

    def show_overview(self):
        self.overview_btn.setChecked(True)
        self.stacked_widget.setCurrentWidget(self.overview_page)
        self.mri_panel.show_overview_panels()
        self._update_tab_divider()

    def show_explore(self):
        self.explore_btn.setChecked(True)
        self.stacked_widget.setCurrentWidget(self.explore_page)
        self.mri_panel.show_explore_panels()
        self._update_tab_divider()

    def _on_note_expanded(self, expanded: bool):
        self.previous_notepanel.notes_list.setVisible(not expanded)
        self.left_layout.setStretch(1, 0 if expanded else 1)
        self.left_layout.setStretch(2, 1 if expanded else 0)

    def _update_tab_divider(self):
        # Finds the currently selected navigation button
        active_button = (
            self.explore_btn if self.explore_btn.isChecked()
            else self.overview_btn
        )

        # Finds the button's horizontal position relative to the divider
        position = self.header_divider.mapFromGlobal(active_button.mapToGlobal(QPoint(0, 0)))
        # Positions the white segment underneath the selected button
        self.active_tab_gap.setGeometry(position.x(), 0, active_button.width(), 2)
        # Makes sure the white segment appears above the blue divider
        self.active_tab_gap.raise_()
        
    def resizeEvent(self, event):
        super().resizeEvent(event)

        # Updates the divider position after the window has been resized
        if hasattr(self, "active_tab_gap"):
            QTimer.singleShot(0, self._update_tab_divider)