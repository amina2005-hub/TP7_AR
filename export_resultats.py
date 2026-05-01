#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script pour exporter les résultats sauvegardés
Utilisation: python export_resultats.py
"""

from persistence import PersistenceService

def main():
    print("="*60)
    print("📊 EXPORT DES RÉSULTATS")
    print("="*60)
    
    # Charger les résultats
    persistence = PersistenceService('resultats.json')
    
    stats = persistence.obtenir_statistiques()
    
    print(f"\n📈 Statistiques:")
    print(f"   👥 Total clients: {stats['total_clients']}")
    print(f"   📊 Moyenne générale: {stats['moyenne_generale']}/20")
    print(f"   🏆 Meilleure moyenne: {stats['meilleure_moyenne']}/20")
    print(f"   📉 Moins bonne: {stats['moins_bonne_moyenne']}/20")
    print(f"   📚 Total notes: {stats['total_notes']}")
    
    print("\n📄 Options d'export:")
    print("1. Exporter en CSV")
    print("2. Afficher l'historique")
    print("3. Quitter")
    
    choix = input("\nVotre choix (1-3): ")
    
    if choix == "1":
        filename = input("Nom du fichier CSV (défaut: resultats.csv): ") or "resultats.csv"
        persistence.exporter_csv(filename)
    elif choix == "2":
        persistence.afficher_historique()
    elif choix == "3":
        print("👋 Au revoir!")
    
    input("\nAppuyez sur Entrée pour quitter...")

if __name__ == "__main__":
    main()