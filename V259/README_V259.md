# V259 — pont des observations réelles de course

V259 lit les résultats de tours du moteur physique V101 et les transforme en informations disponibles au joueur :
- classement, écarts, temps au tour et état des 17 concurrents ;
- composé, usure restante, arrêts et température de pneu réellement mesurée ;
- historique des arrêts enregistrés ;
- Safety Car uniquement lors d'une transition constatée dans le registre physique ;
- arrêt concurrent uniquement lorsqu'un événement de stand existe ;
- changement météo uniquement si une observation explicite est fournie par le contrôle de course.

Les flashs de gain de position ne sont émis que pour un changement de rang confirmé entre deux tours, à tours complétés identiques et en excluant les voitures ayant effectué un arrêt au tour considéré. Cela ne remplace pas un détecteur de tentative de dépassement : V101 ne modélise pas encore la géométrie des duels ni les tentatives avortées.

Aucune prévision météo, fenêtre de pneus, recommandation d'arrêt, intention adverse ou optimum caché n'est fabriqué. La physique humide demeure désactivée. V259 prépare un objet de données pour l'interface et l'ingénieur, mais n'ajoute pas encore un flux de course interactif continu ni les commandes de pilotage d'un arrêt joueur.

Tests : python -m pytest -q V259/test_race_observation_bridge_v259.py
