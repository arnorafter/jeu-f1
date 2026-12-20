# V119 — lancement protégé d'une saison explicitement configurée

V119 fournit le point d'entrée d'exécution qui manquait entre le constructeur V117 et le moteur V110/V103. Il reçoit un paquet complet d'entrées de course, construit et valide les 18 plans, lance la simulation, puis publie le tableau de bord de saison.

## Protections
- Exige les 18 pilotes et les 18 GP dans l'ordre officiel via V117.
- N'invente aucun chrono, carburant, nombre de tours, météo ou stratégie : le payload complet doit être fourni.
- Refuse de remplacer un fichier de saison déjà publié ; l'archivage doit être une action explicite séparée.
- Vérifie que l'export contient bien 18 GP avant de retourner un statut terminé.

Les fixtures synthétiques du test servent uniquement à vérifier l'exécution de bout en bout. Elles ne sont ni des valeurs par défaut, ni un jeu prêt à lancer depuis l'interface.

V119 est un adaptateur d'exécution interne ; l'écran Nouvelle partie reste verrouillé tant que les données de génération approuvées recensées par V118 ne sont pas raccordées.

Tests : python -m pytest -q V119/test_f1_season_launcher_v119.py
