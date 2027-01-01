# V448 — audit explicite des quatre roues aux limites de piste

Date : 1 janvier 2027

## Objectif
Appliquer la règle de jeu validée : une roue hors piste peut être tolérée, deux roues ou davantage hors piste constituent une violation. Le contrôle ne doit pas déduire la position des roues de la largeur de carrosserie.

## Implémentation
- Nouveau module `V448/four_wheel_track_limits_v448.py`.
- Calcul des quatre centres de roues à partir de la pose XY, du cap, de l'empattement et de la largeur de voie aux essieux, fournis séparément.
- Projection de chaque roue dans le repère local du circuit et comparaison avec les largeurs gauche/droite fournies par le centreline.
- Comptage par voiture et par horodatage : 0 ou 1 roue dehors = toléré ; 2, 3 ou 4 = violation.
- Données de largeur absentes ou dimensions physiques manquantes : rejet explicite, jamais de validation par défaut.

## Tests ajoutés
- Quatre roues à l'intérieur.
- Une seule roue à l'extérieur sur une pose légèrement braquée : tolérance.
- Deux roues à l'extérieur : violation.
- Largeurs de piste inconnues : rejet.
- Empattement et voie aux essieux obligatoires et indépendants pour les 18 voitures.

## Limites non masquées
- Le contrôle est effectué aux horodatages disponibles. Il ne prouve pas encore la position des roues entre deux échantillons.
- Il teste les centres des roues, pas l'empreinte complète des pneus.
- Le module est autonome et n'est pas encore branché au moteur de course actif.
- Les circuits sans profil de largeur exploitable ne sont pas déclarés conformes.

## Publication
- Branche : `feature/v448-four-wheel-track-limit-audit`.
- Commit de tête : `09d2a2ab4f819fa7cc30012443c54510587a140b`.
- La CI V448 n'a pas encore fourni de résultat ; aucun test n'est annoncé comme réussi.
- Aucun changement sur `main`, aucune fusion et aucun déploiement.
