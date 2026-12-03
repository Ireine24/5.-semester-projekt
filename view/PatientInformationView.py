from bibli import *
#from profiling.tracing import label

class PatientInformationView(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 15, 25, 15)
        layout.setSpacing(12)

        # title
        title = QLabel("Patient Information")
        title.setStyleSheet("""
                    font-size: 16px;
                    font-weight: bold;
                    color: #333333;
                """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Horizontal line
       

        # Patient information labels that cannot be changed
        id_label = QLabel("ID:")
        age_label = QLabel("Age:")
        gender_label = QLabel("Gender:")
        examinations_label = QLabel("Examinations:")

        # Changeable patient information labels that will be updated when a patient is selected
        self.patient_id = QLabel("-")
        self.age = QLabel("-")
        self.gender = QLabel("-")
        self.examinations = QLabel("-")
        
        # Styling for the labels
        for label in [id_label, age_label, gender_label, examinations_label]:
            label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #333333;
            """)

        for value in [self.patient_id, self.age, self.gender, self.examinations]:
             value.setAlignment(Qt.AlignmentFlag.AlignLeft)
             value.setStyleSheet("""
                font-size: 14px;
                font-weight: normal;
                color: #333333;
            """)

        # Layout for patient information
        information_layout = QGridLayout()
        information_layout.setContentsMargins(0, 0, 0, 0)
        information_layout.setVerticalSpacing(8)
        information_layout.setHorizontalSpacing(15)
        information_layout.setColumnMinimumWidth(0, 110)
        #information_layout.setColumnStretch(1, 1) - saved if needed for future use to instead make patient information start from the left side of the widget instead of centered

        information_layout.addWidget(id_label, 0, 0)
        information_layout.addWidget(self.patient_id, 0, 1)

        information_layout.addWidget(age_label, 1, 0)
        information_layout.addWidget(self.age, 1, 1)

        information_layout.addWidget(gender_label, 2, 0)
        information_layout.addWidget(self.gender, 2, 1)

        information_layout.addWidget(examinations_label, 3, 0)
        information_layout.addWidget(self.examinations, 3, 1)

        # Main layout     
        layout.addWidget(title)
        layout.addLayout(information_layout)
        layout.setAlignment(information_layout, Qt.AlignmentFlag.AlignHCenter)
        self.setLayout(layout)

    def updatePatientInformation(self, PatientID, age, gender, examinations):
        
        # Update patient information labels
        self.patient_id.setText(f"{PatientID}")
        self.age.setText(f"{age} years")
        self.gender.setText(f"{gender}".capitalize())
        self.examinations.setText(f"{examinations}")



#-----------------------------------------------------------------------------------------------------------------------------------------

#-----------------------------------------------------------------------------------------------------------------------------------------
class PreviousNote(QFrame):
    edit_note_requested = pyqtSignal(int, str)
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
            self.title = QLabel("Previous notes (0)")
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
            self.notes_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.notes_list.setTextElideMode(Qt.TextElideMode.ElideNone)
            self.notes_list.setResizeMode(QListWidget.ResizeMode.Adjust)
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
        self.title.setText(f"Previous notes ({len(notes)})")
        self.notes_list.clear()
        for note_id, content, created_at in notes:
            item = QListWidgetItem(f"({created_at}, SIGNATURE)\n {content}")
            item.setData(Qt.ItemDataRole.UserRole, note_id)  # Store the database ID invisibly on the list item
            self.notes_list.addItem(item)
            

    def get_selected_note_id(self):
        # Return the database ID of the currently selected note, or None if nothing is selected
        selected_item = self.notes_list.currentItem()
        if selected_item is None:
            return None
        return selected_item.data(Qt.ItemDataRole.UserRole)


#-----------------------------------------------------------------------------------------------------------------------------------------
#handles note input field in app. Handles clearing text after save, and expansion of input field
#handles buttons under note input field: save, edit and delete buttons
#-----------------------------------------------------------------------------------------------------------------------------------------
class Note(QFrame):
    def __init__(self):
        super().__init__()

        self.setFrameShape(QFrame.Shape.StyledPanel)
    
        main_layout = QVBoxLayout()

        # -----------------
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

        # -----------------------------------------------------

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

        self.save_button = QPushButton("Save")
        self.edit_button = QPushButton("Edit")

        self.delete_button = QPushButton("Delete")

        buttons = [
            self.save_button,
            self.edit_button,
            self.delete_button
        ]

        for btn in buttons:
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


        button_layout = QHBoxLayout()

        button_layout.setContentsMargins(0, 0, 0, 0)

        for button in buttons:
            button_layout.addWidget(button, 1)

        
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

    def set_note_text(self, text: str):
        self.note_input.setPlainText(text)

    def get_signature(self) -> str:
        return self.signature.toPlainText().strip()

   # Erstat evt. delete_button med det præcise navn på din knap i previous_notepanel
