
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

        # Connect the maximize signal to the method that controls
        # the visibility of the other dashboard components.
        self.timeline_widget.maximize_toggled.connect(self._set_timeline_maximized)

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

    def _set_timeline_maximized(self, maximized):
        # Hide the category overview and separator when the timeline
        # is maximized. Restore them when the timeline is minimized.
        self.category_overview.setVisible(not maximized)
        self.separator.setVisible(not maximized)

        # Update the maximize button symbol to reflect the current state.
        self.timeline_widget.maximize_button.setText("⤡" if maximized else "⤢")

class CategoryButtonOverview(QFrame):
    # Signal emitted when the user selects one of the category buttons.
    category_selected = pyqtSignal(str)

    def __init__(self):
        # Initialize the parent QFrame.
        super().__init__()

        # Create the main vertical layout.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 4)
        layout.setSpacing(8)

        # Create and configure the title.
        self.title = QLabel("CHANGES")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; font-weight: bold;")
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

            self.title.setText(f"CHANGES from {start_date} to {dates[-1]}")
        else:
            # Display the default title when no dates are available.
            self.title.setText("CHANGES")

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
    # Signal emitted whenever the timeline's maximized state changes.
    maximize_toggled = pyqtSignal(bool)

    def __init__(self):
        # Initialize the parent QFrame.
        super().__init__()

        # Create the main vertical layout.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # Create a separate widget to contain the timeline header.
        header_widget = QWidget()
        header = QGridLayout(header_widget)
        header.setContentsMargins(0, 0, 0, 0)

        # Configure the header columns to keep the title centered.
        header.setColumnMinimumWidth(0, 150)
        header.setColumnMinimumWidth(2, 150)
        header.setColumnStretch(0, 1)
        header.setColumnStretch(2, 1)

        # Create and configure the timeline title.
        self.title = QLabel("TIMELINE OF CATEGORIES")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; font-weight: bold;")

        # Create buttons for switching between graph and table.
        self.graph_button = QPushButton("Graph")
        self.table_button = QPushButton("Table")

        # Make the buttons checkable.
        self.graph_button.setCheckable(True)
        self.table_button.setCheckable(True)

        # Group the buttons to ensure only one can be selected at a time.
        self.mode_group = QButtonGroup(self)
        self.mode_group.setExclusive(True)
        self.mode_group.addButton(self.graph_button)
        self.mode_group.addButton(self.table_button)

        # Set the graph representation as the default selection.
        self.graph_button.setChecked(True)

        # Apply styling to the representation buttons.
        for button in (self.graph_button, self.table_button):
            button.setStyleSheet("""
                QPushButton {
                    padding: 5px 12px;
                    border: 1px solid #1d1a7a;
                    background-color: #1d1a7a;
                    color: white;
                }
                QPushButton:checked {
                    background-color: white;
                    color: #1d1a7a;
                }
            """)

        # Create a container for the representation buttons.
        mode_controls = QWidget()
        mode_layout = QHBoxLayout(mode_controls)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.addWidget(self.graph_button)
        mode_layout.addWidget(self.table_button)

        # Adjust the header columns to accommodate the buttons
        # while keeping the title centered.
        controls_width = mode_controls.sizeHint().width()
        header.setColumnMinimumWidth(0, controls_width)
        header.setColumnMinimumWidth(2, controls_width)

        # Add the header elements to their respective grid positions.
        header.addWidget(QWidget(), 0, 0)
        header.addWidget(self.title, 0, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        header.addWidget(mode_controls, 0, 2, alignment=Qt.AlignmentFlag.AlignRight)

        # Add the completed header to the main layout.
        layout.addWidget(header_widget)

        # Create a stacked widget to display either the graph or table.
        self.content = QStackedWidget()

        # Create the graph and table representations.
        self.chart = CategoryTimelineGraph()
        self.table = CategoryTimelineTable()

        # Create a separate page to contain the table.
        self.table_page = QWidget()
        table_page_layout = QVBoxLayout(self.table_page)
        table_page_layout.setContentsMargins(0, 0, 0, 0)

        # Align the table to the top of its page.
        table_page_layout.addWidget(self.table, alignment=Qt.AlignmentFlag.AlignTop,)

        # Prevent the table from expanding unnecessarily.
        table_page_layout.addStretch()

        # Add both representations to the stacked widget.
        self.content.addWidget(self.chart)
        self.content.addWidget(self.table_page)

        # Switch to the graph representation when Graph is clicked.
        self.graph_button.clicked.connect(lambda: self.content.setCurrentWidget(self.chart))

        # Switch to the table representation when Table is clicked.
        self.table_button.clicked.connect(lambda: self.content.setCurrentWidget(self.table_page))

        # Add the stacked widget to the main layout.
        layout.addWidget(self.content, stretch=1)

        # Create a footer layout for the maximize button.
        footer = QHBoxLayout()
        footer.addStretch()

        # Create and configure the maximize button.
        self.maximize_button = QPushButton("⤢")
        self.maximize_button.setFixedSize(28, 28)
        self.maximize_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.maximize_button.setToolTip("Expand view / Return view")

        # Define the visual appearance of the maximize button.
        self.maximize_button.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #1d1a7a;
                border: 2px solid #1d1a7a;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0f0f8;
            }
        """)

        # Connect the button click to the maximize method.
        self.maximize_button.clicked.connect(self._toggle_maximize)

        # Add the button to the footer and the footer to the main layout.
        footer.addWidget(self.maximize_button)
        layout.addLayout(footer)

        # Initialize the maximized state.
        self._maximized = False

    def update_data(self, dates, series, rows, only_one_examination=False):
        # Update the graph representation with the supplied data.
        self.chart.plot_features(dates, series, only_one_examination)

        # Update the table representation with the supplied data.
        self.table.populate(rows)

    def _toggle_maximize(self):
        # Reverse the current maximized state.
        self._maximized = not self._maximized

        # Notify the parent component that the state has changed.
        self.maximize_toggled.emit(self._maximized)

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
        # Initialize the parent QTableWidget.
        super().__init__()

        # Prevent the user from editing or selecting table contents.
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        # Hide the vertical row headers.
        self.verticalHeader().setVisible(False)

        # Enable alternating row colours.
        self.setAlternatingRowColors(True)

        # Configure the table appearance.
        self.setStyleSheet("""
            QTableWidget {
                gridline-color: #cccccc;
                border: 1px solid #333333;
            }
            QHeaderView::section {
                background-color: #1d1a7a;
                color: white;
                font-weight: bold;
                padding: 7px;
            }
        """)

    def populate(self, rows):
        # Clear the existing table contents.
        self.clear()

        # Configure the number of columns, headers and rows.
        self.setColumnCount(len(self.HEADERS))
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.setRowCount(len(rows))

        # Set the date column to a fixed width.
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(0, 130)

        # Allow the remaining columns to stretch.
        for column in range(1, len(self.HEADERS)):
            self.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)

        # Iterate through the supplied rows and populate each table cell.
        for row_index, row in enumerate(rows):
            for column_index, text in enumerate(row):

                # Create a table item containing the supplied text.
                item = QTableWidgetItem(text)

                # Center the text within the table cell.
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # Insert the item into its corresponding row and column.
                self.setItem(row_index, column_index, item)

        # Adjust row heights to fit their contents.
        self.resizeRowsToContents()

        # Calculate the height required for the table header.
        header_height = max(self.horizontalHeader().height(), self.horizontalHeader().sizeHint().height(), )

        # Calculate the combined height of all table rows.
        rows_height = sum(
            self.rowHeight(index)
            for index in range(len(rows))
        )

        # Set the table height to fit its header and all rows.
        self.setFixedHeight(header_height + rows_height + 2 * self.frameWidth())