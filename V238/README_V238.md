# V238 — optima de réglage par circuit et par saison

## Décision de conception

À la demande de l'utilisateur, les optima sont définis par circuit et par saison. Les huit paramètres validés disposent chacun d'une valeur entière sur une échelle de jeu abstraite de **0 à 100 points** (ce ne sont ni des degrés physiques ni des mesures télémétriques).

Le registre contient 18 circuits × 8 paramètres = **144 optima par saison**.

## Cohérence avec les circuits

La saison de départ 2027 est dérivée des parts géométriques V115 :
- ailerons avant/arrière : charge de virages rapides, moyens et lents ; Monza est moins chargé que Zandvoort ;
- hauteur de caisse : compromis lié à la proportion de ligne droite et aux virages lents ;
- moteur course/qualification : priorité vitesse de pointe, avec une cartographie qualification plus agressive ;
- suspension : compromis entre virages rapides, moyens et lents ;
- freinage : biais de départ lié à la demande de freinage et à la proportion de ligne droite ;
- différentiel : compromis motricité/sortie de virage.

V115 est explicitement une géométrie simplifiée : les valeurs V238 sont des cibles de conception du jeu, pas des mesures empiriques.

## Évolution annuelle

À chaque passage d'une saison à la suivante, **chaque caractéristique de chaque circuit change individuellement de 2 à 8 points**, à la hausse ou à la baisse. La variation est déterministe (SHA-256 sur saison/circuit/paramètre), reproductible et bornée à 0–100. Les huit valeurs d'un circuit ne sont donc pas décalées en bloc.

La génération exige exactement le snapshot de la saison précédente et refuse de sauter une année. Elle ne modifie jamais l'objet source. La saison 2027 est le point de départ ; chaque nouvelle saison produite devra être ajoutée comme nouveau fichier d'archive, sans écraser les saisons antérieures.

## Intégration et confidentialité

Les valeurs optimales sont des données internes. Elles ne doivent pas être exposées dans l'écran joueur ; V236 fournit les indices d'essais libres et V237 le contrat de malus sans révéler la cible. V238 ne change pas encore le calcul physique ni le classement de course.

## Tests

`PYTHONPATH=V91:V92:V93:V94:V95:V96:V97:V111:V114:V115:V120:V130:V132:V229:V236:V237:V238 python -m unittest V238.test_seasonal_setup_optima_v238 -v`

Aucune règle sportive, pénalité, pondération, note voiture/pilote, coefficient de malus, calendrier ou version historique n'est modifié.
