# V297 — lancement pluvieux et affichage météo de saison

V297 regroupe deux raccordements complémentaires :
- le lancement d'une saison pluvieuse depuis les vraies entrées de nouvelle partie V119 ;
- l'affichage des timelines météo V292/V296 dans le dashboard V105.

## Lancement de saison
1. Le contrôle V118 est exécuté avant toute préparation et doit explicitement retourner ready_for_simulation=true ; sinon V297 s'arrête sans produire de saison.
2. V293/V292 complète uniquement les températures et seeds absentes. Le carburant provisoire utilisé pour cette préparation reste dans une copie temporaire.
3. V119 prépare les 18 plans, l'IA des cinq équipes adverses, les stratégies pneus fournies et le carburant tactique V282.
4. V295/V294 exécute les 18 courses avec la pluie par tour et les coefficients V40 inchangés.
5. V95/V96 produisent les classements et le championnat.
6. V296 publie atomiquement le dashboard V104 enrichi des données météo.

La fonction applicative est launch_rain_enabled_season_v297 dans V297/rain_enabled_v119_launcher_v297.py.

## Ajustement entre les GP
Le callback reçoit le plan du GP à venir et uniquement les classements déjà terminés. V295 reprend les restrictions V103 : seuls les pneus slicks de départ et les plans d'arrêts peuvent changer. Le roster, la configuration physique, la Safety Car et les références historiques sont protégés.

## Affichage météo
- L'onglet « Météo » apparaît uniquement lorsque le JSON V104/V296 contient weather_by_gp et weather_integration.
- Chaque Grand Prix présente le scénario, la graine et la timeline par tour : condition, pluie, température de l'air et de piste, humidité, vent et humidité de piste.
- Les données affichées sont les rapports météo réellement publiés ; aucune météo de remplacement n'est inventée.
- Les dashboards historiques sans métadonnées météo restent compatibles et n'affichent pas l'onglet.
- Le serveur V111 valide la provenance V296/V292, la couverture du calendrier, les tours, les marqueurs de pluie et les plages numériques avant diffusion.

## Contrats conservés et limites
- 18 GP dans l'ordre officiel, 18 pilotes et 6 équipes.
- Températures explicites conservées ; seules les valeurs absentes sont complétées.
- Le carburant tactique V282 reste actif : la valeur provisoire de préparation V293 ne remplace jamais le calcul V119.
- Intensité de pluie obligatoire et explicite pour chaque GP réellement pluvieux.
- Toujours slicks uniquement : pas de composés intermédiaires/pluie ni de stratégie automatique de changement.
- Les températures par tour restent informatives et ne sont pas injectées dans V40.
- Pas de Q3, aucun barème ou coefficient sportif modifié, aucun service météo externe ni paiement.
- La readiness réelle V118 demeure actuellement false ; le lanceur ne peut pas produire de saison tant que les catégories manquantes ne sont pas levées. Le test de bout en bout simule une approbation uniquement pour vérifier l'orchestration.

## Tests
python -m pytest -q V295/test_season_rain_integration_v295.py V296/test_rain_season_dashboard_v296.py V297/test_rain_enabled_v119_launcher_v297.py V297/test_weather_dashboard_v297.py V290/test_race_weather_reference_v290.py V111/test_f1_web_service_v111.py
