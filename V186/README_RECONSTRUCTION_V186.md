# V186 — reconstruction du moteur six caractéristiques

## Objet
Cette version crée une implémentation explicite et versionnée à partir des définitions écrites V177/V178 retrouvées dans le dépôt. Le moteur historique exact n'ayant pas été retrouvé, cette implémentation est une reconstruction indépendante, pas une récupération du programme d'origine.

## Règles reprises
- Fenêtre de freinage centrée d'environ 1 seconde, valide sur 0,75–1,25 s et sans trou interne supérieur à 0,75 s.
- Frein actif si au moins 50 % des échantillons de la fenêtre ont brake > 0.
- Seuil fort/moyen gelé à 22,222222 m/s² ; aucune réoptimisation.
- Virages rapides/lents issus de la classe géométrique fournie.
- Sortie de virage : accélération positive et hausse d'accélérateur d'au moins 10 points dans la zone post-virage correspondante.
- Relance : accélération positive et accélérateur moyen au moins 95 % dans la zone relance.
- Affectation exclusive avec priorité freinage, virage, accélération.
- Les intervalles dont le trou temporel dépasse 0,75 s sont exclus.

## Entrées attendues
Le moteur reçoit des échantillons GPS/car_data déjà synchronisés sur un axe temporel commun, avec classes géométriques et zones post-virage issues du classeur. Il calcule la distance de chaque intervalle par vitesse moyenne × durée.

## Limites de cette première version
- Le lissage temporel historique exact n'est pas documenté assez précisément pour garantir une identité bit à bit.
- Les règles de frontière entre événements, de projection car_data/GPS et d'allocation sur les portions traversées restent à reproduire.
- Les six volumes V178 sont conservés comme référence, mais ne sont pas utilisés pour forcer artificiellement les résultats.
- Cette version ne doit pas produire de secondes pilotes, de classement, de notes ou modifier la formule V4.
- Aucun travail sur la caractéristique Qualifications n'est inclus.

## Validation
Tests unitaires : `python -m unittest V186.test_reconstructed_six_feature_engine_v186`.
La reproduction historique reste bloquée jusqu'à traitement des données brutes et comparaison des six volumes sur Canada, Japon et Autriche, puis les sept circuits V178.

## Conservation des versions
Chaque itération doit être ajoutée dans un nouveau dossier/version ou dans un nouveau commit identifié. Ne jamais écraser les manifestes V177/V178 ni les seuils validés. Toute évolution des règles exige un nouveau numéro de version et un rapport de différences.
