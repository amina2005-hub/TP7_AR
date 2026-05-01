import json
from typing import Dict, Any
from models import ErrorType, Response

class RPCProtocol:
    @staticmethod
    def encode_request(request: Dict[str, Any]) -> str:
        """Encode une requête RPC en JSON"""
        try:
            return json.dumps(request, ensure_ascii=False) + "\n"
        except Exception as e:
            return json.dumps({
                "error": f"Erreur d'encodage: {str(e)}"
            }) + "\n"
    
    @staticmethod
    def decode_request(data: str) -> Dict[str, Any]:
        """Décode une requête RPC depuis JSON"""
        try:
            return json.loads(data.strip())
        except json.JSONDecodeError as e:
            return {"error": f"{ErrorType.INVALID_FORMAT.value}: {str(e)}"}
    
    @staticmethod
    def encode_response(response: Response) -> str:
        """Encode une réponse RPC en JSON"""
        try:
            return json.dumps({
                "success": response.success,
                "data": response.data,
                "error": response.error,
                "moyenne": response.moyenne
            }, ensure_ascii=False) + "\n"
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": f"Erreur d'encodage de réponse: {str(e)}"
            }) + "\n"
    
    @staticmethod
    def create_request(client_id: str, notes_data: list) -> Dict[str, Any]:
        """Crée une requête RPC à partir des données client"""
        return {
            "method": "calculate_average",
            "client_id": client_id,
            "params": notes_data,
            "timestamp": None
        }