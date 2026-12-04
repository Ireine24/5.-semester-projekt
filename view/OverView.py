
"""
Overview View
=============

This file contains the graphical components used to display the
overview of category changes over time.

The file consists of five classes:

1. OverView
   The main container for the overview page. Combines the category
   button overview and the timeline widget.

2. CategoryButtonOverview
   Displays the available categories and their recent percentage
   changes. Emits a signal when the user selects a category.

3. CategoryTimelineWidget
   Displays the timeline information and allows the user to switch
   between a graph and a table representation. Also handles
   maximizing and restoring the timeline display.

4. CategoryTimelineGraph
   Creates and displays the graph using Matplotlib. Handles plotting
   category changes over time, including axes, labels, legends and
   dynamic scaling.

5. CategoryTimelineTable
   Displays the timeline information in a read-only table.
"""

# Import PyQt components and other shared dependencies.
from bibli import *
from overview_config import (
    OVERVIEW_CATEGORIES,
    OVERVIEW_TABLE_HEADERS,
)

class OverView(QWidget):
    # Signal emitted when the user selects a category.
    category_selected = pyqtSignal(str)

    def __init__(self):
        # Initialize the parent QWidget.
        super().__init__()

        # Create the main vertical layout.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 0)
        layout.setSpacing(12)

        # Create a separate layout for the dashboard components.
        dashboard_layout = QVBoxLayout()
        dashboard_layout.setContentsMargins(0, 0, 0, 0)
        dashboard_layout.setSpacing(12)

        # Create the category button overview.
        self.category_overview = CategoryButtonOverview()

        # Forward category selection signals to the parent View.
        self.category_overview.category_selected.connect(self.category_selected.emit)

        # Create a horizontal separator between the category overview
        # and the timeline widget.
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.Shape.HLine)
        self.separator.setFixedHeight(1)
        self.separator.setStyleSheet("background-color: #cccccc; border: none;")

        # Create the timeline widget.
        self.timeline_widget = CategoryTimelineWidget()

        # Hide the dashboard summary while the graph or table is expanded.
        self.timeline_widget.expand_toggled.connect(self._set_timeline_expanded)

        # Add the components to the dashboard layout.
        dashboard_layout.addWidget(self.category_overview)
        dashboard_layout.addWidget(self.separator)
        dashboard_layout.addWidget(self.timeline_widget, stretch=1)

        # Add the dashboard layout to the main layout.
        layout.addLayout(dashboard_layout)

    def update_timeline(self, data, only_one_examination=False):
        # Update the category overview with the dates and recent changes.
        self.category_overview.update_changesfromtotitle(data["dates"], data["recent_changes"])

        # Update the timeline graph and table with the supplied data.
        self.timeline_widget.update_data(
            data["dates"],
            data["series"],
            data["rows"],
            only_one_examination,
        )

    def _set_timeline_expanded(self, expanded):
        # Hide the category overview and separator when the timeline
        # graph or table is expanded, then restore them on return.
        self.category_overview.setVisible(not expanded)
        self.separator.setVisible(not expanded)

class CategoryButtonOverview(QFrame):
    # Signal emitted when the user selects one of the category buttons.
    category_selected = pyqtSignal(str)

    def __init__(self):
        # Initialize the parent QFrame.
        super().__init__()

        # Create the main vertical layout.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # Create and configure the title.
        self.title = QLabel("<b>Changes</b> (no patient selected)")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("font-size: 16px;")
        layout.addWidget(self.title)

        # Create a horizontal layout for the category buttons.
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)

        # Store references to the category buttons.
        self.category_buttons = {}

        # Create one button for each category.
        for category in OVERVIEW_CATEGORIES:
            button = QPushButton()
            button.setMinimumHeight(72)

            # Define the visual appearance of the buttons.
            button.setStyleSheet("""
                QPushButton {
                    border: 1px solid #999999;
                    border-radius: 4px;
                    background-color: white;
                    font-size: 15px;
                    font-weight: bold;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
                QPushButton:pressed {
                    background-color: #e0e0e0;
                }
            """)

            # Connect the button click to the category selection signal.
            # The default argument captures the current category so that each button emits its own category name.
            button.clicked.connect(
                lambda checked=False, selected=category:
                    self.category_selected.emit(selected)
            )

            # Store the button and add it to the layout.
            self.category_buttons[category] = button
            buttons_layout.addWidget(button)

        # Add the category buttons to the main layout.
        layout.addLayout(buttons_layout)

        # Initialize the component with empty data.
        self.update_changesfromtotitle([], {})

    def update_changesfromtotitle(self, dates, recent_changes):
        # Update the title to show the period covered by the data.
        if dates:
            # Use the second-to-last date as the starting date
            # when multiple dates are available.
            start_date = dates[-2] if len(dates) > 1 else dates[0]

            self.title.setText(f"<b>Changes</b> from <b>{start_date}</b> to <b>{dates[-1]}</b>")
        else:
            # Display the default title when no dates are available.
            self.title.setText("<b>Changes</b> (no patient selected)")

        # Update each category button with its percentage change.
        for category, button in self.category_buttons.items():
            change = recent_changes.get(category)

            # Display a message if no change data is available.
            # Otherwise, format the percentage to one decimal place.
            value = (
                "-"
                if change is None
                else f"{change:+.1f}%"
            )

            # Display the category name and its percentage change.
            button.setText(f"{category}\n{value}")

