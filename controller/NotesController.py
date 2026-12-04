from bibli import *

class NotesController:
    def __init__(self, model, note_panel, previous_notepanel): #Initializes the new object (self) and receives the model and view components as parameters.
        self.model = model #Instance attribute for model so all methods (handle_save_note and load_notes) in the class can access it
        self.note_panel = note_panel #Instance attribute for note_panel from main view so all methods (handle_save_note) in the class can access it
        self.previous_notepanel = previous_notepanel #Instance attribute for previous_notepanel from main view so all methods (handle_save_note and load_notes) in the class can access it
        self.current_patient_id = None

        # connects the buttons, with the method save_notes
        # gets attribute note_panel and save_button, and the oject clicked and connects it to the method save_note
        self.note_panel.save_button.clicked.connect(self.save_note)

        #edit note funktion
        self.note_panel.edit_button.clicked.connect(self.edit_note)

        #delete note button added to controller
        self.note_panel.delete_button.clicked.connect(self.delete_note)

        # collect excisting notes and previous notes when program starts
        self.load_notes()
        self.note_panel.delete_button.clicked.connect(self.handle_delete_note)


    def set_patient(self, patient_id):
        self.editing_note_id = None
        self.note_panel.save_button.setText("Save note")
        try:
            print("Modtog fra signal:", type(patient_id), patient_id)
            self.current_patient_id = patient_id
            self.note_panel.clear_note_input()
            self.load_notes()
        except Exception:
            traceback.print_exc()

    def save_note(self):
        if self.current_patient_id is None:
            return

        signature = self._get_valid_signature()
        if signature is None:
            return
    
        content = self.note_panel.get_note_text().strip()
        if not content:
            return

        if self.editing_note_id is not None:
            self.model.delete_note(self.editing_note_id)
            self.editing_note_id = None

        self.model.add_note(self.current_patient_id, content, signature)
        self.note_panel.clear_note_input()
        self.note_panel.save_button.setText("Save")
        self.load_notes()

    def load_notes(self):
        if self.current_patient_id is None:
            self.previous_notepanel.set_notes([]) 
            return
    
        notes = self.model.get_all_notes(self.current_patient_id) #gets the notes from model and saves them into the lokal variable notes 
        print("Hentede noter:", notes)
        self.previous_notepanel.set_notes(notes) #sets all notes into previous_notepanel (set_notes method, can be found in class PreviousNote)
        

    def handle_delete_note(self):
        note_id = self.previous_notepanel.get_selected_note_id()  # Get the ID of the selected note
        if note_id is None:
            return

        self.model.delete_note(note_id)  # Delete the note from the database through model
        self.load_notes()                # Refresh the list and update amount of notes 

    def edit_note(self):
        signature = self.note_panel.get_signature()
        if not signature:
            QMessageBox.warning(
                self.note_panel,
                "Missing signature",
                "Please enter a signature before continuing."
            )
            return None
        
        note_id = self.previous_notepanel.get_selected_note_id()
        if note_id is None or self.current_patient_id is None:
            return

        notes = self.model.getPatientNote(self.current_patient_id)
        current_text = next(
            (n["Note"] for n in notes if n["NoteID"] == note_id),
            None
        )
        if current_text is None:
            return

        self.editing_note_id = note_id
        self.note_panel.set_note_text(current_text)
        self.note_panel.save_button.setText("Update")


    def delete_note(self):
        signature = self.note_panel.get_signature()
        if not signature:
            QMessageBox.warning(
                self.note_panel,
                "Missing signature",
                "Please enter a signature before continuing."
            )
            return None

        note_id = self.previous_notepanel.get_selected_note_id()
        if note_id is None:
            return None

        if self.model.delete_note(note_id, signature):
            self.load_notes()

        note_id = self.previous_notepanel.get_selected_note_id()
        if note_id is None:
                     return
     
        self.model.delete_note(note_id)
        self.load_notes()   


    def _get_valid_signature(self):
        signature = self.note_panel.get_signature()
        if not signature:
            QMessageBox.warning(
                self.note_panel,
                "Missing signature",
                "Please enter a signature before continuing."
            )
            return None

        if not self.model.signature_exists(signature):
            QMessageBox.warning(
                self.note_panel,
                "Invalid signature",
                "The entered signature does not exist in the database."
            )
            return None

        return signature