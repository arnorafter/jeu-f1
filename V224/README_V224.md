# V224 — registre descriptif des 18 voitures (outil facultatif)

## Rôle

V224 rapproche le roster officiel V114 des caractéristiques statiques moteur
et châssis gelées V120. Il expose une fiche par voiture : pilote, écurie,
12 caractéristiques pilote, motoriste, notes moteur/châssis et potentiel
statique sur chacun des 18 Grands Prix.

Ce registre est un outil de traçabilité et de recherche. **Il ne constitue pas
un prérequis du jeu de gestion, du moteur V101, de la course interactive V261
ou du lanceur de saison V276.** Aucun de ces parcours ne doit être verrouillé
par l'absence des champs physiques V161.

## Séparation des données

Le potentiel statique V120 exprime un gain ou une perte de temps par tour
calculé à partir du classeur approuvé. Ce n'est pas une accélération, une force
de freinage ou une vitesse maximale. V224 ne convertit aucune note en grandeur
physique et ne crée aucun objet dynamique V161.

Les champs physiques absents restent explicitement absents dans ce registre.
Cette absence interdit uniquement de prétendre disposer d'une calibration
physique V161 certifiée ; elle n'interdit pas la simulation de gestion fondée
sur les paramètres et coefficients déjà approuvés.

## Contrôles conservés

- 18 voitures, 6 écuries, 3 pilotes par écurie.
- 12 caractéristiques pilote conservées par voiture.
- 18 valeurs de potentiel statique V120 par voiture.
- Provenance et limites documentées.
- 5 tests dédiés : grille, attributs, couverture des GP, absence de valeurs
  physiques inventées et gouvernance.

Commande : `python -m unittest V224.test_f1_vehicle_input_contract_v224 -v`

Aucune règle sportive, note, pondération, constante ou version historique
n'est modifiée.
