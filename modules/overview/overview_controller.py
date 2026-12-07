from bibli import *

from modules.utility.config import DEFAULT_MRI_SEQUENCE

class OverviewController(QObject):
    category_selected = pyqtSignal(str)

    def __init__(self, view, model, initial_sequence: str = DEFAULT_MRI_SEQUENCE):
        super().__init__()
        self.view = view
        self.model = model

        self.model.set_sequence(initial_sequence)
        self.view.category_selected.connect(self.category_selected.emit)
        self.refresh()

    def set_patient_data(self, all_data: dict | None):
        self.model.set_patient_data(all_data)
        self.refresh()

    def set_sequence(self, sequence: str):
        self.model.set_sequence(sequence)
        self.refresh()

    def refresh(self):
        timeline = self.model.build_timeline()
        only_one_examination = self.model.is_single_examination()
        self.view.update_timeline(timeline, only_one_examination)