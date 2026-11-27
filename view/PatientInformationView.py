from bibli import *



class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # title
        title = QLabel("            Patient Information")
        title.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)

        # Patient data
        patient_id = QLabel("      ID: xxxxx")
        patient_id.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #333333;
        """)
        
        age = QLabel("      Age: xxxxxxxxxxxxx")
        age.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        gender = QLabel("      Gender: xxxxxxxxxxxx")
        gender.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)
        
        examinations = QLabel("      Examinations: xxxxxxx")
        examinations.setStyleSheet("""
                    font-size: 14px;
                    font-weight: bold;
                    color: #333333;
                """)

      
        layout.addWidget(title)
        layout.addWidget(patient_id)
        layout.addWidget(age)
        layout.addWidget(gender)
        layout.addWidget(examinations)
        layout.addSpacing(20)


        self.setLayout(layout)

        # Fast bredde som i mockuppet
        self.setFixedWidth(250)
        self.setFixedHeight(150)


class PreviousNote(QFrame):
    def __init__(self):
            super().__init__()
    
            self.setup_ui()
    
    def setup_ui(self):
            layout = QVBoxLayout()
    
            # title
            self.title = QLabel("Previous notes (0)")
            self.title.setStyleSheet("""
                        font-size: 14px;
                        font-weight: bold;
                        color: #333333;
                        text-align: center;
                        padding-bottom: 4px;
                        border-bottom: 1px solid #cccccc;
                    """)    
            
            layout.addWidget(self.title)
            layout.addSpacing(1)
            layout.addStretch()   # pushes widgets down
            self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.setLayout(layout)
            self.setFixedWidth(250)
            layout.addStretch() 

            self.notes_list = QListWidget()
            self.notes_list.setFixedWidth(220) 
            self.notes_list.setWordWrap(True)
            layout.addWidget(self.notes_list, 1)


            self.notes_list.setWordWrap(True)  # Wrap long text onto multiple lines instead of overflowing horizontally
            self.notes_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)  # Disable horizontal scrolling so text wraps at the box edge
            self.notes_list.setTextElideMode(Qt.TextElideMode.ElideNone)  # Prevent Qt from truncating text with "..."
            self.notes_list.setResizeMode(QListWidget.ResizeMode.Adjust)  # Recalculate item heights automatically if the list width changes

    def set_notes(self, notes: list):
        self.title.setText(f"Previous notes ({len(notes)})")
        self.notes_list.clear()
        for note_id, content, created_at in notes:
            item = QListWidgetItem(f"[{created_at}] {content}")
            item.setData(Qt.ItemDataRole.UserRole, note_id)  # Store the database ID invisibly on the list item
            self.notes_list.addItem(item)

    def get_selected_note_id(self):
        # Return the database ID of the currently selected note, or None if nothing is selected
        selected_item = self.notes_list.currentItem()
        if selected_item is None:
            return None
        return selected_item.data(Qt.ItemDataRole.UserRole)

class Note(QFrame):
    def __init__(self):
        super().__init__()

        self.setFrameShape(QFrame.Shape.StyledPanel)
    
        main_layout = QVBoxLayout()

        # ---------------------------------------------------------------------------------------------------------------------
        # add note buttom of left section
        self.note_input = QTextEdit()

        self.note_input.setStyleSheet("""
            QTextEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)
        
        self.note_input.setPlaceholderText("Add note")

        # ---------------------------------------------------------------------------------------------------------------------
        #Expand button code

        self.is_expanded = False  # Track whether the note input field is currently expanded

        self.expand_button = QPushButton("⤢")
        self.expand_button.setFixedSize(26, 26)
        self.expand_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.expand_button.setToolTip("Expand note")
        self.expand_button.setStyleSheet("""
            QPushButton {
                background-color: white;
                border: 1.5px solid #1a1a2e;
                margin: 4px;
                font-size: 13px;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)

        self.note_input.setFixedHeight(130) #height when button noteinput not expandet
        note_container = QGridLayout()
        note_container.setContentsMargins(0, 0, 0, 0)
        note_container.addWidget(self.note_input, 0, 0) # Place the note input in note_container
        note_container.addWidget(
            self.expand_button,
            0,
            0,
            alignment=Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
        )

        self.expand_button.clicked.connect(self.toggle_expand)  # Connect expand button click to toggle_expand

        # --------------------------------------------------------------------------

        # add note buttom of left section
        self.signature = QTextEdit()
        
        self.signature.setStyleSheet("""
            QTextEdit {
            border: 1px solid gray;
            background-color: white;
            color: black;
            }
        """)

        self.signature.setPlaceholderText("Add signature")

        self.cancel_button = QPushButton("cancel")
        self.save_button = QPushButton("save note")
        self.submit_button = QPushButton("submit")
        self.delete_button = QPushButton("Delete")

        buttons = [
            self.save_button,
            self.cancel_button,
            self.submit_button,
            self.delete_button
        ]

        
     
        for btn in buttons:
            btn.setFixedSize(50, 30)
 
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


        button_layout = QHBoxLayout()

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.delete_button)

        
        self.signature.setFixedHeight(30)

        main_layout.addStretch()  # pushes all widgets to the buttom of the main layout in note class
        main_layout.addWidget(self.signature)
        main_layout.addLayout(note_container)
        main_layout.addLayout(button_layout)  # under the buttons

        self.setLayout(main_layout)







        

    def get_note_text(self) -> str:
        return self.note_input.toPlainText().strip() # Return the entered note text without whitespace

    def clear_note_input(self):
        self.note_input.clear() # Clear all text from the add note box

        #kode til udvidelse af input note widget

    def toggle_expand(self):
        self.is_expanded = not self.is_expanded  # Flip the current expanded state

        if self.is_expanded:
            self.note_input.setFixedHeight(250)  # Expand the note field vertically
            self.expand_button.setText("⤡")
            self.expand_button.setToolTip("Collapse note")
        else:
            self.note_input.setFixedHeight(80)   # Restore the default height
            self.expand_button.setText("⤢")
            self.expand_button.setToolTip("Expand note")