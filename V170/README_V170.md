# V170 — Inventaire télémétrie réelle et limites d'identification physique

## Grille cible du jeu — priorité absolue
La grille de référence du jeu reste celle des **18 pilotes V19**, répartis entre Ferrari, McLaren, Mercedes, Benetton, Williams et Red Bull. Les six pilotes de l'échantillon de télémétrie Australie 2024 ne sont que des références instrumentales pour vérifier les méthodes GPS/car_data ; ils ne sont jamais les pilotes du jeu.

Les six caractéristiques directes du chronométrage pilote à préserver sont : performance freinage, maîtrise freinage, performance virage rapide, performance virage lent, performance accélération et maîtrise accélération. Leurs notes et les coefficients optimisés doivent provenir exclusivement des sources de calibration validées du projet ; aucune valeur n'est reconstituée à partir des pilotes 2024 ni inventée à partir des 12 notes générales V19. Le manifeste `game_roster_18_target_v170.json` fixe ce contrat.

## Périmètre audité
V170 audite un échantillon de télémétrie de référence, sans le confondre avec la grille du jeu. Les données OpenF1 déjà archivées dans le dépôt sont exploitées sans inventer de nouveaux enregistrements :
- six tours de qualification Australie 2024, pilotes 1, 55, 11, 16, 4 et 81 ;
- 284 à 295 échantillons car_data par tour (V145) ;
- 1 809 positions Location GPS originales cumulées sur les mêmes six tours (V146) ;
- archive historique 2024 : 30 séances (24 courses et 6 sprints), 663 877 lignes, réparties entre drivers, laps, stints, pit, weather, race_control, intervals et position.

L'archive 2024 de masse ne contient pas les flux haute fréquence car_data et Location. Ceux-ci ne sont présents dans le dépôt que sous forme d'extraits distincts pour les six tours de référence australiens. On ne doit donc pas extrapoler cette couverture à toute la saison, à la course entière ou aux 18 pilotes du jeu.

## Ce qui est mesurable
- vitesse instantanée OpenF1, frein (0–100), accélérateur (0–100), rapport engagé ;
- position GPS plane x/y et horodatage ;
- accélération longitudinale dérivée de la différence de vitesse entre échantillons consécutifs, en excluant les trous supérieurs à 0,75 s. Les percentiles sont descriptifs et sensibles au bruit/échantillonnage.

## Ce qui ne l'est pas
Pas de régime moteur (RPM) dans cet extrait archivé, ni de couple moteur/roue, cartographie de couple, rapports de boîte numériques, rapport de pont, rayon effectif de roue, force de freinage, coefficient d'adhérence, charge normale, masse véhicule ou surface de traînée aérodynamique. Les pourcentages de pédales sont des commandes pilotes, pas des forces physiques.

Conséquence : la dérivée de vitesse permet une estimation cinématique d'accélération, mais ne permet pas d'isoler les forces motrices, de freinage, l'adhérence ou la charge pneumatique. Aucun calcul de force n'est connecté au moteur V86.

## Gouvernance
- Aucune règle sportive, caractéristique pilote, coefficient validé, réglage, pneumatique, trafic ou modèle V40/V41/V86 modifié.
- Pas de données synthétiques utilisées.
- V170 est une couche d'audit et de diagnostic, pas une calibration de performance ni une validation physique.

## Tests
`PYTHONPATH=. python -m pytest -q V170/test_f1_telemetry_source_inventory_v170.py`
