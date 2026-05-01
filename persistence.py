#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Service de persistance des données
Gère la sauvegarde et le chargement des résultats
"""

import json
import csv
import os
from datetime import datetime
from typing import List, Dict, Any

class PersistenceService:
    """Service de sauvegarde des résultats"""
    
    def __init__(self, fichier_json='resultats.json'):
        self.fichier_json = fichier_json
        self.historique = []
        self.charger_historique()
    
    def charger_historique(self):
        """Charge l'historique depuis le fichier JSON"""
        try:
            if os.path.exists(self.fichier_json):
                with open(self.fichier_json, 'r', encoding='utf-8') as f:
                    self.historique = json.load(f)
                print(f"✅ Chargé {len(self.historique)} résultats existants")
            else:
                self.historique = []
                print("📝 Nouveau fichier d'historique créé")
        except Exception as e:
            print(f"⚠️  Erreur chargement historique: {e}")
            self.historique = []
    
    def sauvegarder_resultat(self, client_id: str, moyenne: float, notes: List[Dict]) -> bool:
        """
        Sauvegarde un nouveau résultat
        
        Args:
            client_id: Identifiant du client
            moyenne: Moyenne calculée
            notes: Liste des notes
        """
        try:
            # Créer l'enregistrement
            resultat = {
                "client_id": client_id,
                "moyenne": moyenne,
                "date": datetime.now().isoformat(),
                "timestamp": int(datetime.now().timestamp()),
                "notes": notes
            }
            
            # Ajouter à l'historique
            self.historique.append(resultat)
            
            # Sauvegarder dans le fichier JSON
            with open(self.fichier_json, 'w', encoding='utf-8') as f:
                json.dump(self.historique, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Sauvegardé: {client_id} → {moyenne}/20")
            return True
            
        except Exception as e:
            print(f"❌ Erreur sauvegarde: {e}")
            return False
    
    def obtenir_historique(self) -> List[Dict]:
        """Retourne l'historique complet"""
        return self.historique
    
    def obtenir_statistiques(self) -> Dict:
        """Calcule des statistiques sur l'historique"""
        if not self.historique:
            return {
                "total_clients": 0,
                "moyenne_generale": 0,
                "meilleure_moyenne": 0,
                "moins_bonne_moyenne": 0
            }
        
        moyennes = [r["moyenne"] for r in self.historique]
        
        return {
            "total_clients": len(self.historique),
            "moyenne_generale": round(sum(moyennes) / len(moyennes), 2),
            "meilleure_moyenne": max(moyennes),
            "moins_bonne_moyenne": min(moyennes),
            "total_notes": sum(len(r["notes"]) for r in self.historique)
        }
    
    def exporter_csv(self, fichier: str = 'resultats.csv') -> bool:
        """Exporte l'historique en CSV"""
        try:
            with open(fichier, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # En-têtes
                writer.writerow([
                    'Client ID', 
                    'Date', 
                    'Heure', 
                    'Moyenne', 
                    'Nombre Notes', 
                    'Détail Notes'
                ])
                
                # Données
                for r in self.historique:
                    date_obj = datetime.fromisoformat(r['date'])
                    detail = "; ".join([
                        f"{n['module']}: {n['valeur']}/20 ({n.get('type_note','Devoir')})"
                        for n in r['notes']
                    ])
                    
                    writer.writerow([
                        r['client_id'],
                        date_obj.strftime('%d/%m/%Y'),
                        date_obj.strftime('%H:%M:%S'),
                        f"{r['moyenne']}/20",
                        len(r['notes']),
                        detail
                    ])
            
            print(f"✅ Export CSV réussi: {fichier}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur export CSV: {e}")
            return False
    
    def afficher_historique(self):
        """Affiche l'historique dans la console"""
        if not self.historique:
            print("📭 Aucun résultat sauvegardé")
            return
        
        print("\n" + "="*70)
        print("📚 HISTORIQUE DES RÉSULTATS")
        print("="*70)
        
        for i, r in enumerate(self.historique, 1):
            date_obj = datetime.fromisoformat(r['date'])
            print(f"{i}. {r['client_id']} - {date_obj.strftime('%d/%m/%Y %H:%M:%S')}")
            print(f"   📊 Moyenne: {r['moyenne']}/20")
            print(f"   📝 {len(r['notes'])} note(s)")
            for note in r['notes']:
                print(f"      - {note['module']}: {note['valeur']}/20")
            print()
    
    def vider_historique(self, confirmation: bool = False) -> bool:
        """Vide l'historique (demande confirmation)"""
        if confirmation:
            self.historique = []
            self.sauvegarder_historique()
            print("🗑️  Historique vidé")
            return True
        return False