class CategoryTimelineWidget(QFrame):
    # Signal emitted whenever the selected view is expanded or restored.
    expand_toggled = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self._current_mode = "graph"
        self._is_expanded = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        header_widget = QWidget()
        header = QGridLayout(header_widget)
        header.setContentsMargins(0, 0, 0, 0)
        header.setColumnStretch(0, 1)
        header.setColumnStretch(2, 1)

        self.title = QLabel("Timeline of categories")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.graph_button = QPushButton("Graph")
        self.table_button = QPushButton("Table")
        self.graph_button.setCheckable(True)
        self.table_button.setCheckable(True)
        self.mode_group = QButtonGroup(self)
        self.mode_group.setExclusive(True)
        self.mode_group.addButton(self.graph_button)
        self.mode_group.addButton(self.table_button)
        self.graph_button.setChecked(True)

        for button in (self.graph_button, self.table_button):
            button.setStyleSheet("""
                QPushButton {
                    padding: 5px 12px;
                    background-color: #1d1a7a;
                    color: white;
                    border: 1px solid gray;
                }
                QPushButton:checked {
                    background-color: white;
                    color: black;
                }
            """)

        mode_controls = QWidget()
        mode_layout = QHBoxLayout(mode_controls)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.addWidget(self.graph_button)
        mode_layout.addWidget(self.table_button)

        self.expand_button = self._create_expand_button()
        self.expand_button.clicked.connect(self._toggle_expand)
        mode_layout.addWidget(self.expand_button)

        header.setColumnMinimumWidth(0, mode_controls.sizeHint().width())
        header.setColumnMinimumWidth(2, mode_controls.sizeHint().width())
        header.addWidget(QWidget(), 0, 0)
        header.addWidget(self.title, 0, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        header.addWidget(mode_controls, 0, 2, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(header_widget)

        self.content = QStackedWidget()
        self.chart = CategoryTimelineGraph()
        self.table = CategoryTimelineTable()
        self.table_page = QWidget()
        table_page_layout = QVBoxLayout(self.table_page)
        table_page_layout.setContentsMargins(0, 0, 0, 0)
        table_page_layout.addWidget(self.table, stretch=1)

        self.content.addWidget(self.chart)
        self.content.addWidget(self.table_page)
        self.graph_button.clicked.connect(lambda: self._select_mode("graph"))
        self.table_button.clicked.connect(lambda: self._select_mode("table"))
        layout.addWidget(self.content, stretch=1)

    @staticmethod
    def _create_expand_button() -> QPushButton:
        button = QPushButton("⤢")
        button.setFixedSize(28, 28)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setToolTip("Expand / Restore view")
        button.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                border: 1px solid gray;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f8;
            }
        """)
        return button

    def update_data(self, dates, series, rows, only_one_examination=False):
        # Update the graph representation with the supplied data.
        self.chart.plot_features(dates, series, only_one_examination)

        # Update the table representation with the supplied data.
        self.table.populate(rows)

    def _select_mode(self, mode: str):
        self._current_mode = mode
        self.content.setCurrentWidget(
            self.chart if mode == "graph" else self.table_page
        )
        self.table.set_expanded(self._is_expanded and mode == "table")

    def _toggle_expand(self):
        self._is_expanded = not self._is_expanded
        self.expand_button.setText("⤡" if self._is_expanded else "⤢")
        self.table.set_expanded(self._is_expanded and self._current_mode == "table")
        self.expand_toggled.emit(self._is_expanded)

class CategoryTimelineGraph(QWidget):
    # Initialize the graph widget and its Matplotlib canvas.
    def __init__(self):
        super().__init__()

        # Create the layout for the graph.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create the Matplotlib figure and connect it to a canvas.
        self.figure = Figure(facecolor="white")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(260)

        # Add the canvas to the layout.
        layout.addWidget(self.canvas)

    def plot_features(self, dates: list[str], series: dict[str, dict], only_one_examination: bool = False,):
        # Clear the previous graph before drawing a new one.
        self.figure.clear()

        # Create the graph axes and configure the background.
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("white")

        # Adjust the graph margins to leave room for the legend.
        self.figure.subplots_adjust(left=0.13, right=0.73, top=0.92, bottom=0.14)

        # Configure the graph axes and remove the top and right borders.
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(1.4)
        ax.spines["bottom"].set_linewidth(1.4)

        # Add arrowheads to the ends of the x and y axes.
        ax.plot(0, 1, "^k", transform=ax.transAxes, clip_on=False, markersize=5)
        ax.plot(1, 0, ">k", transform=ax.transAxes, clip_on=False, markersize=5)

        # Add a horizontal reference line at zero percent change.
        ax.axhline(y=0, color="#cccccc", linestyle=":", linewidth=1.0, zorder=0)

        # Assign an x-axis position to each date.
        x_positions = list(range(len(dates)))

        # Add vertical dashed lines to separate the dates.
        for x in x_positions[1:]:
            ax.axvline(x=x, color="black", linestyle="--", linewidth=1.0, zorder=1)

        # Store all valid values to determine the y-axis scale.
        all_values: list[float] = []
        has_plottable_data = any(
            any(
                value is not None
                for _, value in zip(x_positions, data["values"])
            )
            for data in series.values()
        )

        # Display a message when the patient has only one examination.
        if only_one_examination:
            ax.text(0.5, 0.5, "Only 1 examination available", transform=ax.transAxes, ha="center", va="center", color="#777777", fontsize=11,)

        # Display a message when no dates have been selected.
        elif not dates:
            ax.text(0.5, 0.5, "No available data", transform=ax.transAxes, ha="center", va="center", color="#777777", fontsize=11, )

        elif not has_plottable_data:
            ax.text(0.5, 0.5, "No category data available", transform=ax.transAxes, ha="center", va="center", color="#777777", fontsize=11, )

        else:
            # Use markers when only one date is available.
            marker_style = "o" if len(dates) == 1 else None

            # Iterate through each feature and its corresponding data.
            for feature_name, data in series.items():
                values = data["values"]
                color = data["color"]

                # Exclude missing values from the plotted data.
                valid_points = [
                    (x, v)
                    for x, v in zip(x_positions, values)
                    if v is not None
                ]

                # Skip features without any valid data points.
                if not valid_points:
                    continue

                # Separate the x and y coordinates.
                xs, ys = zip(*valid_points)

                # Store the values for calculating the y-axis scale.
                all_values.extend(ys)

                # Plot the feature using its assigned colour.
                ax.plot(xs, ys, color=color, linewidth=1.8, marker=marker_style, markersize=5, label=feature_name, zorder=3, )

            # Create a legend identifying the plotted features.
            legend = ax.legend(loc="upper left", bbox_to_anchor=(1.03, 1.0), frameon=True, edgecolor="#cccccc", facecolor="white", fontsize=9, handlelength=1.0, labelspacing=1.0, )

            # Increase the thickness of the legend line samples.
            for handle in legend.legend_handles:
                handle.set_linewidth(6.0)

        # Configure the x-axis using the supplied dates.
        if dates:
            ax.set_xticks(x_positions)
            ax.set_xticklabels(dates, fontweight="bold", fontsize=9)

            # Adjust the horizontal graph limits.
            right_bound = max(len(dates) - 0.6, 1.0)
            ax.set_xlim(-0.05 if len(dates) == 1 else 0, right_bound)
        else:
            ax.set_xticks([])

        # Remove the x-axis tick marks and adjust label spacing.
        ax.tick_params(axis="x", length=0, pad=8)

        # Determine the y-axis scale based on the plotted values.
        if not all_values or max(abs(v) for v in all_values) <= 20:
            # Use a fixed scale when values are within -20% and +20%.
            ticks = [-20, -10, 0, 10, 20]
            ax.set_ylim(-25, 25)

        else:
            # Determine the minimum and maximum values.
            low = min(min(all_values), 0.0)
            high = max(max(all_values), 0.0)
            span = max(high - low, 10.0)

            # Calculate a suitable interval between y-axis tick marks.
            raw_step = span / 6.0
            magnitude = 10 ** math.floor(math.log10(raw_step))
            step = magnitude

            # Select an interval based on 1, 2, 5 or 10 times the magnitude.
            for mult in (1, 2, 5, 10):
                if mult * magnitude >= raw_step:
                    step = mult * magnitude
                    break

            step = int(step)

            # Round the minimum and maximum values to the nearest interval.
            y_min_tick = math.floor(low / step) * step
            y_max_tick = math.ceil(high / step) * step

            # Ensure that zero is not the outermost tick mark.
            if y_min_tick == 0:
                y_min_tick = -step

            if y_max_tick == 0:
                y_max_tick = step

            # Generate the tick positions.
            num_steps = int(round((y_max_tick - y_min_tick) / step))
            ticks = [
                y_min_tick + i * step
                for i in range(num_steps + 1)
            ]

            # Adjust the vertical graph limits.
            ax.set_ylim(y_min_tick - step * 0.25, y_max_tick + step * 0.35)

        # Configure the y-axis labels and title.
        ax.set_yticks(ticks)
        ax.set_yticklabels([f"{int(t)}%" for t in ticks], fontweight="bold", fontsize=9)
        ax.set_ylabel("Change [%]", fontweight="bold", fontsize=9, labelpad=6)

        # Remove the y-axis tick marks and adjust label spacing.
        ax.tick_params(axis="y", length=0, pad=6)

        # Redraw the canvas to display the updated graph.
        self.canvas.draw()

class CategoryTimelineTable(QTableWidget):
    # Define the column headers shared by all instances of this table.
    HEADERS = OVERVIEW_TABLE_HEADERS

    def __init__(self):
        super().__init__()
        self._min_row_height = 44
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)
        self._apply_style(font_size=12)

    def _apply_style(self, font_size: int):
        self.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                color: black;
                gridline-color: #333333;
                border: 1px solid #333333;
                font-size: {font_size}px;
            }}
            QHeaderView::section {{
                background-color: #1d1a7a;
                color: white;
                font-weight: bold;
                font-size: {font_size}px;
                padding: 8px;
                border: 1px solid #1d1a7a;
                text-align: left;
            }}
        """)

    def set_expanded(self, expanded: bool):
        self._min_row_height = 56 if expanded else 44
        self._apply_style(font_size=15 if expanded else 12)
        self.horizontalHeader().setMinimumHeight(54 if expanded else 44)
        self._update_row_sizing()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_row_sizing()

    def _update_row_sizing(self):
        row_count = self.rowCount()
        if row_count == 0:
            return

        vertical_header = self.verticalHeader()
        available_height = self.viewport().height()
        if (
            available_height > 0
            and row_count * self._min_row_height <= available_height
        ):
            if (
                vertical_header.sectionResizeMode(0)
                != QHeaderView.ResizeMode.Stretch
            ):
                vertical_header.setSectionResizeMode(
                    QHeaderView.ResizeMode.Stretch
                )
        else:
            if (
                vertical_header.sectionResizeMode(0)
                != QHeaderView.ResizeMode.Fixed
            ):
                vertical_header.setSectionResizeMode(
                    QHeaderView.ResizeMode.Fixed
                )
            for row in range(row_count):
                target_height = (
                    self._min_row_height + 6
                    if row == 0
                    else self._min_row_height
                )
                if self.rowHeight(row) != target_height:
                    self.setRowHeight(row, target_height)

    def populate(self, rows):
        self.clear()
        self.setRowCount(len(rows))
        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)

        header = self.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setMinimumHeight(54 if self._min_row_height > 44 else 44)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        for column in range(1, len(self.HEADERS)):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)

        bold_font = QFont()
        bold_font.setBold(True)
        for row_index, row in enumerate(rows):
            for column_index, text in enumerate(row):
                if column_index == 0:
                    date_text = f"{text}\nBaseline" if row_index == 0 else text
                    item = QTableWidgetItem(date_text)
                    item.setFont(bold_font)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                else:
                    item = QTableWidgetItem(text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(row_index, column_index, item)

        self._update_row_sizing()