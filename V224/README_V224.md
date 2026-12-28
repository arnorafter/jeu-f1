# V224 — contrat d'entrée des 18 voitures

## Livraison

V224 relie la grille officielle V114 aux données moteur/châssis figées V120.
Le contrat produit une fiche traçable pour chacune des 18 voitures : pilote,
écurie, ses 12 caractéristiques officielles, motoriste, notes moteur/châssis
et potentiel statique sur chacun des 18 Grands Prix.

## Séparation essentielle

Le potentiel statique V120 exprime un gain ou une perte de temps par tour
calculé à partir du classeur approuvé. Ce n'est pas une accélération, une force
de freinage ou une vitesse maximale.

V224 ne transforme donc aucune note en grandeur physique. Les trois entrées
requises par V161 restent explicitement absentes :
- accélération maximale (m/s²) ;
- décélération maximale au freinage (m/s²) ;
- vitesse maximale (km/h).

Chaque voiture porte le statut
`NOT_READY_MISSING_PHYSICAL_CALIBRATION` et aucun objet dynamique V161
n'est fabriqué.

## Contrôles

- 18 voitures, 6 écuries, 3 pilotes par écurie.
- 12 caractéristiques pilote conservées par voiture.
- 18 valeurs de potentiel statique V120 par voiture.
- Provenance et limites documentées.
- 5 tests dédiés : grille, attributs, couverture des GP, absence de valeurs
  physiques inventées et gouvernance.

Commande : `python -m unittest V224.test_f1_vehicle_input_contract_v224 -v`

Aucune règle sportive, note, pondération, constante ou version historique
n'est modifiée.


## Clarification de périmètre — course par tours vs mouvement intra-tour

Le statut `NOT_READY_MISSING_PHYSICAL_CALIBRATION` concerne uniquement le solveur cinématique V161 (accélération, freinage et vitesse maximale). Il ne doit pas être interprété comme un verrou du moteur de course par tours V91/V92/V103.

Le chemin standard de saison conserve les 18 profils officiels, les caractéristiques pilote et le potentiel statique moteur/châssis V120 ; V92 applique ce potentiel au chrono de base. V161 reste une couche de mouvement intra-tour distincte, facultative pour le lancement de la simulation par tours. Aucune valeur physique n'est dérivée ou inventée.

Le contrat V224 expose désormais séparément :
- `lap_based_season_status = READY_V91_V92_V103_STATIC_PATH` ;
- `time_step_motion_required_for_lap_based_season = false` ;
- `motion_readiness = NOT_READY_MISSING_PHYSICAL_CALIBRATION` conservé pour V161.

Le test dédié vérifie que l'absence de calibration V161 ne déclare pas le chemin de course par tours indisponible. Les trois entrées physiques restent obligatoires si et seulement si le solveur V161 est explicitement utilisé.
