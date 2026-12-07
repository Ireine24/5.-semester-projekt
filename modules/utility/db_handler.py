from bibli import *

from modules.utility.config import DB_PATH


class DBHandler:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    # ------------------------------------------------------------------
    # Patient, Examinations & Radiomics
    # ------------------------------------------------------------------
    def get_all_data(self, patient_id: int) -> dict | None:
        patient = self.get_patient(patient_id)
        if patient is None:
            return None

        return {
            "Patient": patient,
            "Examinations": self.get_examinations(patient_id),
            "Patient Notes": self.get_patient_notes(patient_id),
            "Radiomics": self.get_radiomics(patient_id),
        }

    def get_patient(self, patient_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT PatientID, Gender FROM Patient WHERE PatientID = ?",
                (patient_id,),
            )
            return cursor.fetchone()

    def get_examinations(self, patient_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT ExaminationID, PatientID, Date, AgeAtFollowUp, CambridgeScore
                FROM Examination
                WHERE PatientID = ?
                """,
                (patient_id,),
            )
            return cursor.fetchall()

    def get_radiomics(self, patient_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT RadiomicsData.FeatureName,
                       RadiomicsData.ExaminationID,
                       RadiomicsData.FeatureValue,
                       RadiomicsData.SequenceType,
                       RadiomicFeature.CategoryName
                FROM RadiomicsData
                INNER JOIN Examination
                    ON RadiomicsData.ExaminationID = Examination.ExaminationID
                INNER JOIN RadiomicFeature
                    ON RadiomicsData.FeatureName = RadiomicFeature.FeatureName
                WHERE PatientID = ?
                """,
                (patient_id,),
            )
            return cursor.fetchall()

    def get_feature_groups(self) -> dict[str, list[str]]:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT CategoryName, FeatureName
                FROM RadiomicFeature
                ORDER BY CategoryName, FeatureName
                """
            )
            rows = cursor.fetchall()

        groups: dict[str, list[str]] = {}
        for row in rows:
            groups.setdefault(row["CategoryName"], []).append(row["FeatureName"])
        return groups

    # ------------------------------------------------------------------
    # Patient Notes & Physician Signature
    # ------------------------------------------------------------------
    def get_patient_notes(self, patient_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT NoteID, PatientID, Note, CreatedAt, Signature
                FROM PatientNote
                WHERE PatientID = ?
                """,
                (patient_id,),
            )
            return cursor.fetchall()

    def get_all_notes(self, patient_id: int):
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT NoteID, Note, Signature, CreatedAt
                FROM PatientNote
                WHERE PatientID = ?
                ORDER BY CreatedAt DESC, NoteID DESC
                """,
                (patient_id,),
            )
            return cursor.fetchall()

    def add_note(self, patient_id: int, content: str, signature: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO PatientNote (PatientID, Note, Signature, CreatedAt)
                VALUES (?, ?, ?, ?)
                """,
                (patient_id, content, signature, timestamp),
            )
            conn.commit()

    def update_note(self, note_id: int, content: str, signature: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " - Updated"
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE PatientNote
                SET Note = ?, Signature = ?, CreatedAt = ?
                WHERE NoteID = ?
                """,
                (content, signature, timestamp, note_id),
            )
            conn.commit()

    def delete_note(self, note_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM PatientNote WHERE NoteID = ?", (note_id,))
            conn.commit()

    def signature_exists(self, signature: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM Physician WHERE Signature = ?",
                (signature,),
            )
            return cursor.fetchone() is not None