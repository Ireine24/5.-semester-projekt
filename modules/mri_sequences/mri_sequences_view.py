from bibli import *

from modules.utility.config import DEFAULT_MRI_SEQUENCE, MRI_SEQUENCES

#Allows the user to switch between SSFSE and FIESTA sequences
class MRISequencePanel(QFrame):

    # Signal to notify when a sequence is selected
    sequence_selected = pyqtSignal(str)

    def __init__(self,
        sequences: tuple[str, ...] = MRI_SEQUENCES,
        default_sequence: str = DEFAULT_MRI_SEQUENCE,):
        super().__init__()

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Panel title
        title = QLabel("MRI sequence")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #000000;
            text-align: center;
        """)
        layout.addWidget(title)

        # Create a button group so only one sequence can be selected at a time and adds them to the group
        self.sequence_group = QButtonGroup(self)
        self.sequence_group.setExclusive(True)
        self.sequence_buttons: dict[str, QPushButton] = {}
        
        for sequence in sequences:
            btn = QPushButton(sequence)
            btn.setCheckable(True)
            btn.setFixedSize(200, 30)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1d1a7a;
                    color: white;
                    border: 1px solid gray;
                    font-size: 18px;
                    font-weight: bold;
                    text-align: center;
                }
                QPushButton:checked {
                    background-color: white;
                    color: black;
                }
            """)
            btn.clicked.connect(
                lambda checked=False, seq=sequence: self.sequence_selected.emit(seq)
            )
            self.sequence_group.addButton(btn)
            self.sequence_buttons[sequence] = btn
            layout.addWidget(btn)

        self.set_selected_sequence(default_sequence)
        self.setLayout(layout)
    
    def set_selected_sequence(self, sequence: str):
        button = self.sequence_buttons.get(sequence)
        if button is not None:
            button.setChecked(True)