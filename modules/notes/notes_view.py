from bibli import *

from modules.utility.widgets import show_message_box


class PreviousNote(QFrame):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 9, 0, 9)
        layout.setSpacing(0)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFixedHeight(1)
        separator.setStyleSheet(
            "background-color: #cccccc; border: none;"
        )
        layout.addWidget(separator)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(10, 0, 10, 0)
    
        # title
        self.title = QLabel("Notes (0)")
        self.title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
            padding-top: 12px;
        """)    
            
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.title)
        content_layout.addSpacing(1)

        self.notes_list = QListWidget()
        self.notes_list.setWordWrap(True)
        self.notes_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.notes_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.notes_list.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.notes_list.setSpacing(4)
        self.notes_list.setStyleSheet("""
            QListWidget {
                border: none;
                padding: 0px;
            }
            QListWidget::item {
                padding: 2px 9px;
            }
        """)
        content_layout.addWidget(self.notes_list, 1)
        layout.addWidget(content, 1)
        self.setLayout(layout)

    def set_notes(self, notes: list):
        self.title.setText(f"Notes ({len(notes)})")
        self.notes_list.clear()
        for note_id, content, created_at in notes:
            display_content = re.sub(r"(?<=\w)(?=\w)", "\u00ad", content)
            item = QListWidgetItem(f"({created_at})\n {display_content}")
            item.setData(Qt.ItemDataRole.UserRole, note_id)  # Store the database ID invisibly on the list item
            self.notes_list.addItem(item)
    def get_selected_note_id(self):
        # Return the database ID of the currently selected note, or None if nothing is selected
        selected_item = self.notes_list.currentItem()
        if selected_item is None:
            return None
        return selected_item.data(Qt.ItemDataRole.UserRole)
    
class NoteTextEdit(QTextEdit):
    SCROLLBAR_BOTTOM_MARGIN = 34

    def __init__(self):
        super().__init__()
        self.setViewportMargins(0, 0, 0, 34
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.verticalScrollBar().setFixedHeight(
            max(1, self.contentsRect().height() - self.SCROLLBAR_BOTTOM_MARGIN)
        )


class Note(QFrame):
    save_requested = pyqtSignal()
    edit_requested = pyqtSignal()
    delete_requested = pyqtSignal()
    expand_toggled = pyqtSignal(bool)

    DEFAULT_INPUT_HEIGHT = 130
    
    def __init__(self):
        super().__init__()

        self.setFrameShape(QFrame.Shape.StyledPanel)
    
        main_layout = QVBoxLayout()

        # -----------------
        # add note buttom of left section
        self.note_input = NoteTextEdit()
        self._note_input_maximum_height = self.note_input.maximumHeight()

        self.note_input.setStyleSheet("""
            QTextEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)

        self.note_input.textChanged.connect(
            lambda: print("Text in notepanel:", self.note_input.toPlainText())
        )

        self.note_input.setPlaceholderText("Add note")
        self.note_input.setFixedHeight(self.DEFAULT_INPUT_HEIGHT)   

        # ------------------------------------------
        #Expand button code

        self.is_expanded = False  # Track whether the note input field is currently expanded

        self.expand_button = QPushButton("⤢")
        self.expand_button.setFixedSize(28, 28)
        self.expand_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.expand_button.setToolTip("Expand note")
        self.expand_button.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                border: 1px solid gray;
                margin: 6px;
                font-size: 12px;
                font-weight: bold;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)
        self.expand_button.clicked.connect(self.toggle_expand)

        note_container = QGridLayout()
        note_container.setContentsMargins(0, 0, 0, 0)
        note_container.addWidget(self.note_input, 0, 0)
        note_container.addWidget(
            self.expand_button,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
        )

        

        # -----------------------------------------------------

        # add note buttom of left section
        self.signature = QLineEdit()        
        
        self.signature.setStyleSheet("""
            QLineEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)

        self.signature.setPlaceholderText("Add signature")
        self.signature.setFixedHeight(self.signature.sizeHint().height())


        self.save_button = QPushButton("Save")
        self.edit_button = QPushButton("Edit")
        self.delete_button = QPushButton("Delete")

        self.save_button.clicked.connect(self.save_requested.emit)
        self.edit_button.clicked.connect(self.edit_requested.emit)
        self.delete_button.clicked.connect(self.delete_requested.emit)

        self.save_button.clicked.connect(lambda: print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] M3.3: Save klikket – signatur: '{self.get_signature()}', note: '{self.get_note_text()}'"))
        
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 0, 0, 0)

        for btn in (self.save_button, self.edit_button, self.delete_button):
            btn.setFixedHeight(30)
            btn.setSizePolicy(
                QSizePolicy.Policy.Ignored,
                QSizePolicy.Policy.Fixed,
            )
 
            btn.setStyleSheet("""
                QPushButton {
                    border: 1px solid gray;
                    background-color: white;
                    font-size: 10px;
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
            button_layout.addWidget(btn, 1)

        self.top_spacer = QWidget()
        self.top_spacer.setSizePolicy(
            QSizePolicy.Policy.Minimum,
            QSizePolicy.Policy.Expanding,
        )
        main_layout.addWidget(self.top_spacer)
        main_layout.addWidget(self.signature)
        main_layout.addLayout(note_container)
        main_layout.addLayout(button_layout)  # under the buttons
        self.setLayout(main_layout)

        
    def get_note_text(self) -> str:
        return self.note_input.toPlainText().strip() # Return the entered note text without whitespace
    
    def clear_note_input(self):
        self.note_input.clear() # Clear all text from the add note box

        #kode til udvidelse af input note widget
        
    def set_save_button_text(self, text: str):
        self.save_button.setText(text)

    def toggle_expand(self):
        self.is_expanded = not self.is_expanded  # Flip the current expanded state

        if self.is_expanded:
            self.note_input.setMaximumHeight(self._note_input_maximum_height)
            self.note_input.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Expanding,
            )
            self.top_spacer.hide()
            self.expand_button.setText("⤡")
            self.expand_button.setToolTip("Collapse note")
        else:
            self.note_input.setFixedHeight(self.DEFAULT_INPUT_HEIGHT)
            self.note_input.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )
            self.top_spacer.show()
            self.expand_button.setText("⤢")
            self.expand_button.setToolTip("Expand note")
        self.expand_toggled.emit(self.is_expanded)

    def set_note_text(self, text: str):
        self.note_input.setPlainText(text)

    def get_signature(self) -> str:
        return self.signature.text().strip()
    
    def show_warning(self, title: str, message: str):
        show_message_box(
            self,
            QMessageBox.Icon.Warning,
            title,
            message,
        )
    
    def show_no_patient_message(self):
        show_message_box(
            self,
            QMessageBox.Icon.Information,
            "No Patient Selected",
            "Please select a patient first.",
        )

    
    
    
    