# V178 — validation event-based sur sept circuits

## Périmètre
- 7 circuits, 42 tours de référence (six meilleurs tours valides par circuit) : Bahreïn, Silverstone, Spa, Canada, Japon, Monza et Autriche.
- Les pilotes 2024 ne sont que des échantillons de mesure. Le jeu conserve ses 18 pilotes et ses six notes directes ; aucune note du jeu n'est inférée à partir de ces pilotes.
- Le seuil de freinage V177 de 22,2222 m/s² est réutilisé sans réoptimisation sur les quatre circuits ajoutés.

## Contrôle qualité
- Erreur quadratique d'alignement GPS/centreline : 3,31 à 6,42 m.
- Couverture moyenne des intervalles car_data : 97,49 à 99,12 % par circuit.
- Les quatre nouveaux circuits Canada, Japon, Monza et Autriche passent les contrôles.

## Volumes globaux mesurés sur les 42 tours
- Freinage fort : 9 998 m ; décélération moyenne 29,64 m/s².
- Freinage moyen : 17 039 m ; décélération moyenne 12,38 m/s².
- Virages rapides : 40 659 m ; vitesse moyenne 248,0 km/h.
- Virages lents : 17 615 m ; vitesse moyenne 137,4 km/h.
- Accélération sortie de virage : 6 070 m ; accélération moyenne 4,18 m/s².
- Relance : 49 198 m ; accélération moyenne 4,91 m/s².

La séparation freinage fort/moyen et l'ordre des vitesses virage rapide/virage lent restent cohérents sur les sept circuits avec le seuil V177 inchangé.

## Définition provisoire des zones d'accélération
- Sortie de virage : accélération positive et accélération moyenne de l'accélérateur ≥60 % dans les 250 m suivant le virage lent précédent.
- Relance : accélération positive et accélérateur ≥95 % dans les 120 m suivant le virage moyen précédent.
- Canada et Japon n'ont aucun événement « sortie de virage » sous cette définition. Les volumes restent à zéro, sans imputation.

Ces zones restent des hypothèses de recherche, pas des règles de jeu validées.

## Équilibre des deux familles — diagnostic uniquement
Avec les définitions actuelles :
- Famille 1 (freinage fort + freinage moyen + accélération sortie de virage) : 33 107 m, soit 23,55 %.
- Famille 2 (virages rapides + virages lents + relance) : 107 472 m, soit 76,45 %.
- Rapport famille 2 / famille 1 : 3,246.

Cet écart montre que les volumes bruts ne sont pas équilibrés. Il ne justifie pas une modification automatique des coefficients optimisés : aucune normalisation n'est appliquée et aucun coefficient gelé n'est touché.

## Données exclues
- Abu Dhabi et Imola : alignement GPS/géométrie supérieur à 80 m avec la géométrie disponible.
- Espagne/Barcelone : 10,97 m, au-dessus du seuil d'acceptation de 10 m.
- Dossier d'archive étiqueté Austin : les métadonnées identifient Miami.
- Brésil : les flux car_data/location disponibles proviennent du sprint, pas des qualifications.
- Mexique, Chine, Zandvoort et Australie : pas de car_data de qualification dans l'archive brute disponible.
- Hockenheim et Nürburgring : pas de flux GPS/car_data continu de qualification.

## Gouvernance
Aucun temps pilote, classement, score des 18 pilotes du jeu, coefficient ou règle sportive n'est modifié. V178 est une couche de validation télémétrique uniquement.

## Tests
`PYTHONPATH=. python -m pytest -q V178/test_f1_seven_circuit_event_validation_v178.py`
