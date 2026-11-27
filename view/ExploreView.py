from bibli import *


class ExploreView(QWidget):
    def __init__(self):
        super().__init__()
        self._expanded_section: str | None = None
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 5, 15, 10)
        main_layout.setSpacing(10)

        # --- Fælles top-linje (datospænd bliver altid synligt) ---
        header_row = QHBoxLayout()
        header_row.addSpacing(28)  # Holder overskriften centreret ift. knappen til højre
        header_row.addStretch()

        self.date_range_label = QLabel("<b>CHANGES</b>")
        self.date_range_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_range_label.setStyleSheet("font-size: 16px; color: black;")
        header_row.addWidget(self.date_range_label)

        header_row.addStretch()

        self.expand_graph_btn = self._create_expand_button()
        self.expand_graph_btn.clicked.connect(lambda: self._toggle_expand("graph"))
        # Bevarer bredden når knappen skjules, så overskriften ikke hopper
        sp = self.expand_graph_btn.sizePolicy()
        sp.setRetainSizeWhenHidden(True)
        self.expand_graph_btn.setSizePolicy(sp)
        header_row.addWidget(self.expand_graph_btn)

        main_layout.addLayout(header_row)

        # --- Øverste sektion: Graf ---
        self.graph_container = QWidget()
        graph_layout = QVBoxLayout(self.graph_container)
        graph_layout.setContentsMargins(0, 0, 0, 0)
        graph_layout.setSpacing(0)

        self.graph_widget = RadiomicsGraphWidget()
        graph_layout.addWidget(self.graph_widget)

        # --- Vandret adskillelseslinje ---
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.Shape.HLine)
        self.separator.setFixedHeight(1)
        self.separator.setStyleSheet("background-color: #cccccc; border: none;")

        # --- Nederste sektion: Tabel ---
        self.table_container = QWidget()
        table_row = QHBoxLayout(self.table_container)
        table_row.setContentsMargins(0, 5, 0, 0)
        table_row.setSpacing(8)

        self.table_widget = RadiomicsTableWidget()

        expand_table_col = QVBoxLayout()
        expand_table_col.setContentsMargins(0, 0, 0, 0)
        self.expand_table_btn = self._create_expand_button()
        self.expand_table_btn.clicked.connect(lambda: self._toggle_expand("table"))
        expand_table_col.addWidget(self.expand_table_btn)
        expand_table_col.addStretch()

        table_row.addWidget(self.table_widget, stretch=1)
        table_row.addLayout(expand_table_col)

        main_layout.addWidget(self.graph_container, stretch=5)
        main_layout.addWidget(self.separator)
        main_layout.addWidget(self.table_container, stretch=4)

    def _create_expand_button(self) -> QPushButton:
        btn = QPushButton("⤢")
        btn.setFixedSize(28, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setToolTip("Udvid / gendan visning")
        btn.setStyleSheet("""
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
        return btn

    def _toggle_expand(self, section: str):
        if self._expanded_section == section:
            # Gendan normal delt visning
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

    # --- Offentlige metoder kaldt af ExploreController ---
    def update_date_range(self, dates: list[str]):
        if not dates:
            self.date_range_label.setText("<b>CHANGES</b> (ingen datoer valgt)")
        elif len(dates) == 1:
            self.date_range_label.setText(f"<b>BASELINE</b> {dates[0]}")
        else:
            self.date_range_label.setText(
                f"<b>CHANGES</b> from <b>{dates[0]}</b> to <b>{dates[-1]}</b>"
            )

    def update_graph(self, dates: list[str], series: dict[str, dict]):
        self.graph_widget.plot_features(dates, series)

    def update_table(self, dates: list[str], features: list[str], rows: list[list[str]]):
        self.table_widget.populate(dates, features, rows)
    def __init__(self):
        super().__init__()
        self._expanded_section: str | None = None
        self._last_dates: list[str] = []
        self._last_features: list[str] = []
        self._last_rows: list[list[str]] = []
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 5, 15, 10)
        main_layout.setSpacing(10)

        # --- Øverste sektion: Graf ---
        self.graph_container = QWidget()
        graph_layout = QVBoxLayout(self.graph_container)
        graph_layout.setContentsMargins(0, 0, 0, 0)
        graph_layout.setSpacing(4)

        header_row = QHBoxLayout()
        header_row.addStretch()

        self.date_range_label = QLabel("<b>CHANGES</b>")
        self.date_range_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_range_label.setStyleSheet("font-size: 16px; color: black;")
        header_row.addWidget(self.date_range_label)

        header_row.addStretch()

        self.expand_graph_btn = self._create_expand_button()
        self.expand_graph_btn.clicked.connect(lambda: self._toggle_expand("graph"))
        header_row.addWidget(self.expand_graph_btn)

        self.graph_widget = RadiomicsGraphWidget()

        graph_layout.addLayout(header_row)
        graph_layout.addWidget(self.graph_widget)

        # --- Vandret adskillelseslinje ---
        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.Shape.HLine)
        self.separator.setFixedHeight(1)
        self.separator.setStyleSheet("background-color: #cccccc; border: none;")

        # --- Nederste sektion: Tabel ---
        self.table_container = QWidget()
        table_row = QHBoxLayout(self.table_container)
        table_row.setContentsMargins(0, 5, 0, 0)
        table_row.setSpacing(8)

        self.table_widget = RadiomicsTableWidget()

        # Læg tabellen i en lodret kolonne med stretch under,
        # så rammen kun omslutter de faktiske rækker
        table_col = QVBoxLayout()
        table_col.setContentsMargins(0, 0, 0, 0)
        table_col.addWidget(self.table_widget)
        table_col.addStretch()

        expand_table_col = QVBoxLayout()
        expand_table_col.setContentsMargins(0, 0, 0, 0)
        self.expand_table_btn = self._create_expand_button()
        self.expand_table_btn.clicked.connect(self._open_expanded_table)
        expand_table_col.addWidget(self.expand_table_btn)
        expand_table_col.addStretch()

        table_row.addLayout(table_col, stretch=1)
        table_row.addLayout(expand_table_col)

        main_layout.addWidget(self.graph_container, stretch=5)
        main_layout.addWidget(self.separator)
        main_layout.addWidget(self.table_container, stretch=4)

    def _open_expanded_table(self):
        """Åbner tabellen i et bredt pop-up-vindue med større og tydeligere tekst."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Radiomics – Tabel")
        dialog.setStyleSheet("background-color: white; color: black;")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(12)

        top_bar = QHBoxLayout()
        title = QLabel(self.date_range_label.text())
        title.setStyleSheet("font-size: 18px; color: black;")

        close_btn = QPushButton("Luk")
        close_btn.setFixedWidth(90)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #1d1a7a;
                color: white;
                font-weight: bold;
                padding: 6px 12px;
                border: none;
            }
            QPushButton:hover {
                background-color: #2c289e;
            }
        """)
        close_btn.clicked.connect(dialog.close)

        top_bar.addWidget(title)
        top_bar.addStretch()
        top_bar.addWidget(close_btn)

        expanded_table = RadiomicsTableWidget(font_size=14, row_height=52)
        expanded_table.populate(
            self._last_dates, self._last_features, self._last_rows
        )

        layout.addLayout(top_bar)
        layout.addWidget(expanded_table)
        layout.addStretch()

        parent_win = self.window()
        width = max(int(parent_win.width() * 0.85), 900)
        max_h = max(int(parent_win.height() * 0.80), 450)
        target_h = expanded_table.maximumHeight() + 100
        dialog.resize(width, min(max(target_h, 280), max_h))

        dialog.exec()

    def update_table(self, dates: list[str], features: list[str], rows: list[list[str]]):
        self._last_dates = list(dates)
        self._last_features = list(features)
        self._last_rows = [list(r) for r in rows]
        self.table_widget.populate(dates, features, rows)

    def _create_expand_button(self) -> QPushButton:
        btn = QPushButton("⤢")
        btn.setFixedSize(28, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setToolTip("Expand / restor view")
        btn.setStyleSheet("""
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
        return btn

    def _toggle_expand(self, section: str):
        if self._expanded_section == section:
            # Restore normal separated view
            self._expanded_section = None
            self.graph_container.setVisible(True)
            self.separator.setVisible(True)
            self.table_container.setVisible(True)
        else:
            self._expanded_section = section
            self.graph_container.setVisible(section == "graph")
            self.separator.setVisible(False)
            self.table_container.setVisible(section == "table")

    # Public methods that can be called by exploreController
    def update_date_range(self, dates: list[str]):
        if not dates:
            self.date_range_label.setText("<b>CHANGES</b> (ingen datoer valgt)")
        elif len(dates) == 1:
            self.date_range_label.setText(f"<b>BASELINE</b> {dates[0]}")
        else:
            self.date_range_label.setText(
                f"<b>CHANGES</b> from <b>{dates[0]}</b> to <b>{dates[-1]}</b>"
            )

    def update_graph(self, dates: list[str], series: dict[str, dict]):
        self.graph_widget.plot_features(dates, series)

