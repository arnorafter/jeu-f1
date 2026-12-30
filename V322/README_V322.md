# V322 — véritables plages de recommandations de l'ingénieur

V322 transforme les largeurs d'information V236 en huit plages numériques lisibles sur l'échelle de réglage 0–100.

- Avant EL1 : les huit plages partent d'une estimation ingénieur provisoire issue de la géométrie publique du circuit, avec une largeur d'information de 70 points.
- Après chaque séance : le nombre de programmes ayant travaillé chaque paramètre réduit sa largeur selon V236 (70, 30, 13, puis 5 points).
- Après EL3 : deux retours de coéquipiers sont autorisés uniquement pour deux paramètres non testés ; leur largeur devient 30 points.
- La plage est construite autour de l'estimation avec un rayon égal à round(largeur / 2), minimum 2, plafonné par la précision ingénieur du pilote selon la même formule de compétence que V254, puis borné à 0–100.
- Le joueur reste seul décisionnaire : aucune valeur n'est choisie ni préremplie automatiquement. Les optima restent cachés et aucun malus chronométrique n'est calculé. Une fiche pilote/GP ne devient complète qu'après obtention des huit plages finales et saisie manuelle des huit valeurs à l'intérieur de ces bornes ; les champs restent bloqués avant cela.

Le centre est une estimation de conception provisoire, réutilisant l'estimateur de géométrie publique déjà employé par V254 pour les décisions IA. Ce n'est pas une calibration empirique ni une cible optimale. La règle V236 existante n'est pas modifiée.

API : POST /api/new-game/engineer-ranges avec schema_version=1, gp, zéro à trois programs, zéro ou deux teammate_parameters, et driver facultatif.

Tests : python -m unittest V322.test_engineer_setup_ranges_v322 -v


Le endpoint est enregistré dans la liste des routes POST autorisées de V111. La CI V322 couvre les tests API et le contrôle syntaxique JavaScript de l'écran Nouvelle partie.
