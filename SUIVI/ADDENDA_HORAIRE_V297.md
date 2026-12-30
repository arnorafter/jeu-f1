# Addendum append-only — V297 — 28 décembre 2026, 18h40 Europe/Paris

Rattaché à la branche `feature/v295-season-rain-integration` et à la PR #177. Cet addendum complète les suivis V295/V296 sans réécrire leurs entrées ni les règles antérieures.

## V297 — affichage des timelines météo dans le dashboard

- `V105/index.html` : ajout d'un onglet « Météo » visible uniquement si le dashboard contient les métadonnées `weather_by_gp` et `weather_integration` de V296.
- Pour chaque GP, l'écran présente le scénario sec/pluie, la graine, le nombre de tours pluvieux, le pic d'humidité de piste et le détail tour par tour : condition, pluie, température de l'air, température de piste, humidité de piste et vent.
- Le texte d'interface précise que la météo est une génération de jeu V292 et non une observation réelle. Le périmètre slicks uniquement reste indiqué ; aucun pneu intermédiaire/pluie ni arrêt automatique n'est prétendu.
- Les dashboards V104 historiques sans météo restent compatibles ; ils conservent leurs onglets et n'affichent pas l'onglet météo.
- `V111/f1_web_service_v111.py` : validation serveur des métadonnées météo avant diffusion : provenance V296/V292, caractère déterministe, couverture exacte du calendrier, séquence de tours, valeurs finies et bornes d'humidité/vent/intensité.
- `V297/test_weather_dashboard_v297.py` : tests de compatibilité V104, acceptation d'un rapport V296, couverture calendrier, rejet des valeurs non finies, provenance, rendu du panneau UI et bornes de l'intensité.
- Workflow `.github/workflows/v295-season-rain.yml` étendu aux changements V297/V105/V111 et exécute aussi la suite V111 complète.

## Validation CI

- Push [run 52349455590](https://github.com/arnorafter/jeu-f1/actions/runs/52349455590) : success, **59 tests et 3 sous-cas réussis** en 26,02 s (exécution avant l'ajout des deux derniers tests statiques V297).
- Pull request [run 52349552675](https://github.com/arnorafter/jeu-f1/actions/runs/52349552675) sur le HEAD `cf54148351d395cd5556dce188dc916446c469c9` : success, **61 tests et 3 sous-cas réussis** en 25,68 s.
- Régression physique pluie V294 [run 52349552984](https://github.com/arnorafter/jeu-f1/actions/runs/52349552984) : success.
- La régression générale V86 [run 52349552703](https://github.com/arnorafter/jeu-f1/actions/runs/52349552703) était encore en cours au moment de ce relevé ; aucun résultat n'est présumé.

## État et limites

- PR #177 toujours ouverte, en brouillon et non fusionnée ; branche de base `feature/v294-rain-slick-physics`.
- V297 rend les rapports météo existants visibles ; il ne démarre pas une saison et ne contourne pas le verrou de readiness V118/V119.
- La création d'intensités de pluie pour les GP pluvieux reste soumise au contrat explicite V295 ; aucun coefficient de pluie n'est inventé.
- Aucun barème, classement, temps, paramètre gelé, règle de qualification, politique de pneus ou résultat antérieur n'a été remplacé. Aucun Q3.
- Aucun déploiement, service externe, dépense ou activation de facturation.

## Prochaine priorité

Terminer le raccord de l'expérience de course en direct avec les timelines météo V292, en respectant les limites physiques V294 et le verrou de préparation de saison. Avant tout lancement complet, traiter les entrées de production encore manquantes dans V118 (notamment conversion du rythme pilote et politique d'incidents/Safety Car) à partir de sources et décisions approuvées, sans fixtures synthétiques en production.


## Correction V290 détectée par la régression générale — 28 décembre 2026, 18h48 Europe/Paris

- La suite générale V86 avait révélé un échec de contrat dans `load_openf1_weather_v290("Hockenheim")` : la fonction rejetait l'absence de localisation avant d'indiquer que l'année de référence 2019 est hors couverture OpenF1 (qui commence en 2023).
- Correction minimale dans `V290/race_weather_reference_v290.py` : vérifier d'abord l'année de référence V272 et lever l'erreur de couverture attendue, puis seulement contrôler la localisation pour les années couvertes. Aucun fallback météo n'est introduit.
- Les tests V290 ont été rendus autonomes vis-à-vis des paquets réseau optionnels en injectant des doubles `fastf1` et `requests` via `sys.modules`. Aucune connexion externe n'est nécessaire pour les tests unitaires.
- CI V295/V296/V297 + V290 + V111 [run 52350172237](https://github.com/arnorafter/jeu-f1/actions/runs/52350172237) : success, **68 tests et 3 sous-cas réussis en 26,67 s**.
- La suite V290 spécifique [run 52350172059](https://github.com/arnorafter/jeu-f1/actions/runs/52350172059) a validé le step de tests ; son étape séparée de collecte historique réelle a échoué sur 4 GP (14/18 disponibles, Hockenheim/Nürburgring FastF1 non chargés, Canada 404 et Chine 429). Cette collecte historique externe n'est pas utilisée par le moteur de jeu : les conditions de jeu restent générées localement et déterministement par V292, conformément au choix de ne pas dépendre de données météo externes.
- La régression générale V86 [run 52350172076](https://github.com/arnorafter/jeu-f1/actions/runs/52350172076) était encore en cours lors de ce relevé ; aucun succès global n'est revendiqué.
- PR #177 reste en brouillon, non fusionnée. Aucun paramètre sportif, barème, classement ou résultat historique n'a été modifié. Aucun déploiement, facturation ou dépense.


## Régression générale clôturée — 28 décembre 2026, 18h52 Europe/Paris

- GitHub Actions V86 dependency regression [run 52350172076](https://github.com/arnorafter/jeu-f1/actions/runs/52350172076) : **success — 569 tests réussis, 1 ignoré et 17 sous-tests réussis en 66,65 s**.
- Le contrôle général qui échouait précédemment sur l'ordre des validations OpenF1 passe maintenant après la correction V290.
- CI V295/V296/V297 + V290 + V111 [run 52350172237](https://github.com/arnorafter/jeu-f1/actions/runs/52350172237) : success — 68 tests et 3 sous-cas.
- CI V294 [run 52350172026](https://github.com/arnorafter/jeu-f1/actions/runs/52350172026) : success.
- CI V284 [run 52350172036](https://github.com/arnorafter/jeu-f1/actions/runs/52350172036) : success.
- Les workflows V235 et V236 sont également verts : [52350171979](https://github.com/arnorafter/jeu-f1/actions/runs/52350171979) et [52350172087](https://github.com/arnorafter/jeu-f1/actions/runs/52350172087).
- Le workflow de collecte météo historique V290 [run 52350172059](https://github.com/arnorafter/jeu-f1/actions/runs/52350172059) reste rouge uniquement sur la collecte externe de 4 sessions ; son step unitaire V290 est vert. Ce flux n'est pas une dépendance du jeu : V292 produit les timelines jouables localement.
- PR #177 reste ouverte, en brouillon et non fusionnée. Le HEAD de suivi est mis à jour sans fusion ni déploiement.
