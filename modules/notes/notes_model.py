class NotesModel:
    def __init__(self, db_handler):
        self.db_handler = db_handler
        self.current_patient_id = None
        self.editing_note_id = None

    def set_patient(self, patient_id):
        self.current_patient_id = patient_id
        self.editing_note_id = None

    def has_patient(self) -> bool:
        return self.current_patient_id is not None

    def validate_signature(self, signature):
        cleaned = signature.strip()
        if not cleaned:
            return (
                False,
                "Missing signature",
                "Please enter a signature before continuing.",
            )

        if not self.db_handler.signature_exists(cleaned):
            return (
                False,
                "Invalid signature",
                "The entered signature does not exist in the database.",
            )

        return True, None, None

    def get_notes(self):
        if self.current_patient_id is None:
            return []
        
        rows = self.db_handler.get_all_notes(self.current_patient_id)
        return [(row["NoteID"], row["Note"], row["CreatedAt"]) for row in rows]

    def start_editing(self, note_id):
        if self.current_patient_id is None:
            return None

        notes = self.db_handler.get_patient_notes(self.current_patient_id)
        current_text = next(
            (n["Note"] for n in notes if n["NoteID"] == note_id),
            None,
        )
        if current_text is None:
            return None

        self.editing_note_id = note_id
        return current_text

    def save_note(self, content, signature):
        cleaned_content = content.strip()
        if self.current_patient_id is None or not cleaned_content:
            return False
    
    
        if self.editing_note_id is not None:
            self.db_handler.update_note(self.editing_note_id,
            cleaned_content,
            signature.strip(),
            )
            self.editing_note_id = None
        else:
            self.db_handler.add_note(
                self.current_patient_id,
                cleaned_content,
                signature.strip()
            )
            
        return True
    
    def delete_note(self, note_id):
        self.db_handler.delete_note(note_id)
        was_editing = self.editing_note_id == note_id
        if was_editing:
            self.editing_note_id = None
        return was_editing