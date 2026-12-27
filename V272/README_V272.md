# V272 — Distances officielles et carburant de référence des 18 Grands Prix

Référentiel des nombres de tours, longueurs officielles et distances publiées pour la dernière course de Formule 1 réellement disputée sur chacun des 18 tracés du calendrier validé.

- Les circuits toujours utilisés prennent leur dernière édition disponible (2026 lorsque disputée en 2026).
- Hockenheim : dernière course F1 en 2019 ; Nürburgring : dernière course F1 en 2020.
- Imola et Bahreïn : dernière édition retenue en 2025.
- La distance officielle publiée est conservée séparément de la longueur au tour arrondie ; les deux valeurs peuvent présenter un écart de quelques mètres.
- Les 18 GP sont conservés dans l'ordre validé et les valeurs sont injectées dans le manifeste de nouvelle saison V264.

## Carburant

Le calcul de référence reprend la formule physique V40 déjà utilisée par V267 : consommation en kg/km × distance × facteur de charge moteur × multiplicateur du mode moteur × facteur météo. Pour une référence neutre, V272 utilise le mode Normal, un facteur météo neutre de 1 et la distance officielle de course augmentée de deux tours de réserve. La longueur officielle du tracé sert à calculer ces deux tours.

Cette quantité est une référence de dimensionnement, pas encore le carburant de départ définitif d'une voiture. La charge réelle dépendra du mode moteur, de la météo de course et de la stratégie. Le champ initial_fuel_kg reste donc bloquant tant que ces choix ne sont pas raccordés au lancement de course. Aucune capacité de réservoir n'est inventée.

Les URL sources sont enregistrées avec chaque entrée dans `official_race_distance_reference_v272.py`.
