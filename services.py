from typing import List, Dict, Tuple
from models import ClientRequest, Note, Response, ErrorType, NoteType
import time

class NoteService:
    @staticmethod
    def calculate_average(notes: List[Note]) -> float:
        """Calcule la moyenne pondérée avec types de notes"""
        if not notes:
            return 0.0
        
        # Coefficients supplémentaires selon le type de note
        type_coefficients = {
            NoteType.TP: 1.0,
            NoteType.DEVOIR: 1.5,
            NoteType.EXAMEN: 2.0
        }
        
        total_pondere = 0
        total_coefficients = 0
        
        for note in notes:
            type_coef = type_coefficients.get(note.type_note, 1.0)
            poids_total = note.coefficient * type_coef
            
            total_pondere += note.valeur * poids_total
            total_coefficients += poids_total
        
        if total_coefficients == 0:
            return 0.0
        
        return round(total_pondere / total_coefficients, 2)
    
    @staticmethod
    def validate_and_create_request(request_data: Dict) -> Tuple[ClientRequest, Response]:
        """Valide les données et crée une requête client"""
        try:
            # Vérification des champs obligatoires
            if "client_id" not in request_data:
                return None, Response(False, error=ErrorType.MISSING_FIELDS.value)
            
            if "params" not in request_data:
                return None, Response(False, error=ErrorType.MISSING_FIELDS.value)
            
            client_id = request_data["client_id"]
            params = request_data["params"]
            
            # Validation du type de données
            if not isinstance(params, list):
                return None, Response(False, error=ErrorType.INVALID_DATA_TYPE.value)
            
            if len(params) == 0:
                return None, Response(False, error="Aucune note fournie")
            
            # Conversion des notes
            notes = []
            valid_types = {
                "TP": NoteType.TP,
                "Devoir": NoteType.DEVOIR,
                "Examen": NoteType.EXAMEN
            }
            
            for i, note_data in enumerate(params):
                try:
                    # Validation des champs
                    if not all(k in note_data for k in ["module", "valeur"]):
                        return None, Response(False, error=f"Note {i+1}: {ErrorType.MISSING_FIELDS.value}")
                    
                    # Validation du module
                    if not isinstance(note_data["module"], str) or not note_data["module"]:
                        return None, Response(False, error=f"Note {i+1}: {ErrorType.INVALID_MODULE.value}")
                    
                    # Validation de la note
                    if not isinstance(note_data["valeur"], (int, float)):
                        return None, Response(False, error=f"Note {i+1}: {ErrorType.INVALID_NOTE.value}")
                    
                    if not 0 <= note_data["valeur"] <= 20:
                        return None, Response(False, error=f"Note {i+1}: {ErrorType.INVALID_NOTE.value}")
                    
                    # Gestion du type de note
                    type_note_str = note_data.get("type_note", "Devoir")
                    if type_note_str not in valid_types:
                        return None, Response(False, error=f"Note {i+1}: {ErrorType.INVALID_NOTE_TYPE.value}")
                    
                    type_note = valid_types[type_note_str]
                    
                    # Validation du coefficient
                    coefficient = float(note_data.get("coefficient", 1.0))
                    if coefficient <= 0:
                        return None, Response(False, error=f"Note {i+1}: Coefficient invalide")
                    
                    note = Note(
                        module=note_data["module"],
                        valeur=note_data["valeur"],
                        type_note=type_note,
                        coefficient=coefficient
                    )
                    notes.append(note)
                except (ValueError, KeyError) as e:
                    return None, Response(False, error=f"Note {i+1}: {str(e)}")
            
            # Création de la requête client
            client_request = ClientRequest(
                client_id=client_id,
                notes=notes,
                timestamp=int(time.time())
            )
            
            return client_request, Response(True, data=client_request)
            
        except Exception as e:
            return None, Response(False, error=f"Erreur de validation: {str(e)}")