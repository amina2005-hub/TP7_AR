from typing import Dict, Callable
from models import Response

class RPCRouter:
    """Routeur pour les méthodes RPC"""
    
    def __init__(self):
        self.methods: Dict[str, Callable] = {}
        
    def register_method(self, name: str, method: Callable):
        """Enregistre une méthode RPC"""
        self.methods[name] = method
        
    def route(self, request_data: Dict) -> Response:
        """Route une requête vers la méthode appropriée"""
        method_name = request_data.get("method")
        
        if not method_name:
            return Response(False, error="Méthode non spécifiée")
        
        if method_name not in self.methods:
            return Response(False, error=f"Méthode '{method_name}' non trouvée")
        
        try:
            method = self.methods[method_name]
            params = request_data.get("params", [])
            return method(params)
        except Exception as e:
            return Response(False, error=f"Erreur d'exécution: {str(e)}")