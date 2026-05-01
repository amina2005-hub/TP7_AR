#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Client RPC avec arguments en ligne de commande
Utilisation: 
    python client.py <client_id> <module1>:<note1>:<type1>:<coef1> <module2>:<note2>:<type2>:<coef2> ...

Exemples:
    python client.py Alice Python:16.5:TP:3 Algorithmique:18.0:Devoir:4
    python client.py Bob Maths:15.0:Examen:4 Physique:14.0:TP:2
    python client.py Charlie "Python:16.5:TP:3" "Java:14.0:Devoir:2" "SQL:15.5:Examen:3"
"""

import socket
import json
import sys
import time

class RPCClient:
    def __init__(self, host='0.0.0.0', port=8888):
        self.host = host
        self.port = port
    
    def send_request(self, client_id: str, notes: list) -> dict:
        """Envoie une requête au serveur RPC"""
        try:
            # Création de la requête
            request = {
                "method": "calculate_average",
                "client_id": client_id,
                "params": notes
            }
            
            # Connexion au serveur
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(10)
            client_socket.connect((self.host, self.port))
            
            # Envoi de la requête
            request_data = json.dumps(request, ensure_ascii=False) + "\n"
            client_socket.send(request_data.encode('utf-8'))
            
            # Réception de la réponse
            response_data = client_socket.recv(4096).decode('utf-8')
            response = json.loads(response_data)
            
            return response
            
        except ConnectionRefusedError:
            return {"success": False, "error": "❌ Serveur non disponible. Vérifiez qu'il est démarré!"}
        except socket.timeout:
            return {"success": False, "error": "❌ Délai d'attente dépassé"}
        except Exception as e:
            return {"success": False, "error": f"❌ Erreur: {str(e)}"}
        finally:
            client_socket.close()

def parse_notes(args):
    """Parse les arguments pour créer la liste des notes"""
    notes = []
    
    for arg in args:
        parts = arg.split(':')
        
        # Format: module:note:type:coefficient
        if len(parts) >= 2:
            module = parts[0]
            try:
                valeur = float(parts[1])
                type_note = parts[2] if len(parts) >= 3 else "Devoir"
                coefficient = float(parts[3]) if len(parts) >= 4 else 1.0
                
                notes.append({
                    "module": module,
                    "valeur": valeur,
                    "type_note": type_note,
                    "coefficient": coefficient
                })
            except ValueError:
                print(f"⚠️  Ignoré: '{arg}' - Format invalide")
        else:
            print(f"⚠️  Ignoré: '{arg}' - Format incorrect (utilisez module:note:type:coef)")
    
    return notes

def print_usage():
    """Affiche l'utilisation du programme"""
    print("="*60)
    print("🎯 CLIENT RPC - ENVOI DE NOTES")
    print("="*60)
    print("\nUTILISATION:")
    print("  python client.py <client_id> <module1>:<note1>:<type1>:<coef1> ...")
    print("\nPARAMÈTRES:")
    print("  client_id : Identifiant du client")
    print("  module    : Nom du module")
    print("  note      : Note entre 0 et 20")
    print("  type      : TP, Devoir ou Examen (défaut: Devoir)")
    print("  coef      : Coefficient (défaut: 1)")
    print("\nEXEMPLES:")
    print("  python client.py Alice Python:16.5:TP:3 Algorithmique:18.0:Devoir:4")
    print("  python client.py Bob Maths:15.0:Examen:4 Physique:14.0:TP:2")
    print("  python client.py Charlie Python:16.5:TP:3 Java:14.0:Devoir:2 SQL:15.5:Examen:3")
    print("\n  Pour les modules avec espaces, utilisez des guillemets:")
    print('  python client.py David "Base de données:14.0:Examen:3"')
    print("\n" + "="*60)

def main():
    # Vérifier les arguments
    if len(sys.argv) < 3:
        print_usage()
        sys.exit(1)
    
    # Récupérer l'ID du client
    client_id = sys.argv[1]
    
    # Récupérer et parser les notes
    note_args = sys.argv[2:]
    notes = parse_notes(note_args)
    
    if not notes:
        print("\n❌ Aucune note valide trouvée!")
        print_usage()
        sys.exit(1)
    
    # Afficher les informations
    print("="*60)
    print("🎯 CLIENT RPC")
    print("="*60)
    print(f"Client ID: {client_id}")
    print(f"Nombre de notes: {len(notes)}")
    print("\n📝 Notes à envoyer:")
    for note in notes:
        print(f"   • {note['module']}: {note['valeur']}/20 ({note['type_note']}, coef:{note['coefficient']})")
    
    # Envoyer la requête
    print("\n📤 Envoi au serveur...")
    client = RPCClient()
    response = client.send_request(client_id, notes)
    
    # Afficher le résultat
    print("\n" + "="*60)
    print("📊 RÉSULTAT:")
    print("="*60)
    
    if response.get("success"):
        print("✅ SUCCÈS!")
        print(f"   📈 Moyenne: {response.get('moyenne', 'N/A')}/20")
        print(f"   📝 Notes traitées: {response.get('data', {}).get('notes_count', len(notes))}")
    else:
        print("❌ ÉCHEC!")
        print(f"   Erreur: {response.get('error', 'Erreur inconnue')}")
    
    print("="*60)

if __name__ == "__main__":
    main()
    