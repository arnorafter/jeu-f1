# F1 Management Game — V86 : intégration physique de la course sur 18 voitures

## Objectif
V86 raccorde, dans une seule boucle de course par voiture, les états physiques V40 (pneus, carburant, température) et V41 (ICE, Turbo, MGU-K, ECU), au lieu de laisser le prototype de grille V52 utiliser une usure simplifiée indépendante.

## Livré
- Simulation de 18 pilotes du roster de travail V53, avec validation stricte des 6 équipes et 3 pilotes par équipe.
- Avancement tour par tour de l'usure et de la température de chaque train, du carburant et des quatre composants moteur.
- Décisions IA V51 recalculées à chaque tour ; les modes ATTACK / NORMAL / PRESERVE pilotent le mode de gestion des pneus V40.
- Mode moteur Economy / Normal / Performance transmis de manière cohérente aux calculs pneus/carburant et moteur, via un planning externe par voiture et par tour.
- Entrées de trafic explicitement fournies par voiture et par tour ; aucun niveau de trafic n'est inventé.
- Arrêts déterminés par un plan externe explicite. Le temps stationnaire V50 et la perte de voie des stands restent séparés.
- Tours de Safety Car explicites transmis au modèle V40. Aucun Virtual Safety Car n'est ajouté.
- Respect contrôlé de la règle validée : chaque pilote doit utiliser au moins deux composés slicks différents pendant la course.
- États moteur d'entrée copiés : une simulation ne modifie pas les états de référence fournis par l'appelant.
- Le prototype refuse les conditions humides tant que les pneus intermédiaires/pluie ne sont pas raccordés.

## Démonstration
- 18 pilotes, 60 tours, 1 080 décisions IA et 1 080 enregistrements physiques individuels.
- 18 arrêts planifiés, chacun avec distinction entre temps de changement et perte de voie des stands.
- Safety Car sur les tours 15 à 17.
- Circuit, chronos de base, météo et pertes de voie des stands synthétiques ; ce n'est pas une prédiction ni une calibration d'un Grand Prix réel.

## Tests
- 12 tests V86 dédiés réussis.
- Régression GitHub Actions V86–V90 depuis un checkout vierge : 32 tests réussis en 0,32 s.
- Régression historique bornée V39–V47 et V50–V60 : 222 tests réussis en 2,60 s ; V48 et V49 exclus.
- 0 échec sur ces deux campagnes.

## Limites
- Prototype moteur intégré, pas encore le moteur final ni une interface jouable.
- Pas de physique intermédiaire/pluie raccordée à V86.
- Pas de compression complète du peloton, procédure de restart ou neutralisation chronométrique complète sous Safety Car.
- Pas de géométrie de dépassement active, de DRS, de trajectoires ou de collisions.
- L'indice de risque V41 reste un indicateur relatif, jamais une probabilité de panne.
- Les paramètres numériques V40/V41, le modèle de changement V50 et les ajustements de rythme restent exploratoires et non validés.
- Les notes de travail des pilotes sont utilisées sans les déclarer définitivement validées.

## Gouvernance
Aucune règle sportive, note pilote, valeur châssis/moteur, compatibilité, ballast, pondération ou coefficient validé n'a été modifié. Les modules V39–V60 sont conservés sans écrasement ; V86 ajoute une couche d'intégration séparée.

## Fichiers
- f1_integrated_race_engine_v86.py : moteur intégré par voiture et par tour.
- test_f1_integrated_race_engine_v86.py : tests unitaires V86.
- run_v86_integrated_demo.py : démonstration reproductible.
- V86_demo_summary.json, V86_demo_final_standings.csv, V86_demo_lap_standings.csv, V86_demo_pit_events.csv : preuves de démonstration.