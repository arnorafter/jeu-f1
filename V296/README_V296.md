# V296 — publication du championnat pluvieux dans le dashboard

V296 relie le résultat complet V295 au contrat JSON V104 déjà consommé par l'API V111 et l'interface V105.

## Livraison
- Réutilise les classifications V95 et le championnat V96 calculés par V295.
- Construit les champs historiques du dashboard via le constructeur V104, sans changer leur structure ni le barème.
- Ajoute `weather_by_gp` et `weather_integration` comme métadonnées supplémentaires, avec la provenance V292/V294/V295 et le caractère déterministe.
- Publie atomiquement un fichier JSON et refuse d'écraser une saison existante.
- Conserve les références historiques descriptives des plans, sans les utiliser comme météo.

## Limites conservées
- Le parcours UI V119 n'est pas activé automatiquement : la readiness globale reste souveraine et les entrées de production non résolues ne sont pas contournées.
- Aucun composé intermédiaire/pluie ni stratégie de changement de pneus n'est créé.
- Les températures par tour restent informatives et ne sont pas injectées dans V40.
- Aucun paramètre sportif, coefficient, chrono, classement, règle de qualification ou calendrier n'est modifié.

## Tests
`python -m pytest -q V296/test_rain_season_dashboard_v296.py`
