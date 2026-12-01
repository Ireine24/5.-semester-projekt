from bibli import *
import traceback

class NotesController:
    def __init__(self, model, note_panel, previous_notepanel): #Initializes the new object (self) and receives the model and view components as parameters.
        self.model = model #Instance attribute for model so all methods (handle_save_note and load_notes) in the class can access it
        self.note_panel = note_panel #Instance attribute for note_panel from main view so all methods (handle_save_note) in the class can access it
        self.previous_notepanel = previous_notepanel #Instance attribute for previous_notepanel from main view so all methods (handle_save_note and load_notes) in the class can access it
        self.current_patient_id = None

        # connects the buttons, with the method save_notes
        # gets attribute note_panel and save_button, and the oject clicked and connects it to the method save_note
        self.note_panel.save_button.clicked.connect(self.save_note)

        # collect excisting notes and previous notes when program starts
        self.load_notes()
        self.note_panel.delete_button.clicked.connect(self.handle_delete_note)

    def set_patient(self, patient_id):
        try:
            print("Modtog fra signal:", type(patient_id), patient_id)
            self.current_patient_id = patient_id
            self.note_panel.clear_note_input()
            self.load_notes()
        except Exception:
            traceback.print_exc()

    def save_note(self):
        print("ID:", self.current_patient_id, "| Tekst:", repr(self.note_panel.get_note_text()))
        if self.current_patient_id is None:
            return
        
        text = self.note_panel.get_note_text() # Get the entered note text from the note panel
        if not text: #stop if the text is empty so blank notes are not saved
            return

        self.model.add_note(self.current_patient_id, text)
        self.note_panel.clear_note_input()
        self.load_notes()  # Opdate previous notes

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