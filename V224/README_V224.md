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
