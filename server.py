import socket
import threading
import json
from datetime import datetime
from collections import OrderedDict

from rpc_protocol import RPCProtocol
from services import NoteService
from models import Response
from persistence import PersistenceService  # NOUVEAU: Import du service

class RPCServer:
    def __init__(self, host='0.0.0.0', port=8888):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients_results = OrderedDict()
        self.lock = threading.Lock()
        self.note_service = NoteService()
        
        # NOUVEAU: Initialiser le service de persistance
        self.persistence = PersistenceService('resultats.json')
        
        # Afficher les statistiques au démarrage
        self.afficher_statistiques_demarrage()
    
    def afficher_statistiques_demarrage(self):
        """Affiche les statistiques au démarrage du serveur"""
        stats = self.persistence.obtenir_statistiques()
        if stats['total_clients'] > 0:
            print("\n" + "="*60)
            print("📊 STATISTIQUES DE LA SESSION PRÉCÉDENTE")
            print("="*60)
            print(f"👥 Clients traités: {stats['total_clients']}")
            print(f"📈 Moyenne générale: {stats['moyenne_generale']}/20")
            print(f"🏆 Meilleure moyenne: {stats['meilleure_moyenne']}/20")
            print(f"📉 Moins bonne: {stats['moins_bonne_moyenne']}/20")
            print(f"📚 Total notes: {stats['total_notes']}")
            print("="*60 + "\n")
    
    def start(self):
        """Démarre le serveur RPC"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        
        print("="*60)
        print("🚀 SERVEUR RPC DÉMARRÉ")
        print("="*60)
        print(f"📡 Adresse: {self.host}:{self.port}")
        print("💾 Persistance activée - résultats sauvegardés dans resultats.json")
        print("📊 Types de notes: TP, Devoir, Examen")
        print("="*60)
        print("📊 En attente des connexions clients...\n")
        
        try:
            while True:
                client_socket, client_address = self.server_socket.accept()
                print(f"\n📱 Nouveau client connecté: {client_address}")
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
        except KeyboardInterrupt:
            print("\n🛑 Arrêt du serveur...")
            self.shutdown()
        finally:
            self.server_socket.close()
    
    def shutdown(self):
        """Arrêt propre du serveur avec sauvegarde"""
        print("\n" + "="*60)
        print("🛑 ARRÊT DU SERVEUR")
        print("="*60)
        
        # Afficher les statistiques finales
        stats = self.persistence.obtenir_statistiques()
        print(f"📊 Résultats de cette session:")
        print(f"   👥 Clients traités: {len(self.clients_results)}")
        print(f"   💾 Total sauvegardés: {stats['total_clients']}")
        
        # Proposer l'export
        print("\n📄 Voulez-vous exporter les résultats?")
        print("1. Exporter en CSV")
        print("2. Non")
        
        choix = input("Votre choix (1-2): ")
        if choix == "1":
            self.persistence.exporter_csv()
        
        print("\n👋 Serveur arrêté. À bientôt!")
    
    def handle_client(self, client_socket, client_address):
        """Gère la communication avec un client"""
        try:
            data = client_socket.recv(4096).decode('utf-8')
            if not data:
                return
            
            # Décodage de la requête
            request_data = json.loads(data.strip())
            
            # Vérification de la méthode
            if request_data.get("method") != "calculate_average":
                response = Response(False, error="Méthode non supportée")
                client_socket.send(RPCProtocol.encode_response(response).encode('utf-8'))
                return
            
            # Validation et création de la requête
            client_request, validation_response = self.note_service.validate_and_create_request(request_data)
            
            if not validation_response.success:
                client_socket.send(RPCProtocol.encode_response(validation_response).encode('utf-8'))
                return
            
            # Calcul de la moyenne
            moyenne = self.note_service.calculate_average(client_request.notes)
            
            # NOUVEAU: Sauvegarder le résultat
            notes_pour_sauvegarde = [{
                "module": note.module,
                "valeur": note.valeur,
                "type_note": note.type_note.value,
                "coefficient": note.coefficient
            } for note in client_request.notes]
            
            self.persistence.sauvegarder_resultat(
                client_id=client_request.client_id,
                moyenne=moyenne,
                notes=notes_pour_sauvegarde
            )
            
            # Stockage du résultat avec timestamp
            with self.lock:
                self.clients_results[client_request.client_id] = {
                    "client_id": client_request.client_id,
                    "moyenne": moyenne,
                    "timestamp": client_request.timestamp,
                    "notes": notes_pour_sauvegarde
                }
            
            print(f"\n✅ Client {client_request.client_id} traité avec succès")
            print(f"   📝 Notes reçues: {len(client_request.notes)}")
            print(f"   📊 Moyenne calculée: {moyenne}/20")
            
            # Afficher les détails des notes
            for note in client_request.notes:
                print(f"      - {note.module} ({note.type_note.value}): {note.valeur}/20 (coef: {note.coefficient})")
            
            # Afficher tous les résultats dans l'ordre
            self.display_results()
            
            # Envoie la réponse
            response = Response(True, moyenne=moyenne, data={"moyenne": moyenne, "notes_count": len(client_request.notes)})
            client_socket.send(RPCProtocol.encode_response(response).encode('utf-8'))
            
        except json.JSONDecodeError as e:
            error_response = Response(False, error=f"Format JSON invalide: {str(e)}")
            client_socket.send(RPCProtocol.encode_response(error_response).encode('utf-8'))
        except Exception as e:
            error_response = Response(False, error=f"Erreur serveur: {str(e)}")
            client_socket.send(RPCProtocol.encode_response(error_response).encode('utf-8'))
        finally:
            client_socket.close()
    
    def display_results(self):
        """Affiche les résultats dans l'ordre chronologique"""
        print("\n" + "="*70)
        print("📊 RÉSULTATS DE LA SESSION EN COURS:")
        print("="*70)
        
        with self.lock:
            for i, (client_id, result) in enumerate(self.clients_results.items(), 1):
                timestamp = datetime.fromtimestamp(result["timestamp"]).strftime("%H:%M:%S")
                print(f"{i}. Client {client_id} ({timestamp})")
                print(f"   📈 Moyenne: {result['moyenne']}/20")
                print(f"   📚 Détail des notes:")
                for note in result["notes"]:
                    print(f"      - {note['module']} ({note['type_note']}): {note['valeur']}/20 (coef: {note['coefficient']})")
                print()

if __name__ == "__main__":
    server = RPCServer()
    server.start()