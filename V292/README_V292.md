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


## Calibration climatologique allemande V352 — 31 décembre 2026

Les probabilités de pluie des deux profils allemands ont été ajustées sur les statistiques climatiques du mois/saison de référence :
- Hockenheim, juillet : 32 % humide / 68 % sec, à partir de la probabilité WeatherSpark d'un jour humide (seuil 0,04 pouce).
- Nürburgring, automne comme proxy d'octobre : 27 % humide / 73 % sec, même définition WeatherSpark. La valeur est saisonnière et non spécifique au seul mois d'octobre.

Les 16 autres profils restent inchangés. Le sec reste donc l'issue la plus probable pour ces deux sites, avec une possibilité humide significative. Il s'agit d'un prior quotidien utilisé comme approximation de probabilité de session, pas d'une observation historique ou d'une prévision horaire. Hockenheim 2019 et Nürburgring 2020 conservent leurs classifications historiques propres dans V351.

Sources :
- https://weatherspark.com/m/60964/7/Average-Weather-in-July-in-Hockenheim-Baden-W%C3%BCrttemberg-Germany
- https://weatherspark.com/s/54422/2/Average-Fall-Weather-in-N%C3%BCrburg-Rheinland-Pfalz-Germany
- Dossier complet : [V352](../V352/README_V352.md)
