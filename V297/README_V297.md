# V297 — météo visible dans le tableau de bord de saison

V297 ajoute un affichage de la météo procédurale V292 dans le dashboard V105, à partir des rapports V296.

## Comportement
- Un onglet « Météo » apparaît uniquement lorsque le JSON V104/V296 contient weather_by_gp et weather_integration.
- Chaque Grand Prix présente le scénario, la graine, les tours de pluie et la timeline par tour : condition, pluie, température de l'air et de piste, humidité de piste et vent.
- Les rapports sont affichés depuis les données réellement publiées ; aucun bulletin ou météo de remplacement n'est inventé.
- Les dashboards V104 historiques sans métadonnées météo restent compatibles et n'affichent pas l'onglet météo.
- Le serveur V111 valide la provenance V296/V292, la couverture du calendrier, les numéros de tour, les marqueurs de pluie, les plages et la finitude des valeurs avant diffusion.
- Les libellés de provenance rappellent qu'il s'agit de météo de jeu générée, et non d'observations réelles.

## Limites conservées
- V297 est un affichage de résultats, pas un lanceur de saison.
- La readiness V118/V119 reste souveraine ; aucune entrée de production manquante n'est contournée.
- Aucun composé intermédiaire/pluie, arrêt ou coefficient physique n'est ajouté.
- Aucun barème, classement, chronométrage ou règle sportive n'est modifié.
- Aucun Q3, service externe, dépense ou activation de facturation.

## Tests
`python -m pytest -q V297/test_weather_dashboard_v297.py V111/test_f1_web_service_v111.py`
