from bibli import *

from controller.NotesController import NotesController


class MainController(QWidget):

     def __init__(self, view, model):
        super().__init__() 
        self.view = view
        self.model = model

        # save notecontroller as attribute self-attribut
        self.notes_controller = NotesController(
            model=self.model,  # Ret til self.model, hvis du har kaldt den det øverst i MainController
            note_panel=self.view.note_panel,
            previous_notepanel=self.view.previous_notepanel
        )

