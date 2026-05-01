from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime

class NoteType(Enum):
    TP = "TP"
    DEVOIR = "Devoir"
    EXAMEN = "Examen"

class ErrorType(Enum):
    INVALID_DATA_TYPE = "Type de données invalide"
    INVALID_NOTE = "Note invalide (doit être entre 0 et 20)"
    INVALID_MODULE = "Module invalide"
    MISSING_FIELDS = "Champs manquants"
    INVALID_FORMAT = "Format de requête invalide"
    INVALID_NOTE_TYPE = "Type de note invalide (TP, Devoir, Examen)"

@dataclass
class Note:
    module: str
    valeur: float
    type_note: NoteType
    coefficient: float = 1.0
    
    def validate(self):
        if not isinstance(self.valeur, (int, float)):
            raise ValueError(ErrorType.INVALID_NOTE.value)
        if not 0 <= self.valeur <= 20:
            raise ValueError(ErrorType.INVALID_NOTE.value)
        if not isinstance(self.module, str) or not self.module:
            raise ValueError(ErrorType.INVALID_MODULE.value)
        if not isinstance(self.coefficient, (int, float)) or self.coefficient <= 0:
            raise ValueError("Coefficient invalide")
        if self.type_note not in [NoteType.TP, NoteType.DEVOIR, NoteType.EXAMEN]:
            raise ValueError(ErrorType.INVALID_NOTE_TYPE.value)

@dataclass
class ClientRequest:
    client_id: str
    notes: List[Note]
    timestamp: int
    
    def validate(self):
        if not isinstance(self.client_id, str) or not self.client_id:
            raise ValueError(ErrorType.MISSING_FIELDS.value)
        if not isinstance(self.notes, list):
            raise ValueError(ErrorType.INVALID_DATA_TYPE.value)
        if not self.notes:
            raise ValueError("Aucune note fournie")
        for note in self.notes:
            note.validate()

@dataclass
class Response:
    success: bool
    data: Any = None
    error: str = None
    moyenne: float = None