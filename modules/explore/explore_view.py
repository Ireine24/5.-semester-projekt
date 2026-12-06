from bibli import *

from modules.utility.helpers import normalize_date_str
from modules.utility.widgets import BorderedFeatureCheckBox


class ExploreView(QWidget):
    def __init__(self):
        super().__init__()
        self._expanded_section: str | None = None

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 10, 0, 0)
        self.main_layout.setSpacing(12)

        # Graph section
        self.graph_container = QWidget()
        graph_layout = QVBoxLayout(self.graph_container)
        graph_layout.setContentsMargins(8, 4, 8, 4)
        graph_layout.setSpacing(6)

        self.date_range_label = QLabel("<b>Changes</b>")
        self.date_range_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_range_label.setStyleSheet("font-size: 16px; color: black;")
        self.expand_graph_btn = self._create_expand_button()
        self.expand_graph_btn.clicked.connect(
            lambda: self._toggle_expand("graph")
        )
        graph_layout.addWidget(
            self._create_title_header(
                self.date_range_label, self.expand_graph_btn
            )
        )

        self.graph_widget = RadiomicsGraphWidget()
        graph_layout.addWidget(self.graph_widget, stretch=1)

        # Separator
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.Shape.HLine)
        self.separator.setFixedHeight(1)
        self.separator.setStyleSheet("background-color: #cccccc; border: none;")

        # Table section
        self.table_container = QWidget()
        table_layout = QVBoxLayout(self.table_container)
        table_layout.setContentsMargins(8, 4, 8, 4)
        table_layout.setSpacing(6)

        self.title = QLabel("Timeline of features")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.expand_table_btn = self._create_expand_button()
        self.expand_table_btn.clicked.connect(
            lambda: self._toggle_expand("table")
        )
        table_layout.addWidget(
            self._create_title_header(self.title, self.expand_table_btn)
        )

        table_row = QHBoxLayout()
        table_row.setContentsMargins(0, 5, 0, 0)
        self.table_widget = RadiomicsTableWidget()
        table_row.addWidget(self.table_widget, stretch=1)
        table_layout.addLayout(table_row, stretch=1)

        self.main_layout.addWidget(self.graph_container, stretch=5)
        self.main_layout.addWidget(self.separator)
        self.main_layout.addWidget(self.table_container, stretch=4)

    @staticmethod
    def _create_expand_button() -> QPushButton:
        btn = QPushButton("⤢")
        btn.setFixedSize(28, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setToolTip("Expand / Restore view")
        btn.setStyleSheet("""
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
        return btn

    @staticmethod
    def _create_title_header(title: QLabel, expand_button: QPushButton) -> QWidget:
        header_widget = QWidget()
        header = QGridLayout(header_widget)
        header.setContentsMargins(0, 0, 0, 0)
        header.setColumnStretch(0, 1)
        header.setColumnStretch(2, 1)
        button_width = expand_button.sizeHint().width()
        header.setColumnMinimumWidth(0, button_width)
        header.setColumnMinimumWidth(2, button_width)
        header.addWidget(QWidget(), 0, 0)
        header.addWidget(title, 0, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        header.addWidget(
            expand_button, 0, 2, alignment=Qt.AlignmentFlag.AlignRight
        )
        return header_widget

    def _toggle_expand(self, section: str):
        if self._expanded_section == section:
            self._expanded_section = None
            self.graph_container.setVisible(True)
            self.expand_graph_btn.setVisible(True)
            self.separator.setVisible(True)
            self.table_container.setVisible(True)
            self.expand_graph_btn.setText("⤢")
            self.expand_table_btn.setText("⤢")
            self.table_widget.set_expanded(False)
        else:
            self._expanded_section = section
            show_graph = section == "graph"
            show_table = section == "table"

            self.graph_container.setVisible(show_graph)
            self.expand_graph_btn.setVisible(show_graph)
            self.separator.setVisible(False)
            self.table_container.setVisible(show_table)

            self.expand_graph_btn.setText("⤡" if show_graph else "⤢")
            self.expand_table_btn.setText("⤡" if show_table else "⤢")
            self.table_widget.set_expanded(show_table)

    def update_date_range(self, dates: list[str]):
        if len(dates) < 2:
            self.date_range_label.setText(
                "<b>Changes</b> from (Not enough examinations selected)"
            )
        else:
            self.date_range_label.setText(
                f"<b>Changes</b> from <b>{dates[0]}</b> to <b>{dates[-1]}</b>"
            )

    def update_graph(
        self,
        dates: list[str],
        series: dict[str, dict],
        only_one_examination: bool = False,
    ):
        self.graph_widget.plot_features(dates, series, only_one_examination)

    def update_table(
        self,
        dates: list[str],
        features: list[str],
        rows: list[list[str]],
    ):
        self.table_widget.populate(dates, features, rows)


class RadiomicsGraphWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.figure = Figure(facecolor="white")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(260)
        layout.addWidget(self.canvas)

    def plot_features(
        self,
        dates: list[str],
        series: dict[str, dict],
        only_one_examination: bool = False,
    ):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("white")

        self.figure.subplots_adjust(left=0.13, right=0.73, top=0.92, bottom=0.14)

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(1.4)
        ax.spines["bottom"].set_linewidth(1.4)
        ax.plot(0, 1, "^k", transform=ax.transAxes, clip_on=False, markersize=5)
        ax.plot(1, 0, ">k", transform=ax.transAxes, clip_on=False, markersize=5)
        ax.axhline(y=0, color="#cccccc", linestyle=":", linewidth=1.0, zorder=0)

        x_positions = list(range(len(dates)))
        for x in x_positions[1:]:
            ax.axvline(x=x, color="black", linestyle="--", linewidth=1.0, zorder=1)

        all_values: list[float] = []

        if len(dates) < 2:
            ax.text(
                0.5,
                0.5,
                "Not enough examinations selected",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color="#777777",
                fontsize=11,
            )
        elif only_one_examination:
            ax.text(
                0.5,
                0.5,
                "Only 1 examination available",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color="#777777",
                fontsize=11,
            )
        elif not dates:
            ax.text(
                0.5,
                0.5,
                "No examinations in the chosen time interval",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color="#777777",
                fontsize=11,
            )
        elif not series:
            ax.text(
                0.5,
                0.5,
                "Select feature(s) in the panel on the right",
                transform=ax.transAxes,
                ha="center",
                va="center",
                color="#777777",
                fontsize=11,
            )
        else:
            marker_style = "o" if len(dates) == 1 else None
            for feature_name, data in series.items():
                values = data["values"]
                color = data["color"]
                valid_points = [
                    (x, v) for x, v in zip(x_positions, values) if v is not None
                ]
                if not valid_points:
                    continue

                xs, ys = zip(*valid_points)
                all_values.extend(ys)
                ax.plot(
                    xs,
                    ys,
                    color=color,
                    linewidth=1.8,
                    marker=marker_style,
                    markersize=5,
                    label=textwrap.fill(feature_name, width=20),
                    zorder=3,
                )

            legend = ax.legend(
                loc="upper right",
                bbox_to_anchor=(0.98, 0.98),
                bbox_transform=self.figure.transFigure,
                ncol=max(1, math.ceil(len(series) / 18)),
                frameon=True,
                edgecolor="#cccccc",
                facecolor="white",
                fontsize=9,
                handlelength=1.0,
                labelspacing=1.0,
            )
            for handle in legend.legend_handles:
                handle.set_linewidth(6.0)

        if dates:
            ax.set_xticks(x_positions)
            ax.set_xticklabels(dates, fontweight="bold", fontsize=9)
            right_bound = max(len(dates) - 0.6, 1.0)
            ax.set_xlim(-0.05 if len(dates) == 1 else 0, right_bound)
        else:
            ax.set_xticks([])
        ax.tick_params(axis="x", length=0, pad=8)

        if not all_values or max(abs(v) for v in all_values) <= 20:
            ticks = [-20, -10, 0, 10, 20]
            ax.set_ylim(-25, 25)
        else:
            low = min(min(all_values), 0.0)
            high = max(max(all_values), 0.0)
            span = max(high - low, 10.0)

            raw_step = span / 6.0
            magnitude = 10 ** math.floor(math.log10(raw_step))
            step = magnitude
            for mult in (1, 2, 5, 10):
                if mult * magnitude >= raw_step:
                    step = mult * magnitude
                    break
            step = int(step)

            y_min_tick = math.floor(low / step) * step
            y_max_tick = math.ceil(high / step) * step

            if y_min_tick == 0:
                y_min_tick = -step
            if y_max_tick == 0:
                y_max_tick = step

            num_steps = int(round((y_max_tick - y_min_tick) / step))
            ticks = [y_min_tick + i * step for i in range(num_steps + 1)]
            ax.set_ylim(y_min_tick - step * 0.25, y_max_tick + step * 0.35)

        ax.set_yticks(ticks)
        ax.set_yticklabels([f"{int(t)}%" for t in ticks], fontweight="bold", fontsize=9)
        ax.set_ylabel("Change [%]", fontweight="bold", fontsize=9, labelpad=6)
        ax.tick_params(axis="y", length=0, pad=6)

        self.canvas.draw()


class RadiomicsTableWidget(QTableWidget):
    DATE_COLUMN_WIDTH = 120

    def __init__(self):
        super().__init__()
        self._min_row_height = 44
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.setHorizontalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )
        self.setVerticalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel
        )
        self.setWordWrap(True)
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

        v_header = self.verticalHeader()
        available_h = self.viewport().height()

        if available_h > 0 and row_count * self._min_row_height <= available_h:
            if v_header.sectionResizeMode(0) != QHeaderView.ResizeMode.Stretch:
                v_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        else:
            if v_header.sectionResizeMode(0) != QHeaderView.ResizeMode.Fixed:
                v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
            for row in range(row_count):
                target_height = (
                    self._min_row_height + 6 if row == 0 else self._min_row_height
                )
                if self.rowHeight(row) != target_height:
                    self.setRowHeight(row, target_height)

    def populate(
        self,
        dates: list[str],
        features: list[str],
        rows: list[list[str]],
    ):
        self.clear()
        self.clearSpans()
        has_dates = bool(dates)
        has_features = bool(features)
        row_dates = dates if has_dates else ["-"]
        feature_columns = len(features) if has_features else 1
        self.setRowCount(len(row_dates))
        self.setColumnCount(1 + feature_columns)

        headers = ["Date:"]
        headers.extend(f"{feature}\n[Δ%]" for feature in features)
        if not has_features:
            headers.append("-")
        self.setHorizontalHeaderLabels(headers)

        header = self.horizontalHeader()
        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        header.setMinimumHeight(54 if self._min_row_height > 44 else 44)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(0, self.DATE_COLUMN_WIDTH)
        for col in range(1, 1 + feature_columns):
            header.setSectionResizeMode(
                col, QHeaderView.ResizeMode.ResizeToContents
            )

        bold_font = QFont()
        bold_font.setBold(True)
        if not has_dates and not has_features:
            prompt = (
                "Select date(s) and feature(s) in the panel on the right"
            )
        elif not has_dates:
            prompt = "Select date(s) in the panel on the right"
        elif not has_features:
            prompt = "Select feature(s) in the panel on the right"
        else:
            prompt = None

        for row_idx, date_str in enumerate(row_dates):
            if not has_dates:
                date_text = "-"
            elif row_idx == 0:
                date_text = f"{date_str}\nBaseline"
            else:
                date_text = date_str
            date_item = QTableWidgetItem(date_text)
            date_item.setFont(bold_font)
            date_item.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )
            self.setItem(row_idx, 0, date_item)

            if prompt is not None:
                if not has_dates and has_features and len(features) > 1:
                    self.setSpan(row_idx, 1, 1, len(features))
                prompt_item = QTableWidgetItem(prompt)
                prompt_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(row_idx, 1, prompt_item)
            elif row_idx < len(rows):
                for col_idx, cell_text in enumerate(rows[row_idx], start=1):
                    item = QTableWidgetItem(cell_text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(row_idx, col_idx, item)

        self._update_row_sizing()
        header.resizeSections(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(0, self.DATE_COLUMN_WIDTH)
        header.setStretchLastSection(True)


class DurationPanel(QFrame):
    dates_changed = pyqtSignal(list)

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()

        title = QLabel("Duration")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        layout.addWidget(title)

        self.no_data_label = QLabel("No available data")
        self.no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.no_data_label)

        self.checkbox_layout = QVBoxLayout()
        layout.addLayout(self.checkbox_layout)

        self.examination_checkboxes: dict[int, QCheckBox] = {}
        self.setLayout(layout)

    def set_examinations(
        self,
        examinations: list,
        has_patient_data: bool = False,
    ):
        for checkbox in self.examination_checkboxes.values():
            self.checkbox_layout.removeWidget(checkbox)
            checkbox.deleteLater()
        self.examination_checkboxes.clear()
        self.no_data_label.setVisible(not has_patient_data)

        for examination in examinations:
            examination_id = examination["ExaminationID"]
            raw_date = str(examination["Date"])
            formatted_date = normalize_date_str(raw_date) or raw_date

            checkbox = BorderedFeatureCheckBox(formatted_date)
            checkbox.setChecked(True)
            checkbox.toggled.connect(self._emit_selected_dates)

            self.checkbox_layout.addWidget(checkbox)
            self.examination_checkboxes[examination_id] = checkbox

    def get_selected_dates(self) -> list[str]:
        return [
            checkbox.text().replace("&", "").strip()
            for checkbox in self.examination_checkboxes.values()
            if checkbox.isChecked()
        ]

    def _emit_selected_dates(self):
        self.dates_changed.emit(self.get_selected_dates())