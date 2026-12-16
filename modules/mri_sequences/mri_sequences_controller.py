from bibli import *

class MRISequenceController(QObject):
    sequence_changed = pyqtSignal(str)

    def __init__(self, view, model):
        super().__init__()
        self.view = view
        self.model = model

        self.view.set_selected_sequence(self.model.get_current_sequence())
        self.view.sequence_selected.connect(self.select_sequence)

    def get_current_sequence(self) -> str:
        return self.model.get_current_sequence()

    def select_sequence(self, sequence: str):
        if self.model.set_sequence(sequence):
            current = self.model.get_current_sequence()
            self.view.set_selected_sequence(current)         
            self.sequence_changed.emit(current)
