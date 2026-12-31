# V319 — raccordement des pilotes au moteur de course

V319 est désormais appelé par les deux parcours réels de simulation :

- **V103** : courses de saison classées et championnat ;
- **V261** : Grand Prix interactif en direct.

Pour chaque grille officielle de 18 voitures, le pont applique les effets une seule fois :
- le delta chronométrique des six caractéristiques V318 est ajouté à `base_lap_time_s` ;
- l'affinité V316 est portée par `circuit_affinity_delta_s_per_lap` et reste appliquée par le moteur V91 selon la règle validée des trois tiers égaux ;
- R (réflexes) reste exclu du calcul chronométrique.

V318 exprime l'affinité comme un delta de temps ; V316 exprime le même effet comme un gain. V319 convertit explicitement `gain_V316 = -delta_temps_V318` avant de renseigner le champ du moteur. Ainsi, code -2 = gain +0,30 s/tour et code +2 = malus −0,30 s/tour. Les notes, coefficients, 324 associations et la répartition des affinités ne changent pas.

La préparation V92 moteur/châssis reste appliquée avant V319. La grille de qualification, les pneus, la météo, la Safety Car et les points restent gérés par leurs modules existants.

Tests ciblés :
```bash
python -m unittest V318.test_driver_chronometry_frozen_v318 V319.test_frozen_driver_grid_bridge_v319 V103.test_f1_safety_car_season_v103 V261.test_live_race_session_v261 -v
```

Cette version ne réécrit pas les archives V314 ni les anciennes simulations. Le parcours live n'utilise plus V314 comme option de diagnostic : la calibration figée V318 est maintenant systématique.