class RadiomicsGraphWidget(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.figure = Figure(facecolor="white")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(260)
        layout.addWidget(self.canvas)

    def plot_features(self, dates: list[str], series: dict[str, dict]):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor("white")

        # Lidt ekstra plads til venstre til fx "1250%" og label "Change [%]"
        self.figure.subplots_adjust(left=0.13, right=0.73, top=0.92, bottom=0.14)

        # Pile på x- og y-aksen
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_linewidth(1.4)
        ax.spines["bottom"].set_linewidth(1.4)
        ax.plot(0, 1, "^k", transform=ax.transAxes, clip_on=False, markersize=5)
        ax.plot(1, 0, ">k", transform=ax.transAxes, clip_on=False, markersize=5)

        # Diskret 0%-linje så stigning/fald er tydeligt
        ax.axhline(y=0, color="#cccccc", linestyle=":", linewidth=1.0, zorder=0)

        x_positions = list(range(len(dates)))

        # Lodrette stiplede linjer ved efterfølgende undersøgelsesdatoer
        for x in x_positions[1:]:
            ax.axvline(x=x, color="black", linestyle="--", linewidth=1.0, zorder=1)

        all_values: list[float] = []

        if not dates:
            ax.text(
                0.5, 0.5,
                "Ingen undersøgelser i det valgte datointerval",
                transform=ax.transAxes,
                ha="center", va="center",
                color="#777777", fontsize=11,
            )
        elif not series:
            ax.text(
                0.5, 0.5,
                "Vælg en eller flere features i panelet til højre",
                transform=ax.transAxes,
                ha="center", va="center",
                color="#777777", fontsize=11,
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
                    label=feature_name,
                    zorder=3,
                )

            legend = ax.legend(
                loc="upper left",
                bbox_to_anchor=(1.03, 1.0),
                frameon=True,
                edgecolor="#cccccc",
                facecolor="white",
                fontsize=9,
                handlelength=1.0,
                labelspacing=1.0,
            )
            for handle in legend.legend_handles:
                handle.set_linewidth(6.0)

        # X-akse
        if dates:
            ax.set_xticks(x_positions)
            ax.set_xticklabels(dates, fontweight="bold", fontsize=9)
            right_bound = max(len(dates) - 0.6, 1.0)
            ax.set_xlim(-0.05 if len(dates) == 1 else 0, right_bound)
        else:
            ax.set_xticks([])
        ax.tick_params(axis="x", length=0, pad=8)

        # Y-akse med dynamiske, pænt fordelte procent-trin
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
            for mult in (1, 2, 2.5, 5, 10):
                if mult * magnitude >= raw_step:
                    step = mult * magnitude
                    break
            step = int(step) if step >= 1 else step

            y_min_tick = math.floor(low / step) * step
            y_max_tick = math.ceil(high / step) * step

            # Giv lidt luft under/over 0%, så linjer ved 0 ikke klistrer til aksen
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

        v_header = self.verticalHeader()
        available_h = self.viewport().height()

        if available_h > 0 and row_count * self._min_row_height <= available_h:
            if v_header.sectionResizeMode(0) != QHeaderView.ResizeMode.Stretch:
                v_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        else:
            if v_header.sectionResizeMode(0) != QHeaderView.ResizeMode.Fixed:
                v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
            for r in range(row_count):
                target_h = self._min_row_height + 6 if r == 0 else self._min_row_height
                if self.rowHeight(r) != target_h:
                    self.setRowHeight(r, target_h)

    def populate(self, dates: list[str], features: list[str], rows: list[list[str]]):
        self.clear()
        self.setRowCount(len(dates))
        self.setColumnCount(1 + len(features))

        headers = ["Date:"] + [f"{feat}\n[Δ%]" for feat in features]
        self.setHorizontalHeaderLabels(headers)

        header = self.horizontalHeader()
        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        header.setMinimumHeight(54 if self._min_row_height > 44 else 44)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        for col in range(1, 1 + len(features)):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)

        bold_font = QFont()
        bold_font.setBold(True)

        for row_idx, date_str in enumerate(dates):
            date_text = f"{date_str}\nBaseline" if row_idx == 0 else date_str
            date_item = QTableWidgetItem(date_text)
            date_item.setFont(bold_font)
            date_item.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )
            self.setItem(row_idx, 0, date_item)

            if row_idx < len(rows):
                for col_idx, cell_text in enumerate(rows[row_idx], start=1):
                    item = QTableWidgetItem(cell_text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(row_idx, col_idx, item)

        self._update_row_sizing()
    def __init__(self, font_size: int = 12, row_height: int = 40):
        super().__init__()
        self._row_height = row_height
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)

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

    def populate(self, dates: list[str], features: list[str], rows: list[list[str]]):
        self.clear()
        self.setRowCount(len(dates))
        self.setColumnCount(1 + len(features))

        headers = ["Date:"] + [f"{feat}\n[Δ%]" for feat in features]
        self.setHorizontalHeaderLabels(headers)

        header = self.horizontalHeader()
        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        header.setMinimumHeight(48 if self._row_height > 40 else 44)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        for col in range(1, 1 + len(features)):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)

        bold_font = QFont()
        bold_font.setBold(True)

        for row_idx, date_str in enumerate(dates):
            date_text = f"{date_str}\nBaseline" if row_idx == 0 else date_str
            date_item = QTableWidgetItem(date_text)
            date_item.setFont(bold_font)
            date_item.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )
            self.setItem(row_idx, 0, date_item)

            if row_idx < len(rows):
                for col_idx, cell_text in enumerate(rows[row_idx], start=1):
                    item = QTableWidgetItem(cell_text)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(row_idx, col_idx, item)

            self.setRowHeight(
                row_idx, self._row_height + 8 if row_idx == 0 else self._row_height
            )

        self._adjust_height_to_contents()

    def _adjust_height_to_contents(self):
        header_h = max(
            self.horizontalHeader().height(),
            self.horizontalHeader().sizeHint().height(),
            self.horizontalHeader().minimumHeight(),
        )
        rows_h = sum(self.rowHeight(r) for r in range(self.rowCount()))
        frame_h = self.frameWidth() * 2 + 2
        self.setMaximumHeight(header_h + rows_h + frame_h)  
