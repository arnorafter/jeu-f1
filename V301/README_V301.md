# V301 — comparaison appariée des scénarios de pluie

V301 complète V300 sans modifier ses résultats historiques. Il impose que l'appelant fournisse explicitement une intensité 0.0 comme contrôle, puis calcule les écarts de chaque scénario par rapport à ce contrôle.

## Définition du contrôle
Le contrôle suit exactement les mêmes marqueurs V292 RAIN/NONE, mais l'intensité V40 fournie est 0.0. **Ce n'est pas une course météo sèche** : la timeline reste une timeline avec ses marqueurs de pluie. Aucun contrôle n'est inséré automatiquement.

## Sortie
Pour chaque scénario, le rapport fournit les mesures V300 et les deltas de mesures physiques/course par rapport au contrôle : tours pluvieux, tours secs et course entière.

## Garde-fous
- Statut `EXPLORATORY_NOT_APPROVED`.
- Intensité 0.0 obligatoire dans la liste explicite de l'appelant ; pas de valeur par défaut.
- Aucune conversion track_wetness → rain_intensity.
- Aucun composé humide, aucun coefficient V40/V41 modifié, aucune activation V261.
- Aucun paramètre de production changé.

## Exécution
`python -m pytest -q V301/test_paired_rain_comparison_v301.py`

Le runner CI publie un rapport JSON nommé `v301-paired-rain-comparison`. Ses intensités restent des entrées expérimentales et ne constituent aucune calibration approuvée.
