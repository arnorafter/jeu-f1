# V275 — carburant propre à chaque Grand Prix

V275 ajoute une couche au-dessus du constructeur V117 sans modifier son contrat ni remplacer ses fichiers.

## Fonctionnement

- Le calendrier reste celui des 18 GP officiels, dans le même ordre.
- Pour chaque GP, les 18 pilotes doivent recevoir une réserve explicite en kg.
- Pour chaque pilote, le mode moteur de chaque tour doit être fourni explicitement : Economy, Normal ou Performance.
- V274 calcule le carburant initial en réutilisant exactement le calcul V91/V40.
- Le même programme moteur par pilote et par tour est installé dans `RaceConfigV91.engine_mode_by_car_lap`. Le carburant prévu et la consommation réellement simulée utilisent donc le même programme.
- Les voitures sont copiées pour chaque GP : seuls le carburant initial change. Le profil, les performances, le pilote, l'équipe, les pneus de départ et les autres attributs restent ceux de V117.
- Les 18 manches et l'ordre du calendrier sont contrôlés avant le retour.

## Limites conservées

- V117 continue d'exiger son champ historique `initial_fuel_kg` dans les données pilote ; V275 le remplace sur chaque manche et ne l'utilise pas comme carburant de course.
- Aucun nombre de tours, mode moteur, réserve, consommation ou distance n'est inventé.
- Aucun lancement de course n'est déclenché par le constructeur.
- Aucune règle sportive, aucun coefficient V40/V41 et aucun résultat historique ne sont modifiés.

## Tests

`python -m unittest V275.test_race_fuel_season_integration_v275 -v`
