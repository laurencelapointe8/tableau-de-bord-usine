# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 18:11:02 2026

@author: laure
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
nb_heures = 24 * 30  # 30 jours
date_debut = datetime(2026, 11, 1, 0, 0)

# Nouveaux noms de machines demandés
machines = ['Edge Bander', 'CNC', 'Sableuse']
causes_panne = ['Bris mécanique', 'Changement d\'outil', 'Manque de matière', 'Bourrage / Capteur']
poids_pannes = [0.20, 0.35, 0.25, 0.20]

donnees = []

for h in range(nb_heures):
    timestamp = date_debut + timedelta(hours=h)
    quart = 'Jour' if 7 <= timestamp.hour < 15 else ('Soir' if 15 <= timestamp.hour < 23 else 'Nuit')
    
    for machine in machines:
        tirage = np.random.rand()
        
        if tirage < 0.80:
            etat = 'Production'
            cause = 'Aucune'
            h_prod, h_maint, h_arret = 1.0, 0.0, 0.0
            pieces = int(np.random.normal(120, 8))
            rejets = np.random.choice([0, 1, 2], p=[0.8, 0.15, 0.05])
            
        elif tirage < 0.87:
            etat = 'Maintenance'
            cause = 'Maintenance préventive'
            duree = round(np.random.uniform(0.25, 1.0), 2)
            h_maint = duree
            h_prod = round(1.0 - duree, 2)
            h_arret = 0.0
            pieces = int(120 * h_prod)
            rejets = 0
            
        else:
            etat = 'Arrêt'
            cause = np.random.choice(causes_panne, p=poids_pannes)
            duree = round(np.random.uniform(0.25, 1.0), 2)
            h_arret = duree
            h_prod = round(1.0 - duree, 2)
            h_maint = 0.0
            pieces = int(120 * h_prod)
            rejets = np.random.choice([0, 1, 2, 3], p=[0.6, 0.2, 0.15, 0.05])
            
        donnees.append({
            'Date_Heure': timestamp,
            'Quart_Travail': quart,
            'Machine': machine,
            'Etat': etat,
            'Cause_Arret': cause,
            'Heures_Production': h_prod,
            'Heures_Maintenance': h_maint,
            'Heures_Arret': h_arret,
            'Pieces_Produites': max(0, pieces),
            'Pieces_Rejetees': rejets
        })

df = pd.DataFrame(donnees)
df.to_csv('donnees_usine.csv', index=False, encoding='utf-8-sig')
print("Nouveau fichier 'donnees_usine.csv' généré avec Edge Bander, CNC et Sableuse !")
