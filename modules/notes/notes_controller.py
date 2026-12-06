class NotesController:
    def __init__(self, note_view, previous_notes_view, model):
        self.note_view = note_view
        self.previous_notes_view = previous_notes_view
        self.model = model

        self.note_view.save_requested.connect(self.save_note)
        self.note_view.edit_requested.connect(self.edit_note)
        self.note_view.delete_requested.connect(self.delete_note)

        self.load_notes()

    def set_patient(self, patient_id: int | None):
        self.model.set_patient(patient_id)
        self.note_view.clear_note_input()
        self.note_view.set_save_button_text("Save")
        self.load_notes()

    def load_notes(self):
        notes = self.model.get_notes()
        self.previous_notes_view.set_notes(notes)

    def _get_valid_signature(self) -> str | None:
        signature = self.note_view.get_signature()
        is_valid, title, message = self.model.validate_signature(signature)
        if not is_valid:
            self.note_view.show_warning(title, message)
            return None
        return signature

    def save_note(self):
        if self.model.current_patient_id is None:
            self.note_view.show_no_patient_message()
            return

        signature = self._get_valid_signature()
        if signature is None:
            return

        content = self.note_view.get_note_text()
        if not content:
            return

        if self.model.save_note(content, signature):
            self.note_view.clear_note_input()
            self.note_view.set_save_button_text("Save")
            self.load_notes()

    def edit_note(self):
        if self.model.current_patient_id is None:
            return

        signature = self._get_valid_signature()
        if signature is None:
            return

        note_id = self.previous_notes_view.get_selected_note_id()
        if note_id is None:
            return

        current_text = self.model.start_editing(note_id)
        if current_text is None:
            return

        self.note_view.set_note_text(current_text)
        self.note_view.set_save_button_text("Update")

    def delete_note(self):
        if self.model.current_patient_id is None:
            return

        signature = self._get_valid_signature()
        if signature is None:
            return

        note_id = self.previous_notes_view.get_selected_note_id()
        if note_id is None:
            return

        was_editing = self.model.delete_note(note_id)
        if was_editing:
            self.note_view.clear_note_input()
            self.note_view.set_save_button_text("Save")

        self.load_notes()