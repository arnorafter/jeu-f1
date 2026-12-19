# V92 — raccordement du potentiel voiture au moteur V91

V92 est un adaptateur additif : il lit les notes figées moteur/châssis et les poids normalisés du classeur officiel, calcule le gain statique de chacune des six voitures-écuries pour chacun des 18 GP, puis prépare une copie de la grille V91.

- Référence 70 ; coefficient moteur 0,04 s/point ; châssis 0,02 s/point.
- Les quatre notes moteur et six notes châssis ainsi que les 180 poids d'exposition sont transcrits du classeur officiel.
- La traction châssis n'est pas uniformément neutre : elle vaut 75, 75, 75, 70, 70 et 65 selon le tableau officiel. Le poids « Châssis — Traction » reste une exposition télémétrique normalisée, distincte de la note.
- Un gain positif étant du temps gagné, V92 le soustrait de `base_lap_time_s` avant l'appel à `simulate_integrated_race_v91`.
- Les effets dynamiques V91 restent séparés. Aucune règle sportive ni aucun coefficient figé n'est modifié.

## Utilisation

```python
from f1_vehicle_potential_v92 import prepare_grid_v92
from f1_integrated_race_engine_v91 import simulate_integrated_race_v91

prepared = prepare_grid_v92(cars, "Abu Dhabi")
result = simulate_integrated_race_v91(prepared.cars, race_config)
```

## Validation

Les tests vérifient les totaux de notes, la moyenne unitaire des poids sur les 18 GP, la reproduction des 108 potentiels du classeur (onglet « Écarts par GP »), le sens du signe et l'absence de mutation de la grille source. Cela valide le raccordement arithmétique, pas les paramètres physiques exploratoires V40/V41 ni l'ensemble du jeu jouable.
