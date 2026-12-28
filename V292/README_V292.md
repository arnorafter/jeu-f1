# V292 — météo procédurale déterministe des 18 Grands Prix

Le jeu n'a pas besoin de reconstituer la météo historique réelle pour simuler un championnat. V292 ajoute un générateur interne, autonome et reproductible. Les collecteurs et constats historiques V290 restent intacts ; ils ne sont plus une condition préalable à la météo de jeu.

## Périmètre
- 18 profils climatiques de gameplay alignés exactement sur V114, avec Hockenheim et Nürburgring distincts.
- Température de l'air, température de piste, humidité, vent et humidité de piste (0–100).
- Scénario sec ou pluvieux, fenêtre de pluie et évolution de l'humidité de piste par tour.
- Graine stable : mêmes circuit, nombre de tours et graine = même timeline.
- Mode sec/pluie forcé pour tests et scénarios explicitement choisis.
- Bibliothèque standard Python uniquement : aucun réseau, aucune clé, aucune dépense.

## Statut des données
Les profils et conditions par tour sont des valeurs générées pour le gameplay, pas des relevés météo historiques. V290 reste conservé séparément et n'est pas utilisé comme source obligatoire.

## Contrat et limites
La fonction generate_race_weather_v292(gp, race_laps, seed, rain_override=None) retourne un objet versionné contenant une ligne par tour. La sortie indique data_origin, historical_observation=false et deterministic=true. Les entrées invalides et circuits hors calendrier sont rejetés.

Cette version génère une météo de course exploitable et testable ; elle n'applique pas encore de delta chronométrique, d'usure pneumatique, de température de gomme ou de décision stratégique. Les fenêtres pneumatiques approuvées V255 (sec 0–20, intermédiaire 30–60, pluie 70–100) restent inchangées. Leur raccordement dynamique sera une étape distincte.

## Tests
python -m pytest -q V292/test_procedural_race_weather_v292.py
