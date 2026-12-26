# V225 — raccordement de la grille officielle au moteur de course

## Livraison

V225 transforme les 18 fiches de voitures validées en objets `RaceCarV91`
consommables par le moteur de course existant. Les 18 pilotes et les six équipes
sont conservés sans recréation de la grille.

Le raccordement est disponible via :
- `build_v91_race_grid_v225(race_inputs_by_driver)` ;
- `simulate_official_grid_v225(race_inputs_by_driver, race_config)`.

## Entrées de course obligatoires

Le référentiel moteur/châssis V120 est un potentiel statique en secondes par tour.
Il ne fournit pas les valeurs de départ nécessaires au moteur V91. Chaque pilote
doit donc recevoir explicitement :
- `base_lap_time_s` ;
- `initial_fuel_kg` ;
- `starting_compound` (Soft, Medium ou Hard).

La fonction refuse les identifiants manquants ou supplémentaires, les valeurs
absentes/invalides et les composés non pris en charge. Les tests emploient des
valeurs synthétiques uniquement pour vérifier le raccordement ; elles ne sont
pas des données officielles ni une calibration du jeu.

Les valeurs par défaut déjà définies dans V91 pour le personnel (70) et la
variation de rythme (0) restent celles du moteur ; aucune nouvelle règle n'est
ajoutée.

## Hors périmètre

V225 ne crée toujours pas les grandeurs physiques d'accélération, de freinage
et de vitesse maximale requises par le solveur temps réel V161. Il ne modifie
aucun coefficient, note, règle sportive, calendrier ou module historique.
