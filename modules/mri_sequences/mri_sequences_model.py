from modules.utility.config import DEFAULT_MRI_SEQUENCE, MRI_SEQUENCES

class MRISequenceModel:
    def __init__(
        self,
        available_sequences: tuple[str, ...] = MRI_SEQUENCES,
        default_sequence: str = DEFAULT_MRI_SEQUENCE,
    ):
        self.available_sequences = available_sequences
        self.current_sequence = default_sequence
        
    def get_available_sequences(self) -> tuple[str, ...]:
        return self.available_sequences
    
    def get_current_sequence(self) -> str:
        return self.current_sequence

    def set_sequence(self, sequence: str) -> bool:
        cleaned = sequence.strip().upper()
        if cleaned not in self.available_sequences:
            raise ValueError(f"Unsupported MRI sequence: {sequence}")

        if cleaned == self.current_sequence:
            return False

        self.current_sequence = cleaned
        return True