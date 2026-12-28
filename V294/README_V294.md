# V294 — activation contrôlée de la pluie dans le moteur de course

V294 utilise la physique pluie déjà présente dans le module historique V40, sans modifier V40 ni V91.

## Ce qui devient actif
- Intensité de pluie explicite par tour, dans [0, 1].
- La boucle de course V91 continue de transmettre cette intensité au pilote et à V40.
- Les effets déjà codés par V40 s'appliquent : perte d'adhérence des slicks, variation de l'usure des slicks, refroidissement des pneus et réduction de consommation de carburant.
- Le journal physique V91 conserve les deltas et avertissements par voiture et par tour.

## Ce qui n'est pas activé
- V40 ne contient que Soft, Medium et Hard. Aucun pneu intermédiaire ou pluie n'est créé.
- Les stratégies d'arrêt et les plans V91 restent en slicks uniquement.
- Les fenêtres V255 restent exactement 0–20 sec, 30–60 intermédiaire, 70–100 pluie ; elles ne sont pas modifiées ni interprétées comme une loi de performance.
- Aucune nouvelle pénalité, usure ou constante sportive n'est inventée. Les coefficients V40 existants sont réutilisés tels quels.
- V91 reste strictement fail-closed pour ses appels directs. Seul le nouvel adaptateur V294 autorise le planning de pluie et valide toutes les autres contraintes V91 par une configuration sèche miroir.

## Utilisation
Créer une RainEnabledRaceConfigV294 identique à une RaceConfigV91, mais avec weather.rain_intensity=0 et une table rain_by_lap, par exemple {12: 0.35, 13: 0.65, 14: 0.8}. Puis appeler simulate_rain_enabled_race_v294(cars, config).

L'intensité est une entrée météo de scénario, pas une valeur déduite des seuils d'humidité V255. La génération V292 ne fournit pas encore d'intensité de précipitation calibrée ; aucun mapping automatique wetness vers rain_intensity n'est donc inventé.

## Tests
python -m pytest -q V294/test_rain_enabled_race_v294.py
